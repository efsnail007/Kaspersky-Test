from pathlib import Path
from typing import Protocol

from app.domain.services.frequency_aggregator import FrequencyAggregationResult


class ReportWriter(Protocol):
    def write(
        self,
        destination_path: Path,
        aggregation_result: FrequencyAggregationResult,
    ) -> None:
        ...
