#!/usr/bin/env python3
"""Chop AQA written-catalogue papers into interactive practice banks.

Usage: written_bank.py CODE [CODE ...] --sources DIR [--report FILE] [--write]

CODE is a specification code from written_catalogue_quals.json (e.g. 8192, 7136). Each catalogue
paper in data/papers/<SUBJECT>.json is read with its official question paper and mark scheme
(PDFs cached by file name in DIR). Every part with a printed tariff ("[6 marks]") becomes one scored
unit whose crop runs from the first printed line after the previous unit to its own tariff, so case
items and stems printed above a part stay with it. Multiple-choice options printed after the tariff
stay with their part. The unit's mark scheme is cropped from the scheme's own label for that part
(or the whole question where the scheme does not split it). A paper is imported only when every
unit has a scheme crop and the tariffs reconcile to the cover maximum, counting optional questions
("Answer one question", "Answer either ...") once per choice. Crops are source pixels, never re-typed.

With --write: packs go to data/packs/<slug>/, crops to data/<slug>-assets/<PAPER>.json, the pack
index and the catalogue papers are updated and the subject gets practice modes. Papers that do not
reconcile stay as official-link catalogue entries. The report lists every paper and why.
"""
import argparse
import base64
import hashlib
import io
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
QUALS = Path(__file__).resolve().parent / 'written_catalogue_quals.json'
VERSION = 'aqa-written-bank-v1'
MATHS = {'8365', '7367', '8382'}
# Specs registered by gcse_written_catalogue.py rather than written_catalogue_quals.json.
EXTRA = {'8702': {'sid': 'AQA_GCSE_ENGLIT_8702'}, '8261': {'sid': 'AQA_GCSE_DRAMA_8261'},
         '8692': {'sid': 'AQA_GCSE_SPAN_8692'}}

TARIFF = re.compile(r'\[(?:(\d) ?[x×] ?)?(\d{1,2}) marks?\]')
BOXED = re.compile(r'^(\d) ?(\d)(?: ?\.)?(?: ?(\d)(?: (\d))?)?(?=\s|$)')   # "0 1 . 1" boxes, or "01" (2025 layout)
MATHSLABEL = re.compile(r'^(\d{1,2})(?:\s*\(([a-z])\))?(?:\s*\(([ivx]+)\))?(?=\s|$)')
OPTION = re.compile(r'^[A-F]\s+\S|^[A-F]$')   # two-answer items print options A-F
SECTION = re.compile(r'^Section [A-D]\b')
CHOICE = re.compile(r'\bAnswer (?:either|one|two|1|2)\b(?! mark)|\bAnswer Question \d+ (?:or|and either)\b|^Either$', re.I)
RUBRIC = re.compile(r'^(Section [A-D]\b.*|Answer (all|either|one|two|both|question|Question)\b.*|Either$|or$|OR$|Do not write.*|'
                    r'outside the.*|box$|Turn over.*|Question \d+ continues.*|Extra space.*|DO NOT WRITE.*|ANSWER IN THE.*|'
                    r'Only one answer per question.*|For each question completely.*|CORRECT METHOD.*|If you want to change.*|'
                    r'If you wish to return.*|as shown\.?$|End of (Question \d+|Section [A-D]).*|\*\s*\*?$|\d{1,2}$|_{4,}.*|\.{5,}.*|'
                    r'Answer\s*\S{0,12}$|Specimen material.*|Version \d\.\d$|Shade the circle.*|You must answer.*|Turn over for.*|'
                    r'If you (choose|answer|have answered)\b.*|There are \d+ questions?.*|There are no questions printed.*)')
FOOTER = re.compile(r'^(IB/[A-Z]/|G/[A-Z/]|[A-Z]{1,3}/[A-Za-z]{2,}/|\(?[A-Z]{3,5}\d{2}\d{4}\w*\)?$|\*\d{2}\*?$)')
ANSWER_FIELD = re.compile(r'_{5,}|\.{8,}|…{3,}')
CONTEXT = re.compile(r'^(Item|Figure|Fig\.|Table|Source|Text|Extract|Diagram|Read|Study|Look|Photo|Image|Case|Insert|Question|Either|Or)\b', re.I)
STOP = re.compile(r'^(END OF QUESTIONS|Copyright information|Additional page|Question number|'
                  r'Additional pages?\b)', re.I)
