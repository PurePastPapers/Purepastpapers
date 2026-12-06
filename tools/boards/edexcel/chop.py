"""Source-coordinate chopper for Pearson (BTEC Nationals, Edexcel GCSE) and WJEC written papers.
(Shared with tools/boards/l3/chop.py.)

extract_paper(pdf, style) -> (units, info)
  style 'pearson': tariffs print as "(2)" on their own at the right margin, before the answer
  space; questions end "(Total for Question 3 = 7 marks)"; multiple-choice options follow the
  tariff. style 'wjec': tariffs print as "[6]" at the end of the last line of a part.
  Every tariff closes one scored unit, labelled by the current question/part/sub-part. The unit's
  crop runs from the first printed line after the previous unit's answer space (dotted lines,
  "Additional space" furniture) to its tariff (plus MCQ options); the question stem printed above
  part (a) is prepended to later parts as shared context. Crops are source pixels.
extract_scheme(pdf, units) -> {label: (scope, regions)} anchored on the mark scheme's own labels,
  falling back to the part or whole question where the scheme does not split it.
"""
import io
import re

import pdfplumber

LABEL = re.compile(r'^(?:(\d{1,2})\.?(?=[\s(]|$))?\s*(?:\(([a-z])\))?\s*(?:\(([ivx]{1,4})\))?(?=\s|$)')
TARIFF = {'pearson': re.compile(r'(?:^|\s)\((\d{1,2})\)$'), 'wjec': re.compile(r'\[(\d{1,2})\]$')}
TOTALQ = re.compile(r'\(?Total for Question (\d{1,2}) ?(?:=|is) ?(\d{1,3}) marks?\)?', re.I)
DOTS = re.compile(r'\.{8,}|_{6,}|^Additional space|^Examiner$|^only$|^Use this page|^If you answer|^Question number')
FURNITURE = re.compile(r'^(\*?P\d{4,6}\w*\*?|\d{1,2}|Turn over\.?|Examiner|only|Examiner only|DO NOT WRITE.*|BLANK PAGE.*|'
                       r'© ?WJEC CBAC Ltd\.?.*|\(?\d{4}U[A-Z0-9]{2}-\d\)?( Turn over\.?)?|\d{2}|\d{4}U[A-Z0-9]+|Answer ALL questions.*|'
                       r'Answer all questions\.?|Write your answers in the spaces provided\.?|You must write down all the stages in your working\.?|Answer ALL questions\. Write your answers in the spaces provided\.?|Answer all questions\. Write your answers in the spaces provided\.?|Some questions must be answered.*|answer, put a line through.*|'
                       r'\(?TOTAL FOR (?:SECTION [A-Z]|PAPER) ?= ?\d+ MARKS\)?|END OF (?:SECTION [A-Z]|PAPER|EXAMINATION)\.?|'
                       r'\(Total for Question \d+ ?(?:=|is) ?\d+ marks?\)|You are advised to spend.*|QUESTION \d+ BEGINS ON.*|Section [A-Z] ?[–-].*|SECTION [A-Z]:?.*)$', re.I)
STOP = re.compile(r'^(END OF PAPER|END OF EXAMINATION|TOTAL FOR PAPER|Additional page|Question number Additional)', re.I)
OPTION = re.compile(r'^[A-E](\s+\S|$)')
MS_TRIM = re.compile(r'^(Question\b.*|[Nn]umber\b.*|Total (for question \d+ ?= ?)?\d+ marks?|BTEC Mark Scheme.*|Owner:.*|Issue \d+|DCL\d|Page \d+ of \d+.*|\d{1,2}|© ?WJEC.*|Additional Mark|Guidance)$', re.I)
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
MS_END = re.compile(r'^(END OF (MARK SCHEME|PAPER)|Pearson Education Limited\b|Assessment Objectives? grid|Section [A-Z]: Assessment|'
                    r'Levels-based mark scheme|Unit \d+ ?: Assessment Grid)', re.I)


def lines_of(page):
    # coordinates are made relative to the crop box, which is what renderers show
    cx0, ct, cx1, cb = getattr(page, 'cropbox', None) or page.bbox
    W, H = cx1 - cx0, cb - ct
    words = []
    for w in page.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=['upright']):
        w = {**w, 'x0': w['x0'] - cx0, 'x1': w['x1'] - cx0, 'top': w['top'] - ct, 'bottom': w['bottom'] - ct}
        if w['upright'] and 30 < w['x0'] and w['x1'] < W - 30 and 30 < w['top'] and w['bottom'] < H - 28:
            words.append(w)
    rows = []
    for w in sorted(words, key=lambda w: (round(w['top']), w['x0'])):
        if rows and abs(rows[-1]['top'] - w['top']) < 3:
            rows[-1]['words'].append(w)
        else:
            rows.append({'top': w['top'], 'words': [w]})
    for r in rows:
        r['words'].sort(key=lambda w: w['x0'])
        r['text'] = re.sub(r'\s+', ' ', ' '.join(w['text'] for w in r['words'])).strip()
        r['bottom'] = max(w['bottom'] for w in r['words'])
        r['x0'] = r['words'][0]['x0']
        r['x1'] = r['words'][-1]['x1']
        r['W'], r['H'] = W, H
    return rows


