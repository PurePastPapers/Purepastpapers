#!/usr/bin/env python3
"""Build only reviewed, reconciled source-rendered International GCSE Business (4BS1) packs.

A copy of tools/igcsemaths/build.py with the 4BS1 subject, scheme layout (tools/igcsebus/schemes.py)
and paths. Reviews tag official 4BS1 content points (1.1.1, 3.3.2 ...); the build maps them to
EDX_IGCSE_BUS_<1_1_1>. 4BS1 is untiered.

    python3 tools/igcsebus/build.py data/imports/edxigbus/papers.json --sources DIR \
        --candidates DIR --reviews DIR [--only PAPER_ID]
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcsemaths'))
from render import SourceRenderer  # noqa: E402  (shared renderer)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from schemes import scheme_index  # noqa: E402  (4BS1 scheme layout)
import choice_rows  # noqa: E402

SUBJECT = 'EDX_IGCSE_BUS_4BS1'
SLUG = 'edxigbus'
FURNITURE = re.compile(r'DO NOT WRITE|Turn over|^\*P\d|^\d{1,2}$|^\.{4,}')
OPTION = re.compile(r'^([A-D] \S|Select one answer)')  # multiple-choice rows printed after the tariff
ANSWER = re.compile(r'\.{6,}')  # dotted answer lines
TARIFF = re.compile(r'^\(\d{1,2}\)$')
INSTRUCTION = re.compile(r'^(Answer ALL questions|Some questions must be answered with a cross|answer, put a line through the box)')
LEVEL = 'International GCSE'  # display level is pending William's approval of the mock-ups
sid = lambda code: 'EDX_IGCSE_BUS_' + str(code).replace('.', '_')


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


CASE_HEADER = '<p>Case information printed before this part. Only the selected unit is scored:</p>'
SUPPLIED_FORMULAE = re.compile(
    r'\b(?:gross profit margin|operating profit margin|return on capital employed|ROCE|current ratio|acid[ -]test ratio)\b',
    re.I,
)


def formulae_link(paper_url, page, summary):
    if page and re.match(r'\s*Calculate\b', summary, re.I) and SUPPLIED_FORMULAE.search(summary):
        return {'kind': 'formula_sheet', 'label': 'Formulae provided with the paper (PDF)',
                'url': f"{paper_url.split('#')[0]}#page={page}"}
    return None


def with_opening_case(stem_html, opening_case_url):
    """Restore the case that precedes Question 1 on later numbered questions."""
    case = f'<img data-math-image="{html.escape(opening_case_url, quote=True)}" alt="Opening case study" />'
    return CASE_HEADER + case + stem_html.removeprefix(CASE_HEADER)


def build_paper(paper, candidate, review, sources, asset_dir, repo, valid_ids, higher_only):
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
    schemes, part_schemes = scheme_index(ms, len(candidate['questions']))
    renderer, scheme_renderer = SourceRenderer(qp), SourceRenderer(ms)
    with pdfplumber.open(qp) as doc:
        formula_page = None
        for i, page in enumerate(doc.pages[:4], 1):
            text = ' '.join((page.extract_text() or '').lower().split())
            if 'formulae' in text and 'gross profit margin' in text and 'return on capital employed' in text:
                formula_page = i
                break
        sizes = [(p.cropbox[2] - p.cropbox[0], p.cropbox[3] - p.cropbox[1]) for p in doc.pages]
        # Candidate coordinates are relative to the crop box (tools/gcsemaths/extract.py).
        glyphs, rows = [], []
        for p in doc.pages:
            x0, y0 = p.cropbox[0], p.cropbox[1]
            glyphs.append([(c['top'] - y0, c['bottom'] - y0) for c in p.chars if 25 < c['x0'] - x0 < p.cropbox[2] - x0 - 60])
            lines = {}
            for w in p.extract_words():
                if w.get('upright', True):  # 4BS1 margins print "DO NOT WRITE IN THIS AREA" rotated
                    lines.setdefault(round(w['top']), []).append(w)
            rows.append([(min(w['top'] for w in ws) - y0, max(w['bottom'] for w in ws) - y0,
                          ' '.join(w['text'] for w in sorted(ws, key=lambda w: w['x0'])), min(w['x0'] for w in ws) - x0)
                         for _, ws in sorted(lines.items())])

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
        ends = [bottom for top, bottom, text, _ in rows[page - 1] if b * h <= top < d * h and INSTRUCTION.match(text)]
        return {**region, 'bbox': [a, round((max(ends) + 6) / h, 6), c, d]} if ends else region

    def drop_paper_total(region):
        # The last question's page ends with "TOTAL FOR PAPER IS 100 MARKS".
        page, (a, b, c, d) = region['page'], region['bbox']
        h = sizes[page - 1][1]
        tops = [top for top, bottom, text, _ in rows[page - 1] if b * h < top < d * h and text.upper().startswith('TOTAL FOR PAPER')]
        return {**region, 'bbox': [a, b, c, round((min(tops) - 4) / h, 6)]} if tops else region
    records = []
    opening_case_url = None
    for question in candidate['questions']:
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
        if prefix:
            renderer.render(prefix, stem_image)
            if question['number'] == '1':
                opening_case_url = stem_image.relative_to(repo).as_posix()
        # Body rows inside this question's regions, in reading order: (page, top, bottom, text).
        body = []
        for region in question['regions']:
            page, (_, b, _, d) = region['page'], region['bbox']
            h = sizes[page - 1][1]
            body += [(page, top, bottom, text, x) for top, bottom, text, x in rows[page - 1]
                     if b * h - 2 <= top < d * h and (ANSWER.search(text) or not FURNITURE.search(text))]

        printed_options = choice_rows.answer_rows(body)

        def option(row):
            # A complete run can also have shallower indentation or just letters.
            return row in printed_options or (bool(OPTION.match(row[3])) and
                                              (row[3].startswith('Select') or row[4] >= 100))

        def label_index(part):
            begin = part['start']
            return next(i for i, row in enumerate(body) if (row[0], row[1]) >= (begin['page'], begin['top'] - 2))

        def lead_in(part):
            """First body row of the text printed directly above the part's label (a case extract,
            a figure, "Samsung is considering the following options"), read back across a page
            break until an answer line, a multiple-choice option or a tariff; None if there is none."""
            index = raw_parts.index(part)
            if not index or not part.get('start'):
                return None
            previous = raw_parts[index - 1]
            i, lead = label_index(part), None
            while i > 0:
                page, top, bottom, text, _ = body[i - 1]
                if (page, top) <= (previous['page'], previous['bottom']) or ANSWER.search(text) \
                        or option(body[i - 1]) or TARIFF.match(text) or INSTRUCTION.match(text):
                    break
                lead, i = body[i - 1], i - 1
            return lead

        def part_start(part):
            # From the part's lead-in, else its first label, else just after the previous tariff.
            index = raw_parts.index(part)
            begin, lead = part.get('start'), lead_in(part)
            if lead:
                return (lead[0], max(0, clear_top(lead[0], lead[1] - 4)) / sizes[lead[0] - 1][1])
            if begin:
                y = clear_top(begin['page'], begin['top'] - 4)
                return (begin['page'], max(0, y) / sizes[begin['page'] - 1][1])
            if index == 0:
                return (question['regions'][0]['page'], question['regions'][0]['bbox'][1])
            previous = raw_parts[index - 1]
            return (previous['page'], (previous['bottom'] + 7) / sizes[previous['page'] - 1][1])

        def part_end(part):
            # A part ends at its tariff "(n)", or after the multiple-choice options 4BS1 prints
            # below the tariff. Text between it and the next label is the next part's lead-in.
            # The last part ends the same way: its answer space and "Total for Question" follow.
            index = raw_parts.index(part)
            if part.get('bottom') is not None:
                end = part['bottom']
                nxt = raw_parts[index + 1].get('start') if index + 1 < len(raw_parts) else None
                for row in body:
                    page, top, bottom, text, _ = row
                    if (page, top) <= (part['page'], part['bottom']):
                        continue
                    if nxt and (page, top) >= (nxt['page'], nxt['top'] - 2):
                        break
                    if page != part['page'] or not (option(row) or TARIFF.match(text)):
                        break
                    end = bottom
                    if row in printed_options and re.match(r'^D(?:\s|$)', text):
                        break  # The next case may begin "A customer ...".
                return (part['page'], (end + 7) / sizes[part['page'] - 1][1])
            last = question['regions'][-1]
            return (last['page'], last['bbox'][3])

        def context_regions(part):
            """The question's introduction plus every earlier part's lead-in: the case material a
            student has read by this part, without the earlier parts' own questions."""
            out = list(prefix)
            for earlier in raw_parts[1:raw_parts.index(part)]:
                lead = lead_in(earlier)
                if lead:
                    begin = earlier['start']
                    out += clip(question['regions'], part_start(earlier),
                                (begin['page'], max(0, clear_top(begin['page'], begin['top'] - 4)) / sizes[begin['page'] - 1][1]))
            return out
        for ui, unit in enumerate(checked['units'], 1):
            if unit.get('review_status') != 'model_reviewed':
                raise ValueError(f"Q{question['number']}: unresolved unit review")
            primary = [sid(n) for n in unit['statements']]
            crossover = [sid(n) for n in unit.get('prerequisites', []) if sid(n) not in primary]
            if not primary or any(tag not in valid_ids for tag in primary + crossover):
                raise ValueError(f"Q{question['number']}: invalid statement tags")
            if paper['tier'] == 'Foundation' and any(tag in higher_only for tag in primary + crossover):
                raise ValueError(f"Q{question['number']}: Foundation unit tagged with Higher-only content")
            chosen = [original[label].popleft() for label in unit['parts']]
            marks = sum(p['marks'] for p in chosen)
            whole = len(chosen) == len(raw_parts)
            regions = question['regions'] if whole else []
            if not whole:
                for part in chosen:
                    regions.extend(clip(question['regions'], part_start(part), part_end(part)))
            regions = choice_rows.reviewed(paper['paper_id'], candidate['source_sha256'],
                                           question['number'], ui, unit['parts'], marks, regions)
            image = full_image if whole else root / f"Q{int(question['number']):02}_U{ui:02}.webp"
            if not whole: renderer.render(regions, image)
            # 4BS1 schemes box every printed part separately: a unit shows only its own boxes.
            own = [part_schemes.get((question['number'], p['part_label'])) for p in chosen]
            unit_scheme, unit_scheme_regions = scheme_image, schemes[question['number']]
            if all(own) and len(checked['units']) > 1:
                unit_scheme_regions = [r for box in own for r in box]
                unit_scheme = root / f"Q{int(question['number']):02}_U{ui:02}_scheme.webp"
                scheme_renderer.render(unit_scheme_regions, unit_scheme)
            rel = lambda path: path.relative_to(repo).as_posix()
            label = unit.get('display_part_label') or (' + '.join(unit['parts']) if len(unit['parts']) > 1 else unit['parts'][0])
            record = {
                'question_id': f"{paper['paper_id']}_Q{int(question['number']):02}_U{ui:02}",
                'parent_question_id': f"{paper['paper_id']}_Q{int(question['number']):02}",
                'source_type': 'real_past_paper', 'is_sample': False,
                'paper_id': paper['paper_id'], 'subject_id': SUBJECT, 'board': 'Edexcel',
                'level': LEVEL, 'subject': 'Business', 'tier': paper['tier'],
                'spec_code': '4BS1', 'qualification_code': '4BS1',
                'is_as': False, 'is_official_sample': bool(paper.get('is_sample')), 'subject_category': 'Humanities / Mixed',
                'year': paper['year'], 'series': paper['series'], 'component': paper['component'],
                'question_number': question['number'], 'marks': marks,
                'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['max_marks'])),
                'difficulty': unit['difficulty'], 'calculator': paper['calculator'],
                'official_statements': [str(n) for n in unit['statements']],
                'primary_spec_points': primary, 'crossover_spec_points': crossover,
                'preview_text': unit['summary'], 'include_in_custom_pool': True,
                'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '', 'mark_scheme_image_url': rel(unit_scheme)},
                # A whole single-unit question's scheme is exactly its own; only split units say "including other parts".
                'scheme_scope': 'whole_question' if whole and len(checked['units']) == 1 else 'part' if unit_scheme != scheme_image else 'full_question',
                'scheme_question_number': question['number'],
                'context': {'full_question_image_url': rel(full_image)} if not whole else {},
                'provenance': {'review_status': 'model_reviewed', 'reviewer_type': 'model',
                    'question_source_sha256': candidate['source_sha256'], 'scheme_source_sha256': ms_sha,
                    'original_question_source_sha256': paper['documents']['question_paper']['sha256'],
                    'original_scheme_source_sha256': paper['documents']['mark_scheme']['sha256'],
                    'question_page_offset': paper['documents']['question_paper'].get('source_pages_inclusive', [1])[0]-1,
                    'scheme_page_offset': paper['documents']['mark_scheme'].get('source_pages_inclusive', [1])[0]-1,
                    'scheme_regions': unit_scheme_regions,
                    'source_regions': regions, 'original_parts': unit['parts'],
                    'original_tariff_indices': [raw_parts.index(part) for part in chosen],
                    'difficulty_basis': unit['difficulty_basis'],
                    'tier': paper['tier'],
                    'official_statements': [str(n) for n in unit['statements']], 'prerequisite_statements': [str(n) for n in unit.get('prerequisites', [])],
                    'context_basis': unit['context_basis'], 'qualification_code': paper['qualification_code']},
            }
            if label: record['part_label'] = label
            # The total line supplies marks for any unparted question, including written work.
            if unit.get('multiple_choice') is True:
                record['question_type'] = 'multiple_choice'
            unit_prefix = prefix
            if not whole:
                unit_prefix = context_regions(min(chosen, key=lambda part: raw_parts.index(part)))
                unit_prefix.extend(r for r in question['regions'] if r.get('shared_figure') and r not in unit_prefix)
            context_image = stem_image
            if unit_prefix and unit_prefix != prefix:
                context_image = root / f"Q{int(question['number']):02}_U{ui:02}_context.webp"
                renderer.render(unit_prefix, context_image)
            if unit_prefix and not whole:
                record['context']['shared_stem_html'] = CASE_HEADER + '<img data-math-image="'+rel(context_image)+'" alt="Shared source stem for question '+html.escape(question['number'])+'" />'
            if opening_case_url and question['number'] != '1':
                record['context']['shared_stem_html'] = with_opening_case(
                    record['context'].get('shared_stem_html', ''), opening_case_url)
            formulae = formulae_link(paper['documents']['question_paper']['url'], formula_page,
                                    unit['summary'])
            if formulae:
                record['context']['official_resources'] = [formulae]
            records.append(record)
    if sum(r['marks'] for r in records) != paper['max_marks']:
        raise ValueError('Published unit marks do not reconcile to the component')
    component = paper['component']
    title = f"{paper['series']} {paper['year']} · {paper['component_title']}"
    if paper.get('is_sample'): title = f"Official sample · {paper['component_title']}"
    variant = paper.get('variant', 'standard')
    if variant != 'standard' and not title.lower().endswith(f' · {variant.lower()}'):
        title += f' · {variant.title()}'
    docs = paper['documents']
    runtime_paper = {'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper', 'subject_id': SUBJECT,
        'board': 'Edexcel', 'level': LEVEL, 'subject': 'Business', 'tier': paper['tier'],
        'spec_code': '4BS1', 'year': paper['year'], 'series': paper['series'],
        'paper_code': component, 'title': title, 'calculator': paper['calculator'], 'total_marks': paper['max_marks'],
        'duration_minutes': paper['duration_minutes'], 'duration_note': paper.get('duration_note'),
        'qualification_code': '4BS1', 'is_as': False,
        'question_ids': [r['question_id'] for r in records], 'is_official_sample': bool(paper.get('is_sample')),
        'source_bundle_url': docs['question_paper']['url'] if paper.get('source_format') == 'zip' else None,
        'full_paper_pdf_url': (docs['question_paper']['url'] + ('#page='+str(docs['question_paper']['source_pages_inclusive'][0]) if docs['question_paper'].get('source_pages_inclusive') else '')) if paper.get('source_format') != 'zip' else None,
        'full_mark_scheme_pdf_url': (docs['mark_scheme']['url'] + ('#page='+str(docs['mark_scheme']['source_pages_inclusive'][0]) if docs['mark_scheme'].get('source_pages_inclusive') else '')) if paper.get('source_format') != 'zip' else None, 'official_source_url': docs['question_paper']['url'],
        'examiner_report_url': docs.get('examiner_report', {}).get('url')}
    return {'pack_id': paper['paper_id'].lower(), 'papers': [runtime_paper], 'questions': records}


