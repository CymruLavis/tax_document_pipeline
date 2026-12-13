from temporalio import activity

from src.activities.schemas import LastEmailSyncOutput
from src.workflows.schemas import EmailSyncWorkflowInput


class EmailSyncActivties:
    def __init__(self): ...

    @activity.defn
    async def get_last_email_scan(
        self, data: EmailSyncWorkflowInput
    ) -> LastEmailSyncOutput: ...
