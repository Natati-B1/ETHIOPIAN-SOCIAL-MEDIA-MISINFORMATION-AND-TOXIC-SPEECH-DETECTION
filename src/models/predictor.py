"""Load trained models and run predictions."""

import json
import threading
from pathlib import Path

import joblib

from src.data.registry import ARTIFACT_DIR, get_spec
from src.preprocessing.text_normalization import preprocess


class ModelUnavailableError(RuntimeError):
    """No trained model exists for the requested task and language."""


class ModelStore:
    """Loads each model on first use and keeps it in memory.

    Models are looked up by task *and* language, so one language's model can
    never answer for the other.
    """

    def __init__(self, artifact_dir=ARTIFACT_DIR):
        self._dir = Path(artifact_dir)
        self._models = {}
        self._lock = threading.Lock()

    def _paths(self, spec):
        folder = self._dir / spec.key
        return folder / "model.joblib", folder / "metadata.json"

    def unavailable_reason(self, task, language):
        """Return why a model cannot be used, or None when it is ready."""
        spec = get_spec(task, language)
        if not spec.trainable:
            return spec.note
        if not all(path.exists() for path in self._paths(spec)):
            return "The model has not been trained on this machine."
        return None

    def metadata(self, task, language):
        _, path = self._paths(get_spec(task, language))
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    def _load(self, task, language):
        reason = self.unavailable_reason(task, language)
        if reason:
            raise ModelUnavailableError(reason)
        spec = get_spec(task, language)
        with self._lock:
            if spec.key not in self._models:
                metadata = self.metadata(task, language)
                if (metadata["task"], metadata["language"]) != (task, language):
                    raise ModelUnavailableError("Model metadata does not match the request.")
                model = joblib.load(self._paths(spec)[0])
                self._models[spec.key] = (model, metadata)
            return self._models[spec.key]

    def predict(self, text, task, language):
        model, metadata = self._load(task, language)
        model_text = preprocess(text, language)
        label = str(model.predict([model_text])[0])
        probabilities = None
        if hasattr(model, "predict_proba"):
            row = model.predict_proba([model_text])[0]
            probabilities = {str(c): round(float(p), 4) for c, p in zip(model.classes_, row)}
        return {"label": label, "probabilities": probabilities, "metadata": metadata}
