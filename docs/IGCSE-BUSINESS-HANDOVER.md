# International GCSE Business 4BS1 question bank: handover

Notes for the Pearson Edexcel International GCSE Business import (`EDX_IGCSE_BUS_4BS1`, slug
`edxigbus`). Tools are in `tools/igcsebus/`; extraction reuses the 4MA1 wrapper
(`tools/igcsemaths/extract.py`, itself on `tools/gcsemaths/extract.py`).

## Status (8 December 2026)

**Built and staged, not live.** All 33 public booklets (June 2019 to November 2025): 132 source
questions, 858 scored units, 2,640 marks. Every booklet's units add up to its printed 80 marks.
Nothing is in `data/packs/index.json` or `data/subjects.json`: the international level label
waits for William's approval of the mock-ups (brief of 8 Dec 2026). Tags and difficulty are
**model-reviewed** (`reviewer_type: model`), not teacher-reviewed.

| Group | Booklets | Source questions | Scored units | Marks |
| --- | ---: | ---: | ---: | ---: |
| Paper 1 (Investigating small businesses) | 11 | 44 | 286 | 880 |
| Paper 1 variant R | 6 | 24 | 156 | 480 |
| Paper 2 (Investigating large businesses) | 11 | 44 | 286 | 880 |
| Paper 2 variant R | 5 | 20 | 130 | 400 |

Difficulty: 448 easy, 212 medium, 198 hard. Every unit has its own part mark scheme
(`scheme_scope: part`). Not public (listed by Pearson but gated, or incomplete): June 2019 02R
and all six 2026 papers. Exact figures: `data/imports/edxigbus/coverage.json`.

