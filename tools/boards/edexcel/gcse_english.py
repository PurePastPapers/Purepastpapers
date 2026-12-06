#!/usr/bin/env python3
"""Build Edexcel GCSE English Language (1EN0) and English Literature (1ET0) catalogues and
practice packs from public Pearson past papers and mark schemes.

  python3 tools/boards/edexcel/gcse_english.py fetch                 # snapshot Pearson listings
  python3 tools/boards/edexcel/gcse_english.py build --cache DIR [--only 1EN0]
  python3 tools/boards/edexcel/gcse_english.py register              # subjects.json + spec files

Questions are cut from the booklet that carries Pearson's printed "(Total for Question N = M
marks)" lines, so every unit carries the board's own tariff and includes the extract or poems
printed before it. A separate Reading Text Insert / Source Booklet (English Language Section A)
is shown with each reading question as an unscored resource, as are the Section B picture
prompts. Mark-scheme crops run from the question's row to the next question's row; English
Language writing questions also get the shared writing assessment grids. Papers whose PDF has
no text layer, or whose layout cannot be reconciled, stay as link-only catalogue rows.
"""
import argparse
import json
import re
import sys
from hashlib import sha256
from pathlib import Path
from urllib.parse import quote

import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/boards/common'))
sys.path.insert(0, str(Path(__file__).parent))
from packs import write_json, write_pack  # noqa: E402
from gcse_languages import HOST, SEARCH, CREDIT, TOTAL, curl, download, render, body, cover_minutes, norm  # noqa: E402

SOURCES = ROOT / 'data/imports/edexcel-gcse-english/sources.json'
SPECS = {
    '1EN0': dict(sid='EDX_GCSE_ENGLANG_1EN0', subject='English Language', cat='gcse15-englang', slug='edxenglang',
                 page='english-language-2015',
                 papers={'1': ('Fiction and Imaginative Writing', 64, 105),
                         '2': ('Non-fiction and Transactional Writing', 96, 125)}),
    '1ET0': dict(sid='EDX_GCSE_ENGLIT_1ET0', subject='English Literature', cat='gcse15-englit', slug='edxenglit',
                 page='english-literature-2015',
                 papers={'1': ('Shakespeare and Post-1914 Literature', 80, 105),
                         '2': ('19th-century Novel and Poetry since 1789', 80, 135),
                         '2N': ('19th-century Novel', 40, 60),
                         '2P': ('Poetry since 1789', 40, 75)}),
}
SERIES_ORDER = {'June': 6, 'November': 11}

