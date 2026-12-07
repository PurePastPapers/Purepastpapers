# GCSE board expansion

The November 29 comparison used June 2026 board results. The current registry at
`e469910bda0e3fbb0e7f19c3adabe9691d21e67d` contains 17 written GCSE subject families and one
practical Art & Design family. The scope is 18 new written board–subject combinations,
with two for History, and one practical Art & Design route. The 18 written combinations
span 20 specification codes after distinguishing Combined Science Trilogy and Synergy
and Edexcel Geography A and B. Eduqas Religious Studies has two full-course routes
under one specification. [Official specifications and candidate counts](targets.json).

The June 2026 figures support the November ranking for the assigned boards. Pearson
English Language had 89,878 candidates across its two specifications versus 103,594
for Eduqas in the June-only comparison. For Pearson Geography, Geography B had
27,355 candidates and Geography A had 17,634. AQA Combined Science was 392,855
Trilogy and 5,230 Synergy candidates. OCR and Pearson History have separate
assessment structures. OCR J411 remains available alongside the two additions.
The lower-volume course distinction is also important for Art. The AQA and Pearson
figures for the matching Art, Craft and Design title were 34,081 and 9,829.
[AQA June results](https://www.aqa.org.uk/files/O4uKDQoYRUXkVFZ2MUkze1/f87ae703404962ee728b5c4aa4b6704c542298ca.pdf) ·
[Pearson June results](https://qualifications.pearson.com/content/dam/pdf/Support/Grade-statistics/GCSE/grade-statistics-june-2026-provisional-gcse-9-1-specifications.pdf) ·
[Eduqas June results](https://www.eduqas.co.uk/media/5mvobewy/gcse-eduqas-provisional-results-june-2026.pdf) ·
[OCR June results](https://www.ocr.org.uk/Images/760870-gcse-cambridge-nationals-and-entry-level-provisional-results-statistics-june-2026.pdf).

Cambridge Nationals J828 and J829 have legacy GCSE-level screen placement and
`OCR_GCSE_` IDs in this application. OCR classifies them as Level 1/Level 2
vocational qualifications. This rollout leaves their stored IDs and routes intact
and excludes them from the GCSE board expansion. Citizenship Studies, Film Studies
and Music are outside this rollout.
[OCR PE and sport qualification list](https://www.ocr.org.uk/qualifications/by-subject/pe-and-sport/).

## Existing coverage

The [runtime coverage snapshot](coverage.json) uses the application's bundle loading,
question eligibility, card grouping and complete-paper logic. It separates administered
papers from official samples, including older packs that identify specimens by their
series or paper ID. Sixteen existing written banks offer administered-paper practice.
Edexcel Spanish 1SP1 has 52 scored units across six eligible specimen components.
AQA English Language 8700 has 19 administered papers with eligible units, of which 13
offer complete practice in the runtime count. AQA Psychology 8182 has four administered
papers with eligible units, including two complete papers. These are app coverage
counts and do not establish full historical coverage or source review of each item.

Reproduce from a checkout with the reference revision available.

```bash
node tools/boards/qa/check-gcse-scope.mjs
```

## Worker handoff and independent review

Open a draft PR from your own branch and name the exact head commit. Put the
registration entries under `data/imports/<bank>/` as `catalogue-fragment.json`,
`pack-index-fragment.json`, and `report-index-fragment.json` where applicable.
Follow the [existing fragment format](../alevel-board-expansion/README.md#shared-registration-and-release-checks).
Include any proposed shared UI, asset-ignore, unavailable-report or public-catalogue
changes as a separate deterministic patch or instructions keyed by exact path and
record ID. The integration branch applies the shared files after reviewing all
fragments against current main. Keep report data, packs, spec trees, catalogues,
and required public assets on the owning branch.

Each handoff needs the official source inventory and rights scope, checksums,
specific public and held series/components/tiers/options, real paper and part
comparisons, and student routes and results for Individual Questions, Build a Test
through saved review, and a full interactive sitting where applicable. List each
component that has only official resources or specimen practice. Specify any
file under `assets/` that the browser fetches, why its reuse is permitted and
its size. Use exact question or part report targets where the board publishes them.
Record missing or redacted stimuli and unresolved option or tariff issues by ID.

Use the existing loopback preview and inspect what the application loads.

```bash
python3 tools/boards/preview.py --fragments /path/to/worker/data/imports/bank
node tools/boards/qa/preview-coverage.mjs http://127.0.0.1:5174
```

Use the [asset and source audit](../../../tools/boards/qa/audit_packs.py),
[examiner report coverage](../../../tools/reports/coverage.mjs), and a Chromium walkthrough
against the branch head. Record QA approval with that commit and exact slice. Integrate
only the approved registrations. Rerun `node tools/public/build.mjs`, the school course
mapping check, `npm run validate`, `npm test`, and the Cloudflare asset budget check.
Review current main for unrelated changes before submitting the integration PR.
Record CI and Cloudflare check URLs and verify the new runtime data by ordinary and
cache-busted production requests before calling the batch live. Recheck existing
GCSE and A-level routes and the existing Reach board restrictions.

## Release notes

- **Ready for independent QA.** Edexcel GCSE Art & Design — Art, Craft and Design
  (1AD0). The route links to Pearson’s specification, assessment grid, example work,
  sample practical task, June 2018 and 2024 practical tasks and the June 2024
  moderators’ report. The course is made up of a 60% Personal Portfolio and 40%
  Externally Set Assignment, including a 10-hour supervised practical period.
  Source links stay on Pearson’s site.
- **Held for import handoff and independent QA.** AQA 8300, 8464, 8465, 8461, 8462,
  8463 and 8525. Eduqas C700QS and C120QS. AQA 8702, 8145, 8692, 8132, 8261, 8582 and
  8585. Edexcel 1GB0, 1GA0 and 1HI0. OCR J203. The 8525 changes for first examination
  in summer 2027 have their own coverage boundary under the same code. The AQA 8692
  first examined series is June 2026 and requires separately verified public materials.
- **Release gate.** Keep the database course map aligned before a new option is live.
  The Art mapping adds only the new specification to the current course. It does not
  write individual school selections.

### Last four boards: official-link catalogues

AQA English Literature 8702 (18 papers, November 2020 to June 2025, the 2021/22 adapted
1M/1N/1P papers and Sample set 1), AQA Drama 8261 Component 1 (7 papers) and AQA Spanish
8692 (Sample set 1, Listening, Reading and Writing at both tiers, with the official audio and
transcripts; Speaking materials on the subject record) come from
`python3 tools/boards/aqa/gcse_written_catalogue.py` and its saved
[resource index](aqa-written-resources.json). Times and marks are read from each question
paper cover. AQA has not yet published June 2026 papers for these codes.

Eduqas English Language C700QS (30 component papers, Summer 2017 to Summer 2025, with
resource material, mark schemes and examiner reports) comes from
`python3 tools/boards/eduqas/gcse_english_language.py` and its [index](C700QS-resources.json).
For Summer 2022, Summer 2023 and Autumn 2022 Component 2, Eduqas lists one booklet
(the `-1A` file), which is linked as the paper. All four have zero scored units.

### Subject expansion (December 2026): AQA official-link catalogues

`tools/boards/aqa/gcse_written_catalogue.py` now also reads the codes in
`tools/boards/aqa/written_catalogue_quals.json`, at GCSE and A-level. `--refresh CODE ...`
rescrapes only those codes into the shared [resource index](aqa-written-resources.json).
Inserts (case studies and source texts) are linked on each paper. Undated examiner reports and
dated sample files are left out as mislabelled uploads. Browser check:
`PPP_LOCAL_URL=http://127.0.0.1:5174/ node tools/boards/qa/gcse-resource-catalogue.cjs <spec codes>`.

Batch 1: GCSE French 8652 and German 8662 (Sample set 1, both tiers, official audio and
transcripts), GCSE Sociology 8192 (14 papers), A-level Economics 7136 (21), Business 7132 (21)
and English Language 7702 (14). Pearson, OCR and WJEC sites cannot be reached from the cloud
build environment, so their specifications wait.

Batch 2: GCSE Statistics 8382 (tiered), Level 2 Further Mathematics 8365, Economics 8136, Media
Studies 8572, Design and Technology 8552, Music 8271 (Component 1 with audio) and Dance 8236
(Component 2); A-level Law 7162, Religious Studies 7062 (all Paper 2 religions), PE 7582, Media
Studies 7572, French 7652 and German 7662 (Papers 1 and 2, with audio, transcripts and inserts),
Music 7272 (Component 1), Design and Technology: Product Design 7552, Philosophy 7172, Accounting
7127, Environmental Science 7447, Further Mathematics 7367 (Paper 3 options) and Dance 7237.
`comp_alias` in the config joins component codes that AQA renamed between series; `skip_comps`
drops NEA and speaking components.

### Subject expansion batch 3: Eduqas official-link catalogues

`python3 tools/boards/eduqas/catalogue.py --refresh --covers [CODE ...]` reads the public Past
Papers and Key Documents tabs for the 30 codes in `tools/boards/eduqas/catalogue_quals.json`
(GCSE C200QS, C510QS, C111QS, C112QS, C100QS, C680QS, C660QS, C670QS, C990QS, C490QS, C600QS,
C550QS, C480QS; A-level A200QS, A700QS, A150QS, A680QS, A520QS, A510QS, A120QS, A550QS, A290QS,
A660QS, A110QS, A490QS, A480QS, A710QS, A720QS, A800QS, A820QS) into the
[resource index](eduqas-resources.json); without arguments it writes data/. Times and maximum
marks come from each question paper cover (PDFs cached under `PPP_PDF_CACHE`). Covers without a
mark grid use "carries N marks" statements or, for all-compulsory papers, the tariff sum;
`component_marks` in the config records the remaining totals worked out from each paper's
choice rules. `first_year` drops the AS papers Eduqas lists on A-level pages. Modified, braille
and Welsh-medium files are left out; NEA and speaking components are skipped. A-level
Psychology Component 3 is not listed yet (its choice rule needs checking).

### OCR GCSE Psychology source links

The J203 catalogue links both untiered, 90-mark components for November 2021
and June 2022–2025, plus the two official specimen components. The November
2021 reports remain unresolved. The eight public reports for June 2022–2025
link from their paper pages. June 2022 Component 2 links OCR’s correction
for Q14(d). The [source inventory](J203-source-inventory.json) records the
official URLs and checksums, and the [coverage record](J203-coverage.json)
lists the exact sources and holds. The handoff comes from
[PR #221](https://github.com/PurePastPapers/Purepastpapers/pull/221).

The integrated catalogue has no scored units. The user-created tests and
written question bank remain held pending an applicable J203 permission
and source comparison. [OCR publication policy](https://www.ocr.org.uk/about/our-policies/copyright/).

Independent source rechecks matched all 31 distinct OCR PDFs to the inventory
hashes. Chromium opened the board from the GCSE subject chooser, verified the
official links on all 12 paper pages, including the correction, and confirmed
both scored Practice routes show the pending question-bank state.

### Humanities official paper catalogue candidate

The student-side candidate prepares 237 official paper and scheme pairs through
2025. Edexcel Geography A (1GA0) and B (1GB0) have separate catalogues with 23 and
24 pairs. Edexcel History (1HI0) has 119 option or booklet links. Paper 2 booklets
that carry a combined time label retain that label and explain that the entry
requires both booklets. The Eduqas C120QS full-course catalogue covers 71
booklets across Routes A and B, with one listing for the shared Judaism booklet.
It links the applicable route or series examiner report where available.

[Exact coverage and excluded components](humanities-resource-coverage.json).
Pearson's June 2026 entries flagged as restricted stay excluded, as do
Geography A June 2022 Paper 2, the unmatched November 2021 History rows and
Eduqas Autumn 2021 C120U70-1. There are zero scored units. The assessment
catalogue uses official URLs and does not contain publisher PDFs, extracts or
question images.

The student registrations depend on the established school course map. The static
website deployment does not run database migrations. Keep the candidate unmerged
until the course-map owner confirms the corresponding mappings through the
normal release process. The current OCR History registration and existing
student records are preserved.

On the isolated integration checkout, the native validator reported zero errors
and the 197 existing warnings. Chromium opened all 237 paper pages via the
student catalogue and direct paper routes, checked their publisher links, and
confirmed the two pending Practice routes and catalogue layouts at 320, 390,
768 and 1440 pixels. It also replayed OCR History, GCSE Maths, and A-level Maths
and Biology. Reproduce with a local server.

```bash
PORT=5484 npm start
PPP_LOCAL_URL=http://127.0.0.1:5484/ node tools/boards/qa/gcse-resource-catalogue.cjs 1GA0 1GB0 1HI0 C120QS
```

### AQA Business, PE and Food official paper catalogue candidate

The [independently reviewed source handoff](https://github.com/PurePastPapers/Purepastpapers/pull/221)
covers 35 additional paper routes for AQA Business (8132, now on main with its own catalogue), Physical Education
(8582) and Food Preparation & Nutrition (8585). There are 30 administered papers
from November 2020–2021 and June 2022–2025 and five specimens. Each paper page
links the official question paper and scheme, with its publisher report if
available. The source records preserve publisher notices and keep unpaired
documents separate. The Business specimens carry publisher source-removal
notices. Food June 2019 has no verified question paper in the handoff.

[Official URL inventory](aqa-applied-source-inventory.json) ·
[Paper and hold manifest](aqa-applied-resource-coverage.json).
The candidate adds zero scored units. It uses metadata and official links,
without bundling PDFs, extracts or question images. Scored import still
requires written scope under the
[AQA copyright and AI policy](https://www.aqa.org.uk/about-us/who-we-are/our-standards/copyright-and-intellectual-property-policy).

The standard website deploy does not populate the school course map. Keep this
candidate unmerged until the established course-map release process has confirmed
these three new IDs. No school selections or Teacher Terminal files are part of
this candidate.

Local Chromium replay opened all 35 resource pages, tested both pending
Practice links for each qualification, and checked catalogue layouts at 320,
390, 768 and 1440 pixels. OCR History, GCSE Maths, and A-level Maths and Biology
also passed the replay. The native validator reported zero errors and 197
existing warnings.

```bash
PORT=5485 npm start
PPP_LOCAL_URL=http://127.0.0.1:5485/ node tools/boards/qa/gcse-resource-catalogue.cjs 8132 8582 8585
```

## Eduqas practice banks (`tools/boards/eduqas/bank.py`)

`python3 tools/boards/eduqas/bank.py SUBJECT_ID SLUG [--only PAPER_ID ...]` chops an Eduqas question paper
and mark scheme (cached via `boards_cache.py`) into image-backed practice packs (`data/packs/<slug>/`,
`data/<slug>-assets/`). A paper is only packed when its tariffs reconcile with the cover maximum and every
part has a mark-scheme heading; otherwise it stays `resources_only`. Results per paper are logged in
`eduqas-banks.json`. GCSE Music C660QS stays link-only (listening paper: needs the audio).
History C100QS papers head questions with a centred "QUESTION n" and print SPaG as a second tariff
("Marks for spelling, punctuation ... [3]"); bank.py reads the heading as the question number and adds
the SPaG tariff to the essay above it. Packed so far: Geography A C111QS, Geography B C112QS, Business
C510QS, History C100QS (all 116 components), PE C550QS.
### Practice banks for Edexcel 1GA0, 1GB0, 1HI0 and Eduqas C120QS (December 2026)

`python3 tools/boards/written/chop.py SUBJECT_ID` turns each catalogued paper into practice units:
one unit per lettered part (Pearson, Eduqas), cropped from the official question paper with its
mark-scheme entry. Tariffs are read from the paper and cross-checked against the scheme's mark column;
units whose scheme entry cannot be found, or whose scheme marks disagree, are left out and listed in
`data/imports/<slug>/chop-report.json`. Optional questions become `choice_groups` from the printed
"answer two of" / "EITHER ... OR" instructions. Then `tools/assets/compact.py --slug <slug>` and
`tools/boards/apply_fragments.py data/imports/<slug>`.

Result: Geography A 583 units (23 papers), Geography B 454 (24), History 614 (118), Religious
Studies 596 (71). Papers whose units do not reach the paper total carry `coverage_status: partial`.

## OCR GCSE English, Drama, Food, D&T, Latin and Classics (`tools/boards/ocr/gcse_*.py`)

Eight OCR GCSE specs from `tools/boards/ocr/gcse_quals.json`: English Language J351, English Literature
J352, Drama J316 (written component 04), Food Preparation & Nutrition J309 (01), Design and Technology
J310 (01), Latin J282, Classical Civilisation J199 and Ancient History J198.

```bash
python3 -m tools.boards.ocr.gcse_catalogue J351 J352 J316 J309 J310 J282 J199 J198 --sources /tmp/ocr-src
python3 -m tools.boards.ocr.gcse_written_bank J351 ... --sources /tmp/ocr-src --report docs/audits/gcse-board-expansion/ocr-gcse-written-report.json --write
python3 -m tools.boards.ocr.gcse_choices ocrgcseenglang ocrgcseenglit ocrgcselatin ocrgcseclassciv ocrgcseanchist
python3 tools/assets/compact.py --slug ocrgcsefood   # and the other ocrgcse* slugs
```

`gcse_catalogue.py` reads the public OCR assessment page, pairs each written question paper with its mark
scheme (and insert), and takes the total and time from the printed cover. `gcse_written_bank.py` is a
variant of the OCR written chopper (`written_bank.py`): topics come from the component, section heading
or keyword rules; papers where candidates choose questions reconcile when the tariffs cover at least the
cover total; schemes printed out of paper order (English Literature prints every (a) before every (b))
are matched label by label, and a part never borrows another question's scheme. For J352 the extracts
printed after a question's parts are cropped with that question. Per-paper results are in
`ocr-gcse-written-report.json`; papers that do not chop cleanly stay as official links.
`gcse_choices.py` then adds "answer one of" choice groups where every option is printed: a pack is only
given groups when one reading of its sections (compulsory, one question, one of the closing essays, or one
of several equal sections) matches the cover total exactly; otherwise it is marked `coverage_status:
partial`, so its questions are practised one by one but it is never sat as a full paper.

Art and Design J170 has no written exam (portfolio plus externally set task), so it is not included.

### Subject expansion: AQA GCSE practice banks from official PDFs

`python3 tools/boards/aqa/written_bank.py CODE ... --sources DIR [--write]` chops each catalogue paper's
official question paper and mark scheme into one scored unit per printed tariff (source-pixel crops), with the
part's own mark scheme crop (the whole question, or the neighbouring rows, where AQA's scheme does not split it;
`scheme_scope` records which). A paper is imported only when its tariffs reconcile to the cover maximum, counting
optional questions once. Listening units link the official audio. Spec tagging is component level.
Per-paper outcome: [aqa-written-banks-gcse.json](aqa-written-banks-gcse.json).

First batch: Dance 8236 (7 papers), Design and Technology 8552 (6; the specimen has no text layer), Economics 8136
(14), French 8652 and German 8662 (Sample set 1, all six components each).

Second batch ([aqa-written-banks-gcse-2.json](aqa-written-banks-gcse-2.json)): Level 2 Further Maths 8365 (12/12),
Statistics 8382 (26/31; 2019 Paper 1 has no published scheme), Sociology 8192 (14/14), Media Studies 8572 (13/13).
Music 8271 stays link-only (Section A is a listening paper and needs the audio).

Second batch (`written_bank.py 8702 8261 8692`): English Literature 8702 (18 papers, including the 2021-22 adapted
1M/1N/1P papers, whose cover is "answer one question"), Drama 8261 Component 1 (7; Section B offers each set play
as its compulsory parts plus one of the two final parts, so options share parts) and Spanish 8692 (Sample set 1,
all six components; Listening links the official MP3 and transcript).

Eduqas English Language C700QS (`tools/boards/eduqas/bank.py EDUQAS_GCSE_ENGLANG_C700QS eduqasgcseenglang`):
all 30 papers. Every unit links the paper's Resource Material insert and the question paper (Component 2 prints the
second reading extract in the paper itself). Component 2 short-answer questions use the whole question's scheme
(answers are printed after all its parts) and both Section B writing tasks share the Section B band scheme.

## OCR GCSE sciences (`tools/boards/ocr/gcse_science.py`)

Gateway J247–J250 and Twenty First Century J257–J260. `catalogue` reads each public OCR assessment page
(June 2018 onwards plus November series) and the specification PDF: papers, tiers, and a spec outline of
chapters/topics with their numbered sub-topics. `bank` chops every catalogue paper with
`tools/boards/ocr/written_bank.py` (tariff-bounded source crops, mark-scheme row crops, totals reconciled
to the cover); each unit's spec point is the sub-topic whose specification wording best matches the unit's
text, among the topics its component examines. Two science-specific adjustments live in gcse_science.py:
a wider scheme label column (indented "(ii)" rows) and answer lines such as "Total magnification = ... [2]"
are not taken for a "Total" row. Per-paper results: `ocr-gcse-science-banks.json`. Papers left link-only
are November 2020 (image-only scans) and a handful whose printed tariffs or scheme labels don't reconcile.

```
python3 -m tools.boards.ocr.gcse_science catalogue --sources /tmp/ocr/src
python3 -m tools.boards.ocr.gcse_science bank J247 --sources /tmp/ocr/src --write --report docs/audits/gcse-board-expansion/ocr-gcse-science-banks.json
```
