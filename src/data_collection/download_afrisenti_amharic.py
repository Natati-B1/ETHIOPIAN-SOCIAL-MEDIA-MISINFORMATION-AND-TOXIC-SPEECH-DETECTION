"""Download the audited AfriSenti Amharic source splits.

The revision is pinned for reproducibility. Raw tweet files should remain
outside public Git until redistribution permissions are clarified.
"""

from pathlib import Path
import shutil

import pandas as pd
from huggingface_hub import hf_hub_download


REPO_ID = "masakhane/afrisenti"
REPO_TYPE = "dataset"
CONFIG = "amh"
REVISION = "eb42667d2e83d0081864767b47681fbaf00144fb"

EXPECTED_ROWS = {
    "train": 5984,
    "dev": 1497,
    "test": 1999,
}

OUTPUT_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "raw"
    / "sentiment"
    / "amharic"
)


def validate_tsv(path: Path, expected_rows: int) -> None:
    """Check the source split schema and audited record count."""
    frame = pd.read_csv(path, sep="\t")

    required_columns = {"tweet", "label"}
    missing = required_columns.difference(frame.columns)

    if missing:
        raise ValueError(
            f"{path.name}: missing required columns: {sorted(missing)}"
        )

    if len(frame) != expected_rows:
        raise ValueError(
            f"{path.name}: expected {expected_rows} rows, "
            f"found {len(frame)}"
        )

    if frame["tweet"].isna().any() or frame["label"].isna().any():
        raise ValueError(f"{path.name}: missing tweet or label values")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for split, expected_rows in EXPECTED_ROWS.items():
        filename = f"data/{CONFIG}/{split}.tsv"
        target = OUTPUT_DIR / f"amharic_{'validation' if split == 'dev' else split}_raw.tsv"

        if target.exists():
            print(f"Keeping existing file: {target.name}")
            validate_tsv(target, expected_rows)
            continue

        cached_file = hf_hub_download(
            repo_id=REPO_ID,
            repo_type=REPO_TYPE,
            filename=filename,
            revision=REVISION,
        )

        shutil.copy2(cached_file, target)
        validate_tsv(target, expected_rows)

        print(f"Downloaded and validated: {target.name}")

    print("All Amharic AfriSenti splits passed validation.")


if __name__ == "__main__":
    main()
