# Afaan Oromoo Fake News Dataset Audit

**Date:** 24 December 2026
**Status: BLOCKED.** No suitable Afaan Oromoo Fake/Real dataset was found. No model was trained, and the API returns a clear "model unavailable" error for this task.

## 1. Sources checked

| Source | What it offers | Decision |
|---|---|---|
| [Zenodo 21788648](https://zenodo.org/records/21788648) | 9,804 Afaan Oromoo Twitter and Facebook records labeled Rumor (5,019) or Non-Rumor (4,785). Three annotators, Fleiss' kappa 0.97, CC BY 4.0 for the authors' own contributions. | **Not suitable for Fake/Real.** The label means something different. |
| [Arega et al., 2025, DOI 10.18280/mmep.120930](https://doi.org/10.18280/mmep.120930) | A paper on CNN-based Afaan Oromoo fake news detection. Posts were scraped from social media with Octoparse. | **Not available.** We found no dataset link in the article page. The article itself is CC BY 4.0, which does not cover an unpublished dataset. |
| [MultiFactCheck](https://multifactcheck.org/multilingual-search/) | A fact-checking site with an Afaan Oromoo section. The Afaan Oromoo tag page linked 7 articles when checked. | **Permission required.** The terms state that reproduction without permission is prohibited. Nothing was collected. |
| GitHub search, "oromo fake news" | One repository, `megersa27/Afaan-oromo-fake-news-detection-project`, with no license. | **Not usable** without a license and label documentation. |

Only the documentation files of the Zenodo dataset were read. Its records were not downloaded.

## 2. Why Rumor is not Fake

A rumor is a claim that is unverified when it spreads. It can later prove true. A non-rumor is not automatically true either. The dataset's own documentation says that rumor status "is not equivalent to True/False factual veracity".

Renaming Rumor to Fake would create false labels, so this project does not do it. The dataset could support a separate, clearly named **rumor detection** task in future work.

## 3. Collection plan

Target: about **1,000 records**, balanced as far as the evidence allows.

1. Ask MultiFactCheck and other Ethiopian fact-checkers for written permission to use their Afaan Oromoo claims and verdicts.
2. Ask the authors of the 2025 paper whether they will share their dataset, its license and its annotation guidelines.
3. Collect Real items from official or established Afaan Oromoo news sources whose terms allow it.
4. For every item, store the source link and the link to the evidence.
5. Remove usernames, phone numbers and other personal details before annotation.

Fake and Real items should cover the same topics, dates and post lengths. Otherwise a model can learn the source instead of the content. This happened in part with the Amharic data (see `reports/DATASET_LIMITATIONS.md`).

## 4. Annotation guidelines

Annotators judge the **main claim**, not the writer or the page.

| Label | Use when |
|---|---|
| **Fake** | Reliable evidence shows that the main claim is false. |
| **Real** | Reliable evidence confirms the main claim. |
| **Unverified** | Evidence is missing, unclear or conflicting. |

- Three fluent Afaan Oromoo speakers label each item independently.
- Every Fake or Real label needs a `verification_url`.
- Opinions, jokes, prayers and questions are not claims and are left out.
- The final label needs at least two matching votes. Three different votes are resolved in discussion and recorded in `annotation_notes`.
- Unverified items are kept but **not** used to train a Fake/Real model.
- Report Fleiss' kappa. Below 0.60, revise the guidelines and label again.

## 5. Record format

| Field | Meaning |
|---|---|
| `id` | Anonymous record number |
| `text` | Claim or post text, with personal details removed |
| `label` | Copy of `final_label` for training code |
| `source_url` | Where the text appeared |
| `verification_url` | Evidence for the label |
| `publication_date` | Date in `YYYY-MM-DD` form |
| `annotator_1`, `annotator_2`, `annotator_3` | Independent labels |
| `final_label` | Fake, Real or Unverified |
| `annotation_notes` | Reasons and disagreements |

## 6. Split plan

- 70% training, 15% validation, 15% test, stratified by label.
- Near-copies and posts about the same claim stay in one split.
- Keep the newest claims for the test set if there are enough of them.
- With 1,000 records the test set has only about 150, so results must be reported with confidence intervals.

`src/data/prepare.py` already does the stratified, near-duplicate-safe split. Grouping by claim or date would need to be added.

## 7. Code-switching

Record whether each item mixes Afaan Oromoo with English or Amharic, but do not create or translate mixed text artificially. Report results for mixed text separately.

## 8. Risks

- **Harm:** a wrong Fake label can damage a person or organization.
- **Bias:** fact-checkers choose which claims to check, so the sample will not represent all posts.
- **Privacy:** public posts can still identify people.
- **Law and terms:** permission and platform terms must be checked before collection.
- **Time:** a claim's status can change as new evidence appears.

## 9. Next steps

1. Send the two permission requests.
2. Pilot the guidelines on 50 items and measure agreement.
3. Complete about 1,000 records.
4. Set `trainable=True` for `fake_news_afaan_oromoo` in `src/data/registry.py` and add a loader. The training, API and interface code will then pick up the task.
