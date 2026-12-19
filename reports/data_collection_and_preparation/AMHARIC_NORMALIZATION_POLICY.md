# Amharic Text Normalization Policy v1.0

Project: GROUP_03_NLP_PROJECT
Scope: Amharic sentiment-analysis tokenizer development

## Purpose
Standardize whitespace while preserving meaningful linguistic,
orthographic, and expressive information.

## Audit evidence

| Result | Train | Validation |
|---|---:|---:|
| Total records | 5984 | 1497 |
| Existing normalized records changed | 1467 | 378 |
| Records explained by whitespace cleanup | 5984 | 1497 |
| Additional differences | 0 | 0 |

## Approved operation
- Collapse consecutive whitespace into one ordinary space.
- Remove leading and trailing whitespace.

## Preserve
- Ethiopic characters, including rare characters.
- Ethiopic numerals and Western digits.
- Latin text and mixed-language content.
- Emojis and variation selectors.
- Punctuation and repeated punctuation.
- Repeated Ethiopic letters.
- Combining marks.

## Not approved
- Fidel substitutions or merging visually similar characters.
- Removing rare characters, punctuation, digits, or emojis.
- Collapsing repeated punctuation or Ethiopic letters.
- Broad NFKC normalization.
- Transliteration or translation.

## Dataset handling
- Keep original tweet text unchanged.
- Use training data for rule development.
- Use validation data for verification and tokenizer evaluation.
- Keep test data untouched during design and selection.
- Store normalized outputs separately from original files.

## Implementation
re.sub(r"\s+", " ", str(text)).strip()

## Versioning
Any additional transformation requires evidence, review,
documentation, and evaluation before adoption.
