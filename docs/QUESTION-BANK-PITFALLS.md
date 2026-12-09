# Question-bank pitfalls: checks every import and audit must keep

The canonical list of failures already seen in PurePastPapers question banks, with the check
that catches each and the tool that owns the fix. Details live in the linked documents; this
page is the checklist. Created by the site-wide audit of 19–20 November 2026; add new
classes here rather than in a handover.

Run after any import, rebuild or asset tool: `npm test`, `npm run validate`, the subject's
`node tools/browser-<subject>-bank.cjs` against `npm start`, and a look at representative
rendered questions (scans, tables, graphs, multi-page parts, last questions).

## Identity, specification and tiers

| Failure | Check | Owner |
| --- | --- | --- |
| Wrong board, spec code or route; AS merged into A-level; Combined Science merged with separate sciences | Every question's `qualification_code`, `level`, `is_as`, `tier`, `year`, `series` equal its paper's; paper IDs embed the paper's own `spec_code` | subject `build.py`; `tests/*-bank.test.mjs` |
| Foundation question tagged to a Higher-only point (`tier: "Higher"`) | build refuses it; `tests/gcse*-bank.test.mjs` | `tools/gcse*/build.py` |
| Spec codes as numbers (`2.10` read as `2.1`) | codes are strings; `tests/spec-filtering.test.mjs` | spec builders |
| Changed IDs losing learner history | `legacy_ids` + `js/config/spec-id-migrations.js` (`tools/write_spec_migrations.py`) | spec builders |
| Model review described as teacher review | `provenance.reviewer_type` is `model` | review compilers |
| A rebuild deleting published question IDs (split parts rebuilt as one whole question), so saved tests and marks that used them no longer open: 135 IDs on 6 Dec 2026 | keep replaced records as `historical_only: true`, `include_in_custom_pool: false`, off the paper's `question_ids`; before merging, `python3 tools/parts/restore-removed-ids.py --since <date> --dry-run` lists IDs main has dropped; `tests/historical-only-records.test.mjs` | `tools/parts/restore-removed-ids.py` |

## Paper lists

| Failure | Check | Owner |
| --- | --- | --- |
| AS and A-level cards look identical: the card showed the subject's code (9PH0 on 8PH0 papers) and shortening the title at ":" removed "AS Paper 1" (Physics, Biology, Chemistry, Geography, Psychology, Sociology, CS, English Literature) | cards show the paper's own level and code (`AS 8PH0`, `A-Level 9PH0`) with a level filter; single-qualification banks show none | `js/engine/paper-identity.js`; `tests/paper-labels.test.mjs`; `tools/browser-paper-labels.cjs` |
| Official samples (`year: null`) grouped under a "null" heading | "Official samples" group, listed last | `js/ui/views/papers.js`; `tools/browser-paper-labels.cjs` |

## Part crops, contexts and dependencies

See [PART-DISPLAY.md](PART-DISPLAY.md) for the standard: own crop from the printed label,
minimum context, part-only scheme with a full-scheme fallback.

