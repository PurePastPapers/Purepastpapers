"""Rebuild source-pinned omissions from AQA's GCSE science tables.

python -m tools.boards.aqa.gcse_recovery DIR [--paper ID] [--write | --check]

DIR contains SHA-256-named question, marking and report PDFs. Run after the normal
bank builders. No network or model access. Every recovered part has explicit
prompt, context, marking rows, tariff and specification points. The old bank
remains authoritative for parts outside this manifest, including saved IDs.
"""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common import official_awards
from tools.boards.common.packs import ROOT, write_json, write_pack

REVIEW = json.loads(Path(__file__).with_name('gcse-recovery.json').read_bytes())
VERSION = 'aqa-gcse-source-recovery-v1'


def order(label):
    return tuple(map(int, label.split('.')))


def part_id(pid, label):
    suffix = label.replace('.', '_') if '.' in label else label + '_W'
    return f'{pid}_Q{suffix}'


def check_pdf(doc, digest):
    if sha256(Path(doc.name).read_bytes()).hexdigest() != digest:
        raise ValueError(f'{doc.name}: source changed')


def read_region(doc, row):
    n = row['page']
    left, top, right, bottom = row['bbox']
    if not (1 <= n <= len(doc) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError(f'{doc.name}: invalid source rectangle')
    page = doc[n - 1]
    rect = fitz.Rect(left * page.rect.width, top * page.rect.height, right * page.rect.width, bottom * page.rect.height)
    return page.get_text('text', clip=rect)


def check_row(pid, label, spec, qp, ms, *, outlined=False):
    question = ' '.join(' '.join(read_region(qp, x) for x in spec['q']).split())
    scheme = ' '.join(' '.join(read_region(ms, x) for x in spec['s']).split())
    context = ' '.join(' '.join(read_region(qp, x) for x in spec.get('c', [])).split())
    if not scheme or not spec['topics']:
        raise ValueError(f'{pid} {label}: missing scheme or topic')
    if not outlined:
        tariffs = [int(x) for x in re.findall(r'\[\s*(\d+)\s*marks?\s*\]', question, re.I)]
        if tariffs != [spec['marks']] or re.search(r'\[\s*\d+\s*marks?\s*\]', context, re.I):
            raise ValueError(f'{pid} {label}: printed tariff mismatch {tariffs}')
    if spec['method'] == 'bands':
        # AQA has both two- and three-band six-mark descriptors. Check
        # the entire scale, including the paper's closely set range glyphs.
        pairs = re.findall(r'(?<!\d)([1-5])\s*[-–—−‒]\s*([1-6])(?!\d)', scheme)
        bands = sorted(sorted(map(int, pair)) for pair in pairs)
        scale = [mark for lo, hi in bands for mark in range(lo, hi + 1)]
        if (scale != list(range(1, spec['marks'] + 1)) or len(bands) < 2
                or not re.search('indicative|content may|might include', scheme, re.I)):
            raise ValueError(f'{pid} {label}: missing level or guidance')
    if spec['method'] == 'alternative methods' and 'Alternative method' not in scheme:
        raise ValueError(f'{pid} {label}: missing alternative')


def build(paper, slug, leaves, qp, ms):
    pid = paper['paper_id']
    review = REVIEW[pid]
    check_pdf(qp, review['qp'])
    check_pdf(ms, review['ms'])
    outlined = review.get('outlined', False)
    if outlined:
        from tools.boards.aqa.outlined_chemistry import verify
        verify(qp, review['qp'], review['parts'])
    if pid.startswith('AQA_8461_2025_'):
        pilot = json.loads((ROOT / 'tools/aqagcsebiojune25/pilot.json').read_bytes())
        form = pilot['forms'][paper['paper_code']]
        for label, spec in review['parts'].items():
            if label.split('.')[0] in form['third_party_questions'] or label in form.get('deferred_parts', {}):
                raise ValueError(f'{pid} {label}: reserved part')
            for region in spec['q'] + spec.get('c', []):
                page = region['page']
                height = qp[page - 1].rect.height
                top, bottom = region['bbox'][1::2]
                if page in form['third_party_pages'] or any(
                        n == page and top * height < hi and bottom * height > lo
                        for n, lo, hi in form.get('restricted_question_regions', [])):
                    raise ValueError(f'{pid} {label}: reserved page or region')
    assets, units = {}, []
    prefix = f'assets/{slug}/{pid}/'

    def asset(doc, rows, name):
        if name not in assets:
            assets[name] = render(doc, rows)
        return prefix + name

    for label, spec in sorted(review['parts'].items(), key=lambda pair: order(pair[0])):
        check_row(pid, label, spec, qp, ms, outlined=outlined)
        parent = label.split('.')[0]
        marks, codes = spec['marks'], spec['topics']
        points = [leaves[code] for code in codes]
        if paper['tier'] == 'Foundation' and any(p.get('tier') == 'Higher' for p in points):
            raise ValueError(f'{pid} {label}: higher-only point')
        key = 'Q' + label.replace('.', '_')
        qurl = paper['full_paper_pdf_url'].split('#')[0] + '#page=' + str(spec['q'][0]['page'])
        surl = paper['full_mark_scheme_pdf_url'].split('#')[0]
        ctx = {'full_question_pdf_url': qurl, 'full_scheme_pdf_url': surl, 'official_scheme_required': True}
        context = spec.get('c', [])
        if context:
            # A stem has a single asset across all parts using the same source range.
            stem = sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()[:20]
            ctx['stem_image_url'] = asset(qp, context, f'STEM_{stem}.webp')
        common = {k: paper[k] for k in ('subject_id', 'subject', 'level', 'board', 'qualification_code',
                                         'spec_code', 'year', 'series', 'tier') if k in paper}
        q = {
            **common, 'paper_id': pid, 'question_id': part_id(pid, label),
            'parent_question_id': pid + '_Q' + parent, 'question_number': str(int(parent)),
            'part_label': label, 'component': paper['paper_code'], 'marks': marks,
            'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])),
            'difficulty': 'easy' if marks < 3 else 'medium' if marks < 5 else 'hard',
            'extended_response': marks >= 6, 'include_in_custom_pool': True,
            'source_type': paper.get('paper_type', 'real_past_paper'), 'subject_category': 'STEM',
            'primary_spec_points': [p['id'] for p in points], 'crossover_spec_points': [],
            'preview_text': points[0]['title'], 'scheme_scope': 'part', 'scheme_question_number': label,
            'depends_on_question_ids': [part_id(pid, k) for k in spec.get('depends', [])],
            'context': ctx,
            'content': {
                'question_html': '', 'mark_scheme_html': '',
                'question_image_url': asset(qp, spec['q'], key + '_printed.webp'),
                'mark_scheme_image_url': asset(ms, spec['s'], key + '_marking.webp'),
            },
            'provenance': {
                'review_status': 'auto_reconciled', 'reviewer_type': 'script',
                'qualification_code': paper['qualification_code'], 'original_parts': [label],
                'printed_tariffs': [marks], 'question_source_url': qurl,
                'scheme_source_url': surl + '#page=' + str(spec['s'][0]['page']),
                'question_source_sha256': review['qp'], 'scheme_source_sha256': review['ms'],
                'source_regions': spec['q'], 'scheme_regions': spec['s'],
                'context_regions': context, 'official_codes': codes,
                'part_scheme_check': 'printed_label_and_tariff_reconciled', 'extraction_version': VERSION,
            },
        }
        if spec.get('note'):
            q['scheme_source_note'] = spec['note']
        units.append(q)
    return units, assets


def merge(paper, earlier, recovered):
    pid = paper['paper_id']
    review = REVIEW[pid]
    old = {q['question_id']: q for q in earlier}
    for q in recovered:
        uid = q['question_id']
        if uid in old and (old[uid]['marks'] != q['marks'] or old[uid].get('historical_only')
                           or old[uid]['parent_question_id'] != q['parent_question_id']):
            raise ValueError(f'{uid}: existing ID or mark cap differs')
        old[uid] = q
    active = sorted((q for q in old.values() if not q.get('historical_only')),
                    key=lambda q: order(q['provenance']['original_parts'][0]))
    ordered = []
    for q in active:
        if not all(k in ordered for k in q.get('depends_on_question_ids', [])):
            raise ValueError(f"{q['question_id']}: missing or later dependency")
        ordered.append(q['question_id'])
    available = sum(q['marks'] for q in active)
    if available > paper['total_marks']:
        raise ValueError(f'{pid}: exceeds cover total')
    paper.pop('resources_only', None)
    paper.update(question_ids=ordered, available_marks=available,
                 coverage_status='complete' if available == paper['total_marks'] else 'partial')
    if available == paper['total_marks']:
        paper.pop('practice_coverage_note', None)
    elif review.get('coverage_note'):
        paper['practice_coverage_note'] = review['coverage_note']
    official_awards.apply(paper, active)
    return active + [q for q in earlier if q.get('historical_only')]


def report_pages(paper, slug, questions, cache, digest, write, check):
    # Keep the June 2025 pilot reproducible. The live supplement can now
    # point to feedback for more tasks than the frozen staging snapshot.
    from tools.aqagcsebiojune25.build import report_links

    root = ROOT / 'data/reports'
    pid = paper['paper_id']
    raw = (cache / (digest + '.pdf')).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'{pid}: report changed')
    index_file = root / 'index.json'
    index = json.loads(index_file.read_bytes())
    entry = index['papers'][pid]
    path = root / slug / f'{pid}.json'
    old = json.loads(path.read_bytes())
    if (entry['file'] != path.relative_to(root).as_posix() or old['source_sha256'] != digest
            or paper['examiner_report_url'] != entry['source_url']):
        raise ValueError(f'{pid}: wrong report')
    units = [{'label': q['part_label'], 'parent': q['part_label'].split('.')[0]}
             for q in questions if not q.get('historical_only')]
    report = report_links(raw, {'url': entry['source_url'], 'sha256': digest}, paper, units)
    if any(s not in report['sections'] for s in old['sections']):
        raise ValueError(f'{pid}: lost examiner section')
    if check and (old != report or entry['sections'] != len(report['sections'])):
        raise ValueError(f'{pid}: changed examiner anchors')
    if write:
        write_json(path, report)
        entry['sections'] = len(report['sections'])
        index_file.write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n')