# English Language: (paper, question) -> skill leaf.
LANG_POINTS = {
    '1': {1: 'P1_RETRIEVE', 2: 'P1_RETRIEVE', 3: 'P1_ANALYSE', 4: 'P1_EVALUATE', 5: 'P1_WRITE', 6: 'P1_WRITE'},
    '2': {1: 'P2_RETRIEVE', 2: 'P2_RETRIEVE', 3: 'P2_ANALYSE', 4: 'P2_RETRIEVE', 5: 'P2_RETRIEVE',
          6: 'P2_EVALUATE', 7: 'P2_COMPARE', 8: 'P2_WRITE', 9: 'P2_WRITE'},
}
LANG_LEAVES = [
    ('P1', 'Paper 1: Fiction and Imaginative Writing', [
        ('P1_RETRIEVE', 'Reading: identify and interpret information in a 19th-century fiction extract'),
        ('P1_ANALYSE', 'Reading: analyse how language and structure create effects (fiction)'),
        ('P1_EVALUATE', 'Reading: evaluate a fiction extract critically'),
        ('P1_WRITE', 'Writing: imaginative writing')]),
    ('P2', 'Paper 2: Non-fiction and Transactional Writing', [
        ('P2_RETRIEVE', 'Reading: identify and interpret information in non-fiction texts'),
        ('P2_ANALYSE', 'Reading: analyse how language and structure create effects (non-fiction)'),
        ('P2_EVALUATE', 'Reading: evaluate a non-fiction text critically'),
        ('P2_COMPARE', 'Reading: synthesise and compare two non-fiction texts'),
        ('P2_WRITE', 'Writing: transactional writing')]),
]
# English Literature: text leaves, in specification order.
LIT_TEXTS = [
    ('SHAKES', 'Paper 1 Section A: Shakespeare', [
        ('MACBETH', 'Macbeth'), ('TEMPEST', 'The Tempest'), ('ROMEO', 'Romeo and Juliet'),
        ('MUCHADO', 'Much Ado About Nothing'), ('TWELFTH', 'Twelfth Night'), ('MERCHANT', 'The Merchant of Venice')]),
    ('POST1914', 'Paper 1 Section B: Post-1914 British play or novel', [
        ('INSPECTOR', 'An Inspector Calls'), ('HOBSON', 'Hobson’s Choice'), ('BLOOD', 'Blood Brothers'),
        ('JOURNEY', 'Journey’s End'), ('EMPRESS', 'The Empress'), ('ANIMAL', 'Animal Farm'),
        ('FLIES', 'Lord of the Flies'), ('ANITA', 'Anita and Me'), ('WOMAN', 'The Woman in Black'),
        ('REFUGEE', 'Refugee Boy'), ('CORAM', 'Coram Boy'), ('BOYS', 'Boys Don’t Cry')]),
    ('C19', 'Paper 2 Section A: 19th-century novel', [
        ('JANE', 'Jane Eyre'), ('GREAT', 'Great Expectations'), ('JEKYLL', 'Dr Jekyll and Mr Hyde'),
        ('CAROL', 'A Christmas Carol'), ('PRIDE', 'Pride and Prejudice'), ('SILAS', 'Silas Marner'),
        ('FRANK', 'Frankenstein')]),
    ('POETRY', 'Paper 2 Section B: Poetry', [
        ('RELATIONSHIPS', 'Relationships anthology'), ('CONFLICT', 'Conflict anthology'),
        ('TIMEPLACE', 'Time and Place anthology'), ('BELONGING', 'Belonging anthology'),
        ('UNSEEN', 'Unseen poetry')]),
]
TITLE_PATTERNS = {
    'MACBETH': r'Macbeth', 'TEMPEST': r'The Tempest', 'ROMEO': r'Romeo and Juliet', 'MUCHADO': r'Much Ado',
    'TWELFTH': r'Twelfth Night', 'MERCHANT': r'Merchant of Venice', 'INSPECTOR': r'Inspector Calls',
    'HOBSON': r'Hobson.s Choice', 'BLOOD': r'Blood Brothers', 'JOURNEY': r'Journey.s End', 'EMPRESS': r'The Empress',
    'ANIMAL': r'Animal Farm', 'FLIES': r'Lord of the Flies', 'ANITA': r'Anita and Me', 'WOMAN': r'Woman in Black',
    'REFUGEE': r'Refugee Boy', 'JANE': r'Jane Eyre', 'GREAT': r'Great Expectations', 'JEKYLL': r'Jekyll',
    'CAROL': r'Christmas Carol', 'PRIDE': r'Pride and Prejudice', 'SILAS': r'Silas Marner', 'FRANK': r'Frankenstein',
    'CORAM': r'Coram Boy', 'BOYS': r'Boys Don.t Cry', 'RELATIONSHIPS': r'Relationships (?:anthology|collection)',
    'CONFLICT': r'Conflict (?:anthology|collection)', 'TIMEPLACE': r'Time and Place (?:anthology|collection)',
    'BELONGING': r'Belonging (?:anthology|collection)',
}
TEXT_TITLE = {code: title for _, _, texts in LIT_TEXTS for code, title in texts}
TEXT_GROUP = {code: group for group, _, texts in LIT_TEXTS for code, _ in texts}

COVER = re.compile(r'Candidate surname|Write your name here|Do not return|Paper Reference|Questions and Extracts Booklet', re.I)
ANSWER_JUNK = re.compile(
    r'^(?:Indicate which question|mind, put a line through|and then indicate your new|Chosen question number|'
    r'(?:Question \d+\s*)+$|\(Section [A-C][^)]*\)|Plan your answer|Write your answer|Use this space|'
    r'TURN OVER FOR|BEGIN YOUR ANSWER|TOTAL FOR (?:SECTION|PAPER)|BLANK PAGE|Source information|Sources?:|Acknowledgements?:|'
    r'Every effort has been made|DO NOT WRITE|Turn over|\*?P\d{5}[A-Z]*\d*\*?$|(?:\d{1,3}\s+)?P\d{5}[A-Z]*(?:\s+\d{1,3})?$|©)', re.I)
