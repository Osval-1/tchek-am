import pytest

from tchekam.conversations.language import detect_language, explicit_language


@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("hello", "en"),
        ("hi there, is this number safe?", "en"),
        ("Can you automatically choose the language from what I wrote?", "en"),
        ("I want to report a scam", "en"),
        ("Bonjour", "fr"),
        ("Salut, je veux vérifier un numéro", "fr"),
        ("Je voudrais signaler une arnaque", "fr"),
        ("merci beaucoup", "fr"),
        ("How far, wetin dey happen", "pcm"),
        ("Abeg check this number for me", "pcm"),
        ("english please", "en"),
        ("en français", "fr"),
        ("pidgin english", "pcm"),
    ],
)
def test_detects_the_language_someone_writes_in(text, language):
    assert detect_language(text) == language


@pytest.mark.parametrize("text", ["", "   ", "ok", "677123456", "😀", "2", None])
def test_says_nothing_when_the_wording_is_unclear(text):
    assert detect_language(text) is None


def test_a_language_named_twice_is_not_a_choice():
    assert explicit_language("english or français?") is None
