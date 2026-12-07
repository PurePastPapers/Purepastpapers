# OCR A-level History A (H505): real past papers

Added 7 December 2026. Before this the bank held only the official specimens.

## What is in the bank

- 339 verified paper + mark scheme pairs on OCR's public assessment page: November 2021,
  June 2022, 2023, 2024 and 2025 for all 58 units (Y101-Y113, Y201-Y224, Y301-Y321), plus the
  58 specimens.
- 326 papers are built as practice (271 real, 55 specimens); the other 13 open as official PDFs
  (`data/imports/ocrhistory/practice-coverage.json` lists each reason: scheme labels the
  builder cannot locate, a repeated printed label, a choice that does not reproduce the total).
- 21 compulsory questions are left out because OCR removed a source or passage for copyright
  ("Item removed due to third party copyright restrictions"; one paper prints "thrd").
  They are listed under the paper's `excluded_questions` with `compulsory: true`, which
  `js/data/schema.js` counts towards the printed total.
- Tags are unit level (`OCR_H505_<unit>_ALL`) or unit + section (`_A`, `_B`), model reviewed.
- AS H105 papers (Y131-Y254) share the page but are not imported.

## Not imported: OCR's own listing errors

- June 2022 Y305: the link serves the June 2019 paper.
- June 2024 Y201: the public PDF is a 2-page fragment without the questions.
- June 2025 Y222: the mark scheme link serves the Y221 scheme.
- June 2025 Y314: the question paper link serves the Y303 mark scheme.

Re-check these on OCR's page; once fixed, re-run the steps below.

## Rebuild

```
python3 /path/fetch (any script that calls tools.boards.ocr.discover.verify_document for each
listed document) into CACHE/sources, with CACHE/H505-assessment.html saved from
https://www.ocr.org.uk/qualifications/as-and-a-level/history-a-h105-h505-from-2015/assessment/
python3 -m tools.ocrhum.sources CACHE --code H505
python3 -m tools.ocrhum.build_humanities CACHE/sources --code H505
python3 -m tools.ocrhum.drop_removed CACHE/sources --code H505
python3 tools/assets/compact.py --slug ocrhistory
```

Then copy `archive-fragment.json` to `data/papers/OCR_ALEVEL_HIST_H505.json`, run
`tools/boards/apply_fragments.py data/imports/ocrhistory` and `node tools/public/build.mjs`.
Do not run `integrate_humanities.py` for one subject: it rewrites every OCR humanities bank.
`build_humanities` rewrites practice-coverage.json, so re-add the exclusion and not-imported
lists afterwards.

## Pipeline fixes made for H505

- `tools/boards/ocr/discover.py`: H505's page nests "Unit group N" lists inside each exam
  series heading; those sub-headings used to reset the series, so no real paper was found.
- `tools/ocrhum/sources.py`: real H505 covers print "Y101/01" without "H505/"; six November
  2021 / June 2023 PDFs have no cover page at all, so the running header is accepted.
