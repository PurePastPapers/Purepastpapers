#!/usr/bin/env python3
"""Repair part display for OCR A-level Biology B (H422) and Chemistry B (H433) (7 Dec 2026 QA).

The generic OCR build (tools/ocralevel/build.py) shows each part's own crop plus the question and
letter introductions its layout reader found. It missed four things, which this tool adds from the
official PDFs (checksums from data/imports/<slug>/inventory.json):

1. Missing introductions. A question or letter introduction the layout reader found, but that
   the pack does not show, is added (`Question 4`, `Part 4(a)`). Ink printed between the previous
   covered region and a part (between parts, or before the first part when no introduction was
   found) is cropped and shown as `Question N, printed before part (x)` for that part and every
   later part of the question. Footers, answer lines and blank-page notices are ignored. Regions
   are recorded in `provenance.between_parts_regions`.
2. Named earlier material. A part that names an earlier part ("the experiment described in part
   (b)") gets that part's introductions; a part that names a figure or table printed in an earlier
   introduction ("Table 5.2", "Fig. 7.2") gets that introduction. Figures printed only inside an
   earlier part's own crop are reported for review, not copied (they would show that part's task).
3. Dependencies. A part that uses an earlier part's answer gets `depends_on_question_ids`: "hence",
   "your answer to (b)(i)", "use your value/graph/results", "the value you calculated in (a)", or a
   mark-scheme guidance note that allows error carried forward / follow-through / "their" from a
   named earlier part. A bare mention of a part ("described in part (b)") is context only.
4. Mark-scheme crops that hold another part's rows, miss the part's own rows or run onto other
   pages are re-cut from the printed scheme labels (maths_scheme_rows.py), only where every part of
   the question has a printed label.

    python3 -m tools.ocralevel.science_repair --sources DIR [--slug ocrbiob] [--paper ID] [--dry-run] [--report FILE]

Then run `python3 tools/assets/compact.py --slug ocrbiob` (and ocrchemb). Re-running is harmless:
earlier additions (GAP_ and named-intro entries) are rebuilt, not duplicated.
"""
import argparse, base64, json, re, sys, warnings
from pathlib import Path

warnings.filterwarnings('ignore')

import fitz
import pypdfium2 as pdfium

from tools.boards.common import table_rows
from tools.boards.common.packs import write_pack
from tools.boards.ocr.science import asset_name, render
from tools.boards.ocr.science_layout import digest
from tools.ocralevel.build import layout_with_schemes
from tools.ocralevel import maths_between_parts as between
from tools.ocralevel.maths_repair import scheme_repairs, key, part_name

ROOT = Path(__file__).resolve().parents[2]
SLUGS = ('ocrbiob', 'ocrchemb')
GAP = 'GAP_'
JUNK = re.compile(r'©\s*OCR\s*\d{4}|Turn over|BLANK PAGE|PLEASE DO NOT WRITE ON THIS PAGE|DO NOT WRITE IN THIS (?:AREA|SPACE)|'
                  r'END OF QUESTION PAPER|(?:Additional|Extra)\s+(?:answer\s+)?space(?:\s+if\s+(?:required|needed))?\s*:?|'
                  r'Question\s+\S+\s+(?:begins|starts)\s+on\s+page\s+\d+|\.{4,}|\[\d+\]|Answer\s*=?|\b\d{1,2}\b', re.I)
LETTER = r'\(([a-h])\)(?:\s*\(([ivx]+)\))?'
ROMAN_ONLY = r'\(([ivx]+)\)'
ANSREF = re.compile(r'\b(?:your|the)\s+(?:answers?|values?|results?|calculations?|estimates?|graph|sketch|equation|conclusions?|'
                    r'explanations?|suggestions?|predictions?|choices?|order|ranking|hypothes[ie]s)\s+'
                    r'(?:to|from|in|for|of)\s+(?:part\s*)?(?:' + LETTER + '|' + ROMAN_ONLY + ')', re.I)
CALCREF = re.compile(r'\b(?:calculated|found|determined|obtained|worked out|drew|drawn|plotted|sketched|derived)\s+in\s+'
                     r'(?:part\s*)?(?:' + LETTER + '|' + ROMAN_ONLY + ')', re.I)
