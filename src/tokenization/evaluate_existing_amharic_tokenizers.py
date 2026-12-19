"""Evaluate existing Amharic sentiment tokenizers without training.

The tokenizer JSON files are loaded as-is. WordPiece receives an in-memory
decoder only when its saved JSON has no decoder, matching the documented
evaluation procedure. The saved tokenizer files are never modified.

Keep tokenized CSV outputs in controlled storage until dataset
redistribution permissions are clarified.
"""

import argparse
import json
from pathlib import Path

import pandas as pd
from tokenizers import Tokenizer, decoders


SPLITS = ("train", "validation", "test")
VOCAB_SIZES = (8000, 12000, 16000)


def load_tokenizer(path: Path, tokenizer_type: str) -> Tokenizer:
    """Load an existing tokenizer JSON without training."""
    tokenizer = Tokenizer.from_file(str(path))

    if tokenizer_type == "wordpiece" and tokenizer.decoder is None:
        tokenizer.decoder = decoders.WordPiece(
            prefix="##",
            cleanup=False,
        )

    return tokenizer


def evaluate_one(
    tokenizer: Tokenizer,
    tokenizer_type: str,
    vocab_size: int,
    split: str,
    input_path: Path,
    output_dir: Path,
) -> dict:
    """Tokenize one split and return aggregate evaluation metrics."""
    frame = pd.read_csv(input_path)

    required = {"tweet", "normalized_tweet", "label"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(
            f"{input_path}: missing required columns {sorted(missing)}"
        )

    if frame["normalized_tweet"].isna().any():
        raise ValueError(f"{input_path}: missing normalized text")

    unknown_id = tokenizer.token_to_id("[UNK]")

    tokenized_rows = []
    token_counts = []
    unknown_count = 0
    texts_with_unknown = 0
    exact_matches = 0

    for row in frame.itertuples(index=False):
        text = row.normalized_tweet
        encoding = tokenizer.encode(text)

        tokens = encoding.tokens
        ids = encoding.ids
        decoded = tokenizer.decode(ids, skip_special_tokens=True)

        row_unknowns = (
            sum(token_id == unknown_id for token_id in ids)
            if unknown_id is not None else 0
        )

        unknown_count += row_unknowns
        if row_unknowns:
            texts_with_unknown += 1

        if decoded == text:
            exact_matches += 1

        token_counts.append(len(tokens))

        tokenized_rows.append({
            "tweet": row.tweet,
            "normalized_tweet": text,
            "label": row.label,
            "tokens": json.dumps(tokens, ensure_ascii=False),
            "input_ids": json.dumps(ids),
        })

    total_tokens = sum(token_counts)
    total_texts = len(frame)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = (
        output_dir
        / f"amharic_{split}_{tokenizer_type}_{vocab_size}.csv"
    )
    pd.DataFrame(tokenized_rows).to_csv(
        output_file,
        index=False,
        encoding="utf-8",
    )

    return {
        "split": split,
        "tokenizer": f"{tokenizer_type}_{vocab_size}",
        "vocabulary_size": vocab_size,
        "texts": total_texts,
        "average_tokens_per_text": (
            total_tokens / total_texts if total_texts else 0
        ),
        "median_tokens_per_text": (
            float(pd.Series(token_counts).median())
            if token_counts else 0
        ),
        "total_tokens": total_tokens,
        "unknown_tokens": unknown_count,
        "unknown_token_rate_percent": (
            unknown_count / total_tokens * 100 if total_tokens else 0
        ),
        "texts_with_unknown_tokens": texts_with_unknown,
        "exact_roundtrip_matches": exact_matches,
        "roundtrip_accuracy_percent": (
            exact_matches / total_texts * 100 if total_texts else 0
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate existing Amharic BPE and WordPiece tokenizers."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        required=True,
        help="Directory containing normalized train, validation and test CSVs.",
    )
    parser.add_argument(
        "--tokenizer-dir",
        type=Path,
        required=True,
        help="Stage 3 tokenizers directory containing bpe/ and "
             "wordpiece_whitespace_split/.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Local directory for tokenized CSVs and evaluation results.",
    )
    args = parser.parse_args()

    tokenizer_paths = {
        ("bpe", size): (
            args.tokenizer_dir / "bpe" / "amharic"
            / f"bpe_vocab_{size}.json"
        )
        for size in VOCAB_SIZES
    }
    tokenizer_paths.update({
        ("wordpiece", size): (
            args.tokenizer_dir / "wordpiece_whitespace_split" / "amharic"
            / f"wordpiece_vocab_{size}.json"
        )
        for size in VOCAB_SIZES
    })

    results = []

    for tokenizer_type in ("bpe", "wordpiece"):
        for size in VOCAB_SIZES:
            tokenizer_path = tokenizer_paths[(tokenizer_type, size)]
            if not tokenizer_path.is_file():
                raise FileNotFoundError(tokenizer_path)

            tokenizer = load_tokenizer(tokenizer_path, tokenizer_type)

            for split in SPLITS:
                input_path = (
                    args.data_dir / f"amharic_{split}_normalized_v1.csv"
                )
                if not input_path.is_file():
                    raise FileNotFoundError(input_path)

                metrics = evaluate_one(
                    tokenizer=tokenizer,
                    tokenizer_type=tokenizer_type,
                    vocab_size=size,
                    split=split,
                    input_path=input_path,
                    output_dir=args.output_dir,
                )
                results.append(metrics)

                print(
                    f"{split:10} {tokenizer_type:10} {size:5} "
                    f"round-trip={metrics['roundtrip_accuracy_percent']:.2f}%"
                )

    evaluation_dir = args.output_dir / "evaluations"
    evaluation_dir.mkdir(parents=True, exist_ok=True)

    results_path = evaluation_dir / "amharic_tokenization_evaluation.csv"
    pd.DataFrame(results).to_csv(results_path, index=False)

    print(f"\nEvaluation saved to: {results_path}")
    print("No tokenizer was trained or saved.")


if __name__ == "__main__":
    main()
