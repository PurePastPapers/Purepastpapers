"""Block layout for shadow question text and mark schemes (exam-paper style).

`question_blocks(text)` parses a shadow's question_text into rows (stem text, part labels,
marks, totals, tables, bullet lists, answer lines, figure placeholders). `rows_html` renders
them. `mark_scheme_html` renders a shadow's mark scheme as a Pearson-style table.
"""

from __future__ import annotations

import re

from typeset import Ctx, esc, inline, is_display

TOTAL = re.compile(r'^\(Total for [Qq]uestion (\d+) is (\d+) marks?\)$')
MARKS = re.compile(r'^\((\d+)\)$')
PLACEHOLDER = re.compile(r'^\[(.{12,})\]$')
PART = re.compile(r'^\(([a-h])\)\s*(?:\(([ivx]{1,4})\)\s*)?(.*)$')
SUBPART = re.compile(r'^\(([ivx]{1,4})\)\s*(.*)$')
BULLET = re.compile(r'^[•▪◦·]\s*(.*)$')
INSTRUCTION = re.compile(r'^(You must show (all )?(your )?working\.?|You must show all stages of your working\.?|'
                         r'In this question you must show all stages of your working\.?|'
                         r'Solutions relying (entirely )?on calculator technology are not acceptable\.?|'
                         r'You must give reasons for your answer\.?|Show your working clearly\.?|'
                         r'You must show how you get your answer\.?|Give reasons for (each stage of )?your working\.?|'
                         r'You must give a reason for each stage of your working\.?)$', re.I)


class Row:
    __slots__ = ('kind', 'level', 'labels', 'html', 'gap', 'data', 'src')

    def __init__(self, kind, level=0, labels=(), html='', gap=False, data=None):
        self.src = ''
        self.kind = kind
        self.level = level
        self.labels = list(labels)
        self.html = html
        self.gap = gap
        self.data = data


class _Rows(list):
    """Row list that remembers the source line each row came from (for placing figures)."""
    cur = ''

    def append(self, row):
        if not row.src:
            row.src = self.cur
        super().append(row)


def context_for(text: str) -> Ctx:
    vectors = ('→' in text and bool(re.search(r'→\s*=\s*[−\-]?\d*\s*[a-d]\b|in terms of [a-d] and [a-d]|\b[a-d] and [a-d]\b', text))) \
        or len(re.findall(r'\b[A-Z]{2}\s*=\s*[−\-]?\d*[a-d]\b(?!\s*cm)', text)) >= 2  # "OA = a    OB = b"
    ijk = bool(re.search(r'\d*\s*[ij]\s*[+−-]\s*\d*(\.\d+)?\s*[jk]\b', text)) or 'in terms of i and j' in text
    return Ctx(vectors=vectors, ijk=ijk)


BARE_PIPE = re.compile(r'\S\s+\|(?:\s|$)')


def _table(lines, ctx):
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def _space_table(lines):
    rows = [re.split(r'\s{3,}', line.rstrip()) for line in lines]
    width = max(len(r) for r in rows)
    # a header row with a blank first cell is written with leading spaces
    for r, line in zip(rows, lines):
        if line.startswith('   ') and len(r) < width:
            r.insert(0, '')
        if r and r[0] == '' and len(r) > width:
            r.pop(0)
    return [r + [''] * (width - len(r)) for r in rows]


