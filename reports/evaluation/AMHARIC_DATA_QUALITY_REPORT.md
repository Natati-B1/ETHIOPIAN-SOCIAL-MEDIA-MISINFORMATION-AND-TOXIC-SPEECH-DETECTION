# Amharic Sentiment Data Quality Report

## 1. Scope

This report summarizes the audited quality checks for the AfriSenti
Amharic sentiment dataset.

## 2. Dataset inventory

| Split | Records |
|---|---:|
| Train | 5,984 |
| Validation | 1,497 |
| Test | 1,999 |
| **Total** | **9,480** |

## 3. Structural integrity

The audit verified:

- Required `tweet` and `label` columns are present.
- No missing tweet values.
- No missing label values.
- No empty text records were identified.
- Expected split record counts match the audited source.
- Normalized text is available for the audited records.

## 4. Label and duplication checks

- No conflicting-label groups were identified within individual splits.
- Two duplicate-related groups were identified in training:
  one whitespace-normalization collision and one exact repeated
  negative record.
- These findings were compared with the current upstream training
  split.
- No automatic deduplication was performed.

Duplicate examples are intentionally omitted to protect dataset text.

## 5. Cross-split checks

The audit found no overlap of unique normalized texts across the
training, validation, and test splits.

## 6. Normalization impact

The approved whitespace-only policy changed 1,845 records:

| Split | Records changed |
|---|---:|
| Train | 1,467 |
| Validation | 378 |
| Test | 0 |
| **Total** | **1,845** |

NFC normalization testing produced zero changes.

## 7. Quality and preservation decisions

The workflow preserves:

- Ethiopic characters and numerals.
- Western digits.
- Latin and mixed-language content.
- Emojis and variation selectors.
- Punctuation and repeated punctuation.
- Repeated letters and combining marks.

No transliteration, translation, Fidel substitution, broad Unicode
normalization, or automatic deduplication is applied.

## 8. Conclusion

The audited dataset passed the documented structural and missing-value
checks. Duplicate-related records were documented rather than removed.
The conservative normalization policy was selected to preserve
linguistic and expressive content.

## 9. Related artifacts

- `reports/data_collection_and_preparation/AMHARIC_DATASET_AUDIT_LOG.md`
- `reports/data_collection_and_preparation/AMHARIC_NORMALIZATION_POLICY.md`
- `src/preprocessing/amharic_normalization.py`

This report contains aggregate findings and does not reproduce tweet
text.
