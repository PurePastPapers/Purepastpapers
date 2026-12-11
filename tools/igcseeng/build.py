#!/usr/bin/env python3
"""Build source-rendered Pearson International GCSE English packs (4EA1, 4ET1, 4XEA1, 4XET1).

One scored unit per printed question (English questions have no parts). Tags come from the
printed structure, not a model: the question's number and section, the anthology texts it
names, and the set-text heading printed above it ("Of Mice and Men, John Steinbeck"). Every
tag is checked against the specification built by tools/igcseeng/build_spec.py.

Context shown with each question (all source pixels):
  * Language Paper 1: the Source Booklet extracts it is based on (Questions 1 to 3: Text One;
    Question 4: Text Two; Question 5: both), cut from the booklet bound into the public PDF;
  * Language Paper 2 Question 1: the preceding anthology text, or a direct official PDF
    link if the text is in a separate part of the composite paper;
  * Literature Paper 1 Question 1: the unseen poem printed before the question;
  * Literature anthology questions: the named poems from the poems booklet bound into the PDF.
Mark schemes (tools/igcseeng/schemes.py): the question's indicative content and its level grid.
Papers record their choice groups ("answer ONE question from Section B") so the printed total
reconciles: compulsory questions plus one option per group.

    python3 tools/igcseeng/build.py QUAL --sources DIR --candidates DIR [--only PAPER_ID ...]
"""
import argparse
import concurrent.futures
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import fitz
import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcsemaths'))
from render import SourceRenderer  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_spec as SPEC  # noqa: E402
from schemes import scheme_index  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
QUALS = {
    '4EA1': dict(slug='edxigenglang', subject='EDX_IGCSE_ENGLANG_4EA1', name='English Language A', kind='lang'),
    '4XEA1': dict(slug='edxigenglangmod', subject='EDX_IGCSE_ENGLANG_4XEA1', name='English Language A (Modular)', kind='lang'),
    '4ET1': dict(slug='edxigenglit', subject='EDX_IGCSE_ENGLIT_4ET1', name='English Literature', kind='lit'),
    '4XET1': dict(slug='edxigenglitmod', subject='EDX_IGCSE_ENGLIT_4XET1', name='English Literature (Modular)', kind='lit'),
}
LEVEL = 'International GCSE'  # display level is pending William's approval of the mock-ups
SIGNATURE = b'igcseeng-build-v6'
FURNITURE = re.compile(r'DO NOT WRITE|^\*P\d|^P\d{5}A|Turn over|^\d{1,2}$|^BLANK PAGE$|^\.{6,}|^[. ]{12,}$')
COVER = re.compile(r'Please check the examination details|Write your name here|^Pearson Edexcel International GCSE')


def norm(text):
    return re.sub(r'[^0-9a-z]+', ' ', text.lower()).strip()


def key(title):
    """A title's matching key: its first three words ("if" alone for "If–")."""
    words = norm(title).split()
    return ' '.join(words[:3])


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


class Paper:
    """Rows of every page (upright words, crop-box coordinates) and region helpers."""

    def __init__(self, path):
        self.rows, self.sizes = [], []
        with pdfplumber.open(path) as doc:
            for p in doc.pages:
                x0, y0 = p.cropbox[0], p.cropbox[1]
                self.sizes.append((p.cropbox[2] - x0, p.cropbox[3] - y0))
                words = sorted((w for w in p.extract_words() if w.get('upright', True)), key=lambda w: (w['top'], w['x0']))
                groups = []
                for w in words:
                    if groups and w['top'] - groups[-1][0]['top'] <= 2.5:
                        groups[-1].append(w)
                    else:
                        groups.append([w])
                page_rows = []
                for ws in groups:
                    ws.sort(key=lambda w: w['x0'])
                    text = ' '.join(w['text'] for w in ws)
                    top = min(w['top'] for w in ws) - y0
                    footer = top > self.sizes[-1][1] - 55  # page number, paper code, barcode
                    page_rows.append({'top': top, 'bottom': max(w['bottom'] for w in ws) - y0,
                                      'x0': ws[0]['x0'] - x0, 'text': text, 'furniture': footer or bool(FURNITURE.search(text))})
                self.rows.append(page_rows)

    def content(self, page):
        return [r for r in self.rows[page] if not r['furniture']]

    def span(self, start, end):
        """Regions from (page, y) to (page, y), trimmed to content rows on each page (0-based pages)."""
        (p0, y0), (p1, y1) = start, end
        out = []
        for pi in range(p0, p1 + 1):
            w, h = self.sizes[pi]
            lo = y0 if pi == p0 else 0
            hi = y1 if pi == p1 else h
            rows = [r for r in self.content(pi) if lo - 1 <= r['top'] < hi]
            if not rows:
                continue
            top = max(0, min(lo, rows[0]['top']) - 4) if pi == p0 else max(0, rows[0]['top'] - 6)
            bottom = min(h, max(r['bottom'] for r in rows) + 6)
            out.append({'page': pi + 1, 'bbox': [0.035, round(top / h, 6), 0.965, round(bottom / h, 6)]})
        return out

    def find(self, pattern, after=(0, -1), before=None, left=None, heading=False):
        """First content row (page, top, row) matching pattern after a position."""
        for pi, rows in enumerate(self.rows):
            for r in rows:
                if r['furniture'] or (pi, r['top']) <= after or (before and (pi, r['top']) >= before):
                    continue
                if (left is None or r['x0'] < left) and re.search(pattern, r['text']) \
                        and not (heading and re.search(r'\s\d{1,2}$', r['text'])):  # not a contents-page line
                    return pi, r['top'], r
        return None