Trial activation (fragment applied, then reverted): `npm run validate` 0 errors, 800 warnings
(unchanged, none for 4BS1); `npm test` 1,373 pass, 2 fail, both activation steps rather than bank
faults, as for 4MA1: `tests/public-pages.test.mjs` (regenerate `papers/index.html`,
`subjects/index.html`) and `tests/school-courses.test.mjs` (course-map migration for the new
subject id, which needs the owner's OK before it is applied to the live database).

## Format

Both papers: 80 marks, 1 hour 30 minutes, calculator allowed, untiered (specification Issue 2,
Assessment information). Each paper has four case-study questions of 20 marks: short items
(multiple choice, define, state, calculate), 3-mark "explain", 6-mark "analyse", 9-mark
"justify which option" and a 12-mark "evaluate". Variant R papers are separate sittings with
their own schemes and keep their own component code (01R, 02R).

## Specification

`tools/igcsebus/build_spec.py` builds `data/specs/EDX_IGCSE_BUS_4BS1.json` from Issue 2 (February
2026, SHA256 prefix `fe492c90db0c52a3`; other files are refused). Tree: the five content
sections, topics x.y, and 59 tagging leaves x.y.z with the specification's own statement and
bullets (sub-bullets joined with commas). The content tables end on page 23; page 22 is a
continuation page with bullets only, which is why the builder reads up to the last page that
repeats the "Subject content" table header.

Two further leaves come from **Appendix 3: Quantitative skills** (page 33): `Q.1` Calculation and
`Q.2` Interpretation. Pearson states these skills are 10% of the marks; a percentage change,
an average or a discount has no content point of its own, and the taggers had been forcing such
items onto weak homes (for example "70% of 43,000 employees" on 2.5.3 functional areas).

## Sources

`tools/igcsebus/inventory.py` turns the Pearson listing (`data/imports/edxigbus/inventory.json`,
from `tools/boards/edexcel/intl_inventory.py`, spec code `igcse-business-2017`) into
`papers.json` and downloads the question paper and mark scheme per booklet. Every listed URL
spelling is tried and only a complete PDF (header and `%%EOF`) is accepted. The public
qualification page is `.../edexcel-international-gcses/business-2017.html`.

## Pipeline

```sh
R=/path/to/research   # candidates/, payloads/, review-src/, reviews/
S=/path/to/sources    # <PAPER>__question_paper.pdf, <PAPER>__mark_scheme.pdf
python3 tools/igcsebus/build_spec.py SPEC.pdf
python3 tools/igcsebus/inventory.py --cache $S
python3 tools/igcsemaths/extract.py $S --output $R/candidates --workers 4
python3 tools/igcsebus/payloads.py $R
#   tag: one review sheet per paper (data/imports/edxigbus/TAGGER.md), then
python3 tools/igcsebus/lead_fixes.py $R
python3 tools/igcsebus/reviews.py $R
python3 tools/igcsebus/build.py data/imports/edxigbus/papers.json --sources $S --candidates $R/candidates --reviews $R/reviews
python3 tools/igcsebus/package.py
python3 tools/assets/compact.py --slug edxigbus
python3 tools/igcsebus/coverage.py
```

The compiled review sheets are kept in `data/imports/edxigbus/review-sheets/` and
`data/imports/edxigbus/reviews/`.

### 4BS1-specific handling

- **Mark schemes** (`schemes.py`). Each printed part has its own boxed table headed "Q. No." (or
  "Question" over "Number", 2019 to 2025). The part reference ("1 (a) (iv)") sits below the
  header at x < 120pt. A part's scheme runs from its header to the next header, so a levels grid
  on the following pages stays with its part. Handled: the 2021 June 01 "Summary of changes"
  table (same header, skipped); a header orphaned at the foot of a page with its reference on
  the next (2021 November 02); a roman numeral wrapped under its letter (2024 June 02 and 02R);
  Pearson's back page; page numbers and the running footer ("4BS1 02 November 2021"). All 858
  printed parts map to their own box.
- **Question crops** (`build.py`). A part ends at its tariff, or after the multiple-choice
  "Select one answer" and options A to D, which 4BS1 prints after the tariff. Options are
  told apart from body text by their indent (x >= 106pt; "A factory took 20 hours..." is body
  text at x = 61). Text printed directly above a label (a figure, a case extract, the two
  options of a "justify" question) is that part's lead-in and is in its crop; the scan stops at
  an answer line, option or tariff, so an answer label such as "smartphones per hour" is not
  taken. The last part also ends at its tariff (no page of answer lines). Rows use upright words
  only: the rotated "DO NOT WRITE IN THIS AREA" margin text otherwise joins table rows.
- **Context.** A unit's context image is the question's introduction plus the earlier parts'
  lead-ins: the case material a student has read by that point, without the earlier questions.
- **Extraction.** Some booklets kern a label apart ("(f" then ")"); the extract wrapper joins it.

## Tagging and the lead check

Four Sonnet subagents tagged eight papers each from `TAGGER.md` after a pilot (2025 November
Paper 2) that the lead checked in full: 26/26. Lead check of a random 10% of the other 832
units (86, seed 4051): 85/86 content tags correct. The one fault, a primary tag placed as a
prerequisite (2021 November 01 3(e), crowdfunding against retained profit: 3.1.2 is assessed),
is fixed in `lead_fixes.py`. "Define the term inventory" (2022 June 01 3(a)) is on 2.5.3
(production: stock control); 3.4.2 would also fit; left as is.

`lead_fixes.py` also tags every calculation unit with `Q.1`: the part's wording says
"Calculate", or a multiple-choice item asks for a quantity and all four options are numbers.
`Q.1` is the main tag unless the first point itself names the calculation (3.5.1 ratios and
margins, 3.3.1 revenue/costs/profit, 3.3.2 break-even, 3.2.2 cash flow, 1.5.3 exchange rates,
5.2.1 productivity) and the wording is not a percentage change, discount or growth projection.
150 units (248 marks, 9.4% of the bank) carry `Q.1`, close to Pearson's stated 10%. The sample
found two numeric multiple-choice items the first detector missed (the last option ran into
the next part's lead-in); the detector was fixed and re-run.

## Still to do before going live

1. William approves the mock-ups (international level label).
2. Apply `data/imports/edxigbus/` with `tools/boards/apply_fragments.py`, create empty
   `data/papers/EDX_IGCSE_BUS_4BS1.json` and `data/questions/EDX_IGCSE_BUS_4BS1.json`, regenerate
   the public pages and write the course-map migration (owner approval before it is applied).
3. Browser check of the practice page and a few units.
4. Add the 2026 papers when Pearson makes them public.
