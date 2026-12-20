# Amharic Sentiment Analysis — Stage 3

This directory contains Amharic sentiment baseline results and tokenizer
development and evaluation artifacts.

## Directory structure

- `baseline/` — aggregate baseline classification metrics and confusion matrix.
- `bpe/` — Byte-Level BPE vocabulary summaries, validation evaluation, and tokenizer vocabularies.
- `wordpiece/initial/` — initial WordPiece vocabularies.
- `wordpiece/whitespace_split/` — corrected WordPiece vocabularies trained using whitespace-pretokenized input.
- `model_comparison/` — aggregate tokenizer comparison, round-trip evaluation, and pretrained tokenizer comparison results.

## Vocabulary targets

Each tokenizer configuration includes target vocabulary sizes of:

- 8,000
- 12,000
- 16,000

The nine Amharic vocabulary JSON files are retained in their respective
tokenizer directories.

## Evaluation notes

- Tokenizers were fitted using training data.
- Validation data was used for validation comparisons and interpretation.
- Train, validation, and test splits were evaluated descriptively for tokenizer coverage and efficiency.
- The test split was not used for tokenizer fitting or tokenizer selection; its results are descriptive only.
- Round-trip reconstruction measures text preservation; it does not by itself
  measure linguistic segmentation quality.
- The initial WordPiece and whitespace-split WordPiece artifacts are kept
  separately so their results are not confused.

See `reports/tokenization/AMHARIC_SENTIMENT_STAGE3_TOKENIZER_REPORT.md`
for methodology and selected results.

## Data handling

Raw and processed tweet datasets, tweet-containing predictions, and
tokenized train/validation/test datasets are not included in this contribution.
Their sharing is deferred pending dataset-license clarification.