PREV = re.compile(r'\bhence\b|\b(?:use|using)\s+your\s+(?:answers?|values?|results?|graph|calculations?|data|estimate)\b|'
                  r'\byour (?:graph|calculated value|answer above)\b|\bthe value you (?:calculated|obtained|found)\b|'
                  r'\bthis statistical test\b|\b(?:the|your) \w+ you have (?:given|chosen|suggested|predicted|calculated|named|'
                  r'identified|described|drawn|stated|plotted)\b', re.I)
SCHEME_REF = re.compile(r'\b(?:ECF|e\.c\.f\.?|error carried forward|FT|follow[- ]?through|their)\b[^\n]{0,40}?'
                        r'(?:\(\s*([a-h])\s*\)\s*(?:\(\s*([ivx]+)\s*\))?|\(\s*([ivx]+)\s*\))', re.I)
NAMED_PART = re.compile(r'\bparts?\s*' + LETTER, re.I)
SCHEME_GLUED = re.compile(r'\b(?:ECF|e\.c\.f\.?|FT|follow[- ]?through)\b[^\n]{0,25}?\b\d{1,2}\s*([a-h])\s*(i{1,3}|iv|vi{0,3}|ix)?\b', re.I)
NAMED_FIG = re.compile(r'\b(Fig(?:ure)?\.?|Table|equation)\s*(\d+\.\d+)', re.I)

# Reviewed cases the wording alone does not show (7 Dec 2026 QA brief).
MANUAL_LINKS = {
    'OCR_H422_2018_JUNE_03_Q04_c_ii': (['OCR_H422_2018_JUNE_03_Q04_c_i'],
                                       'mark scheme: compares the r value calculated in (c)(i) with the critical value'),
}
# Scheme rows read from the printed scheme where labels are misprinted or the crop ran into the
# next part or the back cover: {question_id: (reason, [(page, top, bottom), ...])}.
MANUAL_SCHEME = {
    'OCR_H433_2019_JUNE_01_Q33_f_ii': ('row printed as "33 (e) (ii)"', [(14, 0.612, 0.922)]),
    'OCR_H433_2025_JUNE_01_Q34_b_ii': ('row printed as "(c) (ii)"', [(21, 0.553, 0.617)]),
    'OCR_H422_2020_NOVEMBER_01_Q31_a_i': ('stops before the (a)(ii) row', [(7, 0.186, 0.2305)]),
    'OCR_H422_2020_NOVEMBER_01_Q31_a_ii': ('row printed as "(i)"', [(7, 0.2305, 0.294)]),
    'OCR_H422_2023_JUNE_01_Q32_a_ii': ('stops before the 32(b) levels', [(15, 0.299, 0.381)]),
    'OCR_H422_2023_JUNE_01_Q32_c_iv': ('stops before question 33', [(18, 0.733, 0.912)]),
    'OCR_H422_2019_JUNE_03_Q05_b': ('stops before the total and back cover', [(15, 0.097, 0.919), (16, 0.075, 0.35)]),
    'OCR_H433_2019_JUNE_01_Q35_g_ii': ('stops before the back cover', [(19, 0.569, 0.922)]),
}
# Ink between parts that is an earlier part's answer space, not context: {(paper_id, label)}.
SKIP_SEGMENTS = {('OCR_H433_2024_JUNE_01', '33(d)(iii)')}  # empty enthalpy-profile axes for (d)(ii)
MANUAL_CONTEXT = {
    'OCR_H422_2017_JUNE_03_Q05_e': [{'label': 'Question 5, Table 5.2 (printed in part (d))', 'page': 13,
                                     'bbox': [0.04, 0.362, 0.96, 0.6395], 'name': 'NAMED_Q05_d_T5_2'}],
}


HEADER = re.compile(r'^(?:Question|Answer|Marks?|Guidance|AO|Additional|\s|\d{1,2})*$', re.I)


