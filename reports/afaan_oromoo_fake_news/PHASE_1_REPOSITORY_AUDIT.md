# Phase 1: Repository Audit for Afaan Oromoo Fake News

**Date:** 24 December 2026
**Repository:** `ETHIOPIAN-MISINFORMATION-DETECTION-IMPLEMENTATION`, branch `implementation-phase`
**Original repository:** not touched.

## 1. What already exists

| Area | Current state |
|---|---|
| Afaan Oromoo fake news data | **None.** `data/raw/misinformation/` contains only the Amharic file. `data/processed/misinformation/afaan_oromoo/` contains only `.gitkeep`. |
| Afaan Oromoo fake news experiments | Only empty folders with `.gitkeep` under `experiments/misinformation/afaan_oromoo/`. |
| Afaan Oromoo fake news model | **None.** `artifacts/models/` holds five models, and none is for this task. |
| Earlier audit | `reports/data_collection_and_preparation/AFAAN_OROMOO_FAKE_NEWS_DATASET_AUDIT.md` records the task as blocked and gives a collection and annotation plan. |
| Amharic fake news | Working. Data from Hailu (2024), model TF-IDF with Linear SVM, test macro-F1 0.971. **Not changed by this task.** |

## 2. Existing code that this task can reuse

| Need | Existing file | Notes |
|---|---|---|
| Task definition | `src/data/registry.py` | `fake_news_afaan_oromoo` already exists with labels Fake and Real, and `trainable=False` with a reason. |
| Data loading | `src/data/load_raw.py` | No loader for this task yet. |
| Splitting and leakage checks | `src/data/prepare.py`, `src/data_validation/leakage.py` | Stratified split that keeps near-copies together, seed 42. |
| Afaan Oromoo preprocessing | `src/preprocessing/text_normalization.py` | `preprocess(text, "afaan_oromoo")` repairs encoding, masks links, emails and handles, unifies apostrophes, keeps double letters and negation, and does not remove stop words. |
| Code-switching detection | `src/preprocessing/code_switching.py` | Rule-based. |
| Training | `src/models/train_classical.py`, `src/models/train_transformer.py` | TF-IDF with Logistic Regression and Linear SVM; transformer fine-tuning. Both read the task list from the registry. |
| Evaluation | `src/evaluation/metrics.py`, `src/evaluation/error_analysis.py` | Accuracy, macro-F1, per-class scores, confidence ranges, error slices. |
| Prediction | `src/models/predictor.py` | Loads the model for the exact task and language. |
| API | `app/backend/main.py` | `/predict` already accepts `fake_news` with `afaan_oromoo` and returns error 503 with the reason. Adds a warning that the model cannot check facts. |
| Web page | `app/frontend/streamlit_app.py` | Shows only tasks with a model, and lists unavailable tasks with the reason. |
| Tests | `tests/` | 76 tests. `test_api.py` checks the 503 response for this task. |

**Conclusion:** no new model, API or page code is needed. Once a valid dataset exists, the task needs a loader, `trainable=True`, data preparation, training and evaluation.

## 3. Dependencies

- `requirements.txt`: pandas, numpy, scipy, scikit-learn, joblib, openpyxl, fastapi, pydantic, uvicorn, httpx, streamlit.
- `requirements-dev.txt`: pytest, shap, lime.
- `requirements-transformer.txt`: torch, transformers, accelerate, tokenizers, sentencepiece, peft.

## 4. Data protection

- `.gitignore` excludes `data/**`, except README files and `.gitkeep` placeholders. A test path under `data/raw/misinformation/afaan_oromoo/` is confirmed as ignored.
- `.gitignore` also excludes `/artifacts/` and model weight files.
- `.dockerignore` keeps data and models out of the Docker image.

## 5. Missing information

- No Afaan Oromoo Fake/Real dataset is present locally.
- Whether any outside source can supply one is checked in Phase 2.
