"""Shared fixtures. All text here is artificial and written for the tests."""

import json

import joblib
import pytest
from fastapi.testclient import TestClient
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from app.backend.main import app, get_store
from src.models.predictor import ModelStore


def save_toy_model(folder, key, task, language, texts, labels):
    model = make_pipeline(TfidfVectorizer(token_pattern=r"\S+"), LogisticRegression()).fit(texts, labels)
    target = folder / key
    target.mkdir(parents=True)
    joblib.dump(model, target / "model.joblib")
    metadata = {
        "dataset": key, "task": task, "language": language, "labels": sorted(set(labels)),
        "model_name": "toy_model", "run_id": "test", "test_macro_f1": 0.5,
        "code_switching_test": {"rows": 7},
    }
    (target / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")


@pytest.fixture
def store(tmp_path):
    """Only Amharic sentiment is available in this store."""
    save_toy_model(
        tmp_path, "sentiment_amharic", "sentiment", "amharic",
        ["ጥሩ ቀን", "ጥሩ ስራ", "መጥፎ ቀን", "መጥፎ ስራ", "ቀን", "ስራ"],
        ["Positive", "Positive", "Negative", "Negative", "Neutral", "Neutral"],
    )
    return ModelStore(tmp_path)


@pytest.fixture
def client(store):
    app.dependency_overrides[get_store] = lambda: store
    yield TestClient(app)
    app.dependency_overrides.clear()
