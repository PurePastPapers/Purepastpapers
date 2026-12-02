#!/usr/bin/env python3
"""Recover source PDFs and companion resources from the board review inventories.

Run as `python -m tools.boards.sources --output ../sources` from the checkout.
The working bytes stay in the output directory. Existing files are reused only
when their inventoried digests still match.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .common.cache import fetch_bytes
from .common.packs import ROOT, write_json
from .preview import CANDIDATES


def read(path):
    return json.loads(path.read_text())


def verified(raw, record):
    return (len(raw) == record.get('bytes', len(raw))
            and ('publisher_sha1' not in record or sha1(raw).hexdigest() == record['publisher_sha1'])
            and ('sha256' not in record or sha256(raw).hexdigest() == record['sha256']))


def recover(job):
    path, record = job
    url = record['url']
    if urlsplit(url).scheme != 'https':
        raise ValueError(f'{path.name}: source URL must use HTTPS')
    if path.is_file() and (record.get('sha256') or record.get('publisher_sha1')):
        if verified(path.read_bytes(), record):
            return
    raw = fetch_bytes(url)
    if not verified(raw, record) or (path.suffix.lower() == '.pdf' and not raw.startswith(b'%PDF-')):
        raise ValueError(f'{path.name}: publisher source bytes differ from the inventory')
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.part')
    temp.write_bytes(raw)
    temp.replace(path)


def plan(slug, output):
    folder = ROOT / 'data/imports' / slug
    config_path = ROOT / 'tools' / slug / 'config.json'
    config = read(config_path) if config_path.is_file() else {}
    if slug.startswith('aqa'):
        inventory = read(folder / 'assessment-sources.json')
        code = inventory['spec_code']
        target = output / code
        resources = list(inventory['resources'].values())
        names = Counter(item['file_name'] for item in resources)
        manifest = {'spec_code': code, 'pages': inventory['assessment_urls'], 'records': resources}
        write_json(target / 'manifest.json', manifest)
        for record in resources:
            directory = target / record['publisher_sha1'] if names[record['file_name']] > 1 else target
            yield directory, record
        archive = folder / 'archive-sources.json'
        if archive.is_file():
            for paper in read(archive)['papers']:
                for record in paper['documents'].values():
                    yield target / 'archive', record
        spec = config.get('specification_pdf')
        spec_name = f'{code}-spec.pdf'
    else:
        inventory = read(folder / 'inventory.json')
        code = inventory['qualification']
        for paper in inventory['papers']:
            for record in [*paper['documents'].values(), paper.get('data_sheet')]:
                if record and record.get('sha256'):
                    yield output / slug, record
        spec = config.get('specification_url')
        spec_name = f'{code}.pdf'
    subject_id = read(folder / 'subject.json')['subject_id']
    specification = read(ROOT / 'data/specs' / f'{subject_id}.json')
    if slug == 'aqacs':
        spec = specification['source_url']
    if spec:
        source = {'file_name': spec_name, 'url': spec}
        if digest := specification.get('source_sha256') or specification.get('official_source', {}).get('sha256'):
            source['sha256'] = digest
        if digest := re.search(r'/([a-f0-9]{40})\.pdf$', spec):
            source['publisher_sha1'] = digest[1]
        yield output / 'specifications', source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--bank', action='append', choices=CANDIDATES)
    parser.add_argument('--workers', type=int, default=12)
    args = parser.parse_args()
    jobs = {}
    for slug in args.bank or CANDIDATES:
        for directory, record in plan(slug, args.output):
            name = record['file_name']
            if Path(name).name != name:
                raise ValueError(f'Invalid inventory filename: {name}')
            path = directory / name
            previous = jobs.get(path, record)
            if previous.get('sha256') != record.get('sha256'):
                raise ValueError(f'Conflicting sources for {path}')
            jobs[path] = record
    failures = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(recover, item) for item in jobs.items()]
        for future in futures:
            try:
                future.result()
            except (OSError, ValueError) as error:
                print(error)
                failures += 1
    print(f'{len(jobs)-failures} of {len(jobs)} source resources recovered.')
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
