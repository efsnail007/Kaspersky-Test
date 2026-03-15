from pathlib import Path
from typing import Protocol

from app.domain.services.frequency_aggregator import FrequencyAggregationResult


class ReportWriter(Protocol):
    """Контракт записи агрегированных данных в отчет."""

    def write(
        self,
        destination_path: Path,
        aggregation_result: FrequencyAggregationResult,
    ) -> None: ...
