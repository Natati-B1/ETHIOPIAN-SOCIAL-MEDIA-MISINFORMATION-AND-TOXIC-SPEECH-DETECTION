# Additional Source Search for Afaan Oromoo Fake News

**Date:** 24 December 2026
**Reason:** the first search (`DATA_SOURCE_RESEARCH.md`) found no usable dataset, so a wider search was made.
**Result: still no dataset that can be used.** No data was downloaded, no website was scraped, and no model was trained.

## 1. Dataset repositories searched

| Repository | Search | Result |
|---|---|---|
| Hugging Face | "oromo fake news", "afaan oromo fake", "oromo misinformation", "oromo fact check", "oromiffa fake", "oromo rumor", "oromo", "afaan oromoo" | No Afaan Oromoo fake news dataset. Results were speech, translation, sentiment and instruction datasets. |
| Zenodo | "afaan oromo", "afaan oromoo", "oromo", "oromo fake", "oromoo news", "oromo misinformation" | Only the two rumor datasets below, plus unrelated records. |
| GitHub | "afaan oromo fake news", "oromo misinformation", "oromo fact checking dataset" | One repository, `megersa27/Afaan-oromo-fake-news-detection-project`, with **no license**. One search was refused by GitHub (HTTP 403). |
| Kaggle (via web search) | Afaan Oromoo news | News datasets labeled by **topic**, not Fake/Real. |
| Mendeley (via web search) | Afaan Oromo | The known hate speech dataset only. |

## 2. Records examined

| Record | What it is | Why it cannot be used |
|---|---|---|
| Zenodo 14120397, "Machine learning-based detection of fake news in Afan Oromo language", CC BY 4.0 | **The article PDF only.** No dataset files. | There is no data to download. |
| Zenodo 20420700, earlier rumor dataset, 9,680 records, CC BY 4.0 | Rumor and Non-Rumor labels. No data files were listed by the record service. | Rumor is not Fake/Real. |
| Zenodo 21788648, rumor dataset, 9,804 records | Rumor and Non-Rumor labels. | Rumor is not Fake/Real. Its own documentation says so. |
| Research Square preprint, DOI 10.21203/rs.3.rs-5252245, 2024 | 1,838 Afaan Oromo news texts labeled fake (0) or real (1). Real news was taken from VOA and BBC Afaan Oromo pages. | The data statement says: "available from the corresponding author on reasonable request. The data are not publicly available due to ethical restrictions and participant privacy concerns." Labeling news as Real because it came from VOA or BBC is labeling by publisher, which the annotation rules forbid. |
| Discover Artificial Intelligence review, 2025 | A review of Afaan Oromo fake news models. | "No datasets were generated or analysed." |

## 3. Fact-checking sites found

| Site | Afaan Oromoo fact-checks | Reuse terms | Decision |
|---|---|---|---|
| PesaCheck, https://pesacheck.org/ | Yes, for example articles headed "SOBA" (false). | Search snippets say content is under a Creative Commons Attribution license, but the live pages refused automated requests (HTTP 403), so this could not be confirmed on the site. Its `robots.txt` states **`ai-train=no`**, a reservation against using the content to train models. | **Not used.** Training a classifier on this content would go against that stated reservation. |
| Ethiopia Check, https://ao.ethiopiacheck.org/ | Yes. The first page of "Fact Checked Claims" lists 10 articles dated January 2024 to August 2025, with verdicts such as "soba" (false) and "dogongora" (wrong). | No license or terms page found (the terms address returned "not found"). `robots.txt` blocks nothing, but that is not permission. | Ask for written permission. |
| HaqCheck and MultiFactCheck | Yes | See `DATA_SOURCE_RESEARCH.md`. | Ask for written permission. |

Even with permission, fact-check sites mostly publish **false** claims. A Fake/Real dataset also needs **true** claims with evidence, collected in a similar way, or the model will learn the source instead of the claim.

## 4. Ways that were considered and rejected

| Idea | Why it was rejected |
|---|---|
| Rename Rumor to Fake and Non-Rumor to Real | Creates wrong labels. Forbidden by the project rules. |
| Label news from trusted outlets as Real and social media posts as Fake | Labels by publisher, not by evidence. The model would learn the source. |
| Scrape fact-check sites or news sites | No permission, and PesaCheck reserves its content against AI training. |
| Ask an AI model to write Afaan Oromoo fake and real news | Invented data. Results would say nothing about real news. |
| Translate the Amharic fake news dataset into Afaan Oromoo | Changes the language and keeps the Amharic dataset's unverified labels. |

## 5. What can unlock the task

1. **Request the 1,838-record dataset** from the corresponding author of the Research Square preprint, with its license and labeling method. The labels would still need review, because Real was assigned by publisher.
2. **Request written permission** from Ethiopia Check, HaqCheck and MultiFactCheck.
3. **Ask the team and supervisor** whether they already hold a licensed Afaan Oromoo Fake/Real dataset.
4. A separate **rumor detection** experiment on the Zenodo dataset was offered and **declined**. On 24 December 2026 the team chose to wait until a real Fake/Real dataset is available. The rumor dataset will not be used for this task.

## 6. Draft data request to the preprint authors

> Subject: Request for the Afaan Oromo fake news dataset (Research Square preprint rs-5252245)
>
> Dear authors,
>
> We are Group 03, university students working on Afaan Oromo text classification. We read your preprint "Afaan Oromo Fake News Detection on Social Media: Using Deep Learning Approach" and would like to ask whether you can share the 1,838-record dataset described there.
>
> Could you also tell us the license or conditions of use, how each item was labeled fake or real, and whether the data may be used for academic research and kept private?
>
> Thank you,
> Group 03
