#!/usr/bin/env python3
"""Repair part display for AQA A-level Further Maths 7367 and Environmental Science 7447 (7 Dec 2026 QA).

From the official PDFs (found by the SHA-256 recorded in each unit's provenance):

1. Dependencies. Parts that build on an earlier part get `depends_on_question_ids`:
   - Further Maths: tools/ocralevel/maths_links.py rules ("Hence", "your answer to part (a)",
     "the same as in part (a)", "this expansion"), on the part's printed wording;
   - Environmental Science: "Hence", "use/using your answer/value/calculation", "your answer to
     04.2", "calculated in 04.3";
   - both: a scheme note that allows follow-through or error carried forward from a named
     earlier part ("FT their (a)", "ECF from 04.2").
2. Material printed between parts that appears in no unit's crop or stem (a table, a figure,
   a lead-in) is cropped and shown as `context.intros` ("Question 4, printed before 04.4") for
   that part and every later part of the question. Answer lines, page furniture and "Do not
   write outside the box" are ignored.
3. A part that names a Table or Figure printed in another part's stem or before an earlier part
   ("Using Tables 3 and 4") gets that region as an intro when its own stem and crop do not show it.
4. Stems with no printed content (only an answer line) are removed.
6. Environmental Science units whose scheme prints a single specification section that disagrees
   with the keyword-inferred tag take that section (ENV_TAGS; 3.1 living environment L1, 3.2.1
   atmosphere P1, 3.2.2-3.2.5 P2, 3.3 E1, 3.4 O1, 3.5 B1, 3.6 S1, 3.7 S2). Units citing 3.4.3 or
   several sections are left as they are.
5. Environmental Science scheme crops lose a trailing header row of the next page
   ("Qu Part Marking guidance ...") and trailing blank space.

    python3 tools/aqa-alevel/repair.py --sources DIR [--slug aqaalenvsci] [--paper ID] [--dry-run]

DIR holds the downloaded PDFs (tools/aqa-alevel/fetch.py --out DIR 7367 7447), searched
recursively. Then run `python3 tools/assets/compact.py --slug <slug>`. Re-running is harmless.
"""
import argparse, base64, hashlib, json, re, sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa import environmental_tasks  # noqa: E402
from tools.boards.aqa.science_render import render  # noqa: E402
from tools.boards.aqa import further_maths_prompts  # noqa: E402
from tools.boards.aqa.further_maths_review import apply_review  # noqa: E402
from tools.boards.common import table_rows  # noqa: E402
from tools.boards.common.packs import write_pack  # noqa: E402
from tools.ocralevel import maths_between_parts as between  # noqa: E402
from tools.ocralevel.maths_links import deps_for  # noqa: E402

SLUGS = ('aqaalfmath', 'aqaalenvsci')
GAP = 'GAP_'
NAMED = 'NAMED_'
JUNK = re.compile(r'Do not write\s+outside(?:\s+the)?(?:\s+box)?|Turn over(?: for the next question)?|IB/[A-Z]/\S+|\*\d+\*|\.{3,}|_{3,}|'
                  r'Question \d+ continues on the next page|(?:Extra|Additional) (?:answer )?space(?: if required)?|'
                  r'Answer\s*$|\bEND OF QUESTIONS\b|\[\d+ marks?\]|\b\d{1,3}\b|Copyright.*$|Answer space for question.*$', re.I)
SCHEME_HEAD = re.compile(r'^(?:Qu(?:estion)?|Part|Marking|guidance|Comments|Total|marks?|AO|Q|Instructions|Typical|'
                         r'[Ss]olution|\s|\d{1,3})*$')
ENV_ANS = re.compile(r'\b(?:your|the)\s+(?:answers?|values?|results?|calculations?|estimates?|graph)\s+(?:to|from|in|for|of)\s+'
                     r'(?:(?:question|part)\s*)?(\d{2}\.\d{1,2})', re.I)
