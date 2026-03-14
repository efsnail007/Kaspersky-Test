from typing import Protocol


class WordNormalizer(Protocol):
    def normalize(self, token: str) -> str | None: ...
