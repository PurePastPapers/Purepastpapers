"""Locate questions, parts and tariffs in Pearson Edexcel A level question papers and
the matching rows of their mark schemes. Coordinates are normalised page fractions."""
import re
import fitz

QNUM = re.compile(r'^(\d{1,2})$')
PART = re.compile(r'^\(([a-h])\)$')
SUB = re.compile(r'^\((i{1,3}|iv|v|vi)\)$')
TARIFF = re.compile(r'^\((\d{1,2})\)$')
TOTAL = re.compile(r'\(\s*Total\s+for\s+Question\s+(\d{1,2})\s*[=:]\s*(\d{1,3})\s*marks?\s*\)', re.I)
SECTION_TOTAL = re.compile(r'TOTAL\s+FOR\s+(SECTION|PAPER)', re.I)
NOISE = re.compile(r'(DO NOT WRITE IN THIS AREA|^\*[A-Z0-9]+\*$|^Turn over$|^BLANK PAGE|^P\d{5}[A-Z]|©|^\d{1,2}$)', re.I)
DOTS = re.compile(r'^[.\s]{8,}$')
CHOICE = re.compile(r'\b(?:Answer|Choose)\s+(ONE|TWO|THREE|one|two|three)\b', re.I)
WORD_N = {'one': 1, 'two': 2, 'three': 3}


def lines(page):
    """Horizontal text lines (left-to-right), skipping rotated margin text."""
    out = []
    d = page.get_text('dict')
    W, H = page.rect.width, page.rect.height
    for block in d['blocks']:
        for line in block.get('lines', []):
            if abs(line['dir'][1]) > 0.1:
                continue
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            text = ' '.join(s['text'].strip() for s in spans)
            x0 = min(s['bbox'][0] for s in spans) / W
            x1 = max(s['bbox'][2] for s in spans) / W
            y0 = min(s['bbox'][1] for s in spans) / H
            y1 = max(s['bbox'][3] for s in spans) / H
            first = spans[0]['text'].strip().split()[0] if spans[0]['text'].strip() else ''
            bold = bool(spans[0]['flags'] & 16) or 'Bold' in spans[0]['font']
            out.append({'text': text, 'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1, 'first': first, 'bold': bold,
                        'size': spans[0]['size'], 'spans': [(s['text'].strip(), s['bbox'][0] / W) for s in spans]})
    out.sort(key=lambda l: (round(l['y0'] * 400), l['x0']))
    # merge fragments that share a baseline
    merged = []
    for l in out:
        if merged and abs(merged[-1]['y0'] - l['y0']) < 0.004:
            m = merged[-1]
            m['text'] += ' ' + l['text']; m['x1'] = max(m['x1'], l['x1']); m['y1'] = max(m['y1'], l['y1'])
            m['spans'] += l['spans']
        else:
            merged.append(dict(l))
    return merged


def content(l):
    t = l['text'].strip()
    if DOTS.match(t) or NOISE.search(t) and not TOTAL.search(t):
        return False
    if l['y0'] > 0.955 or l['y1'] < 0.035:
        return False
    return True


def events(doc, first_page=1, last_page=None):
    """Ordered question-paper events: ('q', n) ('part', a) ('sub', i) ('tariff', m) ('total', n, m)
    ('choice', k) ('section', title), each with page index and line geometry."""
    last_page = len(doc) if last_page is None else last_page
    ev = []
    expect = 1
    for pi in range(first_page, last_page):
        page = doc[pi]
        for l in lines(page):
            if not content(l) and not re.fullmatch(r'\d{1,2}', l['first'] or ''):
                continue
            t = l['text'].strip()
            base = {'page': pi, 'y0': l['y0'], 'y1': l['y1'], 'x0': l['x0'], 'x1': l['x1'], 'text': t}
            if m := TOTAL.search(t):
                ev.append({**base, 'kind': 'total', 'q': int(m[1]), 'marks': int(m[2])}); continue
            if SECTION_TOTAL.search(t):
                ev.append({**base, 'kind': 'end'}); continue
            if re.match(r'^SECTION\s+[A-Z]\b', t):
                ev.append({**base, 'kind': 'section', 'title': t}); continue
            if m := CHOICE.search(t):
                if re.search(r'question|from', t, re.I):
                    ev.append({**base, 'kind': 'choice', 'n': WORD_N[m[1].lower()]})
            if re.match(r'^(EITHER|OR)\b', t):
                ev.append({**base, 'kind': t.split()[0].lower()})
            tokens = [s[0] for s in l['spans']]
            words = ' '.join(tokens).split()
            if not words:
                continue
            # question number at the left margin
            w0 = words[0]
            if w0 == 'Question' and len(words) == 2 and QNUM.match(words[1]) and int(words[1]) == expect and l['x0'] < 0.12:
                ev.append({**base, 'kind': 'q', 'n': expect}); expect += 1
                continue
            if (QNUM.match(w0) and l['x0'] < 0.12 and int(w0) == expect and l['y0'] < 0.9 and '*' not in t
                    and not (len(words) >= 3 and all(re.fullmatch(r'[-−–£$€]?[\d.,]+%?', w) for w in words[-2:])
                             and sum(w.isalpha() for w in words) < 6)):
                if len(words) > 1 or l['y0'] < 0.9:
                    ev.append({**base, 'kind': 'q', 'n': int(w0)}); expect += 1
                    words = words[1:]
                    if words and words[0] in ('EITHER', 'OR'):
                        ev.append({**base, 'kind': words[0].lower()}); words = words[1:]
            if len(words) > 1 and words[0] == str(expect - 1) and PART.match(words[1]) and l['x0'] < 0.12:
                words = words[1:]
            if words and (m := PART.match(words[0])) and l['x0'] < 0.3:
                ev.append({**base, 'kind': 'part', 'label': m[1]}); words = words[1:]
            if words and (m := SUB.match(words[0])) and l['x0'] < 0.35:
                ev.append({**base, 'kind': 'sub', 'label': m[1]}); words = words[1:]
            if words and (m := TARIFF.match(words[-1])) and l['x1'] > 0.75:
                ev.append({**base, 'kind': 'tariff', 'marks': int(m[1])})
            if content(l):
                ev.append({**base, 'kind': 'line'})
    return ev


