"""Locate question units and shared stems in the OCR A-level science booklets."""
import re
from collections import defaultdict

import fitz

from tools.chem.extract import ROMAN, digest

TARIFF = re.compile(r'\[\s*([1-9])\s*\]\s*$')
PART = re.compile(r'^\*?\(([a-z]{1,4})\)\*?$')
FURNITURE = re.compile(
    r'^(?:©|Turn over|(?:please )?do not write|blank page|extra answer space|additional answer space|'
    r'question \d+ (?:is )?continue[d|s]|Section [A-D]\b|you should spend|write your answer to each question|'
    r'answer all the questions|A Level .* \| Sample Assessment|Version \d)', re.I)
STOP = re.compile(r'^(?:END OF QUESTION PAPER|Copyright Information)', re.I)
SHARED_MULTIPLE_CHOICE = re.compile(r'\bquestions?\s+(\d+)(?:\s*,\s*(\d+))?\s+(?:and|to)\s+(\d+)\b', re.I)


def rows_for(page, textpage=None):
    """Rejoin baselines so separated labels and bracketed tariffs are read together."""
    words = [w for w in page.get_text('words', textpage=textpage)
             if 22 < w[0] < 564 and 42 < w[1] < page.rect.height - 25]
    rows = []
    for word in sorted(words, key=lambda w: (w[1], w[0])):
        if rows and abs(rows[-1][0][1] - word[1]) <= 4.1:
            rows[-1].append(word)
        else:
            rows.append([word])
    return [sorted(row, key=lambda w: w[0]) for row in rows]


def source_cover(document):
    for page in document:
        if re.search(r'total mark for this paper is\s+\d+', page.get_text(), re.I):
            return page.number
    return 0


def region(page, top, bottom, *, narrow=False):
    width, height = page.rect.width, page.rect.height
    left, right = (24, width - 24) if not narrow else (10, width - 10)
    return {'page': page.number + 1,
            'bbox': [round(left / width, 7), round(max(0, top) / height, 7),
                     round(right / width, 7), round(min(height, bottom) / height, 7)]}


def printed_label(key):
    return str(key[0]) + ''.join(f'({part})' for part in key[1:])


def markers(words, key, question_x, mcq, marks_seen, numbered_parts):
    """Read labels in the left margin, including the indented numeric subparts."""
    output = []
    q, part, sub, number = (*key, *[None] * (4 - len(key))) if key else (0, None, None, None)
    if sub and sub.isdecimal():
        sub, number = None, sub
    pos = 0
    while pos < len(words):
        w = words[pos]
        ws = w[4].strip()
        if ws == '*' and pos + 1 < len(words):
            pos += 1
            w = words[pos]
            ws += w[4]
        if re.fullmatch(r'\*?\d{1,2}[.*]?', ws):
            digit = int(ws.strip('.*'))
            if not output and digit == q + 1 and 28 < w[0] < min(68, question_x + 10):
                q, part, sub, number = digit, None, None, None
                output.append(((q,), w[1], '*' in ws))
            elif not output and digit == q and pos+1 < len(words) and PART.fullmatch(words[pos+1][4]) and w[0] < question_x + 4:
                pass  # specimen repeats the number on headings for the same question
            elif (numbered_parts and q > mcq and part and question_x - 2 <= w[0] < question_x + 96
                  and digit == int(number or 0) + 1 and (sub or marks_seen) and pos+1 < len(words)
                  and words[pos+1][0] - w[2] > 3 and re.match(r'[A-Za-z]', words[pos+1][4])):
                number = str(digit)
                output.append((tuple(p for p in (q, part, sub, str(digit)) if p is not None), w[1], '*' in ws))
            else:
                break
        else:
            # Some source fonts split roman numerals or the star, e.g. '(i ii)' or '* (b)'.
            match = PART.fullmatch(ws)
            if not match and '(' in ws and ')' not in ws and pos+1 < len(words):
                joined = ws + words[pos+1][4]
                if match := PART.fullmatch(joined):
                    pos += 1
                    ws = joined
            if not match or w[0] >= min(130, question_x + 79) or not q:
                break
            tag = match[1]
            next_part = chr(ord(part) + 1) if part else 'a'
            next_sub = ROMAN[ROMAN.index(sub) + 1] if sub in ROMAN[:-1] else 'i'
            if tag == next_sub and part and (tag != next_part or len(output) and output[-1][0] == (q, part)):
                sub, number = tag, None
                output.append(((q, part, sub), w[1], '*' in ws))
            elif tag == next_part:
                part, sub, number = tag, None, None
                output.append(((q, part), w[1], '*' in ws))
            elif not (tag == part or tag == sub):
                break
        pos += 1
    return output


