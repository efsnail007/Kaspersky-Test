from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.create_export_job import CreateExportJobUseCase
from app.application.use_cases.get_export_job_result import \
    GetExportJobResultUseCase
from app.application.use_cases.get_export_job_status import \
    GetExportJobStatusUseCase
from app.containers import (build_file_storage, build_job_repository,
                            build_task_dispatcher)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.db.session import get_db_session


def get_app_settings() -> Settings:
    """Возвращает кэшированные настройки приложения."""

    return get_settings()


def get_file_storage(settings: Settings = Depends(get_app_settings)):
    """Создает адаптер файлового хранилища."""

    return build_file_storage(settings)


def get_job_repository(session: AsyncSession = Depends(get_db_session)):
    """Создает репозиторий заданий на основе текущей сессии БД."""

    return build_job_repository(session)


def get_task_dispatcher():
    """Создает диспетчер фоновых задач."""

    return build_task_dispatcher()


def get_create_export_job_use_case(
    file_storage=Depends(get_file_storage),
    job_repository=Depends(get_job_repository),
    task_dispatcher=Depends(get_task_dispatcher),
) -> CreateExportJobUseCase:
    """Собирает use case создания задания на экспорт."""

    return CreateExportJobUseCase(
        file_storage=file_storage,
        job_repository=job_repository,
        task_dispatcher=task_dispatcher,
    )


def get_export_job_status_use_case(
    job_repository=Depends(get_job_repository),
) -> GetExportJobStatusUseCase:
    """Собирает use case получения статуса задания."""

    return GetExportJobStatusUseCase(job_repository=job_repository)


def get_export_job_result_use_case(
    job_repository=Depends(get_job_repository),
    file_storage=Depends(get_file_storage),
) -> GetExportJobResultUseCase:
    """Собирает use case получения готового файла отчета."""

    return GetExportJobResultUseCase(
        job_repository=job_repository,
        file_storage=file_storage,
    )
