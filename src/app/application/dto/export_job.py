from dataclasses import dataclass
from datetime import datetime

from app.domain.enums.export_job_status import ExportJobStatus


@dataclass(slots=True)
class ExportJobDTO:
    """DTO со статусом задания для слоя приложения и API."""

    id: str
    status: ExportJobStatus
    source_file_name: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None
