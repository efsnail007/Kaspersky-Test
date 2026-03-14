from io import StringIO

from app.domain.services.frequency_aggregator import FrequencyAggregator


class StubWordNormalizer:
    def __init__(self, mapping: dict[str, str]) -> None:
        self._mapping = mapping

    def normalize(self, token: str) -> str | None:
        return self._mapping.get(token, token)


def test_aggregator_builds_total_and_per_line_counts() -> None:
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
    aggregator = FrequencyAggregator(
        word_normalizer=StubWordNormalizer({"semi-structured": "semi-structured"}),
        chunk_size=4,
    )

    result = aggregator.aggregate_text_stream(StringIO("semi-structured " * 3))

    assert result.total_lines == 1
    assert result.frequencies["semi-structured"].total_count == 3
    assert result.frequencies["semi-structured"].line_counts == {1: 3}
