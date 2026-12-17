#!/usr/bin/env python3
"""Chop official written GCSE papers into practice units with mark-scheme crops.

Works from the link catalogues in data/papers/<SUBJECT>.json. For each paper with a
question paper and mark scheme PDF it finds the printed question/part labels and tariffs,
crops each unit's prompt (raster images blanked, answer space dropped) and the matching
mark-scheme entry, and writes a native pack + WebP catalogue via tools/boards/common/packs.

    python3 tools/boards/written/chop.py SUBJECT_ID [--cache DIR] [--only PAPER_ID] [--dry]

Boards: Pearson Edexcel (1GA0, 1GB0, 1HI0), AQA (8702, 8261, 8692), Eduqas (C120QS, C700QS).
Units whose prompt or scheme cannot be located are left out and listed in the report.
"""
import argparse, hashlib, io, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.boards.common.packs import ROOT, write_json, write_pack
from tools.boards.common import reviewed_regions
from tools.boards.written import eduqas_rs, pearson_rows, pearson_tasks

FIGURE_REVIEW = json.loads(Path(__file__).with_name('geography-figures.json').read_bytes())

SUBJECTS = {
    'EDX_GCSE_GEOG_1GA0': ('edxgcsegeoga', 'pearson', 'Humanities (Essay)'),
    'EDX_GCSE_GEOG_1GB0': ('edxgcsegeogb', 'pearson', 'Humanities (Essay)'),
    'EDX_GCSE_HIST_1HI0': ('edxgcsehist', 'pearson', 'Humanities (Essay)'),
    'AQA_GCSE_ENGLIT_8702': ('aqagcseenglit', 'aqa', 'English'),
    'AQA_GCSE_DRAMA_8261': ('aqagcsedrama', 'aqa', 'Humanities (Essay)'),
    'AQA_GCSE_SPAN_8692': ('aqagcsespan', 'aqa', 'Languages'),
    'EDUQAS_GCSE_RS_C120QS': ('eduqasgcsers', 'eduqas', 'Humanities (Essay)'),
    'EDUQAS_GCSE_ENGLANG_C700QS': ('eduqasgcseenglang', 'eduqas700', 'English'),
}
DOTS = re.compile(r'^[.\s…_]{6,}$')
NOISE = re.compile(r'^(?:\*[A-Z0-9]+\*|Turn over\s*►?|Turn over\.?|DO NOT WRITE IN THIS AREA|\d{1,3}|'
                   r'©.*|\(C\d{3}U\d+-\d\)|IB/.*|Examiner|only|Do not write|outside the|box|'
                   r'BLANK PAGE|There are no questions printed on this page|P\d{5}[A-Z]?\d*|'
                   r'C\d{3}\s?U\d{3}|\d{2}|Question\s*number|Answer|Mark|Marks|Q|Indicative content.*)$', re.I)
STOP = re.compile(r'^(?:\(Total for Question|TOTAL FOR (?:SECTION|PAPER)|END OF (?:QUESTIONS|PAPER|SECTION)|Copyright information|'
                  r'Acknowledgements?|Source information|BLANK PAGE)', re.I)


def pdf_path(url, cache):
    url = url.split('#')[0]
    path = Path(cache) / (hashlib.sha1(url.encode()).hexdigest() + '.pdf')
    if not path.exists():
        req = urllib.request.Request(urllib.parse.quote(url, safe=':/?#=&%'), headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=90).read()
        if not data.startswith(b'%PDF'):
            raise ValueError(f'not a PDF: {url}')
        path.write_bytes(data)
    return path


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text', 'size', 'bold')

    def __init__(self, page, bbox, text, size, bold):
        self.page, (self.x0, self.y0, self.x1, self.y1), self.text, self.size, self.bold = page, bbox, text, size, bold

    @property
    def pos(self):
        return (self.page, self.y0)


def lines_of(doc):
    out = []
    for pno, page in enumerate(doc):
        h, w = page.rect.height, page.rect.width
        for block in page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
            for line in block.get('lines', []):
                if abs(line['dir'][1]) > .5:
                    continue
                spans = [s for s in line['spans'] if s['text'].strip()]
                if not spans:
                    continue
                text = ' '.join(''.join(s['text'] for s in line['spans']).split())
                bbox = line['bbox']
                if bbox[1] < h * .03 or bbox[3] > h * .96:
                    continue
                bold = bool('Bold' in spans[0]['font'] or spans[0]['flags'] & 16)
                out.append(Line(pno, bbox, text, spans[0]['size'], bold))
    # merge fragments on the same row (AQA prints label digits in separate boxes)
    out.sort(key=lambda l: (l.page, round(l.y0), l.x0))
    return out