def booklet_texts(paper):
    """Language Paper 1 Source Booklet: (Text One span, Text Two span)."""
    start = paper.find(r'Read the following extracts?\b')
    if not start:
        raise ValueError('Source Booklet not found')
    two = paper.find(r'^Text Two\b', after=(start[0], start[1]))
    if not two:
        raise ValueError('Text Two not found in the Source Booklet')
    end = None
    for pi in range(two[0], len(paper.rows)):
        for r in paper.rows[pi]:
            if (pi, r['top']) <= (two[0], two[1]):
                continue
            if re.match(r'^(BLANK PAGE|Source [Ii]nformation|Acknowledge?ments?)', r['text']) or (
                    COVER.search(r['text']) and r['top'] < 140):
                end = (pi, r['top'])
                break
        if end:
            break
    end = end or (len(paper.rows) - 1, paper.sizes[-1][1])
    one = paper.find(r'^Text One\b', after=(start[0], start[1]))
    first = (one[0], one[1]) if one and (one[0], one[1]) < (two[0], two[1]) else (start[0], start[1])
    return paper.span(first, (two[0], two[1] - 1)), paper.span((two[0], two[1]), end)


def anthology_extract_resource(paper, title, prompt_page, source_url):
    """Find the named extract on a different page of the official composite PDF."""
    title_key = norm(title)
    pages = [index + 1 for index in range(len(paper.rows))
             if index != prompt_page - 1
             and any(norm(row['text']) == title_key for row in paper.content(index))]
    if len(pages) != 1:
        raise ValueError(f'{title}: expected one anthology extract page outside page {prompt_page}, found {pages}')
    return {'kind': 'insert', 'label': f'Read {title} in the official paper (PDF)',
            'url': f"{source_url.split('#')[0]}#page={pages[0]}"}


def set_text_context(question_pdf, regions, title):
    """Name the set text when its printed heading is outside the standalone crop."""
    with fitz.open(question_pdf) as pdf:
        printed = []
        for region in regions:
            page = pdf[region['page'] - 1]
            left, top, right, bottom = region['bbox']
            clip = fitz.Rect(left * page.rect.width, top * page.rect.height,
                             right * page.rect.width, bottom * page.rect.height)
            printed.append(page.get_textbox(clip))
    if f' {norm(title)} ' in f' {norm(" ".join(printed))} ':
        return ''
    return f'<p>This question is on <em>{html.escape(title)}</em>.</p>'


def anthology_poem_resource(question_pdf, title, source_url):
    """Link to a poem that starts after another poem on a shared anthology page."""
    heading = ' '.join(title.casefold().split())
    with fitz.open(question_pdf) as pdf:
        pages = [page.number + 1 for page in pdf
                 if any(' '.join(line.casefold().split()) == heading for line in page.get_text().splitlines())]
    if len(pages) != 1:
        raise ValueError(f'{title}: expected one anthology heading, found pages {pages}')
    return {'kind': 'insert', 'label': f'Read {title} in the official poems booklet (PDF)',
            'url': f"{source_url.split('#')[0]}#page={pages[0]}"}


