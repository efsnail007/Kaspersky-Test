import re

WORD_PATTERN = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.UNICODE)


class TextTokenizer:
    """Разбивает текст на токены с учетом дефисных слов."""

    def tokenize(self, text: str) -> list[str]:
        """Извлекает токены из строки и нормализует составные формы."""

        tokens = WORD_PATTERN.findall(text.lower())
        normalized_tokens: list[str] = []

        for token in tokens:
            normalized_tokens.extend(self.expand_token(token))

        return normalized_tokens

    @staticmethod
    def expand_token(token: str) -> list[str]:
        """Разворачивает слова с несколькими дефисами в отдельные токены."""

        if token.count("-") >= 2:
            return [part for part in token.split("-") if part]

        return [token]