def parse_label(text, state, x0, width, strict=True, last_q=None):
    """Return (q, part, sub) if text starts with a label continuing state, else None."""
    if x0 > 0.3 * width:
        return None
    text = re.sub(r'^\*\s*', '', text)  # Pearson stars questions that assess written communication
    m2 = re.match(r'^(\d) (\d)(?=[\s(]|$)', text)
    if m2 and int(m2.group(1) + m2.group(2)) == state[0] + 1:
        text = m2.group(1) + m2.group(2) + text[3:]  # "1 2" is question 12 printed digit by digit
    m = LABEL.match(text)
    if not m or not any(m.groups()):
        return None
    q, part, sub = m.groups()
    cq, cpart, csub = state
    rest = text[m.end():].strip()
    if rest and not re.match(r'[A-Za-z‘’\'"“(•▪●\-–]', rest):
        return None  # a table row such as "(i) 2 900 1 150", not a part label
    if q is not None:
        if x0 > 0.18 * width:
            return None
        if strict and not part and not sub and rest[:1].islower():
            return None  # "2 red beads" inside a stem is a number, not question 2
        q = int(q)
        if not strict and q == 1 and cq == last_q and part in (None, 'a'):
            cq = 0  # schemes often summarise every question before the full marking
        if not (q == cq + 1 or (q == cq and (part or sub) and not strict)) and not (cq == 0 and q == 1):
            return None
        if q == cq + 1 or cq == 0:
            if part and part not in ('a', 'i') or sub and not part and sub != 'i':
                return None
            if part == 'i' and not sub:
                part, sub = None, 'i'
            return (q, part, sub)
    q = cq if q is None else q
    if q == 0:
        return None
    if part:
        # "(i)" after part (h) is part i; otherwise a sub-part numeral.
        if part in ('i', 'v', 'x') and sub is None and cpart != chr(ord(part) - 1):
            part, sub = None, part
    if part:
        exp = 'a' if cpart is None else chr(ord(cpart) + 1)
        if part == cpart and sub:
            pass
        elif part != exp:
            return None
        if sub and sub != 'i' and part != cpart:
            return None
        return (q, part, sub)
    if sub:
        exp = 'i' if csub is None else (ROMAN[ROMAN.index(csub) + 1] if csub in ROMAN[:-1] else None)
        if sub != exp:
            return None
        return (q, cpart, sub)
    return None


def label_str(q, part, sub):
    return f"{q}{f'({part})' if part else ''}{f'({sub})' if sub else ''}"


def regions_of(rows, pad=4):
    out = {}
    for r in rows:
        p = r['page']
        t, b = r['top'] - pad, r['bottom'] + pad
        if p in out:
            out[p] = (min(out[p][0], t), max(out[p][1], b), r['W'], r['H'])
        else:
            out[p] = (t, b, r['W'], r['H'])
    return [{'page': p, 'bbox': [0.04, round(max(0, t) / H, 6), 0.96, round(min(H, b) / H, 6)]}
            for p, (t, b, W, H) in sorted(out.items())]


def all_lines(pdf, start_page=1):
    rows = []
    for i, page in enumerate(pdf.pages):
        if i < start_page:
            continue
        for r in lines_of(page):
            r['page'] = i + 1
            rows.append(r)
    return rows


def cover_info(pdf):
    text = '\n'.join((p.extract_text() or '') for p in pdf.pages[:1])
    minutes = None
    m = re.search(r'(\d) hours?(?: (\d{1,2}) minutes)?', text)
    if m:
        minutes = int(m.group(1)) * 60 + int(m.group(2) or 0)
    else:
        m = re.search(r'(\d{2,3}) minutes', text)
        minutes = int(m.group(1)) if m else None
    total = None
    for pat in (r'total (?:number of )?marks? for this (?:paper|exam|section) is (\d+)', r'\bTotal (\d{2,3})\b',
                r'TOTAL FOR PAPER ?= ?(\d+)'):
        m = re.search(pat, text, re.I)
        if m:
            total = int(m.group(1))
            break
    return {'minutes': minutes, 'total': total, 'cover': text}


