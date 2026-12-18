#!/usr/bin/env python3
"""Build source-rendered OCR Cambridge Technicals Level 3 packs: Applied Business
(Units 1, 2, 3) and Sport and Physical Activity (Units 1, 3).

Usage: build.py --research DIR [--only PAPER ...]
  DIR holds sources/ (inventory.py), candidates/ (extract.py) and reviews/ (tags.py).

One scored unit per printed tariff (a joint tariff such as "[1] ... [2]" on one part is
one unit). Unscored context is attached visibly and never counted:
  * the question stem and the part lead-in, as printed;
  * Business Unit 1: the Section B instructions plus OCR's research brief (insert or
    pre-release, page 2) on every Section B unit, and the Section C business scenario on
    every Section C unit; organisation charts printed sideways are turned upright;
  * Business Unit 2: the "Text N" passage on every part of question N;
  * Business Unit 3: the case study (insert or pre-release, pages 2 onward) on every unit.
Answer-only furniture (tick instructions, draft boxes, "Name of business" lines) is not
context. Images are lossless source pixels.
"""
import argparse
import concurrent.futures
import hashlib
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'physics'))
sys.path.insert(0, str(HERE))
from render import SourceRenderer  # noqa: E402
from schemes import scheme_regions  # noqa: E402

REPO = HERE.parents[1]
SIGNATURE = b'ctec-build-v1'
SCALE = 1.6
SUBJECTS = {
    'OCR_L3_BUS_CTEC': {'slug': 'ctecbus', 'subject': 'Applied Business'},
    'OCR_L3_SPORT_CTEC': {'slug': 'ctecsport', 'subject': 'Sport'},
}

# Furniture that sits between a tariff and the next label but is answer space, not context.
DROP = re.compile(r'^(?:(?:Answer all the questions\.?\s*)?Put a tick|You may use this|Use the space below|To: |'
                  r'Name of business|\d+ \.{6})', re.I)
START = re.compile(r'^(Text \d+\b|Business scenario|Read the)', re.I)

# OCR removed this appendix from the public insert for third-party copyright.
EXCLUDE = {
    'OCR_CTECBUS_2025_JANUARY_U3': {
        '2(a)': 'OCR removed Appendix 1 of the insert (third-party copyright) from the public paper; this part needs its data.',
        '2(b)': 'OCR removed Appendix 1 of the insert (third-party copyright) from the public paper; this part needs its data.',
    },
}

# Organisation charts printed sideways on a question-paper page, and the units that use them.
ROTATED = {
    'OCR_CTECBUS_2022_JUNE_U1': {13: ('Fig. 1: organisation chart (question paper page 13)', ['28'])},
    'OCR_CTECBUS_2025_JANUARY_U1': {16: ('Fig. 1: organisation chart (question paper page 16)', ['28'])},
}

# OCR's public 2025 June Unit 1 insert link serves the 2024 June research brief, which
# does not match the 2025 questions, so it is not attached.
# Unit 1 Section B is written around each year's pre-release research brief, so old
# Section B questions are held out of practice and paper sittings (William, 18 Dec 2026).
PRE_RELEASE_HELD = "Unit 1 Section B is based on OCR's pre-release research brief, which changes every year, so these questions are left out of Practice and Past papers for now. Prepare for Section B with this year's pre-release from your teacher."
NO_BRIEF = {'OCR_CTECBUS_2025_JUNE_U1': 'OCR\'s public insert for this series is the June 2024 research brief, so it is not attached.'}

# The mark scheme prints Q21's level descriptors as full-width rows with no ruled table.
SCHEME_FALLBACK = {'OCR_CTECSPORT_2024_JUNE_U1': {'21': '21*'}}

# Reviewed answer dependencies, not merely parts that share a printed introduction.
ANSWER_PREREQUISITES = {
    'OCR_CTECSPORT_2021_JANUARY_U1': {'20(b)': '20(a)'},
    'OCR_CTECSPORT_2022_JANUARY_U1': {'20(b)': '20(a)'},
    'OCR_CTECSPORT_2024_JUNE_U3': {'1(d)(ii)': '1(d)(i)'},
}

