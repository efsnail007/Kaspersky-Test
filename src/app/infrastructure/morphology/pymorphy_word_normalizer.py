from functools import lru_cache

from app.domain.services.word_normalizer import WordNormalizer

try:
    import pymorphy3
except ImportError:  # pragma: no cover - exercised only when dependency is missing.
    pymorphy3 = None


class PymorphyWordNormalizer(WordNormalizer):
    def __init__(self) -> None:
        if pymorphy3 is None:
            raise RuntimeError("pymorphy3 is required to use PymorphyWordNormalizer")

        self._morph = pymorphy3.MorphAnalyzer()

    def normalize(self, token: str) -> str | None:
        return self._normalize_cached(token)

    @lru_cache(maxsize=50_000)
    def _normalize_cached(self, token: str) -> str | None:
        parsed = self._morph.parse(token)
        if not parsed:
            return None
        return parsed[0].normal_form
