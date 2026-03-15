from functools import lru_cache

import pymorphy3

from app.domain.services.word_normalizer import WordNormalizer


class PymorphyWordNormalizer(WordNormalizer):
    """Нормализует слова до лемм с помощью `pymorphy3`."""

    def __init__(self) -> None:
        self._morph = pymorphy3.MorphAnalyzer()

    def normalize(self, token: str) -> str | None:
        """Возвращает нормальную форму слова или `None`."""

        return self._normalize_cached(token)

    @lru_cache(maxsize=50_000)
    def _normalize_cached(self, token: str) -> str | None:
        parsed = self._morph.parse(token)
        if not parsed:
            return None
        return parsed[0].normal_form