def rows_of(lines):
    rows, cur = [], []
    for l in lines:
        if cur and (l.page != cur[0].page or abs(l.y0 - cur[0].y0) > 3):
            rows.append(cur); cur = []
        cur.append(l)
    if cur:
        rows.append(cur)
    for r in rows:
        r.sort(key=lambda l: l.x0)
    return rows

# ---------------------------------------------------------------- label finders
# Each returns a list of (unit_key, display_label, Line) anchors in reading order.

def pearson_qp(lines):
    anchors, q, qx = [], None, None
    for row in rows_of(lines):
        first = row[0]
        text = ' '.join(l.text for l in row)
        m = re.match(r'^(\d{1,2})\s+(?:\(([a-z])\))?', text)
        if m and first.x0 < 80 and int(m[1]) == (q or 0) + 1 and not DOTS.match(text[len(m[1]):]) \
                and (qx is None or first.x0 < qx + 6):
            q, qx = int(m[1]), first.x0
            part = m[2] or ''
            anchors.append(((q, part), first))
            continue
        m = re.match(r'^\(([a-z])\)', text)
        if m and q and qx + 8 <= first.x0 < qx + 36:
            anchors.append(((q, m[1]), first))
    return anchors


def pearson_ms(lines):
    headed, prev = [], None
    for row in rows_of(lines):
        text = ' '.join(l.text for l in row)
        m = re.match(r'^(?:Question\s*(?:number)?\s*)?(\d{1,2})\s*(?:\(?([a-z])\)?(?![a-z]))?', text)
        if m and row[0].x0 < 120 and prev is not None and prev[0].page == row[0].page and row[0].y0 - prev[0].y0 < 40 \
                and re.match(r'^Question', prev[0].text) and int(m[1]) >= 1:
            headed.append(((int(m[1]), m[2] or ''), row[0]))
        elif m and row[0].x0 < 120 and re.match(r'^Question\s+(\d{1,2})\s*(?:\(([a-z])\))?\s*$', text):
            headed.append(((int(m[1]), m[2] or ''), row[0]))
        if not re.fullmatch(r'number|Question number|Question', text, re.I) or not prev or not prev[0].text.startswith('Question'):
            prev = row
    anchors = []
    for row in rows_of(lines):
        first = row[0]
        if first.x0 > 110:
            continue
        m = re.match(r'^(?:Question\s*)?(\d{1,2})\s*\(?([a-z])?\)?(?![a-z])(?:\s*\(?[ivx]+\)?)*(?:\s|$)', first.text)
        rowtext = ' '.join(l.text for l in row)
        if m and not m[2] and (first.y0 > 715 or int(m[1]) in (first.page, first.page + 1) or int(m[1]) > 12):
            continue
        if m and int(m[1]) >= 1 and not re.match(r'^\d{1,2}\s+\d{1,2}\s*[–-]', rowtext) and (
                m[2] or re.fullmatch(r'(?:Question\s*)?\d{1,2}', rowtext)):
            anchors.append(((int(m[1]), m[2] or ''), first))
    merged = sorted({id(l): (k, l) for k, l in headed + anchors}.values(), key=lambda a: a[1].pos)
    out = []
    for k, l in merged:
        if not out or k[0] >= out[-1][0][0]:
            out.append((k, l))
    return out


def aqa_label(row):
    """'0 1' / '0 1 . 1' / '2 8 . 1' printed as separate boxes at the left margin."""
    left = [l for l in row if l.x0 < 125]
    text = ''.join(l.text for l in left).replace(' ', '')
    m = re.match(r'^(\d)(\d)(?:\.(\d{1,2}))?', text)
    if not m or not left or left[0].x0 > 80:
        return None
    return f'{m[1]}{m[2]}' + (f'.{m[3]}' if m[3] else '')


def aqa_qp(lines):
    anchors = []
    for row in rows_of(lines):
        label = aqa_label(row)
        if label and len(row[0].text) <= 6:
            anchors.append((label, row[0]))
    return anchors


