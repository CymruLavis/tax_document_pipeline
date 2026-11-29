from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from temporalio.client import ScheduleAlreadyRunningError

from src.clients.oauth import OAuthClient
from src.config import GmailConfig
from src.dependancies import get_auth_client, get_gmail_config, get_temporal_service
from src.services.temporal import TemporalService

oauth = APIRouter(prefix="/oauth")


@oauth.get("/authorize")
def authorize(config: GmailConfig = Depends(get_gmail_config)) -> RedirectResponse:
    query_params = {
        "client_id": config.CLIENT_ID,
        "redirect_uri": config.REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(config.SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
    }
    url = f"{config.AUTH_URL}?{urlencode(query_params)}"
    return RedirectResponse(url)


@oauth.get("/callback")
async def callback(
    code: str,
    config: GmailConfig = Depends(get_gmail_config),
    auth_client: OAuthClient = Depends(get_auth_client),
    temporal_service: TemporalService = Depends(get_temporal_service)
) -> JSONResponse:

    if not code:
        raise HTTPException(status_code=400, detail="Authorization code not found")
    token_response = await auth_client.get_access_token(code=code, config=config)
    if token_response.status_code != 200:
        raise 

    try:
        temporal_service.setup_temporal_schedule()
    except ScheduleAlreadyRunningError:
        pass

    # set up temporal schedule
    return RedirectResponse(
        "/", status_code=303
    )  # "/" is a relatvie path to the homepage -> will change it to /status eventually once that page is setup


@oauth.post("/refresh")
async def refresh(
    email: str,
    config: GmailConfig = Depends(get_gmail_config),
    auth_client: OAuthClient = Depends(get_auth_client),
) -> JSONResponse:

    token_response = await auth_client.refresh_token(email=email, config=config)

    return JSONResponse(
        content={"status": token_response.status_code, "body": token_response.text}
    )


@oauth.delete("/delete")
async def delete(
    email:str,
    auth_client: OAuthClient = Depends(get_auth_client)
) -> None:
    await auth_client.delete_account(email=email)