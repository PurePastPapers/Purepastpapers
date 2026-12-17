# Publishing ExamKI shadows as AI practice papers

The shadow questions in `data/examki/shadows/` (written by Claude, see `data/examki/README.md`)
are published as **AI practice papers**: for every official paper, three AI versions (A, B, C
from shadows S1, S2, S3), question by question, each with a full mark scheme. They are always
labelled AI-written and kept apart from official papers.

    python3 tools/examki/publish/build.py            # all papers
    python3 tools/examki/publish/build.py EDX_1MA1_2024_JUNE_2H
    python3 tools/examki/publish/build.py --check    # report problems, write nothing
    python3 tools/examki/publish/build.py --jobs=2   # worker processes (default: CPUs − 1)

Writes `data/packs/examki-ai/<PAPER>_AI.json` (papers and questions, registered in
`data/packs/index.json`) and `data/examki-assets/<PAPER>.json` (diagrams as a lossless WebP
catalogue, served like the official crops through `js/data/source-images.js`). Needs
`matplotlib`, `numpy` and `Pillow`.

| File | Job |
|---|---|
| `typeset.py` | Plain-text maths (`x²`, `√`, `∫ from a to b of`, `Σ`, `3/x`, vectors) to HTML with exam conventions: italic variables, upright functions and units, stacked fractions, integrals and sums with limits |
| `layout.py` | Question layout (parts and sub-parts, marks, totals, tables, answer lines, display maths) and the mark scheme table (Question / Scheme / Marks, notes, answer, method, examiner-report errors) |
| `figlib.py` | Exam-style drawing kit (matplotlib, STIX Times-like type, 2x resolution): geometry, graph paper, sketches, 3D solids, charts, Venn and tree diagrams. On saving, an axis number that a curve runs through moves beside its tick (`Plot._clear_numbers`) |
| `figures/` | One drawing function per question unit that needs a diagram (`@fig(unit_id)` returning `F` objects) |
| `render.py` | Puts each figure in its place in the question (placeholder lines, `after=` / `before=` anchors, or `replace=` for a line that only describes the drawing in words) |
| `build.py` | Builds the packs: shared stems for multi-part questions, part marks, previews, provenance. Prints tables that a shadow gives only in its figure spec (`spec_tables`), applies `SHADOW_FIXES` (corrections to individual shadows, each with its reason), drops written-out coefficients of 1 from question text (`1b²`, `(1i + 2j)`), drops a later part's repeat of an earlier part (`printed_rows`: "(a) … (Answer: 27 cm)" before (b)), skips shadows in `SKIP_SHADOWS` and skips units in `NO_FIGURE` from the diagram check |
| `preview.py`, `dump.py` | Check drawings: `preview.py OUT_DIR UNIT_ID --sheets` draws contact sheets; without `--sheets` it screenshots the questions as the site shows them. `dump.py UNIT_ID` prints a unit's three shadows |

The page styles are `css/exam-type.css`. Questions the generator skipped, and questions whose
diagram has not been drawn, are left out of the AI paper; its `duration_note` names them and its
time is scaled to its marks.

`tests/ai-practice-papers.test.mjs` checks every published pack: AI labels and provenance, no
official PDF links, marks adding up, every figure in its catalogue with a matching checksum, and no
raw maths markup left in the HTML.
