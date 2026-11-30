# OCR GCSE History B (SHP) J411 question bank: handover

Import of `OCR_GCSE_HIST_J411` run under the question-bank brief, following
`/mnt/project-files/context/question-creation-lessons.md`. Pipeline: `tools/gcsehist/`.

## Scope and owner decisions

- **Route (owner, 16 November 2026):** Crime and Punishment, c.1250 to present with The Norman
  Conquest, 1065–1087 (J411/14); History Around Us (J411/21); Viking Expansion, c.750–c.1050 with
  Living under Nazi Rule, 1933–1945 (J411/33). No other J411 option is imported.
- **Rights (owner, 29 November 2026):** "do all of the OCR exam board subject questions, use the
  current papers on the site". OCR rights are per subject; this request covers J411. GCSE PE J587 is
  not taken at the owner's school and was left alone.
- **Textbook:** none supplied. Navigation is the official specification only
  (textbook organisation awaiting owner).
- Reviews are model reviews (`reviewer_type: model`), never teacher review.

## Sources

OCR's public assessment page lists only these J411 series. Everything public on the route is imported.

| Series | Components on the route | Notes |
| --- | --- | --- |
| June 2023, 2024, 2025 | 14, 21, 33 | combined papers, 80 / 50 / 80 marks |
| November 2021, June 2022 | 41, 52, 61, 71, 83 | each study was a separate 1-hour component: Norman Conquest 41 (50), Crime and Punishment 52 (40), History Around Us 61 (40), Viking Expansion 71 (40), Living under Nazi Rule 83 (40) |
| Sample assessment materials | 14, 21, 33 | question paper and scheme in one PDF, SPECIMEN watermark |

**Not public:** June 2018, June 2019 and November 2020 (on the site's catalogue as 14/21/33 rows,
OCR now keeps them behind Teach Cambridge). They are recorded in the inventory as unavailable and
were never fetched from anywhere else. The site's generated catalogue rows for those sittings, and
its 2021/2022 rows labelled 14/21/33, are hidden automatically once reviewed questions exist
(`js/data/content-repository.js`), so the site now lists the real component codes.

`tools/gcsehist/inventory.py` reads the page, fetches each PDF into a SHA-256-recorded cache and writes
`data/imports/gcsehist/inventory/j411-inventory.json`. The 2025 examiners' reports are shared across
components (for example "J411/14/15/16") and are linked to the route paper.

## Extraction (`extract.py`, `ocr-j411-layout-v1`)

J411 papers print no answer space for the studies, so the question pages hold only questions and the
printed interpretations and sources.

- One unit per printed tariff. 1(a)–(c), 6(a)–(b) and 1(a)–(b) (component 41) are separate units with
  their own crops; the first part's crop includes the bare question number.
- "Spelling, punctuation and grammar ... [5]" after a tariff is added to that question
  (`spag_marks: 5`): History Around Us 2023+ and every SPaG question in component 41.
- "Interpretation X" and "Source X" blocks (text and pictures) are separate unscored context
  figures, attached only to the units whose wording names them.
- Choice groups: "Answer Question 4 or Question 5" (one of two); History Around Us "Answer any two
  questions" (`choice_choose: [2]`).
- Every booklet reconciles to its cover total with zero exceptions.
- **Copyright removed (excluded and listed):** June 2024 J411/33 Q7 (Interpretation B removed);
  June 2025 J411/33 Q6 (Source A) and Q7 (Source B, Interpretation D).

## Schemes (`schemes.py`)

Each question's block runs from its "Question N – X marks" heading to the next question's heading.
1(a)–(c) share one block (`scheme_scope: full_question`, with the part label, so the site says it
includes the other parts). 6(a)/6(b) and 41's 1(a)/1(b) have their own (`part`). SPaG questions get
OCR's SPaG grid appended; June 2022 J411/41 prints the grid as a picture, which is used.

## Tagging and coverage

Tags are the site's existing section-level points (checked against specification Version 2.0,
June 2026): 1.1–1.4 Crime and Punishment periods, 2.1–2.5 Norman Conquest sections (2.6
interpretations as crossover), 3.1–3.2 History Around Us, 4.1–4.5 Viking Expansion, 5.1–5.5 Living
under Nazi Rule (5.6 interpretations as crossover). No IDs changed.

Result: 22 booklets, 126 questions, 153 scored units (3 excluded), 1,260 marks available,
14 examiner reports. Difficulty: easy 42 (1-mark recall, 3-mark interpretation), medium 35
(5, 7, 9, 10 marks), hard 76 (12, 15, 18, 20 and History Around Us essays).

## Checks

- `tests/gcsehist-bank.test.mjs`, full `npm test` and `npm run validate` (0 errors; the two papers
  with excluded questions warn that they fall short by exactly those marks).
- `tools/browser-gcsehist-bank.cjs` passes: all 153 units in the bank, question/scheme/source pixels
  load, a paper page lists its 12 questions, no overflow from 320 to 1440 px.
- `python3 tools/assets/compact.py --slug gcsehist` run (30 MB of catalogues).

## Reproduce

```sh
R=../j411-research   # page.html, sources/, candidates/, review-src/, reviews/
curl -A "Mozilla/5.0" -o $R/page.html https://www.ocr.org.uk/qualifications/gcse/history-b-schools-history-project-j411-from-2016/assessment/
python3 tools/gcsehist/inventory.py $R/page.html --sources $R/sources
INV=data/imports/gcsehist/inventory/j411-inventory.json
python3 tools/gcsehist/extract.py $INV --sources $R/sources --output $R/candidates
python3 tools/gcsehist/reviews.py $R          # review sheets: data/imports/gcsehist/review-src/
python3 tools/gcsehist/build.py $INV --sources $R/sources --candidates $R/candidates --reviews $R/reviews
python3 tools/gcsehist/finalize.py --research $R
python3 tools/assets/compact.py --slug gcsehist
node tools/public/build.mjs
```

The review line sheets are committed in `data/imports/gcsehist/review-src/`; copy them to
`$R/review-src/` before running `reviews.py`.

## Still open

- June 2026 papers, once OCR publishes them.
- Textbook organisation, if the owner supplies one.
