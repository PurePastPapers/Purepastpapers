"""Build the source-linked Eduqas Food packs from reviewed per-paper maps."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUBJECT = 'EDUQAS_GCSE_FOOD_C560P1'
MAPS = Path(__file__).with_name('maps')


def build(config):
    paper = config['paper'].copy()
    PID = paper['paper_id']
    QP = paper['full_paper_pdf_url']
    MS = paper['full_mark_scheme_pdf_url']
    QHASH = config['question_source_sha256']
    MHASH = config['scheme_source_sha256']
    questions = []
    for unit in config['units']:
        number = unit['number']
        part = unit['part']
        marks = unit['marks']
        qp = unit['question_page']
        sp = unit['scheme_first_page']
        send = unit['scheme_last_page']
        qid = f'{PID}_Q{number}{part.upper()}'
        reference = f'{number}({part})' if part else str(number)
        resources = [{
            'kind': 'question_pdf',
            'label': f'Official question paper: question {reference} (PDF page {qp})',
            'url': f'{QP}#page={qp}',
        }]
        if number == 1:
            resources.append({
                'kind': 'question_pdf',
                'label': 'Official visual stimulus for Question 1 (PDF page 2)',
                'url': f'{QP}#page=2',
            })
        q = {
            'question_id': qid,
            'source_type': 'real_past_paper',
            'is_sample': False,
            'paper_id': PID,
            'subject_id': SUBJECT,
            'board': 'WJEC Eduqas',
            'level': 'GCSE',
            'subject': 'Food Preparation & Nutrition',
            'subject_category': 'Applied / Mixed',
            'spec_code': 'C560P1',
            'qualification_code': 'C560P1',
            'year': paper['year'],
            'series': paper['series'],
            'component': 'C560UA0-1',
            'question_number': str(number),
            'section': 'Section A' if number == 1 else 'Section B',
            'marks': marks,
            'estimated_minutes': max(1, round(marks * 1.05)),
            'difficulty': 'hard' if marks >= 6 else 'medium' if marks >= 3 else 'easy',
            'include_in_custom_pool': True,
            'extended_response': marks >= 6,
            'primary_spec_points': ['EDUQAS_GCSE_FOOD_' + point for point in unit['spec_points']],
            'crossover_spec_points': [],
            'preview_text': unit['preview'],
            'scheme_scope': 'part' if part else 'full_question',
            'scheme_question_number': reference,
            'content': {
                'question_html': unit.get('question_html', ''),
                'question_image_url': unit.get('question_image_url'),
                'mark_scheme_html': '', 'mark_scheme_image_url': None,
            },
            'context': {'official_resources': resources, 'official_scheme_required': True},
            'provenance': {
                'review_status': 'model_reviewed',
                'reviewer_type': 'model',
                'question_source_sha256': QHASH,
                'scheme_source_sha256': MHASH,
                'question_source_url': f'{QP}#page={qp}',
                'scheme_source_url': f'{MS}#page={sp}',
                'scheme_pdf_pages_1_based': [sp, send],
                'question_pdf_page_1_based': qp,
                'source_note': 'Official PDF sources; read the full labelled unit and its complete scheme, including any continuation pages.',
            },
        }
        if unit.get('shared_stem_html'):
            q['context']['shared_stem_html'] = unit['shared_stem_html']
        if unit.get('stem_image_url'):
            q['context']['stem_image_url'] = unit['stem_image_url']
        if part:
            q.update(parent_question_id=f'{PID}_Q{number}', part_label=f'({part})')
        questions.append(q)
    excluded_marks = sum(item['marks'] for item in paper['excluded_questions'])
    if sum(q['marks'] for q in questions) + excluded_marks != paper['total_marks']:
        raise ValueError(f'{PID}: available and excluded marks do not reconcile')
    paper['question_ids'] = [q['question_id'] for q in questions]
    return {'pack_id': config['pack_id'], 'papers': [paper], 'questions': questions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('years', nargs='*', help='Years to build; defaults to all mapped papers')
    parser.add_argument('--check', action='store_true', help='Compare parsed JSON without changing packs')
    args = parser.parse_args()
    paths = [MAPS / f'{year}.json' for year in args.years] if args.years else sorted(MAPS.glob('*.json'))
    for path in paths:
        config = json.loads(path.read_text())
        pack = build(config)
        output = ROOT / 'data/packs/gcsefood' / f"{config['paper']['paper_id']}.json"
        if args.check:
            if json.loads(output.read_text()) != pack:
                raise ValueError(f'{output}: generated JSON differs')
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(pack, ensure_ascii=False, separators=(',', ':')) + '\n')
        print(f"{config['paper']['paper_id']}: {len(pack['questions'])} units, {sum(q['marks'] for q in pack['questions'])} marks")


if __name__ == '__main__':
    main()