def build_job(job):
    paper, candidate, review, sources, repo, valid, higher_only = job
    paper_id = paper['paper_id']
    if not review.exists() or not candidate.exists():
        return {'paper_id': paper_id, 'status': 'awaiting_review_or_source'}
    target = repo/'data/packs'/SLUG/f'{paper_id}.json'
    signature = hashlib.sha256(b'igcsebus-build-v6' + candidate.read_bytes() + review.read_bytes()).hexdigest()
    signature = choice_rows.signature(paper_id, signature)
    try:
        if target.exists():
            existing = json.loads(target.read_text())
            if existing.get('build_signature') == signature:
                return {'paper_id': paper_id, 'status': 'built', 'units': len(existing['questions']), 'marks': sum(q['marks'] for q in existing['questions']), 'resumed': True}
        pack = build_paper(paper, json.loads(candidate.read_text()), json.loads(review.read_text()), sources, repo/'assets'/SLUG, repo, valid, higher_only)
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
    higher_only = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points'] if p.get('tier') == 'Higher'}
    jobs = []
    only = set(args.only or [])
    for paper in json.loads(args.inventory.read_text())['papers']:
        if only and paper['paper_id'] not in only: continue
        candidate = args.candidates/(paper['paper_id']+'.json'); review = args.reviews/(paper['paper_id']+'.json')
        jobs.append((paper, candidate, review, args.sources, repo, valid, higher_only))
    status = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(build_job, jobs):
            status.append(result)
            print(result, flush=True)
    write_json(repo/'data/imports'/SLUG/f"{args.inventory.stem}-build-status.json", status)
    print('Built',sum(p['status']=='built' for p in status),'papers. Packs require index activation and browser verification.')


if __name__ == '__main__': main()