# Q20(a) prints a figure between its two extracted text blocks.
RESTORE_BETWEEN_SOURCE_REGIONS = {('OCR_CTECSPORT_2022_JANUARY_U1', '20(a)')}

# A list printed in the preceding prompt is context, not a pupil's earlier answer.
CONTEXT_BRIDGES = {
    ('OCR_CTECSPORT_2023_JUNE_U1', '12(b)'):
        '<p>Other than articular cartilage, ligaments and the synovial membrane.</p>',
}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def slug(label):
    q, *rest = label.replace(')', '').split('(')
    return f'Q{int(q):02}' + ''.join(f'_{x}' for x in rest)


def overlaps(a, b):
    return a['page'] == b['page'] and a['bbox'][1] < b['bbox'][3] - 0.002 and b['bbox'][1] < a['bbox'][3] - 0.002


def trim_to_start(pdf, regions):
    """Cut a preamble so it starts at its 'Text N' / 'Business scenario' line."""
    for i, r in enumerate(regions):
        page = pdf.pages[r['page'] - 1]
        lines = {}
        for w in page.extract_words():
            if r['bbox'][1] * page.height <= w['top'] <= r['bbox'][3] * page.height:
                lines.setdefault(round(w['top']), []).append(w)
        for top in sorted(lines):
            text = ' '.join(w['text'] for w in sorted(lines[top], key=lambda w: w['x0']))
            if START.match(text):
                box = list(r['bbox'])
                box[1] = round((top - 5) / page.height, 6)
                return [{'page': r['page'], 'bbox': box}, *regions[i + 1:]]
    return regions


HEADER_WORDS = {'Question', 'Answer', 'Marks', 'Mark', 'Guidance', 'AO', 'element'}


def trim_header_rows(pdf, regions):
    """Drop trailing scheme pieces that hold only the table's repeated header row."""
    regions = list(regions)
    while len(regions) > 1:
        r = regions[-1]
        page = pdf.pages[r['page'] - 1]
        words = {w['text'] for w in page.extract_words() if r['bbox'][1] * page.height < w['top'] < r['bbox'][3] * page.height}
        if words and not words <= HEADER_WORDS:
            break
        regions.pop()
    return regions


def line_safe(path, page_no, y):
    """Move a horizontal cut (fraction of page height) below any text line it slices."""
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[page_no - 1]
        pt = y * page.height
        for w in page.extract_words():
            if w['top'] < pt < w['bottom'] - 1:
                pt = max(pt, w['bottom'] + 2)
        return round(pt / page.height, 6)


def ink_box(image, pad=10):
    grey = ImageOps.invert(image.convert('L')).point(lambda v: 255 if v > 12 else 0)
    box = grey.getbbox()
    if not box:
        raise ValueError('Blank source page')
    return (max(0, box[0] - pad), max(0, box[1] - pad), min(image.width, box[2] + pad), min(image.height, box[3] + pad))


def content_limits(page):
    """Top and bottom (points) of a page's printed content, without running header,
    footer and OCR's copyright block."""
    words = page.extract_words()
    bottom = page.height - 30
    for w in words:
        if w['text'] == '©' and w['top'] > page.height * 0.85:
            bottom = min(bottom, w['top'] - 4)
    # Back-cover block: a full-width rule, the OCR logo and the copyright paragraph.
    for line in page.lines:
        if line['width'] > 400 and line['top'] > page.height * 0.55:
            below = ' '.join(w['text'] for w in words if w['top'] > line['top'])
            if re.search(r'Copyright|OCR is|Cambridge Assessment|Cambridge University', below):
                bottom = min(bottom, line['top'] - 4)
    text = ' '.join(w['text'] for w in words)
    if 'Copyright Information' in text:
        tops = [w['top'] for w in words if w['text'] == 'Oxford' and w['top'] > 60]
        if tops:
            bottom = min(bottom, min(tops) - 6)
    top = 50
    if re.search(r'removed due to third.party copyright', text, re.I):
        # Keep what follows OCR's black copyright box, from the next appendix heading.
        notice = min(w['top'] for w in words if w['text'].lower() == 'removed')
        after = [w['top'] for w in words if w['text'] == 'Appendix' and w['top'] > notice + 20]
        if after:
            top = min(after) - 8
        elif notice - 8 > top + 40:
            # Drop the removed appendix's heading with its grey notice box.
            heads = [w['top'] for w in words if w['text'] == 'Appendix' and notice - 60 < w['top'] < notice]
            bottom = min(bottom, (max(heads) if heads else notice) - 8)
        else:
            return None
    return top, bottom


