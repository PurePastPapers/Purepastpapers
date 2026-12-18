# OCR Cambridge Technicals Level 3: Applied Business and Sport question banks

Both subjects use OCR's Cambridge Technicals Level 3 (2016 suite). OCR has no Cambridge
Advanced National for Business or Sport, and the school's 2025/26 prospectus lists the
Cambridge Technical Extended Certificate for both. The existing subject IDs
(`OCR_L3_BUS_CTEC`, `OCR_L3_SPORT_CTEC`) and enrolments are kept. The old demo papers were
removed (as for IT), so only real OCR papers are shown.

## Coverage on 29 November 2026

| Subject | Units (exam) | Series | Papers | Scored parts | Marks |
| --- | --- | --- | ---: | ---: | ---: |
| Applied Business | 1 The business environment (90, 2 h), 2 Working in business (60, 1 h 30) | Jan 2021, Jan and Jun 2022-2025 | 18 | 427 | 1350 of 1350 |
| Sport | 1 Body systems and the effects of physical activity (70, 1 h 30), 3 Sports organisation and development (60, 1 h) | Jan 2021, Jan and Jun 2022-2025 | 18 | 400 | 1170 of 1170 |

- Every paper reconciles to its printed total: one scored unit per printed tariff; a part
  printed with two tariffs on one part is merged into one unit (the extractor supports it).
- Not public: June 2021 (no series), anything before January 2021, Sport Unit 3 January 2021
  examiners' report. Login-only routes (Teach Cambridge) were not used.
- OCR's public June 2025 Unit 1 insert link serves the June 2024 research brief, so no brief
  is attached to June 2025 Section B (noted on the paper as `source_note`).
- Business Unit 1 Section B (Q21-25, 45 parts across 9 papers) is held out of Practice and
  the paper question lists (William, 18 December 2026): it is written around each year's
  pre-release research brief, which changes every year. `build.py` sets
  `context.required_stimulus_unavailable` (`PRE_RELEASE_HELD`) on those parts, which shows the
  disclaimer in Practice and on the paper page; full Unit 1 sittings fall back to the PDF.
  Delete that line in `build.py` and the field in the packs to bring Section B back.
- Business Unit 3 Business decisions (optional exam) is not imported: William confirmed on
  29 November 2026 that the school sits Units 1 and 2 only. The pipeline still supports it
  (case-study pages as figures, the January 2025 copyright exclusion in `build.py`): add
  `('U3', 'business-decisions', 'Business decisions', 3)` back to `inventory.py` and the U3
  outcomes back to `build_spec.py`.

## Context shown with each part (unscored)

- Question stem and part lead-in as printed; question-level "Refer to Text N" pointers are
  dropped because the passage itself is attached.
- Business Unit 1: Section B instructions + the pre-release research brief (insert page 2) on
  every Section B part; the Section C business scenario on every Section C part. Organisation
  charts printed sideways (June 2022 page 13, January 2025 page 16) are turned upright and
  attached to the question that uses them.
- Business Unit 2: the "Text N" passage on every part of question N.
- Answer furniture is never context: tick instructions, draft boxes ("You may use this box"),
  "Name of business" lines, numbered answer lines.

## Rebuild

Sources are downloaded from OCR's public assessment pages by checksum into a private
research directory (not committed). `data/imports/ctec/inventory.json` pins every URL and
SHA-256.

```sh
python3 tools/ctec/inventory.py RESEARCH/series.json RESEARCH/sources
python3 tools/ctec/extract.py data/imports/ctec/inventory.json --sources RESEARCH/sources --output RESEARCH/candidates
python3 tools/ctec/tags.py RESEARCH            # draft tags + tools/ctec/tag-overrides.json corrections
python3 tools/ctec/build.py --research RESEARCH
python3 tools/ctec/finalize.py --research RESEARCH --activate
python3 tools/assets/compact.py --slug ctecbus
python3 tools/assets/compact.py --slug ctecsport
node tools/public/build.mjs
node --test tests/ctec-bank.test.mjs tests/site-size.test.mjs && npm run validate && npm test
```

`tools/ctec/build_spec.py` writes the two spec trees (official learning outcomes as leaves)
and appends old-ID aliases to `js/config/spec-id-migrations.js` by text insertion. Do not run
`tools/write_spec_migrations.py`: it drops hand-maintained aliases.

## Known limits

- Tags are model-reviewed (`reviewer_type: model`) against the unit learning outcomes:
  keyword scoring of the question and its mark-scheme rows, then hand corrections in `tools/ctec/tag-overrides.json`
  after review of every low-confidence tag and a random sample.
- Mark schemes are the unit's own rows. Sport June 2023 Unit 3 2(c)(i) and (ii) share one
  row and are labelled `parent_part`. Sport June 2024 Unit 1 Q21 prints full-width level rows
  with no ruled table; its scheme runs from the "21*" row to the end of the scheme.
- Sport answer prerequisites are linked for January 2021 and January 2022 Unit 1
  Q20(b), and June 2024 Unit 3 Q1(d)(ii). They keep their question IDs and marks.
  January 2022 Q20(a) retains the printed energy continuum; June 2023 Unit 1 Q12(b)
  gets the list printed in Q12(a) as unscored context without requiring its answer.
- Grades use the site's indicative Level 3 bands (no official boundaries are attached).