MS_HEAD = re.compile(r'^(Qu(?:estion)?s?\.?\s+(?:Part|Pt|Marking|Answers?|Mark|Accept|Key idea)\b.*|Question Answers?\b.*|Marking guidance.*|(?:Total )?marks$|Total$|AO\d? ?Marks?$)', re.I)
MS_END = re.compile(r'^(Copyright information|There are no|END OF|Assessment Objective grid|Assessment objectives? grid)', re.I)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lines_of(page):
    words = [w for w in page.extract_words(keep_blank_chars=False, use_text_flow=False)
             if 15 < w['x0'] < page.width - 50 and 40 < w['top'] < page.height - 40]
    rows = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1]['top'] - w['top']) < 3:
            rows[-1]['words'].append(w)
        else:
            rows.append({'top': w['top'], 'words': [w]})
    for r in rows:
        r['words'].sort(key=lambda w: w['x0'])
        r['text'] = ' '.join(w['text'] for w in r['words']).strip()
        r['bottom'] = max(w['bottom'] for w in r['words'])
        r['x0'] = r['words'][0]['x0']
    return rows


def graphics(page):
    out = []
    for obj in page.images + page.rects + page.curves:
        h, w = obj['bottom'] - obj['top'], obj['x1'] - obj['x0']
        if h > 0.7 * page.height or h < 12 or w < 30 or obj['top'] < 40 or obj['bottom'] > page.height - 40:
            continue
        out.append((obj['top'], obj['bottom']))
    return out


class Labeller:
    """Reads printed part labels in paper order; a candidate must continue the sequence."""

    def __init__(self, maths):
        self.maths, self.q, self.parts = maths, 0, ()

    def read(self, text, x0):
        if x0 > 80:
            return None
        if self.maths:
            m = MATHSLABEL.match(text)
            if not m:
                return None
            q, a, r = int(m.group(1)), m.group(2), m.group(3)
            if q not in (self.q, self.q + 1) or (q == self.q and not a):
                return None
            parts = tuple(x for x in (a, r) if x)
            label = f'{q}' + ''.join(f'({x})' for x in parts)
        else:
            m = BOXED.match(text)
            if not m:
                return None
            q = int(m.group(1) + m.group(2))
            p = m.group(3)
            if p and m.group(4) and self.q == q and self.parts and int(p + m.group(4)) == int(self.parts[0]) + 1:
                p = p + m.group(4)
            if q == self.q and p and self.parts and int(p) == int(self.parts[0]) + 1:
                pass
            elif q == self.q + 1 and (not p or int(p) == 1):
                pass
            elif q == self.q and p and not self.parts and int(p) == 1:
                pass
            else:
                return None
            parts = (str(int(p)),) if p else ()
            label = f'{q}.{int(p)}' if p else f'{q}'
        self.q, self.parts = q, parts
        return {'q': q, 'parts': parts, 'label': label}


