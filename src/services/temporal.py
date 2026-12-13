from datetime import timedelta

from temporalio.client import (
    Client,
    Schedule,
    ScheduleActionStartWorkflow,
    ScheduleAlreadyRunningError,
    ScheduleIntervalSpec,
    ScheduleSpec,
)
from temporalio.service import RPCError

from src.config import TemporalConfig
from src.db.connector import StateConnector
from src.utils.logger import logger
from src.workflows.email_scan import EmailSyncWorkflow
from src.workflows.schemas import EmailSyncWorkflowInput


class TemporalService:
    def __init__(
        self, _client: Client, _config: TemporalConfig, _state_connector: StateConnector
    ) -> None:
        self.client = _client
        self.config = _config
        self.state = _state_connector

    async def setup_temporal_schedule(self, user_email: str) -> None:
        try:
            await self.client.create_schedule(
                id="",
                schedule=Schedule(
                    action=ScheduleActionStartWorkflow(
                        workflow=EmailSyncWorkflow.run,
                        args=[EmailSyncWorkflowInput(email=user_email)],
                        id=f"{user_email}_sync_schedule",
                        task_queue=self.config.TASK_QUEUE,
                    ),
                    spec=ScheduleSpec(
                        intervals=[ScheduleIntervalSpec(every=timedelta(days=1))]
                    ),
                ),
            )
        except ScheduleAlreadyRunningError:
            pass

    async def kickoff_backfill(self, user_email: str):
        workflow_id = f"backfill-{user_email}"
        state = await self.state.get(email=user_email)
        try:
            handle = await self.client.start_workflow(
                workflow=EmailSyncWorkflow.run,
                args=[EmailSyncWorkflowInput(email=user_email)],
                task_queue=self.config.TASK_QUEUE,
                workflow_id=workflow_id,
            )
            state.status = "backfilling"
            self.state.update(state=state)
            return handle
        except RPCError:
            logger.error(f"Failed to start backfill workflow {workflow_id}: e")
            state.status = "error"
            self.state.update(state=state)

    async def delete_temporal_schedule(self, workflow_schedule_id: str) -> None:
        handle = self.client.get_schedule_handle(workflow_schedule_id)
        await handle.delete()
