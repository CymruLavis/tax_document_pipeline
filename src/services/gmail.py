from src.clients.gmail import GmailClient
from src.db.connector import EmailConnector


class GmailService:
    def __init__(self, client: GmailClient, repository: EmailConnector) -> None:
        self._client = client
        self._repo = repository
