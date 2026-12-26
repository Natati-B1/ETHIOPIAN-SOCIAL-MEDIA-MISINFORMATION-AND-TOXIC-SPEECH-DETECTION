"""Adapt a transformer to one language with masked language modeling (MLM).

    python -m src.models.adapt_mlm --language amharic --run-id v1

Only training text is used for learning. Validation text measures pseudo-
perplexity before and after. The output is an adapted language model, not a
classifier: pass its folder to train_transformer.py with --model.
"""

import argparse
import json
import math
from datetime import datetime, timezone

import pandas as pd
import torch
from transformers import (
    AutoModelForMaskedLM,
    AutoTokenizer,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
    set_seed,
)

from src.data.registry import DATASETS, EXPERIMENT_DIR, LANGUAGES, ROOT, trainable_keys
from src.models.train_classical import load_splits


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--language", required=True, choices=LANGUAGES)
    parser.add_argument("--model", default="Davlan/afro-xlmr-base")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--epochs", type=float, default=3)
    parser.add_argument("--learning-rate", type=float, default=5e-5)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-length", type=int, default=128)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args(argv)


def collect_texts(language):
    """Pool one language's tasks, dropping training text held out by any task."""
    frames = [load_splits(DATASETS[key]) for key in trainable_keys() if DATASETS[key].language == language]
    pooled = {
        split: pd.concat([f[split]["model_text"] for f in frames]).drop_duplicates()
        for split in ("train", "validation", "test")
    }
    held_out = set(pooled["validation"]) | set(pooled["test"])
    train = pooled["train"][~pooled["train"].isin(held_out)]
    validation = pooled["validation"][~pooled["validation"].isin(set(pooled["test"]))]
    return train.tolist(), validation.tolist()


def run(args):
    slug = args.model.rstrip("/").split("/")[-1]
    report_path = EXPERIMENT_DIR / "mlm_adaptation" / args.run_id / f"{args.language}__{slug}.json"
    if report_path.exists():
        raise FileExistsError(f"{report_path} exists. Use a new --run-id.")
    set_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForMaskedLM.from_pretrained(args.model)
    train, validation = (
        [{"input_ids": ids} for ids in tokenizer(texts, truncation=True, max_length=args.max_length)["input_ids"]]
        for texts in collect_texts(args.language)
    )
    output_dir = ROOT / "artifacts" / "mlm" / args.run_id / f"{args.language}__{slug}"
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=str(output_dir / "checkpoints"),
            num_train_epochs=args.epochs,
            learning_rate=args.learning_rate,
            per_device_train_batch_size=args.batch_size,
            per_device_eval_batch_size=args.batch_size,
            weight_decay=0.01,
            save_strategy="no",
            fp16=torch.cuda.is_available(),
            report_to="none",
            seed=args.seed,
        ),
        train_dataset=train,
        eval_dataset=validation,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm_probability=0.15),
    )

    def perplexity():
        set_seed(args.seed)  # same masks before and after
        return round(math.exp(trainer.evaluate()["eval_loss"]), 3)

    before = perplexity()
    trainer.train()
    after = perplexity()
    trainer.save_model(str(output_dir / "adapted"))
    tokenizer.save_pretrained(str(output_dir / "adapted"))
    report = {
        "status": "MLM adaptation completed; this is not a classifier",
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": vars(args),
        "rows": {"train": len(train), "validation": len(validation)},
        "masked_perplexity_before": before,
        "masked_perplexity_after": after,
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    run(parse_args())
