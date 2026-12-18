"""Diagrams for the ExamKI shadow questions.

Each module in this package registers drawing functions for question units:

    from figures import F, fig
    import figlib as fl

    @fig('EDX_1MA1_2024_JUNE_2H_Q05_U01')
    def q05(sh, k):
        # sh: the shadow dict (question_text, figures, answer, ...); k: shadow number 1, 2 or 3
        g = fl.Geo(...)
        ...
        return [F(g.save(), alt='Triangle ABC with AB = 8 cm ...', na=True)]

A function returns a list of F, in the order the figures appear in the question. Each F
replaces the next "[Figure: ...]"-style placeholder line in the question text, or is placed
after (or before) the line containing `after` (`before`), or by default after the first line
that mentions a diagram, graph, grid or table (else after the first line).
"""

from __future__ import annotations

import importlib
import pkgutil
from dataclasses import dataclass

REGISTRY: dict = {}
# Text that only described a diagram for text-only checking, taken out once the diagram is drawn:
# unit id -> [(regex, replacement)], applied to every shadow's question_text by build.fixed().
TEXT_FIXES: dict = {}


@dataclass
class F:
    img: tuple | None = None   # (webp bytes, css width, css height) from figlib.save() / Geo.save() / Plot.save()
    alt: str = ''              # full description for screen readers (mention every label and value shown)
    na: bool = False           # print "Diagram NOT accurately drawn" under it (GCSE geometry)
    caption: str | None = None  # e.g. "Figure 1" (A level, when the text refers to it)
    after: str | None = None   # place after the row whose source line contains this text
    before: str | None = None  # place before the row whose source line contains this text
    replace: str | None = None  # put the figure in place of the row whose source line contains this text
                                # (for a sentence that only describes the drawing, or gives the answer away)
    html: str | None = None    # instead of an image: an HTML table (<table class="xq-table">...)
    scale: float = 1.0         # display scale (e.g. 0.8 to show a big figure smaller)


def fig(*unit_ids):
    """Register a drawing function for one or more unit ids (shadow id without the _S1 suffix)."""
    def deco(fn):
        for unit_id in unit_ids:
            if unit_id in REGISTRY and REGISTRY[unit_id] is not fn:
                raise ValueError(f'two drawings registered for {unit_id}')
            REGISTRY[unit_id] = fn
        return fn
    return deco


def text_fix(unit_ids, *pairs):
    """Register question-text edits for drawn units: each pair is (regex, replacement), applied with
    re.sub to the question_text of every shadow of each unit. Each regex must match in every shadow
    (the build stops otherwise), so a wording change is never silently skipped. Use it to remove
    lines that only describe what the figure now shows, or to point a sentence at the figure."""
    if isinstance(unit_ids, str):
        unit_ids = [unit_ids]
    for unit_id in unit_ids:
        TEXT_FIXES.setdefault(unit_id, []).extend(pairs)


def load_all(strict=True, only=None):
    """Import the drawing modules. strict=False (previews) skips a module that fails to import,
    so one half-written module does not stop work on the others; only= limits to module names."""
    for mod in pkgutil.iter_modules(__path__):
        if only and mod.name not in only:
            continue
        try:
            importlib.import_module(f'{__name__}.{mod.name}')
        except Exception as exc:  # noqa: BLE001
            if strict:
                raise
            print(f'warning: figures/{mod.name}.py not loaded: {type(exc).__name__}: {exc}')
    return REGISTRY
