from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domain.enums.export_job_status import ExportJobStatus


class ExportJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: ExportJobStatus
    source_file_name: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None
    download_url: str | None
