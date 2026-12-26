"""Build leakage-checked train/validation/test files.

    python -m src.data.prepare            # all usable datasets
    python -m src.data.prepare --dataset sentiment_amharic

Official test sets are kept as published. When a text also appears in the test
set, the training or validation copy is removed, never the test row.
"""

import argparse
import json

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.data.load_raw import load_raw
from src.data.registry import DATASETS, EXPERIMENT_DIR, SPLITS, trainable_keys
from src.data_validation.leakage import (
    conflicting_keys,
    dedup_key,
    near_duplicate_groups,
    near_duplicates_of,
)
from src.preprocessing.code_switching import is_code_switched
from src.preprocessing.text_normalization import preprocess

SEED = 42
COLUMNS = ["id", "text", "model_text", "label", "code_switched"]


def _drop_conflicts_and_duplicates(frame):
    conflicts = frame["key"].isin(conflicting_keys(frame))
    kept = frame[~conflicts]
    unique = kept.drop_duplicates("key")
    return unique, int(conflicts.sum()), len(kept) - len(unique)


def _grouped_split(frame):
    """70/15/15 stratified split that keeps near-copies in the same split."""
    frame = frame.reset_index(drop=True)
    groups = near_duplicate_groups(frame["key"])
    folds = StratifiedGroupKFold(n_splits=20, shuffle=True, random_state=SEED)
    assigned = pd.Series("train", index=frame.index)
    for number, (_, held_out) in enumerate(folds.split(frame, frame["label"], groups)):
        if number < 3:
            assigned.iloc[held_out] = "test"
        elif number < 6:
            assigned.iloc[held_out] = "validation"
    return {split: frame[assigned == split] for split in SPLITS}


def build_splits(raw, language, labels):
    """Return ({split: frame}, statistics) from `text, label, split` rows."""
    frame = raw.copy()
    stats = {"raw_rows": len(frame)}
    unknown = set(frame["label"].dropna()) - set(labels)
    if unknown:
        raise ValueError(f"unexpected labels: {sorted(unknown)}")

    frame["id"] = [f"r{i}" for i in range(len(frame))]
    frame = frame.dropna(subset=["text", "label"])
    frame["model_text"] = [preprocess(t, language) for t in frame["text"]]
    frame["key"] = frame["model_text"].map(dedup_key)
    frame = frame[frame["key"] != ""]
    stats["dropped_empty"] = stats["raw_rows"] - len(frame)

    if frame["split"].isna().all():
        stats["split_method"] = "70/15/15 stratified, near-duplicate grouped, seed 42"
        frame, conflicts, duplicates = _drop_conflicts_and_duplicates(frame)
        stats["dropped_label_conflicts"] = conflicts
        stats["dropped_duplicates"] = duplicates
        parts = _grouped_split(frame)
    else:
        stats["split_method"] = "official split, leakage removed from train and validation"
        parts = {split: frame[frame["split"] == split] for split in SPLITS}
        stats["dropped_label_conflicts"] = stats["dropped_duplicates"] = 0
        for split in ("train", "validation"):
            parts[split], conflicts, duplicates = _drop_conflicts_and_duplicates(parts[split])
            stats["dropped_label_conflicts"] += conflicts
            stats["dropped_duplicates"] += duplicates

    # Final guard for every dataset: nothing in an earlier split may be a copy
    # or near-copy of something in a later one.
    stats["removed_as_leakage"] = {}
    for split, references in (("validation", ["test"]), ("train", ["validation", "test"])):
        reference = pd.concat([parts[name]["key"] for name in references])
        exact = parts[split]["key"].isin(set(reference)).to_numpy()
        leaked = exact | near_duplicates_of(parts[split]["key"], reference)
        stats["removed_as_leakage"][split] = int(leaked.sum())
        parts[split] = parts[split][~leaked]

    stats["splits"] = {}
    for split in SPLITS:
        part = parts[split].copy()
        part["code_switched"] = part["text"].map(is_code_switched)
        parts[split] = part[COLUMNS].reset_index(drop=True)
        stats["splits"][split] = {
            "rows": len(part),
            "labels": {label: int((part["label"] == label).sum()) for label in labels},
            "code_switched_rows": int(part["code_switched"].sum()),
        }
    return parts, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", choices=trainable_keys(), action="append")
    args = parser.parse_args()

    for key in args.dataset or trainable_keys():
        spec = DATASETS[key]
        parts, stats = build_splits(load_raw(key), spec.language, spec.labels)
        spec.split_dir.mkdir(parents=True, exist_ok=True)
        for split, part in parts.items():
            part.to_csv(spec.split_dir / f"{split}.csv", index=False, encoding="utf-8")
        # Counts only, no message text, so this file is safe to publish.
        report = EXPERIMENT_DIR / "data_preparation" / f"{key}.json"
        report.parent.mkdir(parents=True, exist_ok=True)
        payload = {"dataset": key, "source": spec.source, "license": spec.license, **stats}
        report.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
