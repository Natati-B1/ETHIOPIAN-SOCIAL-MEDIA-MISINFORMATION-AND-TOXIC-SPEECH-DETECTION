# Amharic Sentiment Analysis — Stage 3

This directory contains Amharic sentiment baseline results and tokenizer
development and evaluation artifacts.

## Directory structure

- `baseline/` — aggregate baseline classification metrics and confusion matrix.
- `bpe/` — Byte-Level BPE vocabulary summaries, validation evaluation, and tokenizer vocabularies.
- `wordpiece/initial/` — initial WordPiece vocabularies.
- `wordpiece/whitespace_split/` — corrected WordPiece vocabularies trained using whitespace-pretokenized input.
- `model_comparison/` — aggregate tokenizer comparison and round-trip evaluation results.

## Vocabulary targets

Each tokenizer configuration includes target vocabulary sizes of:

- 8,000
- 12,000
- 16,000

The nine Amharic vocabulary JSON files are retained in their respective
tokenizer directories.

## Evaluation notes

- Tokenizers were fitted using training data.
- Validation data was used for the validation metrics reported here.
- The test split was not used for tokenizer fitting or model selection.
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
