import numpy as np
import pandas as pd
import pytest

from src.data.registry import DATASETS
from src.evaluation.error_analysis import has_negation, slice_report, unseen_word_rate
from src.evaluation.metrics import bootstrap_macro_f1, classification_metrics, single_text_latency
from src.models import train_classical
from src.models.predictor import ModelStore, ModelUnavailableError


def test_metrics_match_a_hand_worked_example():
    result = classification_metrics(["A", "A", "B", "B"], ["A", "B", "B", "B"], ["A", "B"])
    assert result["accuracy"] == 0.75
    assert result["per_class"]["A"]["recall"] == 0.5
    assert result["macro_f1"] == pytest.approx((2 / 3 + 0.8) / 2, abs=1e-4)
    assert result["confusion_matrix"]["rows_true_columns_predicted"] == [[1, 1], [0, 2]]


def test_bootstrap_interval_contains_a_perfect_score():
    assert bootstrap_macro_f1(["A", "B"] * 50, ["A", "B"] * 50, ["A", "B"], samples=50) == [1.0, 1.0]


def test_latency_is_measured():
    result = single_text_latency(lambda texts: texts, ["a", "b", "c"])
    assert result["texts"] == 3 and result["p95_ms"] >= 0


def test_unseen_word_rate_and_negation():
    assert unseen_word_rate("a b c d", {"a", "b"}) == 0.5
    assert unseen_word_rate("", {"a"}) == 0.0
    assert has_negation("አልሄደም", "amharic") and not has_negation("ሄደ", "amharic")
    assert has_negation("inni hin dhufne", "afaan_oromoo")


def test_slice_report_separates_code_switched_rows():
    test = pd.DataFrame({
        "model_text": ["ሰላም", "ሰላም news", "ቀን", "ቀን news"],
        "label": ["A", "B", "A", "B"],
        "code_switched": [False, True, False, True],
    })
    report = slice_report(test, np.array(["A", "A", "A", "B"]), ["ሰላም"], "amharic", ["A", "B"])
    assert report["code_switching"]["code_switched"]["rows"] == 2
    assert report["code_switching"]["code_switched"]["accuracy"] == 0.5
    assert report["code_switching"]["code_switched"]["macro_f1"] is None
    assert "warning" in report["code_switching"]["code_switched"]


def test_store_predicts_with_the_matching_model(store):
    result = store.predict("ጥሩ ጥሩ", "sentiment", "amharic")
    assert result["label"] == "Positive"
    assert sum(result["probabilities"].values()) == pytest.approx(1, abs=0.01)


def test_store_never_uses_the_other_language(store):
    with pytest.raises(ModelUnavailableError):
        store.predict("gaarii", "sentiment", "afaan_oromoo")


def test_blocked_task_explains_why(tmp_path):
    reason = ModelStore(tmp_path).unavailable_reason("fake_news", "afaan_oromoo")
    assert "Rumor" in reason


@pytest.fixture
def toy_training(tmp_path, monkeypatch):
    """Point training at a small artificial dataset in a temporary folder."""
    monkeypatch.setattr(train_classical, "EXPERIMENT_DIR", tmp_path / "experiments")
    monkeypatch.setattr(train_classical, "ARTIFACT_DIR", tmp_path / "models")
    monkeypatch.setattr("src.data.registry.SPLIT_DIR", tmp_path / "splits")
    spec = DATASETS["hate_speech_afaan_oromoo"]
    spec.split_dir.mkdir(parents=True)
    for split, count in (("train", 60), ("validation", 20), ("test", 20)):
        pd.DataFrame({
            "id": [f"{split}{i}" for i in range(count)],
            "text": "unused",
            "model_text": [("hamaa jibba" if i % 2 else "gaarii nagaa") + f" jecha{i % 5}" for i in range(count)],
            "label": ["Hate" if i % 2 else "Free" for i in range(count)],
            "code_switched": False,
        }).to_csv(spec.split_dir / f"{split}.csv", index=False)
    return tmp_path


def test_training_end_to_end_and_no_overwrite(toy_training):
    report = train_classical.train_dataset("hate_speech_afaan_oromoo", "test")
    assert set(report["models"]) == {"logistic_regression", "linear_svm"}
    assert report["models"]["logistic_regression"]["test"]["macro_f1"] == 1.0
    result = ModelStore(toy_training / "models").predict("nagaa gaarii", "hate_speech", "afaan_oromoo")
    assert result["label"] == "Free"
    with pytest.raises(FileExistsError):
        train_classical.train_dataset("hate_speech_afaan_oromoo", "test")
