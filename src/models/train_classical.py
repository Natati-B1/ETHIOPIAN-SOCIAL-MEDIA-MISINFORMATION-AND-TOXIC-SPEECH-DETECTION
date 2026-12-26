"""Train TF-IDF + Logistic Regression and TF-IDF + Linear SVM.

    python -m src.models.train_classical --run-id v1

TF-IDF is fitted on training text only. The regularization strength and the
served model are both chosen on validation macro-F1. The test set is scored
once per finished model and never used for a choice.
"""

import argparse
import json
import platform
import time
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from src.data.registry import ARTIFACT_DIR, DATASETS, EXPERIMENT_DIR, SPLITS, trainable_keys
from src.evaluation.error_analysis import slice_report
from src.evaluation.metrics import bootstrap_macro_f1, classification_metrics, single_text_latency

SEED = 42
C_GRID = (0.1, 0.3, 1.0, 3.0, 10.0)
# Keeps Fidel and Qubee words whole, including the Qubee apostrophe.
WORD_PATTERN = r"(?u)[^\W_]+(?:'[^\W_]+)*"


def build_vectorizer():
    return FeatureUnion([
        ("word", TfidfVectorizer(
            token_pattern=WORD_PATTERN, ngram_range=(1, 2), min_df=2,
            max_features=100_000, sublinear_tf=True, lowercase=False, dtype=np.float32,
        )),
        ("char", TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 5), min_df=3,
            max_features=150_000, sublinear_tf=True, lowercase=False, dtype=np.float32,
        )),
    ])


def build_classifiers(c):
    return {
        "logistic_regression": LogisticRegression(
            C=c, class_weight="balanced", max_iter=2000, random_state=SEED
        ),
        "linear_svm": LinearSVC(C=c, class_weight="balanced", max_iter=5000, random_state=SEED),
    }


def load_splits(spec):
    frames = {}
    for split in SPLITS:
        path = spec.split_dir / f"{split}.csv"
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing. Run: python -m src.data.prepare")
        frames[split] = pd.read_csv(path, keep_default_na=False, dtype={"code_switched": bool})
    return frames


def train_dataset(key, run_id):
    spec = DATASETS[key]
    report_path = EXPERIMENT_DIR / "classical" / run_id / f"{key}.json"
    if report_path.exists():
        raise FileExistsError(f"{report_path} exists. Use a new --run-id to keep earlier results.")
    data = load_splits(spec)
    train, validation, test = (data[s] for s in SPLITS)
    labels = spec.labels

    vectorizer = build_vectorizer()
    x_train = vectorizer.fit_transform(train["model_text"])
    x_validation = vectorizer.transform(validation["model_text"])

    results, pipelines = {}, {}
    for name in build_classifiers(1.0):
        search, best = {}, None
        started = time.perf_counter()
        for c in C_GRID:
            model = build_classifiers(c)[name].fit(x_train, train["label"])
            predicted = model.predict(x_validation)
            score = f1_score(validation["label"], predicted, average="macro")
            search[str(c)] = round(float(score), 4)
            if best is None or score > best[0]:
                best = (score, c, model, predicted)
        seconds = time.perf_counter() - started
        _, c, model, validation_pred = best
        pipeline = Pipeline([("tfidf", vectorizer), ("classifier", model)])
        test_pred = pipeline.predict(test["model_text"])
        pipelines[name] = pipeline
        results[name] = {
            "selected_C": c,
            "validation_macro_f1_by_C": search,
            "search_seconds": round(seconds, 1),
            "validation": classification_metrics(validation["label"], validation_pred, labels),
            "test": classification_metrics(test["label"], test_pred, labels),
            "test_macro_f1_95ci": bootstrap_macro_f1(test["label"], test_pred, labels),
            "latency": single_text_latency(pipeline.predict, test["model_text"]),
            "test_slices": slice_report(test, test_pred, train["model_text"], spec.language, labels),
        }
        print(f"{key:26} {name:20} C={c:<5} val={results[name]['validation']['macro_f1']:.4f} "
              f"test={results[name]['test']['macro_f1']:.4f}", flush=True)

    dummy = DummyClassifier(strategy="most_frequent").fit(np.zeros((len(train), 1)), train["label"])
    majority = classification_metrics(test["label"], dummy.predict(np.zeros((len(test), 1))), labels)
    served = max(results, key=lambda name: results[name]["validation"]["macro_f1"])

    report = {
        "dataset": key,
        "run_id": run_id,
        "status": "trained and evaluated",
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed": SEED,
        "source": spec.source,
        "license": spec.license,
        "rows": {split: len(data[split]) for split in SPLITS},
        "features": int(x_train.shape[1]),
        "environment": {
            "python": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "device": "cpu",
        },
        "selected_by_validation": served,
        "majority_class_test": {k: majority[k] for k in ("accuracy", "macro_f1")},
        "models": results,
    }

    model_dir = ARTIFACT_DIR / key
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipelines[served], model_dir / "model.joblib", compress=3)
    metadata = {
        "dataset": key,
        "task": spec.task,
        "language": spec.language,
        "labels": list(labels),
        "model_name": f"tfidf_{served}",
        "run_id": run_id,
        "source": spec.source,
        "test_accuracy": results[served]["test"]["accuracy"],
        "test_macro_f1": results[served]["test"]["macro_f1"],
        "code_switching_test": results[served]["test_slices"]["code_switching"]["code_switched"],
    }
    (model_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset", choices=trainable_keys(), action="append")
    args = parser.parse_args()
    for key in args.dataset or trainable_keys():
        train_dataset(key, args.run_id)


if __name__ == "__main__":
    main()
