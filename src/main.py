from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from httpx import AsyncClient, Limits, Timeout
from temporalio.client import Client

from src.api.gmail import gmail
from src.api.oauth import oauth
from src.clients.oauth import OAuthClient
from src.config import GmailConfig, TemporalConfig
from src.context import AppContext
from src.db.connector import AuthenticationConnector, StateConnector
from src.db.database import engine, session_factory
from src.db.orm import Base
from src.services.auth import AuthService
from src.services.temporal import TemporalService

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    http_timeout = Timeout(connect=5.0, write=10.0, read=10.0, pool=5.0)
    http_limits = Limits(
        max_connections=100, max_keepalive_connections=20, keepalive_expiry=5.0
    )
    oauth_connector = AuthenticationConnector(session_factory=session_factory)
    state_connector = StateConnector(session_factory=session_factory)
    auth_service = AuthService(oauth_connector, state_connector)
    oauth_client = AsyncClient(timeout=http_timeout, limits=http_limits)
    auth_client = OAuthClient(client=oauth_client, _auth_service=auth_service)
    temporal_config = TemporalConfig()  # pyright: ignore
    temporal_client = await Client.connect(
        target_host=temporal_config.SERVER_ADDRESS, namespace=temporal_config.NAMESPACE
    )
    temporal_service = TemporalService(_client=temporal_client, _config=temporal_config)
    app.state.context = AppContext(
        engine=engine,
        gmail_config=GmailConfig(),  # pyright: ignore
        auth_client=auth_client,
        auth_service=auth_service,
        temporal_service=temporal_service,
    )

    yield
    await oauth_client.aclose()
    await app.state.context.engine.dispose()


fe = Jinja2Templates(directory=BASE_DIR / "frontend")
app = FastAPI(lifespan=lifespan)
app.include_router(oauth)
app.include_router(gmail)


@app.get("/", response_class=HTMLResponse)
def home_page(request: Request):
    return fe.TemplateResponse(request=request, name="signup.html")
