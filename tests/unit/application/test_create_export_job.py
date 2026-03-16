import asyncio
from pathlib import Path

import pytest

from app.application.use_cases.create_export_job import CreateExportJobUseCase
from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus


class StubBinaryFile:
    async def read(self, size: int = -1) -> bytes:
        return b""

    async def close(self) -> None:
        return None


class StubFileStorage:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.saved_uploads: list[tuple[object, Path]] = []
        self.removed_paths: list[Path] = []

    def build_upload_path(self, job_id: str, original_filename: str) -> Path:
        return self.root / f"{job_id}_{original_filename}"

    def build_report_path(self, job_id: str) -> Path:
        return self.root / f"{job_id}.xlsx"

    async def save_upload(self, source: object, destination_path: Path) -> None:
        self.saved_uploads.append((source, destination_path))

    def exists(self, path: Path) -> bool:
        return True

    def remove(self, path: Path) -> None:
        self.removed_paths.append(path)


class StubJobRepository:
    def __init__(self) -> None:
        self.created_jobs: list[ExportJob] = []
        self.updated_statuses: list[dict[str, object]] = []

    async def create(self, job: ExportJob) -> ExportJob:
        self.created_jobs.append(job)
        return job

    async def get(self, job_id: str) -> ExportJob | None:
        return None

    async def update_status(
        self,
        job_id: str,
        status: ExportJobStatus,
        *,
        error_message: str | None = None,
        result_file_path: Path | None = None,
    ) -> ExportJob:
        self.updated_statuses.append(
            {
                "job_id": job_id,
                "status": status,
                "error_message": error_message,
                "result_file_path": result_file_path,
            }
        )
        job = self.created_jobs[-1]
        job.status = status
        job.error_message = error_message
        return job


class FailingTaskDispatcher:
    def dispatch_export_job(self, job_id: str) -> None:
        raise RuntimeError("broker unavailable")


def test_create_export_job_marks_job_failed_when_dispatch_fails(tmp_path: Path) -> None:
    """Проверяет перевод job в failed при ошибке отправки в очередь."""

    file_storage = StubFileStorage(tmp_path)
    job_repository = StubJobRepository()
    use_case = CreateExportJobUseCase(
        file_storage=file_storage,
        job_repository=job_repository,
        task_dispatcher=FailingTaskDispatcher(),
    )

    with pytest.raises(RuntimeError, match="broker unavailable"):
        asyncio.run(
            use_case.execute(
                source=StubBinaryFile(),
                source_file_name="report.txt",
            )
        )

    created_job = job_repository.created_jobs[0]
    assert file_storage.removed_paths == [created_job.source_file_path]
    assert job_repository.updated_statuses == [
        {
            "job_id": created_job.id,
            "status": ExportJobStatus.FAILED,
            "error_message": "broker unavailable",
            "result_file_path": None,
        }
    ]
