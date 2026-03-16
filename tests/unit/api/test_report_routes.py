from datetime import datetime

from fastapi.testclient import TestClient

from app.api.dependencies import get_create_export_job_use_case
from app.application.dto.export_job import ExportJobDTO
from app.domain.enums.export_job_status import ExportJobStatus
from app.main import app


class StubCreateExportJobUseCase:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def execute(self, source, source_file_name: str) -> ExportJobDTO:
        payload = await source.read()
        self.calls.append((source_file_name, payload.decode("utf-8")))
        await source.seek(0)
        return ExportJobDTO(
            id="job-1",
            status=ExportJobStatus.PENDING,
            source_file_name=source_file_name,
            created_at=datetime(2026, 1, 1),
            started_at=None,
            finished_at=None,
            error_message=None,
        )


def test_create_export_job_accepts_valid_utf8_text_file() -> None:
    """Проверяет успешное создание job для валидного UTF-8 файла."""

    stub_use_case = StubCreateExportJobUseCase()
    app.dependency_overrides[get_create_export_job_use_case] = lambda: stub_use_case

    with TestClient(app) as client:
        response = client.post(
            "/public/report/export",
            files={"file": ("report.txt", "Привет\nмир".encode("utf-8"), "text/plain")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 202
    assert stub_use_case.calls == [("report.txt", "Привет\nмир")]


def test_create_export_job_rejects_invalid_utf8_file() -> None:
    """Проверяет возврат 400 для файла с невалидной UTF-8 кодировкой."""

    stub_use_case = StubCreateExportJobUseCase()
    app.dependency_overrides[get_create_export_job_use_case] = lambda: stub_use_case

    with TestClient(app) as client:
        response = client.post(
            "/public/report/export",
            files={"file": ("report.txt", b"\xff\xfe\xfd", "text/plain")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Uploaded file must be a valid UTF-8 text file"
    }
    assert stub_use_case.calls == []
