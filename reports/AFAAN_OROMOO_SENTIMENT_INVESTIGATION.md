# Afaan Oromoo Sentiment: Investigation

**Date:** 24 December 2026
**Reported problem:** "Tajaajilli kun baay'ee gaarii ture. Baay'een gammade." was predicted **Neutral** (Neutral 36%, Positive 33%, Negative 31%) instead of Positive.

## 1. Short answer

**The model and the application work correctly. The model itself is weak.** It was trained on only 1,344 posts, and on its own test data it is right only 44% of the time. For 99.7% of test posts, no class reaches 50%. The reported result is typical for this model, not a fault in one sentence.

I found no bug in the labels, preprocessing, model loading or evaluation. I did not retrain or replace the model, because no available change improved it on independent data (see `AFAAN_OROMOO_MODEL_FIXES_AND_EVALUATION.md`).

## 2. Checks

| # | Question | Finding | Evidence |
|---|---|---|---|
| 1 | Was the model trained? | Yes. TF-IDF with Logistic Regression, run `v3`, saved 24 December at 8:17 PM. | `artifacts/models/sentiment_afaan_oromoo/metadata.json` |
| 2 | Is the correct dataset used? | Yes. AfriSenti Afaan Oromoo, revision `eb42667d`. All 2,492 posts are in Latin script. The published `orm` training file actually contains the English training set, so only the dev and test files are used. | `src/data/load_raw.py`; raw files |
| 3 | Are there enough examples of each class? | **No.** Training has 1,344 posts: Neutral 569, Negative 442, Positive 333. | `experiments/data_preparation/sentiment_afaan_oromoo.json` |
| 4 | Are the labels correct? | Labels are the published AfriSenti labels. 452 posts whose identical text had different labels were removed. The remaining labels were not re-checked by people. | Preparation report |
| 5 | Is the dataset balanced? | Only partly. Neutral is 42% of training data. Class weights are used in training. Always guessing Neutral gives 42.7% accuracy; the model reaches 44.1%. | Test evaluation |
| 6 | Does preprocessing remove important words? | No. For the sample sentence, preprocessing only lowercases the text: `tajaajilli kun baay'ee gaarii ture. baay'een gammade.` Apostrophes are kept. | `src/preprocessing/text_normalization.py` |
| 7 | Do training and prediction use the same preprocessing? | Yes. Both call `preprocess(text, "afaan_oromoo")`, and the saved model contains its own TF-IDF step. | `src/data/prepare.py`, `src/models/predictor.py` |
| 8 | Does the backend load the correct model? | Yes. Models are chosen by task and language, and the metadata must match the request. The served model is the one chosen by validation score. | `src/models/predictor.py` |
| 9 | Are class labels mapped correctly? | Yes. The model stores class names (`Negative`, `Neutral`, `Positive`), not numbers, so labels cannot shift. | Model file |
| 10 | Was it evaluated on separate data? | Yes. Training 1,344, validation 288 and test 288 posts, with near-copies kept apart. Settings were chosen on validation data only. | `experiments/classical/v3/sentiment_afaan_oromoo.json` |

## 3. Why this sentence was predicted Neutral

- **The model is unsure about almost every post.** On the test set, the average highest probability is 0.37, and 99.7% of posts have no class at or above 50%. The 36% / 33% / 31% split is normal for this model.
- **Several words in the sample sentences never appear in training,** for example *tajaajilli*, *jaalanne*, *nuffisiisa*, *fiilmii*, *kitaaba* and *deemee*. The model cannot use words it has never seen.
- **The clearest sentiment words are rare.** *gaarii* appears in 19 training posts (11 Positive), and *gammade* in only 1.
- **The sample sentences are short** (5 to 8 words). Only 25 test posts have 8 words or fewer.

## 4. Other models checked

| Model | Test macro-F1 | Sample sentences matching the expected label |
|---|---|---|
| Served Logistic Regression | 0.442 | 3 of 6 |
| Linear SVM | 0.454 | Not served: its validation score was lower (0.404 against 0.418) |
| AfriBERTa small, fine-tuned | 0.446 | 4 of 6, but it predicted both Negative examples wrongly |

Choosing a model because it fits six example sentences would be tuning to those sentences. None of these models is clearly better on the independent test set.

## 5. Data that was not used

A local corpus of 7,895 Afaan Oromoo comments (`data/processed/sentiment/afaan_oromoo/afaan_oromo_sentiment_leakage_controlled/`) is balanced across the three classes. It was **not** used, because its source, license and annotation method are not verified. Training on it would break the project's data rules.
