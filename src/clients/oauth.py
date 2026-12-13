from google.auth.transport import requests
from google.oauth2 import id_token
from httpx import AsyncClient, HTTPStatusError, RequestError, Response, TimeoutException

from src.api.schemas import (
    AccessTokenResponse,
    OAuthError,
    OAuthRequestError,
    OAuthStatusError,
    OAuthTimeoutError,
)
from src.config import GmailConfig
from src.db.context import AuthContext, StateContext
from src.db.orm import Status
from src.services.auth import AuthService


class OAuthClient:
    def __init__(
        self,
        client: AsyncClient,
        _auth_service: AuthService,
    ) -> None:
        self._client = client
        self.auth_service = _auth_service

    async def _make_request(self, url: str, data: dict) -> Response:
        try:
            response = await self._client.post(url=url, data=data)
            response.raise_for_status()
            return response
        except TimeoutException as e:
            raise OAuthTimeoutError("Request timed out after") from e
        except RequestError as e:
            raise OAuthRequestError("Failed to connect to OAuth provider") from e
        except HTTPStatusError as e:
            raise OAuthStatusError(
                f"OAuth provider returned {e.response.status_code}"
            ) from e
        except Exception as e:
            raise OAuthError("Unhandled Error") from e

    async def _extract_email_from_token_id(
        self, id_token_str: str, client_id: str
    ) -> str:
        claims = id_token.verify_oauth2_token(
            id_token_str, requests.Request(), client_id
        )
        return claims["email"]

    async def get_access_token(
        self,
        code: str,
        config: GmailConfig,
    ) -> tuple[Response, str]:
        data = {
            "code": code,
            "client_id": config.CLIENT_ID,
            "client_secret": config.CLIENT_SECRET,
            "redirect_uri": config.REDIRECT_URI,
            "grant_type": "authorization_code",
        }
        token_response = await self._make_request(url=config.TOKEN_URL, data=data)
        _auth = AccessTokenResponse(**token_response.json())
        email = await self._extract_email_from_token_id(
            _auth.id_token, config.CLIENT_ID
        )
        state = StateContext(user_email=email, status=Status.INSTALLING)
        await self.auth_service.add_state(state=state)
        if _auth.refresh_token is None:
            state = StateContext(user_email=email, status=Status.ERROR)
            await self.auth_service.update_state(state=state)
            raise OAuthError("No refresh token returned in initail token fetch")

        auth = AuthContext(
            provider="gmail",
            access_token=_auth.access_token,
            refresh_token=_auth.refresh_token,
            scopes=_auth.scope.split(" "),
            email=email,
            expires_in=_auth.expires_in,
        )
        await self.auth_service.add_auth(auth=auth)
        return token_response, email

    async def refresh_token(self, email: str, config: GmailConfig) -> Response:
        auth = await self.auth_service.get_auth(email=email)
        data = {
            "grant_type": "refresh_token",
            "refresh_token": auth.refresh_token,
            "client_id": config.CLIENT_ID,
            "client_secret": config.CLIENT_SECRET,
        }
        token_response = await self._make_request(url=config.TOKEN_URL, data=data)
        _auth = AccessTokenResponse(**token_response.json())
        new_auth = AuthContext(
            provider=auth.provider,
            access_token=_auth.access_token,
            refresh_token=auth.refresh_token,
            scopes=_auth.scope.split(" "),
            expires_in=_auth.expires_in,
            email=auth.email,
        )
        await self.auth_service.update_auth(auth=new_auth)
        return token_response

    async def delete_account(self, email: str) -> None:
        state = await self.auth_service.get_state(email=email)
        if not state:
            raise Exception(f"User {email} dosen't exist")
        await self.auth_service.delete_account(email=email)
