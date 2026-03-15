from typing import Protocol
from pathlib import Path

from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus


class JobRepository(Protocol):
    """Контракт репозитория заданий на экспорт."""

    async def create(self, job: ExportJob) -> ExportJob: ...

    async def get(self, job_id: str) -> ExportJob | None: ...

    async def update_status(
        self,
        job_id: str,
        status: ExportJobStatus,
        *,
        error_message: str | None = None,
        result_file_path: Path | None = None,
    ) -> ExportJob: ...
