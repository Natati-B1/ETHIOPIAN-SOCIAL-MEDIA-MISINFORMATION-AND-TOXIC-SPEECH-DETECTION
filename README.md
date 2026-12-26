# ETHIOPIAN-SOCIAL-MEDIA-MISINFORMATION-AND-TOXIC-SPEECH-DETECTION
Multilingual Social Media Misinformation and Toxic Speech Detection for Amharic, Afaan Oromoo and code-switched text.

University NLP project, Group 03.

> Predictions are automated estimates. They are not proof that a statement is true or false.

## About the project

**Problem.** Harmful and misleading posts spread quickly on Ethiopian social media, but few language tools support Amharic and Afaan Oromoo, especially when people mix them with English.

**Objectives**

1. Classify sentiment, hate speech and fake news in both languages.
2. Keep mixed-language text and measure how well the models handle it.
3. Compare simple models, transformers and tokenizers fairly.
4. Explain predictions, and offer them through an API and a web page.

## What works

| Task | Labels | Served model | Test macro-F1 |
|---|---|---|---|
| Amharic sentiment | Negative, Neutral, Positive | TF-IDF + Logistic Regression | 0.512 |
| Afaan Oromoo sentiment | Negative, Neutral, Positive | TF-IDF + Logistic Regression | 0.442 |
| Amharic hate speech | Hate, Normal, Offensive | TF-IDF + Linear SVM | 0.672 |
| Afaan Oromoo hate speech | Hate, Free | TF-IDF + Logistic Regression | 0.930 |
| Amharic fake news | Fake, Real | TF-IDF + Linear SVM | 0.971 |
| Afaan Oromoo fake news | Fake, Real | **None:** no verified dataset exists | - |

The fake news score shows how well the model separates two collections of posts. It does not measure fact-checking. Read [the dataset limitations](reports/DATASET_LIMITATIONS.md) before using any of these numbers.

## How it works

1. **Data.** We use published research datasets and collected no new posts. Copies and conflicting labels are handled so that test posts do not appear in training.
2. **Cleaning.** Broken characters are repaired. Links, emails and usernames are masked. The original text is kept in a separate column.
   - *Amharic (Fidel):* letters with the same sound are changed to one form, such as ሠ to ሰ.
   - *Afaan Oromoo (Qubee):* apostrophes are unified, and double letters are kept because they change meaning.
3. **Text units.** The served models use words, word pairs and short character sequences (TF-IDF). Custom BPE and WordPiece tokenizers were compared with pretrained ones, but no served model uses them.
4. **Training.** Logistic Regression and Linear SVM are trained for each dataset. The served model is chosen by its validation score, never by its test score.
5. **Transformers.** AfriBERTa small was fine-tuned on Afaan Oromoo sentiment. It scored 0.446 on the test set, about the same as the served model.
6. **Language model adaptation.** Code for MLM adaptation and LoRA is included but **has not been run**.
7. **Explanations.** SHAP shows influential words across many posts, and LIME explains single posts.

## Code-switching

Mixed-language text is kept, and simple rules detect it. The API then adds a warning to the result.

| Dataset | Mixed test rows | Macro-F1, mixed | Macro-F1, one language |
|---|---|---|---|
| Amharic sentiment | 298 | 0.482 | 0.515 |
| Amharic hate speech | 211 | 0.565 | 0.687 |
| Amharic fake news | 264 | 0.974 | 0.967 |

Afaan Oromoo has only 4 and 8 mixed test rows, which is too few to judge. The detector misses many Afaan Oromoo and English mixtures.

## Setup

You need Python 3.13. The commands below are for Windows PowerShell and run from the project folder.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## Get the data and train

Datasets and trained models are not in this repository because some licenses are unclear. [data/README.md](data/README.md) explains the two files you must download by hand.

```powershell
.\.venv\Scripts\python.exe -m src.data.prepare
.\.venv\Scripts\python.exe -m src.models.train_classical --run-id my_run
.\.venv\Scripts\python.exe -m src.explainability.explain --run-id my_run
```

A run never overwrites an earlier report, so choose a new `--run-id` each time. The served model in `artifacts/models/` is replaced by the newest run.

## Run the application

Start the backend and the interface in two terminals:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.backend.main:app --port 8000
```

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/frontend/streamlit_app.py
```

- Interface: http://127.0.0.1:8501
- API documentation: http://127.0.0.1:8000/docs

With Docker Desktop running, one command starts both. Train the models first.