def extract_paper(path, maths):
    """Returns units [{label, q, marks, regions, section}] and section rubrics."""
    import pdfplumber
    units, stream = [], []
    with pdfplumber.open(path) as pdf:
        dims = [(p.width, p.height) for p in pdf.pages]
        stopped = False
        for pi, page in enumerate(pdf.pages):
            if pi == 0 or stopped:
                continue
            gfx = graphics(page)
            for row in lines_of(page):
                if STOP.match(row['text']):
                    stopped = True
                    break
                stream.append((pi, row))
            stream.append((pi, {'gfx': gfx}))
    lab = Labeller(maths)
    current, start, section, sections = None, None, None, {}
    pending_mc = translate = None
    for idx, (pi, row) in enumerate(stream):
        if 'gfx' in row:
            continue
        text = row['text']
        if SECTION.match(text):
            section = text.split(':')[0].strip()[:9]
            sections.setdefault(section, {'rubric': '', 'questions': []})
        if section and CHOICE.search(text):
            sections[section]['rubric'] += ' ' + text
        got = lab.read(text, row['x0'])
        if got:
            current = got
            if section and got['q'] not in sections[section]['questions']:
                sections[section]['questions'].append(got['q'])
            pending_mc = None
        elif pending_mc is not None and OPTION.match(text) and row['x0'] > 60 and (
                not start or (all(spi == pi for spi, _ in start) and any(re.search(r'circle|Shade|Diagram|Figure', r['text'], re.I) for _, r in start))
                or (all(spi in (pi, pi - 1) for spi, _ in start) and len(start) <= 3 and not any(TARIFF.search(r['text']) for _, r in start)
                    and any(re.search(r'\bShade in\b', r['text']) for _, r in units[pending_mc]['rows']))):
            # A multiple-choice stem printed under the tariff ("Shade in the one correct answer. [1 mark] / In FPTP the...")
            # Options printed after a multiple-choice tariff (with any figure or instruction between) stay with it.
            units[pending_mc]['rows'].extend(start or [])
            units[pending_mc]['rows'].append((pi, row))
            start = None
            continue
        if ANSWER_FIELD.search(text) and not TARIFF.search(text):
            continue
        if RUBRIC.match(text) or FOOTER.match(text):
            if not TARIFF.search(text):
                continue
        if translate is not None and not got and not SECTION.match(text) and not CONTEXT.match(text) and not CHOICE.search(text):
            units[translate]['rows'].append((pi, row))   # sentences printed under "Translate ... [10 marks]"
            continue
        translate = None
        if not start and not got and not TARIFF.search(text) and len(text.split()) <= 5 and not CONTEXT.match(text):
            continue   # answer-field captions left from the previous part ("Objective 1", "Income after tax = £")
        if start is None:
            start = []
        start.append((pi, row))
        t = TARIFF.search(text)
        if t and current and not re.search(r'Total', text, re.I):
            units.append({'label': current['label'], 'q': current['q'], 'marks': int(t.group(1) or 1) * int(t.group(2)), 'rows': start,
                          'section': section})
            pending_mc = len(units) - 1 if not maths else None
            translate = len(units) - 1 if units[-1]['marks'] >= 5 and any(re.match(r'^(?:\d \d(?: \. \d)? )?Translate\b', r['text']) for _, r in start) else None
            start = None
    # Graphics above a band's first line on a page belong to it if nothing else is between.
    gfx_by_page = {pi: row['gfx'] for pi, row in stream if 'gfx' in row}
    prev_end = {}
    for u in units:
        bands = {}
        for pi, row in u['rows']:
            b = bands.setdefault(pi, [row['top'], row['bottom']])
            b[0], b[1] = min(b[0], row['top']), max(b[1], row['bottom'])
        regions = []
        pages = sorted(bands)
        for pi in pages:
            top, bottom = bands[pi]
            if pi != pages[-1]:
                # The unit continues overleaf: figures printed below its last line on this page are part of it.
                below = [gb for gt, gb in gfx_by_page.get(pi, []) if gt >= bottom - 2]
                if below:
                    bottom = max(bottom, max(below))
            floor = prev_end.get(pi, 45)
            for gt, gb in gfx_by_page.get(pi, []):
                if gt >= floor - 1 and gb <= top + 2 and gt < top:
                    top = min(top, gt)
                if pi != pages[-1] and top < gt < bottom and gb > bottom and gb - bottom < 400:
                    bottom = gb   # a figure starting inside the band (below the tariff is answer space)
            w, h = dims[pi]
            regions.append({'page': pi + 1, 'bbox': [round(15 / w, 5), round(max(40, top - 5) / h, 5),
                                                     round((w - 15) / w, 5), round(min(h - 40, bottom + 5) / h, 5)]})
            prev_end[pi] = bottom
        u['regions'] = regions
        del u['rows']
    # Disambiguate repeated labels (should not happen; keeps ids unique).
    seen = {}
    for u in units:
        n = seen.get(u['label'], 0)
        seen[u['label']] = n + 1
        if n:
            u['label'] += f'#{n}'
    return units, sections


def ms_patterns(label, maths, relaxed=False):
    if '#' in label:
        return None, None
    if maths:
        m = re.match(r'(\d+)((?:\([a-z]+\))*)$', label)
        q, rest = m.group(1), m.group(2)
        parts = re.findall(r'\(([a-z]+)\)', rest)
        body = r'\s?'.join([re.escape(q)] + [rf'\(\s?{p}\s?\)' for p in parts])
        # Maths schemes print the label alone in the first column (pdfplumber may join a mark code on the same line).
        tail = r'(?=\s*$|\s*\t|\s+(?:[MAB]\d|M\d?dep|B\d?ft|A\d?ft|SC\d|oe\b))'
        return (re.compile(rf'^(?:Q(?:u(?:estion)?)?\.?\s*)?{body}{tail}'),
                re.compile(rf'^(?:Q(?:u(?:estion)?)?\.?\s*)?{q}(?:\s?\(\s?[a-z]+\s?\))*{tail}'))
    q, _, p = label.partition('.')
    q = int(q)
    qre = rf'(?:0\s?{q}|{q})' if q >= 10 or relaxed else rf'0\s?{q}'
    qword = rf'(?:Qu(?:estion)?s?\.?\s*(?:0?{q})|{qre})'
    if p:
        part = re.compile(rf'^{qword}\s?(?:\.\s?|\s){p}(?!\d)')
    else:
        part = re.compile(rf'^{qword}(?![\d.]|\s\.?\s?\d(?!\d))')
    whole = re.compile(rf'^{qword}(?![\d])')
    return part, whole


def gapped(row, gap=9):
    """Line text with a tab where the printed gap is wide (a table column break)."""
    chars = [c for c in row.get('chars', []) if c['text'].strip()]
    if not chars:
        return row['text']
    out, prev = [], None
    for c in chars:
        if prev is not None:
            d = c['x0'] - prev['x1']
            out.append('\t' if d > gap else (' ' if d > 1.5 else ''))
        out.append(c['text'])
        prev = c
    return ''.join(out)