DOTS = re.compile(r'^[\s.•…_·\-]*$')
GRIDS = re.compile(r'Writing assessment grids?|assessment grids? for Question', re.I)


def blocks_of(page, clip):
    """(rect, text or None for pictures) inside the body, top to bottom; answer furniture removed."""
    out = []
    for b in page.get_text('dict', clip=clip, sort=True)['blocks']:
        rect = fitz.Rect(b['bbox']) & clip
        if b['type'] == 1:
            if rect.width > 40 and rect.height > 40:
                out.append((rect, None))
            continue
        lines = [ln for ln in b['lines'] if abs(ln['dir'][1]) < 0.1]
        text = norm(' '.join(s['text'] for ln in lines for s in ln['spans']))
        if not text or DOTS.match(text) or ANSWER_JUNK.search(text):
            continue
        out.append((rect, text))
    return sorted(out, key=lambda it: (round(it[0].y0), it[0].x0))


def segments(doc):
    starts = [i for i, p in enumerate(doc) if COVER.search(p.get_text())] or [0]
    if starts[0] != 0:
        starts = [0] + starts
    return [list(range(a, b)) for a, b in zip(starts, starts[1:] + [len(doc)])]


def is_index_page(text):
    return bool(re.search(r'Answer (?:the question on ONE text|THREE questions|TWO questions|ONE question)', text)) and \
        bool(re.search(r'\n\s*Page\s*\n', text)) and not TOTAL.search(text)


def cut(doc, pages):
    """Units keyed by printed question number, plus leftover items after the last total."""
    units, cur = [], None
    for pno in pages:
        page = doc[pno]
        text = page.get_text()
        if COVER.search(text) or is_index_page(text):
            continue
        for rect, t in blocks_of(page, body(page)):
            cur = cur or {'pieces': {}, 'texts': [], 'pictures': 0}
            cur['pieces'].setdefault(pno, []).append(rect)
            if t:
                cur['texts'].append(t)
            else:
                cur['pictures'] += 1
            tot = TOTAL.search(t or '')
            if tot:
                units.append({'number': int(tot[1]), 'marks': int(tot[2]), **cur})
                cur = None
    numbers = [u['number'] for u in units]
    if not numbers or numbers != list(range(1, len(numbers) + 1)):
        raise ValueError(f'non-sequential questions {numbers}')
    return units, cur


def boxes(doc, pieces, gap=70):
    """Crop boxes per page, split where a large vertical gap (answer lines) separates content."""
    out = []
    for pno, rects in sorted(pieces.items()):
        page, clip = doc[pno], body(doc[pno])
        rects = sorted(rects, key=lambda r: r.y0)
        group = [rects[0]]
        for r in rects[1:] + [None]:
            if r is not None and r.y0 - max(g.y1 for g in group) < gap:
                group.append(r)
                continue
            top, bottom = min(g.y0 for g in group) - 6, max(g.y1 for g in group) + 6
            out.append((page, fitz.Rect(clip.x0, max(clip.y0, top), clip.x1, min(clip.y1, bottom))))
            if r is not None:
                group = [r]
    return out


def insert_pages(doc, segs, qseg):
    """Pages of a reading insert / source booklet (not the answer booklet)."""
    out = []
    for seg in segs:
        if seg is qseg:
            continue
        txt = ' '.join(doc[i].get_text() for i in seg)
        if TOTAL.search(txt) or re.search(r'Indicate which question|\(Section [AB]', txt):
            continue
        for i in seg:
            t = doc[i].get_text()
            if COVER.search(t) or is_index_page(t):
                continue
            content = [x for x in blocks_of(doc[i], body(doc[i])) if x[1] is None or len(x[1]) > 3]
            if sum(len(x[1] or 'x' * 200) for x in content) < 150:
                continue
            out.append(i)
    return out


