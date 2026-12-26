import pandas as pd
import pytest

from src.data.load_raw import load_raw
from src.data.prepare import COLUMNS, build_splits
from src.data.registry import DATASETS, SPLITS, get_spec, trainable_keys
from src.data_validation.leakage import (
    conflicting_keys,
    dedup_key,
    near_duplicate_groups,
    near_duplicates_of,
)

LABELS = ("Hate", "Free")


def make_rows(count, split=None):
    rows = [
        {"text": f"jecha{i} barreeffama{i} lakkoofsa{i}", "label": LABELS[i % 2], "split": split}
        for i in range(count)
    ]
    return pd.DataFrame(rows)


def test_registry_covers_all_six_tasks():
    assert len(DATASETS) == 6
    assert "fake_news_afaan_oromoo" not in trainable_keys()


def test_every_dataset_records_source_and_license():
    assert all(spec.source and spec.license for spec in DATASETS.values())


def test_unknown_task_is_rejected():
    with pytest.raises(KeyError):
        get_spec("translation", "amharic")


def test_blocked_dataset_cannot_be_loaded():
    with pytest.raises(ValueError):
        load_raw("fake_news_afaan_oromoo")


def test_oromo_sentiment_never_reads_the_mislabeled_english_train_file(monkeypatch, tmp_path):
    requested = []

    def fake_download(url, path, sha256=None):
        requested.append(url)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("tweet\tlabel\nakkam jirta\tpositive\n", encoding="utf-8")
        return path

    monkeypatch.setattr("src.data.load_raw.RAW_DIR", tmp_path)
    monkeypatch.setattr("src.data.load_raw._download", fake_download)
    frame = load_raw("sentiment_afaan_oromoo")
    assert [url.rsplit("/", 1)[1] for url in requested] == ["dev.tsv", "test.tsv"]
    assert frame["split"].isna().all() and set(frame["label"]) == {"Positive"}


def test_dedup_key_ignores_punctuation_and_placeholders():
    assert dedup_key("[user] ሰላም, ዓለም! [url]") == dedup_key("ሰላም ዓለም")


def test_conflicting_labels_are_found():
    frame = pd.DataFrame({"key": ["a", "a", "b", "b"], "label": ["Hate", "Free", "Hate", "Hate"]})
    assert conflicting_keys(frame) == {"a"}


def test_near_duplicates_share_a_group():
    base = " ".join(f"w{i}" for i in range(30))
    groups = near_duplicate_groups([base, base + " extra", "something else entirely"])
    assert groups[0] == groups[1] != groups[2]


def test_near_duplicates_of_reference():
    base = " ".join(f"w{i}" for i in range(30))
    assert near_duplicates_of([base, "other words"], [base + " extra"]).tolist() == [True, False]
    assert near_duplicates_of(["a"], []).tolist() == [False]


def test_generated_splits_are_disjoint_and_keep_original_text():
    raw = make_rows(400)
    parts, stats = build_splits(raw, "afaan_oromoo", LABELS)
    keys = [set(parts[s]["model_text"]) for s in SPLITS]
    assert not (keys[0] & keys[1] or keys[0] & keys[2] or keys[1] & keys[2])
    assert sum(len(p) for p in parts.values()) == 400
    assert all(list(p.columns) == COLUMNS for p in parts.values())
    assert set(parts["train"]["text"]) <= set(raw["text"])
    assert set(parts["test"]["label"]) == set(LABELS)
    assert stats["dropped_duplicates"] == 0


def test_splits_are_reproducible():
    first, _ = build_splits(make_rows(200), "afaan_oromoo", LABELS)
    second, _ = build_splits(make_rows(200), "afaan_oromoo", LABELS)
    assert first["test"]["id"].tolist() == second["test"]["id"].tolist()


def test_official_test_rows_stay_and_leaks_leave_training():
    train, validation, test = make_rows(20, "train"), make_rows(4, "validation"), make_rows(3, "test")
    validation["text"] = [f"qofa{i} addaa{i}" for i in range(4)]
    parts, stats = build_splits(pd.concat([train, validation, test], ignore_index=True), "afaan_oromoo", LABELS)
    assert len(parts["test"]) == 3
    assert len(parts["train"]) == 17
    assert stats["removed_as_leakage"] == {"validation": 0, "train": 3}


def test_unexpected_label_is_rejected():
    raw = make_rows(10)
    raw.loc[0, "label"] = "Rumor"
    with pytest.raises(ValueError, match="Rumor"):
        build_splits(raw, "afaan_oromoo", LABELS)