def scheme_lines(path, maths=False):
    """Scheme lines in reading order. A line in the first column of a table row carries the row's top
    (cell_top), because AQA centres the question number vertically in multi-line rows."""
    import pdfplumber
    stream, dims = [], []
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            dims.append((page.width, page.height))
            if pi < 2:
                continue
            rows = []
            try:
                for table in page.find_tables():
                    rows += [r.bbox for r in table.rows if r.bbox[0] < 130]
            except Exception:  # noqa: BLE001
                rows = []
            for row in page.extract_text_lines():
                if 40 < row['top'] < page.height - 40 and not MS_HEAD.match(row['text'].strip()):
                    cell = None
                    if row['x0'] < 130:
                        cell = [r for r in rows if r[1] - 1 <= row['top'] <= r[3] and r[3] - r[1] < page.height * 0.8]
                        if cell:
                            row = dict(row, cell_top=min(c[1] for c in cell))
                    if maths and row['x0'] < 100:
                        row = dict(row, text=gapped(row))
                    if re.fullmatch(r'\d{1,2}', row['text'].strip()) and not (cell and row['x0'] < 100):
                        continue   # page numbers; a bare question number in a table's first column is a label
                    stream.append((pi, row))
    # "5 / cont" in the first column marks a continued row, not the start of question 5's scheme.
    keep = []
    for i, (pi, row) in enumerate(stream):
        nxt = next(((q, r) for q, r in stream[i + 1:i + 6] if r['x0'] < 130), None)
        if nxt and nxt[0] == pi and re.match(r'^cont(?:inued|\.|d)?\b', nxt[1]['text'].strip(), re.I) and nxt[1]['top'] - row['bottom'] < 15:
            continue
        keep.append((pi, row))
    return keep, dims


def regions_between(stream, dims, a, b):
    bands = {}
    end_page, end_top = (stream[b][0], stream[b][1].get('cell_top')) if b < len(stream) else (None, None)
    if end_top is not None and a < len(stream) and stream[a][0] == end_page and end_top <= stream[a][1]['top'] + 1:
        end_top = stream[b][1]['top']   # the table reader merged both rows: stop at the next label's own line
    for pi, row in stream[a:b]:
        if MS_END.match(row['text']):
            break
        if end_top is not None and pi == end_page and row['top'] >= end_top - 1:
            continue   # the next row's lines printed above its centred label
        box = bands.setdefault(pi, [row['top'], row['bottom']])
        box[0], box[1] = min(box[0], row['top']), max(box[1], row['bottom'])
    first = stream[a][1].get('cell_top') if a < len(stream) else None
    if first is not None and stream[a][0] in bands:
        bands[stream[a][0]][0] = min(bands[stream[a][0]][0], first + 6)
    out = []
    for pi in sorted(bands):
        w, h = dims[pi]
        top, bottom = bands[pi]
        out.append({'page': pi + 1, 'bbox': [round(15 / w, 5), round(max(30, top - 6) / h, 5), round((w - 15) / w, 5),
                                             round(min(h - 30, bottom + 6) / h, 5)]})
    return out


def best_chain(stream, patterns):
    """Longest chain of labels found in paper order at increasing scheme lines (labels may be missing).
    Returns {label index: line index}. Later starts win ties, so early grid or index pages lose."""
    cands = [[i for i, (_, row) in enumerate(stream) if pat and row['x0'] < 130 and pat.match(row['text'].strip())]
             for pat in patterns]
    best = {}   # line index -> (length, chain) of a chain ending there
    top = (0, ())
    for k, lines in enumerate(cands):
        new = {}
        for i in lines:
            prev = max(((n, c) for j, (n, c) in best.items() if j < i), default=(0, ()), key=lambda x: (x[0], x[1][-1][1] if x[1] else -1))
            new[i] = (prev[0] + 1, prev[1] + ((k, i),))
        for i, v in new.items():
            if v[0] > best.get(i, (0,))[0]:
                best[i] = v
        for v in new.values():
            if v[0] > top[0] or (v[0] == top[0] and v[1][-1][1] > top[1][-1][1]):
                top = v
    return dict(top[1])


def extract_scheme(path, units, maths):
    stream, dims = scheme_lines(path, maths)
    return scheme_from(stream, dims, units, maths, False) or (None if maths else scheme_from(stream, dims, units, maths, True))


