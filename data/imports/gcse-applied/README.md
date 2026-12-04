# GCSE Business, Psychology, PE and Food assessment sources

The four proposed courses use new IDs. Each catalogue entry has a publicly accessible official question paper and matching mark scheme with verified bytes and printed component identity. The catalogue offers publisher links. The practice banks remain held for publication scope and source-level QA. None of these courses is marked complete.

| Qualification | Written components | Live PDF pairs | Specimens | Assessment only |
| --- | --- | ---: | ---: | --- |
| AQA Business 8132 | 1 and 2, 90 marks each | 12 | 2 | |
| OCR Psychology J203 | 01 and 02, 90 marks each | 10 | 2 | |
| AQA Physical Education 8582 | 1 and 2, 78 marks each | 12 | 2 | Practical performance and analysis, 8582/C |
| AQA Food Preparation & Nutrition 8585 | W, 100 marks | 6 | 1 | Food investigation and Food preparation task |

The AQA live pairs are November 2020–2021 and June 2022–2025. OCR lists November 2021 and June 2022–2025 for both components. All four specifications are untiered and the listed written components have no paper-level options. The [source inventory](source-inventory.json) records document digests, dates and printed series wording. The [coverage ledger](coverage.json) identifies every held sitting. AQA lists a 2019 Food mark scheme without its corresponding verified public question paper. June 2026 papers are outside the verified public catalogues. Business changes its six-mark format for summer 2026 and PE has an announced update from summer 2027.

AQA Business Items A–D are printed in the written paper, and individual items can span two pages. The public Business specimens have copyright-removal notices on P1 Items A/B and P2 Items C/D. A full-paper link retains those publisher notices. Business source and table regions, PE and Food part crops and scoring need to pass source QA before enabling scored practice. Do not infer republication rights from publication on a board's public website. The [AQA copyright policy](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy) distinguishes official links from reproduction and expressly addresses AI-produced work. An applicable PPP exception is pending. The [OCR copyright policy](https://www.ocr.org.uk/about/our-policies/copyright/) describes centre-use permissions. The project's prior OCR clearances were subject-specific; a J203 publication clearance was not verified.

For OCR J203/02 June 2022, the catalogue visibly links the board's separate 14(d) correction. The published scheme gives full credit for that part. Future scored coverage must account for that printed tariff, the correction and administrative credit together. The [OCR alignment audit](ocr-structural-audit.json) separates question tariffs, verified scheme caps, and source report page headings. The audit reconciles 493 of 495 part tariffs across 12 components, including all 82 specimen tariffs. For November 2021 Paper 1, question 17 prints 1 mark on question-paper page 13 and 2 on scheme page 12. Question 19 prints 3 marks on question-paper page 14 and 2 on scheme page 12. Both stay held. June 2022 Paper 2 has checksum-bound aliases for the scheme's 16(a) and 19 rows, which map to question-paper 16 and 19(a) respectively. The audit retains the actual printed scheme label and page. It also records 335 body-heading page targets across the eight published live reports. The public November 2021 OCR listing supplies neither report.

The existing Edexcel Business bank demonstrates paper and topic filters and unscored case resources. Existing OCR PE has independently scored written parts and linked original diagrams where needed. The AQA Psychology and Eduqas Food equivalents show the value of earlier context and precise official page links. These are references for the eventual scored bank. Their course IDs, enrollment settings, progress and pack registrations remain untouched.

## Reproduce and test

Download each qualification's documents via the existing board discovery tools and URLs in `tools/gcse-applied/qualifications.json`. Store OCR discovery output as `ocr-j203-inventory.json` and OCR PDFs in `J203/` in the source root. The OCR discovery command accepts a top-level object with `qualification_code: "J203"`, `assessment_url` and `components` from the J203 configuration.

```sh
PYTHONPATH=. python -B tools/gcse-applied/inventory.py --sources /path/to/source-cache
PYTHONPATH=. python -B tools/gcse-applied/catalogue.py
PYTHONPATH=. python -B tools/gcse-applied/ocr_audit.py --sources /path/to/source-cache
PYTHONPATH=. python -B tools/gcse-applied/synthetic_layout.py
node tools/gcse-applied/verify.mjs
PORT=5291 npm start
# With the local server running:
node tools/gcse-applied/browser.cjs
```

The learner browser check exercised all 47 paper detail routes after opening each qualification's paper catalogue, including the correction link. It checked the official PDF destinations, available report links, and return to the same-board catalogue from all eight held Individual Questions and Build a Test deep links. It also checked page width at 320, 390, 768 and 1440 px. The synthetic fixture checks an invented case-study table, two scored units, an earlier-answer dependency, and separate marking crops. The second fixture checks OCR mark subtotals, ruled-table alignment, and shared examiner-report headings. Both fixtures are generated only in a temporary directory. Individual Questions, Build a Test scoring and saved review for the four actual publications remain unverified because the scored packs are held.

The [registry fragment](registry-fragment.json) is additive and contains no pack or report-index entries. The integrator can consider its four subject rows for an assessment-resource-only rollout. This branch neither edits shared registries nor introduces bank assets, exam text, examiner excerpts or bundled source PDFs.
