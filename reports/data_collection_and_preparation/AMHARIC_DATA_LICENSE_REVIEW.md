# Amharic AfriSenti Dataset License Review

## Review status

**Status: Pending clarification from dataset maintainers.**

The redistribution terms for the AfriSenti Amharic dataset have not
been conclusively established.

## Conflicting license information

During dataset review, two different license declarations were found:

- Hugging Face dataset metadata/front matter indicates
  `CC-BY-NC-SA-2.0`.
- The dataset README indicates `CC BY 4.0`.

These declarations are not equivalent. The applicable license must be
confirmed with the dataset maintainers or another authoritative source
before redistribution.

## Repository handling decision

Until clarification is obtained:

1. Do not commit raw tweet datasets.
2. Do not commit cleaned or normalized CSV files containing tweet text.
3. Do not commit tokenized CSV files containing tweet text or token
   sequences derived from individual tweets.
4. Do not commit tokenizer vocabulary JSON files trained on the dataset.
5. Keep these assets in controlled local or institutional storage.
6. Permit review of source code, methodology documentation, and
   aggregate evaluation metrics that do not reproduce dataset records.

## Dataset identification

- Source repository: `masakhane/afrisenti`
- Configuration: `amh`
- Source revision used in the reproducible downloader:
  `eb42667d2e83d0081864767b47681fbaf00144fb`
- Splits: train, dev (validation), and test
- Total audited records: 9,480

The pinned revision identifies the version used by the current
reproducibility workflow. It does not establish the original download
date or resolve the license conflict.

## Required follow-up

Obtain written clarification from the dataset maintainers concerning:

- Which license governs the Amharic dataset files.
- Whether redistribution of raw and processed tweet text is permitted.
- Whether tokenizer vocabulary files derived from the dataset may
  be redistributed.
- Whether attribution or share-alike requirements apply to derived
  artifacts.

Record the response and date here when available.

## Important limitation

This document records a project-level risk-management decision.
It is not a legal opinion and does not independently determine
the dataset's governing license.
