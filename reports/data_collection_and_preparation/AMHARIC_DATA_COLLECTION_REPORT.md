# Amharic Sentiment Dataset Collection Report

## 1. Objective

This report documents the collection and source identification of the
Amharic sentiment dataset used in the project's sentiment-analysis work.

## 2. Dataset source

- Dataset: AfriSenti
- Repository: `masakhane/afrisenti`
- Configuration: `amh`
- Source files:
  - `data/amh/train.tsv`
  - `data/amh/dev.tsv`
  - `data/amh/test.tsv`
- Pinned source revision:
  `eb42667d2e83d0081864767b47681fbaf00144fb`

The pinned revision supports reproducible retrieval. The original
download date and original download revision were not established.

## 3. Dataset split inventory

| Split | Source split | Records |
|---|---|---:|
| Training | train | 5,984 |
| Validation | dev | 1,497 |
| Test | test | 1,999 |
| **Total** | | **9,480** |

The validation split is the project's name for the source `dev` split.

## 4. Data schema

The source data uses the following principal fields:

- `tweet`: text of the social-media post.
- `label`: sentiment annotation.

The collection workflow validates the presence of these fields,
record counts, and non-missing values.

## 5. Collection implementation

The reproducible download implementation is:

`src/data_collection/download_afrisenti_amharic.py`

The script:
- Uses the Hugging Face dataset repository.
- Pins the source revision.
- Retrieves the three Amharic split files.
- Stores them under `data/raw/sentiment/amharic/`.
- Checks required columns and expected row counts.
- Preserves existing files rather than silently replacing them.

## 6. Data handling and licensing

The source repository contains conflicting license declarations.
The applicable redistribution terms remain unresolved.

Raw files and other tweet-containing artifacts must therefore remain
outside the public Git repository pending clarification.

See `AMHARIC_DATA_LICENSE_REVIEW.md` for the project's handling
decision and required follow-up.

## 7. Related project artifacts

- Raw-data location: `data/raw/sentiment/amharic/`
- Collection code: `src/data_collection/download_afrisenti_amharic.py`
- Dataset audit: `AMHARIC_DATASET_AUDIT_LOG.md`
- Provenance: `AMHARIC_DATA_PROVENANCE.md`
- License review: `AMHARIC_DATA_LICENSE_REVIEW.md`

## 8. Limitations

The report records the audited dataset inventory and reproducible
source reference. It does not claim that the original collection date,
original download revision, or governing redistribution license
has been independently established.
