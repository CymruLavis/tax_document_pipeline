import asyncio

from src.db.connector import AuthenticationConnector, StateConnector
from src.db.context import AuthContext, StateContext


class AuthService:
    def __init__(
        self,
        _oauth_connector: AuthenticationConnector,
        _state_connector: StateConnector,
    ):
        self.oauth_connector = _oauth_connector
        self.state_connector = _state_connector

    async def delete_account(self, email: str):
        await asyncio.gather(
            self.oauth_connector.delete(email=email),
            self.state_connector.delete(email=email),
        )

    async def add_auth(self, auth: AuthContext):
        await self.oauth_connector.add(auth=auth)

    async def add_state(self, state: StateContext):
        await self.state_connector.add(state=state)

    async def update_auth(self, auth: AuthContext):
        await self.oauth_connector.update(auth=auth)

    async def update_state(self, state: StateContext):
        await self.state_connector.update(state=state)

    async def get_auth(self, email: str) -> AuthContext:
        return await self.oauth_connector.get(email=email)

    async def get_state(self, email: str) -> StateContext | None:
        return await self.state_connector.get(email=email)
