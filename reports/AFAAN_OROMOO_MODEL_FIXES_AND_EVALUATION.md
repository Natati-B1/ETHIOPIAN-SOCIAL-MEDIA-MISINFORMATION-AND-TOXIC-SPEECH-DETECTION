# Afaan Oromoo Models: Fixes and Evaluation

**Date:** 24 December 2026
**Details:** `AFAAN_OROMOO_SENTIMENT_INVESTIGATION.md` and `AFAAN_OROMOO_HATE_SPEECH_INVESTIGATION.md`
**Numbers:** `experiments/diagnostics/oromo_samples_v1/evaluation.json`

## 1. What was wrong and what caused it

| Task | Cause | Bug found? |
|---|---|---|
| Sentiment | Too little training data (1,344 posts). The model is unsure about almost every post and is right 44% of the time. | No |
| Hate speech | The model learned from real Facebook comments. The sample sentences are formal statements, and their words appear mostly in Free posts. The model misses this polite kind of hate speech. | No |

## 2. What was changed

**No model was retrained, replaced or edited.** The Amharic models and all model files are unchanged.

One change was made to the application:

- **New warning.** When the model gives probabilities and no class reaches 50%, the API and the web page now say: *"The model is not confident about this text: no class reached 50%. Treat the label as uncertain."*
- **Why:** on the Afaan Oromoo sentiment test set, 99.7% of posts get no class at or above 50%, and the model is right for only 43.9% of them. Before this change, the page showed labels such as "Neutral 36%" without saying that the model was unsure.
- **Files:** `app/backend/main.py` and a new test in `tests/test_api.py`.
- **Effect on other tasks:** the warning also appears for Amharic sentiment, where 93.8% of test posts are below 50%. The Amharic model itself is unchanged. The Afaan Oromoo hate speech model never went below 50% on its test set.

## 3. Changes considered and not made

| Possible change | Why it was not made |
|---|---|
| Serve the Linear SVM for sentiment | Its test score is slightly higher (0.454 against 0.442), but its validation score is lower (0.404 against 0.418). Choosing by test score would make the test score unreliable. |
| Serve AfriBERTa for sentiment | Test macro-F1 0.446, almost the same as 0.442. It matched 4 of the 6 sample sentences but predicted both Negative examples wrongly. It is also about 14 times slower. |
| Other settings of `C` | Already tried. The current values had the best validation scores. |
| Train sentiment on the local 7,895-comment corpus | Its source, license and annotation are not verified. |
| Change the hate speech output for the sample sentences | This would force the result. The model is 93% accurate on real posts. |

## 4. How the models were tested

- Each served model was run again on its own validation and test files.
- The 12 sample sentences were sent through the running application.
- The sample labels are the expected labels given in the task. **They have not been checked by an Afaan Oromoo speaker.**

## 5. Afaan Oromoo sentiment results

Training: 1,344 posts (Neutral 569, Negative 442, Positive 333). Validation: 288. Test: 288.

| Measure | Validation | Test |
|---|---|---|
| Accuracy | 0.424 | 0.441 |
| Macro-F1 | 0.418 | 0.442 |
| Weighted-F1 | 0.426 | 0.439 |

Test results per class:

| Class | Precision | Recall | F1 | Posts |
|---|---|---|---|---|
| Negative | 0.440 | 0.473 | 0.456 | 93 |
| Neutral | 0.500 | 0.358 | 0.417 | 123 |
| Positive | 0.390 | 0.542 | 0.454 | 72 |

Test confusion matrix (rows: true label, columns: prediction):

| True \ Predicted | Negative | Neutral | Positive |
|---|---|---|---|
| Negative | 44 | 25 | 24 |
| Neutral | 42 | 44 | 37 |
| Positive | 14 | 19 | 39 |

Sample sentences:

| # | Expected | Predicted | Negative | Neutral | Positive | Correct? |
|---|---|---|---|---|---|---|
| 1 | Positive | Neutral | 0.309 | 0.360 | 0.331 | No |
| 2 | Neutral | Neutral | 0.344 | 0.403 | 0.254 | Yes |
| 3 | Negative | Neutral | 0.314 | 0.387 | 0.300 | No |
| 4 | Positive | Positive | 0.318 | 0.315 | 0.368 | Yes |
| 5 | Neutral | Neutral | 0.337 | 0.356 | 0.307 | Yes |
| 6 | Negative | Neutral | 0.306 | 0.389 | 0.305 | No |

All six now show the "not confident" warning.

## 6. Afaan Oromoo hate speech results

Training: 12,626 posts (Hate 6,452, Free 6,174). Validation: 2,705. Test: 2,706.

| Measure | Validation | Test |
|---|---|---|
| Accuracy | 0.924 | 0.930 |
| Macro-F1 | 0.924 | 0.930 |
| Weighted-F1 | 0.924 | 0.930 |

Test results per class:

| Class | Precision | Recall | F1 | Posts |
|---|---|---|---|---|
| Free | 0.939 | 0.916 | 0.927 | 1,323 |
| Hate | 0.922 | **0.943** | 0.932 | 1,383 |

Test confusion matrix (rows: true label, columns: prediction):

| True \ Predicted | Free | Hate |
|---|---|---|
| Free | 1,212 | 111 |
| Hate | 79 | 1,304 |

Sample sentences:

| # | Expected | Predicted | Free | Hate | Correct? |
|---|---|---|---|---|---|
| 1 | Free | Free | 0.651 | 0.349 | Yes |
| 2 | Hate | Free | 0.645 | 0.355 | No |
| 3 | Free | Free | 0.931 | 0.069 | Yes |
| 4 | Hate | Free | 0.679 | 0.322 | No |
| 5 | Free | Free | 0.736 | 0.264 | Yes |
| 6 | Hate | Free | 0.867 | 0.133 | No |

## 7. Application checks

- 76 automated tests pass, including the new warning test.
- The Docker application was rebuilt. Both parts report healthy.
- The sample sentiment sentence shows the new warning. The hate speech sentence and an Amharic sentiment sentence behave as before.

## 8. Remaining limitations

- **Sentiment needs more verified Afaan Oromoo data.** Changing the model will not fix a lack of data. The official AfriSenti training file should be reported to its maintainers, because it contains English text.
- **Hate speech:** the model is weak on politely worded hate speech. Fixing this needs real posts of that kind, labeled by people. Made-up sentences must not be added to the training data.
- The sample labels still need checking by an Afaan Oromoo speaker.
- The AfriSenti license is still unclear, so the sentiment data and model must stay private.