def aqa_ms(lines):
    anchors = []
    for row in rows_of(lines):
        m = re.match(r'^Question\s+(\d{2}(?:\.\d{1,2})?)\b', row[0].text)
        if m and row[0].x0 < 120:
            anchors.append((m[1], row[0])); continue
        label = aqa_label(row)
        if label and len(row[0].text) <= 6:
            anchors.append((label, row[0]))
    return anchors


def eduqas_qp(lines, ms=False):
    anchors, q, last = [], None, None
    for row in rows_of(lines):
        first = row[0]
        text = ' '.join(l.text for l in row)
        m = re.match(r'^(\d{1,2})\.\s*(?:\(([a-z])\))?', text)
        if m and ms and not m[2] and not re.fullmatch(r'\d{1,2}\.', text):
            m = None
        if m and first.x0 < 80:
            q = int(m[1]); last = m[2]; anchors.append(((q, m[2] or ''), first)); continue
        m = re.match(r'^\(([a-z])\)\s', text + ' ')
        if m and ms and first.x0 < 130:
            if q is None:
                q = 1
            elif m[1] == 'a' and last and last > 'a':
                q += 1
        if m and q and first.x0 < (130 if ms else 100):
            anchors.append(((q, m[1]), first)); last = m[1]
    return anchors


def eduqas700(lines):
    anchors = []
    for row in rows_of(lines):
        left = [l for l in row if l.x0 < 105]
        text = ''.join(l.text for l in left).replace(' ', '')
        if re.fullmatch(r'[1-9][1-9]', text) or re.fullmatch(r'A?[1-9]\.?[1-9]', text):
            anchors.append((text[-2] + text[-1], left[0]))
    return anchors


FINDERS = {
    'pearson': (pearson_qp, pearson_ms),
    'aqa': (aqa_qp, aqa_ms),
    'eduqas': (eduqas_qp, lambda ls: eduqas_qp(ls, ms=True)),
    'eduqas700': (eduqas700, eduqas700),
}
TARIFF = {
    'pearson': re.compile(r'^\((\d{1,2})\)$'),
    'aqa': re.compile(r'\[\s*(\d{1,2})\s+marks?\s*\]', re.I),
    'eduqas': re.compile(r'\[(\d{1,2})\]$'),
    'eduqas700': re.compile(r'\[(\d{1,2})\]$'),
}


def dedupe(anchors):
    """Keep the first anchor for each key, in reading order; collapse sub-anchors."""
    seen, out = set(), []
    for key, line in anchors:
        if key in seen:
            continue
        seen.add(key); out.append((key, line))
    return out


def segments(anchors, lines, ndocs_pages):
    """[(key, [lines])]: from each anchor to the next differing key."""
    out = []
    starts = [(key, line.pos) for key, line in anchors]
    for i, (key, pos) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else (ndocs_pages, 0)
        body = [l for l in lines if (l.page, l.y0) >= (pos[0], pos[1] - 2) and (l.page, l.y0) < (end[0], end[1] - 2)]
        stop = next((l.pos for l in body if STOP.match(l.text)), None)
        if stop:
            body = [l for l in body if l.pos < stop]
        out.append((key, body))
    return out


def content(body):
    return [l for l in body if not DOTS.match(l.text) and not NOISE.match(l.text)]


def figure_rects(page, cache=None):
    """Clusters of vector drawing (maps, graphs, diagrams), ignoring rules, boxes and page borders."""
    # A document's numeric object ID can be reused when the next paper
    # opens. Never borrow a map or graph from the same page of another PDF.
    figures = {} if cache is None else cache
    if page.number not in figures:
        w, h = page.rect.width, page.rect.height
        paths = [d for d in page.get_drawings()
                 if d['rect'].height > 2.5 and d['rect'].width > 2.5 and d['rect'].width < w * .8 and d['rect'].height < h * .6
                 and not (d['rect'].width < 14 and d['rect'].height < 14)]
        try:
            rects = page.cluster_drawings(drawings=paths, x_tolerance=8, y_tolerance=8) if paths else []
        except Exception:  # noqa: BLE001
            rects = [d['rect'] for d in paths]
        rects += [fitz.Rect(i['bbox']) for i in page.get_image_info() if fitz.Rect(i['bbox']).get_area() > 900]
        figures[page.number] = [r for r in rects if r.height > 30 and r.width > 30 and r.width < w * .85]
    return figures[page.number]


