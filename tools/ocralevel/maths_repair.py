#!/usr/bin/env python3
"""Repair OCR A-level Maths A (H240) and MEI (H640) part display (7 Dec 2026 QA follow-up).

The generic OCR build (tools/ocralevel/build.py) left four problems in these two banks:

1. Text or figures printed BETWEEN parts were dropped ("The point B has position vector 6i."
   before 2(b), a histogram before 8(b)). Each such block is now cropped and shown as context
   (`context.intros`, "Question N, printed before part (x)") for that part and every later part
   of the question. Regions are in `provenance.between_parts_regions`.
2. Tall formulae (fractions, integrals) had their tops or bottoms clipped. A crop edge that cuts
   through ink is moved out to the next blank row.
3. Mark-scheme crops that ran into the next part's rows, missed the part's own rows or ran into
   exemplar pages are re-cut from the printed scheme labels (maths_scheme_rows.py), only where every
   part of that question has a printed label. `provenance.scheme_locator` becomes
   `strict_label_rows`.
4. Parts that build on an earlier part ("Hence", "your answer to part (a)", "this expansion")
   get `depends_on_question_ids` (maths_links.py). Existing links are kept.

Needs the official PDFs (checksums from data/imports/<slug>/inventory.json):

    python3 -m tools.ocralevel.maths_repair --sources DIR [--slug ocrmatha] [--paper ID] [--dry-run]

Then run `python3 tools/assets/compact.py --slug ocrmatha` (and ocrmei). Re-running is harmless.
"""
import argparse, base64, json, re, sys, warnings
from pathlib import Path

warnings.filterwarnings('ignore')

import pypdfium2 as pdfium

from tools.boards.common.packs import write_pack
from tools.boards.common import table_rows
from tools.boards.ocr.science import asset_name, render
from tools.boards.ocr.science_layout import digest
from tools.ocralevel.build import layout_with_schemes
from tools.ocralevel import maths_between_parts as between
from tools.ocralevel.maths_links import deps_for
from tools.ocralevel.maths_scheme_rows import markers, regions_for, trim, norm

ROOT = Path(__file__).resolve().parents[2]
SLUGS = ('ocrmatha', 'ocrmei')
GAP = 'GAP_'


def key(region):
    return (region['page'], region['bbox'][1])


def part_name(label):
    return label[re.match(r'\d+', label).end():] or label


def question_gaps(pages, units, layout_ctx, qn, total):
    """{question_id: [segments printed just before it]} and clip-fixed regions per unit."""
    first_page = min(r['page'] for r in units[0]['provenance']['source_regions'])
    ctx = [r for r in (layout_ctx.get(qn, {}).get('regions') or []) if first_page - 1 <= r['page'] <= first_page]
    covered = [dict(r, kind='ctx') for r in ctx]
    fixed = {}
    for u in units:
        regs, changed = [], False
        for r in u['provenance']['source_regions']:
            nr, ch = between.fix_clip(pages, r)
            regs.append(nr)
            changed |= ch
        fixed[u['question_id']] = (regs, changed)
        covered += [dict(r, kind='unit', qid=u['question_id']) for r in regs]
    covered.sort(key=key)
    before = {}
    for prev, nxt in zip(covered, covered[1:]):
        if nxt['page'] == prev['page'] and nxt['bbox'][1] <= prev['bbox'][3]:
            continue
        if nxt['kind'] != 'unit':
            continue
        segs = between.band_segments(pages, prev, nxt, total)
        before.setdefault(nxt['qid'], []).extend(segs)
    return before, fixed


def scheme_repairs(spath, qs):
    """{question_id: new scheme regions} for units whose current crop is wrong."""
    labels = [q['provenance']['original_parts'][0] for q in qs]
    mk, pages = markers(spath, labels)
    have = {m[2] for m in mk}
    complete = {}
    for q, lab in zip(qs, labels):
        L = norm(lab)
        own = any(m == L or m.startswith(L) for m in have)
        complete[q['question_number']] = complete.get(q['question_number'], True) and own
    out = {}
    for q, lab in zip(qs, labels):
        # Strict label rows alone exclude named appendix examples, notes
        # and methods continued across page turns. Preserve reviewed spans.
        pid, _, suffix = q['question_id'].rpartition('_Q')
        reviewed = table_rows.review('ocr-alevel').get(pid, {}).get('units', {}).get('Q' + suffix, {})
        if reviewed.get('s') == q['provenance']['scheme_regions']:
            continue
        if not complete[q['question_number']]:
            continue
        L = norm(lab)
        new = regions_for(lab, mk, pages, labels)
        if not new:
            continue
        cur = q['provenance']['scheme_regions']
        problems = []
        for r in cur:
            info = pages.get(r['page'] - 1)
            if info is None:
                problems.append('page outside the scheme')
                continue
            for m in mk:
                if m[0] == r['page'] - 1 and r['bbox'][1] + .01 < m[1] / info['H'] < r['bbox'][3] - .01 \
                        and not (m[2] == L or m[2].startswith(L) or L.startswith(m[2])):
                    problems.append(f'contains {m[2]}')
        ownm = next(m for m in mk if m[2] == L or m[2].startswith(L))
        if not any(r['page'] - 1 == ownm[0] and r['bbox'][1] - .015 <= ownm[1] / pages[ownm[0]]['H'] <= r['bbox'][3] - .01
                   for r in cur):
            problems.append('misses its own rows')
        if {r['page'] for r in cur} - {r['page'] for r in new}:
            problems.append('runs onto other pages')
        if problems:
            out[q['question_id']] = (trim(spath, new), sorted(set(problems)))
    return out


