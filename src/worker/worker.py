import asyncio
from typing import Callable, Sequence

from temporalio.client import Client
from temporalio.worker import Worker

from src.activities.email_scan import EmailSyncActivties
from src.config import TemporalConfig
from src.workflows.email_scan import EmailSyncWorkflow


def get_temporal_config() -> TemporalConfig:
    return TemporalConfig()


async def get_temporal_client(config: TemporalConfig) -> Client:
    return await Client.connect(
        target_host=config.SERVER_ADDRESS, namespace=config.NAMESPACE
    )


async def get_temporal_activities() -> Sequence[Callable]:
    email_sync = EmailSyncActivties()

    return [email_sync.get_last_email_scan]


async def main():
    temporal_config = get_temporal_config()
    activities = await get_temporal_activities()
    worker = Worker(
        client=await get_temporal_client(temporal_config),
        task_queue=temporal_config.TASK_QUEUE,
        workflows=[EmailSyncWorkflow],
        activities=activities,
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
