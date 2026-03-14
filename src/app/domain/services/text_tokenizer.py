import re

WORD_PATTERN = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.UNICODE)


class TextTokenizer:
    def tokenize(self, text: str) -> list[str]:
        tokens = WORD_PATTERN.findall(text.lower())
        normalized_tokens: list[str] = []

        for token in tokens:
            if token.count("-") >= 2:
                normalized_tokens.extend(part for part in token.split("-") if part)
                continue

            normalized_tokens.append(token)

        return normalized_tokens
