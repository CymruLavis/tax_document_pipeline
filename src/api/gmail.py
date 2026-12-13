from fastapi import APIRouter

from src.clients.schemas import GmailListMessage, GmailMessage, GmailMessagePartBody

gmail = APIRouter(prefix="/gmail")


@gmail.get("/list_messages")
async def list_messages() -> list[GmailListMessage]: ...


@gmail.get("/get_message/{message_id}")
async def get_message() -> list[GmailMessage]: ...


@gmail.get("/get_attachment/{attachment_id}")
async def get_attachment() -> list[GmailMessagePartBody]: ...
