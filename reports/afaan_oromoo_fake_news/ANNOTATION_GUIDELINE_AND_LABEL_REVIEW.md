# Phase 4: Annotation Guideline and Label Review

**Date:** 24 December 2026
**Status:** the guideline is ready. **No records were labeled, because no data was collected.**

## 1. Labels

| Label | Use only when |
|---|---|
| **Fake** | Reliable evidence shows that the main factual claim is false. |
| **Real** | Reliable evidence shows that the main factual claim is true. |
| **Exclude** | Any case in section 2. |

## 2. Records to exclude

- Claims that have not been verified.
- Opinions, predictions and advice.
- Satire and jokes.
- Unclear claims, or claims with more than one meaning.
- Claims without enough evidence.
- Claims where reliable sources disagree and the disagreement is not resolved.
- Rumors that have not been verified.
- Any claim that cannot responsibly be given a Fake or Real label.

## 3. Rules

1. Judge the **main factual claim**, not the writer, the page or the publisher.
2. **Never** label a claim Fake or Real because of who published it.
3. Every Fake or Real label needs an `evidence_url` and a short note explaining the evidence.
4. Record the fact-check verdict exactly as published in `fact_check_verdict`. Map it to Fake or Real only when the verdict clearly means false or true. Verdicts such as "misleading", "partly true" or "out of context" are reviewed by hand and usually excluded.
5. Do not translate claims into English to label them.

## 4. Review process

1. Two annotators who read Afaan Oromoo label each record independently, without seeing each other's labels.
2. When they disagree, a third reviewer decides, and the reason is written in `annotation_notes`.
3. Agreement is measured with Cohen's kappa once at least 100 records have two labels. Below 0.60, the guideline is revised and the records are labeled again.
4. A second reviewer checks a random sample of agreed labels against the evidence.

## 5. Label review report

| Item | Result |
|---|---|
| Records labeled | 0 |
| Records excluded | 0 |
| Agreement | Not measured, because there are no labels |
| Label errors found | None, because there are no labels |

## 6. Earlier plan

The earlier plan in `reports/data_collection_and_preparation/AFAAN_OROMOO_FAKE_NEWS_DATASET_AUDIT.md` used three annotators and an "Unverified" label. This guideline keeps the same Fake and Real definitions and adds the Exclude rules required for this task.