def tail_trim(spages, sdoc, regions):
    """Drop trailing ink blocks that are only a page number or the table header, and regions left empty."""
    out = []
    for i, r in enumerate(regions):
        a, top, c, bottom = r['bbox']
        pg = sdoc[r['page'] - 1]
        W, H = pg.rect.width, pg.rect.height
        bl = between.blocks(spages, r['page'], top, bottom)
        while i and bl:  # a continuation page repeats the table header first
            words = ' '.join(pg.get_text('text', clip=fitz.Rect(a * W, bl[0][0] * H - 1, c * W, bl[0][1] * H + 1)).split())
            if words and HEADER.fullmatch(words):
                bl.pop(0)
                top = round(max(top, (bl[0][0] - 0.004) if bl else top), 7)
            else:
                break
        while bl:
            words = ' '.join(pg.get_text('text', clip=fitz.Rect(a * W, bl[-1][0] * H - 1, c * W, bl[-1][1] * H + 1)).split())
            if HEADER.fullmatch(words):
                bl.pop()
            else:
                break
        if not bl:
            continue
        new_bottom = round(min(bottom, bl[-1][1] + 0.006), 7)
        out.append({'page': r['page'], 'bbox': [a, top, c, new_bottom]})
    return out


def junk(text):
    return not JUNK.sub(' ', text).strip(' .,:;-|')


def letter_of(label):
    m = re.match(r'\d+(\([a-h]\))?', label)
    return m[1] or ''


def resolve(q, own, letter, roman, roman_only, earlier):
    """Earlier labels a reference points at."""
    if roman_only:
        ref = q + letter_of(own) + f'({roman_only})'
    else:
        ref = q + f'({letter})' + (f'({roman})' if roman else '')
    return [e for e in earlier if e == ref or e.startswith(ref)]


def scheme_text(doc, regions):
    out = []
    for r in regions:
        if 0 < r['page'] <= len(doc):
            pg = doc[r['page'] - 1]
            W, H = pg.rect.width, pg.rect.height
            a, b, c, d = r['bbox']
            out.append(pg.get_text('text', clip=fitz.Rect(a * W, b * H, c * W, d * H)))
    return ' '.join(' '.join(out).split())


def links_for(units_text, scheme_texts):
    """units_text: [(label, question, text)]. Returns {label: (earlier labels, reason)}."""
    res = {}
    for i, (label, q, text) in enumerate(units_text):
        earlier = [l for l, qq, _ in units_text[:i] if qq == q]
        if not earlier or '(' not in label:
            continue
        t = re.sub(r'^\d*\s*(?:\(\s*[a-h]\s*\)\s*)?(?:\(\s*[ivx]+\s*\)\s*)?', '', ' '.join(text.split()))
        hits, why = [], []
        for pat, name in ((ANSREF, 'answer reference'), (CALCREF, 'earlier result')):
            for m in pat.finditer(t):
                got = resolve(q, label, m[1], m[2], m[3], earlier)
                if got:
                    hits += got; why.append(f'{name}: "{m[0]}"')
        if not hits and (m := PREV.search(t)):
            hits.append(earlier[-1]); why.append(f'question wording: "{m[0]}"')
        for m in SCHEME_REF.finditer(scheme_texts.get(label, '')):
            got = resolve(q, label, m[1], m[2], m[3], earlier)
            if got:
                hits += got; why.append(f'mark scheme: "{m[0]}"')
        for m in SCHEME_GLUED.finditer(scheme_texts.get(label, '')):
            got = resolve(q, label, m[1], m[2], None, earlier)
            if got:
                hits += got; why.append(f'mark scheme: "{m[0]}"')
        hits = [e for e in earlier if e in set(hits) and e != label]
        if hits:
            res[label] = (hits, '; '.join(dict.fromkeys(why)))
    return res


