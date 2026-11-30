#!/usr/bin/env python3
"""Build source-rendered OCR Cambridge Nationals packs: Sport Studies J829 (unit R184,
Contemporary issues in sport) and Sport Science J828 (unit R180, Reducing the risk of
sports injuries and dealing with common medical conditions). Copied from tools/ctec/build.py.

Usage: build.py --research DIR [--only PAPER ...]
  DIR holds sources/ (inventory.py), candidates/ (extract.py) and reviews/ (tags.py).

One scored unit per printed tariff. Unscored context is attached visibly and never
counted: the question stem, the part lead-in and any scenario printed between a tariff and
the next question, as printed. Answer-only furniture is not context. Images are lossless
source pixels. Sample assessment material holds the paper and its scheme in one PDF.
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
SIGNATURE = b'cnat-build-v1'
SCALE = 1.6
SUBJECTS = {
    'OCR_GCSE_SPORT_J829': {'slug': 'cnatsportst', 'subject': 'Sport Studies (Cambridge National)', 'code': 'J829'},
    'OCR_GCSE_SPORT_J828': {'slug': 'cnatsportsci', 'subject': 'Sport Science (Cambridge National)', 'code': 'J828'},
}

# Furniture that sits between a tariff and the next label but is answer space, not context.
DROP = re.compile(r'^(?:(?:Answer all the questions\.?\s*)?Put a tick|You may use this|Use the space below|To: |'
                  r'Name of business|\d+ \.{6})', re.I)

EXCLUDE = {}
SCHEME_FALLBACK = {}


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


HEADER_WORDS = {'Question', 'Answer', 'Marks', 'Mark', 'Guidance', 'AO', 'element', 'Section', 'A', 'B', 'C', 'D'}


def next_question_preface(page, r):
    """True when a piece ends with a fresh table header and holds no mark above it: the
    next question's restated prompt box (June 2025 R180 prints one before Q15)."""
    top, bottom = r['bbox'][1] * page.height, r['bbox'][3] * page.height
    words = [w for w in page.extract_words() if top < w['top'] < bottom]
    marks = [w for w in words if w['text'] == 'Mark']
    heads = [m for m in marks if any(w['text'] == 'Guidance' and abs(w['top'] - m['top']) < 3 for w in words)]
    if not heads or heads[-1]['top'] - top < 20:
        return False
    head = heads[-1]
    return not any(w['top'] < head['top'] - 3 and re.fullmatch(r'\d+', w['text'])
                   and w['x0'] >= head['x0'] - 15 and w['x1'] <= head['x1'] + 15 for w in words)


def trim_header_rows(pdf, regions):
    """Drop trailing scheme pieces that hold only the table's repeated header row."""
    regions = list(regions)
    while len(regions) > 1:
        r = regions[-1]
        page = pdf.pages[r['page'] - 1]
        words = {w['text'] for w in page.extract_words() if r['bbox'][1] * page.height < w['top'] < r['bbox'][3] * page.height}
        if words and not words <= HEADER_WORDS and not next_question_preface(page, r):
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


