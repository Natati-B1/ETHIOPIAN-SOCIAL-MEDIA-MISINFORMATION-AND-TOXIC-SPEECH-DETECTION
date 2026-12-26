# Phase 5: Data Quality Report for Afaan Oromoo Fake News

**Date:** 24 December 2026
**Status: BLOCKED. There is no dataset to check.**

## 1. Dataset statistics

| Measure | Value |
|---|---|
| Records collected | 0 |
| Fake records | 0 |
| Real records | 0 |
| Excluded records | 0 |

## 2. Checks

| Check | Result |
|---|---|
| Language identification | Not possible: no records |
| Afaan Oromoo language quality | Not possible: no records |
| Qubee spelling | Not possible: no records |
| Missing values | Not possible: no records |
| Duplicate articles and claims | Not possible: no records |
| Conflicting labels | Not possible: no records |
| Class balance | Not possible: no records |
| Source distribution | Not possible: no records |
| Publication-date distribution | Not possible: no records |
| Evidence availability | Not possible: no records |
| Possible data leakage | Not possible: no records |
| Article length distribution | Not possible: no records |

## 3. Exclusion report

No records were excluded, because none were collected. When collection starts, every excluded record will be listed in a separate local audit file with its reason. No record will be removed silently.

## 4. Provenance report

No dataset exists, so there is no provenance to record. The sources that were checked are listed in `DATA_SOURCE_RESEARCH.md`.

## 5. Checks planned for when data exists

The existing code in `src/data/prepare.py` and `src/data_validation/leakage.py` already removes empty rows, duplicate texts and texts with conflicting labels, and keeps near-copies in one split. For this task, the following checks will be added and reported: language check, evidence link present for every label, source and date distributions, and grouping by claim so that repeated claims stay in one split.
