from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from app.domain.enums.export_job_status import ExportJobStatus


@dataclass(slots=True)
class ExportJob:
    """Доменная сущность задания на экспорт отчета."""

    id: str
    source_file_name: str
    source_file_path: Path
    result_file_path: Path
    status: ExportJobStatus
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    error_message: str | None = None
