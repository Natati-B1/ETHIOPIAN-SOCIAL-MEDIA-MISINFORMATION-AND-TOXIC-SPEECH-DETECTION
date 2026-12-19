# Amharic Sentiment Processed Data

## Dataset

AfriSenti Amharic sentiment dataset, configuration `amh`.

The audited splits contain:

| Split | Records |
|---|---:|
| Train | 5,984 |
| Validation | 1,497 |
| Test | 1,999 |
| Total | 9,480 |

## Processing

The approved normalization policy is version 1.0.

It performs only:
- Collapse consecutive whitespace into one ordinary space.
- Strip leading and trailing whitespace.

Original tweet text is retained separately. No Fidel substitutions,
transliteration, translation, deduplication, punctuation removal, or
broad Unicode normalization is performed.

The policy and audit documentation are maintained in:

`reports/data_collection_and_preparation/`

The implementation is maintained in:

`src/preprocessing/amharic_normalization.py`

## Expected local outputs

The following files are generated during the local workflow:

- `amharic_train_normalized_v1.csv`
- `amharic_validation_normalized_v1.csv`
- `amharic_test_normalized_v1.csv`

These files contain tweet text and must remain in controlled storage
until the dataset's redistribution permissions are clarified.

## Repository data policy

Do not commit raw, cleaned, normalized, or tokenized files containing
tweet text to the public repository while licensing review is pending.

Non-text-derived evaluation summaries and reproducibility code may be
reviewed separately for inclusion.
