# AQA GCSE Citizenship Studies 8100: handover

Added 7 Dec 2026. 14 public papers (Nov 2020, Nov 2021, Jun 2022-Jun 2025, Papers 1 and 2, plus the
official specimens), 356 scored parts, 1,116 marks.

## Rebuild (one go)

```
python3 tools/boards/aqa/gcse_written_catalogue.py --refresh 8100   # AQA resource list
python3 tools/boards/aqa/gcse_written_catalogue.py 8100             # subject, papers, spec stub
# download every full_paper_pdf_url / full_mark_scheme_pdf_url of data/papers/AQA_GCSE_CITIZ_8100.json to DIR
python3 tools/boards/aqa/written_bank.py 8100 --sources DIR --write  # crops, part schemes
python3 tools/aqacitiz/finalize.py --sources DIR                     # copyright exclusion, Source F context
python3 tools/tagging/tag_keyword_bank.py aqa_8100 --write           # spec topic tags (needs scikit-learn)
python3 tools/aqacitiz/tag_fixes.py                                  # lead-review corrections + review provenance
python3 tools/assets/compact.py   # then revert files it touches outside data/aqagcsecitiz*
node tools/ai-marking-catalogue.mjs --write && node tools/public/build.mjs
```

`tools/tagging/ocr_cache/AQA_GCSE_CITIZ_8100.json` holds each part's text from the PDF text layer
(script in the thread; the tagger reads it because the parts are image crops).

## Not imported

- June 2018 and June 2019: not on AQA's public page. June 2026: not yet published.
- November 2021 Paper 1 Q05.3 (4 marks): AQA removed Source D (third-party copyright). Listed under
  that paper's `excluded_questions`.

## Fixes made to the shared AQA written importer

- Options E and F of "two correct answers" items now stay with their part (were attached to the next part).
- A multiple-choice stem printed under the tariff ("Shade in the one correct answer. [1 mark] / In the
  First Past the Post voting system the...") now stays with its part.
- Cover times written "1 hour 45 mins" are read as 105 minutes (the specimens were read as 60).

## Tags

Spec 3.2-3.5 (v1.1) bullet groups, 28 points. Paper sections fix the theme (P1 A Active citizenship,
P1 B Politics and participation, P2 A Life in modern Britain, P2 B Rights and responsibilities). P1
Q01/Q02 are fixed by structure (3.5.1 / 3.5.2). The other 286 parts were keyword/text-model tagged
and every one was read by the lead model: 74 corrected (agreement 74%). `reviewer_type: model`.
