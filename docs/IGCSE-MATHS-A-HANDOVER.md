# International GCSE Mathematics A 4MA1 question bank: handover

Notes for the Pearson Edexcel International GCSE Mathematics A import (`EDX_IGCSE_MATH_4MA1`,
slug `edxigmaths`). The pipeline is the GCSE Mathematics 1MA1 one (`docs/GCSE-MATHS-HANDOVER.md`,
`docs/PART-DISPLAY.md`) with 4MA1 tools in `tools/igcsemaths/`.

## Status (8 December 2026)

**Built and staged, not live.** 106 of the 114 public booklets: 2,633 source questions,
4,593 scored units, 10,600 marks. Every booklet's units add up to its printed 100 marks.
Nothing is in `data/packs/index.json` or `data/subjects.json`: the international level
label and grade display wait for William's approval of the mock-ups (brief of 8 Dec 2026).
Tags and difficulty are **model-reviewed** (`reviewer_type: model`), not teacher-reviewed.

| Group | Booklets | Source questions | Scored units | Marks |
| --- | ---: | ---: | ---: | ---: |
| Foundation (1F, 2F) | 30 | 764 | 1,535 | 3,000 |
| Foundation variant R (1FR, 2FR) | 22 | 561 | 1,133 | 2,200 |
| Higher (1H, 2H) | 32 | 771 | 1,142 | 3,200 |
| Higher variant R (1HR, 2HR) | 22 | 537 | 783 | 2,200 |

Difficulty: 2,083 easy, 2,022 medium, 488 hard. Exact figures: `data/imports/edxigmaths/coverage.json`.

