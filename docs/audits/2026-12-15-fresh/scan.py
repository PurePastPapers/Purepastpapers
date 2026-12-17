"""Automated manifest checks only. Run in the pinned repository root."""
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache
import csv
import json
import subprocess
import sys
from urllib.parse import urlsplit

from draw import file_hash, save_csv, save_json, PIN, INVENTORY

DOC = Path(__file__).resolve().parent
SAMPLE = DOC / 'sample'
TOOLS = DOC.parent / '2026-12-14-stratified'


def read(path):
    return json.loads(Path(path).read_bytes())


def check_source():
    # Permit a docs-only commit after the pin. Ignore neither staged nor unstaged site edits.
    subprocess.run(['git', 'diff', '--quiet', PIN, '--', 'data', 'js', '.assetsignore'], check=True)


def verify_fields(r, original):
    for key in original:
        value = '' if original[key] is None else str(original[key])
        if r[key] != value:
            raise ValueError(f'Identity mismatch on {r["question_id"]} at {key}')


def scan(source, scratch, results):
    check_source()
    if file_hash(source/'inventory.jsonl') != INVENTORY or read(source/'summary.json')['sha'] != PIN:
        raise ValueError('Wrong source')
    if file_hash(SAMPLE/'manifest.csv') != read(SAMPLE/'draw.json')['manifestSha256']:
        raise ValueError('Manifest changed')
    scratch.mkdir(exist_ok=False)
    results.mkdir(exist_ok=False)
    with (SAMPLE/'manifest.csv').open(encoding='utf8', newline='') as file:
        rows = {r['question_id']: r for r in csv.DictReader(file)}
    if len(rows) != 11400:
        raise ValueError('Invalid sample size')
    ids = set(rows)
    verified = set()
    for line in (source/'inventory.jsonl').open():
        r = json.loads(line)
        key = r['question_id']
        if key in rows:
            verify_fields(rows[key], r)
            verified.add(key)
    if verified != ids:
        raise ValueError('Missing IDs in source inventory')
    issues = defaultdict(list)
    for line in (source/'flags.jsonl').open():
        obj = json.loads(line)
        if obj['id'] in ids:
            issues[obj['id']].extend(obj['flags'])
    units = Counter()
    with (scratch/'asset-refs.jsonl').open('w') as dest:
        for line in (source/'asset-refs.jsonl').open():
            filename, refs = json.loads(line)
            filtered = {}
            for name, linked in refs.items():
                selected = sorted(ids.intersection(linked))
                if selected:
                    filtered[name] = selected
                    units.update(selected)
            if filtered:
                print(json.dumps([filename, filtered], separators=(',', ':')), file=dest)
    proc = subprocess.run([sys.executable, str(TOOLS/'check-assets.py'), str(scratch)])
    assets = read(scratch/'header-results.json')
    if proc.returncode and not (assets['skipped'] or assets['problems']):
        raise ValueError('Unexpected asset check failure')
    for filename, name, affected, problem in assets['problems']:
        for key in affected:
            issues[key].append(f'{filename} {name} {problem}')
    if assets['skipped']:
        raise ValueError('Uninspected asset catalogues')
    panels = read(source/'whole-scope-candidates.json')
    shared = {name: [key for key in keys if key in ids]
              for name, keys in read(source/'reused-prompt-paths.json').items()}
    shared = {name: keys for name, keys in shared.items() if keys}
    repeats = {key for keys in shared.values() for key in keys}
    papers = defaultdict(set)
    for key, r in rows.items():
        papers[r['paper_id']].add(key)
    checked, index, overlap, counts = {}, [], [], Counter()
    @lru_cache(maxsize=None)
    def valid(url):
        if not url:
            return False
        parsed = urlsplit(url)
        if parsed.scheme in ('https', 'http'):
            return bool(parsed.hostname)
        if not parsed.scheme and not parsed.netloc and parsed.path.startswith('assets/'):
            local = Path(parsed.path)
            if '..' in local.parts or not local.is_file():
                return False
            with local.open('rb') as inp:
                return b'%PDF-' in inp.read(1024)
        return False

    full = {p['paper_id']: p for sid in {r['subject_id'] for r in rows.values()}
            for p in read(Path('data/papers') / (sid+'.json')) if p['paper_id'] in papers}
    enabled = [p for p in read('data/packs/index.json')['packs'] if p.get('enabled') is not False]
    paths = []
    for pack in enabled:
        path = Path('data/packs') / pack['file']
        data = read(path)
        used = False
        for paper in data.get('papers', []):
            pid = paper['paper_id']
            if pid in papers:
                full[pid] = {**full.get(pid, {}), **paper}
                used = True
        if used:
            paths.append(pack)

    report = read('data/reports/index.json')
    for pack in paths:
        path = Path('data/packs') / pack['file']
        # Some records are in continuation files with a different stem.
        data = read(path)
        for p in data['papers']:
            pid = p['paper_id']
            if pid not in papers:
                continue
            p = full[pid]
            qmap = {q['question_id']: q for q in data['questions'] if q['paper_id'] == pid}
            eligible = sorted(papers[pid].intersection(qmap))
            if not eligible:
                continue
            refs = {k: url for k, url in p.items() if k.endswith('_url') and isinstance(url, str) and url}
            report_kind = ('indexed' if pid in report['papers'] else
                           'listed unavailable' if pid in report.get('unavailable', {}) else
                           'link only' if p.get('examiner_report_url') else 'no indexed source')
            # Store pack locators and document states, never signed links or copyrighted pages.
            index.append(dict(paper_id=pid, pack=pack['file'], pack_sha256=file_hash(path), sampled=len(eligible),
                              report=report_kind, source_fields='|'.join(sorted(refs))))
            regions = defaultdict(list)
            for q in qmap.values():
                prov = q.get('provenance') or {}
                for area in prov.get('part_scheme_regions') or []:
                    if not isinstance(area, dict) or not area.get('bbox'):
                        continue
                    x, top, right, bottom = area['bbox']
                    if right - x >= .75:
                        regions[(q.get('parent_question_id') or q['question_id'], area.get('page'))].append(
                            (top, bottom, q['question_id']))
            for (parent, page), bounds in regions.items():
                bounds.sort()
                for left, middle, right in zip(bounds, bounds[1:], bounds[2:]):
                    if (left[2] == right[2] != middle[2] and middle[1]-middle[0] <= .1
                            and left[1] <= middle[0]+.001 and middle[1] <= right[0]+.001
                            and {left[2], middle[2]}.intersection(eligible)):
                        overlap.append(dict(parent=parent, page=page, surrounding=left[2], inside=middle[2]))
            for key in eligible:
                if key in checked:
                    raise ValueError('Duplicate enabled record ' + key)
                q = qmap[key]
                c = q.get('content') or {}
                prov = q.get('provenance') or {}
                ctx = q.get('context') or {}
                html = str(c.get('question_html') or '').strip()
                text = str(q.get('preview_text') or '').strip()
                if not (html or c.get('question_image_url') or (text and ctx.get('official_resources'))):
                    issues[key].append('check prompt or resource handoff')
                if not (c.get('mark_scheme_image_url') or str(c.get('mark_scheme_html') or '').strip()
                        or valid(prov.get('scheme_source_url')) or valid(p.get('full_mark_scheme_pdf_url'))):
                    issues[key].append('no visible scheme field or source reference')
                source_docs = p.get('source_documents') or {}
                bundle = valid(p.get('source_bundle_url'))
                direct_q = valid(p.get('full_paper_pdf_url')) or valid(prov.get('question_source_url'))
                direct_s = valid(p.get('full_mark_scheme_pdf_url')) or valid(prov.get('scheme_source_url'))
                if not (direct_q or bundle or valid(source_docs.get('question_paper', {}).get('url'))):
                    issues[key].append('check paper link')
                if not (direct_s or bundle or valid(source_docs.get('mark_scheme', {}).get('url'))):
                    issues[key].append('check scheme link')
                if not 0 < int(rows[key]['marks']) == q['marks']:
                    issues[key].append('check mark cap')
                for k, url in refs.items():
                    if not valid(url):
                        issues[key].append('check ' + k)
                checked[key] = dict(question_id=key, asset_keys=units[key], report_source=report_kind,
                                    source_mode=('archive' if bundle and not direct_q else 'source documents'
                                                 if not direct_s and source_docs else 'direct'),
                                    broad_report_candidate=int(key in panels), shared_prompt=int(key in repeats),
                                    requires_linked_context=int(bool(q.get('depends_on_question_ids'))),
                                    flags='|'.join(sorted(set(issues[key]))))
                counts[report_kind] += 1
    if set(checked) != ids:
        raise ValueError(f'Missing pack records: {sorted(ids-set(checked))[:5]}')
    save_csv(results/'by-id.csv', list(next(iter(checked.values()))), [checked[k] for k in rows])
    save_csv(results/'papers.csv', list(index[0]), sorted(index, key=lambda p: (p['paper_id'], p['pack'])))
    data = dict(scope='Automated only. No Luna credit. URLs checked for presence and syntax only.',
                catalogueCommit=PIN, manifestSha256=file_hash(SAMPLE/'manifest.csv'),
                ids=len(verified), papers=len(papers), assets=assets['summary'],
                idsWithoutAssetKey=len(ids-set(units)), sharedPromptPaths=len(shared),
                sharedPromptIds=len(repeats), broadReportCandidates=len(ids.intersection(panels)),
                reportStates=dict(counts), sourceModes=dict(Counter(r['source_mode'] for r in checked.values())), linkedContext=sum(x['requires_linked_context'] for x in checked.values()),
                flaggedIds=sum(bool(v) for v in issues.values()),
                flags=dict(Counter(f for v in issues.values() for f in set(v))), interleavedSchemeCandidates=overlap)
    save_json(results/'summary.json', data)
    print(json.dumps(data)[:1200])


if __name__ == '__main__':
    scan(*map(Path, sys.argv[1:]))
