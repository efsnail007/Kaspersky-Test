import pytest

from app.domain.services.text_tokenizer import TextTokenizer


@pytest.mark.parametrize(
    ("text", "expected_tokens"),
    [
        ("Житель, жителем! дом-домом 123 _", ["житель", "жителем", "дом-домом"]),
        ("ЖИТЕЛЬ Жителем ДоМ", ["житель", "жителем", "дом"]),
        ("123 45test test45 _private __ init_", ["test", "test", "private", "init"]),
        (" \n\t ... 123 _ ", []),
        ("word слово mixedСлово", ["word", "слово", "mixedслово"]),
        (
            "-слово слово- semi-structured -- test--case",
            ["слово", "слово", "semi-structured", "test", "case"],
        ),
        ("", []),
        ("---", []),
        ("1 22 333", []),
        ("a", ["a"]),
        ("я", ["я"]),
        ("e-mail", ["e-mail"]),
        ("rock'n'roll", ["rock", "n", "roll"]),
        ("co_operate re_enter", ["co", "operate", "re", "enter"]),
        ("слово\nдругое\r\nтретье", ["слово", "другое", "третье"]),
        ("emoji 😀 слово", ["emoji", "слово"]),
        ("cafe cafe\u0301", ["cafe", "cafe"]),
        ("ООО Ромашка", ["ооо", "ромашка"]),
        ("foo.bar,baz;qux", ["foo", "bar", "baz", "qux"]),
        ("тест—пример", ["тест", "пример"]),
        ("test–case", ["test", "case"]),
        ("  слово\t\tдругое  ", ["слово", "другое"]),
        ("CamelCase mixedUP", ["camelcase", "mixedup"]),
        ("abc123def", ["abc", "def"]),
        ("привет🙂мир", ["привет", "мир"]),
        ("мама-мыла-раму", ["мама", "мыла", "раму"]),
        ("state-of-the-art", ["state", "of", "the", "art"]),
        ("semi-structured", ["semi-structured"]),
    ],
)
def test_tokenizer_handles_edge_cases(text: str, expected_tokens: list[str]) -> None:
    """Проверяет токенизацию смешанных и пограничных входных случаев."""

    tokenizer = TextTokenizer()

    tokens = tokenizer.tokenize(text)

    assert tokens == expected_tokens
