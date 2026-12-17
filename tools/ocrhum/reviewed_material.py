"""Reproduce reviewed OCR humanities sources and mark grids.

Run from the root with python -m tools.ocrhum.reviewed_material SOURCE_DIR.
Pass --write to update existing packs. Sources may use their publisher filenames
or the SHA-256 of the recorded PDF. Each region uses a one-based PDF page and
a top and bottom fraction of the page, in reading order. Figures can be shared
across multiple independently scored questions without requiring earlier work.
"""
import argparse
import base64
from contextlib import ExitStack
from functools import lru_cache
from hashlib import sha256
from html import escape
import json
from pathlib import Path

import pypdfium2 as pdfium

from tools.boards.common.packs import ROOT, write_pack
from tools.boards.ocr.science import render

HERE = Path(__file__).resolve().parent
BOOKS = {'H408': 'ocrclassciv', 'H460': 'ocreconomics', 'H472': 'ocrenglit', 'H505': 'ocrhistory', 'H573': 'ocrrs'}


@lru_cache(None)
def register(code):
    if code not in BOOKS:
        return {}
    return json.loads((HERE / (code.lower() + '-materials.json')).read_text())


def regions(items, margin):
    result = []
    for page, top, bottom in items:
        if not 0 <= top < bottom <= 1 or not isinstance(page, int) or page < 1:
            raise ValueError('Review the material coordinates')
        result.append({'page': page, 'bbox': [margin, top, round(1 - margin, 6), bottom]})
    return result


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Publisher PDF changed, review {path.name}')


def apply(slug, paper, questions, assets, qp, ms):
    pid = paper['paper_id']
    code = pid.split('_')[1]
    review = register(code).get(pid)
    if not review:
        return
    check(ms, review['ms'])
    if 'qp' in review:
        check(qp, review['qp'])
    if BOOKS[code] != slug:
        raise ValueError(f'Unexpected asset folder for {pid}')
    by_id = {q['question_id']: q for q in questions}
    order = {uid: n for n, uid in enumerate(by_id)}
    prefix = f'assets/{slug}/{pid}/'
    with ExitStack() as stack:
        scheme = stack.enter_context(pdfium.PdfDocument(ms))
        prompt = stack.enter_context(pdfium.PdfDocument(qp)) if 'qp' in review else None
        figures = {}
        for key, (name, blocks) in review.get('material', {}).items():
            file = 'source_' + key + '.webp'
            locs = regions(blocks, .034)
            assets[file] = render(prompt, locs)
            figures[key] = ({'source': 'question_paper', 'label': name, 'image_url': prefix + file}, locs)
        for suffix, unit in review['units'].items():
            qid = pid + '_' + suffix
            q = by_id[qid]
            evidence = q['provenance']
            if (q.get('part_label') or q['question_number'], q['marks'], q['paper_id']) != (
                    unit['label'], unit['marks'], pid):
                raise ValueError(f'{qid}: check the printed exercise and mark limit')
            if evidence['scheme_source_sha256'] != review['ms'] or (
                    prompt is not None and evidence['question_source_sha256'] != review['qp']):
                raise ValueError(f'{qid}: evidence does not match the source edition')
            if 'material' in unit:
                ctx = q.setdefault('context', {})
                shared = [figures[key] for key in unit['material']]
                if shared:
                    ctx['figures'] = [item for item, locs in shared]
                    evidence['context_regions'] = [box for item, locs in shared for box in locs]
                else:
                    ctx.pop('figures', None)
                    evidence.pop('context_regions', None)
            if 'prompt' in unit:
                locs = regions(unit['prompt'], .034)
                file = Path(q['content']['question_image_url']).name
                assets[file] = render(prompt, locs)
                evidence['source_regions'] = locs
            if 'preview' in unit:
                q['preview_text'] = unit['preview']
            if 'setup' in unit:
                q.setdefault('context', {})['shared_stem_html'] = '<p>' + escape(unit['setup']) + '</p>'
            if 'point' in unit:
                q['primary_spec_points'] = [unit['point']]
                if 'cross' in unit:
                    q['crossover_spec_points'] = list(unit['cross'])
                basis = ('Economic concept assessed in the printed question'
                         if code == 'H460' else 'Printed play or section heading for this question and its alternatives')
                evidence.update(tag_review='source_reviewed', tag_confidence=1, tag_basis=basis)
            if 'after' in unit:
                prerequisite = pid + '_' + unit['after']
                if order[prerequisite] >= order[qid]:
                    raise ValueError(f'{qid}: check the printed prerequisite')
                q['depends_on_question_ids'] = [prerequisite]
            if 'note' in unit:
                q['scheme_source_note'] = unit['note']
            if 'scheme' in unit:
                locs = regions(unit['scheme'], .019)
                for part in locs:
                    if trim := unit.get('trim', {}).get(str(part['page'])):
                        part['exclude_rects'] = trim
                if 'grid' in unit:
                    locs.extend(regions(review['grids'][unit['grid']], .019))
                file = Path(q['content']['mark_scheme_image_url']).name
                assets[file] = render(scheme, locs)
                evidence['scheme_regions'] = locs


def replay(sources, codes, write, only):
    def source(digest, url):
        local = sources / (digest + '.pdf')
        if local.is_file():
            return local
        return sources / Path(url.split('#')[0]).name

    for code in codes:
        slug = BOOKS[code]
        for pid, review in register(code).items():
            if only and pid not in only:
                continue
            pack = json.loads((ROOT / f'data/packs/{slug}/{pid}.json').read_bytes())
            paper, = pack['papers']
            catalogue = json.loads((ROOT / f'data/{slug}-assets/{pid}.json').read_bytes())
            current = catalogue['assets']
            original = json.dumps(pack, sort_keys=True)
            assets = {}
            qp = source(review['qp'], paper['full_paper_pdf_url']) if 'qp' in review else None
            ms = source(review['ms'], paper['full_mark_scheme_pdf_url'])
            apply(slug, paper, pack['questions'], assets, qp, ms)
            changed = original != json.dumps(pack, sort_keys=True) or any(
                base64.b64decode(current.get(name, {}).get('base64', '')) != raw or
                current.get(name, {}).get('sha256') != sha256(raw).hexdigest()
                for name, raw in assets.items())
            if changed and not write:
                raise ValueError(f'{pid}: the reviewed content differs from the pack')
            if changed:
                for name, item in current.items():
                    if name not in assets:
                        assets[name] = base64.b64decode(item['base64'], validate=True)
                write_pack(slug, paper, pack['questions'], assets)
            print(pid, len(review['units']), 'updated' if changed else 'verified', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources', type=Path)
    cli.add_argument('--code', choices=BOOKS, action='append')
    cli.add_argument('--only', action='append')
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    replay(args.sources, args.code or BOOKS, args.write, args.only)
