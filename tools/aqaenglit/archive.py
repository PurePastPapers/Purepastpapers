#!/usr/bin/env python3
"""Cache legacy AQA PDFs from the existing project's PMT public archive source.

Archives are consulted only for 2017–19 lived June papers and otherwise missing
November 2020/21 reports. They never replace an available AQA catalogue edition.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

import fitz

from build import COMPONENTS, write

HOST = 'https://pmt.physicsandmathstutor.com/download/English-Literature/A-level/Past-Papers/'
KINDS = {'QP': 'question_paper', 'MS': 'mark_scheme', 'ER': 'examiner_report', 'IN': 'insert'}


def addresses(code, component, year, kind):
    route = 'A' if code == '7712' else 'B'
    title = f'June {year} {kind}'
    root = HOST + f'AQA-{route}/Paper-{component}/'
    names = [f'{kind}/{title}', f'{title} - Paper {component} AQA ({route}) English Literature A-level',
             title]
    season = 'jun' if year <= 2019 else 'nov'
    codes = '7711-7712' if code == '7712' else '7716-7717'
    secondary = f'https://pastpapers.co/aqa/a-level/english-literature-{route.lower()}-{codes}/'
    kinds = {'QP': ('qp',), 'MS': ('w-ms', 'ms'), 'ER': ('wre',), 'IN': ('ins',)}[kind]
    for document in kinds:
        yield secondary + f'aqa-{code}{component.lower()}-{document}-{season}{year % 100}.pdf'
    for name in names:
        for suffix in ('.pdf', '.PDF'):
            yield root + quote(name, safe='/') + suffix


def validate(raw, code, component, year, kind):
    if not raw.startswith(b'%PDF-'):
        return False
    with fitz.open(stream=raw, filetype='pdf') as document:
        first = document[0].get_text()
        if not re.search(rf'{code}\s*/\s*{component}\b', first, re.I) and not (
                re.search(rf'\b{code}\b', first) and re.search(rf'PAPER\s+{component}\b', first, re.I)):
            return False
        month = r'jun(?:e)?' if year <= 2019 else r'nov(?:ember)?|autumn'
        if not re.search(rf'(?:{month})\s*(?:20)?{year % 100}(?!\d)', first, re.I):
            return False
        if kind in {'MS', 'ER'}:
            return bool(re.search('mark scheme' if kind == 'MS' else 'report on the exam|examiner.?s report', first, re.I))
        if kind == 'IN':
            return bool(re.search('insert', first, re.I))
        return bool(re.search('marks|time allowed', first, re.I))


def run_one(item):
    source, code, component, year, kind = item
    season = 'JUN' if year <= 2019 else 'NOV'
    filename = f'AQA-{code}{component}-{kind}-{season}{year % 100}.PDF'
    path = source / filename
    sidecar = path.with_suffix('.url')
    if path.is_file() and sidecar.is_file():
        raw, url = path.read_bytes(), sidecar.read_text().strip()
    else:
        for url in addresses(code, component, year, kind):
            response = subprocess.run(['curl', '-fsSL', '--max-time', '18', url], capture_output=True)
            raw = response.stdout
            if response.returncode == 0 and validate(raw, code, component, year, kind):
                path.write_bytes(raw)
                sidecar.write_text(url + '\n')
                break
        else:
            return {'file_name': filename, 'kind': KINDS[kind], 'status': 'unverified'}
    if not validate(raw, code, component, year, kind):
        raise ValueError(f'Archived source does not match {filename}')
    return {'file_name': filename, 'publisher_sha1': sha1(raw).hexdigest(), 'url': url, 'bytes': len(raw),
            'title': f'Archived AQA {code}/{component} {season} {year} {KINDS[kind]}', 'kind': KINDS[kind],
            'source_host': 'public_archive'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    args = parser.parse_args()
    for code, components in COMPONENTS.items():
        source = args.sources / code
        include = [(source, code, component, year, kind)
                   for component in components for year in (2017, 2018, 2019, 2020, 2021)
                   for kind in (('QP', 'MS', 'ER', 'IN') if code == '7712' and component.startswith('2')
                                else ('QP', 'MS', 'ER')) if year <= 2019 or kind == 'ER']
        with ThreadPoolExecutor(max_workers=7) as pool:
            records = list(pool.map(run_one, include))
        verified = [r for r in records if 'publisher_sha1' in r]
        write(source / 'archive-manifest.json', {'records': verified, 'unverified': [r for r in records if r not in verified]})
        print(code, len(verified), '/', len(records), 'archived resources verified', flush=True)


if __name__ == '__main__':
    main()
