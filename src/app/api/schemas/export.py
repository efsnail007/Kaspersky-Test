from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.application.dto.export_job import ExportJobDTO
from app.domain.enums.export_job_status import ExportJobStatus


class ExportJobResponse(BaseModel):
    """Схема ответа API со сведениями о задании на экспорт."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    status: ExportJobStatus
    source_file_name: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None
    download_url: str | None

    @classmethod
    def from_dto(cls, dto: ExportJobDTO) -> "ExportJobResponse":
        """Строит API-ответ из DTO слоя приложения."""

        return cls(
            id=dto.id,
            status=dto.status,
            source_file_name=dto.source_file_name,
            created_at=dto.created_at,
            started_at=dto.started_at,
            finished_at=dto.finished_at,
            error_message=dto.error_message,
            download_url=(
                f"/public/report/export/{dto.id}/download"
                if dto.status == ExportJobStatus.DONE
                else None
            ),
        )
