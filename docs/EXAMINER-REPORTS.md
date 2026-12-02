# Examiner reports by question

Individual Questions and Question Picker show **Examiner’s report** beside **Show mark scheme** for papers with reports. Verified specimen commentary uses **Sample-answer commentary**.
Either control can open independently. A report stays open when the question switches
between the question paper and the mark scheme. Linked cards show shared comments once
and identify the relevant parts. In a timed session the report first becomes available
during marking. Mark-as-you-go sets make the report available after the mark scheme
is revealed. In marking and review the fold loads its contents when opened.

## Sources and coverage

The report must match the active pack's paper ID and subject ID. The report index
supplies the verified publisher URL when a paper's catalogue link needs replacing.
Each report records its SHA-256, PDF page count and
the actual PDF pages for each excerpt or page-only match. Printed question labels
are kept in the excerpt headings. The matcher normalizes labels for comparison and
checks any section, option or route supplied with the target.

The project owner confirmed on 22 November 2026 that permission covers publishing
examiner-report excerpts and crops for all seven subjects below. The existing Biology A
record also names examiner reports. Candidate responses are linked at the relevant
PDF pages. AQA Politics Answers and Commentaries for the June 2022 questions are
linked as sample-answer commentary under their own label.

For banks where the repository records permission for question papers and mark
schemes only, Practice links directly to the relevant pages of the publisher’s
report. A verified paper-level PDF is available when the source cannot be mapped
to a more specific part. The coverage audit records each scope and any gaps.

| Bank | Coverage decisions |
| --- | --- |
| Edexcel Maths 8MA0/9MA0 | Includes the October 2020 8MA0/21 report under its publisher's unusual file name. Verified the split between Q11(a) and Q11(b) in the October 2020 9MA0/01 report. |
| Edexcel Biology A 8BN0/9BN0 | Includes November 2021 9BN0/01 and /03 with printed short headings. October 2020 AS notices say no reports were published. A public 8BN0/02 June 2022 report was not found. |
| Edexcel Physics 8PH0/9PH0 | Includes October 2020 9PH0/01. June 2024 9PH0/01 shows examiner commentary for Q11–18 as zoomable crops from the official report. Candidate responses link to their PDF pages. Both autumn 2021 AS PDFs are no-report notices. |
| Edexcel History 9HI0 Route H | Supports 1H, 2H.2 and 33. Shared 2H reports omit 2H.1 feedback and keep 2H.2 Q2, Q5 and Q6. The June 2024 1H and 2H.2 feedback appears as zoomable crops from the official report. Four publisher PDFs are no-report notices. |
| AQA Politics 7152 | 11 active reports have matching booklets. Six November papers have no public report. June 2025 Paper 1 has an official report but no active question pack. Its source is recorded in [availability.json](../data/imports/reports/availability.json). |
| AQA Geography 7036/7037 | 18 reports are integrated. Six newer A-level reports are organised by mark or assessment objective. Their cards show exact excerpts and links to verified shared question-type feedback and candidate responses. Four administered booklets have no public report. |
| OCR Computer Science H046/H446 | 16 question-level reports and two November 2021 general reports. The June 2022–2025 H446/02 Section B start questions are checked against each printed paper. Candidate responses and the examiner's printed Section B code example are presented separately. |

The coverage audit uses the production subject registry, content loader and Practice
eligibility. It counts unique paper IDs and scored question IDs. Parts scored
separately each count once, including when Practice groups them on one card. Official
specimen, sample and exemplar papers have separate denominators. The audit also
lists catalogue-only papers and subjects without a written question bank.

Each scored unit is counted by its strongest available feedback. An unsplit unit
can match its whole-question commentary exactly. Shared, parent-part, whole-question
feedback on split cards, section feedback and paper overviews are broader scopes.
The JSON retains secondary scopes, verified page links, full-PDF fallbacks, source
availability, and units without a scoped match in an incomplete report. Unsuccessful
publisher searches carry their own status, distinct from explicit non-publication
notices. Report URLs already configured in the catalogue can still need verification.

## Data and tools

| Path | Purpose |
| --- | --- |
| `data/reports/index.json` | Lists report files by paper ID and records verified publisher notices where no report exists. |
| `data/reports/<bank>/<PAPER_ID>.json` | Source identity, checksum, page count, review status, general feedback and scoped sections. |
| `data/imports/reports/availability.json` | Source evidence for no-report notices and known reports outside the active packs. |
| `data/imports/reports/*-source-audit.json` | Publisher search findings by paper ID. |
| `js/engine/examiner-report.js` | Matches printed questions, parts, parent parts, grouped targets and sections. |
| `js/data/examiner-reports.js` | Session fold, Practice panel, official source links, crop zoom and loading. |
| `tools/reports/extract.py` | Common Pearson and Politics extraction plus index generation. |
| `tools/reports/{history,geography,computing}.py` | Report extractors for the three board layouts. |
| `tools/reports/stem_gaps.py` | Rebuilds identified reports with layout exceptions and page-only mappings. |
| `tools/reports/biology_2025.py` | Restores verified short headings and page carryover on AS Biology Paper 1, June 2025. |
| `tools/reports/pearson_type3.py` | Converts the June 2024 Physics and History reports with unreadable text layers into scoped publisher crops. |
| `tools/reports/visible_boxes.py` | Rebuilds verified Physics comment and tip boxes affected by off-page text. |