| Failure | Check | Owner |
| --- | --- | --- |
| Whole question shown for every part; giant "preceding context" | `tests/part-display.test.mjs` | `tools/parts/refine.py` |
| **GCSE contexts showing every earlier part** (answer lines, options and marks of unselected siblings, e.g. 1SC0 Q4(b) showing Q4(a)). `finalize.py` packaged the local build image whenever one existed, and `refine.py` writes under the same names, so re-finalizing after refine put the build's images back while the records kept refined regions | `tests/gcse-part-crops.test.mjs`: each crop's size equals its recorded regions; all contexts of a question share one introduction height | `tools/gcse*/finalize.py` (prefers catalogue copies of refined assets); repair: `tools/parts/recut-from-full.py` |
| Recut accepting a wrong page offset (1BI0 June 2023 1F Q2 cut ~230 px off) | a page offset is used only when tesseract reads the part's own printed label at the cut (letter-scoped, left 20% of the page) | `tools/parts/recut-from-full.py` |
| Six papers' regions map at ~1437 px per page, not 1347/1348 (CropBox/MediaBox; 1PH0 June 2024 1F, 1CH0 June 2025 1F) | page height estimated per paper from single-region crops | `recut-from-full.py`; `tests/gcse-part-crops.test.mjs` |
| Context showing an earlier scored part because the refine "scenario" rule pulled in the part above | contexts hold the introduction and lead-ins only; a region with a marks "(n)" is kept only when `context_reasons` says the wording needs it (names an earlier part, an earlier figure or table) and is otherwise listed in `context_regions_dropped`; `tools/parts/audit-part-display.py` flags any context with a printed mark | `refine.py`, `recut-from-full.py` |
| Context showing a sibling's task because refine.py's context regions are whole earlier parts and its regex reasons kept them ("earlier figure or data" with no figure used) | a context keeps another part's rows only when the wording names that part (`context_named_parts`) or uses a figure printed in it, cut at the caption (`context_figure_from_parts`); `tests/gcse-part-crops.test.mjs` checks every context against every other part's rows | `recut-from-full.py` |
| Questions whose labels OCR cannot prove (95 GCSE questions: scans, labels inside tables, numbered items "(a)(ii) 2") | reviewed row ranges of `Qnn_full.webp`, `provenance.own_rows_from_full`, `context_reviewed` (model review, not teacher review) | `tools/parts/manual-contexts.py` |
| Maths lead-in printed before the first label, or a fraction's numerator above the label, cut off | lead-in bridge from the marks row; numerator lift ≤ 12 px | `manual-contexts.py` review; `audit-part-display.py` |
| Part crop starting in the previous part's answer space; text printed between parts lost | own crop starts at the label; `context_bridge_text` / `lead_in_image_url` | `refine.py`, `tools/parts/lead-ins.py` |
| Context capturing answer lines, option grids, tables, figure labels or page hatching | inspect flagged contexts | `refine.py` |
| A part that needs an earlier part offered on its own (dependencies barely recorded outside GCSE and A-level Maths: A-level Biology 1, Chemistry 3, CS 0). Owner rule: such parts are ONE linked question, marks added together, every part's topic required under "Only these points", offered from any part's topic with crossover questions on (`js/engine/linked-parts.js`) | `tools/parts/link-dependencies.py` reads each part's printed wording: a named earlier part ("your answer to (b)(i)", "in part (a)", AQA "01.2"), "the value you calculated", or an earlier "Show that ... <value>" command in the same lettered part or just before, unless the part prints the value itself. 193 links on 2026-11-20; sample checks: named links all right, "Show that" links about two in three right (the rest join two parts that could stand alone) | `link-dependencies.py`; provenance `dependency_detected` |
| Pearson GCSE History crops (1HI0): left-margin 'DO NOT WRITE IN THIS AREA' watermark and the printed page border inside crops; rows hidden behind private-use glyphs ('Turn over' with arrow symbols) left a stray footer row that stretched a crop to the page bottom; an unclosed answer table ending at its last prompt; a page-top rubric ('Answer EITHER Question 1(c)(i) OR 1(c)(ii)', the SPaG note for 3(d)) appended to the previous part | strip private-use glyphs before matching footers; ignore words outside x 45 to width-75; crop from x 66; rubric rows close the open part; tables extend 85 pt; look at every part kind once per layout year (2018, 2019, 2023, 2025) | `tools/gcsehistory/extract.py` |
| Specimen-paper crops running into the next part's label (OCR H046/H446 paper 2, H432 samples) | `tools/parts/trim-next-part.py --dry-run --slug ...` | `trim-next-part.py` |
| Context ending with another part's task in questions the recut cannot position | `tools/parts/trim-context-siblings.py --dry-run`: only cuts pixel-matched rows that hold that part's marks (shared figures stay) | `trim-context-siblings.py` |
| Regex dependency linking independent parts ("You may draw a diagram to help with your answer") | read each new `depends_on_question_ids` against its crop | `tools/parts/drop-false-dependencies.py` |
| Empty introduction crops shown as blank boxes | `compact.py` removes inkless stems | `tools/assets/compact.py` |
| Wrong geometry: CropBox vs MediaBox | Physics and GCSE render the CropBox, Maths and Biology the MediaBox | renderers, `refine.py` |
| Scanned pages positioned without text | tesseract word boxes, `provenance.part_display_positioning` | `refine.py`, `ocr-overrides/` |

## Last questions and mark schemes

