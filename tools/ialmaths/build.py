#!/usr/bin/env python3
"""Build only reviewed, reconciled source-rendered IAL Mathematics (YMA01) unit packs.

A copy of tools/igcsemaths/build.py (part crops, lead-ins, raised numerators) on the A level
Maths geometry: candidates come from tools/maths/extract.py and schemes from tools/maths/schemes.py,
both in MediaBox page fractions, rendered with tools/maths/render.py. Reviews compile to IAL
statement ids (tools/ialmaths/reviews.py). Every unit records its paper's IAL unit (P1 ... D1).

    python3 tools/ialmaths/build.py data/imports/edxialmaths/papers.json --sources DIR \
        --candidates DIR --reviews DIR [--only PAPER_ID ...]
"""
import argparse
import concurrent.futures
import hashlib
import html
import json
import re
from collections import Counter, defaultdict, deque
from pathlib import Path
import pdfplumber
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'maths'))
from render import SourceRenderer  # noqa: E402  (A level Maths renderer, MediaBox)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ialschemes import scheme_regions  # noqa: E402  (IAL: 9MA0 rules, then from the first scheme table)

SUBJECT = 'EDX_IAL_MATH_YMA01'
SLUG = 'edxialmaths'
FURNITURE = re.compile(r'DO NOT WRITE|Turn over|^\*P\d|^\d{1,2}$|^\.{4,}')
INSTRUCTION = re.compile(r'^(Answer ALL [A-Z -]+ questions|Write your answers in the spaces|You must write down all the stages)')
LEVEL = 'International A Level'  # display level is pending William's approval of the mock-ups
sid = lambda statement_id: statement_id  # reviews already compile to statement ids


ROMAN = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii'}


def printed_labels(parts):
    """The labels as printed, from the extractor's joint_labels.

    IAL questions often nest letters in romans: (i)(a), (i)(b), (ii)(a). tools/maths/extract.py
    keeps only the leaf, so those read "(a)", "(b)", "(a)"; refine.py still finds them in order,
    but the label shown must be the printed one. A lone "i" straight after (h) is the letter
    (i), and a tariff filed under an earlier letter ("(d)" with joint ['f', 'd']) is (f)."""
    first = (parts[0].get('joint_labels') or []) if parts else []
    roman_outer = len(first) > 1 and first[0] in ROMAN and first[1] not in ROMAN
    out, outer, previous = [], None, None
    for part in parts:
        joint = part.get('joint_labels') or []
        label = part['part_label']
        if roman_outer:
            if joint and joint[0] in ROMAN:
                outer, leaves = joint[0], joint[1:]
            else:
                leaves = joint
            label = (f'({outer})' if outer else '') + (f'({leaves[0]})' if leaves else '') + (
                f'–({leaves[-1]})' if len(leaves) > 1 else '')
        elif len(joint) > 2 and joint[0] not in ROMAN and all(j in ROMAN for j in joint[1:]):
            label = f'({joint[0]})({joint[1]})–({joint[-1]})'  # one tariff for (a)(i) and (a)(ii)
        elif joint == ['i'] and previous == 'h':
            label = '(i)'
        elif joint and joint[0] not in ROMAN and label[1:2] != joint[0]:
            label = f'({joint[0]})'
        if joint and joint[0] not in ROMAN:
            previous = joint[0]
        out.append(label or part['part_label'])
    return out


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def clip(regions, start, end):
    output = []
    for region in regions:
        page, box = region['page'], list(region['bbox'])
        if start[0] <= page <= end[0]:
            if page == start[0]: box[1] = max(box[1], start[1])
            if page == end[0]: box[3] = min(box[3], end[1])
            if box[3] - box[1] > .005: output.append({'page': page, 'bbox': box})
    return output