def regions(doc, body, *, pad=4, figures_on=True, cache=None):
    """One region per page per vertical band of content (big empty gaps split bands)."""
    out = []
    pages = sorted({l.page for l in body})
    for p in pages:
        page = doc[p]
        w, h = page.rect.width, page.rect.height
        ls = sorted((l for l in body if l.page == p), key=lambda l: l.y0)
        bands, cur = [], [ls[0].y0, ls[0].y1]
        figures = figure_rects(page, cache) if figures_on else []
        for l in ls[1:]:
            gap = (cur[1], l.y0)
            if gap[1] - gap[0] > 40 and not any(f.y1 > gap[0] + 5 and f.y0 < gap[1] - 5 for f in figures):
                bands.append(cur); cur = [l.y0, l.y1]
            else:
                cur[1] = max(cur[1], l.y1)
        bands.append(cur)
        for y0, y1 in bands:
            # extend over figures that overlap the band
            for f in figures:
                if f.y0 < y1 and f.y1 > y0:
                    y0, y1 = min(y0, f.y0), max(y1, f.y1)
            y0, y1 = max(y0 - (pad if figures_on else 1.5), h * .04), min(y1 + pad, h * .96)
            xs = [l for l in ls if l.y0 >= y0 - 1 and l.y1 <= y1 + 1] or ls
            x0 = max(0.0, min(.055 * w, min(l.x0 for l in xs) - 6)) / w
            x1 = min(w, max(.945 * w, max(l.x1 for l in xs) + 6)) / w
            out.append({'page': p + 1, 'bbox': [round(x0, 4), round(y0 / h, 5), round(x1, 4), round(y1 / h, 5)]})
    return out


def render(doc, regs, blank_text=(), scale=1.65):
    pieces = []
    for r in regs:
        page = doc[r['page'] - 1]
        w, h = page.rect.width, page.rect.height
        x0, y0, x1, y1 = r['bbox']
        clip = fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h)
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False, colorspace=fitz.csRGB)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        draw = ImageDraw.Draw(im)
        blanks = [fitz.Rect(l.x0, l.y0, l.x1, l.y1) for l in blank_text if l.page == r['page'] - 1]
        for b in blanks:
            b = b & clip
            if b.is_empty:
                continue
            box = [(b.x0 - clip.x0) * scale, (b.y0 - clip.y0) * scale, (b.x1 - clip.x0) * scale, (b.y1 - clip.y0) * scale]
            draw.rectangle(box, fill='white', outline=(170, 170, 170) if b.get_area() > 2000 else None)
            if b.get_area() > 2000:
                draw.text((box[0] + 8, box[1] + 8), 'Image: see the official paper', fill=(90, 90, 90))
        if im.convert('L').getextrema()[0] < 200:
            pieces.append(im)
    if not pieces:
        raise ValueError('blank crop')
    out = Image.new('RGB', (max(i.width for i in pieces), sum(i.height for i in pieces) + 10 * (len(pieces) - 1)), 'white')
    y = 0
    for i in pieces:
        out.paste(i, (0, y)); y += i.height + 10
    buf = io.BytesIO()
    out.convert('L').save(buf, format='WEBP', lossless=True, method=4)
    return buf.getvalue()


def unit_key(board, key):
    if board in ('pearson', 'eduqas'):
        return key
    if board == 'aqa':
        return key  # each printed AQA number is a unit
    return key


def name_of(board, key):
    if isinstance(key, tuple):
        q, part = key
        return f'{q:02d}{part.upper()}', f'{q}', (f'({part})' if part else None)
    return key.replace('.', '_'), key.split('.')[0], (key if '.' in key else None)


def difficulty(marks):
    return 'easy' if marks <= 2 else 'medium' if marks <= 8 else 'hard'


WORDS = {'one': 1, 'two': 2, 'three': 3}


