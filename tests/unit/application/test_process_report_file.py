from pathlib import Path

import pytest

from app.application.use_cases.process_report_file import \
    ProcessReportFileUseCase
from app.domain.services.frequency_aggregator import FrequencyAggregationResult


class StubAggregator:
    def aggregate_text_stream(self, lines: object) -> FrequencyAggregationResult:
        return FrequencyAggregationResult(total_lines=1, frequencies={})


class ReadingStubAggregator:
    def aggregate_text_stream(self, lines: object) -> FrequencyAggregationResult:
        lines.read()
        return FrequencyAggregationResult(total_lines=1, frequencies={})


class StubReportWriter:
    def __init__(self) -> None:
        self.destination_paths: list[Path] = []

    def write(
        self, destination_path: Path, aggregation_result: FrequencyAggregationResult
    ) -> None:
        self.destination_paths.append(destination_path)


def test_use_case_generates_unique_destination_filename(tmp_path: Path) -> None:
    """Проверяет генерацию уникального имени, если файл отчета уже существует."""

    source_path = tmp_path / "report.txt"
    source_path.write_text("житель\n", encoding="utf-8")
    existing_destination = tmp_path / "report.xlsx"
    existing_destination.write_text("existing", encoding="utf-8")

    report_writer = StubReportWriter()
    use_case = ProcessReportFileUseCase(
        aggregator=StubAggregator(),
        report_writer=report_writer,
    )

    result = use_case.execute(
        source_path=source_path, destination_path=existing_destination
    )

    assert result.destination_path.parent == tmp_path
    assert result.destination_path.suffix == ".xlsx"
    assert result.destination_path.name.startswith("report_")
    assert report_writer.destination_paths == [result.destination_path]


def test_use_case_fails_on_invalid_utf8_input(tmp_path: Path) -> None:
    """Проверяет ошибку обработки при чтении файла с невалидным UTF-8."""

    source_path = tmp_path / "broken.txt"
    source_path.write_bytes(b"\xff\xfe\xfa")

    use_case = ProcessReportFileUseCase(
        aggregator=ReadingStubAggregator(),
        report_writer=StubReportWriter(),
    )

    with pytest.raises(UnicodeDecodeError):
        use_case.execute(
            source_path=source_path,
            destination_path=tmp_path / "report.xlsx",
        )
