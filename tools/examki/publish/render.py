"""Assemble a shadow question's HTML: typeset rows plus its figures in the right places."""

from __future__ import annotations

import re

from layout import Row, _text_row, context_for, question_rows, rows_html
from typeset import esc

MENTION = re.compile(r'\b(diagram|graph|grid|figure|table|chart|shows?n?|sketch|below|plan|net|map|drawn)\b', re.I)


def _norm(s):
    return re.sub(r'\s+', ' ', s or '').strip().lower()


# A bracketed line no drawing takes is dropped only when it just describes a drawing. Otherwise it is
# information the question needs ("[In this question i and j are …]", "[From part (a), MN = …]",
# "[ℰ = whole numbers from 1 to 12, A = {even numbers}]", a summary of an earlier part) and stays as text.
DESCRIBES_DRAWING = re.compile(
    r'\b(diagrams?|graphs?|grids?|figures?|drawn|drawing|sketch(?:ed)?|axes|plotted|charts?|venn|tree|box ?plots?|histograms?|'
    r'polygons?|curves?|shaded|shows?|shown|images?|picture|nets?|elevations?|number line|triangles?|circles?|rectangles?|'
    r'squares?|prisms?|cylinders?|cones?|spheres?|hemispheres?|cuboids?|cubes?|pyramids?|quadrilaterals?|sectors?|'
    r'parallelograms?|trapezium|pentagons?|hexagons?|solids?|lines?|points? [A-Z]|scatter|axis|coordinate)\b', re.I)


def keep_as_text(content: str) -> bool:
    return content.lstrip().startswith(('In this question', 'From part', 'Using your answer')) or not DESCRIBES_DRAWING.search(content)


def place_figures(rows: list[Row], figs: list, ctx=None) -> tuple[list[Row], list[str]]:
    """Replace placeholder rows by figures and insert the rest. Returns (rows, warnings)."""
    warnings = []
    rows = list(rows)
    placeholders = [i for i, r in enumerate(rows) if r.kind == 'figure']
    used = set()
    inserts = []  # (index, before?, F)
    for f in figs:
        if getattr(f, 'replace', None):
            idx = next((i for i, r in enumerate(rows) if _norm(f.replace) in _norm(r.src) and r.kind != 'figure'), None)
            if idx is None:
                warnings.append(f'anchor not found: {f.replace!r}')
            else:
                rows[idx] = Row('figure', 0, gap=True, data=f)
                rows[idx].src = '[figure]'
                continue
        key = f.after or f.before
        if key:
            idx = next((i for i, r in enumerate(rows) if _norm(key) in _norm(r.src)), None)
            if idx is None:
                warnings.append(f'anchor not found: {key!r}')
            else:
                inserts.append((idx, bool(f.before and not f.after), f))
                continue
        # a figure takes a placeholder that describes a drawing, never one that carries information
        free = [i for i in placeholders if i not in used and not (isinstance(rows[i].data, str) and keep_as_text(rows[i].data))]
        if free:
            used.add(free[0])
            rows[free[0]] = Row('figure', 0, gap=True, data=f)
            rows[free[0]].src = '[figure]'
            continue
        idx = next((i for i, r in enumerate(rows) if r.kind in ('text', 'disp', 'instr') and MENTION.search(r.src)), None)
        if idx is None:
            idx = next((i for i, r in enumerate(rows) if r.kind not in ('marks', 'total')), 0)
        inserts.append((idx, False, f))
    for i in placeholders:
        if i in used:
            continue
        content = rows[i].data if isinstance(rows[i].data, str) else ''
        if content and keep_as_text(content):
            line = content if content.startswith('In this question') else content.strip()
            line = f'[{line}]' if line.startswith('In this question') else line
            src = rows[i].src
            rows[i] = _text_row(line, rows[i].level, [], rows[i].gap, ctx or context_for(line))
            rows[i].src = src
            continue
        warnings.append(f'placeholder without a figure: {rows[i].data!r:.80}')
        rows[i] = Row('raw', html='')
    # insert from the end so indexes stay valid; keep the given order for the same anchor
    for idx, before, f in sorted(inserts, key=lambda t: (t[0], not t[1]), reverse=True):
        row = Row('figure', 0, gap=True, data=f)
        row.src = '[figure]'
        rows.insert(idx if before else idx + 1, row)
    return rows, warnings


def figure_html(f, src_attrs: str) -> str:
    """src_attrs: 'data-math-image="assets/examki/..." width=".." height=".."' or a data-URI src for previews."""
    width_class = ''
    if f.html:
        body = f.html
    else:
        body = f'<img {src_attrs} alt="{esc(f.alt)}">'
        width_class = f' xq-w{display_width(f)}'
    na = '<div class="xq-figna"><span>Diagram <b>NOT</b> accurately drawn</span></div>' if f.na else ''
    cap = f'<figcaption class="xq-figcap">{esc(f.caption)}</figcaption>' if f.caption else ''
    return f'<figure class="xq-fig{width_class}">{body}{na}{cap}</figure>'


def display_width(f) -> int:
    """On-screen width in CSS px, a multiple of 10 between 60 and 800 (one .xq-wN class each)."""
    return max(60, min(800, round(f.img[1] * f.scale / 10) * 10))


def question_html(shadow: dict, figs: list, src_for, ctx=None) -> tuple[str, list[str]]:
    """src_for(f, index) -> attribute string for the <img>. Returns (html, warnings)."""
    ctx = ctx or context_for(shadow['question_text'])
    rows = question_rows(shadow['question_text'], ctx)
    rows, warnings = place_figures(rows, figs, ctx)
    counter = iter(range(1000))

    def fig_row(data):
        if data is None or isinstance(data, str):
            return None
        return figure_html(data, src_for(data, next(counter)) if not data.html else '')

    return rows_html(rows, ctx, fig_row), warnings
