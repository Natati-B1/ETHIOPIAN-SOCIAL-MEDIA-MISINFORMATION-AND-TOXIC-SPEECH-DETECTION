# Afaan Oromoo Hate Speech: Investigation

**Date:** 24 December 2026
**Reported problem:** all six sample sentences were predicted **Free**, including the three expected to be Hate.

## 1. Short answer

**The model works on real posts.** On its independent test set it correctly finds 94.3% of Hate posts. It predicts Free for the sample sentences because they are written very differently from the posts it learned from. They are calm, formal statements about groups, while the training posts are real Facebook comments.

I found no bug in the labels, preprocessing, model loading or class mapping. I did not change the model. Making it answer Hate for these sentences would mean forcing the result, which the task rules forbid.

## 2. Checks

| # | Question | Finding | Evidence |
|---|---|---|---|
| 1 | Does a trained model exist? | Yes. TF-IDF with Logistic Regression, run `v3`, saved 24 December at 8:14 PM. | `artifacts/models/hate_speech_afaan_oromoo/metadata.json` |
| 2 | Is the Hate class in the training data? | Yes. | Training file |
| 3 | Are there enough Hate examples? | Yes. 6,452 Hate and 6,174 Free training posts. | `experiments/data_preparation/hate_speech_afaan_oromoo.json` |
| 4 | Is there severe class imbalance? | No. The classes are close to equal. | Same file |
| 5 | Are the training labels correct? | Labels come from the published Mendeley dataset (CC BY 4.0). 1,543 posts with conflicting labels were removed. Encoding damage that appeared mostly in Free posts was repaired. | Preparation report, `reports/DATASET_LIMITATIONS.md` |
| 6 | Does preprocessing remove hate expressions? | No. It repairs encoding, lowercases, unifies apostrophes and masks links and usernames. Hate words are kept. | `src/preprocessing/text_normalization.py` |
| 7 | Are the correct model and text processing loaded? | Yes. The saved pipeline contains its own TF-IDF step, and prediction uses the same `preprocess` function as training. | `src/models/predictor.py` |
| 8 | Does the backend use another task's model? | No. Each task and language has its own model folder, and the metadata must match. | `src/models/predictor.py` |
| 9 | Are class labels mapped correctly? | Yes. The model stores the names `Free` and `Hate`. On real test posts, the median Hate probability is 0.947 for Hate posts and 0.054 for Free posts, so the labels are not reversed. | Test evaluation below |
| 10 | Can the model tell Hate from Free? | Yes, on real posts. Test accuracy 0.930, Hate recall 0.943. | `experiments/classical/v3/hate_speech_afaan_oromoo.json` |

## 3. Why the sample sentences were predicted Free

The Hate probability for the three sentences expected to be Hate was 0.355, 0.322 and 0.133. The model was not close to choosing Hate.

The words in these sentences appear mostly in **Free** training posts:

| Word | Training posts | Free | Hate |
|---|---|---|---|
| namoonni | 104 | 91 | 13 |
| mirga | 115 | 88 | 27 |
| hawaasa | 75 | 62 | 13 |
| miseensonni | 18 | 18 | 0 |
| mirgi | 12 | 12 | 0 |
| garaagarummaa | 16 | 14 | 2 |
| kennamu | 19 | 17 | 2 |

*ari'amuu* does not appear in training at all. The model has never learned that calm calls to exclude a group are hate speech, because the dataset mostly contains direct insults and attacks.

The sentences are also short (5 to 9 words). Short posts are not the problem by themselves: on the 581 test posts with 8 words or fewer, the model is 90.7% accurate.

## 4. What this means

- **For posts like those in the dataset,** the model is reliable.
- **For politely worded hate speech,** such as calls to exclude or deny rights to a group, the model is not reliable. This is a real limitation and is now stated in the evaluation report.
- The expected labels of the sample sentences have not been checked by an Afaan Oromoo speaker. Even after such a check, they should not be used to change the model, because six sentences cannot measure it.
