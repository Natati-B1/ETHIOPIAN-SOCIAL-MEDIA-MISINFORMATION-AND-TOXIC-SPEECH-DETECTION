# Dataset Sources and Limitations

**Date:** 24 December 2026

Raw and processed data stay on local machines. Git ignores them, and no message text is published.

## 1. Datasets used

| Task | Source | License | Rows after cleaning (train / validation / test) |
|---|---|---|---|
| Amharic sentiment | AfriSenti `amh`, revision `eb42667d` | Unclear: metadata says CC BY-NC-SA 2.0, text says CC BY 4.0. We follow the stricter one. | 5,909 / 1,496 / 1,999 |
| Afaan Oromoo sentiment | AfriSenti `orm`, dev and test files only | Same as above | 1,344 / 288 / 288 |
| Amharic hate speech | `uhhlt/amharichatespeechranlp`, revision `af6f5d11` | **None stated** | 11,988 / 1,499 / 1,501 |
| Afaan Oromoo hate speech | Mendeley, DOI 10.17632/r2vwjw5rbx.1 | CC BY 4.0 | 12,626 / 2,705 / 2,706 |
| Amharic fake news | Hailu (2024), through a GitHub repository | MIT in the redistributing repository. No license found from the original author. | 5,726 / 1,227 / 1,227 |
| Afaan Oromoo fake news | None suitable | Not applicable | Not trained |

Exact counts per class are in `experiments/data_preparation/`.

## 2. Problems found and how they were handled

### The AfriSenti Oromo training file is English
All 11,763 texts in `data/orm/train.tsv` are identical to the English training file, and the Tigrinya training file has the same problem. A model trained on it scored only 0.22 to 0.23 macro-F1 (run `v1`).

**Handling:** the file is not used. The real Oromo dev and test files were combined and split again. Results are therefore **not comparable** with the AfriSenti benchmark. In the combined data, 452 of 2,492 rows were removed because the same text had different labels.

### Garbled characters gave away the label
In Afaan Oromoo hate speech, 12.6% of Free training posts had badly encoded characters such as `â€™`, against 0.2% of Hate posts.

**Handling:** the original characters are restored before training. Macro-F1 was 0.924 before the repair (run `v2`) and 0.930 after it (run `v3`). The two test sets differ slightly because the repair revealed more duplicates.

### Button text gave away the label
"See More", copied from Facebook, appeared in about 74% of Real and 41% of Fake Amharic news posts.

**Handling:** it is removed. The Linear SVM's macro-F1 was 0.971 both before and after.

### Publisher markers in Amharic fake news
Outlet names, links and years appear in 66.8% of Real and 15.8% of Fake training posts. A rule that only looks for these markers already reaches 0.773 macro-F1.

**Handling:** measured but not removed from the served model. A model trained without the markers still scores 0.967, against 0.971 with them. The markers are therefore not the main reason for the high score. Style, topic and source differences may still explain much of it.

### Duplicates and conflicting labels
Exact copies, near-copies (cosine similarity of 0.9 or more) and texts with conflicting labels are handled before training. Official test sets are kept as published, and any copies are removed from training and validation instead.

## 3. Limits on what the results mean

- **Fake news scores do not measure fact-checking.** The model learned how collected Fake and Real posts are written. How those labels were verified is not documented.
- **Afaan Oromoo sentiment is weak.** There are only 1,344 training rows, and the test set has 288.
- **Amharic sentiment changes between splits.** Negative posts are 26% of training data and 67% of test data.
- **Code-switching is barely covered.** The mixed-language test rows are 298 (Amharic sentiment), 211 (Amharic hate speech), 264 (Amharic fake news), 8 (Afaan Oromoo hate speech) and 4 (Afaan Oromoo sentiment). They were found by a rule-based detector, not labeled by people, and the detector misses many Oromo and English mixtures. The two Afaan Oromoo results are too small to use.
- **Hate speech labels are subjective.** The Afaan Oromoo dataset reports a Fleiss' kappa of 0.64. Ethnic and political names are among the words that most influence the models, so neutral posts that mention a group can be wrongly flagged.

## 4. Data not used

- **Afaan Oromoo Hybrid Sentiment Dataset (10,005 comments):** no license and incomplete annotation details. The local copy in `data/processed/` is marked **unsuitable for verified training**.
- **Zenodo rumor dataset:** labels are Rumor and Non-Rumor, not Fake and Real. See `reports/data_collection_and_preparation/AFAAN_OROMOO_FAKE_NEWS_DATASET_AUDIT.md`.

## 5. Before publishing any model

1. Ask the Amharic hate speech authors for a license.
2. Ask the AfriSenti maintainers which license is correct, and report the wrong Oromo file.
3. Ask the original author of the Amharic fake news data for permission and for details on how posts were verified.

Until then, keep the data and the trained models private.
