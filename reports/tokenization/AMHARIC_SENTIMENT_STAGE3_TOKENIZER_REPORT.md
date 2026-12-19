# Amharic Sentiment Stage 3: Tokenizer Development and Evaluation

## 1. Scope

Stage 3 contains a TF-IDF/Logistic Regression baseline and experiments with
Byte-Level BPE and WordPiece tokenizers for Amharic sentiment data.

This report documents the aggregate results and tokenizer vocabulary artifacts
prepared for version control. It does not include tweet text or row-level
predictions.

## 2. Data-use and evaluation protocol

- Tokenizers were fitted using training data only.
- Validation data was used for the validation evaluations reported here.
- The test split was not used for tokenizer fitting or model selection.
- The validation evaluation files in the repository contain aggregate
  measurements rather than tweet text.
- Round-trip reconstruction measures whether text can be reconstructed after
  tokenization and decoding. It is not a direct measure of linguistic quality.

## 3. Baseline

The Amharic baseline uses TF-IDF features and Logistic Regression.

| Metric | Result |
|---|---:|
| Validation accuracy | 56.51% |
| Macro F1 | 54.25% |
| Weighted F1 | 56.36% |
| Validation examples | 1,497 |

The aggregate classification report and confusion matrix are stored under
`experiments/sentiment/amharic/baseline/`.

## 4. Byte-Level BPE

Three vocabulary targets were evaluated: 8,000, 12,000, and 16,000.

For the 16,000-target Amharic BPE tokenizer, the validation evaluation recorded:

| Measure | Result |
|---|---:|
| Average tokens per text | 25.000 |
| Median tokens per text | 24 |
| Tokens per character | 0.3556 |
| Unknown-token rate | 0% |

The evaluated BPE configurations reported zero unknown tokens. BPE also
achieved exact round-trip reconstruction in the recorded comparison.

Vocabulary JSON files and the Amharic-only evaluation and vocabulary-summary
CSVs are stored under `experiments/sentiment/amharic/bpe/`.

## 5. WordPiece

The repository preserves two WordPiece configurations:

1. **Initial WordPiece** — the original tokenizer experiment.
2. **Whitespace-split WordPiece** — the corrected experiment using
   whitespace pretokenization.

The initial evaluation showed substantially higher unknown-token rates
(approximately 8.55%–9.38%) and no exact round-trip matches in that evaluation.

For the corrected 16,000-target configuration, the validation evaluation
recorded:

| Measure | Result |
|---|---:|
| Average tokens per text | 24.001 |
| Median tokens per text | 23 |
| Tokens per character | 0.341352 |
| Unknown tokens | 15 |
| Texts containing unknown tokens | 14 |
| Unknown-token rate | 0.0417% |
| Exact reconstruction | 74.08% |

The initial and corrected vocabularies are stored in separate directories.
The corrected training summary and validation evaluation are retained as
separate artifacts.

## 6. Interpretation

In these experiments, BPE achieved zero unknown tokens and exact
reconstruction. Corrected WordPiece produced a slightly lower average number
of tokens per text in the reported validation evaluation, but its exact
reconstruction rate was lower.

These measurements should be interpreted as tokenizer-level results, not as
evidence that one tokenizer necessarily produces better downstream sentiment
classification. Downstream model evaluation is a separate step.

## 7. Version-control and data-handling boundaries

This contribution includes:

- Nine Amharic tokenizer vocabulary JSON files across BPE, initial WordPiece,
  and corrected WordPiece.
- Aggregate baseline metrics.
- Amharic-only tokenizer evaluation and vocabulary-summary CSVs.
- Aggregate tokenizer comparison and round-trip comparison CSVs.
- This report and the experiment README.

It excludes raw and processed tweet datasets, tweet-containing validation
predictions, and tokenized train/validation/test datasets. Those files remain
local pending dataset-license clarification.

No Afaan Oromoo or misinformation experiment artifacts are part of this
Amharic sentiment contribution.
