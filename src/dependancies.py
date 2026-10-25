from fastapi import Depends, Request

from src.clients.oauth import OAuthClient
from src.config import GmailConfig
from src.context import AppContext
from src.services.auth import AuthService
from src.services.temporal import TemporalService


def get_context(request: Request) -> AppContext:
    return request.app.state.context


async def get_gmail_config(ctx: AppContext = Depends(get_context)) -> GmailConfig:
    return ctx.gmail_config


async def get_auth_client(ctx: AppContext = Depends(get_context)) -> OAuthClient:
    return ctx.auth_client


async def get_auth_service(ctx: AppContext = Depends(get_context)) -> AuthService:
    return ctx.auth_service


async def get_temporal_service(
    ctx: AppContext = Depends(get_context),
) -> TemporalService:
    return ctx.temporal_service
