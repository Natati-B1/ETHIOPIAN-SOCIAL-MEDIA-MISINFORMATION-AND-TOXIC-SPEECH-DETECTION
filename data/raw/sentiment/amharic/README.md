# Amharic Sentiment Raw Data

## Dataset

- Dataset: AfriSenti
- Language: Amharic
- Task: Three-class sentiment classification
- Source repository: https://huggingface.co/datasets/masakhane/afrisenti
- Configuration: `amh`
- Revision observed during the project audit:
  `eb42667d2e83d0081864767b47681fbaf00144fb`

## Expected source splits

The source configuration contains train, validation, and test splits.
The audited split counts were:

| Split | Records |
|---|---:|
| Train | 5,984 |
| Validation | 1,497 |
| Test | 1,999 |
| Total | 9,480 |

## Data handling

Raw tweet data is retained in the project team's controlled storage.
Do not commit raw tweet files or other files reproducing tweet contents
to this public repository until redistribution rights are clarified.

The dataset repository metadata and dataset card have presented
conflicting license information during review. The applicable license,
attribution requirements, and redistribution permissions remain under
review. See the project's data collection and preparation reports.

## Reproducibility

The acquisition script is maintained in:

`src/data_collection/`

The original download date and the exact revision used for the
historical local download have not been independently established.
The revision above is the revision observed during the later audit,
not proof of the original download revision.