# ----------------------------------------------------------------------------- mark schemes

def scheme_blocks(doc):
    """Text lines (page, rect, text) of a mark scheme, page furniture removed."""
    out = []
    for pno, page in enumerate(doc):
        h = page.rect.height
        if re.search(r'Registered company number|registered office', page.get_text()) and len(page.get_text()) < 600:
            continue
        for b in page.get_text('dict', sort=True)['blocks']:
            if b['type'] != 0:
                continue
            for ln in b['lines']:
                text = ''.join(s['text'] for s in ln['spans']).strip()
                r = fitz.Rect(ln['bbox'])
                if r.y0 < 25 or r.y1 > h - 45 or not text or abs(ln['dir'][1]) > 0.1:
                    continue
                out.append((pno, r, text))
    out.sort(key=lambda x: (x[0], round(x[1].y0), x[1].x0))
    return out


def scheme_regions(doc, count, lang_writing=()):
    blocks = scheme_blocks(doc)
    anchors, start = {}, 0
    for q in range(1, count + 1):
        pat = re.compile(rf'^\*?\s*{q}\s*\.?\s*(?:\(\s*[a-z]\s*\)|[a-z])?\.?(?:\s*$|\s+[A-Z])')
        for i in range(start, len(blocks)):
            pno, r, text = blocks[i]
            first = text.strip()
            if r.x0 < doc[pno].rect.width * 0.25 and pat.match(first) and not re.match(rf'^{q}\s*[–-]\s*\d', first):
                anchors[q] = i
                start = i + 1
                break
        else:
            raise ValueError(f'mark scheme anchor for question {q} not found')

    def head(i):
        pno, r, _ = blocks[i]
        top, first = r.y0, i
        for k in range(i - 1, max(-1, i - 6), -1):
            pk, rk, tk = blocks[k]
            if pk == pno and r.y0 - rk.y1 < 40 and re.search(r'Question|Number|Indicative|Mark|Section|AO\d', tk):
                top, first = min(top, rk.y0), k
            elif pk == pno and abs(rk.y0 - r.y0) < 3:
                continue
            else:
                break
        return first

    grid = next((i for i in range(anchors[count] + 1 if count in anchors else 0, len(blocks))
                 if GRIDS.search(blocks[i][2])), None) if lang_writing else None

    def region(i, j, max_pages=12):
        pages = {}
        for k in range(i, j):
            pk, rk, tk = blocks[k]
            if re.fullmatch(r'[\d\s]+', tk.strip()) and rk.width < 30:
                continue
            pages.setdefault(pk, []).append(rk)
        out = []
        for pk, rects in sorted(pages.items())[:max_pages]:
            page = doc[pk]
            y0, y1 = min(r.y0 for r in rects) - 4, max(r.y1 for r in rects) + 3
            out.append((page, fitz.Rect(30, max(30, y0), page.rect.width - 30, min(page.rect.height - 40, y1))))
        return out

    out = {}
    for q in range(1, count + 1):
        i = head(anchors[q])
        j = head(anchors[q + 1]) if q < count else len(blocks)
        j = max(j, anchors[q] + 1)
        regs = region(i, j)
        if q in lang_writing and grid is not None and not (i <= grid < j):
            regs += region(grid, len(blocks), 4)
        out[q] = regs
    return out


# ----------------------------------------------------------------------------- listings

def fetch():
    out = {}
    for code, spec in SPECS.items():
        url = SEARCH + 'fq=' + quote(f'category:"Pearson-UK:Specification-Code/{spec["cat"]}"')
        records = json.loads(curl(url, timeout=120))['searchResults']['algoliaRecords']
        keep = []
        for r in records:
            link = r.get('url', '')
            if not link.startswith('/content/dam/') or '/secure/' in link or r.get('gating'):
                continue
            cats = r.get('category', [])
            keep.append({'title': norm(r.get('title', '')), 'url': HOST + quote(link, safe='/:()_-.'),
                         'types': [c.split('/', 1)[1] for c in cats if c.startswith('Pearson-UK:Document-Type/')],
                         'series': [c.split('/', 1)[1] for c in cats if c.startswith('Pearson-UK:Exam-Series/')]})
        out[code] = sorted(keep, key=lambda r: r['url'])
        print(code, len(keep), 'public records')
    write_json(SOURCES, out)