def intro_label(key, text):
    if key.startswith('P'):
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
    sample = paper['is_official_sample']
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
    schemes, _ = scheme_regions(ms, labels, start_page=(paper.get('scheme_start_page') or 1) - 1)
    with pdfplumber.open(ms) as pdf:
        for entry in schemes.values():
            entry['regions'] = trim_header_rows(pdf, entry['regions'])
    missing = [l for l in labels if l not in schemes and l not in excluded]
    if missing:
        raise ValueError(f'No scheme rows for {missing}')

    units = [dict(u, regions=[dict(r, bbox=list(r['bbox'])) for r in u['regions']]) for u in cand['units']]
    context = {k: dict(v, regions=[dict(r, bbox=list(r['bbox'])) for r in v['regions']]) for k, v in cand['context'].items()}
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
        return key not in absorbed and not DROP.match(ctx['text'].strip()) and all(r['bbox'][3] - r['bbox'][1] > 0.012 for r in ctx['regions'])

    qr, sr = SourceRenderer(qp, scale=SCALE), SourceRenderer(ms, scale=SCALE)
    root = REPO / 'assets' / meta['slug'] / pid
    rel = lambda p: p.relative_to(REPO).as_posix()
    rendered_ctx = {}

    def ctx_image(key):
        if key not in rendered_ctx:
            target = root / f"CTX_{slug(key[1:]) if key.startswith('P') else slug(key)}{'_P' if key.startswith('P') else ''}.webp"
            qr.render(context[key]['regions'], target)
            rendered_ctx[key] = rel(target)
        return rendered_ctx[key]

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
        image, scheme_image = root / f'{name}.webp', root / f'{name}_scheme.webp'
        qr.render(u['regions'], image)
        sr.render(schemes[label]['regions'], scheme_image)
        intros = []
        for key in u.get('context', []):
            if key not in context or not usable(key):
                continue
            url = ctx_image(key)
            if all(i['image_url'] != url for i in intros):
                intros.append({'label': intro_label(key, context[key]['text']), 'image_url': url})
        q = u['question']
        ctx_out = {'intros': intros} if intros else {}
        scope = schemes[label]['scope']
        record = {
            'question_id': f'{pid}_{name}' + ('' if '(' in label else '_W'), 'parent_question_id': f'{pid}_Q{int(q):02}',
            'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid, 'subject_id': subject_id,
            'board': 'OCR', 'level': 'GCSE', 'subject': meta['subject'], 'spec_code': meta['code'],
            'qualification_code': meta['code'], 'is_as': False, 'is_official_sample': sample,
            'subject_category': 'Applied / Vocational', 'year': paper['year'], 'series': paper['series'],
            'component': paper['unit'], 'question_number': q, **({'part_label': label[len(q):]} if '(' in label else {}),
            'marks': u['marks'], 'estimated_minutes': max(1, round(u['marks'] * paper['duration_minutes'] / paper['max_marks'])),
            'difficulty': rv['difficulty'], 'introduced_year': 10,
            'primary_spec_points': primary, 'crossover_spec_points': crossover,
            'preview_text': rv['summary'], 'include_in_custom_pool': True, 'extended_response': bool(u['extended_response']),
            **({'multiple_choice': True} if u.get('multiple_choice') else {}),
            'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '',
                        'mark_scheme_image_url': rel(scheme_image)},
            'scheme_scope': 'part' if scope == 'unit' else 'parent_part',
            'scheme_question_number': label, 'context': ctx_out,
            'provenance': {
                'review_status': 'model_reviewed', 'reviewer_type': 'model',
                'question_source_sha256': cand['source_sha256'], 'scheme_source_sha256': ms_sha,
                'source_regions': u['regions'], 'scheme_regions': schemes[label]['regions'],
                'original_parts': [label], 'original_tariff_indices': list(range(1 + len(u.get('joint_tariffs') or []))) if u.get('joint_tariffs') else [0],
                'difficulty_basis': rv['difficulty_basis'], 'tag_confidence': rv.get('confidence', 'ok'),
                'context_basis': 'printed question stem, part lead-in and scenario attached as unscored context' if ctx_out else 'independent',
                'content_year_basis': 'Cambridge Nationals units are taught across Years 10 and 11; recorded as Year 10',
                'extraction_version': cand['extraction_version'],
                **({'joint_tariffs': u['joint_tariffs']} if u.get('joint_tariffs') else {}),
            },
        }
        if record['scheme_scope'] == 'parent_part':
            record['scheme_part'] = label.rsplit('(', 1)[0]
        records.append(record)
    if sum(r['marks'] for r in records) + sum(e['marks'] for e in excluded_rows) != paper['max_marks']:
        raise ValueError('Units do not reconcile to the booklet')
    unit_title = f"{paper['unit']}: {paper['unit_title']}"
    title = f"Official sample · {unit_title}" if sample else f"{paper['series']} {paper['year']} · {unit_title}"
    runtime = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': subject_id, 'board': 'OCR', 'level': 'GCSE',
        'subject': meta['subject'], 'spec_code': meta['code'], 'year': paper['year'], 'series': paper['series'],
        'paper_code': paper['unit'], 'official_paper_code': f"{paper['unit']}/01", 'title': title,
        'total_marks': paper['max_marks'], 'available_marks': sum(r['marks'] for r in records),
        'duration_minutes': paper['duration_minutes'], 'qualification_code': meta['code'], 'is_as': False,
        'question_ids': [r['question_id'] for r in records], 'is_official_sample': sample,
        'coverage_status': 'partial' if excluded_rows else 'complete',
        'full_paper_pdf_url': docs['question_paper']['url'], 'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
        'official_source_url': paper['official_page'],
        'examiner_report_url': docs.get('examiner_report', {}).get('url'),
        **({'excluded_questions': excluded_rows} if excluded_rows else {}),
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
        registry = REPO / 'data/imports/cnat/identities.json'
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
    papers = json.loads((REPO / 'data/imports/cnat/inventory.json').read_text())['papers']
    jobs = [(p, research) for p in papers if not a.only or p['paper_id'] in a.only]
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(build_job, jobs):
            status.append(result)
            print(result, flush=True)
    if not a.only:
        write_json(REPO / 'data/imports/cnat/build-status.json', status)
    print('Built', sum(s['status'] == 'built' for s in status), 'of', len(status))


if __name__ == '__main__':
    main()
