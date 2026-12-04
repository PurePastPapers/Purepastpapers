# AQA GCSE History 8145

The import uses AQA's public assessment catalogue and scheme of assessment. It checks the publisher digest, printed qualification and option, official sitting title, question wording, scoring bands and separate SPaG values before writing a practice record. The November 2020 and 2021 source files can retain their original June cover date. The publisher's November filenames and publication titles establish the sitting for those exact files.

The assessment has four option groups. The registry fragment carries 16 options and 240 possible combinations with one option per group. An option booklet is partial practice. Exam questions requiring an interpretation or separate source are excluded from scoring here, with the originals linked from the paper page when publicly listed. The report dataset contains links and verified question headings without report excerpts. The filters identify the official option and assessment skill. Finer historical subtopics are outside this mapping.

## Reproduce

Run from the repository root. Keep the source cache outside the working tree.

```sh
PYTHONDONTWRITEBYTECODE=1 python tools/aqa_gcse_history/sources.py ../aqa-history-8145-private
PYTHONDONTWRITEBYTECODE=1 python tools/aqa_gcse_history/build.py ../aqa-history-8145-private/resolved.json --sitting JUN25 --option 1AB --option 1BA --option 2AA --option 2BC --write
node tools/aqa_gcse_history/check.mjs
node tools/aqa_gcse_history/browser.mjs
```

The browser command expects the repository's installed Playwright and Chromium. Use `PLAYWRIGHT_MODULE` and `PPP_TEST_CHROMIUM` for an existing installation. It runs the app locally, overlays the integration fragments in browser memory, and uses synthetic responses and marks. Root validation and tests run against the exact integrated tree before release.

The selected June 2025 pilot covers 11 questions across Germany (24 of 40 marks), the First World War (28 of 44), Health and the People (36 of 44) and Elizabethan England (32 of 40). The other exact official option resources can be browsed as links. `data/imports/aqagcsehistory/coverage.json` identifies all 96 option and sitting combinations in the checked window, sources that were held, and the exact excluded question numbers and marks. The sweep command is the second command above without the sitting and option flags. Current generated practice does not include the specimen editions or secure exams.

## Integration

The source inventory, coverage ledger, registry and index fragments are under `data/imports/aqagcsehistory/`. Add the subject next to GCSE History in `data/subjects.json`. Keep the existing OCR entry and course key. Append the pack and report fragments keyed by their exact IDs. Keep publication of raw publisher PDFs, third-party source images and examiner-report prose outside this release. Keep partial booklets in Individual Questions and Build a Test, with no full sitting.

`school-course-map-evidence.json` gives the expected additive mapping rows for this subject and for the two resource-only drafts, PRs #224 and #225. Reproduce the rows from the exact merged registry with `tools/schools/course-subjects.mjs` and review the diff through the usual integration path. The evidence file neither edits choices nor applies a migration.

The browser test uses self-marking. The static check requires that these records remain AI-ineligible until the official prompt and full scheme crop, marks and independent review status pass the existing marking evidence gates. Preserve that gate when integrating. Run an independent source and pupil-path check on the exact integration tree and confirm packaging before release.
