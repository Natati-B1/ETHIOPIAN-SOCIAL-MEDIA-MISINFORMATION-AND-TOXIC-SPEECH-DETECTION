# Phase 2: Data Source Research for Afaan Oromoo Fake News

**Date checked:** 24 December 2026
**Network:** available. The Zenodo website refused direct page requests, so its public record service was used instead. The BEEI website did not answer, so the article was read through its DOI page and the publisher's PDF link.

## 1. Summary

**No source can currently supply a usable Afaan Oromoo Fake/Real dataset.**

| # | Source | Fake/Real labels? | Downloadable data? | Permission to use? | Decision |
|---|---|---|---|---|---|
| 1 | MultiFactCheck | Yes, fact-check verdicts | No dataset. 7 Afaan Oromoo articles. | Not given. Terms claim copyright over site content. | Ask for written permission |
| 2 | HaqCheck | Yes, fact-check verdicts | No dataset. An Afaan Oromoo section exists. | No license or reuse terms found. | Ask for written permission |
| 3 | BEEI paper, 2024 | Yes, Fake and Real | **No.** Data not released. | Article is CC BY-SA, which covers the article only. | Ask the authors |
| 4 | IIETA paper, 2025 | Yes, Fake and Real | **No.** Data not released. | Article is CC BY 4.0, which covers the article only. | Ask the authors |
| 5 | Zenodo rumor dataset | **No.** Rumor and Non-Rumor. | Yes, 9,804 records. | CC BY 4.0 for the authors' own work; post text may have other rights. | **Not for Fake/Real.** Possible separate rumor study only. |

## 2. Source details

### 2.1 MultiFactCheck
- **Organization:** MultiFactCheck (MFC).
- **URLs:** https://multifactcheck.org/multilingual-search/ and https://multifactcheck.org/tag/afaan-oromo/
- **Language:** Afaan Oromoo section, beside Amharic, English and Tigrinya.
- **Content:** fact-check articles about claims, images and videos shared on social media.
- **Verdicts:** each article explains whether a claim is false, misleading or out of context. There is no single standard label field.
- **Dates:** the 7 articles on the tag page are dated 6 March 2024 to 29 November 2025. Pages 2 to 6 of the tag list were empty.
- **Collection date:** not collected.
- **License:** the Terms of Service say the site and its content "are owned by us and are protected by international copyright". No reuse license was found. `robots.txt` does not block any page, but permission is still needed.
- **Downloadable data:** none. The "Data Bank" holds profiles of public figures, not claims.
- **Fake/Real use:** possible only with written permission, and 7 articles are far too few to train a model.

### 2.2 HaqCheck
- **Organization:** HaqCheck, part of Inform Africa's countering disinformation initiative, Addis Ababa.
- **URL:** https://haqcheck.org/ with an Afaan Oromoo section at https://haqcheck.org/om/
- **Language:** Afaan Oromoo, beside English, Amharic, Tigrinya and Somali.
- **Content:** fact-check articles.
- **Verdicts:** headlines give verdicts such as "Soba" (false). The rating policy page could not be read (the server closed the connection or returned "not found").
- **Dates:** Afaan Oromoo articles seen on the first page are dated 2 November 2023 to 26 December 2024. The total number of articles was not counted.
- **Collection date:** not collected.
- **License:** no terms of use or license page could be found or read. `robots.txt` does not block any page, but the absence of a license is not permission.
- **Downloadable data:** none.
- **Fake/Real use:** possible only with written permission.

### 2.3 BEEI paper
- **Authors:** Salau, Arega, Ting and others.
- **Title:** *Machine learning-based detection of fake news in Afan Oromo language*, Bulletin of Electrical Engineering and Informatics 13(6), December 2024, DOI 10.11591/eei.v13i6.8016.
- **Language:** Afan Oromo.
- **Content:** Facebook news posts.
- **Labels:** true and fake, two classes.
- **Data:** collected by hand by a subject-matter expert from several Facebook pages. The paper states that no public Afan Oromo fake news dataset existed. It reports an 80/20 split and an SVM F1 of 0.90. One results table shows a test support of 330.
- **License:** the article is CC BY-SA. This does not release the dataset.
- **Downloadable data:** no link found.
- **Fake/Real use:** only if the authors share the data with a license and their labeling method.

### 2.4 IIETA paper
- **Authors:** Arega, Bagwari, Tune, Beyene, Rodriguez, Lezama and Salau.
- **Title:** *A Deep Learning-Based Approach for Detecting Afan Oromo Fake News on Social Media*, Mathematical Modelling of Engineering Problems 12(9), 30 September 2025, DOI 10.18280/mmep.120930.
- **Language:** Afan Oromo.
- **Content:** social media posts collected by scraping.
- **Labels:** described as fake news detection. The paper reports 93% accuracy for a CNN model.
- **License:** the article is CC BY 4.0. This does not release the dataset.
- **Downloadable data:** no link found.
- **Fake/Real use:** only if the authors share the data with a license and their labeling method.

### 2.5 Zenodo rumor dataset
- **Authors:** Bharat Kumar, G. J. and Swapna, Mandu.
- **URL:** https://zenodo.org/records/21788648, DOI 10.5281/zenodo.21788648.
- **Published:** 15 August 2026.
- **Language:** Afaan Oromo.
- **Content:** 9,804 Twitter (5,400) and Facebook (4,404) records, with a `claim_text` field.
- **Labels:** Rumor 5,019 and Non-Rumor 4,785. Three annotators, Fleiss' kappa 0.97. Splits of 6,863 / 980 / 1,961.
- **License:** CC BY 4.0 for the authors' annotations and documentation. The license notice says the post text "may remain subject to the rights of the original authors" and platform terms.
- **Downloadable data:** yes. **Only the documentation files were read. The records were not downloaded.**
- **Fake/Real use:** **No.** The dataset's own label description says: "Rumor/Non-Rumor is a rumor-status ontology. It is not equivalent to True/False factual veracity."

## 3. Why Rumor is not Fake

A rumor is unverified when it spreads and can later turn out to be true. A non-rumor is not automatically true. Renaming these labels to Fake and Real would create wrong labels, so this project does not do it. The dataset could support a separate, clearly named **rumor detection** experiment, reported apart from fake news.

## 4. Network and access problems

- `zenodo.org` refused normal page requests. Its public record service worked.
- `beei.org` did not answer. The article was read through doi.org and the publisher's PDF link.
- Some HaqCheck policy pages closed the connection or returned "not found".

## 5. Next step

Phase 3 cannot collect data until permission or a licensed dataset is obtained. The collection plan is in `DATA_COLLECTION_REPORT.md`.
