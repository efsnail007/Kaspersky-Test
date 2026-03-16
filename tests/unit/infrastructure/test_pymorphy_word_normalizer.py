import pytest

from app.infrastructure.morphology.pymorphy_word_normalizer import \
    PymorphyWordNormalizer


@pytest.mark.parametrize(
    ("token", "expected_normal_form"),
    [
        ("житель", "житель"),
        ("жителем", "житель"),
        ("жители", "житель"),
        ("дом", "дом"),
        ("дома", "дом"),
        ("домом", "дом"),
        ("люди", "человек"),
        ("человеком", "человек"),
        ("ЖИТЕЛЕМ", "житель"),
        ("ЛЮДИ", "человек"),
        ("ёлка", "ёлка"),
        ("елка", "ёлка"),
        ("ООО", "ооо"),
        ("test", "test"),
        ("E-MAIL", "e-mail"),
        ("semi-structured", "semi-structured"),
        ("123", "123"),
        ("test123", "test123"),
        ("🙂", "🙂"),
        ("", ""),
        ("-", "-"),
        # Pymorphy3 returns the most probable parse for ambiguous tokens.
        ("мыла", "мыло"),
        ("раму", "рама"),
        ("стали", "стать"),
        ("гвозди", "гвоздь"),
        ("стекла", "стекло"),
    ],
)
def test_normalizer_handles_expected_and_edge_case_tokens(
    token: str, expected_normal_form: str
) -> None:
    """Проверяет нормализацию типовых и пограничных токенов."""

    normalizer = PymorphyWordNormalizer()

    normalized = normalizer.normalize(token)

    assert normalized == expected_normal_form