def question_rows(text: str, ctx: Ctx | None = None) -> list[Row]:
    ctx = ctx or context_for(text)
    rows = _Rows()
    level = 0
    paras = re.split(r'\n\s*\n', text.strip())
    for para in paras:
        lines = [l for l in para.split('\n') if l.strip()]
        first = True
        i = 0
        while i < len(lines):
            raw = lines[i]
            line = raw.strip()
            rows.cur = line
            gap = first
            first = False
            m = TOTAL.match(line)
            if m:
                rows.append(Row('total', 0, html=esc(line), gap=True, data={'question': m.group(1), 'marks': int(m.group(2))}))
                level = 0
                i += 1
                continue
            m = MARKS.match(line)
            if m:
                rows.append(Row('marks', level, html=f'({m.group(1)})', gap=False, data=int(m.group(1))))
                level = 0
                i += 1
                continue
            m = PLACEHOLDER.match(line)
            if m and ' ' in m.group(1) and not re.search(r'[=+]', m.group(1)[:3]):
                rows.append(Row('figure', 0, html='', gap=True, data=m.group(1)))
                i += 1
                continue
            # "Time (t minutes) | Frequency" rows written without the outer bars
            if not line.startswith('|') and BARE_PIPE.search(line) and i + 1 < len(lines) and BARE_PIPE.search(lines[i + 1].strip()):
                block = []
                while i < len(lines) and lines[i].strip() and BARE_PIPE.search(lines[i].strip()):
                    block.append(lines[i].strip())
                    i += 1
                rows.append(Row('table', level, gap=gap, data=[[c.strip() for c in b.split('|')] for b in block]))
                rows[-1].src = '\n'.join(block)
                continue
            if line.startswith('|'):
                block = []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    block.append(lines[i])
                    i += 1
                rows.append(Row('table', level, gap=gap, data=_table(block, ctx)))
                rows[-1].src = '\n'.join(block)
                continue
            # space-aligned table: two or more consecutive lines with wide gaps
            if re.search(r'\S\s{3,}\S', line) and i + 1 < len(lines) and re.search(r'\S\s{3,}\S', lines[i + 1]) \
                    and not BULLET.match(line):
                block = []
                while i < len(lines) and re.search(r'\S\s{3,}\S', lines[i]):
                    block.append(lines[i])
                    i += 1
                rows.append(Row('table', level, gap=gap, data=_space_table(block)))
                rows[-1].src = '\n'.join(block)
                continue
            m = PART.match(line)
            if m:
                letter, roman, rest = m.groups()
                labels = [f'({letter})'] + ([f'({roman})'] if roman else [])
                level = 2 if roman else 1
                rows.append(_text_row(rest, level, labels, gap, ctx))
                i += 1
                continue
            m = SUBPART.match(line)
            if m:
                roman, rest = m.groups()
                has_letter = any(r.labels and re.fullmatch(r'\([a-h]\)', r.labels[0]) for r in rows)
                level = 2 if has_letter else 1
                rows.append(_text_row(rest, level, [f'({roman})'], gap, ctx))
                i += 1
                continue
            m = BULLET.match(line)
            if m:
                rows.append(Row('bullet', level, html=inline(m.group(1), ctx), gap=gap))
                i += 1
                continue
            rows.append(_text_row(line, level, [], gap, ctx))
            i += 1
    return rows


def _text_row(line, level, labels, gap, ctx):
    if not line:
        return Row('text', level, labels, '', gap)
    if '____' in line or re.fullmatch(r'\.{6,}.*', line):
        return Row('answer', level, labels, _answer(line, ctx), gap)
    if INSTRUCTION.match(line):
        return Row('instr', level, labels, inline(line, ctx), gap)
    kind = 'disp' if is_display(line) and not labels else 'text'
    return Row(kind, level, labels, inline(line, ctx), gap, data=line)


def _answer(line, ctx):
    parts = re.split(r'_{3,}', line)
    out = []
    for k, part in enumerate(parts):
        if part.strip():
            out.append(inline(part.strip(), ctx))
        if k < len(parts) - 1:
            out.append('<span class="xq-dots"></span>')
    return ' '.join(out)


def table_html(rows, ctx, header=None):
    if not rows:
        return ''
    width = max(len(r) for r in rows)
    first_row_header = header if header is not None else (len(rows) > 1 and not any(re.fullmatch(r'[−\-]?\d+(\.\d+)?', c) for c in rows[0][1:] if c))
    first_col_header = not first_row_header and all(re.search(r'[A-Za-z]', r[0] or '') for r in rows) and width > 2
    out = ['<table class="xq-table">']
    for r_index, row in enumerate(rows):
        cells = row + [''] * (width - len(row))
        out.append('<tr>')
        for c_index, cell in enumerate(cells):
            tag = 'th' if (first_row_header and r_index == 0) or (first_col_header and c_index == 0) else 'td'
            out.append(f'<{tag}>{inline(cell, ctx) if cell else ""}</{tag}>')
        out.append('</tr>')
    out.append('</table>')
    return ''.join(out)


