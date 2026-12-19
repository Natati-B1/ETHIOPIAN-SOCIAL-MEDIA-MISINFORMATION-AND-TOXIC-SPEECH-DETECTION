# Amharic Dataset Quality Audit — Version 1.1

## 1. Dataset integrity and source matching
The local cleaned datasets were compared with the current
masakhane/afrisenti Hugging Face repository, configuration amh.

| Split | Rows | Exact source frequency match |
|---|---:|---|
| Train | 5,984 | Pass |
| Validation | 1,497 | Pass |
| Test | 1,999 | Pass |

No local-only or source-only record occurrences were found.

Repository revision observed during audit:
eb42667d2e83d0081864767b47681fbaf00144fb

Dataset card license: CC-BY-NC-SA-2.0.

## 2. Basic data quality
Earlier checks found:
- No missing tweet, normalized_tweet, or label values.
- No empty original or normalized text.
- No conflicting-label groups within any split.
- No shared unique normalized texts across train, validation, and test.

## 3. Duplicate findings
Training contains two duplicate-related groups:
- A whitespace-normalization collision was identified. The example text is omitted to protect dataset content.
- An exact repeated negative tweet was identified; its text is omitted to protect dataset content.

The exact repeated negative record is also present with the same
frequency in the current Hugging Face training split. It was not
introduced by local cleaning relative to that source revision.

No automatic deduplication was performed. The duplicate findings
should remain documented and be accepted or otherwise handled
according to the project team's dataset policy.

## 4. Normalization
Normalization policy version 1.0 applies whitespace cleanup only:
- Collapse consecutive whitespace to one ordinary space.
- Strip leading and trailing whitespace.
- Preserve characters, punctuation, emojis, numerals, and mixed-language text.

Train and validation verification found no differences beyond
the specified whitespace operation.

Test was not used to design or tune the policy. After the policy
was frozen, a separate normalized test copy was generated and
verified. The original test file was not modified.

## 5. Outputs
Normalization output directory:
stage2_normalization_policy_v1/

Expected files:
- AMHARIC_NORMALIZATION_POLICY_v1.md
- normalization_v1_verification.csv
- amharic_train_normalized_v1.csv
- amharic_validation_normalized_v1.csv
- amharic_test_normalized_v1.csv

## 6. Remaining limitations
- Original download date and originally downloaded revision are unknown.
- The earlier 5,983-row intermediate training file does not match
  the current Hugging Face training split's occurrence frequencies.
- Team acceptance of the documented upstream duplicate should be recorded.

## 7. Audit conclusion
The cleaned train, validation, and test files match the current
Hugging Face source revision exactly by (tweet, label) frequency.
The approved whitespace-only normalization has been applied and
verified, including a separate test output generated after policy freeze.

Amharic is ready for final team sign-off, subject to recording
acceptance of the duplicate finding and acknowledging the historical
download-provenance limitations.
