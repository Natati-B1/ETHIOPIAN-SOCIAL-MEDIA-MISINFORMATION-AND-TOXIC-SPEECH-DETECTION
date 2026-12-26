"""Single source of truth for tasks, labels and dataset provenance.

The API, training code and reports all read from here, so a task cannot be
advertised in one place and blocked in another.
"""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
SPLIT_DIR = ROOT / "data" / "processed" / "model_ready"
ARTIFACT_DIR = ROOT / "artifacts" / "models"
EXPERIMENT_DIR = ROOT / "experiments"

SPLITS = ("train", "validation", "test")
TASKS = ("sentiment", "hate_speech", "fake_news")
LANGUAGES = ("amharic", "afaan_oromoo")


@dataclass(frozen=True)
class DatasetSpec:
    task: str
    language: str
    labels: tuple
    source: str
    license: str
    trainable: bool
    note: str = ""

    @property
    def key(self) -> str:
        return f"{self.task}_{self.language}"

    @property
    def split_dir(self) -> Path:
        return SPLIT_DIR / self.key


_SPECS = (
    DatasetSpec(
        "sentiment", "amharic", ("Negative", "Neutral", "Positive"),
        "AfriSenti, masakhane/afrisenti (amh), revision eb42667d",
        "Card metadata says CC BY-NC-SA 2.0; card text says CC BY 4.0. "
        "The stricter non-commercial terms are followed.",
        True,
    ),
    DatasetSpec(
        "sentiment", "afaan_oromoo", ("Negative", "Neutral", "Positive"),
        "AfriSenti, masakhane/afrisenti (orm dev and test files, re-split), revision eb42667d",
        "Card metadata says CC BY-NC-SA 2.0; card text says CC BY 4.0. "
        "The stricter non-commercial terms are followed.",
        True,
        "The published orm train file is actually the English training set, so it is "
        "not used. Results are not comparable with the AfriSenti benchmark. The "
        "10,005-comment GitHub corpus is not used because it has no license.",
    ),
    DatasetSpec(
        "hate_speech", "amharic", ("Hate", "Normal", "Offensive"),
        "Ayele et al. (RANLP 2023), uhhlt/amharichatespeechranlp, revision af6f5d11",
        "No license stated by the authors. Local academic use only; "
        "neither the data nor the trained model is redistributed.",
        True,
    ),
    DatasetSpec(
        "hate_speech", "afaan_oromoo", ("Hate", "Free"),
        "Sherif, Mendeley Data, DOI 10.17632/r2vwjw5rbx.1",
        "CC BY 4.0",
        True,
    ),
    DatasetSpec(
        "fake_news", "amharic", ("Fake", "Real"),
        "Hailu, M. (2024), via erKrishna26/Amharic-language-FakeNews-detection "
        "(identical file, Git blob df3db2cc)",
        "MIT in the redistributing repository; no license found from the original author.",
        True,
        "How the Fake/Real labels were verified is not documented.",
    ),
    DatasetSpec(
        "fake_news", "afaan_oromoo", ("Fake", "Real"),
        "None", "Not applicable", False,
        "No dataset with verified Fake/Real labels was found. Available data is "
        "labeled Rumor/Non-Rumor, which is not the same as Fake/Real.",
    ),
)

DATASETS = {spec.key: spec for spec in _SPECS}


def get_spec(task: str, language: str) -> DatasetSpec:
    try:
        return DATASETS[f"{task}_{language}"]
    except KeyError:
        raise KeyError(f"unknown task/language: {task}/{language}") from None


def trainable_keys() -> list:
    return [key for key, spec in DATASETS.items() if spec.trainable]
