# AQA GCSE History 8145

The import uses AQA's public assessment catalogue and scheme of assessment. It checks the publisher digest, printed qualification and option, official sitting title, question wording, scoring bands and separate SPaG values before writing a practice record. The November 2020 and 2021 source files can retain their original June cover date. The publisher's November filenames and publication titles establish the sitting for those exact files.

The assessment has four option groups. The registry fragment carries 16 options and 240 possible combinations with one option per group. An option booklet is partial practice. Exam questions requiring an interpretation or separate source are excluded from scoring here, with the originals linked from the paper page when publicly listed. The report dataset contains links and verified question headings without report excerpts. The filters identify 55 official content parts across the 16 options. Content-topic review is bound to the question ID, wording, tariff and both source PDF checksums. The record retains the assessment skill separately. Thematic essays that assess the whole study carry all four content parts. Historic-environment questions carry the site-study part and the relevant depth content.

## Reproduce

Run from the repository root. Keep the source cache outside the working tree.

```sh
PYTHONDONTWRITEBYTECODE=1 python tools/aqa_gcse_history/sources.py ../aqa-history-8145-private
PYTHONDONTWRITEBYTECODE=1 python tools/aqa_gcse_history/build.py ../aqa-history-8145-private/resolved.json --write
node tools/aqa_gcse_history/check.mjs
python -B tools/aqa_gcse_history/check_report_pages.py ../aqa-history-8145-private/resolved.json
node tools/aqa_gcse_history/browser.mjs
```

The browser command expects the repository's installed Playwright and Chromium. Use `PLAYWRIGHT_MODULE` and `PPP_TEST_CHROMIUM` for an existing installation. It runs the app locally, overlays the integration fragments in browser memory, and uses synthetic responses and marks. Root validation and tests run against the exact integrated tree before release.

The earlier June 2025 pilot in PR #228 covers 11 questions across Germany (24 of 40 marks), the First World War (28 of 44), Health and the People (36 of 44) and Elizabethan England (32 of 40). `data/imports/aqagcsehistory/coverage.json` identifies all 96 option and sitting combinations in the checked window, sources that were held, and the exact excluded question numbers and marks. This series covers public administered papers. Specimens and secure exams are outside its practice coverage.

## Integration

The source inventory, coverage ledger, registry and index fragments are under `data/imports/aqagcsehistory/`. Add the subject next to GCSE History in `data/subjects.json`. Keep the existing OCR entry and course key. Append the pack and report fragments keyed by their exact IDs. Copy the 66 reviewed report records from `data/imports/aqagcsehistory/reports/` to `data/reports/aqagcsehistory/` in the same integration change as the report-index fragment. The draft keeps these records under imports so the runtime report directory and its shared index stay in sync until activation. Keep publication of raw publisher PDFs, third-party source images and examiner-report prose outside this release. Keep partial booklets in Individual Questions and Build a Test, with no full sitting.

`school-course-map-evidence.json` gives the expected additive mapping rows for this subject and for the two resource-only drafts, PRs #224 and #225. Reproduce the rows from the exact merged registry with `tools/schools/course-subjects.mjs` and review the diff through the usual integration path. The evidence file neither edits choices nor applies a migration.

The browser test uses self-marking. The static check requires that these records remain AI-ineligible until the official prompt and full scheme crop, marks and independent review status pass the existing marking evidence gates. Preserve that gate when integrating. Run an independent source and pupil-path check on the exact integration tree and confirm packaging before release.

## Series evidence

The wider branch covers 245 questions in 93 of 96 option booklets, spread across all 16 options. It keeps 171 source-dependent parts and eight wording or tariff mismatches outside the scoreable pool. November 2020 1BB remains link-only because neither self-contained prompt matches its mark scheme wording exactly. The public catalogue has no exact assessment pair for November 2021 1BE or June 2025 2BA. The generic June 2025 1B question-paper record resolved to 1BB through the printed qualification code and option on its cover.

| Series | Partial booklets | Scored questions |
| --- | ---: | ---: |
| November 2020 | 15 | 40 |
| November 2021 | 15 | 40 |
| June 2022 | 16 | 42 |
| June 2023 | 16 | 42 |
| June 2024 | 16 | 41 |
| June 2025 | 15 | 40 |

All 174 questions with a report in the checked public catalogue link to the exact question page. The other 71 questions have no option or section report in that catalogue. The new WebP catalogues occupy 26,532,187 bytes across 93 files. The largest is 379,463 bytes. Deployment bundle counting and preview remain integration checks.

The 43 focused baseline tests and scoped validator passed. The static scope check exercised all 240 valid routes and all 16 options, the exact held booklets, paper-sitting eligibility and the separation of the self-contained scored units. Chromium saved all 16 options through five different route selections. It reopened an Individual Questions attempt and a six-question Build a Test session, including their answers, marks and review. The independent reviewer checked official option covers, content assignments and report pages across four groups and four June series. Their review added the later hospital period to June 2022 Health and the People Question 02.

The unmodified independent crop auditor from PR #220 reconstructed all 490 prompt and scheme images with zero findings when supplied with the catalogue availability inventory. The scoped validator produced 93 expected partial warnings and zero errors. AI marking stays gated. The integration review covers the final shared registry and deployment packaging.


```sh
node tools/aqa_gcse_history/check.mjs --qa-inventory > "$qa_directory/history-qa-inventory.json"
PYTHONPATH="$PWD/tools/boards/qa" python -B "$independent_qa_directory/audit_gcse.py" \
  --root "$PWD" --sources "$aqa_history_source_cache/pdf" \
  --inventory "$qa_directory/history-qa-inventory.json" aqagcsehistory
```
