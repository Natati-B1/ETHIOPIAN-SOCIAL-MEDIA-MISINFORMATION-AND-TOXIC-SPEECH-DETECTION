import pytest
from fastapi.testclient import TestClient

from app.backend.main import app, get_store
from src.models.predictor import ModelStore


def body(**changes):
    return {"text": "ጥሩ ቀን", "language": "amharic", "task": "sentiment", **changes}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "models_available": 1, "models": ["sentiment_amharic"]}


def test_tasks_lists_all_six_and_marks_only_real_models(client):
    items = client.get("/tasks").json()
    assert len(items) == 6
    assert [(i["task"], i["language"]) for i in items if i["available"]] == [("sentiment", "amharic")]
    assert all(i["reason"] for i in items if not i["available"])


def test_predict_returns_label_model_and_disclaimer(client):
    result = client.post("/predict", json=body()).json()
    assert result["label"] == "Positive"
    assert result["model"] == "toy_model"
    assert "not proof" in result["disclaimer"]
    assert result["warnings"] == []


def test_predict_warns_about_code_switching(client):
    result = client.post("/predict", json=body(text="ጥሩ breaking news")).json()
    assert result["code_switching"]["is_code_switched"]
    assert any("mix languages" in w and "7" in w for w in result["warnings"])


def test_predict_warns_when_script_does_not_match_language(client):
    result = client.post("/predict", json=body(text="gaarii dha")).json()
    assert any("Fidel" in w for w in result["warnings"])


def test_predict_warns_when_no_class_reaches_half(tmp_path):
    from tests.conftest import save_toy_model

    # Three balanced classes and an unseen word leave every probability near one third.
    save_toy_model(
        tmp_path, "sentiment_amharic", "sentiment", "amharic",
        ["ጥሩ", "መጥፎ", "ቀን"], ["Positive", "Negative", "Neutral"],
    )
    app.dependency_overrides[get_store] = lambda: ModelStore(tmp_path)
    try:
        result = TestClient(app).post("/predict", json=body(text="ሰማይ")).json()
    finally:
        app.dependency_overrides.clear()
    assert max(result["probabilities"].values()) < 0.5
    assert any("not confident" in w for w in result["warnings"])


def test_fake_news_predictions_say_the_model_cannot_check_facts(tmp_path):
    from tests.conftest import save_toy_model

    save_toy_model(tmp_path, "fake_news_amharic", "fake_news", "amharic", ["ዜና አንድ", "ዜና ሁለት"], ["Fake", "Real"])
    app.dependency_overrides[get_store] = lambda: ModelStore(tmp_path)
    try:
        result = TestClient(app).post("/predict", json=body(task="fake_news")).json()
    finally:
        app.dependency_overrides.clear()
    assert any("cannot check facts" in w for w in result["warnings"])


@pytest.mark.parametrize("task, language", [
    ("fake_news", "afaan_oromoo"),
    ("sentiment", "afaan_oromoo"),
    ("hate_speech", "amharic"),
])
def test_unavailable_model_gives_a_clear_503(client, task, language):
    response = client.post("/predict", json=body(task=task, language=language))
    assert response.status_code == 503
    detail = response.json()["detail"]
    assert detail["code"] == "model_unavailable" and detail["message"]


@pytest.mark.parametrize("changes", [
    {"text": ""},
    {"text": "   "},
    {"text": "123 !!!"},
    {"text": "ሀ" * 5001},
    {"language": "english"},
    {"task": "translation"},
])
def test_invalid_input_is_rejected(client, changes):
    assert client.post("/predict", json=body(**changes)).status_code == 422


def test_missing_field_is_rejected(client):
    assert client.post("/predict", json={"text": "ሰላም"}).status_code == 422
