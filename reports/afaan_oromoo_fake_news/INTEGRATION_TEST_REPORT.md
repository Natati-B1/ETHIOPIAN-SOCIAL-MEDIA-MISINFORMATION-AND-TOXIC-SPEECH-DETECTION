# Phase 12: Integration Test Report for Afaan Oromoo Fake News

**Date:** 24 December 2026
**Status:** the application handles the missing model correctly. **Tests with verified Afaan Oromoo Fake/Real examples could not be written, because no verified dataset exists.**

## 1. Automated tests

`.\.venv\Scripts\python.exe -m pytest` gave **76 passed**.

| Required test | Covered by | Result |
|---|---|---|
| Data loading | `tests/test_data.py` | Pass. No loader exists for this task yet. |
| Preprocessing | `tests/test_preprocessing.py` | Pass, including Afaan Oromoo apostrophes and double letters. |
| Label mapping | `tests/test_models_and_metrics.py` | Pass for the existing tasks. |
| Model loading | `tests/test_models_and_metrics.py`, `tests/test_api.py` | Pass. A missing model gives a clear error. |
| Prediction | `tests/test_api.py`, `tests/test_frontend.py` | Pass. |
| Empty input | `tests/test_api.py` | Pass. Empty text, spaces and text without letters return error 422. |
| Invalid input | `tests/test_api.py` | Pass. |
| Frontend and backend | `tests/test_frontend.py` | Pass, including the unavailable-task message. |
| Afaan Oromoo fake news unavailable | `tests/test_api.py` | Pass. Returns error 503 with the reason. |
| Verified Afaan Oromoo Fake/Real examples | **Not possible** | No verified examples exist. Made-up examples were not used as ground truth. |

## 2. Checks on the running Docker application

| Check | Result |
|---|---|
| `GET /health` | 5 models available. Afaan Oromoo fake news is not among them. |
| Afaan Oromoo fake news request | Error 503, `model_unavailable` |
| Amharic fake news request | Status 200, returns Fake or Real |
| Afaan Oromoo sentiment request | Status 200 |
| Afaan Oromoo hate speech request | Status 200 |
| Model folder `artifacts/models/fake_news_afaan_oromoo` | Does not exist, as expected |

## 3. Data protection

- `data/raw/misinformation/afaan_oromoo/` is ignored by Git.
- No Afaan Oromoo fake news data was downloaded or created.
