#!/usr/bin/env python3
"""Read Pearson's public Politics catalogue and verify local source files."""
import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlencode

HOST = 'https://qualifications.pearson.com'
COURSE = HOST + '/en/qualifications/edexcel-a-levels/politics-2017.coursematerials.html'
QUERY = HOST + '/services/pearson/algolia/GET.servlet?' + urlencode({
    'fq': 'category:"Pearson-UK:Specification-Code/al17-politics"',
})
FILE = re.compile(r'9pl0[-_](01|02|3a|3b)[-_](que|rms|msc|pef)[-_](\d{8})\.pdf$', re.I)
KINDS = {'que': 'question_paper', 'rms': 'mark_scheme', 'msc': 'mark_scheme', 'pef': 'examiner_report'}
SPEC_NAME = 'a-level-politics-specification.pdf'
SAMPLE_NAME = 'a-level-politics-sample-assessment-materials.pdf'
# One source PDF contains all parts of the SAM. Values are PDF page ranges, 1-based inclusive.
SAMPLE_PAGES = {
    '01': {'question_paper': [15, 38], 'mark_scheme': [39, 56], 'source_booklet': [11, 14]},
    '02': {'question_paper': [61, 85], 'mark_scheme': [87, 128], 'source_booklet': [57, 60]},
    '3A': {'question_paper': [129, 150], 'mark_scheme': [151, 166]},
    '3B': {'question_paper': [167, 188], 'mark_scheme': [189, 204]},
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def download(url, path):
    tmp = path.with_suffix(path.suffix + '.part')
    subprocess.run(['curl', '--silent', '--show-error', '--fail', '--max-time', '100', '--retry', '1',
                    '--output', str(tmp), url], check=True)
    tmp.replace(path)


def resource(record):
    path = record['url']
    if not path.startswith('/content/dam/'):
        raise ValueError(path)
    return {'url': HOST + quote(path, safe='/:()_-.'),
            'file_name': path.rsplit('/', 1)[-1],
            'catalogue_title': record['title'].strip(),
            'catalogue_status': 'restricted' if '/secure/' in path or record.get('gating') else 'public',
            'catalogue_object_id': record.get('objectID')}


def verify(doc, cache, fetch):
    if doc['catalogue_status'] == 'restricted':
        return
    path = cache / doc['file_name']
    if not path.exists() and fetch:
        download(doc['url'], path)
    if not path.exists():
        doc['status'] = 'missing_from_cache'
        return
    signature = b'%PDF-' if path.suffix.lower() == '.pdf' else b'PK\x03\x04'
    with path.open('rb') as source:
        if source.read(len(signature)) != signature:
            doc['status'] = 'unexpected_file_format'
            return
    doc.update(status='verified_public', sha256=sha(path), bytes=path.stat().st_size)


def discover(cache, fetch=False):
    cache.mkdir(parents=True, exist_ok=True)
    index = cache / 'al17-politics.json'
    if fetch and not index.exists():
        download(QUERY, index)
    records = json.loads(index.read_text())['searchResults']['algoliaRecords']
    docs, papers, special, archives, ignored_as = [], {}, {}, [], set()
    for item in records:
        name = item['url'].rsplit('/', 1)[-1]
        match = FILE.fullmatch(name)
        if name in (SPEC_NAME, SAMPLE_NAME):
            special[name] = resource(item)
            docs.append(special[name])
        elif name.startswith('modified-papers-9pl0-') or 'gce-a-level-politics-specimens-issue-2-paper-' in name:
            archives.append(resource(item))
            docs.append(archives[-1])
        elif match:
            component, ext, _ = match.groups()
            series = next(c.split('/', 1)[1] for c in item['category'] if c.startswith('Pearson-UK:Exam-Series/'))
            month, year = series.split('-')
            component = component.upper()
            key = f'EDX_9PL0_{year}_{month.upper()}_{component}'
            paper = papers.setdefault(key, {'paper_id': key, 'year': int(year), 'series': month,
                                             'component': component, 'documents': {}})
            doc = resource(item)
            kind = KINDS[ext.lower()]
            # Pearson lists two revisions of one 2024 report at different URLs.
            # Standard catalogue filename and board title take precedence.
            existing = paper['documents'].get(kind)
            if existing:
                if key != 'EDX_9PL0_2024_JUNE_01' or kind != 'examiner_report':
                    raise ValueError(f'Duplicate {key} {kind}')
                standard, duplicate = sorted([doc, existing], key=lambda d: not d['catalogue_title'].startswith('Examiner report'))
                paper['duplicate_report_catalogue_entry'] = duplicate
                if duplicate is doc:
                    continue
            paper['documents'][kind] = doc
            docs.append(doc)
        elif re.match(r'8pl0[-_](?:01|02)[-_]que', name, re.I):
            ignored_as.add(name)
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda doc: verify(doc, cache, fetch), docs))
    sample = special[SAMPLE_NAME]
    for component, pages in SAMPLE_PAGES.items():
        key = f'EDX_9PL0_SAMPLE_{component}'
        papers[key] = {'paper_id': key, 'year': None, 'series': 'Sample', 'component': component,
                       'documents': {k: {**sample, 'pdf_pages': span} for k, span in pages.items()}}
    return {'catalogue_url': COURSE, 'query_url': QUERY, 'catalogue_snapshot_sha256': sha(index),
            'specification': special[SPEC_NAME], 'other_catalogued_sources': sorted(archives, key=lambda d: d['url']),
            'as_question_papers_catalogued_outside_scope': len(ignored_as),
            'papers': list(sorted(papers.values(), key=lambda p: p['paper_id']))}