```powershell
docker compose up --build
```

Docker was tested on a local computer. There is no public deployment.

## API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Status and the models that are available |
| `GET /tasks` | All six tasks, their labels and why any are unavailable |
| `POST /predict` | Classify one text |

```json
{"text": "ሰላም ለሁላችሁም", "language": "amharic", "task": "hate_speech"}
```

`language` is `amharic` or `afaan_oromoo`. `task` is `sentiment`, `hate_speech` or `fake_news`. A missing model returns error 503 with a reason. A model for one language is never used for the other. Submitted text is not stored.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Tests use artificial text only.

## Transformers (GPU recommended)

On Google Colab, choose a GPU runtime, clone the repository, copy your prepared `data/processed/model_ready` folder into it, and run:

```bash
pip install transformers==5.27.1 accelerate sentencepiece peft
python -m src.models.train_transformer --dataset hate_speech_amharic --model Davlan/afro-xlmr-base --run-id gpu_v1
python -m src.models.train_transformer --dataset fake_news_amharic --model Davlan/afro-xlmr-base --run-id gpu_v1 --max-length 256
```

Add `--lora` to train small adapter layers only. `src/models/adapt_mlm.py` adapts a language model to Amharic or Afaan Oromoo before fine-tuning.

## Project layout

| Folder | Contents |
|---|---|
| `src/data`, `src/data_validation` | Dataset registry, loaders, leakage checks and splits |
| `src/preprocessing` | Fidel and Qubee normalization, code-switching detection |
| `src/tokenization` | Tokenizer comparison |
| `src/models` | Training and prediction |
| `src/evaluation`, `src/explainability` | Metrics, error analysis, SHAP and LIME |
| `app` | FastAPI backend and Streamlit interface |
| `experiments` | Results without message text |
| `reports` | Audits, comparisons and implementation reports |

## Reports

- [Final implementation report](reports/FINAL_IMPLEMENTATION_REPORT.md)
- [Model comparison](reports/MODEL_COMPARISON_REPORT.md)
- [Dataset limitations](reports/DATASET_LIMITATIONS.md)
- [Afaan Oromoo fake news audit](reports/data_collection_and_preparation/AFAAN_OROMOO_FAKE_NEWS_DATASET_AUDIT.md)
- Afaan Oromoo fake news implementation: [reports/afaan_oromoo_fake_news/FINAL_IMPLEMENTATION_REPORT.md](reports/afaan_oromoo_fake_news/FINAL_IMPLEMENTATION_REPORT.md)
- Second source search: [reports/afaan_oromoo_fake_news/ADDITIONAL_SOURCE_SEARCH.md](reports/afaan_oromoo_fake_news/ADDITIONAL_SOURCE_SEARCH.md)
- Afaan Oromoo model checks: [sentiment](reports/AFAAN_OROMOO_SENTIMENT_INVESTIGATION.md), [hate speech](reports/AFAAN_OROMOO_HATE_SPEECH_INVESTIGATION.md), [fixes and evaluation](reports/AFAAN_OROMOO_MODEL_FIXES_AND_EVALUATION.md)

## Known limitations

- The fake news model learned writing patterns. It cannot check facts.
- Sentiment results are weak in both languages.
- The hate speech models react to ethnic and political names and can wrongly flag harmless posts.
- When no class reaches 50%, the application warns that the model is not confident. This happens often for sentiment in both languages.
- Mixed-language results come from rules, not from human labels.
- Most dataset licenses are unclear, so data and trained models are not published.

## Future work

- Collect Afaan Oromoo news with verified labels, and more sentiment examples
- Train AfroXLMR on a GPU with several seeds, then try MLM adaptation and LoRA
- Build a mixed-language test set labeled by people
- Deploy publicly once the licenses are settled

## Data sources and licenses

| Source | License |
|---|---|
| AfriSenti, `masakhane/afrisenti` | Conflicting: CC BY-NC-SA 2.0 and CC BY 4.0. We follow the stricter one. |
| Ayele et al. (2023), *Exploring Amharic Hate Speech Data Collection and Classification Approaches*, RANLP | None stated |
| Sherif, *Afaan Oromo Facebook posts and comments hate speech dataset*, Mendeley Data, DOI 10.17632/r2vwjw5rbx.1 | CC BY 4.0. Changes: cleaned, duplicates removed and split again. |
| Hailu, M. (2024), *Amharic Fake News Detection Dataset* | MIT in the repository we used. No license found from the original author. |