def extract_paper(path, style):
    tariff = TARIFF[style]
    with pdfplumber.open(path) as pdf:
        info = cover_info(pdf)
        rows = all_lines(pdf)
        alltext = '\n'.join(r['text'] for r in rows)
    m = re.findall(r'TOTAL FOR PAPER ?= ?(\d+) MARKS', alltext, re.I)
    if m:
        info['paper_total'] = int(m[-1])
    qtotals = {int(a): int(b) for a, b in TOTALQ.findall(alltext)}
    units, state, pending, stems, leads, section = [], (0, None, None), [], {}, {}, None
    rows_since_label = 0
    after_answer = False

    def emit(marks, body, mcq, since):
        if units and units[-1]['label'] == label_str(*state) and since == 0 and not mcq:
            # several tariffs under one label (a table of cells): one unit
            units[-1]['marks'] += marks
            units[-1]['regions'] = regions_of(units[-1]['rows'] + body)
            units[-1]['rows'] += body
            return
        stem = stems.get(state[0]) or []
        first = not units or units[-1]['q'] != state[0]
        regs = regions_of(body)
        lead = leads.get((state[0], state[1])) or []
        if lead and state[2] not in (None, 'i'):
            regs = regions_of(lead) + regs
        if stem and not first:
            regs = regions_of(stem) + regs
        units.append({'q': state[0], 'part': state[1], 'sub': state[2], 'label': label_str(*state), 'marks': marks,
                      'regions': regs, 'section': section, 'mcq': mcq, 'rows': list(body),
                      'text': ' '.join(x['text'] for x in body)})

    i = 0
    while i < len(rows):
        r = rows[i]
        text = r['text']
        if STOP.match(text):
            break
        tq = TOTALQ.search(text)
        if tq and int(tq.group(1)) == state[0]:
            have = sum(u['marks'] for u in units if u['q'] == state[0])
            if have < int(tq.group(2)) and pending:
                emit(int(tq.group(2)) - have, pending, False, 1)
            pending, after_answer = [], False
            i += 1
            continue
        if re.match(r'^SECTION [A-Z]\b', text, re.I):
            section = text.split(':')[0].title()
            pending = []
            i += 1
            continue
        if DOTS.search(text):
            after_answer = True
            i += 1
            continue
        lab = None if FURNITURE.match(text) else parse_label(text, state, r['x0'], r['W'])
        if after_answer and (lab or not FURNITURE.match(text)) and not re.fullmatch(r'\(\d{1,2}\)', text):
            # answer space before this part's tariff ("Strength ....... Weakness ......") keeps the part's own lines
            if lab or not rows_since_label:
                pending = []
            after_answer = False
        if lab:
            if lab[0] != state[0]:
                stems[lab[0]] = None
            pending.append(r)
            if lab[2] == 'i' and lab[1] and (lab[0], lab[1]) not in leads:
                # lines from the part label to its first sub-part label
                k = max((n for n, x in enumerate(pending[:-1]) if parse_label(x['text'], (lab[0], None, None), x['x0'], x['W']) or
                         re.match(r'^\(' + lab[1] + r'\)', x['text'])), default=None)
                leads[(lab[0], lab[1])] = pending[k:-1] if k is not None else []
            if (lab[1] or lab[2]) and stems.get(lab[0]) is None:
                # stem = lines of this question before its first part label (excluding the label line itself)
                qrows = [x for x in pending[:-1]]
                first = lab[1] == 'a' or (lab[1] is None and lab[2] == 'i')
                stems[lab[0]] = qrows if (first and len(pending) > 1) else []
            state = lab
            rows_since_label = 1
            i += 1
        elif FURNITURE.match(text):
            i += 1
            continue
        else:
            pending.append(r)
            i += 1
        t = tariff.search(text)
        if t and state[0]:
            body, j = list(pending), i
            # multiple-choice options printed after a Pearson tariff stay with the part
            while style == 'pearson' and j < len(rows) and OPTION.match(rows[j]['text']):
                body.append(rows[j])
                j += 1
            mcq = j > i
            i = j
            emit(int(t.group(1)), body, mcq, rows_since_label)
            pending, rows_since_label = [], 0
    return units, {**info, 'qtotals': qtotals}


def extract_scheme(path, units):
    """Scheme crops per unit label. Numbered guidance ("1 All candidates must ...") can run the
    label sequence past the real question 1, so later starts at a "1 (a)" or "1" row are also tried."""
    with pdfplumber.open(path) as pdf:
        rows = all_lines(pdf, start_page=0)
    starts = [0] + [k for k, r in enumerate(rows) if k and r['x0'] < 0.18 * r['W']
                    and re.match(r'^(?:Question\s*(?:Number\s*)?)?(?:Q\s*0?)?1\s*(?:\(a\)|\(i\))?(?:\s|$)', r['text'])]
    best = None
    for k in starts[:12]:
        out = _scheme_from(rows[k:], units)
        if best is None or len(out) > len(best):
            best = out
        if len(best) == len(units):
            break
    return best


