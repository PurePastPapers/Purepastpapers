# International GCSE English question banks: handover

Pearson Edexcel International GCSE English Language A (`EDX_IGCSE_ENGLANG_4EA1`, slug
`edxigenglang`), English Literature (`EDX_IGCSE_ENGLIT_4ET1`, `edxigenglit`) and their modular
versions (`EDX_IGCSE_ENGLANG_4XEA1`, `edxigenglangmod`; `EDX_IGCSE_ENGLIT_4XET1`,
`edxigenglitmod`). Tools are in `tools/igcseeng/`; extraction reuses `tools/igcsemaths/extract.py`.

## Status (9 December 2026)

Live on the owner's instruction (9 December 2026), each subject added in its own commit.

| Subject | Papers built | Questions |
| --- | ---: | ---: |
| 4EA1 English Language A | 50 of 52 | 272 |
| 4ET1 English Literature | 54 of 54 | 933 |
| 4XEA1 English Language A (Modular) | 11 of 11 | 62 |
| 4XET1 English Literature (Modular) | 10 of 10 | 175 |

Not built: January 2019 4EA1 Paper 1 and 1R are image-only scans (no text layer; need OCR).
Every built paper reconciles to its printed total: compulsory questions plus one option per
choice group (`choice_groups`). `npm run validate` 0 errors and no new warnings; `npm test`
1,387 pass, 0 fail.

## Specifications

`tools/igcseeng/build_spec.py` builds all four from the recorded PDFs (4EA1 Issue 7, 4ET1 Issue 3,
4XEA1 and 4XET1 Issue 2; SHA-256 prefixes in the tool) and refuses a revision whose anthology or
set-text list does not match. Language: reading skills R.1 to R.3, the ten Anthology Part 1
texts N.1 to N.10, transactional writing W.1, the Paper 2 essay E.1, the ten Part 2 texts T.1 to
T.10, imaginative writing W.2. Literature: unseen poetry U.1, the sixteen Part 3 poems P.1 to
P.16, modern prose M.1 to M.7, modern drama D.1 to D.5, literary heritage H.1 to H.6. Klara and
the Sun and Western Lane (first assessed 2026) have no public papers yet.

## Papers

`tools/igcseeng/inventory.py` takes marks and duration from each paper's own print. The 2021
and 2022 Literature Paper 1 sittings were adapted (60 marks, 1 hour 20 minutes, no anthology
section). The public PDFs are composites (question booklet, answer booklet, source or poems
booklet, in varying order), so every context is found by content, not page number.

## Build (`build.py`)

One unit per printed question. Tags are rule-based from the printed paper, not a model: the
question number and section, the anthology texts named in it, and the set-text heading printed
above it ("Of Mice and Men, John Steinbeck"); contents-page lines (ending in a page number) are
ignored. Context images: the Source Booklet's Text One and/or Text Two (Language Paper 1), the
text printed in Section A before Question 1 (Language Paper 2, Literature unseen poem), and the
named poems from the poems booklet (Literature anthology questions). The image-prompt writing
task keeps its two images. Mark schemes (`schemes.py`): the question's indicative content plus
its level grid; named grids ("Questions 6 and 7") go to those questions, an unnamed grid to its
section, and point-marked items (Language Questions 1 to 3) get none. All 1,352 levels-marked
questions were checked to carry their grid.

Lead check: a random 10% (144 of 1,442 units, seed 9182), 144/144 tagged to the right text or
skill. Literature subjects have set-text choosers in `js/config/set-texts.config.js`.

```sh
python3 tools/igcseeng/build_spec.py SPEC_DIR
python3 tools/igcseeng/inventory.py --cache SOURCES
python3 tools/igcsemaths/extract.py SOURCES/<slug> --output CANDIDATES
python3 tools/igcseeng/build.py 4ET1 --sources SOURCES --candidates CANDIDATES
python3 tools/igcseeng/package.py && python3 tools/assets/compact.py --slug edxigenglit
```
