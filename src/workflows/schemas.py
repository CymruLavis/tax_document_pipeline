from pydantic import BaseModel


class EmailSyncWorkflowInput(BaseModel):
    email: str


class EmailSyncWorkflowOutput(BaseModel):
    success: bool
    error: dict[str, str] | None = None
    emails_scanned: int | None = None
    tax_documents_found: int | None = None