def scheme_from(stream, dims, units, maths, relaxed):
    labels = [u['label'] for u in units]
    pats = [ms_patterns(l, maths, relaxed) for l in labels]
    found = best_chain(stream, [p for p, _ in pats])
    out = {}
    lead = min(found) if found else 0
    if found and lead and all(u['marks'] == 1 for u in units[:lead]) and len(found) >= 0.6 * (len(labels) - lead):
        # Multiple-choice keys printed as a grid ("KEY LIST") that the label reader cannot split: the
        # whole grid is each multiple-choice unit's scheme.
        first = found[lead]
        keys = [i for i in range(first) if re.match(r'^(KEY LIST|Answer key|Key list|Multiple[- ]choice (?:answers|key))', stream[i][1]['text'], re.I)]
        if keys:
            grid = regions_between(stream, dims, keys[-1], first)
            for u in units[:lead]:
                out[u['label']] = ('shared', grid)
            found[0] = first   # the later loop then treats unit 0 as found; its entry is replaced below
    if 0 in found and len(found) >= 0.6 * len(labels):
        qs_all = sorted({u['q'] for u in units})
        whole = {x: ms_patterns(str(x), maths, relaxed)[1] for x in qs_all}
        starts = sorted(found.values())
        for k, label in enumerate(labels):
            j = max(i for i in found if i <= k)
            a = found[j]
            nxt = [v for v in starts if v > a]
            end = nxt[0] if nxt else len(stream)
            if label in out and k < lead:
                continue
            scope = 'part' if j == k else 'shared'
            q = units[k]['q']
            if j != k and q != units[j]['q']:
                own = whole[q]
                hit = next((i for i in range(a + 1, end) if stream[i][1]['x0'] < 130 and own and own.match(stream[i][1]['text'].strip())), None)
                if hit is not None:
                    a, scope = hit, 'question'
                else:
                    out = None    # never show another question's scheme: try the question-level reading
                    break
            later = [whole[x] for x in qs_all if x > q and whole[x]]
            cut = next((i for i in range(a + 1, end) if stream[i][1]['x0'] < 130 and any(w.match(stream[i][1]['text'].strip()) for w in later)), None)
            if cut is not None:
                end = cut
            out[label] = (scope, regions_between(stream, dims, a, end))
            if j != k and units[k]['marks'] == 1 and not maths:
                # Answer grids print a second column of multiple-choice keys mid-line ("01 D ... 06 A").
                q = units[k]['q']
                grid = re.compile(rf'(?:^|\s)(?:0\s?{q}|{q})\s?(?:\.\s?\d\s)?\s*[A-D](?:\s|$)' if q >= 10 else rf'(?:^|\s)0\s?{q}\s+[A-D](?:\s|$)')
                hits = [i for i, (_, row) in enumerate(stream) if grid.search(row['text'])]
                if len(hits) == 1:
                    a = b = hits[0]
                    pg, top = stream[a][0], stream[a][1]['top']
                    while a > 0 and stream[a - 1][0] == pg and top - stream[a - 1][1]['top'] < 16:
                        a -= 1
                    while b + 1 < len(stream) and stream[b + 1][0] == pg and stream[b + 1][1]['top'] - top < 16:
                        b += 1
                    out[label] = ('part', regions_between(stream, dims, a, b + 1))
        if out is not None:
            return out
    # Question-level fallback.
    qs = []
    for u in units:
        if u['q'] not in qs:
            qs.append(u['q'])
    qfound = best_chain(stream, [ms_patterns(str(q), maths, relaxed)[1] for q in qs])
    if 0 not in qfound or len(qfound) < 0.8 * len(qs):
        return None
    qstarts = sorted(qfound.values())
    qreg = {}
    for k, q in enumerate(qs):
        j = max(i for i in qfound if i <= k)
        a = qfound[j]
        nxt = [v for v in qstarts if v > a]
        qreg[q] = regions_between(stream, dims, a, nxt[0] if nxt else len(stream))
    out = {}
    for u in units:
        out[u['label']] = ('question', qreg[u['q']])
    return out


