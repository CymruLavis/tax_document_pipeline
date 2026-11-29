from fastapi import APIRouter, Depends

from src.clients.schemas import GmailListMessage, GmailMessage, GmailMessagePartBody
from src.dependancies import get_auth_service
from src.services.auth import AuthService

gmail = APIRouter(prefix="/gmail")


@gmail.get("/list_messages")
async def list_messages() -> list[GmailListMessage]: ...


@gmail.get("/get_message/{message_id}")
async def get_message() -> list[GmailMessage]: ...


@gmail.get("/get_attachment/{attachment_id}")
async def get_attachment() -> list[GmailMessagePartBody]: ...


@gmail.delete("/{user_email}")
async def delete_account(
    user_email: str,
    auth_client: AuthService = Depends(get_auth_service),
) -> None:
    state = await auth_client.get_state(email=user_email)
    if not state:
        raise Exception(f"User {user_email} doesn't exist")
    await auth_client.delete_account(email=user_email)
