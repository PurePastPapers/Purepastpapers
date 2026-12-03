"""Activate only source-reviewed units in an existing OCR science archive."""
import argparse
import base64
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.boards.common.packs import write_json, write_pack
from tools.boards.ocr.science import ROOT, build_one, read_json


def eligible_questions(questions):
    selected = {}
    # The importer has already established that dependencies precede their consumers.
    for q in questions:
        if (q.get('include_in_custom_pool') and q['provenance']['review_status'] == 'model_reviewed'
                and not q.get('context', {}).get('required_stimulus_unavailable')
                and all(id_ in selected for id_ in q.get('depends_on_question_ids', []))):
            selected[q['question_id']] = q
    return list(selected.values())


def scoped_report(report, questions):
    parts = defaultdict(set)
    for q in questions:
        parts[q['question_number']].add(q.get('part_label', ''))
    sections = []
    for section in report['sections']:
        targets = []
        for target in section['targets']:
            if 'q' in target:
                prefix = target.get('part', '')
                candidates = parts.get(str(target['q']), ())
                if any(not prefix or part == prefix or part.startswith(prefix + '(') for part in candidates):
                    targets.append(target)
            elif target.get('questions'):
                numbers = [number for number in target['questions'] if str(number) in parts]
                if numbers:
                    targets.append({**target, 'questions': numbers})
            else:
                targets.append(target)
        if targets:
            sections.append({**section, 'targets': targets, 'id': f's{len(sections) + 1}'})
    return {**report, 'sections': sections}


def release(config_path, sources, pid, allow_partial=False):
    config = read_json(config_path)
    slug = config['slug']
    relative = Path(slug) / f'{pid}.json'
    existing = ROOT / 'data/packs' / relative
    if not existing.is_file():
        raise ValueError(f'{pid}: archive component is not already registered')
    source = next((p for p in read_json(ROOT / 'data/imports' / slug / 'inventory.json')['papers']
                   if p['paper_id'] == pid), None)
    if not source or source['is_sample'] or not 2017 <= source['year'] <= 2020:
        raise ValueError(f'{pid}: expected a released OCR science archive component from 2017–2020')
    review = read_json(config_path.with_name('source-reviews.json'))[pid]
    with TemporaryDirectory(prefix='ocr-science-release-') as staging:
        staging = Path(staging)
        build_one(config, source, sources, review=review, output_repo=staging)
        bundle = read_json(staging / 'data/packs' / relative)
        paper, = bundle['papers']
        old, = read_json(existing)['papers']
        selected = eligible_questions(bundle['questions'])
        ids = [q['question_id'] for q in selected]
        marks = sum(q['marks'] for q in selected)
        complete = marks == paper['total_marks']
        if not ids or (not complete and not allow_partial) or not set(old['question_ids']) <= set(ids):
            raise ValueError(f'{pid}: {len(ids)} eligible units and {marks}/{paper["total_marks"]} marks')
        if any(q['provenance']['scheme_locator'] == 'legacy_ocr_table' for q in selected):
            raise ValueError(f'{pid}: legacy scheme row requires a precise crop')
        paper.update(question_ids=ids, coverage_status='complete' if complete else 'partial', available_marks=marks)
        for row in selected:
            evidence = row['provenance']['context_evidence']
            pages = [region['page'] for region in row['provenance']['source_regions']]
            pages.extend(r['page'] for item in evidence if item['document'] == 'question_paper' for r in item['regions'])
            row['context']['full_question_pdf_url'] = f'{paper["full_paper_pdf_url"]}#page={min(pages)}'
            drawing_page = review.get('drawing_pages', {}).get(row['scheme_question_number'])
            if drawing_page:
                row['context'].setdefault('official_resources', []).append({
                    'kind': 'question_pdf', 'label': 'Open the original drawing or graph page (PDF)',
                    'url': f'{paper["full_paper_pdf_url"]}#page={drawing_page}',
                })
        staged_report = staging / 'data/imports' / slug / 'reports' / f'{pid}.json'
        report = read_json(staged_report) if staged_report.exists() else None
        if paper.get('examiner_report_url') and not report:
            raise ValueError(f'{pid}: examiner report could not be rebuilt')
        if report:
            report = scoped_report(report, selected)
        catalogue = read_json(staging / 'data' / f'{slug}-assets' / f'{pid}.json')
        assets = {name: base64.b64decode(asset['base64'], validate=True)
                  for name, asset in catalogue['assets'].items()}
        write_pack(slug, paper, selected, assets)
        if report:
            write_json(ROOT / 'data/imports' / slug / 'reports' / f'{pid}.json', report)
            write_json(ROOT / 'data/reports' / relative, report)
    return {'paper_id': pid, 'parts': len(ids), 'marks': marks, 'complete': complete,
            'report_sections': len(report['sections']) if report else 0,
            'linked_parts': sum(bool(q.get('depends_on_question_ids')) for q in selected)}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config', type=Path)
    cli.add_argument('--sources', required=True, type=Path)
    cli.add_argument('--paper', required=True)
    cli.add_argument('--allow-partial', action='store_true')
    args = cli.parse_args()
    print(release(args.config, args.sources, args.paper, args.allow_partial))
