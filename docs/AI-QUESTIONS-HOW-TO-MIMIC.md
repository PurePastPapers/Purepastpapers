# How the site's AI questions are made and shown (and how to make more)

Written 17 Dec 2026 from the code on `main` (commit 941699f1). Read this before making new
AI-written questions or diagrams in the same style. The code wins if it disagrees with this note.

## In one paragraph

Every AI question on the live site is an **ExamKI shadow**: Claude rewrites one real past-paper
question with new numbers, context and names, keeping the same method, command word, marks and
spec points. Shadows are stored as plain JSON (`data/examki/shadows/<PAPER>.json`, not served).
A publish step (`tools/examki/publish/`) turns each shadow into exam-styled HTML and a Pearson-style
mark scheme, draws every diagram and graph by hand-written **matplotlib** code into greyscale WebP,
and writes three AI versions (A, B, C from shadows S1, S2, S3) of each official paper into
`data/packs/examki-ai/`. On the site they live under **AI practice papers** (`/ai-papers`) and in
Practice only when the pupil picks the "AI questions" or "Both" source, always labelled AI-written.

Today: Edexcel GCSE Maths 1MA1 Higher and A-level Maths 9MA0 only, 42 papers, 3,182 shadows,
639 figures in the shadow data.

## The pipeline, start to finish

| Step | Where | What it does |
|---|---|---|
| 1. Rules | `tools/examki/shadows/notes/examki-shadow-question-brief.md`, `notes/lessons.md`, `approved-examples/` (19 pilots William approved 12 Dec 2026) | What a good shadow is. Read all three first. |
| 2. Write + compute | `tools/examki/shadows/gen/edx_<spec>_<year>_<series>_<paper>.py`, helpers `common.py`, `common1821.py` | One generator per paper. Every answer and mark-scheme step is computed in Python (sympy, fractions, scipy). |
| 3. Build shadow JSON | `cd tools/examki/shadows/gen && python3 build.py <module> <pack>/<PAPER>` | Writes `data/examki/shadows/<PAPER>.json`. Keeps earlier blind-check results for unchanged shadows. |
| 4. Blind check | `blindprep.py` → separate model solves and marks with no answer → `merge_blind.py` | Scores go in each shadow's `verification` block. |
| 5. Draw figures | `tools/examki/publish/figures/bNN.py` using `figlib.py` | One `@fig(unit_id)` function per question unit that has a diagram. |
| 6. Typeset + publish | `python3 tools/examki/publish/build.py [PAPER] [--check]` | Writes `data/packs/examki-ai/<PAPER>_AI.json` and `data/examki-assets/<PAPER>.json`; registers in `data/packs/index.json`. |
| 7. Look at it | `python3 tools/examki/publish/preview.py OUT UNIT --sheets` (contact sheets) or without `--sheets` (screenshots as the site shows them, via `shoot.cjs` + Playwright) | Check every figure by eye. |
| 8. Test | `npm test` (includes `tests/ai-practice-papers.test.mjs`, `tests/site-size.test.mjs`) | AI labels, provenance, no official PDF links, marks add up, figure checksums, no raw maths markup. |

Publish needs `matplotlib`, `numpy`, `Pillow` (not installed by default: `pip install matplotlib pillow numpy`).
Generators need `sympy` and `scipy`.

## 1. The shadow record (what you write)

One file per paper, a list with one entry per original question unit. Real example
(`EDX_1MA1_2024_JUNE_2H.json`, Q1):