def classify(code, records):
    """{(series_key, paper): {kind: [urls]}} for one specification's past papers."""
    out = {}
    for r in records:
        types, url = set(r['types']), r['url']
        if not url.lower().endswith('.pdf') or not r['series']:
            continue
        sm = re.match(r'(June|November)-(20\d\d)$', r['series'][0])
        pm = re.search(r'Paper\s*(1|2N|2P|2)\b', r['title'], re.I)
        if not sm or not pm:
            continue
        paper = pm[1].upper()
        if paper not in SPECS[code]['papers']:
            continue
        if 'Question-paper' in types:
            kind = 'qp'
        elif types & {'Mark-scheme', 'Mark-Scheme'}:
            kind = 'ms'
        elif 'Examiner-report' in types:
            kind = 'er'
        else:
            continue
        lst = out.setdefault((f'{sm[2]}_{sm[1].upper()}', paper), {}).setdefault(kind, [])
        if url not in lst:
            lst.append(url)
    return out


# ----------------------------------------------------------------------------- build

def choose_qp(urls, cache):
    """The edition whose question booklet carries the most printed totals (insert included)."""
    best = None
    for url in urls:
        doc = fitz.open(download(url, cache))
        segs = segments(doc)
        counts = [len(TOTAL.findall(' '.join(doc[i].get_text() for i in s))) for s in segs]
        score = (max(counts), len(doc), 'update' not in url.lower())
        if best is None or score > best[0]:
            best = (score, url, doc)
    return best[1], best[2]


def lit_choice_groups(paper, units):
    nums = [u['number'] for u in units]
    marks = {u['number']: u['marks'] for u in units}
    if paper == '1':
        return [[n for n in nums if n <= 6], [n for n in nums if n > 6]]
    if paper in ('2', '2N'):
        a = [n for n in nums if marks[n] == 40]
        poetry = [n for n in nums if marks[n] == 20]
        groups = [a] if a else []
        if poetry:
            groups.append(poetry[:-1])
        return [g for g in groups if len(g) > 1]
    if paper == '2P':
        return [nums[:-1]]
    return []


def lit_texts(units):
    """Text code per unit: the first set-text title printed in the unit, else the previous unit's."""
    out, prev = {}, None
    last = units[-1]['number']
    for u in units:
        joined = ' '.join(u['texts'])
        hits = []
        for code, pat in TITLE_PATTERNS.items():
            m = re.search(pat, joined, re.I)
            if m:
                hits.append((m.start(), code))
        code = min(hits)[1] if hits else prev
        if u['number'] == last and u['marks'] == 20 and re.search(r'Poem 1|Poem 2|unseen', joined, re.I):
            code = 'UNSEEN'
        out[u['number']] = code
        prev = code
    return out


