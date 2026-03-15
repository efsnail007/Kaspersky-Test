from app.application.dto.export_job import ExportJobDTO
from app.domain.enums.export_job_status import ExportJobStatus
from app.domain.ports.job_repository import JobRepository


class GetExportJobStatusUseCase:
    def __init__(self, job_repository: JobRepository) -> None:
        self._job_repository = job_repository

    async def execute(self, job_id: str) -> ExportJobDTO | None:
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
            download_url=(
                f"/public/report/export/{job.id}/download"
                if job.status == ExportJobStatus.DONE
                else None
            ),
        )
