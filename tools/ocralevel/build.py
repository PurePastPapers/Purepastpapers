#!/usr/bin/env python3
"""Build OCR A-level question packs from official question papers and mark schemes.

Generic driver for OCR specifications without a bespoke review pipeline:
  python3 -m tools.ocralevel.build tools/ocralevel/<slug>.json --sources DIR [--workers N]

It discovers printed tariffs with the OCR science layout reader (falling back to the
legacy OCR reader), crops each scored unit and its mark-scheme rows, tags each unit
against tools/ocralevel/spec_trees.txt and writes native packs. Papers whose printed
tariffs do not reconcile with the paper total are left as catalogue entries.
"""
import argparse
import concurrent.futures
import json
import re
import warnings
from collections import Counter
from pathlib import Path

warnings.filterwarnings('ignore')


import pypdfium2 as pdfium

from tools.boards.common import table_rows
from tools.boards.common.packs import write_json, write_pack
from tools.boards.ocr.science import asset_name, render, scheme_evidence
from tools.boards.ocr.science_context import dependencies
from tools.boards.ocr.science_layout import digest, question_layout
from tools.chem.extract import extract as legacy_layout

ROOT = Path(__file__).resolve().parents[2]
VERSION = 'ocr-alevel-generic-v1'
TREES = Path(__file__).with_name('spec_trees.txt')


def spec_trees():
    """Parse the topic trees: {code: {'sections': [...], 'components': {comp: [section codes]}}}."""
    trees, active, section = {}, [], None
    for raw in TREES.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith('# ') and not active:
            continue
        if line.startswith('@'):
            active = line[1:].split()
            for code in active:
                trees.setdefault(code, {'sections': [], 'components': {}})
            section = None
        elif line.startswith('# '):
            code, title = line[2:].split(' ', 1)
            section = {'code': code, 'title': title, 'topics': []}
            for c in active:
                trees[c]['sections'].append(section)
        elif line.startswith('- '):
            head, _, keywords = line[2:].partition(': ')
            code, title = head.split(' ', 1)
            section['topics'].append({'code': code, 'title': title,
                                      'keywords': [k.strip() for k in keywords.split(', ') if k.strip()]})
        elif line.startswith('= '):
            comp, *codes = line[2:].split()
            for c in active:
                trees[c]['components'][comp] = codes
    return trees


def ident(text):
    return re.sub(r'[^A-Z0-9]+', '_', text.upper()).strip('_')


def spec_document(config, tree):
    prefix = config['sp_prefix']
    sections = []
    for s in tree['sections']:
        sid = f"{prefix}_{ident(s['code'])}"
        topics = [{'id': f"{prefix}_T{ident(t['code'])}", 'code': t['code'], 'title': t['title'], 'kind': 'topic', 'points': []}
                  for t in s['topics']]
        sections.append({'id': sid, 'code': s['code'], 'title': s['title'], 'topics': topics})
    return {'subject_id': config['subject_id'],
            'title': f"OCR A Level {config['title']} ({config['qualification_code']})",
            'official_source_url': config['qualification_page'],
            'order_status': 'provisional',
            'components': {f"{config['qualification_code']}/{k}": {'title': v['title'], 'marks': v['marks'],
                                                                   'minutes': v['minutes']}
                           for k, v in config['components'].items()},
            'notes': 'Topic-level outline of the OCR specification content used to group past-paper questions. '
                     'Tags are assigned from the printed question and mark scheme wording and are provisional.',
            'sections': sections}


def tagger(config, tree):
    prefix = config['sp_prefix']
    compiled = {}
    for s in tree['sections']:
        for t in s['topics']:
            # Keywords match from a word start, so 'sin' does not fire inside 'using'.
            pattern = '|'.join(f'(?<![A-Za-z])(?:{k})' for k in t['keywords'])
            compiled[f"{prefix}_T{ident(t['code'])}"] = (s['code'], re.compile(pattern, re.I) if pattern else None)

    def tag(component, text, fallback=None, allowed=None):
        allowed = allowed or tree['components'].get(component, ['*'])
        scores = Counter()
        for tid, (section, pattern) in compiled.items():
            if '*' not in allowed and section not in allowed:
                continue
            if pattern:
                scores[tid] = len(pattern.findall(text))
        ranked = [tid for tid, n in scores.most_common() if n > 0]
        if not ranked:
            if fallback:
                return fallback
            first = [tid for tid, (section, _) in compiled.items() if '*' in allowed or section in allowed]
            return [first[0]] if first else [next(iter(compiled))]
        best = scores[ranked[0]]
        return [ranked[0]] + [t for t in ranked[1:3] if scores[t] * 2 >= best]
    return tag


