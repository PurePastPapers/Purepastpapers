#!/usr/bin/env python3
"""Package built English packs' crops into catalogues, stage the index fragment and write coverage.

For each qualification (4EA1, 4ET1, 4XEA1, 4XET1): images under assets/<slug>/<PAPER>/ go into
data/<slug>-assets/<PAPER>.json (lossless WebP, SHA-256); data/imports/<slug>/pack-index-fragment.json
lists the packs (not applied to data/packs/index.json: the bank stays staged until the display of
international qualifications is approved); data/imports/<slug>/coverage.json counts the bank and
lists every public paper that is not built, with the reason.

    python3 tools/igcseeng/package.py [QUAL ...]
"""
import base64, collections, datetime, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import QUALS  # noqa: E402

TAGGING = ('Rule-based from the printed paper (question number and section, the set-text heading above '
           'the question, the anthology texts it names), checked against the specification lists; '
           'lead check of a random 10% of units recorded in docs/IGCSE-ENGLISH-HANDOVER.md.')


def package(slug, pack_path):
    paper = pack_path.stem
    names = sorted(set(re.findall(rf'assets/{slug}/{paper}/([A-Za-z0-9_]+\.webp)', pack_path.read_text())))
    assets = {}
    for name in names:
        data = (ROOT / 'assets' / slug / paper / name).read_bytes()
        assets[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
    out = ROOT / 'data' / f'{slug}-assets' / f'{paper}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'format': 'lossless-webp-catalogue-v1', 'paper_id': paper, 'assets': assets},
                              separators=(',', ':')) + '\n')


def main():
    for qual in sys.argv[1:] or sorted(QUALS):
        cfg = QUALS[qual]
        slug = cfg['slug']
        packs = sorted((ROOT / 'data/packs' / slug).glob('*.json'))
        for path in packs:
            package(slug, path)
        (ROOT / 'data/imports' / slug / 'pack-index-fragment.json').write_text(json.dumps(
            {'packs': [{'file': f'{slug}/{p.name}', 'subject_id': cfg['subject']} for p in packs]}, indent=1) + '\n')
        papers = {p['paper_id']: p for p in json.loads((ROOT / 'data/imports' / slug / 'papers.json').read_text())['papers']}
        status = {s['paper_id']: s for s in json.loads((ROOT / 'data/imports' / slug / 'build-status.json').read_text())}
        listing = json.loads((ROOT / 'data/imports' / slug / 'inventory.json').read_text())['papers']
        groups, points, difficulty = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
        for path in packs:
            pack = json.loads(path.read_text())
            info = papers[path.stem]
            g = groups[info['component_title'].split(':')[0] + (' variant R' if info['variant'] != 'standard' else '')]
            g['booklets'] += 1
            g['questions'] += len(pack['questions'])
            g['paper_marks'] += info['max_marks']
            for q in pack['questions']:
                difficulty[q['difficulty']] += 1
                for pid in q['primary_spec_points']:
                    points[pid] += 1
        spec = json.loads((ROOT / 'data/specs' / f"{cfg['subject']}.json").read_text())
        leaves = [p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']]
        built = {p.stem for p in packs}
        coverage = {
            'checked_at': datetime.date.today().isoformat(), 'reviewer_type': 'model', 'tagging': TAGGING,
            'subject_id': cfg['subject'], 'status': 'staged',
            'groups': {k: dict(v) for k, v in sorted(groups.items())},
            'difficulty': dict(difficulty),
            'questions_per_leaf': {pid: points.get(pid, 0) for pid in leaves},
            'leaves_without_questions': [pid for pid in leaves if not points.get(pid)],
            'public_papers_listed': len(papers), 'built': len(built),
            'excluded': {pid: status.get(pid, {}).get('error', 'not built') for pid in sorted(set(papers) - built)},
            'not_publicly_available': sorted(f"{r['unit']}_{r['year']}_{r['series']}_{r['component']}" for r in listing
                                             if r.get('status') != 'public'),
        }
        (ROOT / 'data/imports' / slug / 'coverage.json').write_text(json.dumps(coverage, indent=1, ensure_ascii=False) + '\n')
        print(qual, len(packs), 'packs staged;', len(coverage['excluded']), 'excluded;',
              len(coverage['leaves_without_questions']), 'leaves without questions')


if __name__ == '__main__':
    main()
