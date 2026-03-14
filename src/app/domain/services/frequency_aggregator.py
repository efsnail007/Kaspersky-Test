from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from app.domain.entities.word_frequency import WordFrequency
from app.domain.services.text_tokenizer import TextTokenizer
from app.domain.services.word_normalizer import WordNormalizer


@dataclass(slots=True)
class FrequencyAggregationResult:
    total_lines: int
    frequencies: dict[str, WordFrequency]


class FrequencyAggregator:
    def __init__(
        self,
        word_normalizer: WordNormalizer,
        tokenizer: TextTokenizer | None = None,
    ) -> None:
        self._word_normalizer = word_normalizer
        self._tokenizer = tokenizer or TextTokenizer()

    def aggregate(self, lines: Iterable[str]) -> FrequencyAggregationResult:
        frequencies: dict[str, WordFrequency] = {}
        total_lines = 0
        normalize = self._word_normalizer.normalize
        tokenize = self._tokenizer.tokenize

        for total_lines, line in enumerate(lines, start=1):
            line_counter: Counter[str] = Counter()
            raw_token_counter = Counter(tokenize(line))

            for token, token_count in raw_token_counter.items():
                lemma = normalize(token)
                if lemma:
                    line_counter[lemma] += token_count

            for lemma, count in line_counter.items():
                word_frequency = frequencies.get(lemma)
                if word_frequency is None:
                    word_frequency = WordFrequency(lemma=lemma)
                    frequencies[lemma] = word_frequency

                word_frequency.register_line_occurrences(
                    line_number=total_lines, count=count
                )

        return FrequencyAggregationResult(
            total_lines=total_lines, frequencies=frequencies
        )
