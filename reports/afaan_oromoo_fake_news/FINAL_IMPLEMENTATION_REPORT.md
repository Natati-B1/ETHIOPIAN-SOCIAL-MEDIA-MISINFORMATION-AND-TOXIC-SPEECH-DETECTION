# Afaan Oromoo Fake News Detection: Final Implementation Report

**Date:** 24 December 2026
**Status: BLOCKED.** A wider second search also found no usable dataset. See `ADDITIONAL_SOURCE_SEARCH.md`. No Afaan Oromoo Fake/Real model was trained, because no dataset with verified labels and permission for use could be found. The application reports this task as unavailable.

## 1. Problem definition

Classify an Afaan Oromoo news claim as **Fake** or **Real**. A Fake claim is shown by reliable evidence to be false. A Real claim is shown by reliable evidence to be true. A prediction is never proof.

## 2. Data sources

Five sources were checked. Details are in `DATA_SOURCE_RESEARCH.md`.

| Source | Result |
|---|---|
| MultiFactCheck | 7 Afaan Oromoo fact-checks. Copyright claimed, no reuse permission. |
| HaqCheck | Afaan Oromoo fact-checks. No license found. |
| BEEI paper, 2024 | Fake/Real Facebook data, not released. |
| IIETA paper, 2025 | Fake news data, not released. |
| Zenodo rumor dataset | Downloadable, but labeled Rumor and Non-Rumor. |

## 3. Collection methodology

Nothing was collected, because no source gave permission or a usable dataset. No website was scraped. The collection plan and a draft permission request are in `DATA_COLLECTION_REPORT.md`.

## 4. Licensing and ethical considerations

- Copyright and website terms were respected. Missing permission was treated as no permission.
- Rumor labels were not renamed to Fake or Real.
- A wrong Fake label can harm people and organizations, so labels need evidence.
- Raw data, when collected, will stay local and Git will ignore it.

## 5. Annotation methodology

The guideline is ready in `ANNOTATION_GUIDELINE_AND_LABEL_REVIEW.md`. It defines Fake, Real and Exclude, requires evidence for every label, forbids labeling by publisher, and uses two annotators with a third reviewer. No records were labeled.

## 6. Dataset statistics

0 records, 0 Fake, 0 Real. See `DATA_QUALITY_REPORT.md`.

## 7. Preprocessing

The existing function `preprocess(text, "afaan_oromoo")` in `src/preprocessing/text_normalization.py` already meets the requirements:
- keeps Qubee letters, double letters and apostrophes,
- keeps negation words such as *hin* and *miti*,
- removes no stop words,
- does not translate,
- keeps the original text in a separate column.

No new preprocessing code was added, to avoid duplicating existing functions.

## 8. Dataset splitting

Not done, because there is no data. The existing split in `src/data/prepare.py` is ready: stratified, near-copies kept together, seed 42. Grouping by claim must be added for this task.

## 9. Model architectures

None trained. The planned baselines are TF-IDF with Logistic Regression and TF-IDF with Linear SVM, using the existing `src/models/train_classical.py`. A transformer such as AfriBERTa or AfroXLMR would be tried only if the dataset is large enough.

## 10. Training methodology

Not done. The existing training code chooses settings on validation data and scores the test set once.

## 11. Evaluation results

**No results.** No model was trained, so there is no accuracy, precision, recall or F1 to report.

## 12. Confusion matrix

None.

## 13. Error analysis

None.

## 14. Application integration

The application already supports this task's place in the system:
- The API accepts `fake_news` with `afaan_oromoo` and returns error 503 with the reason.
- The web page does not offer the task and explains why under "Unavailable tasks".
- When a valid model is saved in `artifacts/models/fake_news_afaan_oromoo/`, the API and page will offer the task automatically, with Fake/Real labels, probabilities for Logistic Regression, and the warning that the model cannot check facts.

The Amharic fake news model still works.

## 15. Limitations

- No verified Afaan Oromoo Fake/Real data.
- Fact-check sites have few Afaan Oromoo articles, and permission is needed.
- Published research datasets are not released.

## 16. Future improvements

1. Send the permission requests in `DATA_COLLECTION_REPORT.md` and the data request in `ADDITIONAL_SOURCE_SEARCH.md`.
2. Collect and label at least 1,000 records with evidence.
3. Add a loader, set `trainable=True`, prepare, train and evaluate.
4. The team declined a separate rumor detection experiment on 24 December 2026 and chose to wait for a real Fake/Real dataset. The Zenodo rumor labels stay unused for this task.

## 17. Reproducibility instructions

Once data exists and is saved locally:

```powershell
.\.venv\Scripts\python.exe -m src.data.prepare --dataset fake_news_afaan_oromoo
.\.venv\Scripts\python.exe -m src.models.train_classical --dataset fake_news_afaan_oromoo --run-id oromo_fake_news_v1
.\.venv\Scripts\python.exe -m pytest
```

These commands will work only after a loader is added and `trainable=True` is set in `src/data/registry.py`.

## Phase status

| Phase | Status |
|---|---|
| 1 Repository audit | Completed |
| 2 Source research | Completed |
| 3 Data collection | **Blocked:** no permission or usable dataset |
| 4 Annotation | Guideline completed. Labeling blocked. |
| 5 Data quality | **Blocked:** no data |
| 6 Preprocessing | Existing code meets the requirements |
| 7 Splitting | **Blocked:** no data |
| 8 Model development | **Blocked:** no data |
| 9 Evaluation | **Blocked:** no model |
| 10 Model saving | **Blocked:** no model |
| 11 Application integration | Ready. The task shows as unavailable. |
| 12 Testing | Existing tests pass. Verified-example tests blocked. |
| 13 Documentation | Completed |
| 14 Final verification | Completed. No model exists, as expected. |