| Failure | Check | Owner |
| --- | --- | --- |
| Last question running past "TOTAL FOR PAPER" into equation lists, formulae sheets, periodic tables or insert covers. The candidate filter needed a 3-page span, so a 1-page last part followed by AS Physics' 2-page "List of data, formulae and relationships" was never checked | `trim-booklet-pages.py --dry-run`, then look at every proposed cut; record wrong ones in `KEEP` | `tools/parts/trim-booklet-pages.py` |
| Whole-question scheme ending with the next question's header or first row (1PH0 Nov 2021 1H Q9 showed Q10(a)(i)) | `trim-scheme-tails.py --dry-run` (finds "Total for Question" lines) | `tools/parts/trim-scheme-tails.py` |
| Scheme split between questions one region late: a scheme opening with the previous question's rows while that question's scheme stops short (1SC0 Nov 2021 1CH Q1/Q2), or ending with a region that is all the next question (1PH0 June 2022 2H Q9, total printed "Total 11 marks") | read the question-number column of every whole-question scheme for a reference `N(x)` that is not its own (the 2026-11-20 scan read all 1,152 GCSE science whole-question schemes; strict pattern only, since `l`→`1` substitution floods it with false hits); fix whole regions | `tools/parts/fix-scheme-regions.py`; `tests/gcse-part-crops.test.mjs` |
| Part scheme clipped at a page boundary; rows of the other tier on shared F/H schemes | `part_scheme_check` is `verified`/`reference_matched`/`includes_sibling_rows`; GCSE `schemes.py` keeps only the scheme's own-tier reference | `refine.py`, `tools/gcse*/schemes.py` |
| Pearson exam-materials folder case: `Exam-materials` and `exam-materials` both exist and a file lives in only one (the other returns a 302 that looks like a missing file) | discovery probes both cases and both name styles; record absence only after both | `tools/gcsehistory/discover.py` |
| **GCSE Geography figures missing or cover pages in crops**: a part whose photographs sit under its last text row (a caption such as "Figure 12 - hot desert") was cut at the caption; a vector chart cited by a later part was only its 37 px heading; Paper 3 question 1 printed on the cover page pulled the instructions into its crop; OS map key pages printed sideways; "-CR" figures looked complete because the removed notice sat outside the heading band; question 2.10 printed as "0 2 . 10" read as question 2 | `finalize` image check (no crop under 40 px tall or blank), look at every flagged and every Paper 3 first part; a unit citing a removed figure through a later part must be excluded (this cost 6 further units) | `tools/gcsegeog/extract.py` (graphic extension on multi-page parts, heading-only bands run to the next label, cover rows dropped), `figures.py`, `resolve.py` |
| Withdrawn, copyright-removed or erratum content shown as complete | record it in the subject's coverage and handover; never redraw removed material | subject pipelines |

## Examiner reports

See [EXAMINER-REPORTS.md](EXAMINER-REPORTS.md). Report text is split per question at run time.

| Failure | Check | Owner |
| --- | --- | --- |
| A button that opens nothing: report listed for a paper but not split | the button shows only for papers in `data/reports/index.json`; `tests/examiner-report.test.mjs` checks every file is indexed and well formed | `tools/reports/extract.py` |
| Comments attached to the wrong part, or cover text, running headers and "Grade boundaries" kept | `extract.py --show`, then read three papers per subject against the PDF; `--self-test` | `tools/reports/extract.py` |
| Report crops pushing the Pages artifact over 1 GB | reports are stored as text, not images | `docs/SITE-SIZE.md` |

## Images, size and deployment

| Failure | Check | Owner |
| --- | --- | --- |
| Questions blank on the live site: Pages artifact over 1 GB | `tests/site-size.test.mjs`; deploy log has no "exceeds the allowed size" warning | [SITE-SIZE.md](SITE-SIZE.md) |
| **Text washed out to light grey** (darkest level 160–175): `compact.py` used median-cut `quantize()`, which averaged black text with light graph grids | `compact.py` now uses a 1-D k-means that keeps a near-black level; `tests/gcse-part-crops.test.mjs` and the audit scan for crops whose darkest grey is ≥ 80 | `tools/assets/compact.py`; repair: `tools/assets/restore-tones.py` (from Git history) |
| Lazy-loaded catalogue images staying blank | catalogue images are not lazy | `js/data/source-images.js` |
| Stale client catalogue after a deploy | one refetch with `cache: 'reload'` when an asset is missing | `js/data/source-images.js` |
| Build skipped because `build_signature` did not change | bump the signature when build or scheme logic changes | subject `build.py` |
| Browser check unreliable after a control moves | update the `tools/browser-*.cjs` selector in the same change | browser checks |
| Overflow checks failing right after `setViewportSize`: `js/ui/question-fit.js` re-places the answer box after a resize, so the old side-by-side width lasts a moment | wait for `scrollWidth <= width` (up to 2 s) before asserting | `tools/browser-*.cjs` |
| Test session scrolling sideways at every width: the runner bar's full-bleed backdrop (`.runner__top::before`, `inset: 0 -100vw`) | `.view--runner { overflow-x: clip }` (not `hidden`, which would stop the bar sticking); `tools/browser-part-context.cjs` checks the session at 390 and 1280 | `css/pages.css` |
