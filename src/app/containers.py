from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.process_report_file import \
    ProcessReportFileUseCase
from app.domain.services.frequency_aggregator import FrequencyAggregator
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.db.repositories.postgres_job_repository import \
    PostgresJobRepository
from app.infrastructure.morphology.pymorphy_word_normalizer import \
    PymorphyWordNormalizer
from app.infrastructure.queue.celery_task_dispatcher import \
    CeleryTaskDispatcher
from app.infrastructure.reports.openpyxl_report_writer import \
    OpenpyxlReportWriter
from app.infrastructure.storage.local_file_storage import LocalFileStorage


def build_file_storage(settings: Settings | None = None) -> LocalFileStorage:
    """Собирает локальное файловое хранилище."""

    return LocalFileStorage(settings or get_settings())


def build_task_dispatcher() -> CeleryTaskDispatcher:
    """Собирает диспетчер фоновых задач."""

    return CeleryTaskDispatcher()


def build_job_repository(session: AsyncSession) -> PostgresJobRepository:
    """Собирает репозиторий заданий для переданной сессии."""

    return PostgresJobRepository(session)


def build_process_report_file_use_case(
    settings: Settings | None = None,
) -> ProcessReportFileUseCase:
    """Собирает use case обработки файла и формирования отчета."""

    resolved_settings = settings or get_settings()
    aggregator = FrequencyAggregator(
        word_normalizer=PymorphyWordNormalizer(),
        chunk_size=resolved_settings.chunk_size,
    )
    report_writer = OpenpyxlReportWriter()
    return ProcessReportFileUseCase(
        aggregator=aggregator,
        report_writer=report_writer,
    )