def choices(units, sections, total):
    """Returns (groups as lists of unit-label lists, choose counts) so the marks reconcile, or None."""
    allm = sum(u['marks'] for u in units)
    if allm == total:
        return [], []
    groups, choose = [], []
    for name, sec in sections.items():
        rub = sec['rubric']
        if not rub:
            continue
        parts = re.findall(r'answer either part (\d+\.\d+) or (?:part )?(\d+\.\d+)', rub, re.I)
        if parts and len(sec['questions']) > 1:
            # One set text per question, each with a choice of final part (AQA Drama Section B): an option is
            # one question's compulsory parts plus one of its alternatives.
            norm = lambda x: '.'.join(str(int(v)) for v in x.split('.'))
            alts = {norm(x): norm(y) for x, y in dict.fromkeys(parts)}
            alts.update({y: x for x, y in list(alts.items())})
            options = []
            for q in sec['questions']:
                labels = [u['label'] for u in units if u['q'] == q]
                base = [l for l in labels if l not in alts]
                picks = [l for l in labels if l in alts]
                options += [base + [l] for l in picks] or [base]
            groups.append(options)
            choose.append(1)
            continue
        alt = re.findall(r'Question (\d+\.\d+) or (?:Question )?(\d+\.\d+)', rub)
        if alt:
            for x, y in dict.fromkeys(alt):
                groups.append([[x], [y]])
                choose.append(1)
            continue
        if len(sec['questions']) < 2:
            continue
        n = 2 if re.search(r'\bAnswer (?:two|2)\b', rub, re.I) else 1
        qs = sec['questions']
        m = re.search(r'Answer Question (\d+) and either', rub, re.I)
        if m:
            qs = [q for q in qs if q != int(m.group(1))]
        groups.append([[u['label'] for u in units if u['q'] == q] for q in qs])
        choose.append(n)
    if not groups:
        # Whole-paper "Answer one question" rubric on the cover (AQA English Literature adapted papers 1M/1N/1P):
        # accepted only when every question alone carries the paper total.
        qs = list(dict.fromkeys(u['q'] for u in units))
        if len(qs) > 1 and all(sum(u['marks'] for u in units if u['q'] == q) == total for q in qs):
            return [[[u['label'] for u in units if u['q'] == q] for q in qs]], [1]
        return None
    marks = {u['label']: u['marks'] for u in units}
    counted = allm
    for g, n in zip(groups, choose):
        sums = sorted((sum(marks[l] for l in opt) for opt in g), reverse=True)
        counted -= sum(marks[l] for l in {l for opt in g for l in opt}) - sum(sums[:n])   # options may share parts
    return (groups, choose) if counted == total else None


def difficulty(m):
    return 'easy' if m <= 2 else 'medium' if m <= 8 else 'hard'


def render(pdf_path, regions, scale=1.6):
    import pypdfium2 as pdfium
    from PIL import Image
    doc = pdfium.PdfDocument(pdf_path)
    pieces = []
    for r in regions:
        im = doc[r['page'] - 1].render(scale=scale).to_pil().convert('L')
        l, t, rr, b = r['bbox']
        piece = im.crop((round(l * im.width), round(t * im.height), round(rr * im.width), round(b * im.height)))
        # The 8702/1 specimen prints its landscape level grids sideways.
        pieces.append(piece.transpose(Image.Transpose.ROTATE_270) if r.get('rotate_clockwise') == 90 else piece)
    canvas = Image.new('L', (max(p.width for p in pieces), sum(p.height for p in pieces) + 12 * (len(pieces) - 1)), 255)
    y = 0
    for p in pieces:
        canvas.paste(p, (0, y))
        y += p.height + 12
    buf = io.BytesIO()
    canvas.save(buf, 'WEBP', lossless=True)
    return buf.getvalue()


def slug_of(sid):
    parts = sid.split('_')
    return ('aqa' + ''.join(parts[1:-1])).lower().replace('alevel', 'al')


