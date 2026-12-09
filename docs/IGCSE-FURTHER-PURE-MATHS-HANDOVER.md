# International GCSE Further Pure Mathematics 4PM1 question bank: handover

Pearson Edexcel International GCSE Further Pure Mathematics (`EDX_IGCSE_FPM_4PM1`, slug `edxigfpm`).
Built on 9 December 2026 with the 4MA1 pipeline (`docs/IGCSE-MATHS-A-HANDOVER.md`); 4PM1 tools are in
`tools/igcsefpm/` and reuse `tools/igcsemaths/extract.py` and `joint_schemes.py`.

## Status

Live in `data/subjects.json` and `data/packs/index.json` like 4MA1 (level "GCSE", qualification label
"International GCSE"; the international display still waits on the mock-up approval).
42 of the 44 public booklets: 454 source questions, 1,096 scored units, 4,200 marks; every booklet's units
add up to its printed 100 marks. Difficulty 273 easy, 539 medium, 284 hard. Figures: `data/imports/edxigfpm/coverage.json`.

Not built: June 2019 Paper 1 (scanned, no text layer) and November 2023 Paper 1 (its mark scheme's
question numbers from Q2 on are not in the text layer). Not public: June 2026, November 2026, January 2020
Paper 1 and 1R question papers (Pearson's listing).

## Format and spec

Untiered: Paper 1 and Paper 2, 100 marks, 2 hours each, calculator and formula sheet. Variant R papers
(01R, 02R) are separate sittings with their own ids (`EDX_4PM1_2024_JUNE_01R`).
`data/specs/EDX_IGCSE_FPM_4PM1.json` (built by `tools/igcsefpm/build_spec.py SPEC_PDF`, Issue 1, January 2016,
checksum-checked): 10 topics, 43 lettered statements, leaf ids `EDX_IGCSE_FPM_<topic>_<letter>`, codes like `9B`.

## Pipeline

    python3 tools/boards/edexcel/intl_inventory.py --only 4PM1
    python3 tools/igcsefpm/inventory.py --cache SOURCES
    python3 tools/igcsemaths/extract.py SOURCES --output R/candidates
    python3 tools/igcsefpm/payloads.py R
    # Sonnet subagents write R/review-src/<PAPER>.txt following data/imports/edxigfpm/TAGGER.md
    python3 tools/igcsefpm/reviews.py R
    python3 tools/igcsefpm/build.py data/imports/edxigfpm/papers.json --sources SOURCES --candidates R/candidates --reviews R/reviews
    python3 tools/igcsefpm/package.py
    python3 tools/parts/refine.py --subject edxigfpm --sources BY_SHA --paper PAPER   # one paper per run
    python3 tools/parts/lead-ins.py edxigfpm
    python3 tools/assets/compact.py --slug edxigfpm
    python3 tools/igcsemaths/joint_schemes.py edxigfpm R/candidates
    python3 tools/igcsefpm/coverage.py
    python3 tools/boards/apply_fragments.py data/imports/edxigfpm

Review sheets and compiled reviews are kept in `data/imports/edxigfpm/review-sheets/` and `reviews/`.

`tools/igcsefpm/schemes.py` is the 4MA1 scheme indexer plus 4PM1 layouts: portrait "Question number |
Scheme | Marks" tables, a header "Questio n" split over two lines, "4a)" labels, question numbers set a
little further right, and "ALT 1" notes: when the plain pass miscounts, a strict pass only accepts a
question start on a page with a header row.

## Tagging and lead check

Three Sonnet subagents tagged 42 booklets after a one-paper pilot (June 2024 Paper 1, checked line by line).
Lead check of a 3-per-paper random sample (126 units, seed 9): 124 right; the two errors were fixed:
- January 2023 Paper 1 Q2(c) perpendicular bisector: 8B to 8B 8E.
- June 2025 Paper 2R Q11(b) area under curve: main code 9C first.

Tags are model-reviewed (`reviewer_type: model`), not teacher-reviewed.

## Checks

`npm run validate` 0 errors; `npm test` pass after the course map migration
`supabase/migrations/20261209140000_course_subjects_sync.sql` (adds the 4PM1 row; apply it to the live database).
Browser: `tools/browser-edxigfpm-bank.cjs` (needs `node tools/perf/build-data-cache.mjs` locally first).