def poem_pages(paper, title):
    """The poems-booklet page(s) of one anthology poem: the page whose first content row is its
    title, plus following pages that continue it (no title row of another poem, not blank)."""
    titles = [t for t, a in SPEC.PART3]
    for pi, rows in enumerate(paper.rows):
        rows = [r for r in rows if not r['furniture']]
        if not rows or not norm(rows[0]['text']).startswith(key(title)):
            continue
        if len(rows) < 6:
            continue  # a contents list or a heading, not the poem
        pages = [pi]
        for nxt in range(pi + 1, len(paper.rows)):
            follow = [r for r in paper.rows[nxt] if not r['furniture']]
            if not follow or any(norm(follow[0]['text']).startswith(key(t)) for t in titles) \
                    or re.match(r'^(BLANK PAGE|Acknowledge)', follow[0]['text']):
                break
            pages.append(nxt)
        regions = []
        for p in pages:
            regions += paper.span((p, 0), (p, paper.sizes[p][1]))
        return regions
    return None


def named(text, items):
    """Titles from items named in the text, in order of appearance."""
    t = ' ' + norm(text) + ' '
    found = []
    for title, author in items:
        k = key(title)
        if title.startswith('If'):
            k = 'if'
        elif title.startswith('Sonnet 116'):
            k = 'sonnet 116'
        m = re.search(rf' {re.escape(k)} ', t)
        if m:
            found.append((m.start(), title))
    return [title for _, title in sorted(found)]


def heading_title(paper, start, items):
    """The set-text heading printed above a question ("Macbeth, William Shakespeare")."""
    best = None
    for pi in range(max(0, start[0] - 3), start[0] + 1):
        for r in paper.content(pi):
            if (pi, r['top']) >= start:
                break
            if re.search(r'\s\d{1,2}$', r['text']):
                continue  # a contents-page line ("To Kill a Mockingbird, Harper Lee 7")
            for title, author in items:
                if norm(r['text']).startswith(key(title)) and norm(author.split(' (')[0]).split()[-1] in norm(r['text']):
                    best = title
    return best


def preview(text, n):
    """The question's own wording: from its printed number, without section rubrics, poem lines or tariffs."""
    m = re.search(rf'(?:^|\s)(?:EITHER |OR )?{n} (?=[A-Z‘’\'“])', text)
    body = text[m.end():] if m else text
    body = re.sub(r'\(\d+\)|\(Total for Question.*', '', body)
    return re.sub(r'\s+', ' ', body).strip()[:240]


