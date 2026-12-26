"""Text normalization shared by training and inference.

The original text is never modified in place. Callers keep it and store the
output of these functions separately.
"""

import re
import unicodedata

# Final mapping from notebooks/03_amharic_fake_news_tokenization.ipynb.
# ዓ becomes ኣ, and ኣ itself is left unchanged.
FIDEL_HOMOPHONES = {
    "ሐ": "ሀ", "ሑ": "ሁ", "ሒ": "ሂ", "ሓ": "ሃ", "ሔ": "ሄ", "ሕ": "ህ", "ሖ": "ሆ",
    "ኀ": "ሀ", "ኁ": "ሁ", "ኂ": "ሂ", "ኃ": "ሃ", "ኄ": "ሄ", "ኅ": "ህ", "ኆ": "ሆ",
    "ሠ": "ሰ", "ሡ": "ሱ", "ሢ": "ሲ", "ሣ": "ሳ", "ሤ": "ሴ", "ሥ": "ስ", "ሦ": "ሶ",
    "ዐ": "አ", "ዑ": "ኡ", "ዒ": "ኢ", "ዓ": "ኣ", "ዔ": "ኤ", "ዕ": "እ", "ዖ": "ኦ",
}
_FIDEL_TABLE = str.maketrans(FIDEL_HOMOPHONES)

# Qubee writes the glottal stop (hudhaa) with an apostrophe, typed many ways.
_APOSTROPHES = re.compile("[\u2018\u2019\u02bc\u02bb\u0060\u00b4\u2032]")
_URL = re.compile(r"(?:https?://|www\.|t\.me/)\S+", re.IGNORECASE)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_MENTION = re.compile(r"(?<!\w)@\w+")
_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
# Facebook button text copied along with posts. In the fake-news data it is far
# more common in Real posts, so a model could use it instead of the content.
UI_TEXT = re.compile(r"\b(?:see\s+more|continue\s+reading)\b", re.IGNORECASE)
_WHITESPACE = re.compile(r"\s+")
# Double letters are meaningful in Qubee, so runs of 3+ are cut to 2, not 1.
_LATIN_ELONGATION = re.compile(r"([A-Za-z])\1{2,}")

SUPPORTED_LANGUAGES = ("amharic", "afaan_oromoo")


def _cp1252_char(byte: int) -> str:
    try:
        return bytes([byte]).decode("cp1252")
    except UnicodeDecodeError:  # five bytes are undefined in cp1252
        return chr(byte)


_BYTE_CHARS = {_cp1252_char(b): b for b in range(0x80, 0x100)}


def _char_class(first: int, last: int) -> str:
    return "[" + "".join(re.escape(c) for c, b in _BYTE_CHARS.items() if first <= b <= last) + "]"


_CONTINUATION = _char_class(0x80, 0xBF)
_MOJIBAKE = re.compile(
    f"{_char_class(0xC2, 0xDF)}{_CONTINUATION}"
    f"|{_char_class(0xE0, 0xEF)}{_CONTINUATION}{{2}}"
    f"|{_char_class(0xF0, 0xF4)}{_CONTINUATION}{{3}}"
)


def _decode_mojibake(match: re.Match) -> str:
    try:
        return bytes(_BYTE_CHARS[c] for c in match.group()).decode("utf-8")
    except UnicodeDecodeError:
        return match.group()


def repair_mojibake(text: str) -> str:
    """Undo UTF-8 text that was wrongly read as Windows-1252, up to 4 times.

    In the Afaan Oromoo hate-speech data this damage is almost only found in
    "Free" posts, so leaving it in would give the label away.
    """
    for _ in range(4):
        repaired = _MOJIBAKE.sub(_decode_mojibake, text)
        if repaired == text:
            break
        text = repaired
    return text


def clean_common(text: str) -> str:
    """Repair encoding, normalize Unicode and whitespace, mask links, emails
    and handles, and drop website button text."""
    text = unicodedata.normalize("NFC", repair_mojibake(text))
    text = _INVISIBLE.sub("", text)
    text = UI_TEXT.sub(" ", text)
    text = _URL.sub(" [url] ", text)
    text = _EMAIL.sub(" [email] ", text)
    text = _MENTION.sub(" [user] ", text)
    return _WHITESPACE.sub(" ", text).strip()


def normalize_fidel(text: str) -> str:
    """Merge Amharic homophone letters into one form."""
    return text.translate(_FIDEL_TABLE)


def normalize_qubee(text: str) -> str:
    """Unify apostrophes, quotes, dashes and case, and shorten expressive
    letter repetition."""
    text = _APOSTROPHES.sub("'", text)
    text = re.sub("[\u201c\u201d]", '"', text)
    text = re.sub("[\u2013\u2014]", "-", text)
    text = _LATIN_ELONGATION.sub(r"\1\1", text)
    return text.lower()


def preprocess(text: str, language: str) -> str:
    """Return model-ready text. Code-switched words are always preserved."""
    if not isinstance(text, str):
        raise TypeError(f"text must be a string, got {type(text).__name__}")
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"unsupported language: {language!r}")
    text = clean_common(text)
    if language == "amharic":
        # Lowercasing only affects embedded Latin words; Fidel has no case.
        return normalize_fidel(text).lower()
    return normalize_qubee(text)
