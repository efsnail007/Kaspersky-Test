from io import StringIO

from app.domain.services.frequency_aggregator import FrequencyAggregator


class StubWordNormalizer:
    def __init__(self, mapping: dict[str, str]) -> None:
        self._mapping = mapping

    def normalize(self, token: str) -> str | None:
        return self._mapping.get(token, token)


def _serialize_frequencies(result) -> dict[str, tuple[int, dict[int, int]]]:
    return {
        lemma: (frequency.total_count, frequency.line_counts)
        for lemma, frequency in sorted(result.frequencies.items())
    }


def test_aggregator_builds_total_and_per_line_counts() -> None:
    """Проверяет агрегацию общих и построчных частот для набора строк."""

    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer(
            {
                "житель": "житель",
                "жителем": "житель",
                "дом": "дом",
                "домом": "дом",
            }
        )
    )

    result = aggregator.aggregate(
        [
            "Житель жителем дом",
            "Домом",
            "",
        ]
    )

    assert result.total_lines == 3
    assert result.frequencies["житель"].total_count == 2
    assert result.frequencies["житель"].line_counts == {1: 2}
    assert result.frequencies["дом"].total_count == 2
    assert result.frequencies["дом"].line_counts == {1: 1, 2: 1}


def test_stream_aggregator_handles_chunk_boundaries_inside_words() -> None:
    """Проверяет корректную сборку токенов, разрезанных границей чанка."""

    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer(
            {
                "житель": "житель",
                "жителем": "житель",
                "дом": "дом",
            }
        ),
        chunk_size=3,
    )

    result = aggregator.aggregate_text_stream(StringIO("жи" "тель жите" "лем\nдо" "м"))

    assert result.total_lines == 2
    assert result.frequencies["житель"].total_count == 2
    assert result.frequencies["житель"].line_counts == {1: 2}
    assert result.frequencies["дом"].total_count == 1
    assert result.frequencies["дом"].line_counts == {2: 1}


def test_stream_aggregator_handles_long_line_without_loading_whole_line() -> None:
    """Проверяет потоковую обработку длинной строки без посимвольных потерь."""

    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer({"semi-structured": "semi-structured"}),
        chunk_size=4,
    )

    result = aggregator.aggregate_text_stream(StringIO("semi-structured " * 3))

    assert result.total_lines == 1
    assert result.frequencies["semi-structured"].total_count == 3
    assert result.frequencies["semi-structured"].line_counts == {1: 3}


def test_stream_aggregator_returns_empty_result_for_empty_input() -> None:
    """Проверяет граничный случай полностью пустого входного потока."""

    aggregator = FrequencyAggregator(word_normalizer=StubWordNormalizer({}))

    result = aggregator.aggregate_text_stream(StringIO(""))

    assert result.total_lines == 0
    assert result.frequencies == {}


def test_stream_aggregator_preserves_blank_and_whitespace_only_lines() -> None:
    """Проверяет учет пустых и состоящих из разделителей строк."""

    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer({"житель": "житель"}),
        chunk_size=2,
    )

    result = aggregator.aggregate_text_stream(StringIO("\n   \nжитель\n\n"))

    assert result.total_lines == 4
    assert result.frequencies["житель"].total_count == 1
    assert result.frequencies["житель"].line_counts == {3: 1}


def test_stream_aggregator_matches_in_memory_aggregation_for_mixed_input() -> None:
    """Сверяет потоковую и обычную агрегацию на смешанном содержимом файла."""

    normalizer = StubWordNormalizer(
        {
            "житель": "житель",
            "жителем": "житель",
            "дом-домом": "дом",
            "semi-structured": "semi-structured",
            "мама": "мама",
            "мыла": "мыть",
            "раму": "рама",
            "abc": "abc",
            "def": "def",
            "test": "test",
            "case": "case",
        }
    )
    lines = [
        "Житель, жителем! дом-домом 123",
        "",
        "semi-structured мама-мыла-раму",
        "abc123def test--case",
    ]
    aggregator = FrequencyAggregator(word_normalizer=normalizer, chunk_size=5)

    in_memory_result = aggregator.aggregate(lines)
    stream_result = aggregator.aggregate_text_stream(StringIO("\r\n".join(lines)))

    assert stream_result.total_lines == len(lines)
    assert stream_result.total_lines == in_memory_result.total_lines
    assert _serialize_frequencies(stream_result) == _serialize_frequencies(
        in_memory_result
    )


def test_stream_aggregator_handles_hyphenated_tokens_across_chunk_boundaries() -> None:
    """Проверяет обработку дефисных слов, разрезанных на нескольких чанках."""

    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer(
            {
                "semi-structured": "semi-structured",
                "state": "state",
                "of": "of",
                "the": "the",
                "art": "art",
            }
        ),
        chunk_size=4,
    )

    result = aggregator.aggregate_text_stream(
        StringIO("semi-structured\nstate-of-the-art")
    )

    assert result.total_lines == 2
    assert result.frequencies["semi-structured"].total_count == 1
    assert result.frequencies["semi-structured"].line_counts == {1: 1}
    assert result.frequencies["state"].line_counts == {2: 1}
    assert result.frequencies["of"].line_counts == {2: 1}
    assert result.frequencies["the"].line_counts == {2: 1}
    assert result.frequencies["art"].line_counts == {2: 1}
