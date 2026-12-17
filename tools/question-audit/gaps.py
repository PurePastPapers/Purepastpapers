"""Find gaps between captured pages, including diagrams with no text layer.

Run after caching the SHA-named publisher PDFs. Report only. Omissions can
also mean a blank sheet, a choice, a separate insert or a withheld extract.
No page is imported purely on the strength of these measurements.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import sqlite3
from PIL import Image

import fitz

from geometry import identify, page_index, protected, published, regions

RULE = 'interior-1'


def measure(page):
    rect = page.rect
    body = fitz.Rect(rect.width * .13, rect.height * .16, rect.width * .88, rect.height * .85)
    content = page.get_text('words', clip=body)
    pixels = page.get_pixmap(clip=body, colorspace=fitz.csGRAY, alpha=False)
    ink = sum(Image.frombytes('L', (pixels.width, pixels.height), pixels.samples).histogram()[:143]) / (pixels.width * pixels.height)
    return len(content), round(ink, 5)


def scan(output, pdfs):
    output.mkdir(parents=True, exist_ok=True)
    cache = sqlite3.connect(output / 'page-measurements.db')
    cache.execute('create table if not exists pages(sha text, page int, rule text, words int, ink real, '
                  'primary key(sha,page,rule))')
    available = {p.stem for p in pdfs.glob('*.pdf')}
    count = Counter()
    with (output / 'interior-pages.jsonl').open('w') as dest:
        for paper, questions in published():
            for role in ('qp', 'ms'):
                documents = defaultdict(lambda: defaultdict(list))
                for q in questions:
                    digest, offset, state = identify(q, paper, role, available, {})
                    if state not in ('pinned', 'original'):
                        continue
                    provenance = q.get('provenance') or {}
                    areas = regions(provenance, role)
                    if role == 'qp':
                        areas = areas + regions(provenance, 'context')
                    for area in areas:
                        index = page_index(area, offset) + 1
                        documents[digest][index].append(q['question_id'])
                for digest, owners in documents.items():
                    count[role + '-documents'] += 1
                    source = None
                    covered = sorted(owners)
                    for start, end in zip(covered, covered[1:]):
                        for number in range(start+1, end):
                            key = digest, number, RULE
                            data = cache.execute('select words,ink from pages where sha=? and page=? and rule=?', key).fetchone()
                            if data is None:
                                if source is None:
                                    path = pdfs / (digest + '.pdf')
                                    if sha256(path.read_bytes()).hexdigest() != digest:
                                        raise ValueError('Unverified PDF ' + digest)
                                    source = fitz.open(path)
                                if not 1 <= number <= len(source):
                                    count[role + '-out-of-range'] += 1
                                    continue
                                data = measure(source[number-1])
                                cache.execute('insert into pages values(?,?,?,?,?)', (*key, *data))
                            words, ink = data
                            flag = 'graphic' if words <= 4 and ink >= .003 else 'text' if words >= 12 else 'sparse'
                            count[role + '-' + flag] += 1
                            print(json.dumps([role, digest, number, owners[start][-1], owners[end][0],
                                              flag, words, ink], separators=(',', ':')), file=dest)
                    if source is not None:
                        source.close()
                        cache.commit()
    cache.close()
    print(json.dumps(count, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=protected)
    parser.add_argument('pdfs', type=protected)
    args = parser.parse_args()
    scan(args.output, args.pdfs)
