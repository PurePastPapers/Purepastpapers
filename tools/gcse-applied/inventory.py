"""Group official catalogue downloads by exact GCSE component and sitting."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import fitz

from tools.boards.common.packs import write_json

HERE = Path(__file__).resolve().parent
QUALIFICATIONS = json.loads((HERE / 'qualifications.json').read_text())
SITTING = re.compile(r'-(JUN|NOV)(\d{2})(?:[-.]|$)')
KINDS = ('question_paper', 'mark_scheme', 'examiner_report', 'insert', 'supporting_material', 'erratum')
FIELDS = ('kind', 'file_name', 'title', 'label', 'url', 'publication_date', 'publisher_sha1', 'sha256', 'bytes', 'contains')


def aqa_groups(source, code, config):
    manifest = json.loads((source / code / 'manifest.json').read_text())
    groups, other = {}, []
    for item in manifest['records']:
        name = item['file_name'].upper()
        session = SITTING.search(name)
        if session:
            year = 2000 + int(session[2])
            season = {'JUN': 'June', 'NOV': 'November'}[session[1]]
        elif 'sample set 1' in item['title'].lower():
            year, season = None, 'Sample'
        else:
            other.append(item)
            continue
        component = next((key for key, value in config['components'].items()
                          if name.startswith(f'AQA-{code}{value.get("sample_code", key) if year is None else key}-')
                          or (code == '8585' and item['kind'] == 'examiner_report'
                              and name.startswith('AQA-85851-'))), None)
        if component is None:
            other.append(item)
            continue
        if item['kind'] not in KINDS:
            other.append(item)
            continue
        documents = groups.setdefault((year, season, component), {})
        if item['kind'] in documents:
            raise ValueError(f"Ambiguous AQA {code}/{component} {season} {year}: {item['kind']}")
        documents[item['kind']] = item
    result = []
    for (year, season, key), docs in sorted(groups.items(), key=lambda item: (item[0][0] or 9999, item[0][1:])):
        component = config['components'][key]
        spec_component = component.get('sample_code', key) if year is None else key
        identity = 'SAMPLE' if year is None else f'{year}_{season.upper()}'
        paper_suffix = key.zfill(2) if key.isdigit() else key
        result.append({'paper_id': f'AQA_{code}_{identity}_{paper_suffix}', 'component': key,
                       'official_paper_code': f'{code}/{spec_component}', 'year': year,
                       'series': season, 'documents': docs})
    return result, other


def ocr_groups(source):
    raw = json.loads((source / 'ocr-j203-inventory.json').read_text())
    result = []
    for paper in raw['papers']:
        result.append({**{key: paper[key] for key in ('paper_id', 'component', 'year', 'series', 'documents')},
                       'official_paper_code': f"J203/{paper['component']}"})
    return result, []


def compact(text):
    return ' '.join(text.split())


def boundaries(path, board, kind, paper):
    with fitz.open(path) as doc:
        pages = [compact(page.get_text()) for page in doc]
        if kind not in ('question_paper', 'mark_scheme', 'examiner_report'):
            return {'source_pages': len(doc)}
        code = paper['official_paper_code']
        pattern = re.compile(rf'(?<![\w/]){re.escape(code)}(?![\w/])', re.I)
        role = {
            'question_paper': r'(?:\bMaterials\b.*\bInstructions\b|INSTRUCTIONS\b.*(?:INFORMATION|ADVICE))',
            'mark_scheme': r'\bMark Scheme\b',
            'examiner_report': r'Report on the Exam|Examiners.? Report|Examiners.? report',
        }[kind]
        matching = [i for i, text in enumerate(pages)
                    if pattern.search(text) and re.search(role, text, re.I)]
        if kind == 'question_paper' and not matching and board == 'OCR':
            matching = [0] if pattern.search(pages[0]) and 'INSTRUCTIONS' in pages[0] else []
        if not matching and board == 'AQA' and paper['year'] is None:
            subject = {'8132': 'BUSINESS', '8582': 'PHYSICAL EDUCATION',
                       '8585': 'FOOD PREPARATION AND NUTRITION'}[code.split('/')[0]]
            component = code.split('/')[1]
            matching = [i for i, text in enumerate(pages[:2])
                        if re.search(rf'\bGCSE {subject}\b', text, re.I)
                        and (re.search(rf'\bPaper {component}\b', text, re.I) or component == '1' and subject.startswith('FOOD'))
                        and ((kind == 'question_paper' and 'SPECIMEN' in text.upper())
                             or (kind == 'mark_scheme' and re.search(role, text, re.I)))]
        if not matching:
            raise ValueError(f'{path.name}: printed {code} {kind} cover not found')
        index = matching[0]
        printed_season = paper['series']
        if paper['year'] and kind != 'question_paper':
            seasons = ('June', 'Summer') if printed_season == 'June' else ('November', 'Autumn')
            match = re.search(rf"({'|'.join(seasons)})\s+{paper['year']}", pages[index], re.I)
            legacy_stamp = f"{str(paper['year'])[-2:]}6G{code}/MS"
            if (not match and board == 'AQA' and paper['series'] == 'November'
                    and paper['year'] in (2020, 2021) and kind == 'mark_scheme'
                    and re.search(rf"June\s+{paper['year']}", pages[index], re.I)
                    and legacy_stamp.lower() in pages[index].lower()):
                printed_season = 'June'
            elif not match:
                raise ValueError(f'{path.name}: published series conflicts with printed source')
            else:
                printed_season = match[1].title()
        if paper['year'] and kind == 'question_paper':
            if board == 'AQA':
                month = {'June': 'Jun', 'November': 'Nov'}[paper['series']]
                stamp = f"{str(paper['year'])[-2:]}{code.replace('/', '')}"
                if not any(mark in pages[index] for mark in (stamp, f'{month}{str(paper["year"])[-2:]}', str(paper['year']))):
                    date = re.search(r'IB/[A-Z]/([A-Z][a-z]{2})(\d{2})', pages[index])
                    if not date or date[1] != month or date[2] != str(paper["year"])[-2:]:
                        raise ValueError(f'{path.name}: AQA question-paper sitting imprint not found')
            elif str(paper['year']) not in pages[index]:
                raise ValueError(f'{path.name}: OCR question-paper year not printed on cover')
        result = {'source_pages': len(doc), 'cover_page': index + 1}
        if paper['year'] and printed_season != paper['series']:
            result['printed_series'] = printed_season
        if kind == 'question_paper':
            end = next((i for i, text in enumerate(pages[index + 1:], index + 1)
                        if re.search(r'\bEND OF (?:QUESTION PAPER|QUESTIONS)\b', text, re.I)), None)
            if end is not None:
                result['last_page'] = end + 1
        return result


def verified_document(source, code, config, paper, kind, item):
    doc = {key: item[key] for key in FIELDS if key in item}
    if 'sha256' not in doc:
        return {**doc, 'availability': 'listed_unverified', **({'error': item['error']} if 'error' in item else {})}
    candidates = [source / code / doc['file_name']]
    if 'publisher_sha1' in doc:
        candidates.append(source / code / doc['publisher_sha1'] / doc['file_name'])
    path = next((candidate for candidate in candidates if candidate.exists()), None)
    if not path or hashlib.sha256(path.read_bytes()).hexdigest() != doc['sha256']:
        raise ValueError(f"{paper['paper_id']}: cached PDF differs from {doc['file_name']}")
    try:
        return {**doc, 'availability': 'verified_public_pdf',
                **boundaries(path, config['board'], kind, paper)}
    except ValueError as error:
        return {**doc, 'availability': 'verified_bytes_cover_review_required', 'cover_review': str(error)}


def build(source, code):
    config = QUALIFICATIONS[code]
    papers, assessment_only = (aqa_groups(source, code, config) if config['board'] == 'AQA'
                                else ocr_groups(source))
    for paper in papers:
        paper['documents'] = {kind: verified_document(source, code, config, paper, kind, doc)
                              for kind, doc in paper['documents'].items()}
        paper['unavailable'] = [kind for kind in ('question_paper', 'mark_scheme', 'examiner_report')
                                if kind not in paper['documents']]
        paper.update(untiered=True, options=[], **config['components'][paper['component']])
    present = {(p['year'], p['series'], p['component']) for p in papers}
    series = [(y, 'June') for y in (2018, 2019, 2022, 2023, 2024, 2025, 2026) if y >= config['first_exam']]
    series += [(2020, 'November'), (2021, 'November')]
    return {'subject_id': config['subject_id'], 'qualification_code': code, 'board': config['board'],
            'assessment_url': config['assessment_url'], 'specification_url': config['spec_url'],
            'untiered': True, 'options': [], 'papers': papers,
            'unlisted_sittings': [{'year': y, 'series': series, 'component': c,
                                   'status': 'no_paper_link_in_public_catalogue'}
                                  for y, series in sorted(series)
                                  for c in config['components'] if (y, series, c) not in present],
            'assessment_only': config['assessment_only'],
            'unmatched_catalogue_resources': [{k: row[k] for k in FIELDS if k in row}
                                               for row in assessment_only],
            **({'series_note': config['series_note']} if 'series_note' in config else {})}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', required=True, type=Path)
    parser.add_argument('--output', default=Path('data/imports/gcse-applied/source-inventory.json'), type=Path)
    args = parser.parse_args()
    manifest = {code: build(args.sources, code) for code in QUALIFICATIONS}
    write_json(args.output, manifest)
    for code, entry in manifest.items():
        print(code, len(entry['papers']), 'public catalogue rows', len(entry['unlisted_sittings']), 'unlisted sittings')
