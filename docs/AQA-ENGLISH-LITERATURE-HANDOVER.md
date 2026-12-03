# AQA A-level English Literature

AQA ranks first on the comparable June 2026 awarding-body figures, with **12,842** A-level English Literature entries across Literature A **7712** (6,893) and Literature B **7717** (5,949). Pearson Edexcel **9ET0**, already present on PurePastPapers, ranks second with **9,971** entries. The routes below have distinct subject IDs and component option booklets. [AQA results statistics](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf) · [Pearson Results statistics](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf)

| Qualification | Exam booklets | Specimen booklets | Printed essays | Eligible for Practice | Examiner reports | Question feedback anchors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 7712 Literature A | 27 | 3 | 430 | 410 | 18 | 157 |
| 7717 Literature B | 36 | 4 | 380 | 378 | 24 | 87 |
| Total | 63 | 7 | 810 | 788 | 42 | 244 |

The written bank covers June 2017–2019, November 2020–2021 and June 2022–2025. Every sitting has all three 7712 booklets or all four 7717 booklets, including distinct option components. June 2017–2019 use verified publisher-produced PDFs from the public PMT archive. The remaining exams and complete specimens use AQA's catalogue PDFs. All 70 booklets have matching schemes. The 63 exam booklets use AQA’s notional raw component grade boundaries. Custom tests and specimens report raw marks.

- **7712** · Paper 1 Love through the ages, 180 minutes. Paper 2A WW1 and its aftermath or Paper 2B Modern times, 150 minutes. Paper 2 requires one Section A essay and both Section B essays from the same printed option. The full-paper picker enumerates the valid three-essay combinations. [7712 specification](https://www.aqa.org.uk/subjects/english/a-level/english-7712/specification/specification-at-a-glance)
- **7717** · Paper 1A Tragedy or 1B Comedy, 150 minutes. Paper 2A Crime or 2B Political and social protest, 180 minutes. One essay per section, including the compulsory unseen passage on Paper 2. Printed set-text requirements remain accessible beside the prompts and in the original paper. [7717 specification](https://www.aqa.org.uk/subjects/english/a-level/english-7717/specification/specification-at-a-glance)
- Every eligible essay carries its printed number and 25 marks. Each full-paper combination totals 75. Named-text filters use the exact assessed set text. Essays with open choices are tagged to the official component’s unseen analysis or comparison scope. Five additional optional texts have first examination in 2027. AQA’s supplementary indicative examples are teaching resources, not complete specimen components. [AQA 2027 additions](https://www.aqa.org.uk/news/new-optional-texts-alevel-english-lit-spec)

## Sources and scope

Question crops stop at the mark tariff. The AQA assessment grid is a shared, lossless booklet asset. The question-specific indicative material is linked to its exact PDF range, including the 7712 sections where AQA groups three question numbers under the same heading. Reports use question-specific page anchors where identifiable, with a labelled whole-report fallback elsewhere. Source PDFs and official inserts open on demand. Literary passages stay on the original public publisher or archive PDF, with their page links marked as unscored context.

The owner confirmed exam-board material permissions. The importer distinguishes AQA-authored examination material from third-party literary passages, which AQA licenses separately. It excludes the secure June 2026 papers and honours AQA’s copyright removals. [AQA copyright policy](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy/copyright-policy-for-centres)

Twenty-two printed questions depend on an omitted or unverified stimulus. The inventory lists each original question ID and reason. The affected booklets retain their PDF links and unaffected Practice questions. An incomplete compulsory extract disables the full-paper sitting. No public companion insert was verified for the 7712 Paper 2B specimen. No public examiners’ reports were verified for June 2019 or November 2020–2021. No examiner report is expected for a specimen.

The first current-spec assessments were in 2017. June 2020 and June 2021 were cancelled series. Seven June 2026 components are expected outside the available public catalogue. AS 7711/7716 and the non-exam assessment components remain outside these A-level written banks.

## Reproduce and integrate

Run tools/boards/aqa/discover.py once per qualification against its public assessment-resources page, with a common source destination. Then run:

```sh
python tools/aqaenglit/archive.py --sources /path/to/source-cache
python tools/aqaenglit/build.py --sources /path/to/source-cache --bounds /path/to/boundary-cache
node --test tests/aqaenglit-bank.test.mjs
```

The boundary cache contains an official AQA PDF and its verified URL sidecar for each exam series, with stems such as `2025-JUN` or `2021-NOV`. Raw PDFs remain in scratch space. Portable source inventories and checksums are under `data/imports/aqaenglit/7712` and `data/imports/aqaenglit/7717`.

Integration must merge `catalogue-fragment.json` into `data/subjects.json`, `pack-index-fragment.json` into `data/packs/index.json`, and `report-index-fragment.json` into `data/reports/index.json`. All fragments live in `data/imports/aqaenglit/`. The spec and empty base paths match the existing content-repository loader. The assets follow the booklet-level lazy WebP catalogue protocol.

The subject regression enumerates every allowed choice, validates assessment identities, verifies WebP bytes and SHA-256, checks feedback page ownership, and builds a real 25-mark test. The Chromium smoke stages the three fragments via HTTP interception and runs Individual Questions, scheme display, examiner feedback, Build a Test, zero-valued self-marking, saved review and full-paper choice. It also checks that a paper with a redacted compulsory source retains the PDF link and has no Sit timed control. Manual source comparison samples use June 2025 7712/1 Q05, 7712/2A Q05, 7712/2B Q08, 7717/1A Q02, 7717/1B Q08, 7717/2A Q01 and 7717/2B Q10, covering all seven components.