def repair(slug, paper, sources, dry):
    pid = paper['paper_id']
    docs = paper['documents']
    qpath, spath = sources / docs['question_paper']['file_name'], sources / docs['mark_scheme']['file_name']
    for k, path in (('question_paper', qpath), ('mark_scheme', spath)):
        if digest(path) != docs[k]['sha256']:
            raise ValueError(f'{path.name}: checksum differs from inventory')
    pack_path = ROOT / 'data/packs' / slug / f'{pid}.json'
    pack = json.loads(pack_path.read_text())
    cat = json.loads((ROOT / 'data' / f'{slug}-assets' / f'{pid}.json').read_text())
    assets = {name: base64.b64decode(e['base64']) for name, e in cat['assets'].items()}
    candidate, _, _ = layout_with_schemes(qpath, spath, paper)
    qs = pack['questions']
    prefix = f'assets/{slug}/{pid}/'
    pages = between.Pages(str(qpath))
    total = len(pages.doc)
    pdfs = {'q': pdfium.PdfDocument(qpath), 's': pdfium.PdfDocument(spath)}
    stats = {'clip': 0, 'between': 0, 'scheme': 0, 'links': 0}
    try:
        by_q = {}
        for q in qs:
            by_q.setdefault(q['question_number'], []).append(q)
        # 1 + 2: material between parts, clipped formulae
        for qn, units in by_q.items():
            before, fixed = question_gaps(pages, units, candidate['context'], qn, total)
            acc = []
            for u in units:
                regs, changed = fixed[u['question_id']]
                if changed:
                    u['provenance']['source_regions'] = regs
                    name = Path(u['content']['question_image_url']).name
                    assets[name] = render(pdfs['q'], regs)
                    stats['clip'] += 1
                label = u['provenance']['original_parts'][0]
                for seg in before.get(u['question_id'], []):
                    seg['label'] = f"Question {qn}, printed before part {part_name(label)}"
                    seg['name'] = f"{GAP}{asset_name(label)}" + (f"_{len([s for s in acc if s['before'] == label])}" if any(s['before'] == label for s in acc) else '')
                    seg['before'] = label
                    acc.append(seg)
                ctx = u.setdefault('context', {})
                intros = [i for i in ctx.get('intros', []) if not Path(i['image_url']).name.startswith(GAP)]
                if acc:
                    for seg in acc:
                        name = seg['name'] + '.webp'
                        assets[name] = render(pdfs['q'], [{'page': seg['page'], 'bbox': seg['bbox']}])
                        intros.append({'label': seg['label'], 'image_url': prefix + name})
                    u['provenance']['between_parts_regions'] = [
                        {'page': s['page'], 'bbox': s['bbox'], 'before_part': s['before']} for s in acc]
                    stats['between'] += bool(before.get(u['question_id']))
                if intros:
                    ctx['intros'] = intros
        # 3: scheme crops
        for qid, (regs, problems) in scheme_repairs(str(spath), qs).items():
            u = next(q for q in qs if q['question_id'] == qid)
            u['provenance']['scheme_regions'] = regs
            u['provenance']['scheme_locator'] = 'strict_label_rows'
            u['provenance']['scheme_repair'] = '7 Dec 2026: ' + '; '.join(problems)
            name = Path(u['content']['mark_scheme_image_url']).name
            assets[name] = render(pdfs['s'], regs)
            stats['scheme'] += 1
        # 4: links to earlier parts
        lab2id = {q['provenance']['original_parts'][0]: q['question_id'] for q in qs}
        links = deps_for([(u['label'], u['question'], u.get('text') or '') for u in candidate['units']])
        for q in qs:
            new = [lab2id[l] for l in links.get(q['provenance']['original_parts'][0], []) if l in lab2id]
            old = q.get('depends_on_question_ids', [])
            merged = [i for i in lab2id.values() if i in set(old) | set(new)]
            if merged != old:
                q['depends_on_question_ids'] = merged
                stats['links'] += 1
    finally:
        for pdf in pdfs.values():
            pdf.close()
    if not dry:
        write_pack(slug, pack['papers'][0], qs, {prefix + k: v for k, v in assets.items()})
    return stats


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--slug', action='append', choices=SLUGS)
    cli.add_argument('--paper', action='append')
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    grand = {}
    for slug in args.slug or SLUGS:
        built = {p.stem for p in (ROOT / 'data/packs' / slug).glob('*.json')}
        for paper in json.loads((ROOT / 'data/imports' / slug / 'inventory.json').read_text())['papers']:
            if paper['paper_id'] not in built or (args.paper and paper['paper_id'] not in args.paper):
                continue
            stats = repair(slug, paper, args.sources, args.dry_run)
            print(paper['paper_id'], stats)
            for k, v in stats.items():
                grand[k] = grand.get(k, 0) + v
    print('total', grand)


if __name__ == '__main__':
    sys.exit(main())
