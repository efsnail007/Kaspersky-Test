from typing import Protocol

from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus


class JobRepository(Protocol):
    async def create(self, job: ExportJob) -> ExportJob: ...

    async def get(self, job_id: str) -> ExportJob | None: ...

    async def update_status(
        self,
        job_id: str,
        status: ExportJobStatus,
        *,
        error_message: str | None = None,
    ) -> ExportJob: ...
