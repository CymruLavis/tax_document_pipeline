from temporalio import workflow

from src.workflows.schemas import EmailSyncWorkflowInput, EmailSyncWorkflowOutput

with workflow.unsafe.imports_passed_through():
    pass


@workflow.defn
class EmailSyncWorkflow:
    @workflow.run
    async def run(self, data: EmailSyncWorkflowInput) -> EmailSyncWorkflowOutput:
        # get last scan
        # get all emails in date range
        # classify emails
        # extract reciept
        # sort/store email
        return EmailSyncWorkflowOutput(success=True)
