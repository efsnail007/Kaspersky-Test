from pathlib import Path

from app.domain.enums.export_job_status import ExportJobStatus
from app.domain.ports.file_storage import FileStorage
from app.domain.ports.job_repository import JobRepository


class GetExportJobResultUseCase:
    """Возвращает путь к готовому отчету, если он доступен."""

    def __init__(
        self,
        job_repository: JobRepository,
        file_storage: FileStorage,
    ) -> None:
        self._job_repository = job_repository
        self._file_storage = file_storage

    async def execute(self, job_id: str) -> Path | None:
        """Проверяет статус задания и наличие файла результата."""

        job = await self._job_repository.get(job_id)
        if job is None or job.status != ExportJobStatus.DONE:
            return None
        if not self._file_storage.exists(job.result_file_path):
            return None
        return job.result_file_path
