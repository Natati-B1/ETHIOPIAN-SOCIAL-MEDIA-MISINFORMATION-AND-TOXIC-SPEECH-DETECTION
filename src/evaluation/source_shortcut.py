"""Measure how much the fake-news model relies on publisher markers.

    python -m src.evaluation.source_shortcut --run-id v2

Compares three things on the same test set: a rule that only checks for a
marker, the normal model, and a model trained with the markers removed.
This is a diagnostic. The served model is not changed.
"""

import argparse
import json
import re

from sklearn.pipeline import Pipeline

from src.data.registry import DATASETS, EXPERIMENT_DIR
from src.evaluation.metrics import bootstrap_macro_f1, classification_metrics
from src.models.train_classical import build_classifiers, build_vectorizer, load_splits

KEY = "fake_news_amharic"
# Outlet names, links and Ethiopian or Gregorian years found in datelines.
MARKERS = re.compile(
    r"ኤፍ\W*ቢ\W*ሲ|ኢ\W*ቢ\W*ሲ|ኢዜአ|\b(?:fbc|etv|ebc|omn|dw|agtn|reuters|getty|epa)\b"
    r"|\[(?:url|user|email)\]|\b20[012]\d\b"
)


def remove_markers(text):
    return " ".join(MARKERS.sub(" ", text).split())


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    out = EXPERIMENT_DIR / "diagnostics" / args.run_id / "fake_news_source_shortcut.json"
    if out.exists():
        raise FileExistsError(f"{out} exists. Use a new --run-id.")

    data, labels = load_splits(DATASETS[KEY]), DATASETS[KEY].labels
    train, test = data["train"], data["test"]
    has_marker = {name: part["model_text"].str.contains(MARKERS) for name, part in data.items()}

    def evaluate(predicted):
        result = classification_metrics(test["label"], predicted, labels)
        result["macro_f1_95ci"] = bootstrap_macro_f1(test["label"], predicted, labels)
        return result

    def fit_and_score(transform):
        model = Pipeline([("tfidf", build_vectorizer()), ("classifier", build_classifiers(0.3)["linear_svm"])])
        model.fit(train["model_text"].map(transform), train["label"])
        return evaluate(model.predict(test["model_text"].map(transform)))

    report = {
        "dataset": KEY,
        "marker_rate_by_class_in_training": has_marker["train"].groupby(train["label"]).mean().round(4).to_dict(),
        "rule_marker_means_real": evaluate(has_marker["test"].map({True: "Real", False: "Fake"}).tolist()),
        "linear_svm_normal": fit_and_score(lambda text: text),
        "linear_svm_markers_removed": fit_and_score(remove_markers),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("marker rate", report["marker_rate_by_class_in_training"])
    for name in ("rule_marker_means_real", "linear_svm_normal", "linear_svm_markers_removed"):
        print(name, report[name]["accuracy"], report[name]["macro_f1"], report[name]["macro_f1_95ci"])


if __name__ == "__main__":
    main()
