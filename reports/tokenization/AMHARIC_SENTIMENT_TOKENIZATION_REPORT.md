# Amharic Sentiment Tokenization Evaluation Report

## 1. Objective

This report documents the evaluation of existing Amharic BPE and
WordPiece tokenizers on the AfriSenti Amharic sentiment dataset.

No new tokenizer was trained during this evaluation. Existing tokenizer
JSON files were loaded and evaluated as supplied.

## 2. Tokenizers evaluated

Two tokenizer families were evaluated:

- Byte Pair Encoding (BPE)
- WordPiece

Each family was evaluated at vocabulary sizes:

- 8,000
- 12,000
- 16,000

The evaluation covered train, validation, and test splits.

## 3. Evaluation measures

The evaluation records:

- Average tokens per text.
- Median tokens per text.
- Total tokens.
- Unknown-token count and rate.
- Number of texts containing unknown tokens.
- Exact round-trip reconstruction count and percentage.

Exact round-trip reconstruction compares the decoded token sequence
with the normalized input text. It measures reconstruction fidelity,
not linguistic segmentation quality.

## 4. BPE results

### Average tokens per text

| Vocabulary | Train | Validation | Test |
|---|---:|---:|---:|
| 8K | 26.8347 | 27.6987 | 34.8839 |
| 12K | 24.5817 | 26.0060 | 33.1841 |
| 16K | 23.1566 | 25.0000 | 32.2141 |

All three BPE vocabularies achieved:

- 100% exact round-trip reconstruction on train.
- 100% exact round-trip reconstruction on validation.
- 100% exact round-trip reconstruction on test.
- Zero unknown tokens in the evaluated splits.

## 5. WordPiece results

### Average tokens per text

| Vocabulary | Train | Validation | Test |
|---|---:|---:|---:|
| 8K | 25.9484 | 26.8110 | 27.9260 |
| 12K | 23.6723 | 25.0361 | 26.3392 |
| 16K | 22.1992 | 24.0007 | 25.4647 |

### Exact round-trip reconstruction

| Split | Exact reconstruction |
|---|---:|
| Train | 73.31% |
| Validation | 74.08% |
| Test | 0.00% |

These percentages were consistent across the three WordPiece
vocabulary sizes.

### Unknown-token observations

- Train: 1 unknown token in 1 text.
- Validation: 15 unknown tokens in 14 texts.
- Test: 4,773 unknown tokens.
- Every test text contained at least one unknown token.

The test unknown-token rates were:

| Vocabulary | Unknown-token rate |
|---|---:|
| 8K | 8.55% |
| 12K | 9.07% |
| 16K | 9.38% |

Adding an in-memory WordPiece decoder did not improve the observed
round-trip reconstruction results. The saved tokenizer JSON files
were not modified.

## 6. Comparison and interpretation

BPE achieved exact reconstruction across all evaluated splits and
produced no unknown tokens in this evaluation.

WordPiece produced fewer average tokens per text in the test split,
but its unknown-token rate and reconstruction failure indicate a
significant test-set coverage or compatibility problem.

The available results do not establish the precise cause of the
WordPiece test failure. Further investigation would be needed before
drawing conclusions about its linguistic segmentation quality.

Token count alone should not be interpreted as evidence of better
tokenization.

## 7. Preliminary recommendation

BPE with a 16K vocabulary is a reasonable preliminary candidate for
further Amharic sentiment experiments because it achieved exact
reconstruction while producing the lowest average token count among
the evaluated BPE configurations.

This is not a final model-selection conclusion. Downstream model
performance, linguistic segmentation quality, and additional
robustness checks have not been established by this evaluation.

## 8. Reproducibility and implementation

Evaluation implementation:

`src/tokenization/evaluate_existing_amharic_tokenizers.py`

The script loads existing tokenizer JSON files and evaluates all
three splits. It does not train or save tokenizer models.

The evaluation summary is intended to be stored in:

`experiments/sentiment/amharic/model_comparison/`

Tweet-containing tokenized CSV outputs and tokenizer vocabulary
JSON files must remain outside public Git pending dataset license
clarification.

## 9. Limitations

- Exact round-trip reconstruction is not a complete measure of
  tokenizer quality.
- The cause of WordPiece test-set unknown tokens has not been
  conclusively established.
- No downstream sentiment-model training or performance comparison
  is reported here.
- Original tokenizer training provenance has not been independently
  verified.

## 10. Conclusion

In this evaluation, BPE provided stronger text reconstruction and
unknown-token coverage than the evaluated WordPiece tokenizers.
BPE 16K is retained as a preliminary candidate for subsequent
experiments, subject to further validation.
