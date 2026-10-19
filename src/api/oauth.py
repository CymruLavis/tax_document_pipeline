from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from src.clients.oauth import OAuthClient
from src.config import GmailConfig
from src.dependancies import get_auth_client, get_gmail_config

oauth = APIRouter()


@oauth.get("/", response_class=HTMLResponse)
async def home():
    return """
    <h2> Welcome to FastAPI</h2>
    <a href="/oauth/authorize"> Login with Google</a>
    """


@oauth.get("/oauth/authorize")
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


@oauth.get("/auth/callback")
async def callback(
    code: str,
    config: GmailConfig = Depends(get_gmail_config),
    auth_client: OAuthClient = Depends(get_auth_client),
) -> JSONResponse:

    if not code:
        raise HTTPException(status_code=400, detail="Authorization code not found")
    token_response = await auth_client.get_access_token(code=code, config=config)
    # set up temporal schedule
    return JSONResponse(
        content={"status": token_response.status_code, "body": token_response.text}
    )


@oauth.post("/auth/refresh")
async def refresh(
    email: str,
    config: GmailConfig = Depends(get_gmail_config),
    auth_client: OAuthClient = Depends(get_auth_client),
) -> JSONResponse:

    token_response = await auth_client.refresh_token(email=email, config=config)

    return JSONResponse(
        content={"status": token_response.status_code, "body": token_response.text}
    )