```json
{
  "original_question_id": "EDX_1MA1_2024_JUNE_2H_Q01_U01",
  "subject_id": "EDX_GCSE_MATH_1MA1", "board": "Edexcel", "level": "GCSE", "tier": "Higher",
  "calculator": true, "marks": 2, "difficulty": "easy",
  "primary_spec_points": ["EDX_GCSE_MATH_G20"], "crossover_spec_points": [],
  "question_type": "geometry (Pythagoras, shorter side)",
  "method_summary": "Subtract squares, square root.",
  "original_answer": "16.2", "number_profile": {"answer": "3 s.f."},
  "status": "ok",
  "shadows": [{
    "shadow_id": "EDX_1MA1_2024_JUNE_2H_Q01_U01_S1", "variation": "new lengths", "marks": 2,
    "question_text": "[Diagram: right-angled triangle ABC, right angle at B; AC = 23 cm, AB = 11 cm]\n\nABC is a right-angled triangle.\n\nWork out the length of CB.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 1 is 2 marks)",
    "figures": [{"type": "triangle", "right_angle": "B", "AC": 23, "AB": 11}],
    "answer": "20.2 cm",
    "mark_scheme": [
      {"mark": "M1", "criterion": "for a correct first step to find BC, eg 23² = 11² + BC² or ...", "accept": []},
      {"mark": "A1", "criterion": "for answer in the range 20.1 to 20.2", "accept": ["ISW incorrect rounding if answer given in range"]}
    ],
    "method_steps": ["BC² = 23² − 11² = 408", "BC = 20.1990", "20.2 cm"],
    "common_errors": ["Working as if finding the hypotenuse (adding the squares) (examiner report)", "..."],
    "verification": {"code_file": "gen/edx_1ma1_2024_june_2h.py::q01", "code_result": "20.2 cm",
      "number_profile_match": true, "blind_solve_answer": "20.2", "blind_solve_match": true,
      "blind_mark_score": "2/2", "facts_checked": [], "notes": ""}
  }]
}
```

Skipped units: `"status": "skipped"`, empty `shadows`, a `skip_reason` (1-mark recall, large data
set recall, bookwork proofs, mismatched schemes).

### How `question_text` is written (the layout parser depends on it)

Plain Unicode text, **not LaTeX** (the brief says `$...$`, but only 10 of 3,182 shadows use it and
the typesetter is built for Unicode). Conventions `layout.py` / `typeset.py` recognise:

- Powers and roots as Unicode: `x²`, `x⁻¹`, `√(2e/f)`; `^` with brackets for long powers (`e^(2x)`).
- Fractions as `a/b` or `(3x² + 12x)/(x + 2)²` (rendered stacked); integrals and sums in words:
  `∫ from 1 to e of x^4 ln x dx`, `Σ from x = 1 to 7 of ...`; vectors `(2i + 3j)`.
- Minus is `−` (U+2212), not `-`. Times is `×`.
- Parts on their own line: `(a) ...`, `(b)(i) ...`, `(ii) ...`. Marks per part on their own line: `(2)`.
- Last line: `(Total for Question 7 is 5 marks)`.
- Standard instructions on their own line are typeset in bold as on Pearson papers
  (`You must show all your working.`, `Solutions relying entirely on calculator technology are not acceptable.`).
- Tables as pipe rows (`| Time (t minutes) | 0 < t ≤ 10 | ... |`).
- A diagram is a placeholder line in square brackets, at least 12 characters:
  `[Diagram: right-angled triangle ABC, right angle at B; AC = 23 cm, AB = 11 cm]`.
  The figure replaces it. A bracketed line that carries information rather than describing a
  drawing (`[In this question i and j are ...]`, `[From part (a), MN = ...]`) is kept as text.
- Lesson 45: the stem must still describe the diagram fully in words somewhere (the blind
  checker and any text-only view cannot see the picture).

### The `figures` field

Data only, never an image (brief rule). It is **free-form**: 57 different `type` values are in use
(`geometry_diagram`, `blank_grid`, `curve_graph`, `coordinate_grid`, `graph_sketch`, `box_plot`,
`histogram`, `scatter`, `venn`, `tree`, `number_line`, `velocity-time graph`, ...). Nothing reads it
generically. The drawing function for that unit reads whatever keys it needs (for example a
histogram's `bars: [[lo, hi, fd], ...]` and `x_label`, a curve's `points`, a grid's `x_range`,
`y_range`, `shapes`), or parses numbers straight out of `question_text` with a regex. So: put the
exact numbers the drawing needs in `figures`, computed by the generator, and keep the stem and the
figure in agreement.

## 2. Diagrams and graphs (the important part)

### How a figure gets onto the page

1. A module `tools/examki/publish/figures/bNN.py` registers a function per question unit:

   ```python
   import figlib as fl
   from figures import F, fig

   @fig('EDX_9MA0_2022_JUNE_01_Q08_U01', 'EDX_9MA0_2022_JUNE_01_Q08_U02')   # unit ids, no _S1
   def speed_time(sh, k):          # sh = the shadow dict, k = 1, 2 or 3 (which shadow)
       ...
       return [F(p.save(), alt='Full description of everything drawn ...')]
   ```

   `figures/b00_example.py` is the short worked example. `@fig` refuses two drawings for one unit.