def build_paper(cfg, paper_info, candidate, sources, repo, spec_ids):
    pid = paper_info['paper_id']
    qp = sources / f'{pid}__question_paper.pdf'
    ms = sources / f'{pid}__mark_scheme.pdf'
    if hashlib.sha256(qp.read_bytes()).hexdigest() != paper_info['documents']['question_paper']['sha256'] \
            or hashlib.sha256(qp.read_bytes()).hexdigest() != candidate['source_sha256']:
        raise ValueError('Question source revision mismatch')
    ms_sha = hashlib.sha256(ms.read_bytes()).hexdigest()
    if ms_sha != paper_info['documents']['mark_scheme']['sha256']:
        raise ValueError('Scheme source revision mismatch')
    questions = candidate['questions']
    if not questions:
        raise ValueError('No text layer (image-only paper)')
    lang = cfg['kind'] == 'lang'
    number = paper_info['assessment_paper']
    schemes = scheme_index(ms, [q['number'] for q in questions], [q['number'] for q in questions if q['marks'] < 10])
    paper = Paper(qp)
    renderer, scheme_renderer = SourceRenderer(qp), SourceRenderer(ms)
    root = repo / 'assets' / cfg['slug'] / pid
    rel = lambda path: path.relative_to(repo).as_posix()
    sid = lambda code: spec_ids[code]
    booklet = booklet_texts(paper) if lang and number == '1' else None
    context_files = {}

    def context_image(name, regions):
        if name not in context_files:
            path = root / f'{name}.webp'
            renderer.render(regions, path)
            context_files[name] = path
        return context_files[name]

    records, groups, excluded = [], {}, []
    for q in questions:
        n = int(q['number'])
        h = paper.sizes[q['regions'][0]['page'] - 1][1]
        start = (q['regions'][0]['page'] - 1, q['regions'][0]['bbox'][1] * h)
        tariff = q['parts'][-1]
        number_row = paper.find(rf'^(EITHER |OR )?{n}\b', after=(start[0], start[1] - 2), left=100)
        if number_row and number_row[0] > start[0] + 1:
            number_row = None
        end = (tariff['page'] - 1, tariff['bottom'] + 7)
        text = ' '.join(q['text'].split())
        contexts, primary, crossover, route, section = [], [], [], None, None
        extract_resource = None
        if lang and number == '1':
            if n <= 3:
                primary, section = ['R.1'], 'Section A: Reading'
                contexts = [('Text_One', booklet[0], 'Text One (Source Booklet)')]
            elif n == 4:
                texts = named(text, SPEC.PART1)
                primary, section = ['R.2'], 'Section A: Reading'
                contexts = [('Text_Two', booklet[1], 'Text Two (Source Booklet)')]
                if texts:
                    primary.append(f'N.{[t for t, a in SPEC.PART1].index(texts[0]) + 1}')
                    route = texts[0]
            elif n == 5:
                primary, section = ['R.3'], 'Section A: Reading'
                contexts = [('Text_One', booklet[0], 'Text One (Source Booklet)'), ('Text_Two', booklet[1], 'Text Two (Source Booklet)')]
                two = named(' '.join(q['text'] for q in questions if q['number'] == '4'), SPEC.PART1)
                if two:
                    crossover.append(f'N.{[t for t, a in SPEC.PART1].index(two[0]) + 1}')
            else:
                primary, section = ['W.1'], 'Section B: Transactional Writing'
                groups.setdefault('B', []).append(n)
        elif lang:
            if n == 1:
                texts = named(text, SPEC.PART2)
                primary, section = ['E.1'], 'Section A: Reading'
                if texts:
                    primary.append(f'T.{[t for t, a in SPEC.PART2].index(texts[0]) + 1}')
                    route = texts[0]
                head = paper.find(r'^SECTION A\b', after=(max(0, start[0] - 3), -1), before=(start[0], start[1] + 1), heading=True)
                lead = (head[0], head[1]) if head else None
                if number_row and lead:
                    contexts = [('Section_A_text', paper.span(lead, (number_row[0], number_row[1] - 2)), 'The anthology text')]
                    start = (number_row[0], number_row[1])
                elif route:
                    extract_resource = anthology_extract_resource(
                        paper, route, start[0] + 1, paper_info['documents']['question_paper']['url'])
            else:
                primary, section = ['W.2'], 'Section B: Imaginative Writing'
                groups.setdefault('B', []).append(n)
                if re.search(r'images? provided', text):
                    # the two images are printed after the tariff, before the answer pages
                    img = paper.find(r'^Image 2\b', after=(end[0], end[1] - 8))
                    if img and img[0] <= end[0] + 1:
                        end = (img[0], img[1] + 20)
                        last = [r for r in paper.content(img[0]) if r['top'] > img[1]]
                        end = (img[0], (last[0]['top'] - 2) if last else paper.sizes[img[0]][1])
        else:
            if n == 1 and number == '1':
                primary, section = ['U.1'], 'Section A: Unseen Poetry'
                head = paper.find(r'^SECTION A\b', after=(max(0, start[0] - 3), -1), before=(start[0], start[1] + 1), heading=True)
                if number_row and head:
                    contexts = [('Unseen_poem', paper.span((head[0], head[1]), (number_row[0], number_row[1] - 2)), 'The unseen poem')]
                    start = (number_row[0], number_row[1])
            else:
                poems = named(text, SPEC.PART3) if number == '1' and q['marks'] == 30 else []
                title = None if poems else heading_title(paper, start if not number_row else (number_row[0], number_row[1]),
                                      SPEC.PROSE + SPEC.DRAMA + SPEC.HERITAGE)
                if poems:
                    section = 'Section B: Anthology Poetry'
                    codes = [f'P.{[t for t, a in SPEC.PART3].index(t) + 1}' for t in poems]
                    primary = codes[:2]
                    route = poems[0]
                    groups.setdefault('anthology', []).append(n)
                    for t in poems[:2]:
                        regions = poem_pages(paper, t)
                        if regions:
                            contexts.append((f'Poem_{norm(t).replace(" ", "_")[:30]}', regions, t))
                        else:
                            poem_resources.append(anthology_poem_resource(
                                qp, t, paper_info['documents']['question_paper']['url']))
                elif title:
                    lists = [('M', SPEC.PROSE, 'Modern Prose', 'prose'), ('D', SPEC.DRAMA, 'Modern Drama', 'drama'),
                             ('H', SPEC.HERITAGE, 'Literary Heritage Texts', 'heritage')]
                    for code, items, name, group in lists:
                        titles = [t for t, a in items]
                        if title in titles:
                            primary = [f'{code}.{titles.index(title) + 1}']
                            route, section = title, name
                            groups.setdefault(group, []).append(n)
                else:
                    raise ValueError(f'Q{n}: no anthology poem or set-text heading found')
        if not primary:
            raise ValueError(f'Q{n}: untagged')
        primary_ids = [sid(c) for c in primary]
        crossover_ids = [sid(c) for c in crossover if c not in primary]
        regions = paper.span(start, end)
        if not regions:
            raise ValueError(f'Q{n}: empty question region')
        image = root / f'Q{n:02}_U01.webp'
        renderer.render(regions, image)
        scheme_image = root / f'Q{n:02}_scheme.webp'
        scheme_renderer.render(schemes[q['number']], scheme_image)
        marks = q['marks']
        record = {
            'question_id': f'{pid}_Q{n:02}_U01', 'parent_question_id': f'{pid}_Q{n:02}',
            'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid, 'subject_id': cfg['subject'],
            'board': 'Edexcel', 'level': LEVEL, 'subject': cfg['name'], 'tier': None,
            'spec_code': paper_info['qualification_code'], 'qualification_code': paper_info['qualification_code'],
            'is_as': False, 'is_official_sample': False, 'subject_category': 'Humanities (Essay)',
            'year': paper_info['year'], 'series': paper_info['series'], 'component': paper_info['component'],
            'question_number': q['number'], 'marks': marks,
            'estimated_minutes': max(1, round(marks * paper_info['duration_minutes'] / paper_info['max_marks'])),
            'difficulty': 'easy' if marks <= 5 else 'medium' if marks <= 12 else 'hard',
            'section': section, 'primary_spec_points': primary_ids, 'crossover_spec_points': crossover_ids,
            'preview_text': preview(text, n),
            'include_in_custom_pool': True, 'extended_response': marks >= 12,
            'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '',
                        'mark_scheme_image_url': rel(scheme_image)},
            'scheme_scope': 'whole_question', 'scheme_question_number': q['number'], 'context': {},
            'provenance': {'review_status': 'rule_tagged_lead_checked', 'reviewer_type': 'model',
                           'question_source_sha256': candidate['source_sha256'], 'scheme_source_sha256': ms_sha,
                           'original_question_source_sha256': paper_info['documents']['question_paper']['sha256'],
                           'original_scheme_source_sha256': paper_info['documents']['mark_scheme']['sha256'],
                           'question_page_offset': 0, 'scheme_page_offset': 0,
                           'source_regions': regions, 'scheme_regions': schemes[q['number']],
                           'context_regions': {label: rs for _, rs, label in contexts},
                           'original_parts': [''], 'original_tariff_indices': [0],
                           'official_codes': primary, 'related_codes': crossover,
                           'difficulty_basis': f'{marks}-mark {"levels-marked essay" if marks >= 12 else "point-marked item"}',
                           'context_basis': 'shared_stem' if contexts or extract_resource else 'independent',
                           'specification_version': json.loads((ROOT / 'data/specs' / f"{cfg['subject']}.json").read_text())['specification_version'],
                           'qualification_code': paper_info['qualification_code'], 'extraction_version': 'igcseeng-layout-v1'},
        }
        if route:
            record['route_title'] = route
        if extract_resource:
            record['context']['official_resources'] = [extract_resource]
        if poem_resources:
            record['context']['official_resources'] = poem_resources
            record['provenance']['context_basis'] = 'shared_stem'
        if not lang and route and primary[0].startswith(('M.', 'D.', 'H.')):
            set_text = set_text_context(qp, regions, route)
            if set_text:
                record['context']['shared_stem_html'] = set_text
                record['provenance']['context_basis'] = 'shared_stem'
        if contexts:
            imgs = ''.join(f'<figure><figcaption>{html.escape(label)}</figcaption><img data-math-image="{rel(context_image(name, rs))}" '
                           f'alt="{html.escape(label)}" /></figure>' for name, rs, label in contexts if rs)
            record['context']['shared_stem_html'] = '<p>Source text for this question:</p>' + imgs
        records.append(record)
    # choice groups: one option per group counts towards the printed total
    by_n = {int(r['question_number']): r['question_id'] for r in records}
    choice_groups = [[by_n[n] for n in members] for members in groups.values() if len(members) > 1]
    optional = {n for members in groups.values() for n in members}
    total = sum(r['marks'] for r in records if int(r['question_number']) not in optional) + \
        sum(max(r['marks'] for r in records if int(r['question_number']) in members) for members in groups.values())
    if total != paper_info['max_marks']:
        raise ValueError(f'Compulsory plus one option per section = {total}, printed total {paper_info["max_marks"]}; groups {groups}; compulsory {sorted(set(by_n) - optional)}')
    title = f"{paper_info['series']} {paper_info['year']} · {paper_info['component_title']}"
    docs = paper_info['documents']
    notes = {'lang1': 'Answer all questions in Section A and one question from Section B.',
             'lang2': 'Answer the question in Section A and one question from Section B.',
             'lit1': 'Answer the question in Section A and one question from each other section, on your set text.',
             'lit2': 'Answer one question on your modern drama text and one on your literary heritage text.'}
    runtime = {'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': cfg['subject'], 'board': 'Edexcel',
               'level': LEVEL, 'subject': cfg['name'], 'tier': None, 'spec_code': paper_info['qualification_code'],
               'year': paper_info['year'], 'series': paper_info['series'], 'paper_code': paper_info['component'],
               'title': title, 'calculator': None, 'total_marks': paper_info['max_marks'],
               'duration_minutes': paper_info['duration_minutes'], 'qualification_code': paper_info['qualification_code'],
               'is_as': False, 'question_ids': [r['question_id'] for r in records], 'is_official_sample': False,
               'choice_groups': choice_groups, 'choice_note': notes[cfg['kind'] + number],
               'full_paper_pdf_url': docs['question_paper']['url'], 'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
               'official_source_url': docs['question_paper']['url'],
               'examiner_report_url': docs.get('examiner_report', {}).get('url')}
    if excluded:
        runtime['excluded_questions'] = excluded
    return {'pack_id': pid.lower(), 'papers': [runtime], 'questions': records}