def replay(pid, cache, *, write=False, check=False):
    from tools.boards.aqa.gcse_stem_bank import SUBJECTS, leaf_codes

    sid, slug = SUBJECTS[pid.split('_')[1]]
    data = ROOT / 'data'
    review = REVIEW[pid]
    pack_file = data / 'packs' / slug / f'{pid}.json'
    asset_file = data / (slug + '-assets') / f'{pid}.json'
    if pack_file.exists():
        original = json.loads(pack_file.read_bytes())
        paper = original['papers'][0].copy()
        old = original['questions']
        entries = json.loads(asset_file.read_bytes())['assets']
    else:
        catalogue = json.loads((data / 'papers' / f'{sid}.json').read_bytes())
        paper = next(p for p in catalogue if p['paper_id'] == pid)
        old, entries = [], {}
    spec = leaf_codes(json.loads((data / 'specs' / f'{sid}.json').read_bytes()))
    with fitz.open(cache / (review['qp'] + '.pdf')) as qp, fitz.open(cache / (review['ms'] + '.pdf')) as ms:
        recovered, assets = build(paper, slug, spec, qp, ms)
    questions = merge(paper, old, recovered)
    if 'report' in review:
        report_pages(paper, slug, questions, cache, review['report'], write, check)
    if check:
        if not old or paper != original['papers'][0] or questions != old:
            raise ValueError(f'{pid}: recovery changed records')
        for key, value in assets.items():
            expected = entries[key]
            if sha256(value).hexdigest() != expected['sha256'] or b64decode(expected['base64']) != value:
                raise ValueError(f'{pid}: recovery changed {key}')
    if write:
        for key, entry in entries.items():
            if key not in assets:
                raw = b64decode(entry['base64'], validate=True)
                if sha256(raw).hexdigest() != entry['sha256']:
                    raise ValueError(f'{pid}: invalid existing crop {key}')
                assets[key] = raw
        write_pack(slug, paper, questions, assets)
    if review.get('outlined'):
        register_pack(pid, sid, slug, check, write)
    return len(recovered), sum(q['marks'] for q in recovered), paper['coverage_status']


def register_pack(pid, sid, slug, check, write):
    """Make the previously resource-only paper reachable after a full rebuild."""
    papers_path = ROOT / 'data/papers' / f'{sid}.json'
    index_path = ROOT / 'data/packs/index.json'
    papers = json.loads(papers_path.read_bytes())
    entry = next(p for p in papers if p['paper_id'] == pid)
    index = json.loads(index_path.read_bytes())
    ref = {'file': f'{slug}/{pid}.json', 'subject_id': sid}
    matched = [i for i in index['packs'] if i['file'] == ref['file']]
    if matched and matched != [ref]:
        raise ValueError(f'{pid}: duplicate or inconsistent catalogue reference')
    if check and (not matched or entry.get('resources_only')):
        raise ValueError(f'{pid}: unreachable paper')
    if write:
        if not matched:
            index['packs'].append(ref)
            write_json(index_path, index)
        if entry.pop('resources_only', False):
            write_json(papers_path, papers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--paper', action='append')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for pid in args.paper or REVIEW:
        print(pid, *replay(pid, args.cache, write=args.write, check=args.check))


if __name__ == '__main__':
    main()
