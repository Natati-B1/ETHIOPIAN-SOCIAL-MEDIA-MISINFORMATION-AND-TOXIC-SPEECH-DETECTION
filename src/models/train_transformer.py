"""Fine-tune a multilingual or African-language transformer classifier.

A GPU is strongly recommended. Example:

    python -m src.models.train_transformer --dataset sentiment_amharic \
        --model Davlan/afro-xlmr-base --run-id v1

It uses the same splits and metrics as the classical models, so results are
directly comparable. A report is written only after training and testing finish.
"""

import argparse
import json
import platform
import time
from datetime import datetime, timezone

import numpy as np
import torch
import transformers
from sklearn.metrics import f1_score
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    EarlyStoppingCallback,
    Trainer,
    TrainingArguments,
    set_seed,
)

from src.data.registry import DATASETS, EXPERIMENT_DIR, ROOT, SPLITS, trainable_keys
from src.evaluation.error_analysis import slice_report
from src.evaluation.metrics import bootstrap_macro_f1, classification_metrics, single_text_latency
from src.models.train_classical import load_splits


class EncodedDataset(torch.utils.data.Dataset):
    def __init__(self, texts, label_ids, tokenizer, max_length):
        self.encodings = tokenizer(list(texts), truncation=True, max_length=max_length)
        self.label_ids = list(label_ids)

    def __len__(self):
        return len(self.label_ids)

    def __getitem__(self, index):
        item = {name: values[index] for name, values in self.encodings.items()}
        item["labels"] = self.label_ids[index]
        return item


class WeightedTrainer(Trainer):
    """Cross-entropy with class weights, matching the balanced classical models."""

    def __init__(self, *args, class_weights, **kwargs):
        super().__init__(*args, **kwargs)
        self.class_weights = class_weights

    def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
        labels = inputs.pop("labels")
        outputs = model(**inputs)
        weights = self.class_weights.to(outputs.logits.device, outputs.logits.dtype)
        loss = torch.nn.functional.cross_entropy(outputs.logits, labels, weight=weights)
        return (loss, outputs) if return_outputs else loss


def macro_f1(prediction):
    predicted = np.argmax(prediction.predictions, axis=-1)
    return {"macro_f1": f1_score(prediction.label_ids, predicted, average="macro")}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", required=True, choices=trainable_keys())
    parser.add_argument("--model", default="Davlan/afro-xlmr-base", help="Hub name or local folder")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--epochs", type=float, default=5)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--gradient-accumulation", type=int, default=1)
    parser.add_argument("--max-length", type=int, default=128, help="Use 256-512 for fake news")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--lora", action="store_true", help="Train LoRA adapters only (needs peft)")
    return parser.parse_args(argv)


def run(args):
    spec = DATASETS[args.dataset]
    model_slug = args.model.rstrip("/").replace("\\", "/").split("/")[-1] + ("-lora" if args.lora else "")
    report_path = EXPERIMENT_DIR / "transformer" / args.run_id / f"{args.dataset}__{model_slug}.json"
    if report_path.exists():
        raise FileExistsError(f"{report_path} exists. Use a new --run-id.")

    set_seed(args.seed)
    data = load_splits(spec)
    label_ids = {label: i for i, label in enumerate(spec.labels)}
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    datasets = {
        split: EncodedDataset(
            frame["model_text"], frame["label"].map(label_ids), tokenizer, args.max_length
        )
        for split, frame in data.items()
    }
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model,
        num_labels=len(label_ids),
        id2label={i: label for label, i in label_ids.items()},
        label2id=label_ids,
    )
    if args.lora:
        from peft import LoraConfig, TaskType, get_peft_model

        model = get_peft_model(model, LoraConfig(
            task_type=TaskType.SEQ_CLS, r=16, lora_alpha=32, lora_dropout=0.1,
            target_modules=["query", "value"],
        ))
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)

    counts = np.bincount(datasets["train"].label_ids, minlength=len(label_ids))
    weights = torch.tensor(counts.sum() / (len(counts) * counts), dtype=torch.float32)
    steps_per_epoch = max(1, len(datasets["train"]) // (args.batch_size * args.gradient_accumulation))
    output_dir = ROOT / "artifacts" / "transformer" / args.run_id / f"{args.dataset}__{model_slug}"

    trainer = WeightedTrainer(
        model=model,
        class_weights=weights,
        args=TrainingArguments(
            output_dir=str(output_dir / "checkpoints"),
            num_train_epochs=args.epochs,
            learning_rate=args.learning_rate,
            per_device_train_batch_size=args.batch_size,
            per_device_eval_batch_size=args.batch_size * 2,
            gradient_accumulation_steps=args.gradient_accumulation,
            warmup_steps=int(0.1 * steps_per_epoch * args.epochs),
            weight_decay=0.01,
            eval_strategy="epoch",
            save_strategy="epoch",
            save_total_limit=1,
            load_best_model_at_end=True,
            metric_for_best_model="macro_f1",
            greater_is_better=True,
            fp16=torch.cuda.is_available(),
            logging_steps=50,
            report_to="none",
            seed=args.seed,
        ),
        train_dataset=datasets["train"],
        eval_dataset=datasets["validation"],
        data_collator=DataCollatorWithPadding(tokenizer),
        compute_metrics=macro_f1,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=2)],
    )
    started = time.perf_counter()
    trainer.train()
    seconds = time.perf_counter() - started

    def predicted_labels(split):
        logits = trainer.predict(datasets[split]).predictions
        return [spec.labels[i] for i in np.argmax(logits, axis=-1)]

    def predict_texts(texts):
        batch = tokenizer(texts, truncation=True, max_length=args.max_length, padding=True, return_tensors="pt")
        with torch.no_grad():
            logits = trainer.model(**batch.to(trainer.model.device)).logits
        return logits.argmax(-1).tolist()

    test, test_pred = data["test"], predicted_labels("test")
    trainer.model.eval()
    report = {
        "dataset": args.dataset,
        "run_id": args.run_id,
        "status": "fine-tuned and evaluated",
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": spec.source,
        "license": spec.license,
        "config": vars(args),
        "rows": {split: len(data[split]) for split in SPLITS},
        "trainable_parameters": trainable,
        "training_seconds": round(seconds, 1),
        "epochs_completed": trainer.state.epoch,
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        },
        "validation": classification_metrics(
            data["validation"]["label"], predicted_labels("validation"), spec.labels
        ),
        "test": classification_metrics(test["label"], test_pred, spec.labels),
        "test_macro_f1_95ci": bootstrap_macro_f1(test["label"], test_pred, spec.labels),
        "latency": single_text_latency(predict_texts, test["model_text"]),
        "test_slices": slice_report(
            test, test_pred, data["train"]["model_text"], spec.language, spec.labels
        ),
    }
    trainer.save_model(str(output_dir / "best"))
    tokenizer.save_pretrained(str(output_dir / "best"))
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"validation macro-F1 {report['validation']['macro_f1']}, test macro-F1 {report['test']['macro_f1']}")
    return report


if __name__ == "__main__":
    run(parse_args())
