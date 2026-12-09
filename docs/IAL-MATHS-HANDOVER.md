# International A Level Mathematics (IAL) question bank: handover

Notes for the Pearson Edexcel International A Level Mathematics import (`EDX_IAL_MATH_YMA01`,
slug `edxialmaths`). Tools are in `tools/ialmaths/`; part display uses `tools/parts/refine.py`
as for the other maths banks (`docs/PART-DISPLAY.md`, `docs/IGCSE-MATHS-A-HANDOVER.md`).

## Status (8 December 2026)

**Built and staged, not live.** 92 unit papers: 828 source questions, 2,163 scored units,
6,900 marks; every paper's units add up to its printed 75 marks. Nothing is in
`data/packs/index.json` or `data/subjects.json`: the international level label and the unit
filter wait for William's approval of the mock-ups. Tags are **model-reviewed**.

| Unit | Papers | Source questions | Scored units | Marks |
| --- | ---: | ---: | ---: | ---: |
| P1 (WMA11) | 18 | 180 | 430 | 1,350 |
| P2 (WMA12) | 16 | 160 | 388 | 1,200 |
| P3 (WMA13) | 16 | 152 | 408 | 1,200 |
| P4 (WMA14) | 16 | 149 | 318 | 1,200 |
| M1 (WME01) | 15 | 115 | 306 | 1,125 |
| S1 (WST01) | 11 | 72 | 313 | 825 |
| D1 (WDM11) | 0 | | | deferred, see below |

Difficulty: 641 easy, 1,179 medium, 343 hard. Exact figures: `data/imports/edxialmaths/coverage.json`.
Trial activation with 4MA1 (fragments applied, then reverted): `npm run validate` 0 errors and
no new warnings (800 before and after).

## Sources

Pearson's public listing (`tools/boards/edexcel/intl_inventory.py`) lists 117 public unit papers
from January 2019 to October 2025. `tools/ialmaths/inventory.py --cache DIR --unit P1 ...`
downloads them; all 117 are verified PDFs. The listing often gives two spellings of a file
(`WMA11_01_que_...`, `wma11-01-que-...`); one may redirect to Pearson's 404 page, so every
spelling is tried and a file must end with `%%EOF` to count (cut-off downloads still start
with `%PDF-`). Variant papers (`01R`) keep their own id, e.g. `EDX_IAL_P1_2024_JUNE_R`.
The formula booklet is linked once on the subject (`formula_booklet_url` in the registry
fragment), never cropped into questions.

Not built (25, reasons in `coverage.json`): all 14 D1 papers; 3 S1 papers whose extraction does
not reconcile to 75 marks; 8 papers whose mark-scheme question starts are not found.

### D1 is deferred

Every D1 question paper has its answer booklet appended, and D1 questions refer to diagrams
printed only there ("Diagram 1 in the answer book"). The last question's region runs into the
booklet (21 pages), and the other questions would lack their diagrams. D1 needs an
answer-booklet mapping (which booklet pages belong to which question) before it can be shown.

## Specification

`data/specs/EDX_IAL_MATH_YMA01.json` from the Issue 3 (April 2019) specification
(`tools/ialmaths/build_spec.py`, SHA256 prefix `71351e66d8434cc8`). Sections are the units
(P1 ... D1), topics their numbered headings, points the 121 numbered statements
(`EDX_IAL_MATH_P1_1_4`). The specification prints S1's Normal distribution statement as
"5.1" under heading 6; it is stored as S1 6.1 with `printed_code: "5.1"`. Review sheets tag
the paper's own unit ("1.4"); a statement of an earlier unit is written "P1:1.5" and used
as a prerequisite.

## Pipeline

    python3 tools/maths/extract.py SOURCES --output R/candidates          # A level extractor (MediaBox)
    python3 tools/ialmaths/payloads.py R --only PAPER ...
    # Sonnet subagents write R/review-src/<PAPER>.txt following data/imports/edxialmaths/TAGGER.md
    python3 tools/ialmaths/reviews.py R
    python3 tools/ialmaths/build.py data/imports/edxialmaths/papers.json --sources SOURCES \
        --candidates R/candidates --reviews R/reviews --only PAPER ...
    python3 tools/ialmaths/package.py --only PAPER ...
    python3 tools/parts/refine.py --subject edxialmaths --sources BY_SHA --paper PAPER
    python3 tools/parts/lead-ins.py edxialmaths --paper PAPER ...
    python3 tools/assets/compact.py --slug edxialmaths --paper PAPER ...
    python3 tools/igcsemaths/joint_schemes.py edxialmaths R/candidates
    python3 tools/ialmaths/coverage.py

### IAL-specific handling

- `ialschemes.py`: the 9MA0 scheme indexer where it succeeds; otherwise question starts are
  read only from the first "Question ... Scheme ... Marks" table (IAL schemes open with numbered
  marking guidance, and the 2025 layout prints "Question" above "Number").
- `build.py`: printed part labels from the extractor's joint labels. IAL nests letters in romans,
  (i)(a), (i)(b), (ii)(a), which the extractor stores as a, b, a; one tariff for (a)(i) and
  (a)(ii) shows as "(a)(i)–(ii)". Pages that hold only "Question N continued" and ruled answer
  lines are dropped from question regions (pre-2022 booklets).
- 122 units where one printed mark covers (i) and (ii) show the whole-question scheme
  (`joint_schemes.py`). Part schemes of multi-unit questions: 1,739 matched or verified,
  122 joint tariffs and 203 others show the whole-question scheme.

## Tagging and the lead check

| Check | Units | Correct | Fixed |
| --- | ---: | ---: | --- |
| Pilot P1 June 2024, every line | 27 | 26 | Q1 integration read as differentiation |
| Random 10% (seed 21) | 204 | 201 | trapezium-rule table, two related-rates set-ups |

Taggers flagged steps that no statement of the paper's unit covers (a Pythagoras step inside
a P4 related-rates question, solving a quadratic in M1): they use the nearest statement of the
unit, with the earlier-unit statement as a prerequisite. Garbled extracted equations made some
tags inferences from the wording; those are listed in the batch notes, not hidden.

## Still to do before going live

1. William approves the mock-ups (level label; Unit filter for IAL).
2. Build the Unit filter (approved design), apply the fragments, add empty `data/papers/` and
   `data/questions/` files, regenerate public pages and the course map (owner's OK for the
   migration), `npm run validate`, `npm test`, browser check.
3. D1 answer-booklet mapping; the 11 non-D1 papers listed in `coverage.json`.