def question_layout(path, mcq, *, scan=False, adjustments=None, numbered_parts=False):
    """Find printed scoring boundaries while keeping original PDF page coordinates."""
    adjustments = adjustments or {}
    with fitz.open(path) as pdf:
        cover = source_cover(pdf)
        expected_match = re.search(r'total mark for this paper is\s+(\d+)', pdf[cover].get_text(), re.I)
        expected = int(expected_match[1]) if expected_match else None
        nodes, units, active = {}, [], None
        shared, orphaned = {}, []
        key = ()
        stop = False
        x = None
        for page in pdf:
            if page.number <= cover:
                continue
            if page.rect.width > page.rect.height:
                break
            textpage = page.get_textpage_ocr(dpi=200, full=True) if scan else None
            for row in rows_for(page, textpage):
                content = ' '.join(w[4] for w in row)
                top = min(w[1] for w in row)
                bottom = max(w[3] for w in row)
                if STOP.match(content):
                    stop = True
                    break
                if FURNITURE.match(content) or re.fullmatch(r'\d{1,2}', content) and top < 64 and row[0][0] > 200:
                    continue
                if x is None and re.match(r'^1(?: |\*|$)', content) and 24 < row[0][0] < 90:
                    x = row[0][0]
                if x is None:
                    continue
                pos = (page.number + 1, round(top))
                found = markers(row, key, x, mcq, active is not None and active.get('closed'), numbered_parts)
                if pos in adjustments.get('labels', {}):
                    override = adjustments['labels'][pos]
                    parts = re.findall(r'\(([a-z\d]+)\)', override)
                    found = [((int(override.split('(')[0]), *parts), top, '*' in content)] if override else []
                for i, (new_key, y, starred) in enumerate(found):
                    if len(new_key) == 1 and orphaned:
                        text = ' '.join(r[3] for r in orphaned)
                        match = SHARED_MULTIPLE_CHOICE.search(text)
                        numbers = [int(n) for n in match.groups() if n] if match else []
                        if numbers and numbers[0] == new_key[0] and numbers[-1] <= mcq:
                            first, first_top, _, _ = orphaned[0]
                            group = '+'.join(str(n) for n in numbers)
                            shared[group] = {'rows': list(orphaned), 'start': (first, first_top),
                                             'end': (page.number, y - 1.1)}
                        orphaned.clear()
                    if active and active.get('closed'):
                        active = None
                    if active:
                        active['end'] = (page.number, y - 1.1)
                    key = new_key
                    active = {'key': key, 'rows': [], 'start': (page.number, y), 'extended_response': starred}
                    nodes[key] = active
                    # Two labels on the same baseline have no shared printed lead-in.
                    if i + 1 < len(found):
                        active = None
                if active is None:
                    continue
                if not active.get('closed'):
                    active['rows'].append((page.number, top, bottom, content))
                elif key and key[0] <= mcq:
                    orphaned.append((page.number, top, bottom, content))
                condensed = ''.join(w[4] for w in row if w[2] > page.rect.width * .88)
                mark = TARIFF.search(condensed)
                explicit = adjustments.get('marks', {}).get(pos)
                if mark or explicit:
                    tariff = explicit or int(mark[1])
                    if active.get('closed') and pos in adjustments.get('combine', ()):
                        active['rows'].append((page.number, top, bottom, content))
                        active['marks'] += tariff
                        active['end'] = (page.number, bottom+2.5)
                        continue
                    if active.get('closed'):
                        units.append({'duplicate': printed_label(key), 'page': page.number+1, 'top': top})
                        continue
                    active.update(closed=True, marks=tariff, end=(page.number, bottom + 2.5),
                                  tariff={'page': page.number + 1, 'top': top})
                    units.append(active)
            if stop:
                break
        duplicates = [u for u in units if u.get('duplicate')]
        units = [u for u in units if not u.get('duplicate')]
        if duplicates:
            raise ValueError(f'{path.name}: unlabeled tariffs: {duplicates}')

        page_drawings = {}

        def crop(node):
            first, y0 = node['start']
            last, y1 = node['end']
            if last < first or (last == first and y1 <= y0) or not node['rows']:
                return []
            output = []
            for i in range(first, last + 1):
                page = pdf[i]
                rows = [(a, b) for p, a, b, _ in node['rows'] if p == i]
                # Retain graph axes, table grids, diagrams and embedded photographs across lines.
                # Intermediate leaves on blank pages contribute no pixels.
                if not rows:
                    continue
                top = y0 - 2.1 if i == first else max(43, min(a for a, _ in rows) - 8)
                if i == last:
                    bottom = y1
                else:
                    bottom = min(page.rect.height - 34, max(b for _, b in rows) + 5)
                if i == last and node.get('closed') and node['key'][0] <= mcq:
                    if i not in page_drawings:
                        page_drawings[i] = [d['rect'] for d in page.get_drawings()]
                    # The square answer box may extend below the tariff baseline.
                    boxes = [r for r in page_drawings[i] if 20 <= r.width <= 34 and 20 <= r.height <= 34
                             and abs(r.height-r.width) < 2 and r.x1 < page.rect.width/2
                             and r.y0 < bottom < r.y1]
                    if boxes:
                        bottom = max(r.y1 for r in boxes) + 1.2
                if i == last and not node.get('closed'):
                    # The next labelled part sets the lower border for this shared stem.
                    bottom = min(bottom, page.rect.height - 34)
                if bottom > top + 2:
                    output.append(region(page, top, bottom))
            return output

        result, context = [], {}
        for group, stem in shared.items():
            if regions := crop(stem):
                context[group] = {'regions': regions, 'text': '\n'.join(r[3] for r in stem['rows'])}
        for unit in units:
            key = unit['key']
            labels = [group for group in shared if str(key[0]) in group.split('+') and group in context]
            for i in range(1, len(key)):
                stem = nodes.get(key[:i])
                if not stem or 'end' not in stem or stem.get('closed'):
                    continue
                regions = crop(stem)
                label = printed_label(key[:i])
                if regions:
                    context[label] = {'regions': regions, 'text': '\n'.join(r[3] for r in stem['rows'])}
                    labels.append(label)
            regions = crop(unit)
            result.append({'question': str(key[0]), 'label': printed_label(key), 'marks': unit['marks'],
                           'regions': regions, 'text': '\n'.join(r[3] for r in unit['rows']),
                           'tariff': unit['tariff'], 'extended_response': unit['extended_response'],
                           'context': labels})
        total = sum(r['marks'] for r in result)
        return {'source_sha256': digest(path), 'cover_marks': expected, 'total_marks': total,
                'page_count': len(pdf), 'units': result, 'context': context}
