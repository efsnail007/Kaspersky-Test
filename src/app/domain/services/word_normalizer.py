from typing import Protocol


class WordNormalizer(Protocol):
    """Контракт сервиса нормализации словоформ."""

    def normalize(self, token: str) -> str | None: ...