ENV_CALC = re.compile(r'\b(?:calculated|found|determined|obtained|drawn|plotted)\s+in\s+(?:(?:question|part)\s*)?(\d{2}\.\d{1,2})', re.I)
ENV_PREV = re.compile(r'\bhence\b|\b(?:use|using)\s+your\s+(?:answers?|values?|results?|calculations?|graph|estimate)\b', re.I)
SCHEME_REF = re.compile(r'\b(?:ECF|e\.c\.f\.?|error carried forward|FT|ft|follow[- ]?through)\b[^\n]{0,40}?'
                        r'(\d{2}\.\d{1,2}|\([a-h]\)(?:\s*\([ivx]+\))?)', re.I)
# Ink between parts that is an earlier part's answer page, not context: {(paper_id, label)}.
SKIP_SEGMENTS = {('AQA_7367_2019_JUNE_3D', '8(c)(i)')}  # rotated activity-network answer page for 8(a)/(b)
ENV_TAGS = {  # question_id: (point, printed scheme reference)
    'AQA_7447_2025_JUNE_01_Q01': ('P2', '3.2.2.5'), 'AQA_7447_2025_JUNE_01_Q06_1': ('P1', '3.2.1.1'),
    'AQA_7447_2025_JUNE_01_Q06_3': ('P1', '3.2.1.1, 3.2.1.2'), 'AQA_7447_2025_JUNE_01_Q10_2': ('O1', '3.4.2.1, 3.4.2.2'),
    'AQA_7447_2025_JUNE_02_Q01_1': ('L1', '3.1.1.1'), 'AQA_7447_2025_JUNE_02_Q01_2': ('L1', '3.1.1.1'),
    'AQA_7447_2025_JUNE_02_Q01_3': ('L1', '3.1.1.1'), 'AQA_7447_2025_JUNE_02_Q01_4': ('L1', '3.1.1.1'),
    'AQA_7447_2025_JUNE_02_Q05_1': ('B1', '3.5.2.2'), 'AQA_7447_2025_JUNE_02_Q05_2': ('B1', '3.5.2.2'),
    'AQA_7447_2025_JUNE_02_Q07_2': ('S2', '3.7.2.3'), 'AQA_7447_2025_JUNE_02_Q09_2': ('S2', '3.7.2.1'),
}
NAMED_FIG = re.compile(r'\b(Tables?|Figures?|Fig\.)\s*((?:\d+)(?:\s*(?:,|and|&)\s*\d+)*)', re.I)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_of(doc, regions):
    out = []
    for r in regions:
        pg = doc[r['page'] - 1]
        W, H = pg.rect.width, pg.rect.height
        a, b, c, d = r['bbox']
        out.append(pg.get_text('text', clip=fitz.Rect(a * W, b * H, c * W, d * H)))
    return '\n'.join(out)


INSTRUCTION = re.compile(r'Only one answer per question is allowed.*|For each (?:answer|question) completely fill in.*|'
                         r'If you want to change your answer.*|If you wish to return to an answer.*', re.I | re.S)


def junk(text):
    """True when nothing but page furniture, answer space, choice markers or answering instructions is left."""
    t = INSTRUCTION.sub(' ', JUNK.sub(' ', ' '.join(text.split())))
    if re.match(r'^\s*\d\s*\d?\s*\.\s*\d', t):  # a part's own boxed label: belongs to that part
        return True
    t = re.sub(r'[^A-Za-z0-9\s]', ' ', t)
    words = [w for w in t.split() if len(w) >= 3 and w.upper() != 'OR']
    return len(words) < 2


def key(r):
    return (r['page'], r['bbox'][1])


def label_of(q):
    return q['provenance']['original_parts'][0]


def env_links(units, texts):
    out = {}
    labels = [label_of(q) for q in units]
    for i, q in enumerate(units):
        earlier = labels[:i]
        if not earlier:
            continue
        t = ' '.join(texts[q['question_id']].split())
        hits, why = [], []
        for pat in (ENV_ANS, ENV_CALC):
            for m in pat.finditer(t):
                if m[1] in earlier:
                    hits.append(m[1]); why.append(f'question wording: "{m[0]}"')
        if not hits and (m := ENV_PREV.search(t)):
            hits.append(earlier[-1]); why.append(f'question wording: "{m[0]}"')
        if hits:
            out[labels[i]] = (hits, why)
    return out