def render_page_content(path, page_index, target, rotate=False):
    """Lossless crop of a page's content area, optionally turned upright."""
    doc = pdfium.PdfDocument(path)
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[page_index]
        limits = content_limits(page)
        if limits is None:
            return None
        top, bottom = limits
        height = page.height
    image = doc[page_index].render(scale=SCALE).to_pil().convert('RGB')
    k = image.height / height
    image = image.crop((0, round(top * k), image.width, round(bottom * k)))
    if rotate:
        image = image.rotate(-90, expand=True, fillcolor='white')
    image = image.crop(ink_box(image))
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, lossless=True)
    return {'page': page_index + 1, 'content_top_pt': round(top, 1), 'content_bottom_pt': round(bottom, 1), 'rotated': rotate}


def case_study_pages(path):
    """Content pages of a Unit 3 case study or Unit 1 research brief: skip the cover,
    blank pages and the copyright-only page."""
    keep = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = (page.extract_text() or '').strip()
            if i == 0 or 'BLANK PAGE' in text or text.startswith('Oxford Cambridge and RSA'):
                continue
            keep.append((i, text))
    return keep


def fallback_scheme(path, marker):
    """Rows from a full-width question row (e.g. '21*') to the end of the scheme."""
    regions = []
    with pdfplumber.open(path) as pdf:
        started = False
        for i, page in enumerate(pdf.pages):
            words = page.extract_words()
            text = ' '.join(w['text'] for w in words)
            if started and ('If you ever have any questions' in text or 'Need to get in touch' in text):
                break
            top = None
            if not started:
                hit = [w for w in words if w['text'] == marker and w['x0'] < 120]
                if not hit:
                    continue
                started, top = True, hit[0]['top'] - 6
            body = [w for w in words if 50 < w['top'] < page.height - 45 and not re.match(r'^©', w['text'])]
            bottom = max(w['bottom'] for w in body) + 6
            top = top if top is not None else min(w['top'] for w in body) - 6
            regions.append({'page': i + 1, 'bbox': [round(25 / page.width, 6), round(top / page.height, 6),
                                                   round((page.width - 25) / page.width, 6), round(bottom / page.height, 6)]})
    if not regions:
        raise ValueError(f'No fallback scheme rows for {marker}')
    return regions


def intro_label(key, text):
    first = text.strip().split('\n', 1)[0]
    if m := re.match(r'Text \d+', first):
        return m.group(0)
    if key.startswith('P'):
        for line in text.split('\n')[:3]:
            if line.startswith('Business scenario'):
                return line.strip()
        if 'research' in text and 'brief' in text:
            return 'Section B instructions'
        if 'scenario' in text.lower():
            return 'Business scenario'
        part = key[1:]
        return f'Question {part}' if '(' not in part else f'Part {part}'
    return f'Question {key}' if '(' not in key else f'Part {key}'


