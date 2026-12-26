# Final Implementation Report

**Project:** Multilingual Social Media Misinformation and Toxic Speech Detection for Amharic, Afaan Oromoo and code-switched text
**Group:** 03
**Date:** 24 December 2026

## 1. Status

**Five of the six tasks work from data to interface.** The sixth, Afaan Oromoo fake news, is blocked because no dataset with verified Fake/Real labels was found.

The application runs in Docker **on a local computer only**. It has not been deployed on a public server.

## 2. The six tasks

| | Amharic sentiment | Afaan Oromoo sentiment | Amharic hate speech | Afaan Oromoo hate speech | Amharic fake news | Afaan Oromoo fake news |
|---|---|---|---|---|---|---|
| **Dataset** | AfriSenti `amh` | AfriSenti `orm`, dev and test files | Ayele et al. (2023) | Sherif, Mendeley | Hailu (2024) | None |
| **Rows (train / validation / test)** | 5,909 / 1,496 / 1,999 | 1,344 / 288 / 288 | 11,988 / 1,499 / 1,501 | 12,626 / 2,705 / 2,706 | 5,726 / 1,227 / 1,227 | - |
| **Source and license** | Known source, license conflict | Known source, license conflict | Known source, no license stated | CC BY 4.0 | Original license not found | - |
| **Served model** | Logistic Regression | Logistic Regression | Linear SVM | Logistic Regression | Linear SVM | None |
| **Text units** | Words and characters | Words and characters | Words and characters | Words and characters | Words and characters | - |
| **MLM adaptation** | Not run | Not run | Not run | Not run | Not run | Not run |
| **Training** | Done | Done, plus AfriBERTa | Done | Done | Done | Blocked |
| **Test macro-F1** | 0.512 | 0.442 | 0.672 | 0.930 | 0.971 | - |
| **Mixed-language test** | 0.482 (298 rows) | 4 rows, too few | 0.565 (211 rows) | 8 rows, too few | 0.974 (264 rows) | - |
| **SHAP and LIME** | Done | Done | Done | Done | Done | - |
| **API** | Works | Works | Works | Works | Works | Returns error 503 with a reason |
| **Interface** | Available | Available | Available | Available | Available | Listed as unavailable |
| **Docker, local** | Works | Works | Works | Works | Works | Returns error 503 |

Full results are in `reports/MODEL_COMPARISON_REPORT.md`.

## 3. Requirement checklist

### Completed
- Text cleaning, with Fidel normalization for Amharic and Qubee normalization for Afaan Oromoo
- Checks for duplicates, conflicting labels and leakage between splits
- Two classical models for each of the five available datasets
- Comparison of custom and pretrained tokenizers
- Test results with 95% ranges, scores per class and error analysis
- SHAP and LIME explanations
- FastAPI backend and Streamlit interface
- 75 automated tests, all passing
- Docker setup, built and tested locally
- Audit and collection plan for Afaan Oromoo fake news

### Partially completed
- **Transformers:** one model was fine-tuned on one dataset (AfriBERTa small, Afaan Oromoo sentiment). Larger models were not run.
- **Code-switching:** mixed text is kept, detected and measured. The detector uses simple rules, no model was trained for mixed text, and the Afaan Oromoo test rows are too few.
- **Dataset licenses:** all were reviewed, but only one is clear.
- **Deployment:** local Docker only.

### Blocked
- **Afaan Oromoo fake news:** needs data with verified labels.
- **Publishing the data or models:** needs answers from the dataset authors.

### Future work
- **MLM adaptation and LoRA:** the code exists but was **never run**. No result can be claimed.
- AfroXLMR and XLM-R on a GPU
- A mixed-language test set labeled by people
- Public deployment, once the licenses are settled

## 4. Problems found in the data

| Problem | What was done |
|---|---|
| The AfriSenti Oromo training file contains English text | Not used. The dev and test files were split again. |
| Badly encoded characters appeared mostly in one Afaan Oromoo hate speech class | Repaired before training |
| "See More" button text appeared mostly in Real news | Removed |
| Outlet names and links appear mostly in Real news | Measured: removing them changes macro-F1 from 0.971 to 0.967 |
| Copies and conflicting labels | Removed, or kept within one split |

Details are in `reports/DATASET_LIMITATIONS.md`.

## 5. What was tested

| Check | Result |
|---|---|
| Automated tests | 75 passed. They use artificial text only. |
| Docker containers | Backend and interface both report healthy |
| Five tasks through the API in Docker | All return a prediction |
| Afaan Oromoo fake news through the API | Error 503 with an explanation |
| Interface in Docker | An Amharic sentence with English words returned Positive, with a mixed-language warning. The percentages matched the API. |
| Speed of the classical models | About 2 to 7 ms per text (median) |

**One thing to check by hand:** when a test tool filled the text box all at once and clicked Analyze immediately, the page once answered "Enter some text first". A second click worked, and text entered key by key worked on the first click. Try pasting a post before the demonstration.

**Not tested:** many users at once, a public server and phones.

## 6. How to run everything

Run these commands from the project folder in PowerShell. `README.md` explains setup, and `data/README.md` explains which datasets to download by hand.

**Prepare data and train:**

```powershell
.\.venv\Scripts\python.exe -m src.data.prepare
.\.venv\Scripts\python.exe -m src.models.train_classical --run-id my_run
.\.venv\Scripts\python.exe -m src.explainability.explain --run-id my_run
```

**Tests:**

```powershell
.\.venv\Scripts\python.exe -m pytest
```

**Application with Docker:**

```powershell
docker compose up --build
```

Then open http://127.0.0.1:8501. To stop it, run `docker compose down`.

**Transformer experiment** (install `requirements-transformer.txt` first):

```powershell
.\.venv\Scripts\python.exe -m src.models.train_transformer --dataset sentiment_afaan_oromoo --model castorini/afriberta_small --run-id my_run --max-length 96
```

The recorded run loaded the same model from a local folder.

## 7. Responsible use

- A prediction is an estimate, not proof. The interface and the API both say so.
- Do not remove posts or punish people because of a prediction alone.
- The hate speech models react to ethnic and political names, so harmless posts that mention a group can be marked wrongly.
- The backend does not store submitted text.
