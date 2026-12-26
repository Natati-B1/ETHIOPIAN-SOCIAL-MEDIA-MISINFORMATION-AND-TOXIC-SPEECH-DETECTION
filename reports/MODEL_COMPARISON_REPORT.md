# Model Comparison Report

**Date:** 24 December 2026
**Data behind this report:** `experiments/classical/`, `experiments/transformer/v1/`, `experiments/diagnostics/v2/` and `experiments/tokenization/v2/`

## 1. Main findings

- **Hate speech in Afaan Oromoo (0.930) and fake news in Amharic (0.971) score highest.** The fake news score shows that two collections of posts can be told apart. It does not measure fact-checking.
- **Sentiment is weak in both languages** (0.512 and 0.442).
- **Logistic Regression and Linear SVM are practically tied**, except on Amharic sentiment, where Logistic Regression is clearly better on the test set.
- **The one transformer we trained did not clearly beat the simple models.** AfriBERTa small scored 0.446 on Afaan Oromoo sentiment.
- **Mixed-language text lowers the Amharic hate speech score** from 0.687 to 0.565.

## 2. How the models were compared

- All models use the same cleaned text and the same training, validation and test rows.
- The setting `C` and the served model were chosen by **validation** macro-F1.
- Macro-F1 is the main metric because it gives every class equal weight.
- The 95% ranges come from bootstrap resampling of the test set.
- Seed: 42. Each model was trained once per setting, so variation between seeds was not measured.

Some datasets were cleaned again after problems were found, and the models were then retrained and tested again (runs `v1` to `v3`). The fixes were made because of data faults, not to raise the score, but the test sets were scored more than once.

## 3. Classical models on the test set

| Dataset | Model | C | Validation macro-F1 | Test macro-F1 (95% range) | Test accuracy | Served |
|---|---|---|---|---|---|---|
| Amharic sentiment | Logistic Regression | 0.1 | 0.542 | **0.512** (0.488-0.533) | 0.567 | Yes |
| | Linear SVM | 0.1 | 0.540 | 0.441 (0.418-0.462) | 0.441 | |
| Afaan Oromoo sentiment | Logistic Regression | 0.1 | 0.418 | 0.442 (0.386-0.499) | 0.441 | Yes |
| | Linear SVM | 0.1 | 0.404 | 0.454 (0.396-0.509) | 0.462 | |
| Amharic hate speech | Logistic Regression | 1.0 | 0.690 | 0.672 (0.648-0.697) | 0.693 | |
| | Linear SVM | 0.1 | 0.705 | 0.672 (0.647-0.698) | 0.698 | Yes |
| Afaan Oromoo hate speech | Logistic Regression | 3.0 | 0.924 | 0.930 (0.920-0.939) | 0.930 | Yes |
| | Linear SVM | 0.3 | 0.923 | 0.930 (0.920-0.939) | 0.930 | |
| Amharic fake news | Logistic Regression | 3.0 | 0.973 | 0.970 (0.960-0.980) | 0.970 | |
| | Linear SVM | 0.3 | 0.976 | 0.971 (0.961-0.980) | 0.971 | Yes |

On Afaan Oromoo sentiment the SVM has a slightly higher test score. It is not served, because choosing a model by its test score would make that score unreliable.

**Always guessing the most common training class** gives a macro-F1 of 0.067, 0.200, 0.212, 0.338 and 0.340, in the order of the table. Every trained model beats this.

## 4. Scores per class, served models

| Dataset | Class | Precision | Recall | F1 |
|---|---|---|---|---|
| Amharic sentiment | Negative | 0.861 | 0.560 | 0.679 |
| | Neutral | 0.194 | 0.576 | 0.290 |
| | Positive | 0.550 | 0.582 | 0.565 |
| Afaan Oromoo sentiment | Negative | 0.440 | 0.473 | 0.456 |
| | Neutral | 0.500 | 0.358 | 0.417 |
| | Positive | 0.390 | 0.542 | 0.454 |
| Amharic hate speech | Hate | 0.763 | 0.735 | 0.749 |
| | Normal | 0.666 | 0.716 | 0.690 |
| | Offensive | 0.592 | 0.561 | 0.576 |
| Afaan Oromoo hate speech | Hate | 0.922 | 0.943 | 0.932 |
| | Free | 0.939 | 0.916 | 0.927 |
| Amharic fake news | Fake | 0.965 | 0.975 | 0.970 |
| | Real | 0.976 | 0.967 | 0.971 |

