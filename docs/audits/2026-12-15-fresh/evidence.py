"""Fingerprint public source documents and local UI captures. No review credit."""
from pathlib import Path
from collections import defaultdict
import argparse
import csv
import hashlib
import json
from ledger import DOC, sample, data, assignments
from draw import file_hash, save_json, PIN


def catalogue():
    result = defaultdict(dict)
    for name, inventory in [('biology','9bn0'),('maths','9ma0'),('history','9hi0-route-h'),('geography','7037'),
                            ('maths','9ma0-samples'),('biology','samples'),
                            ('maths','8ma0'),('maths','8ma0-samples'),('biology','8bn0')]:
        path = Path('data/imports') / name / 'inventory' / (inventory + '-inventory.json')
        for paper in json.loads(path.read_bytes())['papers']:
            for kind, doc in paper['documents'].items():
                if isinstance(doc,dict) and doc.get('availability') == 'verified_public_pdf':
                    result[paper['paper_id']][kind] = dict(
                        url=doc.get('download_url') or doc['url'], sha256=doc.get('original_source_sha256') or doc['sha256'],
                        locator=str(path), **{field:doc[field] for field in
                        ('source_zip_entry','source_zip_sha256','source_pages_inclusive') if doc.get(field)})
    return result


def verify(work):
    manifest = sample()
    roles, _ = assignments(manifest)
    assigned = {key for key, row in roles.items() if 'A' in row or 'B' in row}
    benchmarks = {key for key,row in manifest.items() if row['qualification'] in ('9MA0','9BN0','7037','9HI0')}
    as_papers = {key for key,row in manifest.items() if row['qualification'] in ('8MA0','8BN0')}
    ids = sorted(assigned | benchmarks | as_papers)
    papers = {manifest[key]['paper_id'] for key in ids}
    sources = catalogue()
    packed = {}
    for p in csv.DictReader((DOC/'automation/papers.csv').open()):
        if p['paper_id'] in papers:
            path = Path('data/packs') / p['pack']
            assert file_hash(path) == p['pack_sha256']
            packed[p['paper_id']] = path
    docs, captures = {}, {}
    for pid in sorted(papers):
        path = packed[pid]
        paper = next(x for x in json.loads(path.read_bytes())['papers'] if x['paper_id']==pid)
        refs = sources.get(pid, {})
        if paper.get('insert_pdf_url'):
            refs['insert'] = dict(url=paper['insert_pdf_url'], locator=str(path))
        for kind, doc in sorted(refs.items()):
            source = work/'sources'/f'{pid}-{kind}.pdf'
            if not source.exists():
                continue
            raw = source.read_bytes()
            assert b'%PDF-' in raw[:1024]
            if doc.get('sha256'):
                assert doc['sha256'] == file_hash(source)
            else:
                assert hashlib.sha1(raw).hexdigest() in doc['url']
            docs.setdefault(pid, {})[kind] = dict(**doc, bytes=len(raw))
            docs[pid][kind]['sha256'] = file_hash(source)
    for key in ids:
        for target in ('screens', 'tablet'):
            folder = work/'fresh'/target/key
            if not (folder/'observed.json').exists():
                continue
            report = json.loads((folder/'observed.json').read_bytes())
            assert report['id'] == key and report['subject'] == manifest[key]['subject_id']
            assert packed[manifest[key]['paper_id']] == Path('data/packs')/report['file']
            steps = report['steps']
            hashes = {s['name']:file_hash(folder/(s['name']+'.png')) for s in steps}
            required = {'individual','scheme','builder','test','marking','review'}
            missing = sorted(required.difference(hashes))
            related = {}
            if report.get('group'):
                assert report['group']==manifest[key]['card_id'] and key in report['members']
                related = dict(group=report['group'], members=report['members'])
            captures.setdefault(key, {})[str(report['width'])] = dict(**related,
                pngSha256=hashes, missing=missing, failure=bool(report.get('failure')),
                errors=len(report['errors']), overflow=[s['name'] for s in steps if s['overflow']],
                unloaded=[s['name'] for s in steps if any(not x[2] or not x[3] for x in s['images'])])
    out = dict(baseline=PIN, description='Fingerprints only. Browser uses a single eligible card with all dependent members in the local pack. No review credit or decision.', sources=docs, captures=captures)
    path = DOC/'evidence.json'
    if path.exists():
        old = data('evidence.json')
        for group in ('sources','captures'):
            for key, entries in old[group].items():
                for name, entry in entries.items():
                    if out[group].setdefault(key,{}).setdefault(name,entry) != entry:
                        raise ValueError(f'Changed evidence for {key} {name}')
    save_json(path.with_suffix('.tmp'),out)
    path.with_suffix('.tmp').replace(path)
    print(len(assigned), 'assigned IDs,', len(ids), 'prepared or assigned IDs,', sum(map(len,docs.values())), 'source PDFs,',
          sum(map(len,captures.values())), 'rendered flows')
    for key, widths in captures.items():
        for width, status in widths.items():
            issues = {k:v for k,v in status.items() if k not in ('pngSha256','group','members') and v}
            if issues:
                print(key,width,issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    if not __debug__:
        parser.error('Python assertions must be enabled')
    verify(parser.parse_args().work)
