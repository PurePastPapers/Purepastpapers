#!/usr/bin/env python3
"""Snapshot Pearson's public past-paper listing for BTEC Nationals (2016) externally examined units.

Usage: inventory.py [--refresh] [--download DIR]
Pairs each question paper with its mark scheme by unit and series and writes
docs/audits/btec-nationals/inventory.json. Source: the public Pearson past-papers search
endpoint (the same one the public page calls), filtered by specification code.
Welsh-medium, modified and braille papers are left out. With --download the PDFs are
cached in DIR by file name.
"""
import argparse
import json
import re
import subprocess
import urllib.parse
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / 'docs/audits/btec-nationals/inventory.json'
HOST = 'https://qualifications.pearson.com'
SEARCH = HOST + '/services/pearson/algolia/GET.servlet?'
# spec code -> examined written units: unit -> (title, papers); papers split Unit 1/5 of Applied Science.
QUALS = {
    'nat16-appsci': {'1': 'Principles and Applications of Science I', '3': 'Science Investigation Skills',
                     '5': 'Principles and Applications of Science II', '7': 'Contemporary Issues in Science'},
    'nat16-business': {'3': 'Personal and Business Finance'},
    'nat16-sport': {'1': 'Anatomy and Physiology'},
    'nat16-it': {'1': 'Information Technology Systems'},
}
SUBPAPER = {'b': 'B', 'c': 'C', 'p': 'P', 'a': '*'}
MONTHS = r'(January|February|May|June|November|December)'


def fetch(spec):
    url = SEARCH + urllib.parse.urlencode([('fq', f'category:"Pearson-UK:Specification-Code/{spec}"')])
    out = subprocess.run(['curl', '-sS', '--fail', '-m', '120', url], capture_output=True, text=True, check=True).stdout
    return json.loads(out)['searchResults']['algoliaRecords']


def classify(rec, units):
    title, name = rec['title'].strip(), rec['url'].rsplit('/', 1)[-1].lower()
    if re.search(r'welsh|modified|braille|large', title + ' ' + name, re.I) or not name.endswith('.pdf'):
        return None
    if re.match(r'question paper', title, re.I):
        kind = 'qp'
    elif re.match(r'mark scheme', title, re.I):
        kind = 'ms'
    else:
        return None
    m = re.search(r'unit\s*(\d+)', title, re.I)
    if not m or m.group(1) not in units:
        return None
    unit = m.group(1)
    s = re.search(MONTHS + r'\s*(20\d\d)', title, re.I)
    series = f'{s.group(2)}_{s.group(1).upper()}' if s else ('SAMPLE' if re.search(r'sample|all series', title, re.I) else None)
    if not series:
        return None
    sub = ''
    if unit in ('1', '5') and 'appsci' in rec.get('_spec', ''):
        b = (re.search(r'\b(biology|chemistry|physics)\b', title + ' ' + name, re.I)
             or re.search(r'3162[37]h-?1?([bcp])\b|3162[37]h1([bcp])|-1([bcp])-', name))
        if not b:
            if kind == 'qp':
                return None
            b = re.search(r'(.)', 'all')  # one mark scheme covers every subject paper
        sub = SUBPAPER[next(g for g in b.groups() if g)[0].lower()]
    return {'unit': unit, 'sub': sub, 'series': series, 'kind': kind, 'title': title,
            'url': HOST + urllib.parse.quote(urllib.parse.unquote(rec['url'])), 'file': name}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--download')
    a = ap.parse_args()
    papers = {}
    for spec, units in QUALS.items():
        groups = defaultdict(lambda: {'qp': [], 'ms': []})
        for rec in fetch(spec):
            rec['_spec'] = spec
            c = classify(rec, units)
            if c:
                groups[(c['unit'], c['sub'], c['series'])][c['kind']].append(c)
        for (unit, sub, series), g in list(groups.items()):
            if sub == '*':
                for k, other in groups.items():
                    if k[0] == unit and k[2] == series and k[1] not in ('*',):
                        other['ms'] += g['ms']
                del groups[(unit, sub, series)]
        rows = []
        for (unit, sub, series), g in sorted(groups.items()):
            qp = sorted({x['url']: x for x in g['qp']}.values(), key=lambda x: x['file'])
            ms = sorted({x['url']: x for x in g['ms']}.values(), key=lambda x: x['file'])
            rows.append({'unit': unit, 'unit_title': units[unit], 'sub': sub, 'series': series,
                         'question_papers': [x['url'] for x in qp], 'mark_schemes': [x['url'] for x in ms]})
        papers[spec] = rows
        print(spec, len(rows), 'unit series')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'source': HOST + '/en/support/support-topics/exams/past-papers.html', 'papers': papers},
                              indent=1) + '\n')
    if a.download:
        d = Path(a.download); d.mkdir(parents=True, exist_ok=True)
        urls = {u for rows in papers.values() for r in rows for u in r['question_papers'] + r['mark_schemes']}
        todo = [u for u in urls if not (d / u.rsplit('/', 1)[-1]).exists()]
        if todo:
            subprocess.run(['xargs', '-P8', '-n1', 'sh', '-c', f'cd {d} && curl -sS --fail -m 120 -O "$0"'],
                           input='\n'.join(todo), text=True)
        print(len(urls), 'files cached in', d)


if __name__ == '__main__':
    main()