def scheme_links(units, stexts):
    out = {}
    labels = [label_of(q) for q in units]
    for i, q in enumerate(units):
        earlier = labels[:i]
        if not earlier or q.get('scheme_scope') != 'part':
            continue
        for m in SCHEME_REF.finditer(stexts[q['question_id']]):
            ref = m[1].replace(' ', '')
            if re.fullmatch(r'\d{2}\.\d{1,2}', ref):
                got = [e for e in earlier if e == ref]
            else:
                qn = re.match(r'\d+', labels[i])[0]
                got = [e for e in earlier if e.replace(' ', '').startswith(qn + ref)]
            if got:
                out.setdefault(labels[i], ([], []))
                out[labels[i]][0].extend(got); out[labels[i]][1].append(f'mark scheme: "{m[0].strip()}"')
    return out


def tail_trim(spages, sdoc, regions):
    out = []
    for r in regions:
        a, top, c, bottom = r['bbox']
        pg = sdoc[r['page'] - 1]
        W, H = pg.rect.width, pg.rect.height
        bl = between.blocks(spages, r['page'], top, bottom)
        while bl:
            words = ' '.join(pg.get_text('text', clip=fitz.Rect(a * W, bl[-1][0] * H - 1, c * W, bl[-1][1] * H + 1)).split())
            if SCHEME_HEAD.fullmatch(words):
                bl.pop()
            else:
                break
        if bl:
            out.append({'page': r['page'], 'bbox': [a, top, c, round(min(bottom, bl[-1][1] + 0.006), 7)]})
    return out