2. `F(...)` fields: `img` (from `.save()`), `alt` (screen-reader text naming every label and value),
   `na=True` prints "Diagram **NOT** accurately drawn" under it (GCSE geometry), `caption="Figure 1"`
   (A-level, when the text refers to it), `after=` / `before=` / `replace=` (text of a line to anchor
   to), `html=` (an `<table class="xq-table">` instead of an image), `scale` (e.g. 0.8 to shrink).
3. `render.py` places each figure: next placeholder line, else the anchor, else after the first line
   that mentions a diagram/graph/grid/table, else after the first line.
4. `build.py` names it `<Qnn_Unn>_S<k>_<n>.webp`, dedupes by SHA-256, and stores it base64 in
   `data/examki-assets/<PAPER>.json` (`format: lossless-webp-catalogue-v1`). The question HTML uses
   `<img data-math-image="assets/examki/<PAPER>/<name>.webp">`, loaded by `js/data/source-images.js`
   the same way as official crops.
5. A unit whose shadow has `figures` (or a placeholder) but no drawing function is **left out** of the
   AI paper ("diagram not drawn yet"), unless listed in `NO_FIGURE` in `build.py`.

### House style (all set in `figlib.py`; use it, don't restyle)

| Setting | Value | Why |
|---|---|---|
| Font | STIX (`STIXGeneral`, mathtext `stix`) | Times-like, matches Pearson print |
| Resolution | DPI 192, so 1 CSS px = 2 image px | Sharp on retina |
| Label size | `FS` 13.5 pt (about 18 CSS px, the question text size); tick numbers `FS_SMALL` 11.5 pt | |
| Ink | `INK` `#111111`, everything black/grey, saved as **greyscale** | Printed-paper look, works in dark mode (question sits on white paper) |
| Lines | `LW` 1.25 pt for curves and shapes, `LW_THIN` 0.9 pt for axes, ticks, angle arcs | |
| Graph paper | minor lines `#cfcfcf` 0.35 pt, major lines `#8f8f8f` 0.6 pt, normally 5 minor per major | Pearson 2 mm / 1 cm squares |
| Shading | `SHADE` `#d9d9d9` (sectors, Venn regions, inequalities) | |
| Dashes | `(0, (4, 3))` for hidden edges, asymptotes, construction lines | |
| Saving | cropped to the ink with 8 px pad, greyscale lossless WebP, width padded to a multiple of 10 CSS px | The page sizes each image with a fixed `.xq-wN` class (`css/exam-type.css`), because site CSS stretches question images |
| Labels | always through `fl.tex()` | Italic variables (`x`, `A`, `θ`), upright units (`8 cm`, `Time (s)`), upright function names (`sin`, `ln`), stacked `a/b` fractions, `√`, `ⁿ` superscripts |

### The two canvases

- **`fl.Geo(xmin, xmax, ymin, ymax, scale=px_per_unit)`**: equal aspect, no axes. For geometry,
  solids, sketches without axes, Venn, trees. Tools: `seg`, `poly(fill=, hatch=, dashed=)`, `path`,
  `circle`, `arc`, `sector`, `ellipse`, `dot`, `cross`, `arrow`, `text`, `label(P, 'A', away=centre)`
  (pushes a vertex label outward), `side(A, B, '8 cm')` (length label outside the shape), `angle(P, A, B, '52°')`,
  `right_angle`, `ticks` (equal sides), `parallel` (arrow marks). 3D: `Oblique` projection,
  `draw_cuboid`, `draw_cylinder`, `draw_cone`, `draw_sphere`, `draw_hemisphere`, `draw_prism`
  (hidden edges dashed and thin).
- **`fl.Plot(xmin, xmax, ymin, ymax, width_px=440, height_px=None, unit_px=None)`**: independent x and
  y scales. `unit_px=` gives an equal-scale coordinate grid sized from the ranges; otherwise give
  `width_px`/`height_px` (height defaults to 0.72 × width). Helpers `p.px_x(n)` / `p.px_y(n)` convert
  CSS pixels to data units for offsets.

### Graph recipes (copy these patterns)

**Graph paper with statistics axes** (speed-time, cumulative frequency, histograms, conversion graphs).
Axes along the left and bottom edges, titles with units in brackets, numbers at every major line:

```python
p = fl.Plot(0, 20, 0, 25, width_px=460, height_px=380)
p.grid(2, 5, 0.5, 1)                       # major x, major y, minor x, minor y
p.box_axes('Time (seconds)', 'Speed (m/s)', x_ticks=range(0, 21, 2), y_ticks=range(0, 26, 5))
p.curve(xs, ys)                            # or p.fn(f, x0, x1), p.smooth(points) (Catmull-Rom), p.line(P, Q)
return [F(p.save(), alt='A graph of speed (m/s) against time (seconds) on graph paper, ...')]
```

- y title is rotated 90° and placed left of the longest tick number automatically.
- Several batches wrap this as `_chart_axes(...)` to print titles exactly as given (see `figures/b01.py`).
- Histogram: `p.grid(...)`, then each bar `p.poly([(lo,0),(lo,fd),(hi,fd),(hi,0)], fill='white')` so
  the grid does not show through the bars; y title `Frequency density`.
- Cumulative frequency (blank for pupils to plot): grid + axes only, x up to the top class, y up to
  the total; the alt text gives both ranges and steps.
- Pick steps that a real paper would use (1, 2, 5, 10, 20, 25, 50...); `fl.nice_step(span)` helps.
  Keep every plotted value inside the axis range (lesson 46).

**Coordinate grid with axes through the origin** (transformations, straight lines, graphical
inequalities, plotting quadratics):

```python
p = fl.Plot(-8, 8, -8, 8, unit_px=24)
p.grid(1, 1, 1, 1)                          # 1 cm squares, no minor lines
p.cross_axes()                              # arrowed x and y axes, ticks, numbers, italic O at origin
p.poly(vertices)                            # shapes; p.text(centroid, 'A') to name them
```

- `cross_axes(x_step, y_step, x_label='x', y_label='y', x_every=, y_every=, arrows=True, fmt=)`.
  Numbers get a small white patch so grid lines do not run through them; negatives use a real `−`
  that hangs left of the tick, as on printed grids.
- On save, `Plot._clear_numbers()` moves any axis number a curve runs through to the clear side of
  its tick (only where grid lines are far enough apart), so do not hand-place numbers to dodge curves.

**Sketch graphs** (A-level curve sketches, "sketch the graph of", modelling graphs):

```python
p = fl.Plot(-0.06 * T, T * 1.12, -0.12 * vmax, vmax * 1.18, width_px=400, height_px=250)
p.sketch_axes(x_label='t', y_label='v')     # bare arrowed axes, no ticks, O at the origin
p.fn(v, 0, T)                               # breaks the line at asymptotes and off-frame values
p.text((T, -p.px_y(6)), 'T', va='top')      # label only the points the question names
```

- Leave a little margin past the curve so arrows clear it. Label intercepts and turning points only
  if the question gives them, with coordinates as the paper prints them (`(0, 3)`, `A`).
- Asymptotes: `p.line(..., dashed=True)`. Shaded regions: `p.shade(polygon_pts)` (fill `SHADE`) or
  `hatch=`. Points: `p.points(pts, marker='x')` for scatter crosses, `p.dot(P)` for solid dots.
- Read the curve's parameters from **this shadow's own text** (regex on `sh['question_text']`) or its
  `figures` data, never hard-code the original paper's numbers, so S1/S2/S3 each match their stem.

**Ready-made figures** (each returns the same tuple as `save()`):
`fl.venn(sets, regions={'A':..., 'AB':..., 'out':...}, shade=[...], three=False)`,
`fl.tree(branches)` (empty string = blank to fill in), `fl.box_plot(min, max, step, label, boxes=[(name, (min, q1, med, q3, max))])`,
`fl.number_line(lo, hi, marks=[{'at': 2, 'open': True, 'to': 5}])`, `fl.pie(sectors)`,
`fl.bar_chart(categories, values, y_max, y_step, dual=...)`, `fl.blank_grid(cols, rows, axes=...)`.

### What the published graphs look like

Checked by decoding the live catalogues: a speed-time curve on 2 mm / 1 cm graph paper with
"Speed (m/s)" rotated on the left and "Time (seconds)" under the axis
(`EDX_1MA1_2019_JUNE_2H` Q14); a histogram with white bars over graph paper and "Frequency density"
(`EDX_1MA1_2019_JUNE_3H` Q21); an A-level sketch with bare arrowed axes, italic *v*, *t*, *O* and *T*
(`EDX_9MA0_2022_JUNE_01` Q08); a shaded sector with an angle arc and "6 cm" (`EDX_9MA0_2019_JUNE_02` Q03).
To see one yourself:

```python
import json, base64, io; from PIL import Image
a = json.load(open('data/examki-assets/EDX_1MA1_2019_JUNE_2H.json'))['assets']
Image.open(io.BytesIO(base64.b64decode(a['Q14_U01_S1_1.webp']['base64']))).save('/tmp/q14.png')
```

### Figure checklist (from the lessons and the code)

- Coordinates come from the stated lengths/angles/values (lesson 8), even when "NOT accurately drawn".
- Read values from the shadow itself; an `assert` that `figures` and the stem agree is good practice
  (`figures/b06.py` `transformation_grid` does this).
- If a graph-reading answer moves, move the scheme's tolerance band with it, same width (lesson 7).
- Every figure has full alt text; `na=True` on GCSE geometry that the original marked "NOT accurately drawn".
- No colour, no titles above graphs, no gridlines on sketches, no legend boxes: match the paper.
- Run `preview.py ... --sheets` and look at every shadow's figure, then `build.py --check`.

## 3. How the questions are shown and labelled

- **Pack records** (`data/packs/examki-ai/<PAPER>_AI.json`): papers with `paper_type: "ai_past_paper"`,
  `ai_version` A/B/C, `shadow_of_paper`, `shadow_of_title`, no PDF links, `duration_note` naming any
  left-out questions (time scaled to the marks). Questions with `source_type: "ai_past_paper"`,
  `content.question_html` and `content.mark_scheme_html` (no images), and `provenance`
  `{review_status: "ai_generated", reviewer_type: "automated_checks", generator: "ExamKI shadow questions", shadow_of: ...}`.
  Spec tags are copied unchanged from the original, so topic filters work.
- **Typesetting**: `css/exam-type.css` (`.xq` question on white paper in light and dark mode, Times
  18 px, numbered question, part labels, marks right-aligned; `.xms` mark scheme table with Question /
  Scheme / Marks, then Answer, Method and Common errors).
- **Labels** (never call them official or teacher-reviewed):
  - every question: "AI-written practice question, modelled on ... Not an official <board> question."
    (`js/ui/question-view.js`, sparkle icon);
  - paper page banner: "AI-written practice paper ... written by AI and checked automatically, not by
    <board>" (`js/ui/views/paper.js`);
  - lists: `/ai-papers` (`js/ui/views/papers.js`), Practice source picker "AI questions" / "Both"
    (`js/ui/views/practice.js`); PDF export label "AI practice paper (AI-written, not an official paper)".
- **Feature flags** (`js/config/phases.js`): `aiPastPapers` is on. `aiQuestionPool`
  (`source_type: "ai_spec_question"`, standalone questions per spec point) exists in the schema but is
  off and has no content yet.

## 4. Making more in the same style (checklist for the later thread)

1. Read the brief, `lessons.md`, the approved examples, `docs/QUESTION-BANK-PITFALLS.md`, and this note.
2. Confirm board, spec, papers, tiers with William first (standing rule). Check no other thread is
   working on the same papers (in Dec 2026 a maker thread was on branch `claude/project-thread-xzsblf`
   with a QA thread reviewing it).
3. Write a generator per paper in `tools/examki/shadows/gen/`, compute every answer, build, blind check.
4. Add a `figures/bNN.py` module for the new papers' diagrams using only `figlib` helpers; add new
   shared drawing kinds to `figlib.py` rather than restyling inside one figure.
5. `build.py --check`, then `build.py <PAPER>`, preview contact sheets, look at real figures.
6. Run `tools/assets/compact.py` if needed (revert other subjects' files it rewrites), `npm test`,
   `npm run validate`, keep `tests/site-size.test.mjs` passing (each catalogue adds base64 WebP bytes).
7. Write a stratified ~1 in 10 sample for William before anything goes live.

## Gaps and inconsistencies found

- The brief's output format says LaTeX in `$...$`; the real data and the typesetter use Unicode plain text.
- `figures` has no schema: 57 ad-hoc `type` values, and drawings often re-parse the question text.
  Every diagram is bespoke code; there is no generic "draw from data" renderer.
- Papers already shadowed on the maker branch (1MA1 Jun 2023 2H/3H, Nov 2022, Nov 2023; 9MA0 Oct 2020
  31/32, Nov 2021, Jun 2023 P2, Jun 2024) have no drawing modules yet, so their diagram questions
  would be left out if published as they stand.
- `data/examki/README.md` still says those papers were "not made"; it predates the maker branch.
