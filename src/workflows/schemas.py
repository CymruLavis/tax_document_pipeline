from pydantic import BaseModel


class EmailScanWorkflowInput(BaseModel):
    email: str


class EmailScanWorkflowOutput(BaseModel):
    success: bool
    error: dict[str, str] | None = None
    emails_scanned: int | None = None
    tax_documents_found: int | None = None