Trial activation (fragments applied, then reverted): `npm run validate` 0 errors and no new
warnings; `npm test` 1,361 pass, 2 fail, both activation steps rather than bank faults:
`tests/public-pages.test.mjs` (regenerate `papers/index.html`, `subjects/index.html`) and
`tests/school-courses.test.mjs` (course-map migration for the new subject ids, which needs the
owner's OK before it is applied to the live database).

## Format

Two papers per tier (1F/2F, 1H/2H), each 100 marks, 2 hours, calculator allowed. Variant R
papers (1FR, 1HR, 2FR, 2HR) are separate sittings with their own mark schemes; they keep their
own paper ids (`EDX_4MA1_2024_JUNE_1HR`) and are labelled "variant R". Tiers are never merged.

## Specification

`data/specs/EDX_IGCSE_MATH_4MA1.json`, built by `tools/igcsemaths/build_spec.py` from the
Issue 2 (November 2017) specification (SHA256 prefix `d58830e570d58aec`; any other file is refused).

- 39 topic points `EDX_IGCSE_MATH_1_1` ... `_6_3` under six sections, each with its
  `foundation_statements` and `higher_statements` (the spec's own A, B, C ... lines).
- The spec's Higher column lists only what Higher adds; Higher also assesses the Foundation
  statements. Tagging payloads for Higher papers therefore show both, marked (F) and (H).
- Higher only (`tier: "Higher"`): 2.5 Proportion, 3.2 Function notation, 3.4 Calculus,
  5.1 Vectors. `tools/igcsemaths/build.py` refuses them on a Foundation unit.

## Sources

`tools/boards/edexcel/intl_inventory.py` reads Pearson's public listing endpoint (no secure or
signed-in paths, no mirror sites) into `data/imports/edxigmaths/inventory.json`:
114 public, 12 not public, 6 incomplete (a question paper or scheme missing).
`tools/igcsemaths/inventory.py --cache DIR` downloads each public booklet and records the
SHA-256 of both PDFs in `data/imports/edxigmaths/papers.json`.

Not built (8 public booklets, all need an OCR layout pass first; recorded in `coverage.json`):
January 2019 1F, 1FR, 1HR, 2F, 2H, 2HR (some image-only pages) and June 2019 2F, 2FR
(scanned, no text layer).

## Pipeline

    python3 tools/igcsemaths/extract.py SOURCES --output R/candidates     # 1MA1 extractor + 4MA1 repairs
    python3 tools/igcsemaths/payloads.py R                                # tagging payloads
    # Sonnet subagents write R/review-src/<PAPER>.txt following data/imports/edxigmaths/TAGGER.md
    python3 tools/igcsemaths/lead_fixes.py R                              # lead-check rules (re-runnable)
    python3 tools/igcsemaths/reviews.py R                                 # compile sheets to R/reviews
    python3 tools/igcsemaths/build.py data/imports/edxigmaths/papers.json --sources SOURCES \
        --candidates R/candidates --reviews R/reviews --only PAPER ...
    python3 tools/igcsemaths/package.py --only PAPER ...
    python3 tools/parts/refine.py --subject edxigmaths --sources BY_SHA --paper PAPER   # one paper per run
    python3 tools/parts/lead-ins.py edxigmaths --paper PAPER ...
    python3 tools/assets/compact.py --slug edxigmaths --paper PAPER ...
    python3 tools/igcsemaths/joint_schemes.py edxigmaths R/candidates
    python3 tools/igcsemaths/coverage.py

`BY_SHA` holds each source PDF as `<sha256>.pdf` (refine.py looks sources up by checksum).
The compiled reviews and the review sheets are kept in `data/imports/edxigmaths/reviews/` and
`review-sheets/`.

### 4MA1-specific repairs

- `extract.py`: some 2019 papers set part labels in a font with no ToUnicode map, so "(c)" reads
  as `(cid:11)(cid:70)(cid:12)`; only such label tokens are decoded (glyph id = code − 29).
  2025 June 1HR prints its Q23 total line without a readable "(".
- `schemes.py`: header row may be an image (start at the first "1" with a mark code), several
  tables per page, "2*" and "11(a)" question cells, digits split into words, and 2023 June 2HR's
  "24" whose "2" is missing from the text layer.
- `build.py`: part crops start above raised fraction numerators, a part ends at its tariff, text
  between a tariff and the next label is the next part's lead-in, and the first question's stem
  drops "Answer ALL ... questions" and the last drops "TOTAL FOR PAPER IS 100 MARKS".
- `tools/parts/refine.py` (flag `RAISE_GLYPHS`, 4MA1 and IAL only): glyph-aware label tops,
  lead-ins that are a bare relation ("−4 ≤ 2y < 6") count, and pre-2022 schemes' bare part
  labels ("2  a", "ii") are read as "(a)", "(ii)".
- `joint_schemes.py`: where one printed mark covers (a)(i) and (a)(ii), refine.py would match only
  (ii)'s scheme rows; those 36 units show the whole-question scheme instead.

Part schemes of multi-unit questions: 2,876 matched to their own rows, 8 verified, 36 joint
tariffs and 158 other units show the whole-question scheme ("including other parts").

## Tagging and the lead check

Sonnet subagents tagged every booklet from payloads holding the spec statements, in batches.
The lead checked the pilot (June 2024 1H) line by line, then two random 10% samples:

| Sample | Units | Correct | Errors found |
| --- | ---: | ---: | --- |
| Pilot 2024 June 1H | 37 | 34 | 3.3 graph transformations, completing the square (spec gap fixed) |
| Round 1 (seed 4) | 219 | 214 | algebraic index laws tagged 1.4; rounding tagged 1.1 |
| Round 2 (seed 8) | 209 | 208 | picking a square number tagged 1.1 |

Each error type was checked against the spec and fixed across all sheets by
`tools/igcsemaths/lead_fixes.py` (74 units retagged; every change reviewed by hand, with explicit
include and exclude lists where garbled extraction hides whether a base is a letter). The rules
are also in `TAGGER.md` for future batches.

## Still to do before going live

1. William approves the mock-ups (international level label, grade display).
2. Apply `data/imports/edxigmaths/` with `tools/boards/apply_fragments.py`, add empty
   `data/papers/` and `data/questions/` files for the subject, regenerate public pages and the
   course map (owner's OK for the migration), then `npm run validate` and `npm test`.
3. Browser check: `tools/browser-edxigmaths-bank.cjs` (tier filter, part crops, part schemes).
4. Optional: OCR layout pass for the 8 January/June 2019 booklets.

The brief's lessons file was not available in this session.