A section target can be `{"q":"3","part":"(b)(i)"}`, `{"q":"1","part":"01.1"}`
or `{"section":"A"}`. An exact target can also constrain its section, route or option.
When the pack has no section field, a verified printed section can enumerate its
question numbers with `{"section":"A","questions":["1","2"]}`. Multiple targets
identify grouped feedback. An empty paragraph list with verified pages gives a
page-specific PDF link. Use `coverage_status: "page_only"` for scoped page links
without reproduced content and `"pdf_only"` for a full document. Sections from
a second PDF set `source_url` and declare that PDF’s URL, page count and SHA-256
in the report’s `sources` array. Candidate-response figures carry a page or page
range in their section’s PDF. Figures such as an examiner diagram have their own
label. Verified sample answers and commentary use `source_kind: "sample_commentary"`.
Use `verified_undiscussed_question_ids` to record individual scored units that a
reviewed, partially mapped report does not discuss. The panel can then distinguish
those units from questions whose scope still needs checking in the full PDF.

Maths comments with equations use crops. Physics and Biology use crops for equations. The three June 2024 reports with unreadable text layers use crops for the printed examiner prose too. OCR Computer Science retains one crop for code
indentation. Report crops count towards [the site-size check](SITE-SIZE.md).

The archived OCR Chemistry A reports cover the two June 2016 H032 components
and all five June 2017 H032 and H432 components. The page links use the component headings in the report body. The
H432 report’s contents page lists different starting pages. The archived
reports show page links and identify their hosting. The H432 report panel also
keeps OCR’s published qualification summary available.

## Regenerate and verify

Supply original PDFs under their paper IDs or publisher file names. The different
board extractors read their recorded source inventories and check source identities
or hashes. The shared extractor accepts `--paper PAPER_ID` to select specific papers.
Use the STEM helper for the short headings, verified board misprints, or unreadable
text layers described above.

```sh
python3 tools/reports/extract.py --self-test
python3 tools/reports/extract.py --subject politics --pdf-dir /path/to/pdfs
python3 tools/reports/history.py --pdf-dir /path/to/pdfs
python3 tools/reports/geography.py --pdf-dir /path/to/pdfs --output-dir data/reports/geography
python3 tools/reports/computing.py --pdf-dir /path/to/pdfs
python3 tools/reports/stem_gaps.py /path/to/pdfs --existing-fixes
python3 tools/reports/visible_boxes.py /path/to/pdfs
python3 tools/reports/biology_2025.py /path/to/pdfs/EDX_8BN0_2025_JUNE_01.pdf
python3 tools/reports/pearson_type3.py /path/to/pdfs
python3 tools/reports/extract.py --index-only
node tools/reports/coverage.mjs --all --json
npm run validate
npm test
node tools/browser-examiner-report.cjs
node --test tests/site-size.test.mjs
```

For OCR Chemistry A, apply the archived 2016 and 2017 links after running
`tools/reports/chemistry_links.py`. Save the checksum-matched report files as
`H032_2016_PAPA.pdf`, `AS_PAPA.pdf` and `OCR_2017_REPORT_TO_CENTRES.pdf` in the PDF directory, then run
`python3 tools/reports/ocr_chemistry_archives.py --pdf-dir /path/to/pdfs` and
`python3 tools/reports/extract.py --index-only`.

Compare first and last headings, grouped parts, candidate-response captions, page
breaks and section boundaries with the source PDF and relevant card. Review exact
and negative paper, part, route and option matches. Use `model_reviewed` when the
report is checked to that level. Sampled visual review alone leaves the report
`unreviewed`.

To compare coverage with a previous checkout, save its audit and generate the
bank-by-bank tables from the integrated branch:

```sh
node tools/reports/coverage.mjs --root /path/to/baseline --json > /tmp/coverage-before.json
node tools/reports/coverage.mjs --compare /tmp/coverage-before.json --markdown
```

Add `--all` with JSON output for per-paper and per-unit results. The summary JSON
includes qualification, tier, component, module and route breakdowns. A paper
shared by several routes can appear in more than one breakdown, and the bank
denominator counts it once. The JSON includes a browser example per bank where a
verified source can be opened on an eligible card. Open the example's `href`,
filter Practice by the `paper_id`, and find the `card_id` using its `card_attribute`.
Source evidence files use a `papers` object keyed by
paper ID with `status` set to `verified_published`, `not_published`, `not_found` or
`unverified`, plus its `source_url` and search or verification notes where available.
Use `--evidence` to include evidence files from outside the checkout.


The June 2019 AQA GCSE Psychology reports use archived copies linked at the
printed question heading. To regenerate, supply both `WRE` reports and matching
`QP` papers under their AQA filenames, run
`python3 tools/reports/aqa_gcsepsych_archives.py --pdf-dir /path/to/pdfs`, and
rebuild the report index with `python3 tools/reports/extract.py --index-only`.

The archived OCR GCSE Physical Education reports link to printed question and
section headings for June 2018 and June 2019. Both Autumn 2020 components link
to their paper-wide feedback on PDF pages 3–6. The Paper 2 cover and overview
body identify J587/02 despite the running header’s Paper 1 label. Supply the six
reports under their OCR filenames with the matching question and mark scheme PDFs
as `PAPER_ID-paper.pdf` and `PAPER_ID-scheme.pdf`. Then run
`python3 tools/reports/ocr_pe_archives.py --pdf-dir /path/to/pdfs` and
`python3 tools/reports/extract.py --index-only`.