def layouts(path, paper):
    """Yield (candidate, mcq) layouts whose printed tariffs reconcile with the paper total."""
    expected, found = paper['max_marks'], False
    for mcq in (0, 10, 15, 20, 25, 30, 35):
        for numbered in (False, True):
            try:
                c = question_layout(path, mcq, numbered_parts=numbered)
            except Exception:
                continue
            if c['total_marks'] == expected and c['units'] and all(u['regions'] for u in c['units']):
                found = True
                yield c, mcq
    try:
        alt = legacy_layout(path)
    except Exception:
        alt = None
    if alt and alt['total_marks'] == expected and not alt['exceptions']:
        for u in alt['units']:
            u.setdefault('context', [])
        alt.setdefault('context', {})
        found = True
        yield alt, 0
    if not found:
        raise ValueError(f'printed tariffs unresolved for {paper["paper_id"]}')


def key_table_rows(spath, labels):
    """Crop rows of a 'Question | Key' multiple-choice answer table (no marks column)."""
    import fitz
    wanted, result = set(labels), {}
    with fitz.open(spath) as doc:
        for page in doc:
            words = page.get_text('words')
            heads = [w for w in words if w[4].lower() == 'question']
            for head in heads:
                key = next((w for w in words if w[4].lower() in ('key', 'answer') and abs(w[1] - head[1]) < 6
                            and 0 < w[0] - head[2] < 120), None)
                if not key:
                    continue
                nums = [w for w in words if w[4] in wanted and abs(w[0] - head[0]) < 30 and w[1] > head[3]]
                nums.sort(key=lambda w: w[1])
                for i, num in enumerate(nums):
                    letter = next((w for w in words if abs(w[1] - num[1]) < 5 and abs(w[0] - key[0]) < 40
                                   and re.fullmatch(r'[A-D]', w[4])), None)
                    if not letter or num[4] in result:
                        continue
                    top = num[1] - 2
                    bottom = nums[i + 1][1] - 1 if i + 1 < len(nums) else num[3] + 3
                    right = max([w[2] for w in words if abs(w[1] - num[1]) < 5 and w[0] < head[0] + 400] + [letter[2]]) + 6
                    w, h = page.rect.width, page.rect.height
                    result[num[4]] = {'scope': 'unit', 'rows': [{'answer': letter[4], 'marks': '1'}],
                                      'locator': 'printed_multiple_choice_key',
                                      'regions': [{'page': page.number + 1, 'bbox': [
                                          round(max(0, head[0] - 8) / w, 7), round(top / h, 7),
                                          round(min(w, right) / w, 7), round(bottom / h, 7)]}]}
    return result


def layout_with_schemes(qpath, spath, paper):
    error = None
    for candidate, mcq in layouts(qpath, paper):
        labels = [u['label'] for u in candidate['units']]
        if len(set(labels)) != len(labels):
            error = ValueError('duplicate printed labels')
            continue
        try:
            schemes = scheme_evidence(spath, candidate, False, {}, mcq)
        except Exception as e:  # noqa: BLE001
            error = e
            continue
        missing = [l for l in labels if l not in schemes]
        if missing and all(l.isdecimal() for l in missing):
            schemes.update(key_table_rows(spath, missing))
            missing = [l for l in labels if l not in schemes]
        if missing:
            error = ValueError(f'no scheme rows for {missing[:6]}')
            continue
        return candidate, mcq, schemes
    raise error


def resources(paper):
    docs, out = paper['documents'], []
    for key, label in (('insert', 'Official insert / resource booklet'), ('advance_notice', 'Official advance notice article'),
                       ('erratum', 'OCR correction notice')):
        if doc := docs.get(key):
            out.append({'kind': key, 'label': label, 'url': doc['url']})
    if paper.get('data_sheet'):
        out.append({'kind': 'data_sheet', 'label': 'Official data / formulae booklet', 'url': paper['data_sheet']['url']})
    return out


def section_starts(path):
    """(page, top fraction) of each printed 'Section X' heading in the question paper."""
    import fitz
    starts = {}
    with fitz.open(path) as doc:
        for page in doc:
            for block in page.get_text('blocks'):
                match = re.match(r'\s*Section ([A-C])\b', block[4])
                if match and match[1] not in starts:
                    starts[match[1]] = (page.number + 1, block[1] / page.rect.height)
    return starts