def _disp_group(group, ctx):
    """Consecutive display lines of working: align them on the first '='."""
    texts = [r.data for r in group]
    if len(group) < 2 or not all('=' in t for t in texts):
        return None
    out = ['<div class="xq-row xq-dispblock' + (' xq-gap' if group[0].gap else '') + (f' xq-l{group[0].level}' if group[0].level else '') + '"><table class="xq-align">']
    for t in texts:
        left, right = t.split('=', 1)
        out.append(f'<tr><td class="xq-al">{inline(left.strip(), ctx) if left.strip() else ""}</td><td class="xq-ar">= {inline(right.strip(), ctx)}</td></tr>')
    out.append('</table></div>')
    return ''.join(out)


def rows_html(rows: list[Row], ctx: Ctx, figure_html=None) -> str:
    """figure_html(placeholder_text) -> html for a [Figure: ...] row (None drops the row)."""
    out = []
    grouped = []
    for row in rows:
        if row.kind == 'disp' and grouped and isinstance(grouped[-1], list) and not row.gap:
            grouped[-1].append(row)
        elif row.kind == 'disp':
            grouped.append([row])
        else:
            grouped.append(row)
    flat = []
    for item in grouped:
        if isinstance(item, list):
            html_block = _disp_group(item, ctx)
            if html_block:
                flat.append(Row('raw', html=html_block))
            else:
                flat.extend(item)
        else:
            flat.append(item)
    for row in flat:
        if row.kind == 'raw':
            out.append(row.html)
            continue
        gap = ' xq-gap' if row.gap else ''
        lv = f' xq-l{row.level}' if row.level else ''
        labels = ''.join(f'<span class="xq-lab xq-lab{k}">{esc(label)}</span>' for k, label in enumerate(row.labels))
        labelled = ' xq-labelled' if row.labels else ''
        if row.labels:
            labelled += f' xq-from{row.level - len(row.labels)}'
        if row.kind == 'marks':
            out.append(f'<div class="xq-marks">{row.html}</div>')
        elif row.kind == 'total':
            out.append(f'<div class="xq-total">{row.html}</div>')
        elif row.kind == 'figure':
            fig = figure_html(row.data) if figure_html else None
            if fig:
                out.append(fig)
        elif row.kind == 'table':
            out.append(f'<div class="xq-row xq-tablewrap{gap}{lv}">{table_html(row.data, ctx)}</div>')
        elif row.kind == 'bullet':
            out.append(f'<div class="xq-row xq-bullet{lv}"><span class="xq-bul">•</span>{row.html}</div>')
        elif row.kind == 'answer':
            out.append(f'<div class="xq-row xq-answer{gap}{lv}{labelled}">{labels}<span class="xq-ansline">{row.html}</span></div>')
        elif row.kind == 'disp':
            out.append(f'<div class="xq-row xq-disp{gap}{lv}">{row.html}</div>')
        elif row.kind == 'instr':
            out.append(f'<div class="xq-row xq-instr{gap}{lv}{labelled}">{labels}{row.html}</div>')
        else:
            out.append(f'<div class="xq-row{gap}{lv}{labelled}">{labels}{row.html}</div>')
    return ''.join(out)


# ───────────────────────────── mark schemes ─────────────────────────────

CODE = re.compile(r'^(?:d|D)?([BMAPCE])(\d+)(?:ft|d|\*|\s|$)?', re.I)


def mark_value(code: str) -> int:
    code = code.strip()
    m = re.search(r'([BMAPCE])\s*(\d+)', code)
    if not m:
        m2 = re.search(r'(\d+)', code)
        return int(m2.group(1)) if m2 else 1
    return int(m.group(2))


