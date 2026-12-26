# Phase 3: Data Collection Report for Afaan Oromoo Fake News

**Date:** 24 December 2026
**Status: BLOCKED. No records were collected.**

## 1. What was done

- The five candidate sources were checked (`DATA_SOURCE_RESEARCH.md`).
- No website was scraped, and no dataset records were downloaded.
- `data/raw/misinformation/afaan_oromoo/` contains no data. Git ignores this folder.

## 2. Why nothing was collected

| Source | Reason |
|---|---|
| MultiFactCheck | Terms claim copyright over site content. No permission for reuse. Only 7 Afaan Oromoo articles. |
| HaqCheck | No license or reuse terms found. |
| BEEI and IIETA papers | Datasets are not published. |
| Zenodo rumor dataset | Labels are Rumor and Non-Rumor, not Fake and Real. |

Collecting without permission would break the project rule to respect website terms and copyright.

## 3. Collection plan, once permission exists

1. **Ask for permission in writing:**
   - MultiFactCheck and HaqCheck: permission to use their Afaan Oromoo fact-checks for academic research.
   - The authors of the BEEI and IIETA papers: the dataset, its license and its labeling method.
2. **Collect Real claims** only from sources whose terms allow research use, with the original article link.
3. **Record every field below.** Leave a field empty when the information is not available. Never guess a value.

| Field | Meaning |
|---|---|
| `record_id` | Anonymous number |
| `headline` | Headline, if any |
| `article_text` | Article text, if collected |
| `claim_text` | The claim being checked |
| `language` | `afaan_oromoo` |
| `source_name` | Where the claim appeared |
| `source_url` | Link to the claim |
| `publication_date` | Date published |
| `collection_date` | Date collected |
| `fact_check_source` | Who checked the claim |
| `evidence_url` | Link to the evidence |
| `fact_check_verdict` | The verdict as published |
| `label` | Fake, Real or excluded, after annotation |
| `annotator` | Who labeled it |
| `annotation_notes` | Reasons and disagreements |

4. **Remove personal information** such as usernames, phone numbers and private messages.
5. **Keep Fake and Real records similar** in topic, date and length, so the model cannot learn the source instead of the claim.
6. **Target:** at least 1,000 labeled records. With fewer, results would be too uncertain to trust.

## 4. Draft permission request

> Subject: Request to use Afaan Oromoo fact-checks for university research
>
> Dear [organization],
>
> We are Group 03, university students building a research tool that classifies Afaan Oromoo social media text. We would like to ask whether we may use your Afaan Oromoo fact-check articles, including the claim, the verdict and the evidence links, to build and test a Fake/Real dataset for academic research only.
>
> We would credit your organization, keep the data private unless you allow publication, and follow any conditions you set.
>
> Thank you,
> Group 03

## 5. Missing information

- Answers from MultiFactCheck, HaqCheck and the paper authors.
- Written confirmation of which sources allow research use.
