"""Full-course Eduqas C120QS. Apply only to the exact reviewed PDF pairs.

The published grade bands live several pages before the indicative answers.
A second (a) can be a *different course*, while (i) and (ii) on Route B
are independently marked. The manifest records the selected regions, not
guesses from a repeated label. Page numbers are one-based PDF pages.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

import fitz

from tools.boards.common.packs import ROOT
from tools.boards.written.pearson_rows import verified_asset

REVIEWS = json.loads(Path(__file__).with_name('eduqas-rs.json').read_bytes())
GUIDE = 'https://www.eduqas.co.uk/media/gqudkmy1/spag-exemplification_.pdf'
GUIDE_HASH = '60c7b2fc1874ed978a2b388c458c8f689050c4ad986bff4e473882f953eb1514'
MARKS = {'A': 2, 'B': 5, 'C': 8, 'D': 15}
BANK = 'eduqasgcsers'


def region(doc, row, prompt=False):
    page, top, bottom = row
    if not (1 <= page <= len(doc) and 0 <= top < bottom <= 1):
        raise ValueError(f'{doc.name}: invalid row {row}')
    left, right = (.067, .9105) if prompt else (.06, .95)
    return {'page': page, 'bbox': [left, top, right, bottom]}


def preview(doc, area, part, marks):
    page = doc[area['page'] - 1]
    left, top, right, bottom = area['bbox']
    clip = fitz.Rect(left * page.rect.width, top * page.rect.height,
                     right * page.rect.width, bottom * page.rect.height)
    printed = ' '.join(page.get_text('text', clip=clip, sort=True).replace('\x08', ' ').split())
    if re.findall(r'\[(2|5|8|15)\]', printed) != [str(marks)]:
        raise ValueError(f'{doc.name}: changed tariff in {area}')
    # The left gutter often has a different text baseline. Supply its
    # complete label, including the parent of a standalone (ii).
    body = re.sub(r'\((?:[a-d]|ii?)\)|\[\d+\]', '', printed.split('Marks for spelling')[0])
    body = re.sub(r'^\d\.\s*(?:Issues of )?(?:Beliefs and Teachings|Practices|Relationships|'
                  r'Life and Death|Good and Evil|Human Rights|Origins and Meaning|Sin and Forgiveness)\s*', '', body)
    return (part + ' ' + ' '.join(body.split()))[:300]


def course_note(paper, key):
    # In these editions some (d) entries in the scheme show a conflicting
    # writing allowance. Both the cover table and the actual response page
    # specify one six-mark allocation. Keep the printed scheme visible.
    course, year = paper['paper_code'], paper['year']
    affected = (course == 'U90' and year in (2019, 2020, 2021)
                or course == 'U80' and year == 2020)
    if affected and key[3] == 'D':
        essay = '1(d)(i)' if course == 'U90' else '1(d)'
        return (f'The scheme and paper differ on SPaG. Follow the question paper and cover table. '
                f'Score 15 marks for this response and award the separate six SPaG marks only on {essay}.')
    if (course, year, key) == ('U50', 2018, 'Q02A'):
        return 'The question paper says “halal”. The scheme prints “halah” for this definition.'


def archive(paper, active, assets):
    """Keep the published combined IDs, scores and images for saved work."""
    pid = paper['paper_id']
    path = ROOT / 'data/packs' / BANK / (pid + '.json')
    if not path.exists():
        if paper['paper_code'] in ('U80', 'U90'):
            raise ValueError(f'{pid}: need the published pack to preserve existing combined IDs')
        return []
    old = json.loads(path.read_bytes())['questions']
    current = {q['question_id']: q for q in active}
    archived = []
    table = None
    for q in old:
        uid = q['question_id']
        if uid in current:
            if any(q[k] != current[uid][k] for k in ('marks', 'parent_question_id', 'question_number')):
                raise ValueError(f'{uid}: tariff or parent changed')
            continue
        if sum(current[uid + suffix]['marks'] for suffix in ('_I', '_II')) != q['marks']:
            raise ValueError(f'{uid}: cannot reconcile split')
        if table is None:
            table = json.loads((ROOT / 'data' / (BANK + '-assets') / (pid + '.json')).read_bytes())['assets']
        for name in re.findall(r'assets/eduqasgcsers/\w+/(\w+\.webp)', json.dumps(q)):
            assets[name] = verified_asset(table, name)
        q.update(historical_only=True, include_in_custom_pool=False)
        archived.append(q)
    return archived


def build(paper, qp, ms, cache, pdf_path, render, report):
    pid, unit = paper['paper_id'], paper['paper_code']
    data = REVIEWS[pid]
    for name, doc, source in [('qp', qp, 'question'), ('ms', ms, 'scheme')]:
        if sha256(Path(doc.name).read_bytes()).hexdigest() != data[name] or paper[source + '_source_sha256'] != data[name]:
            raise ValueError(f'{pid}: {name} source changed, review the layout before publishing')
    writing = data.get('writing', {})
    tasks = data['tasks']
    active, assets = [], {}
    prefix = f'assets/{BANK}/{pid}/'

    def add(key, task, scheme, doc, essay=None):
        qnum, letter = key[1:3], key[3]
        parent = f'{pid}_Q{qnum}'
        marks = 6 if essay else MARKS[letter]
        page = task['q'][0]
        qreg = [region(qp, task['q'], True)]
        sreg = [region(doc, row) for row in scheme]
        label = '(' + letter.lower() + ')'
        if essay:
            label = essay['part_label'] + ' SPaG'
        elif '_' in key:
            label += '(' + key.split('_')[1].lower() + ')'
        guide = bool(essay and task.get('guide'))
        points = ['SKILL_SPAG'] if essay else task['topics']
        title = ('Assess spelling, punctuation and grammar in the preceding response.' if essay
                 else preview(qp, qreg[0], label, marks))
        url = paper['full_paper_pdf_url']
        q = {
            'question_id': pid + '_' + key, 'parent_question_id': parent,
            'paper_id': pid, 'subject_id': paper['subject_id'], 'qualifications': [paper['spec_code']],
            'source_type': 'real_past_paper', 'is_sample': False, 'board': paper['board'],
            'level': paper['level'], 'subject': paper['subject'], 'subject_category': 'Humanities (Essay)',
            'spec_code': paper['spec_code'], 'qualification_code': paper['spec_code'],
            'component': unit, 'module_id': unit, 'year': paper['year'], 'series': paper['series'],
            'question_number': qnum, 'marks': marks,
            'estimated_minutes': max(1, round(marks * paper['duration_minutes'] / paper['total_marks'])),
            'difficulty': 'easy' if marks <= 2 else 'medium' if marks <= 8 else 'hard',
            'include_in_custom_pool': True, 'crossover_spec_points': [],
            'preview_text': title, 'scheme_scope': 'part',
            'context': {'full_question_pdf_url': url.split('#')[0] + f'#page={page}',
                        'official_resources': [{'label': 'Official question paper', 'url': url}]},
            'content': {'question_image_url': prefix + key + '_prompt.webp',
                        'mark_scheme_image_url': prefix + key + '_scheme.webp'},
            'provenance': {
                'question_source_url': url, 'scheme_source_url': GUIDE if guide else paper['full_mark_scheme_pdf_url'],
                'question_source_sha256': data['qp'], 'scheme_source_sha256': GUIDE_HASH if guide else data['ms'],
                'source_regions': qreg, 'scheme_regions': sreg,
                'review_status': 'automated_source_checks', 'reviewer_type': 'model',
                'tag_review': 'model_inferred', 'tag_basis': 'Printed heading and task wording',
                'tag_confidence': 0.95,
            },
            'primary_spec_points': ['EDUQAS_C120QS_' + unit + '_' + p for p in points],
            'part_label': label,
        }
        heading = data['headings'][str(int(qnum))]
        q['section'] = heading['title']
        if not essay and not (letter == 'A' and not key.endswith('_II')):
            name = f'Q{qnum}_heading.webp'
            q['context']['stem_image_url'] = prefix + name
            if name not in assets:
                assets[name] = render(qp, [region(qp, heading['q'], True)])
        if essay:
            q['depends_on_question_ids'] = [essay['question_id']]
            q['context']['spag_for_question_id'] = essay['question_id']
            if guide:
                q['scheme_source_note'] = ('This scheme assigns six marks without printing the scale. '
                                           'The bands below come from the Eduqas GCSE Religious Studies '
                                           'SPaG exemplification booklet, PDF page 4.')
            elif course_note(paper, key):
                q['scheme_source_note'] = course_note(paper, key)
        elif course_note(paper, key):
            q['scheme_source_note'] = course_note(paper, key)
        assets[key + '_prompt.webp'] = render(qp, qreg)
        assets[key + '_scheme.webp'] = render(doc, sreg)
        active.append(q)
        return q

    for key, task in sorted(tasks.items()):
        letter = key[3].lower()
        scheme = task['s'].copy()
        if letter != 'a':
            band = '2d' if key.startswith('Q02D') and unit in ('U10', 'U80') else letter
            scheme.append(data['bands'][band])
        q = add(key, task, scheme, ms)
        if key == writing.get('task'):
            if writing.get('guide'):
                path = Path(pdf_path(GUIDE, cache))
                if sha256(path.read_bytes()).hexdigest() != GUIDE_HASH:
                    raise ValueError(f'{pid}: Eduqas SPaG guide changed')
                with fitz.open(path) as guide:
                    add(key + '_SPAG', writing, [writing['s']], guide, q)
            else:
                add(key + '_SPAG', writing, [writing['s']], ms, q)

    total = sum(q['marks'] for q in active)
    if total != paper['total_marks']:
        raise ValueError(f'{pid}: rows do not add up to the printed total')
    history = archive(paper, active, assets)
    paper.update(resources_only=False, question_ids=[q['question_id'] for q in active])
    for field in ('available_marks', 'coverage_status', 'practice_coverage_note'):
        paper.pop(field, None)
    report[pid] = {'units': len(active), 'marks': total, 'paper_marks': total, 'skipped': [], 'counted_marks': total}
    return active + history, assets