def build_paper(paper, sources, spec_points, subject, write):
    code = paper['spec_code']
    maths = code in MATHS
    qp = sources / Path(paper['full_paper_pdf_url']).name
    ms = sources / Path(paper.get('full_mark_scheme_pdf_url') or 'missing').name
    if not ms.exists():
        return None, 'no mark scheme'
    try:
        units, sections = extract_paper(qp, maths)
    except Exception as e:  # noqa: BLE001
        return None, f'question paper unreadable: {e}'
    if not units:
        return None, 'no tariffs found'
    got = choices(units, sections, paper['total_marks'])
    if got is None:
        return None, f"marks {sum(u['marks'] for u in units)} do not reconcile to {paper['total_marks']}"
    literature = None
    if code == '8702':
        sys.path.insert(0, str(REPO))
        from tools.boards.aqa import literature_review as literature
    if literature and paper['paper_id'] in literature.REVIEW:
        schemes = literature.reviewed_schemes(paper['paper_id'], qp, ms, units)
    else:
        try:
            schemes = extract_scheme(ms, units, maths)
        except Exception as e:  # noqa: BLE001
            return None, f'mark scheme unreadable: {e}'
    if not schemes:
        return None, 'mark scheme labels not found'
    if any(not schemes.get(u['label'], (None, []))[1] for u in units):
        return None, 'empty mark scheme crop'
    pid = paper['paper_id']
    point = spec_points.get(paper['paper_code'])
    languages = None
    if code in ('8652', '8662', '8692'):
        sys.path.insert(0, str(REPO))
        from tools.boards.aqa import language_samples as languages
        if pid in languages.REVIEW:
            # Component placeholders have been retired in these courses.
            point = next(iter(languages.REVIEW[pid]['units'].values()))['points'][0]
    if not point:
        return None, f"no spec point for component {paper['paper_code']}"
    slug = slug_of(subject['subject_id'])
    ids = {}
    questions, assets = [], {}
    per_min = paper['duration_minutes'] / paper['total_marks']
    resources = [{'label': r['label'].replace(' (PDF)', ''), 'url': r['url']} for r in paper.get('assessment_resources', [])
                 if r.get('url', '').startswith('https://') and r.get('kind') in ('insert', 'source_booklet', 'pre_release', 'resource', 'listening_audio')]
    for n, u in enumerate(units):
        safe = re.sub(r'[^0-9A-Za-z]+', '_', u['label']).strip('_').upper()
        qn = f"Q{u['q']:02d}"
        qid = f"{pid}_{qn}_P{n + 1:02d}"
        ids[u['label']] = qid
        scope, sregions = schemes[u['label']]
        if write and not (languages and pid in languages.REVIEW):
            qimg = render(qp, u['regions'])
            simg = render(ms, sregions)
            assets[f'{qid[len(pid) + 1:]}.webp'] = qimg
            assets[f'{qid[len(pid) + 1:]}_scheme.webp'] = simg
        q = {
            'question_id': qid, 'parent_question_id': f'{pid}_{qn}', 'source_type': paper['paper_type'],
            'is_sample': bool(paper.get('is_sample')), 'paper_id': pid, 'subject_id': subject['subject_id'], 'board': 'AQA',
            'level': subject['level'], 'subject': subject['subject'], 'spec_code': code, 'qualification_code': code,
            'is_as': False, 'is_official_sample': bool(paper.get('is_official_sample')),
            'subject_category': subject.get('subject_category'), 'year': paper.get('year'), 'series': paper.get('series'),
            'component': paper['paper_code'], 'question_number': str(u['q']), 'part_label': u['label'], 'marks': u['marks'],
            'estimated_minutes': max(1, round(u['marks'] * per_min)), 'difficulty': difficulty(u['marks']),
            'primary_spec_points': [point], 'crossover_spec_points': [],
            'include_in_custom_pool': True, 'extended_response': u['marks'] >= 9,
            'content': {'question_html': '', 'question_image_url': f"assets/{slug}/{pid}/{qid[len(pid) + 1:]}.webp",
                        'mark_scheme_html': '', 'mark_scheme_image_url': f"assets/{slug}/{pid}/{qid[len(pid) + 1:]}_scheme.webp"},
            'scheme_scope': scope,
            'context': {'official_resources': resources} if resources else {},
            'provenance': {'extractor': VERSION, 'question_paper_sha256': sha(qp.read_bytes()), 'mark_scheme_sha256': sha(ms.read_bytes()),
                           'question_regions': u['regions'], 'scheme_regions': sregions},
        }
        if u.get('section'):
            q['section'] = u['section']
        questions.append(q)
    groups, choose = got
    pk = dict(paper)
    pk.update({'resources_only': False, 'question_ids': [q['question_id'] for q in questions],
               'choice_groups': [[[ids[l] for l in opt] for opt in g] for g in groups], 'choice_choose': choose})
    pk.pop('catalogue_verified', None)
    if literature and pid in literature.REVIEW:
        literature.apply(pk, questions)
    if languages and pid in languages.REVIEW:
        languages.apply(pk, questions, assets, qp, ms, draw=write)
    if code == '8136':
        sys.path.insert(0, str(REPO))
        from tools.boards.aqa import economics_rows
        economics_rows.apply(pid, questions, assets, qp, ms, render, draw=write)
    if code == '8382' and write:
        sys.path.insert(0, str(REPO))
        from tools.boards.aqa import statistics_review
        statistics_review.apply(pk, questions, assets, sources, render)
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from tools.boards.common import printed_context, stimulus_review
    if code == '8261':
        from tools.boards.aqa import drama_rows
        drama_rows.apply(pk, questions, assets, qp, ms, write)
    if code in ('8136', '8261'):
        from tools.boards.common import table_rows
        review = table_rows.review('aqa-figures').get(pid)
        if review and review['booklet']['url'] != pk['full_paper_pdf_url']:
            raise ValueError(f'{pid}: recheck the source of the shared material')
        table_rows.apply('aqa-figures', pid, questions, assets if write else {}, qp, ms)
    if code in ('8136', '8236'):
        from tools.boards.common import table_rows
        table_rows.apply('aqa-writing', pid, questions, assets if write else {}, qp, ms)
    if code in ('8365', '8552', '8572'):
        from tools.boards.common import table_rows
        table_rows.apply(code, pid, questions, assets if write else {}, qp, ms)
    printed_context.apply(pid, questions)
    stimulus_review.apply(pk, questions)
    return {'paper': pk, 'questions': questions, 'assets': assets, 'slug': slug}, 'ok'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('codes', nargs='+')
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--report', type=Path)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--min-share', type=float, default=0.0, help='skip a subject when fewer papers import')
    a = ap.parse_args()
    quals = json.loads(QUALS.read_text())
    quals.update({c: v for c, v in EXTRA.items() if c not in quals})
    subjects = json.loads((REPO / 'data/subjects.json').read_text())
    index_path = REPO / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report = json.loads(a.report.read_text()) if a.report and a.report.exists() else {}
    rebuilt = False
    for code in a.codes:
        sid = quals[code]['sid']
        subject = next(s for s in subjects if s['subject_id'] == sid)
        spec = json.loads((REPO / f'data/specs/{sid}.json').read_text())
        spec_points = {p['code']: p['id'] for sec in spec['sections'] for t in sec['topics'] for p in t['points']}
        papers_path = REPO / f'data/papers/{sid}.json'
        papers = json.loads(papers_path.read_text())
        if code in ('8652', '8662', '8692') and not any(p['paper_code'] in spec_points for p in papers):
            # Partial source caches must never remove other tiers from the index.
            sys.path.insert(0, str(REPO))
            from tools.boards.aqa import language_samples
            done = language_samples.replay(a.sources, a.write, code, available_only=True)
            report[code] = {'subject_id': sid, 'reviewed_replays': done, 'papers': len(papers)}
            continue
        if code == '7272':
            sys.path.insert(0, str(REPO))
            from tools.boards.aqa import music_scores
            done = music_scores.replay(a.sources, a.write, available_only=True)
            report[code] = {'subject_id': sid, 'reviewed_replays': done, 'papers': len(papers)}
            continue
        if code == '8382' and not any(p['paper_code'] in spec_points for p in papers):
            # After topic tagging there are no component placeholder points. Running the
            # old classifier here would import zero papers or discard the reviewed work.
            sys.path.insert(0, str(REPO))
            from tools.boards.aqa import statistics_review
            done = statistics_review.replay(a.sources, a.write, available_only=True)
            report[code] = {'subject_id': sid, 'reviewed_replays': done, 'papers': len(papers)}
            continue
        results, rows = [], {}
        for paper in papers:
            res, why = build_paper(paper, a.sources, spec_points, subject, a.write)
            rows[paper['paper_id']] = why if res is None else f"ok {len(res['questions'])} units" + (' (choices)' if res['paper']['choice_groups'] else '')
            if res:
                results.append(res)
        report[code] = {'subject_id': sid, 'imported': len(results), 'papers': len(papers), 'detail': rows}
        print(f"{code} {sid}: {len(results)}/{len(papers)} papers, {sum(len(r['questions']) for r in results)} units")
        if not a.write or not results or len(results) < a.min_share * len(papers):
            continue
        rebuilt = True
        slug = results[0]['slug']
        packdir = REPO / 'data/packs' / slug
        packdir.mkdir(parents=True, exist_ok=True)
        done = {r['paper']['paper_id'] for r in results}
        index['packs'] = [e for e in index['packs'] if not e['file'].startswith(f'{slug}/')]
        for r in results:
            pid = r['paper']['paper_id']
            signature = sha(json.dumps([r['paper'], r['questions']], sort_keys=True).encode() + VERSION.encode())
            pack = {'pack_id': pid.lower(), 'papers': [r['paper']], 'questions': r['questions'], 'build_signature': signature}
            (packdir / f'{pid}.json').write_text(json.dumps(pack, ensure_ascii=False, indent=1) + '\n')
            catalogue = {'format': 'lossless-webp-catalogue-v1', 'paper_id': pid,
                         'assets': {k: {'sha256': sha(v), 'base64': base64.b64encode(v).decode()} for k, v in sorted(r['assets'].items())}}
            out = REPO / f'data/{slug}-assets/{pid}.json'
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(catalogue, separators=(',', ':')) + '\n')
            index['packs'].append({'file': f'{slug}/{pid}.json', 'subject_id': sid})
        for p in papers:
            if p['paper_id'] in done:
                p['resources_only'] = False
                p['question_ids'] = []
        papers_path.write_text(json.dumps(papers, ensure_ascii=False, indent=2) + '\n')
        subject['practice_modes'] = ['picker', 'timed_test']
    if a.write and rebuilt:
        index_path.write_text(json.dumps(index, indent=2) + '\n')
        (REPO / 'data/subjects.json').write_text(json.dumps(subjects, ensure_ascii=False, indent=2) + '\n')
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    sys.exit(main())