def build_paper(paper, research, spec):
    pid, subject_id = paper['paper_id'], paper['subject_id']
    meta = SUBJECTS[subject_id]
    cand = json.loads((research / 'candidates' / f'{pid}.json').read_text())
    review = json.loads((research / 'reviews' / f'{pid}.json').read_text())
    docs = paper['documents']
    qp, ms = research / 'sources' / docs['question_paper']['file_name'], research / 'sources' / docs['mark_scheme']['file_name']
    if review.get('reviewer_type') != 'model':
        raise ValueError('Review must be labelled as a model review')
    if not (review['source_sha256'] == cand['source_sha256'] == sha(qp) == docs['question_paper']['sha256']):
        raise ValueError('Question source revision mismatch')
    if cand['exceptions'] or cand['total_marks'] != paper['max_marks']:
        raise ValueError('Extraction exceptions or total mismatch')
    ms_sha = sha(ms)
    if ms_sha != docs['mark_scheme']['sha256']:
        raise ValueError('Scheme source revision mismatch')
    reviewed = {u['label']: u for u in review['units']}
    if set(reviewed) != {u['label'] for u in cand['units']}:
        raise ValueError('Reviews must cover exactly the units')
    leaves = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
    excluded = EXCLUDE.get(pid, {})
    labels = [u['label'] for u in cand['units']]
    schemes, _ = scheme_regions(ms, labels)
    for label, marker in SCHEME_FALLBACK.get(pid, {}).items():
        if label not in schemes:
            schemes[label] = {'regions': fallback_scheme(ms, marker), 'scope': 'unit', 'fallback': True}
    with pdfplumber.open(ms) as pdf:
        for entry in schemes.values():
            entry['regions'] = trim_header_rows(pdf, entry['regions'])
    missing = [l for l in labels if l not in schemes and l not in excluded]
    if missing:
        raise ValueError(f'No scheme rows for {missing}')

    units = [dict(u, regions=[dict(r, bbox=list(r['bbox'])) for r in u['regions']]) for u in cand['units']]
    context = {k: dict(v, regions=[dict(r, bbox=list(r['bbox'])) for r in v['regions']]) for k, v in cand['context'].items()}
    unit_no = paper['unit_number']
    is_bus = subject_id == 'OCR_L3_BUS_CTEC'

    with pdfplumber.open(qp) as pdf:
        for key, ctx in context.items():
            text = ctx['text'].strip()
            if key.startswith('P') and not START.match(text) and re.search(r'^(Text \d+|Business scenario)', text, re.M):
                ctx['regions'] = trim_to_start(pdf, ctx['regions'])
                ctx['trimmed_to_start'] = True
                ctx['text'] = text[re.search(r'^(Text \d+|Business scenario)', text, re.M).start():]
    # Context crops must not repeat a unit's own rows. A context block that starts inside a
    # unit's crop (e.g. a figure printed under a part, after its tariff) belongs to that unit.
    absorbed = set()
    for key, ctx in context.items():
        if DROP.match(ctx['text'].strip()):
            continue
        for r in ctx['regions']:
            for u in units:
                for s in u['regions']:
                    if not overlaps(r, s):
                        continue
                    if s['bbox'][1] > r['bbox'][1] + 0.002:
                        cut = line_safe(qp, s['page'], min(r['bbox'][3], s['bbox'][1]))
                        r['bbox'][3] = cut
                        s['bbox'][1] = max(s['bbox'][1], cut)
                    elif r['bbox'][1] < s['bbox'][3] - 0.01:
                        s['bbox'][3] = round(max(s['bbox'][3], r['bbox'][3]), 6)
                        absorbed.add(key)

    def usable(key):
        ctx = context[key]
        if re.fullmatch(r'\d+\s+(?:Refer to|Use) Texts? \d+\.?', ctx['text'].strip()):
            return False   # the passage itself is attached; the pointer adds nothing
        return key not in absorbed and not DROP.match(ctx['text'].strip()) and all(r['bbox'][3] - r['bbox'][1] > 0.012 for r in ctx['regions'])

    section_intro = {}
    if is_bus and unit_no == 1:
        for key, ctx in context.items():
            if key in ('P21', 'P26') and usable(key):
                section_intro[ctx.get('section') or ('B' if key == 'P21' else 'C')] = key

    qr, sr = SourceRenderer(qp, scale=SCALE), SourceRenderer(ms, scale=SCALE)
    root = REPO / 'assets' / meta['slug'] / pid
    rel = lambda p: p.relative_to(REPO).as_posix()
    rendered_ctx, figure_regions = {}, {}

    def ctx_image(key):
        if key not in rendered_ctx:
            target = root / f"CTX_{slug(key[1:]) if key.startswith('P') else slug(key)}{'_P' if key.startswith('P') else ''}.webp"
            qr.render(context[key]['regions'], target)
            rendered_ctx[key] = rel(target)
        return rendered_ctx[key]

    # Shared figures: research brief, case study pages, sideways charts.
    shared_figures = []
    brief = docs.get('insert') or docs.get('pre_release')
    source_kind = 'insert' if docs.get('insert') else 'pre_release'
    if is_bus and unit_no == 3:
        path = research / 'sources' / brief['file_name']
        if sha(path) != brief['sha256']:
            raise ValueError('Case study source revision mismatch')
        for i, text in case_study_pages(path):
            target = root / f'CASE_STUDY_P{i + 1}.webp'
            rendered = render_page_content(path, i, target)
            if rendered is None:
                continue
            figure_regions[target.name] = rendered
            heading = text.split('\n')[1].strip() if '\n' in text else ''
            label = f"Case study, page {i + 1}" + (f": {heading}" if heading and not heading[0].isdigit() and len(heading) < 70 else '')
            shared_figures.append({'label': label, 'source': 'insert', 'image_url': rel(target)})
    brief_figure = None
    if is_bus and unit_no == 1 and pid not in NO_BRIEF:
        path = research / 'sources' / brief['file_name']
        if sha(path) != brief['sha256']:
            raise ValueError('Research brief source revision mismatch')
        pages = [i for i, text in case_study_pages(path) if 'Pre-release research brief' in text]
        if len(pages) != 1:
            raise ValueError('Research brief page not found')
        target = root / 'RESEARCH_BRIEF.webp'
        figure_regions[target.name] = render_page_content(path, pages[0], target)
        brief_figure = {'label': 'Pre-release research brief (clean copy given in the exam)', 'source': 'insert', 'image_url': rel(target)}
    rotated = {}
    for page, (label, users) in ROTATED.get(pid, {}).items():
        if page not in cand['rotated_pages']:
            raise ValueError(f'Page {page} is not a rotated page')
        target = root / f'FIG_PAGE{page}.webp'
        figure_regions[target.name] = render_page_content(qp, page - 1, target, rotate=True)
        for u in users:
            rotated.setdefault(u, []).append({'label': label, 'source': 'question_paper', 'image_url': rel(target)})

    records, excluded_rows = [], []
    for u in units:
        label = u['label']
        if label in excluded:
            excluded_rows.append({'question_number': label, 'marks': u['marks'], 'reason': excluded[label]})
            continue
        rv = reviewed[label]
        primary, crossover = list(rv['primary']), [t for t in rv['crossover'] if t not in rv['primary']]
        if not primary or any(t not in leaves for t in primary + crossover):
            raise ValueError(f'{label}: invalid tags')
        name = slug(label)
        prerequisite = ANSWER_PREREQUISITES.get(pid, {}).get(label)
        if prerequisite is not None and (prerequisite not in labels[:labels.index(label)] or prerequisite in excluded):
            raise ValueError(f'{label}: prerequisite is not an earlier available part')
        if (pid, label) in RESTORE_BETWEEN_SOURCE_REGIONS and len(u['regions']) > 1:
            first, last = u['regions'][0], u['regions'][-1]
            if first['page'] != last['page']:
                raise ValueError(f'{label}: intervening figure is no longer on the same page')
            u['regions'] = [{'page': first['page'], 'bbox': [
                first['bbox'][0], first['bbox'][1], last['bbox'][2], last['bbox'][3],
            ]}]
        image, scheme_image = root / f'{name}.webp', root / f'{name}_scheme.webp'
        qr.render(u['regions'], image)
        sr.render(schemes[label]['regions'], scheme_image)
        keys = list(u.get('context', []))
        section = u.get('section')
        if section in section_intro and section_intro[section] not in keys:
            keys.insert(0, section_intro[section])
        intros = []
        for key in keys:
            if key not in context or not usable(key):
                continue
            url = ctx_image(key)
            if all(i['image_url'] != url for i in intros):
                intros.append({'label': intro_label(key, context[key]['text']), 'image_url': url})
        figures = list(shared_figures)
        if brief_figure and section == 'B':
            figures.append(brief_figure)
        figures += rotated.get(label, [])
        q = u['question']
        ctx_out = {}
        if intros:
            ctx_out['intros'] = intros
        if figures:
            ctx_out['figures'] = figures
        if is_bus and unit_no == 1 and section == 'B':
            ctx_out['required_stimulus_unavailable'] = PRE_RELEASE_HELD
        if (pid, label) in CONTEXT_BRIDGES:
            ctx_out['shared_stem_html'] = CONTEXT_BRIDGES[pid, label]
        scope = schemes[label]['scope']
        record = {
            'question_id': f'{pid}_{name}' + ('' if '(' in label else '_W'), 'parent_question_id': f'{pid}_Q{int(q):02}',
            'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid, 'subject_id': subject_id,
            'board': 'OCR', 'level': 'Level 3', 'subject': meta['subject'], 'spec_code': 'Cambridge Technical',
            'qualification_code': 'Cambridge Technical', 'is_as': False, 'is_official_sample': False,
            'subject_category': 'Applied / Vocational', 'year': paper['year'], 'series': paper['series'],
            'component': paper['unit'], 'question_number': q, **({'part_label': label[len(q):]} if '(' in label else {}),
            'marks': u['marks'], 'estimated_minutes': max(1, round(u['marks'] * paper['duration_minutes'] / paper['max_marks'])),
            'difficulty': rv['difficulty'], 'introduced_year': 12,
            'primary_spec_points': primary, 'crossover_spec_points': crossover,
            'preview_text': rv['summary'], 'include_in_custom_pool': True, 'extended_response': bool(u['extended_response']),
            **({'multiple_choice': True} if u.get('multiple_choice') else {}),
            'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '',
                        'mark_scheme_image_url': rel(scheme_image)},
            'scheme_scope': 'part' if scope == 'unit' else 'parent_part',
            'scheme_question_number': label, 'context': ctx_out,
            **({'depends_on_question_ids': [f'{pid}_{slug(prerequisite)}']} if prerequisite else {}),
            'provenance': {
                'review_status': 'model_reviewed', 'reviewer_type': 'model',
                'question_source_sha256': cand['source_sha256'], 'scheme_source_sha256': ms_sha,
                'source_regions': u['regions'], 'scheme_regions': schemes[label]['regions'],
                'original_parts': [label], 'original_tariff_indices': list(range(1 + len(u.get('joint_tariffs') or []))) if u.get('joint_tariffs') else [0],
                'difficulty_basis': rv['difficulty_basis'], 'tag_confidence': rv.get('confidence', 'ok'),
                'context_basis': (
                    'requires the response to the earlier printed part' if prerequisite else
                    'printed introductions, passages and case-study material attached as unscored context' if ctx_out else
                    'independent'
                ),
                'content_year_basis': 'Cambridge Technicals units are not split by school year; recorded as Year 12',
                'extraction_version': cand['extraction_version'],
                **({'joint_tariffs': u['joint_tariffs']} if u.get('joint_tariffs') else {}),
                **({'scheme_fallback': 'full-width level rows to the end of the scheme'} if schemes[label].get('fallback') else {}),
                **({'figure_regions': {Path(f['image_url']).name: figure_regions[Path(f['image_url']).name] for f in figures}} if figures else {}),
                **({'figure_source_sha256': brief['sha256'], 'figure_source_kind': source_kind} if any(f['source'] == 'insert' for f in figures) else {}),
            },
        }
        if record['scheme_scope'] == 'parent_part':
            record['scheme_part'] = label.rsplit('(', 1)[0]
        records.append(record)
    if sum(r['marks'] for r in records) + sum(e['marks'] for e in excluded_rows) != paper['max_marks']:
        raise ValueError('Units do not reconcile to the booklet')
    title = f"{paper['series']} {paper['year']} · Unit {unit_no}: {paper['unit_title']}"
    runtime = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': subject_id, 'board': 'OCR', 'level': 'Level 3',
        'subject': meta['subject'], 'spec_code': 'Cambridge Technical', 'year': paper['year'], 'series': paper['series'],
        'paper_code': paper['unit'], 'official_paper_code': f"Unit {unit_no}", 'title': title,
        'total_marks': paper['max_marks'], 'available_marks': sum(r['marks'] for r in records),
        'duration_minutes': paper['duration_minutes'], 'qualification_code': 'Cambridge Technical', 'is_as': False,
        'question_ids': [r['question_id'] for r in records], 'is_official_sample': False,
        'coverage_status': 'partial' if excluded_rows else 'complete',
        'full_paper_pdf_url': docs['question_paper']['url'], 'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
        'official_source_url': paper['official_page'],
        'examiner_report_url': docs.get('examiner_report', {}).get('url'),
        **({'insert_pdf_url': brief['url']} if brief else {}),
        **({'excluded_questions': excluded_rows,
            'practice_coverage_note': f"{sum(r['marks'] for r in records)} of {paper['max_marks']} marks available: "
                                      'OCR removed third-party copyright material some parts need.'} if excluded_rows else {}),
        **({'source_note': NO_BRIEF[pid]} if pid in NO_BRIEF else {}),
    }
    return {'pack_id': pid.lower(), 'papers': [runtime], 'questions': records}


