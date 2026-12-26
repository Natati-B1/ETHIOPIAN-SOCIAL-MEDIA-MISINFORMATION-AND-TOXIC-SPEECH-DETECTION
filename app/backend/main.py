"""FastAPI service.

    uvicorn app.backend.main:app --port 8000

Submitted text is never logged or stored.
"""

from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from src.data.registry import DATASETS
from src.models.predictor import ModelStore, ModelUnavailableError
from src.preprocessing.code_switching import analyze_code_switching

MAX_TEXT_LENGTH = 5000
DISCLAIMER = (
    "This is an automated prediction based on writing patterns. It is not proof "
    "that a statement is true or false, and it should not be the only basis for a decision."
)

app = FastAPI(
    title="Ethiopian Social Media Misinformation and Toxic Speech Detection",
    version="1.0.0",
)
_store = ModelStore()


def get_store() -> ModelStore:
    return _store


class PredictRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    language: Literal["amharic", "afaan_oromoo"]
    task: Literal["sentiment", "hate_speech", "fake_news"]

    @field_validator("text")
    @classmethod
    def text_must_contain_letters(cls, value):
        if not any(ch.isalpha() for ch in value):
            raise ValueError("text must contain at least one letter")
        return value


class CodeSwitching(BaseModel):
    is_code_switched: bool
    kinds: list[str]


class PredictResponse(BaseModel):
    task: str
    language: str
    label: str
    probabilities: Optional[dict[str, float]]
    model: str
    test_macro_f1: float
    code_switching: CodeSwitching
    warnings: list[str]
    disclaimer: str


class TaskInfo(BaseModel):
    task: str
    language: str
    labels: list[str]
    available: bool
    reason: Optional[str]
    model: Optional[str]
    test_macro_f1: Optional[float]


def _warnings(analysis, language, task, metadata, probabilities=None):
    messages = []
    # With three classes, a top probability below 50% means the model is unsure.
    if probabilities and max(probabilities.values()) < 0.5:
        messages.append(
            "The model is not confident about this text: no class reached 50%. "
            "Treat the label as uncertain."
        )
    if task == "fake_news":
        messages.append(
            "This model learned the style of collected news posts. It cannot check facts, and "
            "its test score does not apply to short claims or other kinds of text."
        )
    if language == "amharic" and analysis["ethiopic_words"] == 0:
        messages.append("Amharic was selected, but the text has no Fidel script. The result is unreliable.")
    if language == "afaan_oromoo" and analysis["latin_words"] == 0:
        messages.append("Afaan Oromoo was selected, but the text has no Latin script. The result is unreliable.")
    if analysis["is_code_switched"]:
        tested = metadata.get("code_switching_test") or {}
        rows = tested.get("rows", 0)
        messages.append(
            "The text appears to mix languages. The model was not trained specifically for "
            f"code-switching, and only {rows} mixed-language test examples were available."
        )
    return messages


@app.get("/health")
def health(store: ModelStore = Depends(get_store)):
    ready = [s.key for s in DATASETS.values() if store.unavailable_reason(s.task, s.language) is None]
    return {"status": "ok", "models_available": len(ready), "models": ready}


@app.get("/tasks", response_model=list[TaskInfo])
def tasks(store: ModelStore = Depends(get_store)):
    items = []
    for spec in DATASETS.values():
        reason = store.unavailable_reason(spec.task, spec.language)
        metadata = (store.metadata(spec.task, spec.language) if reason is None else None) or {}
        items.append(TaskInfo(
            task=spec.task,
            language=spec.language,
            labels=list(spec.labels),
            available=reason is None,
            reason=reason,
            model=metadata.get("model_name"),
            test_macro_f1=metadata.get("test_macro_f1"),
        ))
    return items


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest, store: ModelStore = Depends(get_store)):
    try:
        result = store.predict(request.text, request.task, request.language)
    except ModelUnavailableError as error:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "model_unavailable",
                "task": request.task,
                "language": request.language,
                "message": str(error),
            },
        ) from error
    analysis = analyze_code_switching(request.text)
    metadata = result["metadata"]
    return PredictResponse(
        task=request.task,
        language=request.language,
        label=result["label"],
        probabilities=result["probabilities"],
        model=metadata["model_name"],
        test_macro_f1=metadata["test_macro_f1"],
        code_switching=CodeSwitching(
            is_code_switched=analysis["is_code_switched"], kinds=analysis["kinds"]
        ),
        warnings=_warnings(
            analysis, request.language, request.task, metadata, result["probabilities"]
        ),
        disclaimer=DISCLAIMER,
    )
