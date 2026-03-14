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