def build_paper(paper, candidate, review, sources, asset_dir, repo, valid_ids):
    if review.get('reviewer_type') != 'model' or review.get('source_sha256') != candidate['source_sha256']:
        raise ValueError('Review identity/checksum mismatch')
    by_number = {str(q['number']): q for q in review['questions']}
    if set(by_number) != {q['number'] for q in candidate['questions']}:
        raise ValueError('Not every source question has a review')
    if candidate['total_marks'] != paper['max_marks']:
        raise ValueError('Question-paper mark total mismatch')
    qp = sources / (paper['paper_id'] + '__question_paper.pdf')
    ms = sources / (paper['paper_id'] + '__mark_scheme.pdf')
    if hashlib.sha256(qp.read_bytes()).hexdigest() != candidate['source_sha256']:
        raise ValueError('Question source revision mismatch')
    ms_sha = hashlib.sha256(ms.read_bytes()).hexdigest()
    if ms_sha != paper['documents']['mark_scheme']['sha256']:
        # Official samples are page ranges of a collation: the private cache must be
        # the recorded faithful extraction of the recorded original source.
        manifest_path = sources/'source-page-provenance.json'
        manifest = json.loads(manifest_path.read_text())['records'] if manifest_path.exists() else []
        derivation = next((item for item in manifest if item['paper_id'] == paper['paper_id'] and item['kind'] == 'mark_scheme'), None)
        if not derivation or derivation['cache_sha256'] != ms_sha or derivation['original_source_sha256'] != paper['documents']['mark_scheme']['sha256']:
            raise ValueError('Scheme source revision mismatch')
    schemes = scheme_regions(ms, len(candidate['questions']))
    renderer, scheme_renderer = SourceRenderer(qp), SourceRenderer(ms)
    with pdfplumber.open(qp) as doc:
        sizes = [(p.width, p.height) for p in doc.pages]
        # Candidate coordinates are MediaBox page fractions (tools/maths/extract.py).
        glyphs, rows = [], []
        for p in doc.pages:
            x0, y0 = 0, 0
            glyphs.append([(c['top'], c['bottom']) for c in p.chars if 50 < c['x0'] < p.width - 80])
            lines = {}
            for w in p.extract_words():
                if not w.get('upright', True):
                    continue  # rotated margin text ("DO NOT WRITE IN THIS AREA")
                lines.setdefault(round(w['top']), []).append(w)
            rows.append([(min(w['top'] for w in ws) - y0, max(w['bottom'] for w in ws) - y0, ' '.join(w['text'] for w in ws)) for _, ws in sorted(lines.items())])

    def clear_top(page, y):
        # A cut at y must not pass through a glyph: 4MA1 fractions print their
        # numerator above the part label's line, so lift the cut above them.
        for _ in range(6):
            # pdfplumber's glyph top sits below the drawn ink of a raised numerator.
            hit = [top for top, bottom in glyphs[page - 1] if top - 4 < y < bottom - 1]
            if not hit:
                return y
            y = min(hit) - 6
        return y

    def drop_instructions(region):
        # The first question's page also prints "Answer ALL ... questions." etc.
        page, (a, b, c, d) = region['page'], region['bbox']
        h = sizes[page - 1][1]
        ends = [bottom for top, bottom, text in rows[page - 1] if b * h <= top < d * h and INSTRUCTION.match(text)]
        return {**region, 'bbox': [a, round((max(ends) + 6) / h, 6), c, d]} if ends else region

    def drop_paper_total(region):
        # The last question's page ends with "TOTAL FOR PAPER IS 100 MARKS".
        page, (a, b, c, d) = region['page'], region['bbox']
        h = sizes[page - 1][1]
        tops = [top for top, bottom, text in rows[page - 1] if b * h < top < d * h and text.upper().startswith('TOTAL FOR PAPER')]
        return {**region, 'bbox': [a, b, c, round((min(tops) - 4) / h, 6)]} if tops else region
    def blank_answer_page(region):
        # Pre-2022 IAL booklets give long questions "Question N continued" pages of ruled
        # answer lines. A region whose only text is that furniture shows no question content.
        page, (a, b, c, d) = region['page'], region['bbox']
        h = sizes[page - 1][1]
        text = ' '.join(t for top, bottom, t in rows[page - 1] if b * h - 2 <= top < d * h)
        text = re.sub(r'Question \d+ continued|Leave blank|DO NOT WRITE IN THIS AREA|\(Total (?:for Question \d+ is )?\d+ marks?\)'
                      r'|\bQ\d+\b|Turn over|\*P\d+[A-Z0-9]*\*|\.{3,}|_{3,}|\bEND\b', ' ', text)
        return len(re.findall(r'[A-Za-z]{2,}', text)) == 0

    records = []
    for question in candidate['questions']:
        kept = [r for r in question['regions'] if not blank_answer_page(r)]
        if kept and len(kept) < len(question['regions']):
            question['regions'] = kept
        question['regions'] = [drop_instructions(question['regions'][0])] + question['regions'][1:]
        question['regions'] = question['regions'][:-1] + [drop_paper_total(question['regions'][-1])]
        checked = by_number[question['number']]
        raw_parts = question['parts']
        expected = Counter(p['part_label'] for p in raw_parts)
        actual = Counter(label for unit in checked['units'] for label in unit['parts'])
        if expected != actual:
            raise ValueError(f"Q{question['number']}: reviewed part coverage mismatch")
        original = defaultdict(deque)
        for part in raw_parts: original[part['part_label']].append(part)
        # Shared source stem precedes the first marked part. Source equations are
        # always pixels; no extraction text is substituted for original wording.
        first = raw_parts[0].get('start')
        prefix = clip(question['regions'], (0, 0), (first['page'], max(0, (first['top'] - 4) / sizes[first['page']-1][1]))) if first else []
        prefix.extend(r for r in question['regions'] if r.get('shared_figure'))
        root = asset_dir / paper['paper_id']
        full_image = root / f"Q{int(question['number']):02}_full.webp"
        renderer.render(question['regions'], full_image)
        scheme_image = root / f"Q{int(question['number']):02}_scheme.webp"
        scheme_renderer.render(schemes[question['number']], scheme_image)
        stem_image = root / f"Q{int(question['number']):02}_stem.webp"
        if prefix: renderer.render(prefix, stem_image)
        def part_start(part):
            # From the part's first label (its stem), else just after the previous tariff.
            index = raw_parts.index(part)
            begin = part.get('start')
            if begin:
                y = clear_top(begin['page'], begin['top'] - 4)
                if index:
                    # A lead-in printed after the previous tariff belongs to this part.
                    previous = raw_parts[index - 1]
                    if previous['page'] == begin['page']:
                        lead = [top for top, bottom, text in rows[begin['page'] - 1]
                                if previous['bottom'] + 2 < top < y and not FURNITURE.search(text)]
                        if lead:
                            y = clear_top(begin['page'], min(lead) - 4)
                return (begin['page'], max(0, y) / sizes[begin['page'] - 1][1])
            if index == 0:
                return (question['regions'][0]['page'], question['regions'][0]['bbox'][1])
            previous = raw_parts[index - 1]
            return (previous['page'], (previous['bottom'] + 7) / sizes[previous['page'] - 1][1])

        def part_end(part):
            # 4MA1 prints a part's mark "(n)" last, so a part ends at its tariff; text
            # printed between it and the next label is that next part's lead-in, which
            # refine.py records as the next part's bridge context.
            index = raw_parts.index(part)
            if index + 1 < len(raw_parts):
                return (part['page'], (part['bottom'] + 7) / sizes[part['page'] - 1][1])
            last = question['regions'][-1]
            return (last['page'], last['bbox'][3])
        for ui, unit in enumerate(checked['units'], 1):
            if unit.get('review_status') != 'model_reviewed':
                raise ValueError(f"Q{question['number']}: unresolved unit review")
            primary = [sid(n) for n in unit['statements']]
            crossover = [sid(n) for n in unit.get('prerequisites', []) if sid(n) not in primary]
            if not primary or any(tag not in valid_ids for tag in primary + crossover):
                raise ValueError(f"Q{question['number']}: invalid statement tags")
            chosen = [original[label].popleft() for label in unit['parts']]
            marks = sum(p['marks'] for p in chosen)
            whole = len(chosen) == len(raw_parts)
            regions = question['regions'] if whole else []
            if not whole:
                for part in chosen:
                    regions.extend(clip(question['regions'], part_start(part), part_end(part)))
            image = full_image if whole else root / f"Q{int(question['number']):02}_U{ui:02}.webp"
            if not whole: renderer.render(regions, image)
            rel = lambda path: path.relative_to(repo).as_posix()
            printed = printed_labels(raw_parts)
            shown = [printed[raw_parts.index(part)] for part in chosen]
            label = unit.get('display_part_label') or ' + '.join(shown)
            record = {
                'question_id': f"{paper['paper_id']}_Q{int(question['number']):02}_U{ui:02}",
                'parent_question_id': f"{paper['paper_id']}_Q{int(question['number']):02}",
                'source_type': 'real_past_paper', 'is_sample': False,
                'paper_id': paper['paper_id'], 'subject_id': SUBJECT, 'board': 'Edexcel',
                'level': LEVEL, 'subject': 'Mathematics', 'unit': paper['unit'], 'unit_code': paper['unit_code'],
                'spec_code': 'YMA01', 'qualification_code': 'YMA01',
                'is_as': False, 'is_official_sample': bool(paper.get('is_sample')), 'subject_category': 'STEM',
                'year': paper['year'], 'series': paper['series'], 'component': paper['component'],
                'question_number': question['number'], 'marks': marks,
                'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['max_marks'])),
                'difficulty': unit['difficulty'], 'calculator': paper['calculator'],
                'official_statements': [str(n) for n in unit['statements']],
                'primary_spec_points': primary, 'crossover_spec_points': crossover,
                'preview_text': unit['summary'], 'include_in_custom_pool': True,
                'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '', 'mark_scheme_image_url': rel(scheme_image)},
                # A whole single-unit question's scheme is exactly its own; only split units say "including other parts".
                'scheme_scope': 'whole_question' if whole and len(checked['units']) == 1 else 'full_question',
                'scheme_question_number': question['number'],
                'context': {'full_question_image_url': rel(full_image)} if not whole else {},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                    'question_source_sha256': candidate['source_sha256'], 'scheme_source_sha256': ms_sha,
                    'original_question_source_sha256': paper['documents']['question_paper']['sha256'],
                    'original_scheme_source_sha256': paper['documents']['mark_scheme']['sha256'],
                    'question_page_offset': paper['documents']['question_paper'].get('source_pages_inclusive', [1])[0]-1,
                    'scheme_page_offset': paper['documents']['mark_scheme'].get('source_pages_inclusive', [1])[0]-1,
                    'scheme_regions': schemes[question['number']],
                    'source_regions': regions, 'original_parts': unit['parts'],
                    'original_tariff_indices': [raw_parts.index(part) for part in chosen],
                    'difficulty_basis': unit['difficulty_basis'],
                    'unit': paper['unit'],
                    'official_statements': [str(n) for n in unit['statements']], 'prerequisite_statements': [str(n) for n in unit.get('prerequisites', [])],
                    'context_basis': unit['context_basis'], 'qualification_code': paper['qualification_code']},
            }
            if label: record['part_label'] = label
            # The total line supplies marks for any unparted question, including written work.
            if unit.get('multiple_choice') is True:
                record['question_type'] = 'multiple_choice'
            unit_prefix = prefix
            if not whole and (unit.get('context_basis') != 'independent' or unit.get('shared_source_parts')):
                first_chosen = min(chosen, key=lambda part: (part['page'], part['top']))
                begin = first_chosen.get('start')
                if begin:
                    boundary = part_start(first_chosen)
                    unit_prefix = clip(question['regions'], (0, 0), boundary)
                    unit_prefix.extend(r for r in question['regions'] if r.get('shared_figure') and r not in unit_prefix)
            context_image = stem_image
            if unit_prefix and unit_prefix != prefix:
                context_image = root / f"Q{int(question['number']):02}_U{ui:02}_context.webp"
                renderer.render(unit_prefix, context_image)
            if unit_prefix and not whole:
                record['context']['shared_stem_html'] = '<p>Original question information and preceding context. Only the selected unit is scored:</p><img data-math-image="'+rel(context_image)+'" alt="Shared source stem for question '+html.escape(question['number'])+'" />'
            records.append(record)
    if sum(r['marks'] for r in records) != paper['max_marks']:
        raise ValueError('Published unit marks do not reconcile to the component')
    component = paper['component']
    title = f"{paper['series']} {paper['year']} · {paper['component_title']}"
    if paper.get('is_sample'): title = f"Official sample · {paper['component_title']}"
    if paper.get('variant', 'standard') != 'standard': title += ' · '+paper['variant'].title()
    docs = paper['documents']
    runtime_paper = {'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper', 'subject_id': SUBJECT,
        'board': 'Edexcel', 'level': LEVEL, 'subject': 'Mathematics', 'unit': paper['unit'], 'unit_code': paper['unit_code'],
        'spec_code': 'YMA01', 'year': paper['year'], 'series': paper['series'],
        'paper_code': component, 'title': title, 'calculator': paper['calculator'], 'total_marks': paper['max_marks'],
        'duration_minutes': paper['duration_minutes'], 'duration_note': paper.get('duration_note'),
        'qualification_code': 'YMA01', 'is_as': False,
        'question_ids': [r['question_id'] for r in records], 'is_official_sample': bool(paper.get('is_sample')),
        'source_bundle_url': docs['question_paper']['url'] if paper.get('source_format') == 'zip' else None,
        'full_paper_pdf_url': (docs['question_paper']['url'] + ('#page='+str(docs['question_paper']['source_pages_inclusive'][0]) if docs['question_paper'].get('source_pages_inclusive') else '')) if paper.get('source_format') != 'zip' else None,
        'full_mark_scheme_pdf_url': (docs['mark_scheme']['url'] + ('#page='+str(docs['mark_scheme']['source_pages_inclusive'][0]) if docs['mark_scheme'].get('source_pages_inclusive') else '')) if paper.get('source_format') != 'zip' else None, 'official_source_url': docs['question_paper']['url'],
        'examiner_report_url': docs.get('examiner_report', {}).get('url')}
    return {'pack_id': paper['paper_id'].lower(), 'papers': [runtime_paper], 'questions': records}