def repair(slug, path, files, dry, report):
    pack = json.loads(path.read_text())
    paper = pack['papers'][0]
    pid = paper['paper_id']
    qs = [q for q in pack['questions'] if not q.get('historical_only')]
    archive = [q for q in pack['questions'] if q.get('historical_only')]
    cat = json.loads((ROOT / 'data' / f'{slug}-assets' / f'{pid}.json').read_text())
    assets = {name: base64.b64decode(e['base64']) for name, e in cat['assets'].items()}
    prefix = f'assets/{slug}/{pid}/'
    qsha, ssha = qs[0]['provenance']['question_source_sha256'], qs[0]['provenance']['scheme_source_sha256']
    qdoc, sdoc = fitz.open(files[qsha]), fitz.open(files[ssha])
    qpages, spages = between.Pages(files[qsha]), between.Pages(files[ssha])
    stats = {'links': 0, 'between': 0, 'named': 0, 'stem_dropped': 0, 'scheme_trim': 0}
    texts = {q['question_id']: text_of(qdoc, q['provenance']['source_regions']) for q in qs}
    stexts = {q['question_id']: ' '.join(text_of(sdoc, q['provenance']['scheme_regions']).split()) for q in qs}
    by_q = {}
    for q in qs:
        by_q.setdefault(q['question_number'], []).append(q)
    for qn, units in by_q.items():
        for u in units:  # strip earlier additions so re-runs rebuild them
            ctx = u.setdefault('context', {})
            ctx['intros'] = [i for i in ctx.get('intros', []) if not Path(i['image_url']).name.startswith((GAP, NAMED))]
            if not ctx['intros']:
                ctx.pop('intros')
            u['provenance'].pop('between_parts_regions', None)
            u['provenance'].pop('named_context', None)
        # 4: empty stems
        for u in units:
            stem = u['context'].get('stem_image_url')
            regs = u['provenance'].get('context_regions') or []
            if stem and regs and junk(text_of(qdoc, regs)) and not any(
                    e - s > 0.012 for r in regs for s, e in between.blocks(qpages, r['page'], r['bbox'][1], r['bbox'][3])):
                u['context'].pop('stem_image_url')
                u['provenance']['context_regions'] = []
                u['provenance']['context_dropped'] = '7 Dec 2026: stem held only an answer line'
                stats['stem_dropped'] += 1
        # 2: material between parts
        covered = []
        for u in units:
            covered += [dict(r, kind='unit', qid=u['question_id']) for r in u['provenance']['source_regions']]
            covered += [dict(r, kind='ctx') for r in u['provenance'].get('context_regions') or []]
        uniq = {}
        for r in covered:
            uniq.setdefault((r['page'], tuple(r['bbox']), r['kind'], r.get('qid')), r)
        covered = sorted(uniq.values(), key=key)
        before = {}
        for a, b in zip(covered, covered[1:]):
            if b['kind'] != 'unit' or b['page'] - a['page'] > 1:
                continue
            if any(c['page'] == b['page'] and c['bbox'][1] <= b['bbox'][1] < c['bbox'][3] and c is not b for c in covered):
                continue
            if b['page'] == a['page'] and b['bbox'][1] <= a['bbox'][3]:
                continue
            segs = []
            if (pid, label_of(next(u for u in units if u['question_id'] == b['qid']))) in SKIP_SEGMENTS:
                continue
            for s in between.band_segments(qpages, a, b, len(qpages.doc)):
                s['text'] = ' '.join(text_of(qdoc, [{'page': s['page'], 'bbox': s['bbox']}]).split())  # question column only
                span = s['bbox'][3] - s['bbox'][1]
                shown = max((min(s['bbox'][3], c['bbox'][3]) - max(s['bbox'][1], c['bbox'][1])
                             for c in covered if c['page'] == s['page']), default=0)
                if not junk(s['text']) and shown < 0.5 * span:  # skip what a stem or crop already shows
                    segs.append(s)
            before.setdefault(b['qid'], []).extend(segs)
        acc = []
        for u in units:
            lab = label_of(u)
            for seg in before.get(u['question_id'], []):
                n = sum(1 for s in acc if s['before'] == lab)
                seg.update(before=lab, label=f'Question {qn}, printed before {lab}',
                           name=f"{GAP}{u['question_id'].split('_Q')[-1]}" + (f'_{n}' if n else ''))
                acc.append(seg)
            if before.get(u['question_id']):
                stats['between'] += 1
            if acc:
                for seg in acc:
                    assets[seg['name'] + '.webp'] = render(qdoc, [{'page': seg['page'], 'bbox': seg['bbox']}])
                u['context'].setdefault('intros', []).extend(
                    {'label': s['label'], 'image_url': prefix + s['name'] + '.webp'} for s in acc)
                u['provenance']['between_parts_regions'] = [
                    {'page': s['page'], 'bbox': s['bbox'], 'before_part': s['before']} for s in acc]
        # 3: named tables and figures
        regions_by_text = []
        for u in units:
            for r in u['provenance'].get('context_regions') or []:
                regions_by_text.append((r, text_of(qdoc, [r])))
        for s in acc:
            regions_by_text.append(({'page': s['page'], 'bbox': s['bbox']}, s['text']))
        for u in units:
            own = text_of(qdoc, (u['provenance'].get('context_regions') or []) + u['provenance']['source_regions'])
            # A diagram annotated in a required earlier part is already
            # presented with the task (e.g. 7367, June 2019 3D, 7(b)(ii)).
            if slug == 'aqaalfmath':
                for prior in u.get('depends_on_question_ids', []):
                    own += '\n' + texts[prior]
            shown = {json.dumps(r, sort_keys=True) for r in u['provenance'].get('context_regions') or []}
            shown |= {json.dumps({'page': s['page'], 'bbox': s['bbox']}, sort_keys=True) for s in acc
                      if s['before'] <= label_of(u)}
            add, why = [], []
            for m in NAMED_FIG.finditer(' '.join(texts[u['question_id']].split())):
                kind = 'Table' if m[1].lower().startswith('table') else 'Figure'
                for num in re.findall(r'\d+', m[2]):
                    cap = re.compile(rf'(?:^|\n)\s*{kind}\s+{num}\s*(?:\n|$)', re.I)
                    if cap.search(own):
                        continue
                    hit = next((r for r, t in regions_by_text if cap.search(t)
                                and json.dumps(r, sort_keys=True) not in shown), None)
                    if hit:
                        add.append((f'{kind} {num}', hit))
                    else:
                        report.append({'question_id': u['question_id'], 'issue': f'{kind} {num} named but not found '
                                       'in any stem or between-part region of this question (may be inside a part crop)'})
            for i, (name, r) in enumerate(add):
                fname = f"{NAMED}{u['question_id'].split('_Q')[-1]}_{i}.webp"
                assets[fname] = render(qdoc, [r])
                u['context'].setdefault('intros', []).insert(0, {'label': f'Question {qn}, {name}', 'image_url': prefix + fname})
                why.append(name)
            if add:
                u['provenance']['named_context'] = why
                stats['named'] += 1
    # 1: dependencies
    for qn, units in by_q.items():
        labels = {label_of(u): u['question_id'] for u in units}
        if slug == 'aqaalfmath':
            found = {k: (v, ['question wording']) for k, v in
                     deps_for([(label_of(u), qn, texts[u['question_id']]) for u in units]).items()}
        else:
            found = env_links(units, texts)
        for k, (v, w) in scheme_links(units, stexts).items():
            found.setdefault(k, ([], []))
            found[k] = (found[k][0] + v, found[k][1] + w)
        for u in units:
            new, why = found.get(label_of(u), ([], []))
            old = u.get('depends_on_question_ids', [])
            merged = [labels[l] for l in labels if labels[l] in set(old) | {labels[n] for n in new if n in labels}
                      and labels[l] != u['question_id']]
            if merged != old:
                u['depends_on_question_ids'] = merged
                u['provenance']['dependency_detected'] = '; '.join(dict.fromkeys(why))
                stats['links'] += 1
    # 6: tags from the scheme's printed specification reference
    for u in qs:
        if u['question_id'] in ENV_TAGS:
            point, ref = ENV_TAGS[u['question_id']]
            new = f'AQA_7447_ENV_{point}'
            if u['primary_spec_points'] != [new]:
                u['primary_spec_points'] = [new]
                u['crossover_spec_points'] = [c for c in u.get('crossover_spec_points', []) if c != new]
                u['provenance'].update(tag_review='model_reviewed', tag_basis=f'mark scheme prints specification reference {ref}')
                u['provenance'].pop('tag_confidence', None)
                stats['retag'] = stats.get('retag', 0) + 1
    # 5: scheme tails
    if slug == 'aqaalenvsci':
        for u in qs:
            regs = u['provenance']['scheme_regions']
            new = tail_trim(spages, sdoc, regs)
            if new and new != regs and sum(r['bbox'][3] - r['bbox'][1] for r in regs) - \
                    sum(r['bbox'][3] - r['bbox'][1] for r in new) > 0.01:
                u['provenance']['scheme_regions'] = new
                u['provenance']['scheme_trimmed'] = '7 Dec 2026: next page header row or trailing space removed'
                assets[Path(u['content']['mark_scheme_image_url']).name] = render(sdoc, new)
                stats['scheme_trim'] += 1
    further_maths_prompts.restore(pid, qs, assets, qdoc, sdoc)
    apply_review(paper["paper_id"], qs)
    qs.extend(archive)
    environmental_tasks.apply(paper, qs, assets, qdoc, sdoc)
    table_rows.apply('aqa-alevel', pid, qs, assets, files[qsha], files[ssha])
    referenced = set()
    for q in qs:
        c = q.get('context', {})
        for k in ('question_image_url', 'mark_scheme_image_url'):
            if q['content'].get(k):
                referenced.add(Path(q['content'][k]).name)
        for k in ('stem_image_url', 'full_question_image_url', 'full_scheme_image_url'):
            if c.get(k):
                referenced.add(Path(c[k]).name)
        for i in c.get('intros', []):
            referenced.add(Path(i['image_url']).name)
    assets = {k: v for k, v in assets.items() if k in referenced}
    if not dry:
        write_pack(slug, paper, qs, {prefix + k: v for k, v in assets.items()})
    return stats


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--slug', action='append', choices=SLUGS)
    cli.add_argument('--paper', action='append')
    cli.add_argument('--dry-run', action='store_true')
    cli.add_argument('--report', type=Path)
    args = cli.parse_args()
    files = {sha(p): str(p) for p in args.sources.rglob('*') if p.suffix.lower() == '.pdf'}
    grand, report = {}, []
    for slug in args.slug or SLUGS:
        for path in sorted((ROOT / 'data/packs' / slug).glob('*.json')):
            if args.paper and path.stem not in args.paper:
                continue
            stats = repair(slug, path, files, args.dry_run, report)
            print(path.stem, stats)
            for k, v in stats.items():
                grand[k] = grand.get(k, 0) + v
    print('total', grand)
    if args.report:
        args.report.write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    sys.exit(main())