def build_paper(code, key, paper, files, cache, rows, packs):
    spec = SPECS[code]
    sid, slug, subject = spec['sid'], spec['slug'], spec['subject']
    ptitle, pmarks, pminutes = spec['papers'][paper]
    year, month = key.split('_')
    series = month.capitalize()
    label = f'{series} {year}'
    pid = f'EDX_{code}_{key}_{paper}'
    ms_url = (files.get('ms') or [None])[0]
    qp_urls = files.get('qp') or []
    row = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': sid, 'board': 'Edexcel', 'level': 'GCSE',
        'subject': subject, 'spec_code': code, 'qualification_code': code, 'year': int(year), 'series': series,
        'paper_code': paper, 'official_paper_code': f'{code}/{paper if len(paper) > 1 else "0" + paper}', 'tier': None,
        'title': f'{label} Paper {paper}: {ptitle}', 'total_marks': pmarks, 'duration_minutes': pminutes,
        'question_ids': [], 'catalogue_verified': True,
        'official_source_url': f'{HOST}/en/qualifications/edexcel-gcses/{spec["page"]}.coursematerials.html'
                               '#filterQuery=category:Pearson-UK:Category%2FExam-materials',
        'full_paper_pdf_url': qp_urls[0] if qp_urls else None, 'full_mark_scheme_pdf_url': ms_url,
    }
    if files.get('er'):
        row['examiner_report_url'] = files['er'][0]
    if not qp_urls or not ms_url:
        row['resources_only'] = True
        row['assessment_note'] = 'Pearson’s public listing does not include this question paper or its mark scheme.'
        rows.append(row)
        return
    qp_url, qp = choose_qp(qp_urls, cache)
    row['full_paper_pdf_url'] = qp_url
    ms_url = max(files['ms'], key=lambda u: len(fitz.open(download(u, cache))))
    row['full_mark_scheme_pdf_url'] = ms_url
    ms = fitz.open(download(ms_url, cache))
    segs = segments(qp)
    qseg = max(segs, key=lambda s: len(TOTAL.findall(' '.join(qp[i].get_text() for i in s))))
    units, leftover = cut(qp, qseg)
    minutes = cover_minutes(qp, qseg[0]) or next((cover_minutes(qp, s[0]) for s in segs if cover_minutes(qp, s[0])), None)
    row['duration_minutes'] = minutes or pminutes
    count = len(units)
    marks = {u['number']: u['marks'] for u in units}
    writing = tuple(n for n, m in marks.items() if m == 40) if code == '1EN0' else ()
    schemes = scheme_regions(ms, count, writing)
    if code == '1EN0':
        groups = [list(writing)] if len(writing) > 1 else []
        expected = {'1': [1, 2, 6, 15, 40, 40], '2': [2, 2, 15, 1, 1, 15, 20, 40, 40]}[paper]
        if [marks[n] for n in sorted(marks)] != expected:
            raise ValueError(f'unexpected tariffs {marks}')
    else:
        groups = lit_choice_groups(paper, units)
    total = sum(marks.values()) - sum(sum(marks[n] for n in g) - marks[g[0]] for g in groups)
    if total != pmarks:
        raise ValueError(f'tariffs sum to {total}, expected {pmarks}')
    texts = lit_texts(units) if code == '1ET0' else {}
    if code == '1ET0' and any(texts[u['number']] is None for u in units):
        raise ValueError(f'unidentified texts {texts}')
    assets, figures = {}, {}
    ins = insert_pages(qp, segs, qseg)
    if ins:
        name = 'insert.webp'
        assets[name] = render([(qp[i], body(qp[i])) for i in ins], scale=1.6)
        figures['insert'] = {'label': 'Reading Text Insert' if paper == '1' else 'Source Booklet (Text 1 and Text 2)',
                             'image_url': f'assets/{slug}/{pid}/{name}', 'source': 'insert'}
    if leftover and leftover['pictures']:
        assets['images.webp'] = render(boxes(qp, leftover['pieces'], gap=400), scale=1.4)
        figures['images'] = {'label': 'Images for Section B', 'image_url': f'assets/{slug}/{pid}/images.webp',
                             'source': 'question_paper'}
    if code == '1EN0' and 'insert' not in figures and not re.search(r'Text 1|extract', ' '.join(
            t for u in units for t in u['texts'] if u['marks'] < 40), re.I):
        raise ValueError('reading insert not found')
    q_digest = sha256(download(qp_url, cache).read_bytes()).hexdigest()
    s_digest = sha256(download(ms_url, cache).read_bytes()).hexdigest()
    questions = []
    duration = row['duration_minutes']
    for u in units:
        n, m = u['number'], u['marks']
        suffix = f'Q{n:02d}'
        qid = f'{pid}_{suffix}'
        assets[f'{suffix}.webp'] = render(boxes(qp, u['pieces']))
        assets[f'{suffix}_scheme.webp'] = render(schemes[n])
        joined = ' '.join(u['texts'])
        if code == '1EN0':
            point = f'EDX_1EN0_{LANG_POINTS[paper][n]}'
            section = 'Section B: Writing' if m == 40 else 'Section A: Reading'
            heading = re.sub(r'^\*?\d{1,2}\s*', '', next((t for t in u['texts'] if re.match(r'^\*?\d{1,2}\s+\S', t)), ''))
            preview = f'{section} · Question {n}' + (f': {heading[:90]}' if heading else '')
        else:
            tcode = texts[n]
            point = f'EDX_1ET0_{TEXT_GROUP[tcode]}_{tcode}'
            section = TEXT_TITLE[tcode]
            heading = next((re.sub(r'^\*?\d{1,2}\s*(\(a\)\s*)?', '', t) for t in u['texts']
                            if re.match(r'^\*?\d{1,2}\s+(\(a\)\s+)?[A-Z]', t) and not TOTAL.search(t)), '')
            preview = f'{section} · Question {n}' + (f': {heading[:90]}' if heading else '')
        context_figs = []
        if code == '1EN0' and m < 40 and 'insert' in figures:
            context_figs.append(figures['insert'])
        if code == '1EN0' and m == 40 and 'images' in figures and re.search(r'image', joined, re.I):
            context_figs.append(figures['images'])
        qpage = min(u['pieces']) + 1
        spage = schemes[n][0][0].number + 1
        q = {
            'question_id': qid, 'paper_id': pid, 'subject_id': sid, 'board': 'Edexcel', 'level': 'GCSE',
            'subject': subject, 'spec_code': code, 'qualification_code': code, 'tier': None, 'year': int(year),
            'series': series, 'is_official_sample': False, 'source_type': 'real_past_paper',
            'subject_category': 'Humanities (Essay)', 'question_number': str(n), 'marks': m,
            'estimated_minutes': max(1, round(m * duration / pmarks)),
            'difficulty': 'easy' if m <= 2 else 'medium' if m <= 15 else 'hard',
            'primary_spec_points': [point], 'crossover_spec_points': [], 'section': section,
            'include_in_custom_pool': True, 'extended_response': m >= 15,
            'preview_text': preview,
            'content': {
                'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{suffix}.webp',
                'mark_scheme_html': None, 'mark_scheme_image_url': f'assets/{slug}/{pid}/{suffix}_scheme.webp',
            },
            'scheme_scope': 'full_question', 'scheme_question_number': str(n),
            'context': {
                'full_question_pdf_url': f'{qp_url}#page={qpage}',
                'full_scheme_pdf_url': f'{ms_url}#page={spage}',
                'official_resources': [],
                **({'figures': context_figs} if context_figs else {}),
            },
            'provenance': {
                'review_status': 'source_linked', 'qualification_code': code,
                'question_source_url': f'{qp_url}#page={qpage}', 'scheme_source_url': f'{ms_url}#page={spage}',
                'question_source_sha256': q_digest, 'scheme_source_sha256': s_digest,
                'inline_prompt_pdf_pages': sorted(p + 1 for p in u['pieces']),
                'inline_scheme_pdf_pages': sorted({p.number + 1 for p, _ in schemes[n]}),
                'credit': CREDIT,
            },
        }
        questions.append(q)
    row['question_ids'] = [q['question_id'] for q in questions]
    if groups:
        row['choice_groups'] = [[f'{pid}_Q{n:02d}' for n in g] for g in groups]
        row['choice_note'] = ('Answer one writing question.' if code == '1EN0' else
                              'Answer one question in each section on the text you have studied.')
    row = {k: v for k, v in row.items() if v is not None or k == 'tier'}
    packs.append(write_pack(slug, row, questions, {f'assets/{slug}/{pid}/{k}': v for k, v in assets.items()}))
    rows.append({**row, 'question_ids': []})
    print(f'  {pid}: {len(questions)} units, {row["total_marks"]} marks, insert pages {len(ins)}')


