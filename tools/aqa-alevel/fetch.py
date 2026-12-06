#!/usr/bin/env python3
"""Download AQA question papers, mark schemes and inserts for CODEs into DIR/<code>/, checked against AQA's sha1.

  python3 tools/aqa-alevel/fetch.py --out DIR CODE ...
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import urllib.request
from pathlib import Path

INDEX = Path(__file__).resolve().parents[2] / 'docs/audits/gcse-board-expansion/aqa-written-resources.json'


def get(job):
    path, url, sha1 = job
    if path.exists() and hashlib.sha1(path.read_bytes()).hexdigest() == sha1:
        return None
    error = None
    for _ in range(3):
        try:
            body = urllib.request.urlopen(url, timeout=60).read()
        except OSError as exc:
            error = str(exc)
            continue
        if hashlib.sha1(body).hexdigest() != sha1:
            return f'sha1 mismatch {path.name}'
        path.write_bytes(body)
        return None
    return f'{error} {path.name}'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('codes', nargs='+')
    a = ap.parse_args()
    quals = json.loads(INDEX.read_text())['qualifications']
    jobs = []
    for code in a.codes:
        (a.out / code).mkdir(parents=True, exist_ok=True)
        jobs += [(a.out / code / r['filename'], r['url'], r['sha1']) for r in quals[code]['resources']
                 if r['kind'] in ('question_paper', 'mark_scheme', 'insert')]
    with cf.ThreadPoolExecutor(12) as pool:
        for problem in pool.map(get, jobs):
            if problem:
                print(problem)
    print(len(jobs), 'files checked')


if __name__ == '__main__':
    main()
