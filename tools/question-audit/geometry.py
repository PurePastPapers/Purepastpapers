"""Join authored crop coordinates to pinned publisher text, in a private evidence directory.

Read-only offline pass. Coordinates measure a region of a page, not whether
every symbol has been rendered correctly. No unverified PDF supplies wording.
"""
import argparse
import hashlib
import json
import re
import sqlite3
import zlib
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import urldefrag


def blake(data):
    return hashlib.blake2b(data, digest_size=24).hexdigest()


def read(f):
    return json.loads(Path(f).read_bytes())


def compact(s):
    return ' '.join(re.sub(r'<[^>]*>', ' ', s or '').split())


def encoded(x):
    return json.dumps(x, separators=(',', ':'), ensure_ascii=False).encode()


def protected(path):
    path = Path(path).resolve()
    if path.is_relative_to(Path.cwd().resolve()):
        raise ValueError('Choose a private directory outside the published site')
    return path


def published():
    papers = {}
    for file in sorted(Path('data/papers').glob('*.json')):
        for p in read(file):
            if not p.get('is_sample'):
                papers[p['paper_id']] = p
    records = defaultdict(dict)
    for entry in read('data/packs/index.json')['packs']:
        if entry.get('enabled') is False:
            continue
        pack = read(Path('data/packs') / entry['file'])
        for p in pack.get('papers', []):
            pid = p['paper_id']
            papers[pid] = {**papers.get(pid, {}), **p}
        for q in pack.get('questions', []):
            records[q['paper_id']][q['question_id']] = q
    for pid, questions in records.items():
        active = {k: q for k, q in questions.items() if not q.get('historical_only') and not q.get('is_sample')}
        if not active:
            continue
        order = list(dict.fromkeys([*papers[pid].get('question_ids', []), *active]))
        yield papers[pid], [active[k] for k in order if k in active]


def regions(v, role):
    if role == 'qp':
        return v.get('source_regions') or v.get('question_regions') or []
    if role == 'ms':
        # Some importers keep the entire numbered question as well as the
        # marked part. The card displays the more specific evidence.
        return v.get('part_scheme_regions') or v.get('scheme_regions') or []
    # Named booklet regions may refer to a separate insert with the same page
    # number. A page number in an insert cannot identify a question-paper page.
    context = v.get('context_regions_refined', v.get('context_regions'))
    return context if isinstance(context, list) else []


def identify(q, paper, role, available, by_url):
    prov = q.get('provenance') or {}
    if role == 'qp':
        name, alt, link, other = 'question', 'question_paper_sha256', 'full_paper_pdf_url', 'source_paper_url'
    else:
        name, alt, link, other = 'scheme', 'mark_scheme_sha256', 'full_mark_scheme_pdf_url', 'source_mark_scheme_url'
    h = name + '_source_sha256'
    expected = prov.get(h) or prov.get(alt) or paper.get(h)
    original = prov.get('original_' + h)
    url = urldefrag(prov.get(name + '_source_url') or prov.get(other) or paper.get(link) or '')[0]
    has_offset = original and original != expected
    if expected in available:
        return expected, 0, 'pinned'
    if has_offset and original in available:
        return original, int(prov.get(name + '_page_offset', 0) or 0), 'original'
    status, actual = by_url.get(url, ('pending' if url else 'no-url', ''))
    if status == 'pdf':
        return actual, 0, 'changed' if expected else 'unpinned'
    return expected, 0, status


def page_index(region, offset):
    # The legacy 1BS0 extractor stored zero-based PyMuPDF page indices.
    return region.get('page', 0) + offset - int('rect' not in region)