def scheme_rows(scheme, part_marks):
    """Assign each scheme line to a part using '(b) ...' prefixes or running mark totals.

    part_marks: [(labels, marks)] in printed order (labels like '(a)', '(a)(i)').
    Returns [(part_label or '', item)].
    """
    out = []
    labels = [label for label, _ in part_marks]
    # explicit prefixes
    explicit = []
    for item in scheme:
        m = re.match(r'^\s*(\([a-h]\)(?:\s*\([ivx]+\))?|\([ivx]+\))\s*', item.get('criterion', ''))
        explicit.append(m.group(1).replace(' ', '') if m else None)
    if any(explicit):
        current = labels[0] if labels else ''
        for item, label in zip(scheme, explicit):
            if label:
                current = label
                item = {**item, 'criterion': item['criterion'][len(re.match(r'^\s*\S+(?:\s*\([ivx]+\))?\s*', item['criterion']).group(0)):]
                        if re.match(r'^\s*(\([a-h]\)(?:\s*\([ivx]+\))?|\([ivx]+\))\s*', item['criterion']) else item['criterion']}
            out.append((current, item))
        return out
    if len(part_marks) > 1:
        targets = []
        running = 0
        for label, marks in part_marks:
            running += marks
            targets.append((running, label))
        running = 0
        k = 0
        ok = True
        assigned = []
        for item in scheme:
            if k >= len(targets):
                ok = False
                break
            assigned.append((targets[k][1], item))
            running += mark_value(item.get('mark', ''))
            if running == targets[k][0]:
                k += 1
            elif running > targets[k][0]:
                ok = False
                break
        if ok and k == len(targets):
            return assigned
    only = labels[0] if len(labels) == 1 else ''
    return [(only, item) for item in scheme]


def mark_scheme_html(shadow, question_number, part_marks, ctx: Ctx) -> str:
    scheme = shadow.get('mark_scheme') or []
    assigned = scheme_rows(scheme, part_marks)
    out = ['<div class="xms">', '<table class="xms-table"><thead><tr><th class="xms-q">Question</th><th>Scheme</th>'
           '<th class="xms-m">Marks</th></tr></thead><tbody>']
    by_part = []
    for label, item in assigned:
        if not by_part or by_part[-1][0] != label:
            by_part.append((label, []))
        by_part[-1][1].append(item)
    part_total = {label: marks for label, marks in part_marks}
    for label, items in by_part:
        cap = part_total.get(label) if len(by_part) > 1 or label else shadow.get('marks')
        if cap is None and len(by_part) == 1:
            cap = shadow.get('marks')
        running = 0
        total = 0
        for k, item in enumerate(items):
            q = f'{question_number}{label}' if k == 0 else ''
            notes = ''.join(f'<div class="xms-note">{inline(note, ctx)}</div>' for note in item.get('accept') or [] if note)
            value = mark_value(item.get('mark', ''))
            code = esc(item.get('mark', ''))
            if cap is not None and running + value > cap and k > 0:
                code = code if code.startswith('(') else f'({code})'  # a partial alternative, as Pearson prints "B2 ... (B1 for ...)"
            else:
                running += value
            total = running
            out.append(f'<tr><td class="xms-q">{esc(q)}</td><td>{inline(item.get("criterion", ""), ctx)}{notes}</td>'
                       f'<td class="xms-m">{code}</td></tr>')
        out.append(f'<tr class="xms-sub"><td></td><td></td><td class="xms-m">({total})</td></tr>')
    grand = shadow.get('marks') or sum(mark_value(item.get('mark', '')) for item in scheme)
    out.append(f'</tbody></table>')
    if len(by_part) > 1:
        out.append(f'<p class="xms-total">({grand} marks)</p>')
    answer = shadow.get('answer')
    if answer and not re.fullmatch(r'\s*', str(answer)):
        out.append(f'<p class="xms-answer"><b>Answer</b> {inline(str(answer), ctx)}</p>')
    steps = [s for s in shadow.get('method_steps') or [] if s]
    if steps:
        out.append('<div class="xms-guide"><p class="xms-h">Method</p><ol>' + ''.join(f'<li>{inline(s, ctx)}</li>' for s in steps) + '</ol></div>')
    raw_errors = [s for s in shadow.get('common_errors') or [] if s]
    reported = any(re.search(r'\(examiner report\)\s*$', s) for s in raw_errors)
    errors = [re.sub(r'\s*\(examiner report\)\s*$', '', s) for s in raw_errors]
    if errors:
        heading = 'Common errors' + (' <span class="xms-src">reported by examiners on the original question</span>' if reported else '')
        out.append(f'<div class="xms-guide"><p class="xms-h">{heading}</p><ul>' + ''.join(f'<li>{inline(s, ctx)}</li>' for s in errors) + '</ul></div>')
    out.append('</div>')
    return ''.join(out)