def build_job(job):
    paper, research = job
    pid, meta = paper['paper_id'], SUBJECTS[paper['subject_id']]
    review, cand = research / 'reviews' / f'{pid}.json', research / 'candidates' / f'{pid}.json'
    if not review.exists() or not cand.exists():
        return {'paper_id': pid, 'status': 'awaiting_review_or_source'}
    target = REPO / 'data/packs' / meta['slug'] / f'{pid}.json'
    spec_path = REPO / 'data/specs' / f"{paper['subject_id']}.json"
    signature = hashlib.sha256(SIGNATURE + cand.read_bytes() + review.read_bytes() + Path(__file__).read_bytes() +
                               (HERE / 'schemes.py').read_bytes() + spec_path.read_bytes()).hexdigest()
    try:
        if target.exists() and json.loads(target.read_text()).get('build_signature') == signature and (REPO / 'assets' / meta['slug'] / pid).exists():
            return {'paper_id': pid, 'status': 'built', 'units': len(json.loads(target.read_text())['questions']), 'resumed': True}
        pack = build_paper(paper, research, json.loads(spec_path.read_text()))
        registry = REPO / 'data/imports/ctec/identities.json'
        if registry.exists():
            known = json.loads(registry.read_text())['units']
            for u in pack['questions']:
                ident = {'parent_question_id': u['parent_question_id'], 'source_sha256': u['provenance']['question_source_sha256'],
                         'original_parts': u['provenance']['original_parts'], 'marks': u['marks']}
                if u['question_id'] in known and known[u['question_id']] != ident:
                    raise ValueError('Published identity changed; assign a new ID: ' + u['question_id'])
        pack['build_signature'] = signature
        write_json(target, pack)
        return {'paper_id': pid, 'status': 'built', 'units': len(pack['questions'])}
    except Exception as e:
        return {'paper_id': pid, 'status': 'needs_review', 'error': f'{type(e).__name__}: {e}'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--research', type=Path, required=True)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    research = a.research.resolve()
    papers = json.loads((REPO / 'data/imports/ctec/inventory.json').read_text())['papers']
    jobs = [(p, research) for p in papers if not a.only or p['paper_id'] in a.only]
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(build_job, jobs):
            status.append(result)
            print(result, flush=True)
    if not a.only:
        write_json(REPO / 'data/imports/ctec/build-status.json', status)
    print('Built', sum(s['status'] == 'built' for s in status), 'of', len(status))


if __name__ == '__main__':
    main()
