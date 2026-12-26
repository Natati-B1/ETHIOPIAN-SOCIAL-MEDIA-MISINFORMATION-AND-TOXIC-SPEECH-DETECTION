"""Heuristic code-switching detection for Amharic, Afaan Oromoo and English.

This is a rule-based signal, not a trained language identifier. Script mixing
is reliable for Amharic. Afaan Oromoo and English share the Latin script, so
that pair relies on short word lists and will miss some cases.
"""

import re

from src.preprocessing.text_normalization import UI_TEXT

_TOKEN = re.compile(r"[\u1200-\u137f\u1380-\u139f\u2d80-\u2ddf]+|[A-Za-z']+")
_PLACEHOLDER = re.compile(r"\[(?:url|user|email)\]", re.IGNORECASE)
_NOISE = re.compile(r"(?:https?://|www\.|t\.me/)\S+|(?<!\w)@\w+", re.IGNORECASE)

# Words that are common in one language and are not words in the other.
ENGLISH_WORDS = frozenset(
    "the and is are was were you your this that with for not have has they their "
    "what when who why how from but about because people government news good bad "
    "please thank thanks very will would should can could we our it of to".split()
)
OROMO_WORDS = frozenset(
    "fi kan akka hin ni irra irraa keessa keessatti waan isaa ishee isaan nu nuti "
    "ani ati inni kana sana jira jiru jirti ture yoo garuu malee immoo oromoo oromo "
    "oromiyaa biyya uummata ummata mootummaa hunda baay'ee baayee waaqa galatoomi "
    "maal eenyu yeroo guyyaa har'a bilisummaa nama namni".split()
)


def analyze_code_switching(text: str) -> dict:
    """Count words by script and language hint and flag mixed-language text."""
    text = _PLACEHOLDER.sub(" ", _NOISE.sub(" ", UI_TEXT.sub(" ", text)))
    tokens = _TOKEN.findall(text)
    ethiopic = [t for t in tokens if "\u1200" <= t[0] <= "\u2ddf"]
    latin = [t.strip("'").lower() for t in tokens if t[0].isascii()]
    latin = [t for t in latin if len(t) > 1]
    english = sum(t in ENGLISH_WORDS for t in latin)
    oromo = sum(t in OROMO_WORDS for t in latin)

    kinds = []
    if ethiopic and latin:
        kinds.append("ethiopic_latin")
    if english >= 2 and oromo >= 1:
        kinds.append("oromo_english")

    return {
        "is_code_switched": bool(kinds),
        "kinds": kinds,
        "ethiopic_words": len(ethiopic),
        "latin_words": len(latin),
        "english_hints": english,
        "oromo_hints": oromo,
    }


def is_code_switched(text: str) -> bool:
    return analyze_code_switching(text)["is_code_switched"]
