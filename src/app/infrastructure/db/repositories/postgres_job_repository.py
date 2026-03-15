from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus
from app.infrastructure.db.models import ExportJobModel


class PostgresJobRepository:
    """Репозиторий заданий на экспорт поверх PostgreSQL и SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, job: ExportJob) -> ExportJob:
        """Сохраняет новое задание и возвращает доменную сущность."""

        model = ExportJobModel(
            id=job.id,
            source_file_name=job.source_file_name,
            source_file_path=str(job.source_file_path),
            result_file_path=str(job.result_file_path),
            status=job.status.value,
            created_at=job.created_at,
            started_at=job.started_at,
            finished_at=job.finished_at,
            error_message=job.error_message,
        )
        self._session.add(model)
        await self._session.commit()
        return self._to_entity(model)

    async def get(self, job_id: str) -> ExportJob | None:
        """Возвращает задание по идентификатору, если оно существует."""

        model = await self._session.get(ExportJobModel, job_id)
        if model is None:
            return None
        return self._to_entity(model)

    async def update_status(
        self,
        job_id: str,
        status: ExportJobStatus,
        *,
        error_message: str | None = None,
        result_file_path: Path | None = None,
    ) -> ExportJob:
        """Обновляет статус задания и связанные временные метки."""

        model = await self._session.get(ExportJobModel, job_id)
        if model is None:
            raise KeyError(f"Export job {job_id} was not found")

        model.status = status.value
        model.error_message = error_message
        if result_file_path is not None:
            model.result_file_path = str(result_file_path)

        if status == ExportJobStatus.PROCESSING and model.started_at is None:
            model.started_at = datetime.now(UTC)

        if status in {ExportJobStatus.DONE, ExportJobStatus.FAILED}:
            model.finished_at = datetime.now(UTC)

        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    @staticmethod
    def _to_entity(model: ExportJobModel) -> ExportJob:
        return ExportJob(
            id=model.id,
            source_file_name=model.source_file_name,
            source_file_path=Path(model.source_file_path),
            result_file_path=Path(model.result_file_path),
            status=ExportJobStatus(model.status),
            created_at=model.created_at,
            started_at=model.started_at,
            finished_at=model.finished_at,
            error_message=model.error_message,
        )
