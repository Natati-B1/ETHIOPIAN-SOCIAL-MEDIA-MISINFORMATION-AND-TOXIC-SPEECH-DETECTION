# Amharic Sentiment Preprocessing Report

## 1. Objective

The preprocessing stage prepares the AfriSenti Amharic sentiment
dataset for downstream tokenization while preserving the original
linguistic and expressive content.

## 2. Input data

The workflow uses the three audited AfriSenti Amharic splits:

- Training: 5,984 records.
- Validation: 1,497 records.
- Test: 1,999 records.

The source fields are `tweet` and `label`.

## 3. Normalization policy

Policy version: 1.0.

The approved transformation is deliberately conservative:

1. Collapse consecutive whitespace into one ordinary space.
2. Strip leading and trailing whitespace.

The implementation is:

`src/preprocessing/amharic_normalization.py`

The function is named `normalize_amharic_text`.

## 4. Preserved content

The policy does not intentionally alter:

- Amharic Fidel characters.
- Ethiopic numerals.
- Western digits.
- Latin and code-switched text.
- Emojis and variation selectors.
- Punctuation and repeated punctuation.
- Repeated letters.
- Combining marks.

The workflow does not perform transliteration, translation,
Fidel substitution, stemming, stop-word removal, broad Unicode
normalization, or deduplication.

## 5. Split handling

Training data was used for normalization rule development.
Validation data was used for verification.
The test split was processed separately after the policy was frozen.

Original tweet text is retained in its own field. The normalized
representation is stored separately as `normalized_tweet`.

## 6. Observed impact

A total of 1,845 records changed under whitespace normalization:

| Split | Changed records |
|---|---:|
| Train | 1,467 |
| Validation | 378 |
| Test | 0 |
| **Total** | **1,845** |

NFC normalization testing resulted in zero changes.

## 7. Output schema

The processed dataset retains:

- `tweet`: original text.
- `normalized_tweet`: whitespace-normalized text.
- `label`: original sentiment label.

Expected local filenames:

- `amharic_train_normalized_v1.csv`
- `amharic_validation_normalized_v1.csv`
- `amharic_test_normalized_v1.csv`

These files contain tweet text and must remain outside public Git
until redistribution permissions are clarified.

## 8. Reproducibility

The normalization implementation is maintained as Python source code.
The policy and audit records are maintained in
`reports/data_collection_and_preparation/`.

## 9. Conclusion

The preprocessing workflow uses a minimal, documented transformation
to reduce whitespace inconsistencies without deliberately changing
Amharic spelling, punctuation, expressive markers, or mixed-language
content.

No tweet examples are reproduced in this report.
