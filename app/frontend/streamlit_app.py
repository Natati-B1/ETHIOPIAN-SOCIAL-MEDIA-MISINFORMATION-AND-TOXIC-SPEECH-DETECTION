"""Streamlit interface. All predictions come from the FastAPI backend.

    streamlit run app/frontend/streamlit_app.py
"""

import os

import httpx
import streamlit as st

BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
TITLE = "Ethiopian Social Media Misinformation and Toxic Speech Detection"
LANGUAGE_NAMES = {"amharic": "Amharic", "afaan_oromoo": "Afaan Oromoo"}
TASK_NAMES = {"sentiment": "Sentiment", "hate_speech": "Hate speech", "fake_news": "Fake news"}


@st.cache_data(ttl=15, show_spinner=False)
def fetch_tasks():
    response = httpx.get(f"{BACKEND_URL}/tasks", timeout=10)
    response.raise_for_status()
    return response.json()


def request_prediction(text, language, task):
    """Return (result, error message)."""
    try:
        response = httpx.post(
            f"{BACKEND_URL}/predict",
            json={"text": text, "language": language, "task": task},
            timeout=60,
        )
    except httpx.HTTPError:
        return None, "The prediction service could not be reached. Please try again."
    if response.status_code == 200:
        return response.json(), None
    if response.status_code == 422:
        return None, "Please enter text with at least one letter, up to 5,000 characters."
    if response.status_code == 503:
        return None, f"No model is available: {response.json()['detail']['message']}"
    return None, "The prediction service returned an unexpected error."


def show_result(result):
    st.subheader(f"Prediction: {result['label']}")
    if result["probabilities"]:
        for label, value in sorted(result["probabilities"].items(), key=lambda item: -item[1]):
            st.progress(value, text=f"{label}: {value:.0%}")
    else:
        st.caption("This model gives a label only, without a probability.")
    for message in result["warnings"]:
        st.warning(message)
    st.caption(f"Model: {result['model']} · Macro-F1 on held-out test data: {result['test_macro_f1']:.2f}")


def main():
    st.set_page_config(page_title=TITLE, layout="centered")
    st.title(TITLE)
    st.warning(
        "Predictions are automated estimates, not proof that something is true or false. "
        "Check important claims with trusted sources."
    )

    try:
        tasks = fetch_tasks()
    except httpx.HTTPError:
        st.error(f"The backend is not reachable at {BACKEND_URL}. Start it, then reload this page.")
        st.stop()

    available = {(t["language"], t["task"]) for t in tasks if t["available"]}
    unavailable = [t for t in tasks if not t["available"]]
    if not available:
        st.error("No trained models are available on the server.")
        st.stop()

    languages = [code for code in LANGUAGE_NAMES if any(lang == code for lang, _ in available)]
    left, right = st.columns(2)
    language = left.selectbox("Language", languages, format_func=LANGUAGE_NAMES.get)
    task_options = [code for code in TASK_NAMES if (language, code) in available]
    task = right.selectbox("Task", task_options, format_func=TASK_NAMES.get)

    # A form sends the text together with the click, so typed text is never missed.
    with st.form("analyze"):
        text = st.text_area("Text", height=160, max_chars=5000, placeholder="Paste a post or comment here")
        submitted = st.form_submit_button("Analyze", type="primary")
    if submitted:
        if not text.strip():
            st.info("Enter some text first.")
        else:
            with st.spinner("Analyzing"):
                result, error = request_prediction(text, language, task)
            if error:
                st.error(error)
            else:
                show_result(result)

    if unavailable:
        with st.expander("Unavailable tasks"):
            for item in unavailable:
                name = f"{LANGUAGE_NAMES[item['language']]} {TASK_NAMES[item['task']].lower()}"
                st.markdown(f"**{name}:** {item['reason']}")


main()