def repair(slug, paper, sources, dry, report):
    pid = paper['paper_id']
    docs = paper['documents']
    qpath, spath = sources / docs['question_paper']['file_name'], sources / docs['mark_scheme']['file_name']
    for k, path in (('question_paper', qpath), ('mark_scheme', spath)):
        if digest(path) != docs[k]['sha256']:
            raise ValueError(f'{path.name}: checksum differs from inventory')
    pack = json.loads((ROOT / 'data/packs' / slug / f'{pid}.json').read_text())
    cat = json.loads((ROOT / 'data' / f'{slug}-assets' / f'{pid}.json').read_text())
    assets = {name: base64.b64decode(e['base64']) for name, e in cat['assets'].items()}
    candidate, _, _ = layout_with_schemes(qpath, spath, paper)
    ctxmap = candidate['context']
    utext = {u['label']: u.get('text') or '' for u in candidate['units']}
    qs = pack['questions']
    prefix = f'assets/{slug}/{pid}/'
    pages = between.Pages(str(qpath))
    sdoc = fitz.open(str(spath))
    pdfs = {'q': pdfium.PdfDocument(qpath), 's': pdfium.PdfDocument(spath)}
    stats = {'intro_added': 0, 'between': 0, 'named': 0, 'links': 0, 'scheme': 0, 'clip': 0}
    try:
        by_q = {}
        for q in qs:
            by_q.setdefault(q['question_number'], []).append(q)
        order = sorted(by_q, key=lambda n: int(re.match(r'\d+', n)[0]))
        label_of = {q['question_id']: q['provenance']['original_parts'][0] for q in qs}
        prev_end = None
        for qn in order:
            units = by_q[qn]
            # strip earlier additions so re-runs rebuild them
            for u in units:
                ctx = u.setdefault('context', {})
                named = set(u['provenance'].pop('named_context_images', []))
                ctx['intros'] = [i for i in ctx.get('intros', []) if not Path(i['image_url']).name.startswith(GAP)
                                 and i['image_url'] not in named]
                u['provenance'].pop('between_parts_regions', None)
                u['provenance'].pop('named_context', None)
            # 1a: introductions the layout reader found but the pack lacks
            keys = [k for k in ctxmap if re.match(r'(\d+)', k)[1] == qn.split('(')[0] and ctxmap[k].get('regions')]
            for u in units:
                lab = label_of[u['question_id']]
                have = {Path(i['image_url']).name for i in u['context']['intros']}
                want = [k for k in keys if k == qn or (lab.startswith(k) and '(' in k)]
                for k in want:
                    ctx = ctxmap[k]
                    if ctx['text'].strip() in (k, k[len(qn):]) and len(ctx['regions']) == 1 and \
                            ctx['regions'][0]['bbox'][3] - ctx['regions'][0]['bbox'][1] < .025:
                        continue
                    name = 'CTX_' + asset_name(k) + '.webp'
                    if name in have:
                        continue
                    if name not in assets:
                        assets[name] = render(pdfs['q'], ctx['regions'])
                    u['context']['intros'].insert(0 if '(' not in k else len(u['context']['intros']),
                                                  {'label': f'Question {k}' if '(' not in k else f'Part {k}',
                                                   'image_url': prefix + name})
                    stats['intro_added'] += 1
            # 1b: ink between covered regions
            covered = [dict(r, kind='ctx') for k in keys for r in ctxmap[k]['regions']]
            for u in units:
                regs, changed = [], False
                for r in u['provenance']['source_regions']:
                    nr, ch = between.fix_clip(pages, r)
                    regs.append(nr); changed |= ch
                if changed:
                    u['provenance']['source_regions'] = regs
                    assets[Path(u['content']['question_image_url']).name] = render(pdfs['q'], regs)
                    stats['clip'] += 1
                covered += [dict(r, kind='unit', qid=u['question_id']) for r in regs]
            covered.sort(key=key)
            seq = ([dict(prev_end, kind='prev')] if prev_end else []) + covered
            before = {}
            for a, b in zip(seq, seq[1:]):
                if b['kind'] != 'unit' or (b['page'] == a['page'] and b['bbox'][1] <= a['bbox'][3]):
                    continue
                if b['page'] - a['page'] > 1:
                    continue
                segs = [s for s in between.band_segments(pages, a, b, len(pages.doc)) if not junk(s['text'])]
                if (pid, label_of[b['qid']]) in SKIP_SEGMENTS:
                    segs = []
                before.setdefault(b['qid'], []).extend(segs)
            unit_regions = [r for r in covered if r['kind'] == 'unit']
            if unit_regions:
                prev_end = max(unit_regions, key=key)
            acc = []
            for u in units:
                lab = label_of[u['question_id']]
                for seg in before.get(u['question_id'], []):
                    n = sum(1 for s in acc if s['before'] == lab)
                    seg.update(before=lab, label=f'Question {qn}, printed before part {part_name(lab)}'
                               if '(' in lab else f'Question {qn}',
                               name=f'{GAP}{asset_name(lab)}' + (f'_{n}' if n else ''))
                    acc.append(seg)
                if before.get(u['question_id']):
                    stats['between'] += 1
                for seg in acc:
                    name = seg['name'] + '.webp'
                    if name not in assets or not dry:
                        assets[name] = render(pdfs['q'], [{'page': seg['page'], 'bbox': seg['bbox']}])
                    u['context']['intros'].append({'label': seg['label'], 'image_url': prefix + name})
                if acc:
                    u['provenance']['between_parts_regions'] = [
                        {'page': s['page'], 'bbox': s['bbox'], 'before_part': s['before']} for s in acc]
            # 2: named earlier parts, figures and tables
            for i, u in enumerate(units):
                lab = label_of[u['question_id']]
                text = ' '.join(utext.get(lab, '').split())
                have = {i2['image_url'] for i2 in u['context']['intros']}
                add, why = [], []
                for m in NAMED_PART.finditer(text):
                    ref = qn + f'({m[1]})' + (f'({m[2]})' if m[2] else '')
                    for e in units[:i]:
                        if label_of[e['question_id']].startswith(ref):
                            add += [x for x in e['context']['intros'] if x['image_url'] not in have]
                            why.append(m[0])
                            break
                for m in NAMED_FIG.finditer(text):
                    kind = m[1].lower()
                    cap = re.compile(r'\b' + ('Fig(?:ure)?\\.?' if kind.startswith('fig') else 'Equation' if kind == 'equation' else 'Table') +
                                     r'\s*' + re.escape(m[2]) + r'\b', re.I)
                    printed_here = any(re.search(cap.pattern + r'\s*$', line.strip(), re.I)
                                       for line in utext.get(lab, '').splitlines())
                    if printed_here or any(cap.search(ctxmap[k]['text']) and
                                                         'CTX_' + asset_name(k) + '.webp' in {Path(x).name for x in have}
                                                         for k in keys):
                        continue
                    found = False
                    for e in units[:i]:
                        for x in e['context']['intros']:
                            k = next((k for k in keys if 'CTX_' + asset_name(k) + '.webp' == Path(x['image_url']).name), None)
                            seg_text = next((s['text'] for s in acc if s['name'] + '.webp' == Path(x['image_url']).name), '')
                            if x['image_url'] not in have and ((k and cap.search(ctxmap[k]['text'])) or cap.search(seg_text)):
                                add.append(x); why.append(m[0]); found = True
                    if not found and any(cap.search(utext.get(label_of[e['question_id']], '')) for e in units[:i]):
                        report.append({'question_id': u['question_id'], 'issue': f'{m[0]} is printed inside an earlier '
                                       'part\'s own crop; not copied (would show that part\'s task)'})
                for extra in MANUAL_CONTEXT.get(u['question_id'], []):
                    name = extra['name'] + '.webp'
                    assets[name] = render(pdfs['q'], [{'page': extra['page'], 'bbox': extra['bbox']}])
                    add.append({'label': extra['label'], 'image_url': prefix + name}); why.append('reviewed: ' + extra['label'])
                seen = set()
                add = [x for x in add if not (x['image_url'] in seen or seen.add(x['image_url']))]
                if add:
                    u['context']['intros'] = [dict(x) for x in add] + u['context']['intros']
                    u['provenance']['named_context'] = sorted(set(why))
                    u['provenance']['named_context_images'] = [x['image_url'] for x in add]
                    stats['named'] += 1
        # tidy: order intros (question, then by printed position), drop the helper flag
        for u in qs:
            if not u['context'].get('intros'):
                u['context'].pop('intros', None)
        # 3: dependencies
        lab2id = {label_of[q['question_id']]: q['question_id'] for q in qs}
        stext = {label_of[q['question_id']]: scheme_text(sdoc, q['provenance'].get('scheme_regions', [])) for q in qs}
        links = links_for([(u['label'], u['question'], u.get('text') or '') for u in candidate['units']], stext)
        for q in qs:
            lab = label_of[q['question_id']]
            new, why = links.get(lab, ([], ''))
            if q['question_id'] in MANUAL_LINKS:
                ids, reason = MANUAL_LINKS[q['question_id']]
                new = list(new) + [label_of[i] for i in ids]
                why = '; '.join(x for x in (why, 'reviewed: ' + reason) if x)
            old = q.get('depends_on_question_ids', [])
            merged = [i for i in lab2id.values() if i in set(old) | {lab2id[l] for l in new if l in lab2id}]
            if merged != old:
                q['depends_on_question_ids'] = merged
                q['provenance']['dependency_detected'] = why
                stats['links'] += 1
        # 4: scheme crops
        for qid, (regs, problems) in scheme_repairs(str(spath), qs).items():
            u = next(q for q in qs if q['question_id'] == qid)
            if '(' not in label_of[qid]:
                continue  # whole questions: a label such as "3" also prefixes "31(a)""
            u['provenance']['scheme_regions'] = regs
            u['provenance']['scheme_locator'] = 'strict_label_rows'
            u['provenance']['scheme_repair'] = '7 Dec 2026: ' + '; '.join(problems)
            u['scheme_scope'] = 'part'
            assets[Path(u['content']['mark_scheme_image_url']).name] = render(pdfs['s'], regs)
            stats['scheme'] += 1
        # 5: trailing blank space, page numbers and the next page's header row in scheme crops
        spages = between.Pages(str(spath))
        for q in qs:
            regs = q['provenance'].get('scheme_regions', [])
            new = tail_trim(spages, sdoc, regs)
            if new and new != regs and sum(r['bbox'][3] - r['bbox'][1] for r in regs) - \
                    sum(r['bbox'][3] - r['bbox'][1] for r in new) > 0.02:
                q['provenance']['scheme_regions'] = new
                q['provenance']['scheme_trimmed'] = '7 Dec 2026: trailing space, page number or header removed'
                assets[Path(q['content']['mark_scheme_image_url']).name] = render(pdfs['s'], new)
                stats['trim'] = stats.get('trim', 0) + 1
        for q in qs:
            if q['question_id'] in MANUAL_SCHEME:
                reason, rows = MANUAL_SCHEME[q['question_id']]
                x0, x1 = q['provenance']['scheme_regions'][0]['bbox'][0], q['provenance']['scheme_regions'][0]['bbox'][2]
                regs = [{'page': pg, 'bbox': [x0, top, x1, bot]} for pg, top, bot in rows]
                q['provenance']['scheme_regions'] = regs
                q['provenance']['scheme_locator'] = 'reviewed_rows'
                q['provenance']['scheme_repair'] = '7 Dec 2026 (reviewed): ' + reason
                q['scheme_scope'] = 'part'
                assets[Path(q['content']['mark_scheme_image_url']).name] = render(pdfs['s'], regs)
                stats['scheme'] += 1
    finally:
        for pdf in pdfs.values():
            pdf.close()
    # Restore checked continuations after the automatic row trimmer.
    table_rows.apply('ocr-alevel', pid, qs, assets, qpath, spath)
    referenced = set()
    for q in qs:
        for k in ('question_image_url', 'mark_scheme_image_url'):
            if q['content'].get(k):
                referenced.add(Path(q['content'][k]).name)
        for x in q.get('context', {}).get('intros', []):
            referenced.add(Path(x['image_url']).name)
        for k in ('stem_image_url', 'full_question_image_url', 'full_scheme_image_url'):
            if q.get('context', {}).get(k):
                referenced.add(Path(q['context'][k]).name)
    assets = {k: v for k, v in assets.items() if k in referenced}
    if not dry:
        write_pack(slug, pack['papers'][0], qs, {prefix + k: v for k, v in assets.items()})
    return stats


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--slug', action='append', choices=SLUGS)
    cli.add_argument('--paper', action='append')
    cli.add_argument('--dry-run', action='store_true')
    cli.add_argument('--report', type=Path)
    args = cli.parse_args()
    grand, report = {}, []
    for slug in args.slug or SLUGS:
        built = {p.stem for p in (ROOT / 'data/packs' / slug).glob('*.json')}
        for paper in json.loads((ROOT / 'data/imports' / slug / 'inventory.json').read_text())['papers']:
            if paper['paper_id'] not in built or (args.paper and paper['paper_id'] not in args.paper):
                continue
            try:
                stats = repair(slug, paper, args.sources, args.dry_run, report)
            except Exception as e:  # noqa: BLE001
                print(paper['paper_id'], 'FAILED', e)
                report.append({'paper_id': paper['paper_id'], 'issue': f'not repaired: {e}'})
                continue
            print(paper['paper_id'], stats)
            for k, v in stats.items():
                grand[k] = grand.get(k, 0) + v
    print('total', grand)
    if args.report:
        args.report.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    sys.exit(main())
