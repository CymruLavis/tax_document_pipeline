from temporalio import activity

from src.activities.schemas import LastEmailScanOutput
from src.workflows.schemas import EmailScanWorkflowInput


class EmailScanActivties:
    def __init__(self): ...

    @activity.defn
    async def get_last_email_scan(
        self, data: EmailScanWorkflowInput
    ) -> LastEmailScanOutput: ...
