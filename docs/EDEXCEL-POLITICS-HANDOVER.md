# Pearson Edexcel A-level Politics 9PL0

Subject `EDX_ALEVEL_POL_9PL0`. Pearson's official June 2026 UK-only results list
18,363 candidates for 9PL0. AQA's June 2026 A-level results list 4,989 for
7152. WJEC reports 390 candidates, and CCEA's published results table records
1,109 for A4834. Pearson therefore ranks first among these awarding-body
cohorts. These figures count qualification-level candidates in the same exam
series. The Pearson table explicitly limits the cohort to the UK.

- [Pearson June 2026 GCE Advanced results](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/A-level/grade-statistics-june-2026-provisional-advance-level.pdf)
- [AQA June 2026 A-level results](https://www.aqa.org.uk/files/i4rq3B5hpwlS8u4RfMI0g8/e5679b9e0268278a2c503450e09ec1940b717427.pdf)
- [WJEC June 2026 GCE Advanced results](https://www.wjec.co.uk/media/we2gzyjn/gce-a-level-provisional-results-june-2026.pdf)
- [CCEA table reproduced by Gradewing](https://examstats.gradewing.com/results/ccea-a-level/a4834/?session=june&year=2026)

## Source census

| Component | Released exam booklets | Sample booklets | Exam essay options | Sample essay options | Marks per candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01 UK Politics and Core Political Ideas | 7 | 1 | 42 | 6 | 84 |
| 02 UK Government and Non-core Political Ideas | 7 | 1 | 98 | 14 | 84 |
| 3A Comparative Politics: USA | 7 | 1 | 42 | 6 | 84 |
| 3B Comparative Politics: Global Politics | 7 | 1 | 42 | 6 | 84 |
| **Total** | **28** | **4** | **224** | **32** | **252 per route per sitting** |

Each component is two hours. The complete qualification comprises 01, 02
and either 3A or 3B. Paper 1 and 2 each count 30 + 30 + 24. Paper 2's 24-mark
option comes from one of five non-core political ideas. Paper 3 counts one
12-mark Section A question, compulsory 12-mark Question 2 and two 30-mark
Section C essays. Alternative letters are independent practice items with
stable IDs. The 32 booklet maxima sum to 2,688, which counts both routes as
separate booklet records. The seven exam sittings plus the sample each have
a candidate total of 252 on either route. “Essay options” includes the short
12-mark responses. The candidate mark totals never add the unselected choices.

Verified public series are June 2019, October 2020, November 2021 and June
2022–2025, plus Issue 3 official sample materials. Several October 2020 PDF
covers retain the original planned summer date. Pearson's public series
metadata and contemporaneous schemes/reports identify the actual autumn
sitting. June 2026 documents are gated across all four expected components.
The distinct public USA and Global options are both included. The seven
catalogued public modified-format ZIPs list large-print and/or interactive
accessibility versions of these sittings. Their provenance remains in the
source inventory. Specimen Issue 2 and mock materials are gated. AS 8PL0
catalogue records are a separate assessment and fall outside this A-level
assignment. All 9PL0 components are written examinations.

The scope uses the source-era specification and the Issue 3 navigation
published by Pearson for the current examined content. Issue 4 is first
assessed in June 2028. It preserves the assessment model and revises some
content, including the Welsh electoral system. It does not redefine the
scope of older items. There is no supplied textbook mapping or independent
teacher review. Difficulty and assessed/prerequisite tags are model-reviewed.
Component and ideology prefixes qualify the official point numbers that
repeat across the specification.

- [Pearson course materials](https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/politics-2017.coursematerials.html)
- [Specification changes and implementation dates](https://qualifications.pearson.com/en/news-policy/subject-updates/government-and-politics/september-2026-politics-subject-update.html)

## Sources and runtime

The owner confirmed permissions for exam-board resources. The importer uses
Pearson's public course catalogue and validates the downloaded bytes and
their SHA-256 digests. A source with a catalogue gate or Pearson secure path
is excluded. PDF page identity and render-region provenance are recorded
per option. The local cache is not a deliverable.

Source extracts are part of the question crop. The 2019–2022 extracts are
inline, including the October 2020 YouGov line graph and party finance data
table. Pearson appends the separate source booklets to its released 2023–2025
Papers 1 and 2. Those source crops start at the exact source letter. The
sample booklet's Question 1(a) on Paper 2 uses both extract pages, including
the representation table. The archive links to the original official
question papers, schemes and embedded source booklets. The four sample
question papers and mark schemes and the two sample source booklets also
have split local PDFs. Interactive sittings remain usable from the lossless
crops. Each option links to its original Pearson PDF page.

Schemes include the option-specific indicative content and applicable
guidance/levels. The 12-mark questions assess AO1/AO2 at 6 each. The 24-
and 30-mark options assess AO1/AO2/AO3 at 8 or 10 each. Pearson's table
placements vary by series. The build records exceptions for the shared
2019 3A Section C grid, 2021 3B Section A grid and the 2024 Paper 1 Question 2
grid. Official notional component boundaries are available for all 28
released exam components. Samples have no board grade boundaries.

All 28 released exam booklets have official examiner reports covering all
224 released response options. Twenty-six reports use the maintained text
extractor. June 2024 Paper 1 and Paper 3B use lossless images of 15 verified
opening comments and example sections because the publisher's PDF text
encoding is unusable. The extra 3B x/y labels identify example scripts for
the same original essay. Original page links preserve continuations.
Sample components have no examiner report. Per-report evidence is in
`reports-coverage.json`.

## Integration

The board entry is in `data/imports/edexcelpolitics/catalogue-fragment.json`.
Append it to `data/subjects.json`. Append the `packs` rows in
`pack-index-fragment.json` to `data/packs/index.json` and merge the
`papers` object in `reports-index-fragment.json` into
`data/reports/index.json`. The shared files are owned by integration.
The subject's base papers and questions files are required empty arrays.
The full data paths are:

- `data/specs/EDX_ALEVEL_POL_9PL0.json`
- `data/papers/EDX_ALEVEL_POL_9PL0.json` and `data/questions/EDX_ALEVEL_POL_9PL0.json`
- `data/packs/edexcelpolitics/` and `data/edexcelpolitics-assets/`
- `assets/edexcelpolitics/EDX_9PL0_SAMPLE_*/` for split sample PDFs
- `data/reports/edexcelpolitics/`
- `data/imports/edexcelpolitics/` for source, identity, coverage and integration records

Rebuild with `python tools/edexcelpolitics/build.py --fetch` and
`python tools/edexcelpolitics/reports.py`. The source and PDF checks use
PyMuPDF, the existing PDFium/Pillow renderer, Poppler and the existing
booklet asset packager. Grade PDF names are declared in the importer.
Raw WebP files are build intermediates. Commit the lazy per-booklet
catalogues and split sample PDFs. Run `node --test tests/edexcel-politics.test.mjs`
and `node tools/edexcelpolitics/browser.cjs` to exercise production code
against the exact proposed registry entries without editing shared files.


## Validation and publication

Draft pull request [#193](https://github.com/PurePastPapers/Purepastpapers/pull/193)
is the subject checkpoint for integration. Local validation exercises all
480 permitted within-booklet choice combinations with the runtime paper
selection code, verifies every source image digest and qualification ID,
and checks that report targets resolve to the matching option. Sample PDF
headers and all source hashes are verified. The paper and question banks
are built independently of school defaults or shared feature flags.

Visual checks compared the 2019 inline source, 2020 chart and source
layout, 2025 separate source, Paper 2 Feminism option, the Paper 3
compulsory and optional questions, and the shared/continued schemes for
June 2019 and June 2024 against the original PDFs. The 2024 Paper 1 Q2(a)
boundary was tightened after inspecting the original table transition.
The two image-based examiner reports were compared to their original
printed heading and candidate-script scope.

Local Chromium loaded the real site routes with the integration fragments
inserted into its registry responses. It verified prompt, scheme and
part-specific report loading in Individual Questions, widths of 320, 390,
768 and 1440 px, answering and saving a zero after revealing the scheme in
Build a Test, and the split sample PDF and full Paper 3A choice flow at
84 marks. Production deployment is pending integration.
