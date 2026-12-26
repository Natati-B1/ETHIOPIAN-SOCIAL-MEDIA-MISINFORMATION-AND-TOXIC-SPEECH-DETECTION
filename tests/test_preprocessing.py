import pytest

from src.preprocessing.amharic_normalization import normalize_amharic_text
from src.preprocessing.code_switching import analyze_code_switching, is_code_switched
from src.preprocessing.text_normalization import (
    clean_common,
    normalize_fidel,
    normalize_qubee,
    preprocess,
    repair_mojibake,
)


@pytest.mark.parametrize("source, expected", [
    ("ሐኀ", "ሀሀ"),
    ("ሠላም", "ሰላም"),
    ("ዐይን", "አይን"),
    ("ዓለም", "ኣለም"),
    ("ኣ", "ኣ"),
])
def test_fidel_homophones(source, expected):
    assert normalize_fidel(source) == expected


def test_fidel_normalization_is_idempotent():
    once = normalize_fidel("ሐሠዐዓኀ")
    assert normalize_fidel(once) == once


@pytest.mark.parametrize("mark", ["\u2019", "\u2018", "\u02bc", "`", "\u00b4"])
def test_qubee_apostrophes_are_unified(mark):
    assert normalize_qubee(f"re{mark}ee") == "re'ee"


@pytest.mark.parametrize("times", [1, 2, 3])
def test_garbled_apostrophes_are_repaired(times):
    garbled = "re\u2019ee"
    for _ in range(times):
        garbled = garbled.encode("utf-8").decode("cp1252")
    assert repair_mojibake(garbled) == "re\u2019ee"
    assert preprocess(garbled, "afaan_oromoo") == "re'ee"


@pytest.mark.parametrize("text", ["ሰላም ዓለም", "re\u2019ee", "caf\u00e9", "\u201cnagaa\u201d", "plain text"])
def test_correct_text_is_not_changed_by_the_repair(text):
    assert repair_mojibake(text) == text


def test_qubee_keeps_double_letters_and_trims_elongation():
    assert normalize_qubee("Gaarii") == "gaarii"
    assert normalize_qubee("gaariiiii") == "gaarii"


def test_links_handles_and_emails_are_masked():
    cleaned = clean_common("ሰላም @someone https://example.com a.b@example.com t.me/channel")
    assert cleaned == "ሰላም [user] [url] [email] [url]"


def test_whitespace_and_invisible_characters_are_cleaned():
    assert clean_common("  ሰላም\u200b \n\t ዓለም ") == "ሰላም ዓለም"


def test_website_button_text_is_removed_and_is_not_code_switching():
    assert preprocess("ሰላም ዓለም... See More", "amharic") == "ሰላም ኣለም..."
    assert not is_code_switched("ሰላም ዓለም See More")
    assert is_code_switched("ሰላም ዓለም see the news")


def test_code_switched_words_survive_preprocessing():
    assert preprocess("ይህ Breaking News ነው", "amharic") == "ይህ breaking news ነው"
    assert "ሰላም" in preprocess("Akkam ሰላም jirta", "afaan_oromoo")


def test_preprocess_rejects_bad_input():
    with pytest.raises(TypeError):
        preprocess(None, "amharic")
    with pytest.raises(ValueError):
        preprocess("hello", "english")


def test_original_team_function_is_unchanged():
    assert normalize_amharic_text("  ሰላም   ዓለም ") == "ሰላም ዓለም"
    assert normalize_amharic_text(None) is None


def test_code_switching_amharic_latin():
    result = analyze_code_switching("ይህ breaking news ነው")
    assert result["is_code_switched"] and result["kinds"] == ["ethiopic_latin"]


def test_code_switching_oromo_english():
    assert "oromo_english" in analyze_code_switching("oduun kun the news is akka gaarii")["kinds"]


@pytest.mark.parametrize("text", [
    "ሰላም ዓለም",
    "Akkam jirta nagaa",
    "ሰላም @username https://example.com",
    "ሰላም [user] [url]",
    "",
])
def test_single_language_text_is_not_flagged(text):
    assert not is_code_switched(text)
