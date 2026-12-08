"""IAL Mathematics mark-scheme regions: tools/maths/schemes.py, starting at the first scheme table.

IAL schemes open with pages of general marking guidance numbered "1.", "2.", "3." in the
same left column as question references, so the 9MA0 indexer can take guidance items for
questions (P3 October 2025, P2 June 2024 ...). Here question starts are looked for only from
the first page whose header row reads "Question ... Scheme ... Marks"; the regions are then
cut by tools/maths/schemes.scheme_regions from those explicit starts.
"""
import re
import sys
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'maths'))
import schemes as base  # noqa: E402


REF = re.compile(r'(\d{1,2})\.?(?:\([a-zivx]{1,4}\))*')


def table_start(page_words):
    """First page with a "Scheme ... Marks" header row and "Question"/"Qu" beside it (the
    2025 layout prints "Question" above "Number", a few points off the Scheme row)."""
    for pi, words in enumerate(page_words):
        for w in words:
            if w['text'].lower() != 'scheme':
                continue
            row = {v['text'].lower() for v in words if abs(v['top'] - w['top']) < 5}
            if not ({'marks', 'mark'} & row):
                continue
            if any(v['text'].lower().rstrip('.') in ('question', 'qu', 'que') and abs(v['top'] - w['top']) < 20
                   and v['x0'] < 150 for v in words):
                return pi
    return None


def question_starts(pages, page_words, question_count):
    """Bold question references ("1", "1(a)", "2.") in the left column, in sequence, from
    the first scheme table on."""
    first = table_start(page_words)
    if first is None:
        return [], None
    starts, expected = [], 1
    for pi in range(first, len(pages)):
        for w in sorted(page_words[pi], key=lambda w: (round(w['top']), w['x0'])):
            m = REF.fullmatch(w['text'])
            if not m or int(m.group(1)) != expected or w['x0'] > 130:
                continue
            if 'Bold' not in w.get('fontname', '') and '(' not in w['text']:
                continue
            starts.append((pi + 1, max(15, w['top'] - 8)))
            expected += 1
            if expected > question_count:
                return starts, first
    return starts, first


def scheme_regions(path, question_count, **kwargs):
    """The 9MA0 indexer's regions where it succeeds (unchanged output); otherwise starts
    found from the first scheme table on."""
    try:
        return base.scheme_regions(path, question_count)
    except ValueError:
        pass
    with pdfplumber.open(path) as doc:
        pages = doc.pages
        page_words = [base.visible_words(page) for page in pages]
        starts, first = question_starts(pages, page_words, question_count)
    if len(starts) != question_count:
        raise ValueError(f'Scheme has {len(starts)} indexed questions (table from page '
                         f'{None if first is None else first + 1}); expected {question_count}: {path}')
    return base.scheme_regions(path, question_count, question_starts=starts)
