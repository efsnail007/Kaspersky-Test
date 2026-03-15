from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from app.domain.ports.report_writer import ReportWriter
from app.domain.services.frequency_aggregator import (
    FrequencyAggregationResult, FrequencyAggregator)
from app.domain.services.word_normalizer import WordNormalizer
from app.infrastructure.reports.openpyxl_report_writer import \
    OpenpyxlReportWriter


@dataclass(slots=True)
class ProcessReportFileResult:
    aggregation_result: FrequencyAggregationResult
    destination_path: Path


class ProcessReportFileUseCase:
    def __init__(
        self,
        aggregator: FrequencyAggregator,
        report_writer: ReportWriter,
    ) -> None:
        self._aggregator = aggregator
        self._report_writer = report_writer

    def execute(
        self, source_path: Path, destination_path: Path
    ) -> ProcessReportFileResult:
        unique_destination_path = self._build_unique_destination_path(destination_path)

        with source_path.open("r", encoding="utf-8", errors="strict") as source_file:
            aggregation_result = self._aggregator.aggregate_text_stream(source_file)

        self._report_writer.write(
            destination_path=unique_destination_path,
            aggregation_result=aggregation_result,
        )
        return ProcessReportFileResult(
            aggregation_result=aggregation_result,
            destination_path=unique_destination_path,
        )

    @staticmethod
    def _build_unique_destination_path(destination_path: Path) -> Path:
        if not destination_path.exists():
            return destination_path

        suffix = destination_path.suffix or ".xlsx"
        stem = (
            destination_path.stem if destination_path.suffix else destination_path.name
        )
        unique_suffix = uuid4().hex[:8]
        filename = f"{stem}_{unique_suffix}{suffix}"
        return destination_path.with_name(filename)


def build_default_use_case(
    normalizer: WordNormalizer,
    chunk_size: int = FrequencyAggregator.DEFAULT_CHUNK_SIZE,
) -> ProcessReportFileUseCase:
    aggregator = FrequencyAggregator(
        word_normalizer=normalizer,
        chunk_size=chunk_size,
    )
    report_writer = OpenpyxlReportWriter()
    return ProcessReportFileUseCase(aggregator=aggregator, report_writer=report_writer)
