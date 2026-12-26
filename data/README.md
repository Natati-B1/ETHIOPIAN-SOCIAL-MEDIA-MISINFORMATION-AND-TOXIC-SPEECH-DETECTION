# Data

Datasets are kept on local machines and ignored by Git. Never commit files that contain messages.

`python -m src.data.prepare` downloads AfriSenti and the Amharic hate speech data by itself. Two datasets must be downloaded by hand:

| Dataset | Where to get it | Where to save it |
|---|---|---|
| Afaan Oromoo hate speech | https://data.mendeley.com/datasets/r2vwjw5rbx/1 | `data/raw/hate_speech/afaan_oromoo/Posts.xlsx` and `Labels.xlsx` |
| Amharic fake news | https://github.com/erKrishna26/Amharic-language-FakeNews-detection | `data/raw/misinformation/amharic/Merged _Fakenews_Data (1).xlsx` |

The second file is called `Merged _Fakenews_Data.xlsx` on GitHub, so add ` (1)` to its name.

Prepared files are written to `data/processed/model_ready/<task>_<language>/` as `train.csv`, `validation.csv` and `test.csv`:

| Column | Meaning |
|---|---|
| `id` | Row number in the source |
| `text` | Original text, unchanged |
| `model_text` | Cleaned text used by the models |
| `label` | Class |
| `code_switched` | Result of the rule-based detector, not a human label |

See `reports/DATASET_LIMITATIONS.md` for sources, licenses and known problems.