def scan(run, cache, out):
    import fitz
    db = sqlite3.connect(run / 'sources.db', timeout=40)
    by_url = {url: (status, sha) for url, status, sha in db.execute('select url,status,sha from records')}
    db.close()
    available = {sha for status, sha in by_url.values() if status == 'pdf' and sha
                 and (cache / 'text' / (sha + '.json.z')).is_file()}
    dst = sqlite3.connect(out)
    dst.execute('pragma journal_mode=WAL')
    dst.execute('create table if not exists papers (pid text primary key, stamp text, issues text, rows integer, evidence blob)')
    dst.execute('create table if not exists pages (sha text primary key, size blob)')
    totals = Counter()
    version = blake(Path(__file__).read_bytes())

    @lru_cache(maxsize=None)
    def cache_member(sha):
        # Archive members (notably OCR's large-print editions) are identified
        # by the PDF digest, never by the ZIP URL or a similar paper number.
        if sha in available or not re.fullmatch('[0-9a-f]{64}', sha or ''):
            return
        path = cache / 'pdf' / (sha + '.pdf')
        if not path.is_file():
            return
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError('Cached member does not match ' + sha)
        pages = []
        with fitz.open(stream=raw, filetype='pdf') as document:
            for page in document:
                w, h = page.rect.width, page.rect.height
                pages.append([[round(x0/w, 4), round(y0/h, 4), round(x1/w, 4), round(y1/h, 4), t.strip()]
                              for x0, y0, x1, y1, t, *_ in page.get_text('blocks', flags=3) if t.strip()])
        target = cache / 'text' / (sha + '.json.z')
        target.write_bytes(zlib.compress(encoded(pages), 4))
        available.add(sha)

    @lru_cache(maxsize=None)
    def text_digest(sha):
        return blake((cache / 'text' / (sha + '.json.z')).read_bytes()) if sha in available else None

    @lru_cache(maxsize=8)
    def text(sha):
        return json.loads(zlib.decompress((cache / 'text' / (sha + '.json.z')).read_bytes()))

    @lru_cache(maxsize=8)
    def sizes(sha):
        stored = dst.execute('select size from pages where sha=?', (sha,)).fetchone()
        if stored:
            return json.loads(stored[0])
        path = cache / 'pdf' / (sha + '.pdf')
        if not path.exists():
            return None
        with fitz.open(path) as doc:
            result = [[page.rect.width, page.rect.height, page.rotation] for page in doc]
        dst.execute('insert or replace into pages values (?,?)', (sha, encoded(result)))
        return result

    def excerpt(regs, ref, role, findings):
        sha, offset, status = ref
        if not regs or status not in ('original', 'pinned'):
            return '', []
        pages = text(sha)
        chunks, cuts = [], []
        visited = set()
        for region in regs:
            i = page_index(region, offset)
            if i < 0 or i >= len(pages):
                findings.append('page:' + role)
                continue
            box = region.get('bbox') or region.get('rect') or region.get('bbox_points')
            if not box or len(box) != 4:
                findings.append('coordinates:' + role)
                continue
            if max(box) > 2:
                dims = sizes(sha)
                if not dims:
                    findings.append('dimensions unavailable:' + role)
                    continue
                width, height, rotation = dims[i]
                if rotation:
                    findings.append('rotated absolute:' + role)
                    continue
                box = [x / span for x, span in zip(box, (width, height, width, height))]
            x0, y0, x1, y1 = box
            if not (-.01 <= x0 < x1 <= 1.01 and -.01 <= y0 < y1 <= 1.01):
                findings.append('bounds:' + role)
                continue
            for j, (a, b, c, d, content) in enumerate(pages[i]):
                if (i, j) in visited or not (a < x1 and c > x0 and b < y1 and d > y0):
                    continue
                if any(l <= (a+c)/2 <= r and t <= (b+d)/2 <= u
                       for l, t, r, u in region.get('exclude_rects', [])):
                    continue
                overlap = (min(d, y1) - max(b, y0)) / max(.0001, d - b)
                if .25 < overlap < .75 and d - b < .044 and len(content.strip()) > 4:
                    cuts.append([i + 1, j, 'top' if b < y0 else 'bottom'])
                if overlap >= .5 and x0 <= (a+c)/2 <= x1:
                    visited.add((i, j))
                    chunks.append(content)
        return ' '.join(' '.join(chunks).split()), cuts

    for paper, qs in published():
        pid = paper['paper_id']
        for q in qs:
            v = q.get('provenance') or {}
            for key in ('question_source_sha256', 'question_paper_sha256', 'scheme_source_sha256', 'mark_scheme_sha256',
                        'original_question_source_sha256', 'original_scheme_source_sha256'):
                cache_member(v.get(key))
        refs = [(identify(q, paper, 'qp', available, by_url), identify(q, paper, 'ms', available, by_url)) for q in qs]
        absolute = {pair[0] for q, pair_refs in zip(qs, refs) for role, pair in zip(('qp', 'ms'), pair_refs)
                    if pair[0] and any(max(r.get('bbox') or r.get('rect') or r.get('bbox_points') or [0]) > 2
                                       for r in regions(q.get('provenance') or {}, role))}
        digests = {pair[0]: text_digest(pair[0]) for row in refs for pair in row}
        stamp = blake(encoded([version, paper, qs, refs, digests, sorted(h for h in absolute if (cache/'pdf'/(h+'.pdf')).exists())]))
        prior = dst.execute('select stamp, issues from papers where pid=?', (pid,)).fetchone()
        if prior and prior[0] == stamp:
            totals.update(json.loads(prior[1]))
            continue
        results, issues = {}, Counter()
        for q, (qp, ms) in zip(qs, refs):
            key = q['question_id']
            meta = q.get('provenance') or {}
            findings = []
            qtext, cut_q = excerpt(regions(meta, 'qp'), qp, 'qp', findings)
            context, _ = excerpt(regions(meta, 'context'), qp, 'context', findings)
            scheme, cut_m = excerpt(regions(meta, 'ms'), ms, 'ms', findings)
            own = compact(q.get('content', {}).get('question_html'))
            for role, source, content in [('qp', qp, qtext), ('ms', ms, scheme)]:
                issues[role + ':' + source[2]] += 1
                if content:
                    issues[role + ':text'] += 1
            results[key] = {'q': qtext, 's': scheme, 'c': context, 'own': own,
                            'source': [qp, ms], 'edges': [cut_q, cut_m], 'flags': sorted(set(findings))}
            issues.update(set(findings))
        issues['papers'] = 1
        issues['units'] = len(qs)
        totals.update(issues)
        with dst:
            dst.execute('insert or replace into papers values (?,?,?,?,?)',
                        (pid, stamp, json.dumps(issues), len(results), zlib.compress(encoded(results), 3)))
        if totals['papers'] % 500 == 0:
            print(totals['papers'], pid, totals['units'], flush=True)
    print(dict(totals))
    dst.close()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('run', type=protected)
    cli.add_argument('cache', type=protected)
    cli.add_argument('out', type=protected)
    args = cli.parse_args()
    scan(args.run, args.cache, args.out)
