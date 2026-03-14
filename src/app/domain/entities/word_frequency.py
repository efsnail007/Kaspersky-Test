from dataclasses import dataclass, field


@dataclass(slots=True)
class WordFrequency:
    lemma: str
    total_count: int = 0
    line_counts: dict[int, int] = field(default_factory=dict)

    def register_line_occurrences(self, line_number: int, count: int) -> None:
        if count <= 0:
            return

        self.total_count += count
        self.line_counts[line_number] = self.line_counts.get(line_number, 0) + count
