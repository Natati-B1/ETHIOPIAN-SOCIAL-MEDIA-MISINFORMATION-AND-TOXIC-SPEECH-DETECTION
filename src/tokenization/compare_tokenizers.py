"""Compare tokenizers on the training text of each dataset.

    python -m src.tokenization.compare_tokenizers --run-id v1

Trains BPE and WordPiece from scratch on training text only, then measures them
and pretrained tokenizers on validation text. This compares tokenizers. It does
not train or fine-tune any classifier.
"""

import argparse
import json

from tokenizers import Tokenizer, models, normalizers, pre_tokenizers, trainers
from transformers import AutoTokenizer

from src.data.registry import DATASETS, EXPERIMENT_DIR, trainable_keys
from src.evaluation.error_analysis import words
from src.models.train_classical import load_splits

VOCABULARY_SIZE = 8000
PRETRAINED = ("Davlan/afro-xlmr-base", "castorini/afriberta_small", "FacebookAI/xlm-roberta-base")


def train_tokenizer(kind, texts):
    if kind == "bpe":
        tokenizer = Tokenizer(models.BPE(unk_token="[UNK]"))
        trainer = trainers.BpeTrainer(vocab_size=VOCABULARY_SIZE, min_frequency=2, special_tokens=["[UNK]"])
    else:
        tokenizer = Tokenizer(models.WordPiece(unk_token="[UNK]"))
        trainer = trainers.WordPieceTrainer(vocab_size=VOCABULARY_SIZE, min_frequency=2, special_tokens=["[UNK]"])
    tokenizer.normalizer = normalizers.NFC()
    tokenizer.pre_tokenizer = pre_tokenizers.Whitespace()
    tokenizer.train_from_iterator(texts, trainer)
    return tokenizer


def measure(tokenize, unknown, texts):
    """Subwords per word, share of words kept whole, and unknown-token rate."""
    vocabulary = [word for text in texts for word in words(text)]
    pieces = [tokenize(word) for word in vocabulary]
    total = sum(len(p) for p in pieces)
    return {
        "words": len(vocabulary),
        "subwords_per_word": round(total / len(vocabulary), 3),
        "words_kept_whole": round(sum(len(p) == 1 and p[0] != unknown for p in pieces) / len(pieces), 4),
        "unknown_rate": round(sum(token == unknown for p in pieces for token in p) / total, 5),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    out = EXPERIMENT_DIR / "tokenization" / args.run_id / "tokenizer_comparison.json"
    if out.exists():
        raise FileExistsError(f"{out} exists. Use a new --run-id.")
    pretrained = {name: AutoTokenizer.from_pretrained(name) for name in PRETRAINED}

    results = {}
    for key in trainable_keys():
        if not (DATASETS[key].split_dir / "train.csv").exists():
            print(f"{key}: skipped, data not prepared")
            continue
        data = load_splits(DATASETS[key])
        validation = data["validation"]["model_text"].tolist()
        results[key] = {}
        for kind in ("bpe", "wordpiece"):
            tokenizer = train_tokenizer(kind, data["train"]["model_text"])
            results[key][f"{kind}_{VOCABULARY_SIZE}_from_scratch"] = measure(
                lambda word: tokenizer.encode(word).tokens, "[UNK]", validation
            )
        for name, tokenizer in pretrained.items():
            results[key][name] = measure(tokenizer.tokenize, tokenizer.unk_token, validation)
        print(key, json.dumps(results[key], indent=1), flush=True)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
