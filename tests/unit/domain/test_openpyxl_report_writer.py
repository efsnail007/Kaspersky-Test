from app.infrastructure.reports.openpyxl_report_writer import \
    OpenpyxlReportWriter


def test_render_line_count_chunks_expands_missing_values_with_zero() -> None:
    """Проверяет заполнение пропущенных строк нулями при рендеринге counts."""

    rendered = OpenpyxlReportWriter._render_line_count_chunks(
        line_counts={2: 1, 4: 2},
        total_lines=4,
    )

    assert rendered == ["0,1,0,2"]


def test_render_line_count_chunks_splits_long_values_into_adjacent_cells() -> None:
    """Проверяет разбиение длинной строки counts на соседние ячейки."""

    original_limit = OpenpyxlReportWriter.MAX_CELL_LENGTH
    OpenpyxlReportWriter.MAX_CELL_LENGTH = 5

    try:
        rendered = OpenpyxlReportWriter._render_line_count_chunks(
            line_counts={2: 12, 4: 3},
            total_lines=4,
        )
    finally:
        OpenpyxlReportWriter.MAX_CELL_LENGTH = original_limit

    assert rendered == ["0,12", "0,3"]