def unit_section(unit, starts):
    region = unit['regions'][0]
    position = (region['page'], region['bbox'][1])
    current = None
    for name, start in sorted(starts.items(), key=lambda item: item[1]):
        if position >= start:
            current = name
    return current


def runtime_paper(config, paper, ids):
    docs = paper['documents']
    q = config['qualification_code']
    title = f"{paper['series']} {paper['year']} · A-Level {q}/{paper['component']} {paper['component_title']}"
    return {'paper_id': paper['paper_id'], 'paper_type': 'real_past_paper', 'subject_id': config['subject_id'],
            'board': 'OCR', 'level': 'A-Level', 'subject': config['subject'], 'spec_code': q,
            'qualification_code': q, 'paper_code': paper['component'], 'year': paper['year'],
            'series': paper['series'], 'title': title, 'total_marks': paper['max_marks'],
            'duration_minutes': paper['duration_minutes'], 'is_as': False, 'is_official_sample': False,
            'question_ids': ids, 'full_paper_pdf_url': docs['question_paper']['url'],
            'official_source_url': docs['question_paper']['url'],
            'full_mark_scheme_pdf_url': docs['mark_scheme']['url'],
            **({'examiner_report_url': docs['examiner_report']['url']} if docs.get('examiner_report') else {}),
            **({'insert_url': docs['insert']['url']} if docs.get('insert') else {}),
            **({'erratum_url': docs['erratum']['url']} if docs.get('erratum') else {}),
            **({'data_sheet_url': paper['data_sheet']['url']} if paper.get('data_sheet') else {})}


def build_one(config, paper, sources, tree):
    pid, slug = paper['paper_id'], config['slug']
    docs = paper['documents']
    qpath, spath = sources / docs['question_paper']['file_name'], sources / docs['mark_scheme']['file_name']
    for key, path in (('question_paper', qpath), ('mark_scheme', spath)):
        if digest(path) != docs[key]['sha256']:
            raise ValueError(f'{path.name}: checksum differs from inventory')
    candidate, mcq, schemes = layout_with_schemes(qpath, spath, paper)
    units = candidate['units']
    tag = tagger(config, tree)
    section_map = config.get('section_topics', {}).get(paper['component'])
    starts = section_starts(qpath) if section_map else {}
    ids = {u['label']: f"{pid}_{asset_name(u['label'])}" + ('_W' if '(' not in u['label'] else '') for u in units}
    depends = dependencies(units)
    prefix = f'assets/{slug}/{pid}/'
    assets, records = {}, []
    extra = resources(paper)
    pdfs = {'q': pdfium.PdfDocument(qpath), 's': pdfium.PdfDocument(spath)}
    parent_topics = {}
    try:
        def image(which, name, regions):
            name += '.webp'
            if name not in assets:
                assets[name] = render(pdfs[which], regions)
            return prefix + name

        for u in units:
            label, q = u['label'], u['question']
            ctx_text = ' '.join(candidate['context'].get(k, {}).get('text', '') for k in u.get('context', []))
            answer = ' '.join(row.get('answer', '') for row in schemes[label].get('rows', []))
            text = f"{ctx_text} {u.get('text', '')} {answer}"
            allowed = section_map.get(unit_section(u, starts)) if section_map else None
            primary = tag(paper['component'], text, parent_topics.get(q), allowed)
            parent_topics.setdefault(q, primary[:1])
            intros = []
            for key in u.get('context', []):
                ctx = candidate['context'].get(key)
                if not ctx or not ctx.get('regions'):
                    continue
                if ctx['text'].strip() in (key, key[len(q):]) and len(ctx['regions']) == 1 and \
                        ctx['regions'][0]['bbox'][3] - ctx['regions'][0]['bbox'][1] < .025:
                    continue
                heading = 'Questions ' + key.replace('+', ' and ') if '+' in key else (
                    f'Question {key}' if '(' not in key else f'Part {key}')
                intros.append({'label': heading, 'image_url': image('q', 'CTX_' + asset_name(key.split('+')[0]) +
                                                                   ('_G' if '+' in key else ''), ctx['regions'])})
            scheme = schemes[label]
            scope = 'full_question' if '(' not in label or scheme['scope'] == 'question' else (
                'parent_part' if scheme['scope'] == 'parent' else 'part')
            context = {}
            if intros:
                context['intros'] = intros
            if extra:
                context['official_resources'] = [{k: v for k, v in r.items()} for r in extra]
            r = {'question_id': ids[label], 'parent_question_id': f'{pid}_Q{int(q):02}',
                 'source_type': 'real_past_paper', 'is_sample': False, 'paper_id': pid,
                 'subject_id': config['subject_id'], 'board': 'OCR', 'level': 'A-Level', 'subject': config['subject'],
                 'spec_code': config['qualification_code'], 'qualification_code': config['qualification_code'],
                 'is_as': False, 'is_official_sample': False, 'subject_category': config.get('category', 'STEM'),
                 'year': paper['year'], 'series': paper['series'], 'component': paper['component'],
                 'question_number': q, **({'part_label': label[len(q):]} if '(' in label else {}),
                 'marks': u['marks'],
                 'estimated_minutes': max(1, round(u['marks'] * paper['duration_minutes'] / paper['max_marks'])),
                 'difficulty': 'hard' if u.get('extended_response') or u['marks'] >= 5 else 'medium' if u['marks'] > 1 else 'easy',
                 'primary_spec_points': primary[:1], 'crossover_spec_points': primary[1:],
                 'preview_text': f'Question {label}', 'include_in_custom_pool': True,
                 'extended_response': bool(u.get('extended_response')),
                 **({'question_type': 'multiple_choice'} if int(q) <= mcq else {}),
                 'content': {'question_html': '', 'question_image_url': image('q', asset_name(label), u['regions']),
                             'mark_scheme_html': '',
                             'mark_scheme_image_url': image('s', 'MS_' + asset_name(label), scheme['regions'])},
                 'scheme_scope': scope, 'scheme_question_number': label,
                 **({'scheme_part': label.rsplit('(', 1)[0][len(q):]} if scope == 'parent_part' else {}),
                 'context': context,
                 'provenance': {'review_status': 'auto_extracted',
                                'question_source_sha256': docs['question_paper']['sha256'],
                                'scheme_source_sha256': docs['mark_scheme']['sha256'],
                                'source_regions': u['regions'], 'scheme_regions': scheme['regions'],
                                'original_parts': [label], 'extraction_version': VERSION,
                                'topic_review_status': 'provisional',
                                'difficulty_basis': 'Printed mark tariff',
                                'scheme_locator': scheme.get('locator', 'ruled_table_label')},
                 **({'depends_on_question_ids': [ids[l] for l in depends[label]]} if label in depends else {})}
            records.append(r)
    finally:
        for pdf in pdfs.values():
            pdf.close()
    runtime = runtime_paper(config, paper, [r['question_id'] for r in records])
    table_rows.apply('ocr-alevel', pid, records, assets, qpath, spath)
    entry = write_pack(slug, runtime, records, assets)
    return {'paper_id': pid, 'status': 'built', **entry, 'units': len(records), 'mcq': mcq,
            'marks': sum(r['marks'] for r in records),
            'legacy_scheme_rows': sum(r['provenance']['scheme_locator'] == 'legacy_ocr_table' for r in records)}


