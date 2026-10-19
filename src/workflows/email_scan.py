from temporalio import workflow

from src.workflows.schemas import EmailScanWorkflowInput, EmailScanWorkflowOutput

with workflow.unsafe.imports_passed_through():
    pass


@workflow.defn
class EmailScanWorkflow:
    @workflow.run
    async def run(self, data: EmailScanWorkflowInput) -> EmailScanWorkflowOutput:
        # get last scan
        # get all emails in date range
        # classify emails
        # extract reciept
        # sort/store email
        return EmailScanWorkflowOutput(success=True)
