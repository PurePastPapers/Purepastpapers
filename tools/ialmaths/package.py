#!/usr/bin/env python3
"""Package built IAL Mathematics packs' crops into their booklet catalogues and stage (not apply) the index.

The packaging half of tools/gcsemaths/finalize.py: images the build wrote under
assets/edxialmaths/<PAPER>/ go into data/edxialmaths-assets/<PAPER>.json (lossless WebP, SHA-256).
Assets written straight into the catalogue later (part display refinement) are kept, never
overwritten from a stale local build file. Nothing is added to data/packs/index.json or
data/subjects.json: the bank stays staged in data/imports/edxialmaths/ (pack-index-fragment.json)
until the display of international qualifications is approved; then apply it with
tools/boards/apply_fragments.py.

    python3 tools/ialmaths/package.py [--only PAPER_ID]
"""
import argparse, base64, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SLUG, SUBJECT = 'edxialmaths', 'EDX_IAL_MATH_YMA01'


def package(pack_path, paper):
    text = pack_path.read_text()
    names = sorted(set(re.findall(rf'assets/{SLUG}/{paper}/([A-Za-z0-9_]+\.webp)', text)))
    cat_path = ROOT / 'data' / f'{SLUG}-assets' / f'{paper}.json'
    previous = json.loads(cat_path.read_text())['assets'] if cat_path.exists() else {}
    refined = set()
    for unit in json.loads(text).get('questions', []):
        prov = unit.get('provenance') or {}
        if prov.get('part_display'):
            urls = [(unit.get('content') or {}).get(k) for k in ('question_image_url', 'mark_scheme_image_url')]
            urls += [(unit.get('context') or {}).get(k) for k in ('stem_image_url', 'lead_in_image_url')]
            refined |= {u.rsplit('/', 1)[1] for u in urls if u}
    assets = {}
    for name in names:
        local = ROOT / 'assets' / SLUG / paper / name
        if name in previous and (name in refined or not local.exists()):
            assets[name] = previous[name]
            continue
        data = local.read_bytes()
        assets[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
    cat_path.parent.mkdir(parents=True, exist_ok=True)
    cat_path.write_text(json.dumps({'format': 'lossless-webp-catalogue-v1', 'paper_id': paper, 'assets': assets},
                                   separators=(',', ':')) + '\n')
    return len(assets)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--only', action='append')
    args = cli.parse_args()
    packs = sorted((ROOT / 'data/packs' / SLUG).glob('*.json'))
    for path in packs:
        if not args.only or path.stem in args.only:
            print(path.stem, package(path, path.stem), 'assets')
    frag = ROOT / 'data/imports' / SLUG / 'pack-index-fragment.json'
    frag.write_text(json.dumps({'packs': [{'file': f'{SLUG}/{p.name}', 'subject_id': SUBJECT} for p in packs]}, indent=1) + '\n')
    print(len(packs), 'packs staged in', frag.relative_to(ROOT), '(not applied)')


if __name__ == '__main__':
    main()
