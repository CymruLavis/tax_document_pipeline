from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncEngine

from src.clients.oauth import OAuthClient
from src.config import GmailConfig
from src.services.auth import AuthService
from src.services.temporal import TemporalService


@dataclass(slots=True, frozen=True)
class AppContext:
    engine: AsyncEngine
    gmail_config: GmailConfig
    auth_client: OAuthClient
    auth_service: AuthService
    temporal_service: TemporalService