**Amharic sentiment:** 414 of 1,337 Negative test posts were predicted as Neutral. Negative posts are 26% of training data but 67% of test data, so the model expects far fewer of them than it meets.

**Amharic hate speech:** 110 of 535 Normal posts were wrongly marked as Hate. A person should review any such result before acting on it.

## 5. Transformer

One run was completed, on a CPU.

| Model on Afaan Oromoo sentiment | Validation macro-F1 | Test macro-F1 (95% range) | Test accuracy | Time per text |
|---|---|---|---|---|
| Logistic Regression | 0.418 | 0.442 (0.386-0.499) | 0.441 | 2.7 ms |
| Linear SVM | 0.404 | 0.454 (0.396-0.509) | 0.462 | 4.3 ms |
| AfriBERTa small, fine-tuned | **0.468** | 0.446 (0.393-0.501) | 0.444 | 36.7 ms |

- **Settings:** 5 epochs, learning rate 2e-5, batch size 16, at most 96 tokens. Training took 27 minutes.
- **Result:** its validation score is higher, but its test score is about the same. The test set has only 288 rows, and the ranges overlap almost completely.
- **Served model:** Logistic Regression. The transformer adds no clear accuracy and is about 14 times slower.
- The validation score was still rising at the last epoch, so longer training might help.

**Not run:** AfroXLMR and XLM-R. They need a GPU.

### An earlier result by the team
A Colab notebook records AfroXLMR on Amharic fake news with 0.980 accuracy and macro-F1. It used a different random split, its model file is not in this project, and we did not repeat it. **It cannot be compared directly with the 0.971 above.**

## 6. Mixed-language text

A rule-based detector found these rows. People did not label them.

| Dataset | Mixed rows | Macro-F1, mixed | Macro-F1, one language |
|---|---|---|---|
| Amharic sentiment | 298 | 0.482 | 0.515 |
| Amharic hate speech | 211 | 0.565 | 0.687 |
| Amharic fake news | 264 | 0.974 | 0.967 |
| Afaan Oromoo hate speech | 8 | Too few to judge | 0.930 |
| Afaan Oromoo sentiment | 4 | Too few to judge | 0.441 |

For Amharic, "mixed" means that Fidel and Latin letters appear together. This includes foreign names and outlet names, not only real code-switching.

## 7. Word forms and difficult text

| Served model | 0-10% unseen words | 10-30% | Over 30% |
|---|---|---|---|
| Amharic sentiment | 0.723 (66 rows) | 0.518 | 0.492 |
| Afaan Oromoo sentiment | 0.395 (36 rows) | 0.429 | 0.473 |
| Amharic hate speech | 0.731 | 0.655 | 0.650 |
| Afaan Oromoo hate speech | 0.944 | 0.923 | 0.903 |
| Amharic fake news | 0.968 | 0.961 | 0.946 (34 rows) |

Scores usually fall when a text contains more words that were never seen in training. Amharic and Afaan Oromoo build many forms of one word, which makes this common. Afaan Oromoo sentiment does not follow the pattern, but its groups are small.

Texts with a negation pattern scored lower than texts without one for Amharic sentiment (0.469 against 0.517).

## 8. Does the fake news model use shortcuts?

| Test | Macro-F1 |
|---|---|
| Rule only: a publisher marker means Real | 0.773 |
| Linear SVM, normal text | 0.971 |
| Linear SVM, publisher markers removed | 0.967 |

Publisher markers alone give a lot away, but removing them barely changes the model's score. Differences in topic, style and source may still explain much of the result.

## 9. Tokenizers

Average number of pieces per word. Lower means that words are split less.

| Dataset | BPE 8,000 | WordPiece 8,000 | AfroXLMR and XLM-R | AfriBERTa |
|---|---|---|---|---|
| Amharic sentiment | 1.672 | 1.742 | 2.222 | 1.572 |
| Afaan Oromoo sentiment | 1.561 | 1.578 | 2.419 | 1.594 |
| Amharic hate speech | 1.588 | 1.651 | 2.208 | 1.601 |
| Afaan Oromoo hate speech | 1.408 | 1.446 | 2.475 | 1.603 |
| Amharic fake news | 1.552 | 1.628 | 2.208 | 1.478 |

This measures splitting only, not accuracy. **The served models do not use these tokenizers.** They use whole words and short character sequences.

## 10. What to do next

1. Run AfroXLMR on a GPU for all five datasets, with at least three seeds.
2. Collect more Afaan Oromoo sentiment data. This matters more than changing the model.
3. Test the fake news model on posts from new sources and dates.
4. Build a mixed-language test set labeled by people.
