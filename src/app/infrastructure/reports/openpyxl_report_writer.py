from pathlib import Path

from app.domain.services.frequency_aggregator import FrequencyAggregationResult

try:
    from openpyxl import Workbook
except ImportError:  # pragma: no cover - exercised only when dependency is missing.
    Workbook = None


class OpenpyxlReportWriter:
    MAX_CELL_LENGTH = 32_767

    def write(
        self, destination_path: Path, aggregation_result: FrequencyAggregationResult
    ) -> None:
        if Workbook is None:
            raise RuntimeError("openpyxl is required to write xlsx reports")

        destination_path.parent.mkdir(parents=True, exist_ok=True)

        workbook = Workbook(write_only=True)
        worksheet = workbook.create_sheet(title="report")
        max_line_count_chunks = self._get_max_line_count_chunks(
            aggregation_result=aggregation_result
        )
        worksheet.append(
            self._build_header(max_line_count_chunks=max_line_count_chunks)
        )

        for lemma in sorted(aggregation_result.frequencies):
            frequency = aggregation_result.frequencies[lemma]
            line_count_chunks = self._render_line_count_chunks(
                line_counts=frequency.line_counts,
                total_lines=aggregation_result.total_lines,
            )
            worksheet.append(
                [
                    lemma,
                    frequency.total_count,
                    *line_count_chunks,
                ]
            )

        workbook.save(destination_path)

    @classmethod
    def _build_header(cls, max_line_count_chunks: int) -> list[str]:
        header = [
            "словоформа",
            "кол-во данной словоформы во всём документе",
            "кол-во словоформ в каждой строке",
        ]

        for chunk_number in range(2, max_line_count_chunks + 1):
            header.append(
                f"продолжение кол-ва словоформ в каждой строке {chunk_number}"
            )

        return header

    @classmethod
    def _get_max_line_count_chunks(
        cls, aggregation_result: FrequencyAggregationResult
    ) -> int:
        max_chunks = 1

        for frequency in aggregation_result.frequencies.values():
            max_chunks = max(
                max_chunks,
                len(
                    cls._render_line_count_chunks(
                        line_counts=frequency.line_counts,
                        total_lines=aggregation_result.total_lines,
                    )
                ),
            )

        return max_chunks

    @classmethod
    def _render_line_count_chunks(
        cls, line_counts: dict[int, int], total_lines: int
    ) -> list[str]:
        chunks: list[str] = []
        current_chunk_parts: list[str] = []
        current_chunk_length = 0

        for line_number in range(1, total_lines + 1):
            token = str(line_counts.get(line_number, 0))
            additional_length = (
                len(token) if not current_chunk_parts else len(token) + 1
            )

            if (
                current_chunk_parts
                and current_chunk_length + additional_length > cls.MAX_CELL_LENGTH
            ):
                chunks.append(",".join(current_chunk_parts))
                current_chunk_parts = [token]
                current_chunk_length = len(token)
                continue

            current_chunk_parts.append(token)
            current_chunk_length += additional_length

        if current_chunk_parts:
            chunks.append(",".join(current_chunk_parts))

        return chunks
