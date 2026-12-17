"""Find possible clipped characters even when PDF text positions are unreliable.

Run after images.py using its database. Two scores count short dark runs or
changes in them in the first/last few rows, discounting through-lines and
vertical page edges. A positive score is a review cue, never a crop recipe.
"""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sqlite3

import numpy as np
from PIL import Image

RULE = 'edge-ink-1'


def score(strip):
    # A box/table may continue right to an edge. Its straight sides do not
    # give us evidence of a clipped label there.
    strip = strip[:, 3:-3]
    occupied = strip[0] & ~strip.all(axis=0)
    start, end = np.where(np.diff(np.r_[False, occupied, False]))[0].reshape(-1, 2).T
    short = (end - start) <= 13
    count = int(short.sum())
    if count == 0:
        return [0, 0, 0, 0]
    first, last = start[short][0], end[short][-1]
    return [count, int((end - start)[short].sum()), int(first) + 3, int(last) + 3]


def inspect(job):
    filename, items = job
    catalogue = json.loads(Path(filename).read_bytes())['assets']
    result = []
    for key, digest, top, bottom in items:
        raw = base64.b64decode(catalogue[key]['base64'], validate=True)
        if sha256(raw).hexdigest() != digest:
            raise ValueError('Run images.py again for ' + filename)
        with Image.open(BytesIO(raw)) as image:
            w, h = image.size
            depth = min(h, max(7, min(20, round(w / 80))))
            def boundary(bottom):
                box = (0, h - depth, w, h) if bottom else (0, 0, w, depth)
                strip = np.asarray(image.crop(box).convert('L')) < 175
                return score(strip[::-1] if bottom else strip)
            empty = [0, 0, 0, 0]
            result.append((RULE, digest, json.dumps([
                boundary(False) if top else empty, boundary(True) if bottom else empty
            ])))
    return result


def run(db, workers):
    conn = sqlite3.connect(db)
    conn.execute('CREATE TABLE IF NOT EXISTS edges(rule TEXT, sha TEXT, result TEXT, PRIMARY KEY(rule,sha))')
    seen = {x for x, in conn.execute('SELECT sha FROM edges WHERE rule=?', (RULE,))}
    jobs = {}
    for filename, key, digest, top, bottom in conn.execute("""
        SELECT a.path,a.key,a.sha,json_extract(m.result,'$.edges[1]'),json_extract(m.result,'$.edges[3]')
        FROM assets a JOIN metrics m ON m.sha=a.sha AND m.rule='pixels-1'
        WHERE a.error IS NULL AND a.ids!='[]' ORDER BY a.path, a.key
    """):
        if digest not in seen and (top >= 2 or bottom >= 2):
            jobs.setdefault(filename, []).append((key, digest, top >= 2, bottom >= 2))
            seen.add(digest)
    with ProcessPoolExecutor(workers) as pool:
        for index, records in enumerate(pool.map(inspect, jobs.items()), 1):
            with conn:
                conn.executemany('INSERT OR REPLACE INTO edges VALUES(?,?,?)', records)
            if index % 500 == 0:
                print(index, len(jobs), flush=True)
    print(dict(rule=RULE, updated=len(jobs), cached=len(seen)))
    conn.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    run(args.db, args.workers)
