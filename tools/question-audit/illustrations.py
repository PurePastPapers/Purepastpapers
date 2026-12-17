"""Compare embedded printed figures with the union of displayed regions.

Advisory only. A rectangle can be a decorative image or the invisible padding
around a figure. A matched rectangle says nothing about vector drawings.
Run with a private output directory and the SHA-named publisher PDF directory.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import sqlite3

import fitz

from geometry import identify, page_index, protected, published, regions

RULE = 'figures-1'


def measure(page):
    # get_image_info uses unrotated PDF coordinates. Compare only like units.
    if page.rotation:
        return None
    w, h = page.rect.width, page.rect.height
    figures = []
    for image in page.get_image_info():
        rect = fitz.Rect(image['bbox']) & page.rect
        if (rect.width < w * .078 or rect.height < h * .053 or rect.y1 < .095 * h
                or rect.y0 > .93 * h or rect.get_area() > .79 * w * h):
            continue
        figures.append([rect.x0 / w, rect.y0 / h, rect.x1 / w, rect.y1 / h])
    return w, h, figures


def covered(figure, boxes):
    """Occupied fraction. Avoid counting overlaps in shared stems twice."""
    patches = [fitz.Rect(figure) & box for box in boxes]
    edges = sorted({x for patch in patches if not patch.is_empty for x in (patch.x0, patch.x1)})
    area = 0
    for x, right in zip(edges, edges[1:]):
        last = 0
        for start, end in sorted((r.y0, r.y1) for r in patches if r.x0 <= x and r.x1 >= right):
            area += (right - x) * max(0, end - max(last, start))
            last = max(last, end)
    return area / fitz.Rect(figure).get_area()


def scan(output, pdfs):
    output.mkdir(parents=True, exist_ok=True)
    cache = sqlite3.connect(output / 'figure-evidence.db')
    cache.execute('create table if not exists pages(sha text, page int, rule text, evidence text, '
                  'primary key(sha,page,rule))')
    available = {p.stem for p in pdfs.glob('*.pdf')}
    counts = Counter()
    with (output / 'figures.jsonl').open('w') as log:
        for paper, questions in published():
            for role in ('qp', 'ms'):
                docs = defaultdict(lambda: defaultdict(list))
                for q in questions:
                    digest, offset, state = identify(q, paper, role, available, {})
                    if state not in ('pinned', 'original'):
                        counts[role + '-unbound'] += 1
                        continue
                    prov = q.get('provenance') or {}
                    areas = regions(prov, role)
                    if role == 'qp':
                        areas = areas + regions(prov, 'context') + (prov.get('between_parts_regions') or [])
                    for z in areas:
                        box = z.get('bbox') or z.get('rect') or z.get('bbox_points')
                        if box:
                            docs[digest][page_index(z, offset) + 1].append((q['question_id'], box))
                for digest, pages in docs.items():
                    source = None
                    counts[role + '-documents'] += 1
                    for number, areas in sorted(pages.items()):
                        key = digest, number, RULE
                        hit = cache.execute('select evidence from pages where sha=? and page=? and rule=?', key).fetchone()
                        if hit:
                            data = json.loads(hit[0])
                        else:
                            if source is None:
                                path = pdfs / (digest + '.pdf')
                                if sha256(path.read_bytes()).hexdigest() != digest:
                                    raise ValueError('Source mismatch ' + digest)
                                source = fitz.open(path)
                            if not 1 <= number <= len(source):
                                counts[role + '-out-of-range'] += 1
                                continue
                            data = measure(source[number-1])
                            cache.execute('insert into pages values(?,?,?,?)', (*key, json.dumps(data)))
                        if data is None:
                            counts[role + '-rotation'] += 1
                            continue
                        counts[role + '-pages'] += 1
                        w, h, figures = data
                        if not figures:
                            continue
                        boxes = []
                        for uid, box in areas:
                            if max(box) > 2:
                                box = [n / size for n, size in zip(box, (w, h, w, h))]
                            boxes.append(fitz.Rect(box))
                        for fig in figures:
                            counts[role + '-figures'] += 1
                            ratio = covered(fig, boxes)
                            if ratio >= .92:
                                continue
                            counts[role + '-check'] += 1
                            log.write(json.dumps(dict(pid=paper['paper_id'], role=role, sha=digest,
                                                      page=number, bbox=fig, fraction=round(ratio, 5),
                                                      ids=list(dict.fromkeys(k for k, _ in areas)))) + '\n')
                    if source is not None:
                        source.close()
            cache.commit()
            log.flush()
    cache.close()
    print(json.dumps(counts, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=protected)
    parser.add_argument('pdfs', type=protected)
    args = parser.parse_args()
    scan(args.output, args.pdfs)