def cover_info(doc):
    text = ' '.join(doc[0].get_text().split())
    total = re.search(r'total marks? for this paper (?:is|are) (\d+)', text, re.I)
    h = re.search(r'(?:Time:?\s*)?\b(\d)\s*hours?(?:\s*(\d+)\s*minutes)?', text, re.I)
    m = re.search(r'Time:?\s*(\d+)\s*minutes', text, re.I)
    minutes = int(h[1]) * 60 + int(h[2] or 0) if h else int(m[1]) if m else None
    return {'total': int(total[1]) if total else None, 'minutes': minutes, 'text': text}


def units(doc, first_page=1, last_page=None):
    """Leaf mark-bearing units with regions, first printing of each label only.
    Returns (units, question_totals, choice_groups, events); a choice group is
    {'n': k, 'members': [[unit keys of one option], ...]}."""
    ev = events(doc, first_page, last_page)
    out, qtot, seen = [], {}, set()
    q = part = sub = None
    q_start = part_start = None
    lead = None
    sections, markers = [], []
    pending = None
    for e in ev:
        k = e['kind']
        if k == 'section':
            sections.append({'n': None, 'qs': [], 'start': e})
            markers.append(('break', None, None)); pending = None
        elif k == 'choice' and sections and sections[-1]['n'] is None and not sections[-1]['qs']:
            sections[-1]['n'] = e['n']
        elif k in ('either', 'or'):
            pending = k
        elif k == 'q':
            q, part, sub = e['n'], None, None
            q_start = e; part_start = None; lead = e
            if sections:
                sections[-1]['qs'].append(q)
            if pending:
                markers.append((pending, q, None)); pending = None
        elif k == 'part':
            if (q, e['label']) in seen:
                lead = None; part = e['label']; pending = None; continue
            part, sub = e['label'], None
            part_start = e; lead = e
            if pending:
                markers.append((pending, q, part)); pending = None
        elif k == 'sub':
            if (q, part, e['label']) in seen:
                lead = None; continue
            sub = e['label']; lead = e
        elif k == 'tariff' and q is not None and lead is not None:
            key = (q, part, sub)
            seen.add(key); seen.add((q, part))
            out.append({'q': q, 'part': part, 'sub': sub, 'marks': e['marks'], 'start': lead,
                        'q_start': q_start, 'part_start': part_start if sub else None, 'end': e})
            lead = None
        elif k == 'line' and out and lead is None and out[-1]['q'] == q and out[-1]['end']['kind'] != 'stop':
            if e['page'] == out[-1]['end']['page'] and e['y0'] - out[-1]['end']['y1'] < 0.12:
                out[-1]['end'] = e
            else:
                out[-1]['end'] = {**out[-1]['end'], 'kind': 'stop'}
        elif k == 'total':
            qtot[e['q']] = e['marks']
            if q == e['q'] and not any(x['q'] == q for x in out) and q_start is not None:
                out.append({'q': q, 'part': None, 'sub': None, 'marks': e['marks'], 'start': q_start,
                            'q_start': q_start, 'part_start': None, 'end': e, 'whole': True})
            lead = None
    groups = []
    def members_q(qn):
        return [x for x in out if x['q'] == qn]
    for sec in sections:
        if sec['n'] and len(sec['qs']) > sec['n']:
            groups.append({'n': sec['n'], 'members': [members_q(qn) for qn in sec['qs']]})
    i = 0
    while i < len(markers):
        if markers[i][0] == 'either':
            j = i + 1
            opts = [markers[i]]
            while j < len(markers) and markers[j][0] == 'or':
                opts.append(markers[j]); j += 1
            if len(opts) > 1:
                if opts[0][2] is None:
                    mem = [members_q(o[1]) for o in opts]
                else:
                    mem = [[x for x in out if x['q'] == o[1] and x['part'] == o[2]] for o in opts]
                if not any(set(id(x) for m in g['members'] for x in m) >= set(id(x) for m in mem for x in m) for g in groups):
                    groups.append({'n': 1, 'members': mem})
            i = j
        else:
            i += 1
    return out, qtot, groups, ev


def scored(units_, groups):
    total = sum(u['marks'] for u in units_)
    for g in groups:
        sums = sorted((sum(u['marks'] for u in m) for m in g['members']), reverse=True)
        total -= sum(sums) - sum(sums[:g['n']])
    return total
