# Amharic Dataset Provenance Record

## Dataset source
- Dataset: AfriSenti
- Hugging Face repository: https://huggingface.co/datasets/masakhane/afrisenti
- Configuration: amh
- Repository revision observed at audit time:
  eb42667d2e83d0081864767b47681fbaf00144fb
- License listed in dataset card: CC-BY-NC-SA-2.0
- Dataset card name: AfriSenti

## Source files and splits
The Hugging Face configuration identifies train, validation, and test
files under data/amh/.

| Split | Records |
|---|---:|
| Train | 5,984 |
| Validation | 1,497 |
| Test | 1,999 |
| Total | 9,480 |

## Local source comparison
All three local cleaned CSV files were compared against the corresponding
Hugging Face split using exact (tweet, label) pair frequencies.

Results:
- Train: exact match; no extra or missing occurrences.
- Validation: exact match; no extra or missing occurrences.
- Test: exact match; no extra or missing occurrences.

The local cleaned splits therefore match the records and occurrence
frequencies in the Hugging Face repository revision loaded during this audit.

## License and attribution
The dataset card lists CC-BY-NC-SA-2.0. Follow its attribution,
non-commercial, and ShareAlike conditions when using or distributing
the dataset or adapted material.

## Historical provenance limitations
- The exact revision originally downloaded has not been established.
- The original download date has not been recorded.
- The revision above is the revision observed during this audit.
- The earlier local file afrisenti_amharic_train_clean.csv had 5,983
  rows and is not an exact frequency match for the current Hugging Face
  training split of 5,984 rows.
- The current cleaned train, validation, and test splits do match the
  Hugging Face records exactly.

## Audit principle
Original source files were not modified during this audit.
