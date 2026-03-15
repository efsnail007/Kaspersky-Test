from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.db.repositories.postgres_job_repository import \
    PostgresJobRepository
from app.infrastructure.queue.celery_task_dispatcher import \
    CeleryTaskDispatcher
from app.infrastructure.storage.local_file_storage import LocalFileStorage


def build_file_storage(settings: Settings | None = None) -> LocalFileStorage:
    return LocalFileStorage(settings or get_settings())


def build_task_dispatcher() -> CeleryTaskDispatcher:
    return CeleryTaskDispatcher()


def build_job_repository(session: AsyncSession) -> PostgresJobRepository:
    return PostgresJobRepository(session)
