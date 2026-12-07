#!/usr/bin/env python3
"""Restore question records that a change on main deleted, as historical-only records.

A question ID that was published can be referenced by saved tests, attempts and marks. When a
rebuild replaces it (for example split parts rebuilt as one whole question), the old record must
stay loadable or that saved work cannot be reopened. js/data/content-repository.js keeps
`historical_only` records in its lookup but never offers them in Practice or paper sittings.

For every question ID removed by a first-parent commit on main since --since and absent now, this
copies the record exactly as it was just before that commit (so saved-test fingerprints still
match), sets `historical_only: true` and `include_in_custom_pool: false`, and restores its images
into the booklet catalogue. It is not added to the paper's question_ids. Questions a paper lists in
`excluded_questions` (for example a source OCR removed for copyright) are left out on purpose. An image name that now
holds different bytes is reported and the record is left out rather than shown the wrong picture.

    python3 tools/parts/restore-removed-ids.py --since 2026-12-05 [--dry-run]

Then run `python3 tools/assets/compact.py --slug <slug>` for the touched slugs.
"""
import argparse, base64, hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def show(rev, path):
    r = subprocess.run(['git', '-C', str(ROOT), 'show', f'{rev}:{path}'], capture_output=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def fmt_of(raw):
    return 1 if raw.startswith('{\n "') else (2 if raw.startswith('{\n  ') else None)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--since', required=True)
    cli.add_argument('--rev', default='HEAD')
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    current = set()
    for path in (ROOT / 'data/packs').glob('*/*.json'):
        current.update(q['question_id'] for q in json.loads(path.read_text())['questions'])
    for path in (ROOT / 'data/questions').glob('*.json'):
        data = json.loads(path.read_text())
        current.update(q['question_id'] for q in (data if isinstance(data, list) else data.get('questions', [])))
    commits = git('log', args.rev, '--first-parent', f'--since={args.since}', '--format=%H').split()
    found = {}  # question_id -> (parent commit, pack path)
    for c in reversed(commits):
        for path in git('diff', '--name-only', f'{c}^1', c, '--', 'data/packs').split():
            if not path.endswith('.json') or path.endswith('index.json'):
                continue
            before = show(f'{c}^1', path)
            after = show(c, path)
            if not before:
                continue
            kept = {q['question_id'] for q in (after or {}).get('questions', [])}
            for q in before['questions']:
                if q['question_id'] not in kept and q['question_id'] not in current:
                    found[q['question_id']] = (c, path)
    by_pack = {}
    for qid, (c, path) in found.items():
        by_pack.setdefault(path, []).append((qid, c))
    restored, skipped = 0, []
    for path, items in sorted(by_pack.items()):
        pack_file = ROOT / path
        if not pack_file.exists():
            skipped += [(qid, 'pack no longer exists') for qid, _ in items]
            continue
        slug, pid = path.split('/')[2], Path(path).stem
        cat_path = ROOT / 'data' / f'{slug}-assets' / f'{pid}.json'
        raw, craw = pack_file.read_text(), cat_path.read_text()
        pack, cat = json.loads(raw), json.loads(craw)
        excluded = {str(e.get('question_number')) for p in pack['papers'] for e in p.get('excluded_questions') or []}
        for qid, c in items:
            old_pack = show(f'{c}^1', path)
            old_cat = show(f'{c}^1', f'data/{slug}-assets/{pid}.json') or {'assets': {}}
            rec = next(q for q in old_pack['questions'] if q['question_id'] == qid)
            if str(rec.get('question_number')) in excluded:
                skipped.append((qid, 'deliberately excluded by the paper (excluded_questions), e.g. copyright removal'))
                continue
            names = set(re.findall(rf'assets/{slug}/{pid}/([^"]+\.webp)', json.dumps(rec)))
            clash = [n for n in names if n in cat['assets'] and n in old_cat['assets']
                     and cat['assets'][n]['sha256'] != old_cat['assets'][n]['sha256']]
            missing = [n for n in names if n not in old_cat['assets'] and n not in cat['assets']]
            if clash or missing:
                skipped.append((qid, f'image name reused with new content: {clash}' if clash else f'image missing: {missing}'))
                continue
            for n in names:
                if n not in cat['assets']:
                    data = base64.b64decode(old_cat['assets'][n]['base64'])
                    assert hashlib.sha256(data).hexdigest() == old_cat['assets'][n]['sha256'], n
                    cat['assets'][n] = old_cat['assets'][n]
            rec = dict(rec, historical_only=True, include_in_custom_pool=False)
            rec.setdefault('provenance', {})  # provenance is fingerprinted: leave its contents unchanged
            pack['questions'].append(rec)
            restored += 1
            print('restored', qid, 'removed by', c[:8])
        if not args.dry_run:
            pack_file.write_text(json.dumps(pack, ensure_ascii=False, indent=fmt_of(raw)) + ('\n' if raw.endswith('\n') else ''))
            cat_path.write_text(json.dumps(cat, ensure_ascii=False, separators=(',', ':')) + ('\n' if craw.endswith('\n') else ''))
    for qid, why in skipped:
        print('NOT restored', qid, why)
    print('restored', restored, 'not restored', len(skipped))


if __name__ == '__main__':
    sys.exit(main())
