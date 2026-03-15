from datetime import UTC, datetime
from uuid import uuid4

from app.application.dto.export_job import ExportJobDTO
from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus
from app.domain.ports.binary_file import BinaryFile
from app.domain.ports.file_storage import FileStorage
from app.domain.ports.job_repository import JobRepository
from app.domain.ports.task_dispatcher import TaskDispatcher


class CreateExportJobUseCase:
    """Создает задание на экспорт и ставит его в очередь."""

    def __init__(
        self,
        file_storage: FileStorage,
        job_repository: JobRepository,
        task_dispatcher: TaskDispatcher,
    ) -> None:
        self._file_storage = file_storage
        self._job_repository = job_repository
        self._task_dispatcher = task_dispatcher

    async def execute(
        self,
        source: BinaryFile,
        source_file_name: str,
    ) -> ExportJobDTO:
        """Сохраняет загруженный файл и регистрирует новое задание."""

        job_id = str(uuid4())
        source_file_path = self._file_storage.build_upload_path(
            job_id, source_file_name
        )
        result_file_path = self._file_storage.build_report_path(job_id)
        await self._file_storage.save_upload(
            source=source,
            destination_path=source_file_path,
        )

        job = ExportJob(
            id=job_id,
            source_file_name=source_file_name,
            source_file_path=source_file_path,
            result_file_path=result_file_path,
            status=ExportJobStatus.PENDING,
            created_at=datetime.now(UTC),
        )
        created_job = await self._job_repository.create(job)
        try:
            self._task_dispatcher.dispatch_export_job(job_id)
        except Exception as exc:
            self._file_storage.remove(source_file_path)
            await self._job_repository.update_status(
                job_id,
                ExportJobStatus.FAILED,
                error_message=str(exc),
            )
            raise
        return ExportJobDTO(
            id=created_job.id,
            status=created_job.status,
            source_file_name=created_job.source_file_name,
            created_at=created_job.created_at,
            started_at=created_job.started_at,
            finished_at=created_job.finished_at,
            error_message=created_job.error_message,
        )
