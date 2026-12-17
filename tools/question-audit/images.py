"""Decode each distinct catalogue image once. Keep private resumable evidence outside the site.

Usage from repository root: python3 tools/question-audit/images.py ASSET-REFS.jsonl RUN.sqlite
Input is the path + key / scored IDs inventory. Also check non-selectable and surplus assets.
Requires Pillow with WebP support. A near-edge pixel is a review lead, never a clipping verdict.
"""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import sqlite3

from PIL import Image


RULE = 'pixels-1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def measure(raw):
    """Force a complete decode. Count dark edge pixels separately from black page borders."""
    with Image.open(io.BytesIO(raw)) as image:
        image.load()
        gray = image.convert('L')
        if 'A' in image.getbands():
            gray.paste(255, mask=image.getchannel('A').point(lambda a: 255-a))
        w, h = gray.size
        ink = gray.point([255 if tone < 175 else 0 for tone in range(256)])
        box = ink.getbbox()
        bounds = [box[0], box[1], w-box[2], h-box[3]] if box else None
        strips = [(0, 0, 1, h), (0, 0, w, 1), (w-1, 0, w, h), (0, h-1, w, h)]
        return dict(format=image.format, width=w, height=h, tones=gray.getextrema(),
                    ink=ink.histogram()[255], margins=bounds,
                    edges=[ink.crop(strip).histogram()[255] for strip in strips])


def inspect(job):
    path, refs, stamp, known = job
    src = Path(path).read_bytes()
    content = json.loads(src)
    assets = content['assets']
    if stamp == digest(src):
        return path, None
    rows, new = [], {}
    for key in sorted(set(assets) | set(refs)):
        ids, sha, error = refs.get(key, []), None, None
        try:
            entry = assets[key]
            raw = base64.b64decode(entry['base64'], validate=True)
            sha = digest(raw)
            if sha != entry['sha256']:
                error = 'checksum'
            if sha not in known and sha not in new:
                new[sha] = json.dumps(measure(raw), separators=(',', ':'))
        except (ValueError, OSError, KeyError, Image.DecompressionBombError) as exc:
            error = f'{type(exc).__name__} {exc}'
        rows.append((path, key, sha, json.dumps(ids, separators=(',', ':')), error))
    return path, (digest(src), content.get('paper_id'), rows, new)


def run(refs_path, out, workers):
    refs = {}
    for line in refs_path.open(encoding='utf8'):
        name, keys = json.loads(line)
        if name in refs:
            raise ValueError('Reused path ' + name)
        refs[name] = keys
    paths = sorted(set(refs) | {str(file) for file in Path('data').glob('*-assets/*.json')})
    conn = sqlite3.connect(out)
    conn.executescript("""
      PRAGMA journal_mode = WAL;
      CREATE TABLE IF NOT EXISTS processed(path TEXT PRIMARY KEY, hash TEXT, paper TEXT, refs TEXT, rule TEXT);
      CREATE TABLE IF NOT EXISTS assets(path TEXT, key TEXT, sha TEXT, ids TEXT, error TEXT, PRIMARY KEY(path,key));
      CREATE TABLE IF NOT EXISTS metrics(rule TEXT, sha TEXT, result TEXT, PRIMARY KEY(rule,sha));
    """)
    done = {p: (h, r) for p, h, r in conn.execute("SELECT path,hash,refs FROM processed WHERE rule=?", (RULE,))}
    known = {k for k, in conn.execute("SELECT sha FROM metrics WHERE rule=?", (RULE,))}
    with conn:
        for path, in list(conn.execute("SELECT path FROM processed")):
            if path not in paths:
                conn.execute("DELETE FROM assets WHERE path=?", (path,))
                conn.execute("DELETE FROM processed WHERE path=?", (path,))

    def job(path):
        keys = refs.get(path, {})
        ref = digest(json.dumps(keys, sort_keys=True).encode())
        previous, prior_ref = done.get(path, ('', ''))
        # Send only hashes likely to recur, keeping the work queue bounded.
        seen = set()
        if prior_ref != ref or not previous:
            entries = json.loads(Path(path).read_bytes())['assets']
            seen = {v.get('sha256') for v in entries.values()} & known
        else:
            seen = {s for s, in conn.execute("SELECT sha FROM assets WHERE path=?", (path,))} & known
        return (path, keys, previous if ref == prior_ref else '', seen), ref

    updated = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for start in range(0, len(paths), workers*3):
            jobs = [job(p) for p in paths[start:start + workers*3]]
            for (path, result), (_, ref) in zip(pool.map(inspect, [j for j, _ in jobs]), jobs):
                if result is None:
                    continue
                stamp, paper, rows, new = result
                with conn:
                    conn.execute("DELETE FROM assets WHERE path=?", (path,))
                    conn.executemany("INSERT INTO assets VALUES (?,?,?,?,?)", rows)
                    conn.executemany("INSERT OR IGNORE INTO metrics VALUES (?,?,?)",
                                     ((RULE, k, v) for k, v in new.items()))
                    conn.execute("INSERT OR REPLACE INTO processed VALUES (?,?,?,?,?)", (path, stamp, paper, ref, RULE))
                known.update(new)
                updated += 1
                if updated % 200 == 0:
                    print(updated, path, len(known), flush=True)
    n, distinct, linked, errors = conn.execute("""
      SELECT COUNT(*),COUNT(DISTINCT sha),SUM(ids != '[]'),COUNT(error) FROM assets
    """).fetchone()
    print(dict(rule=RULE, catalogues=len(paths), updated=updated, entries=n,
               distinct=distinct, eligibleReferences=linked, errors=errors))
    conn.close()
    return bool(errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('refs', type=Path)
    parser.add_argument('db', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    raise SystemExit(int(run(args.refs, args.db, args.workers)))
