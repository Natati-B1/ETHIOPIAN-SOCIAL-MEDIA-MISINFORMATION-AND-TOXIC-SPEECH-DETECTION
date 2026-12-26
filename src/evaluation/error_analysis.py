"""Break test results down by code-switching, morphology and length.

All output is aggregate. No message text is written.
"""

import re

import numpy as np
from sklearn.metrics import f1_score

_WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
# Surface patterns only. These are approximations, not a morphological parser.
_AMHARIC_NEGATION = re.compile(r"\b(?:አይ|አል|አት|አን)\w+ም\b|\bአይደለ\w*|\bየለ\w*")
_OROMO_NEGATION = re.compile(r"\bhin\s?\w+|\bmiti\b|\bmalee\b")


def words(text):
    return _WORD.findall(text)


def has_negation(text, language):
    pattern = _AMHARIC_NEGATION if language == "amharic" else _OROMO_NEGATION
    return bool(pattern.search(text))


def unseen_word_rate(text, vocabulary):
    tokens = words(text)
    return sum(t not in vocabulary for t in tokens) / len(tokens) if tokens else 0.0


def _slice(mask, y_true, y_pred, labels):
    count = int(mask.sum())
    if count == 0:
        return {"rows": 0}
    true, pred = y_true[mask], y_pred[mask]
    result = {"rows": count, "accuracy": round(float((true == pred).mean()), 4)}
    if set(true) == set(labels):
        result["macro_f1"] = round(
            float(f1_score(true, pred, labels=list(labels), average="macro", zero_division=0)), 4
        )
    else:
        result["macro_f1"] = None  # a class is missing, so the average would mislead
    if count < 100:
        result["warning"] = "fewer than 100 rows; treat as indicative only"
    return result


def slice_report(test, predictions, train_texts, language, labels):
    y_true, y_pred = test["label"].to_numpy(), np.asarray(predictions)
    texts = test["model_text"].tolist()
    vocabulary = {w for text in train_texts for w in words(text)}

    switched = test["code_switched"].to_numpy(dtype=bool)
    negated = np.array([has_negation(t, language) for t in texts])
    unseen = np.array([unseen_word_rate(t, vocabulary) for t in texts])
    lengths = np.array([len(words(t)) for t in texts])
    short, long = np.quantile(lengths, [1 / 3, 2 / 3])

    masks = {
        "code_switching": {"code_switched": switched, "single_language": ~switched},
        "negation_pattern": {"present": negated, "absent": ~negated},
        "unseen_word_rate": {
            "0-10%": unseen <= 0.1,
            "10-30%": (unseen > 0.1) & (unseen <= 0.3),
            "over_30%": unseen > 0.3,
        },
        "length_in_words": {
            f"up_to_{short:.0f}": lengths <= short,
            f"up_to_{long:.0f}": (lengths > short) & (lengths <= long),
            f"over_{long:.0f}": lengths > long,
        },
    }
    report = {
        group: {name: _slice(mask, y_true, y_pred, labels) for name, mask in parts.items()}
        for group, parts in masks.items()
    }
    report["mean_unseen_word_rate"] = {
        "correct": round(float(unseen[y_true == y_pred].mean()), 4) if (y_true == y_pred).any() else None,
        "wrong": round(float(unseen[y_true != y_pred].mean()), 4) if (y_true != y_pred).any() else None,
    }
    return report
