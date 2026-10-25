from datetime import timedelta

from temporalio.client import (
    Client,
    Schedule,
    ScheduleActionStartWorkflow,
    ScheduleIntervalSpec,
    ScheduleSpec,
    ScheduleState,
)
from src.config import TemporalConfig
from src.workflows.email_scan import EmailScanWorkflow
from src.workflows.schemas import EmailScanWorkflowInput


class TemporalService:
    def __init__(self, _client: Client) -> None:
        self.client = _client
    
    async def setup_temporal_schedule(self, task_queue: str) -> None:
        await self.client.create_schedule(
            id="",
            schedule=Schedule(
                 action=ScheduleActionStartWorkflow(
                    workflow=EmailScanWorkflow.run,
                    args=[EmailScanWorkflowInput],
                    id="",
                    task_queue=task_queue
                 ),
                 spec=ScheduleSpec(
                      intervals=[ScheduleIntervalSpec(every=timedelta(days=1))]
                )
            )
        )
    async def delete_temporal_schedule(self, workflow_schedule_id: str) -> None:
        handle = self.client.get_schedule_handle(workflow_schedule_id)
        await handle.delete()
    