def build(code, cache, sources):
    spec = SPECS[code]
    groups = classify(code, sources[code])
    rows, packs, failures = [], [], []

    def order(item):
        key, paper = item
        year, month = key.split('_')
        return (-int(year), -SERIES_ORDER[month.capitalize()], paper)
    for key, paper in sorted(groups, key=order):
        try:
            build_paper(code, key, paper, groups[(key, paper)], cache, rows, packs)
        except Exception as exc:  # keep the paper as a link-only catalogue row
            failures.append(f'{key} {paper}: {exc}')
            files = groups[(key, paper)]
            sub = []
            build_paper(code, key, paper, {k: v for k, v in files.items() if k != 'ms'}, cache, sub, [])
            row = sub[0]
            row.pop('resources_only', None)
            row['resources_only'] = True
            row['full_mark_scheme_pdf_url'] = (files.get('ms') or [None])[0]
            row['assessment_note'] = 'Open the official question paper and mark scheme.'
            rows.extend(sub)
    write_json(ROOT / 'data/papers' / f'{spec["sid"]}.json', rows)
    return packs, failures


def register():
    subjects_path = ROOT / 'data/subjects.json'
    subjects = json.loads(subjects_path.read_text())
    for code, spec in SPECS.items():
        sid = spec['sid']
        url = (f'{HOST}/en/qualifications/edexcel-gcses/{spec["page"]}.coursematerials.html'
               '#filterQuery=category:Pearson-UK:Category%2FExam-materials')
        if code == '1EN0':
            notes = 'Paper 1 (Fiction and Imaginative Writing), Paper 2 (Non-fiction and Transactional Writing)'
            sections = [{'id': f'EDX_1EN0_{p}', 'code': p, 'title': t, 'topics': [
                {'id': f'EDX_1EN0_{p}_T', 'code': p, 'title': t, 'kind': 'topic',
                 'points': [{'id': f'EDX_1EN0_{c}', 'code': c, 'title': ct} for c, ct in leaves]}]}
                for p, t, leaves in LANG_LEAVES]
            note = ('Official Pearson past papers. Reading questions show the Reading Text Insert or Source Booklet; '
                    'the Spoken Language endorsement is assessed in school.')
        else:
            notes = ('Paper 1 (Shakespeare and Post-1914 Literature), Paper 2 (19th-century Novel and Poetry since 1789), '
                     'all set texts and poetry collections')
            sections = [{'id': f'EDX_1ET0_{g}', 'code': g, 'title': t, 'topics': [
                {'id': f'EDX_1ET0_{g}_T', 'code': g, 'title': t, 'kind': 'topic',
                 'points': [{'id': f'EDX_1ET0_{g}_{c}', 'code': c, 'title': ct} for c, ct in texts]}]}
                for g, t, texts in LIT_TEXTS]
            note = 'Official Pearson past papers. Questions are filed under the set text they are on.'
        entry = {
            'subject_id': sid, 'level': 'GCSE', 'subject': spec['subject'], 'board': 'Edexcel', 'spec_code': code,
            'spec_notes': notes, 'subject_category': 'Humanities (Essay)', 'category_group': 'arts',
            'sp_prefix': f'EDX_{code}', 'id_stem': f'EDX_{code}', 'official_url': url,
            'practice_modes': ['picker'], 'grade_scheme': 'gcse', 'has_written_exam': True, 'extra_hard': False,
            'has_catalogue': True, 'catalogue_note': note,
        }
        if any(s['subject_id'] == sid for s in subjects):
            subjects = [entry if s['subject_id'] == sid else s for s in subjects]
        else:
            subjects.append(entry)
        write_json(ROOT / 'data/specs' / f'{sid}.json', {'subject_id': sid, 'title': f'Edexcel GCSE {spec["subject"]} ({code})',
                                                         'source_url': url, 'sections': sections})
        q = ROOT / 'data/questions' / f'{sid}.json'
        if not q.exists():
            q.write_text('[]\n')
    subjects_path.write_text(json.dumps(subjects, indent=2, ensure_ascii=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('fetch')
    sub.add_parser('register')
    b = sub.add_parser('build')
    b.add_argument('--cache', type=Path, required=True)
    b.add_argument('--only', action='append')
    args = parser.parse_args()
    if args.cmd == 'fetch':
        return fetch()
    if args.cmd == 'register':
        return register()
    sources = json.loads(SOURCES.read_text())
    index_path = ROOT / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report = {}
    for code in args.only or SPECS:
        print(code)
        packs, failures = build(code, args.cache, sources)
        sid = SPECS[code]['sid']
        index['packs'] = [p for p in index['packs'] if p['subject_id'] != sid] + packs
        report[code] = {'packs': len(packs), 'link_only_failures': failures}
        for f in failures:
            print('  FAILED', f)
    write_json(index_path, index)
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
