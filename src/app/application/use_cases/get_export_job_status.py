from app.application.dto.export_job import ExportJobDTO
from app.domain.ports.job_repository import JobRepository


class GetExportJobStatusUseCase:
    """Возвращает текущее состояние задания на экспорт."""

    def __init__(self, job_repository: JobRepository) -> None:
        self._job_repository = job_repository

    async def execute(self, job_id: str) -> ExportJobDTO | None:
        """Ищет задание и подготавливает DTO для ответа API."""

        job = await self._job_repository.get(job_id)
        if job is None:
            return None

        return ExportJobDTO(
            id=job.id,
            status=job.status,
            source_file_name=job.source_file_name,
            created_at=job.created_at,
            started_at=job.started_at,
            finished_at=job.finished_at,
            error_message=job.error_message,
        )
