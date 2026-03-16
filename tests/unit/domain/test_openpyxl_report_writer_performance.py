from app.domain.entities.word_frequency import WordFrequency
from app.domain.services.frequency_aggregator import FrequencyAggregationResult
from app.infrastructure.reports.openpyxl_report_writer import \
    OpenpyxlReportWriter


def test_write_renders_line_count_chunks_once_per_row(tmp_path, monkeypatch) -> None:
    """Проверяет, что counts для строки отчета вычисляются один раз."""

    writer = OpenpyxlReportWriter()
    result = FrequencyAggregationResult(
        total_lines=3,
        frequencies={
            "alpha": WordFrequency(lemma="alpha", total_count=1, line_counts={1: 1}),
            "beta": WordFrequency(lemma="beta", total_count=2, line_counts={2: 2}),
        },
    )
    call_count = 0
    original = OpenpyxlReportWriter._render_line_count_chunks

    def counting_render(line_counts, total_lines):
        nonlocal call_count
        call_count += 1
        return original(line_counts=line_counts, total_lines=total_lines)

    monkeypatch.setattr(
        OpenpyxlReportWriter,
        "_render_line_count_chunks",
        classmethod(
            lambda cls, line_counts, total_lines: counting_render(
                line_counts, total_lines
            )
        ),
    )

    writer.write(tmp_path / "report.xlsx", result)

    assert call_count == 2
