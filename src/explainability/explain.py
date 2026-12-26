"""Explain trained models with SHAP (whole test set) and LIME (single texts).

    python -m src.explainability.explain --run-id v1

SHAP results are aggregated over the test set and limited to words that occur
in several training texts, so no individual post is exposed. LIME output quotes
test posts, so it is written under artifacts/, which Git ignores.
"""

import argparse
import json

import joblib
import numpy as np
import shap
from lime.lime_text import LimeTextExplainer
from scipy.special import softmax

from src.data.registry import ARTIFACT_DIR, DATASETS, EXPERIMENT_DIR, trainable_keys
from src.models.train_classical import WORD_PATTERN, load_splits

SEED = 42
MIN_DOCUMENTS = 20  # a word must be this common before it is published


def class_scores(model, features):
    """Linear decision scores with one column per class."""
    scores = model.decision_function(features)
    return np.column_stack([-scores, scores]) if scores.ndim == 1 else scores


def shap_top_words(pipeline, train, test, top=15, sample=500):
    vectorizer, model = pipeline.named_steps["tfidf"], pipeline.named_steps["classifier"]
    names = vectorizer.get_feature_names_out()
    x_train = vectorizer.transform(train["model_text"])
    rows = test.sample(min(sample, len(test)), random_state=SEED)
    x_test = vectorizer.transform(rows["model_text"])
    picks = np.random.default_rng(SEED).choice(x_train.shape[0], min(50, x_train.shape[0]), replace=False)
    background = x_train[picks]  # small, because shap may convert it to a dense matrix
    explainer = shap.LinearExplainer(model, background)

    document_count = np.asarray((x_train > 0).sum(axis=0)).ravel()
    is_word = np.char.startswith(names.astype(str), "word__")
    allowed = np.flatnonzero(is_word & (document_count >= MIN_DOCUMENTS))

    result = {}
    coefficients = np.atleast_2d(model.coef_)
    means = np.asarray(background.mean(axis=0)).ravel()
    mean_value = np.asarray(x_test.mean(axis=0)).ravel()
    for index, label in enumerate(model.classes_):
        if len(coefficients) == 1:
            weights = coefficients[0] if index == 1 else -coefficients[0]
        else:
            weights = coefficients[index]
        # A linear model's SHAP value is weight * (value - background mean).
        # Averaged over similar data that is close to zero, so words are ranked
        # by weight * mean value: how much each one adds to the class score.
        contribution = weights * mean_value
        order = allowed[np.argsort(-contribution[allowed])][:top]
        result[str(label)] = [
            {
                "word": names[i].removeprefix("word__"),
                "mean_contribution": round(float(contribution[i]), 5),
                "training_texts": int(document_count[i]),
            }
            for i in order if contribution[i] > 0
        ]
    # Check the closed form above against the shap library on real rows.
    check = x_test[:3]
    values = np.asarray(explainer.shap_values(check))
    first = values[..., 0] if values.ndim == 3 else values
    expected = coefficients[0] * (check.toarray() - means)
    return result, round(float(np.abs(first - expected).max()), 6)


def lime_examples(pipeline, test, count=3):
    """Explain correct and wrong predictions for local review only."""
    vectorizer, model = pipeline.named_steps["tfidf"], pipeline.named_steps["classifier"]
    classes = [str(c) for c in model.classes_]

    def probabilities(texts):
        features = vectorizer.transform(texts)
        if hasattr(model, "predict_proba"):
            return model.predict_proba(features)
        return softmax(class_scores(model, features), axis=1)  # ranking only, not calibrated

    explainer = LimeTextExplainer(class_names=classes, split_expression=r"\s+", random_state=SEED)
    predicted = pipeline.predict(test["model_text"])
    correct = predicted == test["label"].to_numpy()
    examples = []
    for outcome, mask in (("correct", correct), ("wrong", ~correct)):
        rows = test[mask]
        for _, row in rows.sample(min(count, len(rows)), random_state=SEED).iterrows():
            explanation = explainer.explain_instance(
                row["model_text"], probabilities, num_features=8, num_samples=1000, top_labels=1
            )
            label = explanation.top_labels[0]
            examples.append({
                "id": row["id"], "outcome": outcome, "true": row["label"], "predicted": classes[label],
                "text": row["model_text"],
                "words": [[word, round(weight, 4)] for word, weight in explanation.as_list(label)],
            })
    return examples


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset", choices=trainable_keys(), action="append")
    args = parser.parse_args()
    for key in args.dataset or trainable_keys():
        out = EXPERIMENT_DIR / "explainability" / args.run_id / f"{key}.json"
        if out.exists():
            raise FileExistsError(f"{out} exists. Use a new --run-id.")
        pipeline = joblib.load(ARTIFACT_DIR / key / "model.joblib")
        data = load_splits(DATASETS[key])
        words, difference = shap_top_words(pipeline, data["train"], data["test"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({
            "dataset": key,
            "method": "Mean linear contribution over up to 500 test texts, words only",
            "minimum_training_texts_per_word": MIN_DOCUMENTS,
            "max_difference_from_shap_library": difference,
            "top_words": words,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        local = ARTIFACT_DIR.parent / "explanations" / args.run_id / f"{key}_lime.json"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(
            json.dumps(lime_examples(pipeline, data["test"]), indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"{key}: SHAP check difference {difference}", flush=True)


if __name__ == "__main__":
    main()