def run(job):
    config, paper, sources, tree = job
    try:
        return build_one(config, paper, sources, tree)
    except Exception as error:  # noqa: BLE001 - record and continue
        return {'paper_id': paper['paper_id'], 'status': 'catalogue_only', 'reason': str(error)[:200]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config', type=Path)
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--workers', type=int, default=4)
    cli.add_argument('--paper', action='append')
    args = cli.parse_args()
    config = json.loads(args.config.read_text())
    tree = spec_trees()[config['qualification_code']]
    write_json(ROOT / 'data/specs' / f"{config['subject_id']}.json", spec_document(config, tree))
    data = ROOT / 'data/imports' / config['slug']
    papers = [p for p in json.loads((data / 'inventory.json').read_text())['papers']
              if not p['is_sample'] and {'question_paper', 'mark_scheme'} <= set(p['documents'])
              and (not args.paper or p['paper_id'] in args.paper)]
    jobs = [(config, p, args.sources, tree) for p in papers]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        statuses = list(pool.map(run, jobs))
    merged = {}
    if args.paper and (data / 'build-status.json').exists():
        merged = {s['paper_id']: s for s in json.loads((data / 'build-status.json').read_text())['papers']}
    merged.update({s['paper_id']: s for s in statuses})
    write_json(data / 'build-status.json', {'format': VERSION, 'papers': [merged[k] for k in sorted(merged)]})
    built = [s for s in statuses if s['status'] == 'built']
    print(f"{config['slug']}: {len(built)}/{len(statuses)} papers, {sum(s['units'] for s in built)} units")
    for s in statuses:
        if s['status'] != 'built':
            print('  ', s['paper_id'], s['reason'])


if __name__ == '__main__':
    main()
