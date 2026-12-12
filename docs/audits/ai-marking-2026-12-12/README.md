# AI marking coverage, 12 December 2026

The [qualification census](qualification-census.json) records the enabled question-bank packs at commit 93f0a25622155383f78e63972f20ccd5c0612c72. Run `node tools/ai-marking-catalogue.mjs --audit` on a checkout of that revision with this audit code to reproduce the counts. The command checks the existing Edge routing table and does not populate it from the audit.

The denominator is **119,231 positive-tariff records** from enabled packs, grouped into 247 qualification rows. A published multipart group counts once when its pack defines one scoring record. Same-paper overlays replace records by stable question ID. Historical records and zero or invalid tariffs are outside the denominator. PDF-only papers, unindexed written courses and courses with no written assessment can have no records in the denominator. The rows with no units show why they are empty. These counts are distinct from marks available on the printed papers.

| Catalogue status | Units |
| --- | ---: |
| Eligible by the routing rules in this checkout | 39,748 |
| Review flag is the remaining route check and the catalogue source pair matches | 26,575 |
| Source hashes missing, both paper links recorded | 21,639 |
| Additional source or scheme resource required | 10,553 |
| Review flag missing, source pair unconfirmed | 10,024 |
| Part scheme missing or scope unverified | 6,510 |
| Question or scheme crop missing, both paper links recorded | 2,186 |
| Pack route, crop path or prerequisite incomplete | 827 |
| Question or scheme provenance conflicts with catalogue | 457 |
| Required audio restricted to centres | 420 |
| Grouped dependency with unverified combined rubric | 118 |
| Required audio unavailable | 53 |
| Required stimulus redacted or permission unconfirmed | 34 |
| Required stimulus unavailable with unspecified reason | 22 |
| Recording required | 22 |
| Other response format | 19 |
| Required video unavailable | 12 |
| Explicitly held source defect | 6 |
| Automatic credit | 3 |
| Documented part tariff discrepancy | 2 |
| Fallback or alternate scheme document | 1 |

Each held record has one reason. The audit starts with the runtime's first failed check. It refines the provenance bucket and probes downstream checks with an in-memory copy of the row, without changing eligibility. A catalogue match is based on recorded links and hashes. It does not check their reachability, compare the official source bytes, infer copyright clearance or certify a crop. The 118 grouped records need a part-by-part rubric review. Grouping alone does not establish that their rubrics are inseparable.

## OCR GCSE Mathematics source check

J560 has 3,116 records in the matched-source, review-flag bucket. Four June 2024 Foundation Paper 1 questions (13, 15, 19 and 26) were checked against the exact [official question paper](https://www.ocr.org.uk/Images/727817-question-paper-paper-1.pdf) and [official mark scheme](https://www.ocr.org.uk/Images/727824-mark-scheme-paper-1.pdf). These questions have separate written responses and single question-numbered scheme rows. The [proof](ocr-j560-proof.json) records the source and existing WebP hashes, page numbers, printed caps and maximum per-channel difference after rerendering. The comparison uses the existing crop renderer and the marker's image limits. Question 1 was left out because scheme guidance printed with part (a) also applies to later parts.

To replay, use local copies of the two public PDFs and run:

    python tools/ai-marking-review-j560.py QUESTION_PDF SCHEME_PDF

The source and crop review is ready for independent checking. J560 still requires a recorded approval for sending these assessment crops to the marking provider. The [OCR copyright policy](https://www.ocr.org.uk/about/our-policies/copyright/) limits the default permissions. This batch adds checks and evidence hashes. Once the scope of permission is documented, register the exact reviewed evidence and validate the entitled Individual Questions and Build a Test review flows with synthetic answers.