def _scheme_from(rows, units):
    # candidate anchors: (row index, label) using a lenient state machine
    cands, state, ends = [], (0, None, None), []
    end = len(rows)
    for k, r in enumerate(rows):
        text = re.sub(r'^Question\s*(Number\s*)?', '', r['text']).strip()
        text = re.sub(r'^Q\s*0*(?=\d)', '', text)  # "Q01 (a)"
        if MS_END.match(text):
            ends.append(k)
            continue
        lab = parse_label(text, state, r['x0'], r['W'], strict=False, last_q=max(u['q'] for u in units))
        if lab is None and state[0]:
            # schemes repeat the question number on each row ("1 (b)(i)")
            m = re.match(r'^(\d{1,2})\s*\(([a-z])\)\s*(?:\(([ivx]+)\))?(?=\s|$)', text)
            if m and int(m.group(1)) == state[0]:
                lab = (state[0], m.group(2), m.group(3))
        if lab:
            state = lab
            cands.append((k, label_str(*lab)))
    # a unit printed as one table of tariffs ("1(a)") may be marked as sub-parts "1(a)(i)", "1(a)(ii)": use them together
    have = {lab for _, lab in cands}
    whole = {u['label'] for u in units if u['label'] not in have and any(h.startswith(u['label'] + '(') for h in have)}
    if whole:
        merged = []
        for k, lab in cands:
            parent = next((w for w in whole if lab.startswith(w + '(')), None)
            lab = parent or lab
            if parent and merged and merged[-1][1] == lab:
                continue
            merged.append((k, lab))
        cands = merged
    occ = {}
    for k, lab in cands:
        occ.setdefault(lab, []).append(k)
    seq = []  # (label, scope) per unit: most specific label the scheme prints
    for u in units:
        for lab in (u['label'], label_str(u['q'], u['part'], None), str(u['q'])):
            if lab in occ:
                seq.append((u['label'], lab))
                break
    keys = []
    for _, lab in seq:
        if not keys or keys[-1] != lab:
            keys.append(lab)
    # choose one occurrence per key, increasing, maximising capped gaps (summary grids score low);
    # a key that cannot follow the chain is left out rather than breaking every later key
    kept, best = [], []
    for lab in keys:
        cur = {}
        for k in occ[lab]:
            if not kept:
                cur[k] = (0, None)
                continue
            prev = [(sc + min(k - pk, 25), pk) for pk, (sc, _) in best[-1].items() if pk < k]
            if prev:
                cur[k] = max(prev)
        if cur:
            kept.append(lab)
            best.append(cur)
    found = {}
    if kept:
        k = max(best[-1], key=lambda x: (best[-1][x][0] + min(end - x, 25), x))
        for i in range(len(kept) - 1, -1, -1):
            found[kept[i]] = k
            k = best[i][k][1]
    anchors = sorted(found.values())
    if anchors:
        end = min([e for e in ends if e > anchors[-1]] + [len(rows)])
    labmap = dict(seq)
    out = {}
    for u in units:
        for lab, scope in ((u['label'], 'part'), (label_str(u['q'], u['part'], None), 'part'), (str(u['q']), 'question')):
            if lab in found and labmap.get(u['label']) == lab:
                k = found[lab]
                nxt = [a for a in anchors if a > k]
                stop = min(nxt[0] if nxt else end, end)
                if stop <= k:
                    continue
                body = rows[k:stop]
                while len(body) > 1 and MS_TRIM.match(body[-1]['text']):
                    body = body[:-1]
                out[u['label']] = ('part' if lab == u['label'] else 'question', regions_of(body))
                break
    return out


def render(pdf_path, regions, scale=1.6):
    import pypdfium2 as pdfium
    from PIL import Image
    doc = pdfium.PdfDocument(str(pdf_path))
    pieces = []
    for r in regions:
        im = doc[r['page'] - 1].render(scale=scale).to_pil().convert('L')
        l, t, rr, b = r['bbox']
        pieces.append(im.crop((round(l * im.width), round(t * im.height), round(rr * im.width), round(b * im.height))))
    canvas = Image.new('L', (max(p.width for p in pieces), sum(p.height for p in pieces) + 12 * (len(pieces) - 1)), 255)
    y = 0
    for p in pieces:
        canvas.paste(p, (0, y))
        y += p.height + 12
    buf = io.BytesIO()
    canvas.save(buf, 'WEBP', lossless=True)
    return buf.getvalue()