def job(args):
    qual, paper_info, cand_path, sources, repo = args
    cfg = QUALS[qual]
    pid = paper_info['paper_id']
    target = repo / 'data/packs' / cfg['slug'] / f'{pid}.json'
    try:
        candidate = json.loads(cand_path.read_text())
        signature = hashlib.sha256(SIGNATURE + cand_path.read_bytes() + json.dumps(paper_info, sort_keys=True).encode()).hexdigest()
        if target.exists() and json.loads(target.read_text()).get('build_signature') == signature:
            pack = json.loads(target.read_text())
            return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions']), 'resumed': True}
        spec = json.loads((repo / 'data/specs' / f"{cfg['subject']}.json").read_text())
        spec_ids = {p['code']: p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
        pack = build_paper(cfg, paper_info, candidate, sources / cfg['slug'], repo, spec_ids)
        pack['build_signature'] = signature
        write_json(target, pack)
        return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions']),
                'marks_offered': sum(q['marks'] for q in pack['questions'])}
    except Exception as e:  # noqa: BLE001
        return {'paper_id': pid, 'status': 'needs_review', 'error': str(e)[:300]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('qual', choices=sorted(QUALS))
    ap.add_argument('--sources', type=Path, required=True)
    ap.add_argument('--candidates', type=Path, required=True)
    ap.add_argument('--repo', type=Path, default=ROOT)
    ap.add_argument('--only', action='extend', nargs='+')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    cfg = QUALS[a.qual]
    papers = json.loads((a.repo / 'data/imports' / cfg['slug'] / 'papers.json').read_text())['papers']
    jobs = [(a.qual, p, a.candidates / f"{p['paper_id']}.json", a.sources, a.repo.resolve())
            for p in papers if not a.only or p['paper_id'] in a.only]
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
        for result in pool.map(job, jobs):
            status.append(result)
            if result['status'] != 'built':
                print(result, flush=True)
    write_json(a.repo / 'data/imports' / cfg['slug'] / 'build-status.json', status)
    print(a.qual, sum(s['status'] == 'built' for s in status), 'of', len(status), 'built')


if __name__ == '__main__':
    main()
