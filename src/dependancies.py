from fastapi import Depends, Request

from src.clients.oauth import OAuthClient
from src.config import GmailConfig
from src.context import AppContext
from src.services.auth import AuthService


def get_context(request: Request) -> AppContext:
    return request.app.state.context


async def get_gmail_config(context: AppContext = Depends(get_context)) -> GmailConfig:
    return context.gmail_config


async def get_auth_client(context: AppContext = Depends(get_context)) -> OAuthClient:
    return context.auth_client


async def get_auth_service(context: AppContext = Depends(get_context)) -> AuthService:
    return context.auth_service
