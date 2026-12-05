# AQA GCSE Business 8132 question bank: handover

Practice questions for `AQA_GCSE_BUS_8132` (5 December 2026). The pipeline is the AQA GCSE Geography one
(`tools/gcsegeog/`) copied to `tools/aqabus/` and adapted; the subject itself, its specification and the paper
catalogue came in with PR #258.

## Status

Built, verified locally and activated in the pack index. Tags and difficulty are **model-reviewed**
(`reviewer_type: model`), not teacher-reviewed.

| Group | Booklets | Printed parts | Scored units | Excluded |
| --- | --- | --- | --- | --- |
| Exams Nov 2020, Nov 2021, June 2022 to June 2025 (Papers 1 and 2) | 12 | 312 | 312 | 0 |
| Official specimens (Papers 1 and 2) | 2 | 48 | 35 | 13 |
| **Total** | **14** | **360** | **347** | **13** |

Every booklet reconciles to its cover maximum (90). Difficulty: 211 easy, 96 medium, 40 hard (by tariff and command
word). All 31 specification leaves have at least one question. Figures: `data/imports/aqabus/coverage.json`.

- **Not public:** June 2018 and June 2019 (in the site catalogue) and June 2026 are not on AQA's public
  assessment-resources page, so they are not imported. Modified (MQP) papers repeat the same questions.
- **Excluded (13):** the specimen case studies "Item A: Krispy Kreme" (Paper 1 Q2) and "Item C/D/E: Apple Inc" (Paper 2
  Q3) are copyright-removed in AQA's public specimen ("-CR" files), so every part that depends on them is listed in
  `excluded_questions`.

## How it works

- `resources.py` (gcsegeog) lists AQA's file records; `inventory.py` keeps standard papers, schemes and reports.
- `extract.py`: one unit per printed part. The case study under a bare question label is the shared stem. A **later case
  item** (Item B, D, E) printed between two parts is split out as its own block and attached to every later part of the
  question (`items` in the candidate; rendered as `QP_Item_B.webp` and shown under "Item B - from the question paper").
  Answer-field labels from the previous part ("Way 1", "Workings", "Answer %") are not question text.
- `schemes.py`: labels "2.3" / "01.7" at the margin; the Section A answer grid rows ("1.1 B ...") are each cropped
  alone. A levels row such as "2 4-6" is never a label.
- `reviews.py draft` writes keyword-tagged line sheets; they were read and corrected by the reviewer and are kept in
  `data/imports/aqabus/review-src/`. `reviews.py compile` refuses a Paper 2 topic on Paper 1 and vice versa
  (3.1 and 3.2 on both; costs and calculations, FIN_3.6.3, allowed on Paper 1).

## Rebuild and verify

```sh
# sources: AQA page -> records.json -> PDFs (checked against AQA's sha1)
curl -sL -o page.html https://www.aqa.org.uk/subjects/business/gcse/business-8132/assessment-resources
python3 tools/gcsegeog/resources.py page.html > records.json
# fetch: tools/gcsegeog/fetch.py with KEEP = AQA-8132[12]
python3 tools/aqabus/inventory.py records.json --sources R/sources
python3 tools/aqabus/extract.py data/imports/aqabus/inventory/8132-inventory.json --sources R/sources --output R/candidates
cp -r data/imports/aqabus/review-src R/ && python3 tools/aqabus/reviews.py compile R
python3 tools/aqabus/build.py --research R
python3 tools/aqabus/finalize.py --research R --activate
python3 tools/assets/compact.py --slug aqabus
node tools/public/build.mjs
npm test && npm run validate
node tools/browser-aqabus-bank.cjs   # with npm start serving
```
