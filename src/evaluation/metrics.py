"""Classification metrics, reported the same way for every model."""

import time

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)


def classification_metrics(y_true, y_pred, labels):
    labels = list(labels)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    return {
        "rows": len(y_true),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0)), 4),
        "per_class": {
            label: {
                "precision": round(float(precision[i]), 4),
                "recall": round(float(recall[i]), 4),
                "f1": round(float(f1[i]), 4),
                "support": int(support[i]),
            }
            for i, label in enumerate(labels)
        },
        "confusion_matrix": {
            "labels": labels,
            "rows_true_columns_predicted": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        },
    }


def bootstrap_macro_f1(y_true, y_pred, labels, samples=1000, seed=42):
    """95% percentile interval for macro-F1, resampling test rows."""
    codes = {label: i for i, label in enumerate(labels)}
    true = np.array([codes[y] for y in y_true])
    pred = np.array([codes[y] for y in y_pred])
    rng = np.random.default_rng(seed)
    size, n = len(labels), len(true)
    scores = []
    for _ in range(samples):
        pick = rng.integers(0, n, n)
        matrix = np.bincount(true[pick] * size + pred[pick], minlength=size * size).reshape(size, size)
        denominator = matrix.sum(axis=0) + matrix.sum(axis=1)
        f1 = np.divide(2 * np.diag(matrix), denominator, out=np.zeros(size), where=denominator > 0)
        scores.append(f1.mean())
    low, high = np.percentile(scores, [2.5, 97.5])
    return [round(float(low), 4), round(float(high), 4)]


def single_text_latency(predict, texts, limit=200):
    """Milliseconds per text when predicting one text at a time."""
    texts = list(texts)[:limit]
    predict(texts[:1])  # warm-up
    times = []
    for text in texts:
        start = time.perf_counter()
        predict([text])
        times.append((time.perf_counter() - start) * 1000)
    return {
        "median_ms": round(float(np.median(times)), 2),
        "p95_ms": round(float(np.percentile(times, 95)), 2),
        "texts": len(times),
    }
