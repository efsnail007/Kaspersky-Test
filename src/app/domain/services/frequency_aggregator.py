from collections import Counter
from dataclasses import dataclass
from typing import Iterable, TextIO

from app.domain.entities.word_frequency import WordFrequency
from app.domain.services.text_tokenizer import TextTokenizer
from app.domain.services.word_normalizer import WordNormalizer


@dataclass(slots=True)
class FrequencyAggregationResult:
    """Результат агрегации частот по всему документу."""

    total_lines: int
    frequencies: dict[str, WordFrequency]


@dataclass(slots=True)
class StreamAggregationState:
    """Промежуточное состояние потоковой обработки текста."""

    total_lines: int
    current_line_tokens: Counter[str]
    current_token_chars: list[str]
    has_data_in_current_line: bool


class FrequencyAggregator:
    """Подсчитывает частоту слов по строкам и по всему файлу."""

    DEFAULT_CHUNK_SIZE = 1024 * 1024

    def __init__(
        self,
        word_normalizer: WordNormalizer,
        tokenizer: TextTokenizer | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ) -> None:
        self._word_normalizer = word_normalizer
        self._tokenizer = tokenizer or TextTokenizer()
        self._chunk_size = chunk_size

    def aggregate(self, lines: Iterable[str]) -> FrequencyAggregationResult:
        """Агрегирует статистику из набора строк в памяти."""

        frequencies: dict[str, WordFrequency] = {}
        total_lines = 0

        for total_lines, line in enumerate(lines, start=1):
            self._commit_line(
                raw_token_counter=Counter(self._tokenizer.tokenize(line)),
                line_number=total_lines,
                frequencies=frequencies,
            )

        return FrequencyAggregationResult(
            total_lines=total_lines, frequencies=frequencies
        )

    def aggregate_text_stream(self, reader: TextIO) -> FrequencyAggregationResult:
        """Агрегирует статистику из текстового потока, читая его частями."""

        frequencies: dict[str, WordFrequency] = {}
        state = StreamAggregationState(
            total_lines=0,
            current_line_tokens=Counter(),
            current_token_chars=[],
            has_data_in_current_line=False,
        )

        while chunk := reader.read(self._chunk_size):
            self._process_chunk(chunk=chunk, state=state, frequencies=frequencies)

        self._flush_current_token_to_line(state=state)
        if state.has_data_in_current_line or state.current_line_tokens:
            self._commit_current_line(state=state, frequencies=frequencies)

        return FrequencyAggregationResult(
            total_lines=state.total_lines,
            frequencies=frequencies,
        )

    def _commit_line(
        self,
        raw_token_counter: Counter[str],
        line_number: int,
        frequencies: dict[str, WordFrequency],
    ) -> None:
        line_counter: Counter[str] = Counter()
        normalize = self._word_normalizer.normalize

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
                line_number=line_number,
                count=count,
            )

    def _process_chunk(
        self,
        chunk: str,
        state: StreamAggregationState,
        frequencies: dict[str, WordFrequency],
    ) -> None:
        for char in chunk.lower():
            if char == "\n":
                self._handle_newline(state=state, frequencies=frequencies)
                continue

            if char.isalpha() or (char == "-" and state.current_token_chars):
                self._append_token_char(char=char, state=state)
                continue

            if char != "\r":
                state.has_data_in_current_line = True

            self._handle_separator(state=state)

    def _handle_newline(
        self,
        state: StreamAggregationState,
        frequencies: dict[str, WordFrequency],
    ) -> None:
        self._flush_current_token_to_line(state=state)
        self._commit_current_line(state=state, frequencies=frequencies)

    def _handle_separator(self, state: StreamAggregationState) -> None:
        self._flush_current_token_to_line(state=state)

    @staticmethod
    def _append_token_char(char: str, state: StreamAggregationState) -> None:
        state.current_token_chars.append(char)
        state.has_data_in_current_line = True

    def _commit_current_line(
        self,
        state: StreamAggregationState,
        frequencies: dict[str, WordFrequency],
    ) -> None:
        state.total_lines += 1
        self._commit_line(
            raw_token_counter=state.current_line_tokens,
            line_number=state.total_lines,
            frequencies=frequencies,
        )
        state.current_line_tokens = Counter()
        state.has_data_in_current_line = False

    def _flush_current_token_to_line(
        self,
        state: StreamAggregationState,
    ) -> None:
        if not state.current_token_chars:
            return

        token = "".join(state.current_token_chars).strip("-")
        state.current_token_chars.clear()

        if not token:
            return

        for normalized_token in self._tokenizer.expand_token(token):
            state.current_line_tokens[normalized_token] += 1
