from pathlib import Path

from openpyxl import Workbook

from app.domain.services.frequency_aggregator import FrequencyAggregationResult


class OpenpyxlReportWriter:
    """Записывает результат агрегации в XLSX через openpyxl."""

    MAX_CELL_LENGTH = 32_767

    def write(
        self, destination_path: Path, aggregation_result: FrequencyAggregationResult
    ) -> None:
        """Формирует и сохраняет итоговый Excel-отчет."""

        destination_path.parent.mkdir(parents=True, exist_ok=True)

        workbook = Workbook(write_only=True)
        worksheet = workbook.create_sheet(title="report")
        max_line_count_chunks = self._find_max_line_count_chunks(aggregation_result)
        worksheet.append(
            self._build_header(max_line_count_chunks=max_line_count_chunks)
        )

        for lemma in sorted(aggregation_result.frequencies):
            frequency = aggregation_result.frequencies[lemma]
            worksheet.append(
                [
                    lemma,
                    frequency.total_count,
                    *self._render_line_count_chunks(
                        line_counts=frequency.line_counts,
                        total_lines=aggregation_result.total_lines,
                    ),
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
    def _find_max_line_count_chunks(
        cls, aggregation_result: FrequencyAggregationResult
    ) -> int:
        max_line_count_chunks = 1

        for frequency in aggregation_result.frequencies.values():
            max_line_count_chunks = max(
                max_line_count_chunks,
                cls._count_line_count_chunks(
                    line_counts=frequency.line_counts,
                    total_lines=aggregation_result.total_lines,
                ),
            )

        return max_line_count_chunks

    @classmethod
    def _count_line_count_chunks(
        cls, line_counts: dict[int, int], total_lines: int
    ) -> int:
        chunk_count = sum(
            1
            for _ in cls._iter_line_count_chunk_parts(
                line_counts=line_counts,
                total_lines=total_lines,
            )
        )
        return chunk_count or 1

    @classmethod
    def _render_line_count_chunks(
        cls, line_counts: dict[int, int], total_lines: int
    ) -> list[str]:
        return [
            ",".join(chunk_parts)
            for chunk_parts in cls._iter_line_count_chunk_parts(
                line_counts=line_counts,
                total_lines=total_lines,
            )
        ]

    @classmethod
    def _iter_line_count_chunk_parts(
        cls, line_counts: dict[int, int], total_lines: int
    ):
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
                yield current_chunk_parts
                current_chunk_parts = [token]
                current_chunk_length = len(token)
                continue

            current_chunk_parts.append(token)
            current_chunk_length += additional_length

        if current_chunk_parts:
            yield current_chunk_parts