def choices(doc, questions):
    """Optional-question groups printed in the paper ("answer two questions from 2, 3 and 4")."""
    text = ' '.join(' '.join(page.get_text().split()) for page in doc)
    by_q = {}
    for q in questions:
        by_q.setdefault(int(q['question_number']) if q['question_number'].isdigit() else q['question_number'], []).append(q['question_id'])
    groups, choose, used = [], [], set()
    pats = [r'[Aa]nswer\s+(?:only\s+)?(one|two|three|ONE|TWO|THREE)\s+(?:question|questions)\s+(?:from|in)\s+(?:this\s+section[^.]*?)?((?:Questions?\s*)?\d+[\d\s,()A-Za-z:&-]*?(?:and|or)\s+(?:Question\s+)?\d+)',
            r'(?:EITHER|Either)\s+Question\s+(\d+)[^.]{0,80}?\s+OR\s+Question\s+(\d+)']
    for m in re.finditer(pats[0], text):
        nums = [int(n) for n in re.findall(r'\b(\d{1,2})\b', re.sub(r'\([^)]*\)', '', m[2]))]
        members = [by_q[n] for n in nums if n in by_q]
        key = tuple(nums)
        if len(members) > 1 and key not in used:
            used.add(key); groups.append(members); choose.append(WORDS[m[1].lower()])
    for m in re.finditer(pats[1], text):
        nums = (int(m[1]), int(m[2]))
        members = [by_q[n] for n in nums if n in by_q]
        if len(members) == 2 and nums not in used:
            used.add(nums); groups.append(members); choose.append(1)
    return groups, choose


