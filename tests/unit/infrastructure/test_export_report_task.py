import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.domain.entities.export_job import ExportJob
from app.domain.enums.export_job_status import ExportJobStatus
from app.infrastructure.tasks import export_report_task


class StubRepository:
    def __init__(self, job: ExportJob) -> None:
        self.job = job
        self.update_calls: list[dict[str, object]] = []

    async def get(self, job_id: str) -> ExportJob | None:
        return self.job

    async def update_status(
        self,
        job_id: str,
        status: ExportJobStatus,
        *,
        error_message: str | None = None,
        result_file_path: Path | None = None,
    ) -> ExportJob:
        self.update_calls.append(
            {
                "job_id": job_id,
                "status": status,
                "error_message": error_message,
                "result_file_path": result_file_path,
            }
        )
        return self.job


def test_process_export_job_persists_actual_result_path(
    monkeypatch, tmp_path: Path
) -> None:
    """Проверяет сохранение фактического пути к сгенерированному отчету."""

    job = ExportJob(
        id="job-1",
        source_file_name="report.txt",
        source_file_path=tmp_path / "source.txt",
        result_file_path=tmp_path / "report.xlsx",
        status=ExportJobStatus.PENDING,
        created_at=SimpleNamespace(),
    )
    repository = StubRepository(job)
    actual_result_path = tmp_path / "report_2.xlsx"

    @asynccontextmanager
    async def stub_session_local():
        yield object()

    monkeypatch.setattr(export_report_task, "SessionLocal", stub_session_local)
    monkeypatch.setattr(
        export_report_task, "PostgresJobRepository", lambda session: repository
    )
    monkeypatch.setattr(
        export_report_task,
        "build_process_report_file_use_case",
        lambda: SimpleNamespace(
            execute=lambda source_path, destination_path: SimpleNamespace(
                destination_path=actual_result_path
            )
        ),
    )

    asyncio.run(export_report_task._process_export_job("job-1"))

    assert repository.update_calls == [
        {
            "job_id": "job-1",
            "status": ExportJobStatus.PROCESSING,
            "error_message": None,
            "result_file_path": None,
        },
        {
            "job_id": "job-1",
            "status": ExportJobStatus.DONE,
            "error_message": None,
            "result_file_path": actual_result_path,
        },
    ]


def test_process_export_job_does_not_mask_missing_job_error(monkeypatch) -> None:
    """Проверяет, что отсутствие job не скрывается дополнительным обновлением статуса."""

    repository = StubRepository(job=None)

    @asynccontextmanager
    async def stub_session_local():
        yield object()

    monkeypatch.setattr(export_report_task, "SessionLocal", stub_session_local)
    monkeypatch.setattr(
        export_report_task, "PostgresJobRepository", lambda session: repository
    )

    with pytest.raises(KeyError, match="Export job missing-job was not found"):
        asyncio.run(export_report_task._process_export_job("missing-job"))

    assert repository.update_calls == []
