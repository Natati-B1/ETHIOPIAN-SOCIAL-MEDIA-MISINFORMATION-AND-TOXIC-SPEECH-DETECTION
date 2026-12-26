"""Runs the Streamlit page with a fake backend."""

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from src.data.registry import ROOT

PAGE = str(ROOT / "app" / "frontend" / "streamlit_app.py")
TASKS = [
    {"task": "sentiment", "language": "amharic", "available": True, "reason": None},
    {"task": "fake_news", "language": "afaan_oromoo", "available": False, "reason": "No verified data."},
]
RESULT = {
    "label": "Positive", "probabilities": {"Positive": 0.8, "Negative": 0.2}, "model": "toy_model",
    "test_macro_f1": 0.5, "warnings": ["The text appears to mix languages."],
}


def respond(status, payload):
    return httpx.Response(status, json=payload, request=httpx.Request("GET", "http://test"))


@pytest.fixture
def page(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: respond(200, TASKS))
    monkeypatch.setattr(httpx, "post", lambda *a, **k: respond(200, RESULT))
    yield AppTest.from_file(PAGE, default_timeout=30)
    import streamlit as st
    st.cache_data.clear()


def test_only_available_models_are_offered(page):
    page.run()
    assert not page.exception
    assert page.title[0].value == "Ethiopian Social Media Misinformation and Toxic Speech Detection"
    assert page.selectbox[0].options == ["Amharic"]
    assert page.selectbox[1].options == ["Sentiment"]
    assert any("not proof" in w.value for w in page.warning)
    assert any("No verified data." in m.value for m in page.markdown)


def test_prediction_and_warnings_are_shown(page):
    page.run()
    page.text_area[0].input("ሰላም")
    page.button[0].click().run()
    assert page.subheader[0].value == "Prediction: Positive"
    assert any("mix languages" in w.value for w in page.warning)


def test_empty_text_is_not_sent(page):
    page.run()
    page.button[0].click().run()
    assert page.info[0].value == "Enter some text first."


def test_backend_down_shows_an_error(monkeypatch):
    def fail(*args, **kwargs):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(httpx, "get", fail)
    page = AppTest.from_file(PAGE, default_timeout=30).run()
    assert not page.exception
    assert "not reachable" in page.error[0].value