def build_paper(paper, board, slug, category, cache, report):
    pid = paper['paper_id']
    qp = fitz.open(pdf_path(paper['full_paper_pdf_url'], cache))
    ms = fitz.open(pdf_path(paper['full_mark_scheme_pdf_url'], cache))
    if pid in eduqas_rs.REVIEWS:
        return eduqas_rs.build(paper, qp, ms, cache, pdf_path, render, report)
    qfind, mfind = FINDERS[board]
    tariff = TARIFF[board]
    qlines, mlines = lines_of(qp), lines_of(ms)
    qa = dedupe(qfind(qlines))
    # Pearson: a bare question number with lettered parts is only a stem; keep its text as context.
    ma = dedupe(mfind(mlines))
    # mark scheme anchors: only keep the last run of anchors in order (skip any contents/summary pages)
    msegs = dict(segments(ma, mlines, len(ms)))
    qsegs = segments(qa, qlines, len(qp))
    totals = {int(m[1]): int(m[2]) for l in qlines for m in [re.match(r'^\(Total for Question (\d+) = (\d+) marks?\)', l.text)] if m}
    stems, figures = {}, {}
    questions, assets, skipped = [], {}, []
    for key, body in qsegs:
        has_parts = isinstance(key, tuple) and not key[1] and any(k == (key[0], p) for k, _ in qa for p in 'abcdefgh')
        spag = re.compile(r'spelling|punctuation|grammar|SPaG', re.I)
        marks = sum(int(m[1]) for i, l in enumerate(body) for m in tariff.finditer(l.text)
                    if not (spag.search(l.text) or (i and spag.search(' '.join(x.text for x in body[max(0, i - 3):i])) and l.text.strip().startswith('[')
                                                     and len(l.text) < 8)))
        if not marks and isinstance(key, tuple) and not key[1] and not has_parts:
            marks = totals.get(key[0], 0)
        text = content(body)
        if board == 'pearson' and not has_parts:
            last = max((i for i, l in enumerate(text) if tariff.search(l.text)), default=None)
            if last is not None:
                kept, bottom = text[:last + 1], text[last]
                for l in text[last + 1:]:
                    figs = figure_rects(qp[l.page], figures)
                    bridged = any(f.y0 < l.y0 + 2 and f.y1 > bottom.y1 - 2 for f in figs)
                    if l.page != bottom.page or (l.y0 - bottom.y1 > 45 and not bridged) or re.match(r'^(?:EITHER|OR|Answer EITHER|Chosen question)', l.text):
                        break
                    kept.append(l); bottom = l
                text = kept
        if has_parts:
            stems[key[0]] = text
            if marks:
                skipped.append((key, 'stem carries marks'))
            continue
        if not marks or not text:
            skipped.append((key, 'no tariff')); continue
        mkey = key
        if mkey not in msegs and isinstance(key, tuple) and not key[1] and (key[0], 'a') in msegs:
            mkey = None
        mbody = content(msegs.get(mkey, [])) if mkey is not None else []
        if not mbody:
            skipped.append((key, 'no mark scheme entry')); continue
        if board == 'pearson':
            mvals = [int(m[1]) for l in mbody if l.x0 > 440 for m in [re.fullmatch(r'\(?(\d{1,2})\)?', l.text)] if m]
        else:
            mvals = [int(m[1]) for l in mbody for m in [re.search(r'\[(\d{1,2})\]$', l.text)] if m]
        if mvals and sum(mvals) != marks and max(mvals) != marks:
            skipped.append((key, f'scheme marks {mvals} vs {marks}')); continue
        if board == 'eduqas':
            qw = set(re.findall(r'[a-z]{4,}', ' '.join(l.text for l in text).lower()))
            mw = set(re.findall(r'[a-z]{4,}', ' '.join(l.text for l in mbody[:6]).lower()))
            if qw and len(qw & mw) < min(3, len(qw)):
                skipped.append((key, 'scheme wording does not match')); continue
        if len({l.page for l in mbody}) > 6:
            skipped.append((key, 'scheme entry over 6 pages')); continue
        code, qnum, part = name_of(board, key)
        stem = stems.get(key[0]) if isinstance(key, tuple) else None
        prompt_lines = (stem or []) + text if stem and key[1] == 'a' else text
        q_regions = regions(qp, prompt_lines, cache=figures)
        try:
            prompt = render(qp, q_regions)
            # The pinned table rows are rendered once after tariff checks.
            scheme = (b'' if 'Q' + code in pearson_rows.ROWS.get(pid, {}).get('units', {})
                      else render(ms, regions(ms, mbody, figures_on=False)))
        except ValueError as e:
            skipped.append((key, str(e))); continue
        qid = f'{pid}_Q{code}'
        first_page = min(l.page for l in text) + 1
        unit = {
            'question_id': qid,
            'parent_question_id': f'{pid}_Q{int(qnum):02d}' if part else qid + '_P',
            'paper_id': pid, 'subject_id': paper['subject_id'], 'qualifications': [paper['spec_code']],
            'source_type': 'real_past_paper', 'is_sample': bool(paper.get('is_official_sample')),
            'board': paper['board'], 'level': 'GCSE', 'subject': paper['subject'], 'subject_category': category,
            'spec_code': paper['spec_code'], 'qualification_code': paper['spec_code'],
            'component': paper['paper_code'], 'module_id': paper['paper_code'],
            'year': paper.get('year'), 'series': paper.get('series'),
            'question_number': f'{int(qnum):02d}' if qnum.isdigit() else qnum,
            'marks': marks, 'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])),
            'difficulty': difficulty(marks), 'include_in_custom_pool': True, 'crossover_spec_points': [],
            'preview_text': ' '.join(l.text for l in text if not tariff.search(l.text))[:300],
            'scheme_scope': 'full_question',
            'context': {'full_question_pdf_url': f"{paper['full_paper_pdf_url'].split('#')[0]}#page={first_page}"},
            'content': {'question_image_url': f'assets/{slug}/{pid}/Q{code}_prompt.webp',
                        'mark_scheme_image_url': f'assets/{slug}/{pid}/Q{code}_scheme.webp'},
            'provenance': {
                'question_source_url': paper['full_paper_pdf_url'], 'scheme_source_url': paper['full_mark_scheme_pdf_url'],
                'question_source_sha256': hashlib.sha256(Path(qp.name).read_bytes()).hexdigest(),
                'scheme_source_sha256': hashlib.sha256(Path(ms.name).read_bytes()).hexdigest(),
                'source_regions': q_regions, 'scheme_regions': regions(ms, mbody, figures_on=False),
                'review_status': 'automated_source_checks', 'reviewer_type': 'model',
            },
            'primary_spec_points': [paper['_spec_point']],
        }
        if part:
            unit['part_label'] = part
        if stem and key[1] != 'a':
            unit['context']['stem_image_url'] = f'assets/{slug}/{pid}/Q{int(qnum):02d}_stem.webp'
            if f'Q{int(qnum):02d}_stem.webp' not in assets:
                assets[f'Q{int(qnum):02d}_stem.webp'] = render(qp, regions(qp, stem, cache=figures))
        resources = [{'label': 'Official question paper', 'url': paper['full_paper_pdf_url']}]
        for field, label in (('resource_booklet_pdf_url', 'Resource booklet'), ('insert_pdf_url', 'Insert')):
            if paper.get(field):
                resources.append({'label': label, 'url': paper[field]})
        unit['context']['official_resources'] = resources
        questions.append(unit)
        assets[f'Q{code}_prompt.webp'] = prompt
        assets[f'Q{code}_scheme.webp'] = scheme
    pearson_rows.apply(paper, questions, assets, qp, ms, render)
    if pid in FIGURE_REVIEW:
        # Rendering the same embedded map at two scales in one MuPDF
        # document can reuse a lower resolution image from the first pass.
        with fitz.open(qp.name) as source:
            reviewed_regions.apply(FIGURE_REVIEW, pid, questions, assets, source, ms, render)
    if pid in pearson_tasks.TASKS:
        # Replay additions in the same fresh-document order as the review.
        with fitz.open(qp.name) as source, fitz.open(ms.name) as scheme_source:
            pearson_tasks.apply(paper, questions, assets, source, scheme_source, render)
    if pearson_tasks.checked(paper):
        if pid in pearson_tasks.SOURCES:
            with fitz.open(qp.name) as sources:
                pearson_tasks.add_sources(paper, questions, assets, sources, render)
        pearson_tasks.complete(paper, questions, report)
        return questions, assets
    active = [q for q in questions if not q.get('historical_only')]
    report[pid] = {'units': len(active), 'marks': sum(q['marks'] for q in active),
                   'paper_marks': paper['total_marks'], 'skipped': [f'{k}: {why}' for k, why in skipped]}
    return questions, assets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('subject')
    ap.add_argument('--cache', default='/home/user/work/pdf')
    ap.add_argument('--only')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    slug, board, category = SUBJECTS[a.subject]
    spec = json.loads((ROOT / 'data' / 'specs' / f'{a.subject}.json').read_text())
    points = [p for s in spec['sections'] for t in s['topics'] for p in t['points']]
    papers = json.loads((ROOT / 'data' / 'papers' / f'{a.subject}.json').read_text())
    report, index = {}, []
    for paper in papers:
        if a.only and paper['paper_id'] != a.only:
            continue
        if not (paper.get('full_paper_pdf_url') and paper.get('full_mark_scheme_pdf_url')):
            continue
        if re.search(r'listening|speaking', paper.get('title', ''), re.I):
            continue
        code = paper['paper_code']
        point = next((p['id'] for p in points if p.get('code') and (p['code'] == code or code.startswith(p['code']) or p['code'].endswith(code))), points[0]['id'])
        paper = {**paper, '_spec_point': point}
        try:
            qs, assets = build_paper(paper, board, slug, category, a.cache, report)
        except Exception as e:  # noqa: BLE001 — one bad PDF must not stop the batch
            report[paper['paper_id']] = {'error': repr(e)[:200]}; continue
        if not qs or a.dry:
            continue
        record = {k: v for k, v in paper.items() if k != '_spec_point'}
        if pearson_tasks.checked(record) or pid in eduqas_rs.REVIEWS:
            index.append(write_pack(slug, record, qs, assets))
            continue
        active = [q for q in qs if not q.get('historical_only')]
        got = sum(q['marks'] for q in active)
        record.update(resources_only=False, question_ids=[q['question_id'] for q in active])
        groups, choose = choices(fitz.open(pdf_path(paper['full_paper_pdf_url'], a.cache)), active)
        if groups:
            record.update(choice_groups=groups, choice_choose=choose)
            members = {i for g in groups for m in g for i in m}
            optional = sum(q['marks'] for q in qs if q['question_id'] in members)
            best = sum(sum(sorted((sum(next(x['marks'] for x in qs if x['question_id'] == i) for i in m) for m in g), reverse=True)[:c]) for g, c in zip(groups, choose))
            got = got - optional + best
        report[paper['paper_id']]['counted_marks'] = got
        if got != paper['total_marks']:
            record.update(coverage_status='partial', available_marks=got,
                          practice_coverage_note='Questions that could be matched to their mark scheme.')
        index.append(write_pack(slug, record, qs, assets))
    out = ROOT / 'data' / 'imports' / slug
    if not a.dry:
        write_json(out / 'pack-index-fragment.json', index)
    write_json(out / 'chop-report.json', report)
    units = sum(r.get('units', 0) for r in report.values())
    print(f'{a.subject}: {len(index)} packs, {units} units; errors {sum("error" in r for r in report.values())}')


if __name__ == '__main__':
    main()