def build_job(job):
    paper, candidate, review, sources, repo, valid = job
    paper_id = paper['paper_id']
    if not review.exists() or not candidate.exists():
        return {'paper_id': paper_id, 'status': 'awaiting_review_or_source'}
    target = repo/'data/packs'/SLUG/f'{paper_id}.json'
    signature = hashlib.sha256(b'ialmaths-build-v2' + candidate.read_bytes() + review.read_bytes()).hexdigest()
    try:
        if target.exists():
            existing = json.loads(target.read_text())
            if existing.get('build_signature') == signature:
                return {'paper_id': paper_id, 'status': 'built', 'units': len(existing['questions']), 'marks': sum(q['marks'] for q in existing['questions']), 'resumed': True}
        pack = build_paper(paper, json.loads(candidate.read_text()), json.loads(review.read_text()), sources, repo/'assets'/SLUG, repo, valid)
        registry_path = repo/'data/imports'/SLUG/'identities.json'
        if registry_path.exists():
            registry = json.loads(registry_path.read_text())['units']
            for unit in pack['questions']:
                identity = {'parent_question_id': unit['parent_question_id'],
                            'source_sha256': unit['provenance']['question_source_sha256'],
                            'original_tariff_indices': unit['provenance']['original_tariff_indices'],
                            'marks': unit['marks']}
                if unit['question_id'] in registry and registry[unit['question_id']] != identity:
                    raise ValueError('Published assessment identity changed; assign a new ID: '+unit['question_id'])
        pack['build_signature'] = signature
        write_json(target, pack)
        return {'paper_id': paper_id, 'status': 'built', 'units': len(pack['questions']), 'marks': sum(q['marks'] for q in pack['questions'])}
    except Exception as e:
        return {'paper_id': paper_id, 'status': 'needs_review', 'error': str(e)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--candidates', type=Path, required=True)
    parser.add_argument('--reviews', type=Path, required=True)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--only', action='extend', nargs='+')
    args = parser.parse_args()
    repo = args.repo.resolve()
    spec = json.loads((repo/'data/specs'/f'{SUBJECT}.json').read_text())
    valid = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
    jobs = []
    only = set(args.only or [])
    for paper in json.loads(args.inventory.read_text())['papers']:
        if only and paper['paper_id'] not in only: continue
        candidate = args.candidates/(paper['paper_id']+'.json'); review = args.reviews/(paper['paper_id']+'.json')
        jobs.append((paper, candidate, review, args.sources, repo, valid))
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(build_job, jobs):
            status.append(result)
            print(result, flush=True)
    write_json(repo/'data/imports'/SLUG/f"{args.inventory.stem}-build-status.json", status)
    print('Built',sum(p['status']=='built' for p in status),'papers. Packs require index activation and browser verification.')


if __name__ == '__main__': main()
