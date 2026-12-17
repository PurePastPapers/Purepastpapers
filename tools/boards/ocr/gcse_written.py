#!/usr/bin/env python3
"""OCR GCSE (and FSMQ) written subjects: paper catalogues plus interactive question banks.

  python3 tools/boards/ocr/gcse_written.py discover CODE ...            # OCR assessment page -> resources json
  python3 tools/boards/ocr/gcse_written.py build --sources DIR CODE ...  # fetch PDFs, catalogue, packs, ledger

Subjects live in gcse_written_quals.json. Discovery reads the public assessment page (series come
from the h4 ids, so tier sub-headings are kept). Every live paper becomes a catalogue row with its
official links. A paper also gets a practice pack when its printed tariffs (OCR's fmaths parser)
add up to the printed total on the cover and every scored part is found, in order, in the
landscape mark-scheme tables; otherwise it stays link-only and the reason goes in the ledger.
Parts are tagged to the paper's component (no topic-level tagging yet).
"""
import argparse
import concurrent.futures
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.science_render import render  # noqa: E402
from tools.boards.common.packs import write_json, write_pack  # noqa: E402
from tools.boards.ocr.discover import BASE, HREF, clean, kind_of, public_url, retrieve  # noqa: E402
import tools.boards.ocr.fmaths as fm  # noqa: E402
from tools.boards.ocr.fmaths import (LABEL, MARK, ROMAN, Location, content_bounds, extract_questions,  # noqa: E402
                                     repair_prompt_geometry, rows, scheme_tables)

# GCSE papers print part labels in the question-number column, and (i) after (a) is a sub-part.
# These two replace the A-level heuristics for this process only.

def prompt_events(document, pages):
    next_question = 1
    previous_x = None
    bounds = {}
    events = []
    for index in pages:
        page = document[index]
        if (bounds_on_page := content_bounds(page)) is None:
            continue
        bounds[index] = bounds_on_page
        for row in rows(page):
            if not bounds_on_page[0] <= row.y < bounds_on_page[1]:
                continue
            words = row.words
            first = words[0]
            if first[4].rstrip('*') == str(next_question) and 29 < first[0] < 64:
                if previous_x is None or abs(previous_x - first[0]) < 9:
                    x = first[0]
                    if len(words) > 1 or abs(x - (previous_x or x)) < 2:
                        previous_x = x
                        events.append((Location(index, first[1]), 'q', str(next_question), first[3]))
                        next_question += 1
                        words = words[1:]
            if previous_x is not None and words:
                for i, word in enumerate(words[:4]):
                    token = word[4].rstrip('*')
                    labels = LABEL.findall(token)
                    if labels and not all(re.fullmatch(r'[a-h]|i{1,3}|iv|vi{0,3}|ix|x', lb) for lb in labels):
                        break
                    if not labels or ''.join(f'({label})' for label in labels) != token or word[0] > previous_x + 91:
                        break
                    if word[0] >= previous_x - 3:
                        events.append((Location(index, word[1]), 'label', (labels, word[0]-previous_x, i), word[3]))
            for word in words:
                if word[2] >= page.rect.width * 0.852 and (match := MARK.fullmatch(word[4])):
                    spag = re.search(r'grammar|spelling|SPaG|specialist terminology', row.text, re.I)
                    last = next((e for e in reversed(events) if e[1] != 'label'), None)
                    if spag and last and last[1] == 'marks' and last[0].page == index and word[1] - last[0].y < 70:
                        events[events.index(last)] = (last[0], 'marks', last[2] + int(match[1]), word[3])
                    else:
                        events.append((Location(index, word[1]), 'marks', int(match[1]), word[3]))
    return events, bounds


def part_path(labels, x, i, active):
    if len(labels) > 1 or i:
        return (*active, *labels)
    token = labels[0]
    if token in ROMAN and active and active[0] not in ROMAN and not (token == 'i' and active[-1] == 'h'):
        return (active[0], token)
    return (token,)


fm.prompt_events, fm.part_path = prompt_events, part_path

QUALS = json.loads((Path(__file__).with_name('gcse_written_quals.json')).read_text())
AUDIT = ROOT / 'docs/audits/ocr-gcse-written'
ELEMENTS = re.compile(r'<h([34])\b([^>]*)>(.*?)</h\1>|<li\b[^>]*>(.*?)</li>', re.S | re.I)


def assessment_url(code):
    return f"{BASE}/qualifications/{QUALS[code]['page']}/assessment/"


def page_entries(page):
    section = series = None
    for level, attrs, heading, li in ELEMENTS.findall(page):
        if level == '3':
            title = clean(heading).lower()
            section = 'live' if 'question papers' in title else 'sample' if 'sample' in title else None
            series = 'Sample' if section == 'sample' else None
        elif level == '4':
            match = re.search(r'id="[^"]*?(\d{4})-(june|november)-series', attrs)
            series = ((int(match[1]), match[2].title()) if section == 'live' and match
                      else 'Sample' if section == 'sample' else None)
        elif series and (link := HREF.search(li)):
            url = urljoin(BASE, html.unescape(link[1]))
            try:
                public_url(url, pdf=True)
            except ValueError:
                continue
            yield series, clean(li), url


def discover(code):
    qual = QUALS[code]
    page = retrieve(assessment_url(code))[0].decode('utf-8', 'replace')
    found = {}
    for series, label, url in page_entries(page):
        kind = kind_of(label, series)
        if kind not in ('question_paper', 'mark_scheme', 'examiner_report', 'insert', 'data_sheet'):
            continue
        if qual.get('single_component'):
            comp = qual['single_component']
        else:
            match = re.search(rf'\b{code}\s*/\s*(\d{{2}})\b(?!\s*/)', label)
            if not match:
                continue
            comp = match[1]
        key = 'SAMPLE' if series == 'Sample' else f'{series[0]}_{series[1].upper()}'
        docs = found.setdefault((key, comp), {})
        docs.setdefault(kind, {'label': label, 'url': url})
        if kind == 'question_paper' and series != 'Sample':
            docs['question_paper'].setdefault('title', re.sub(r'^Question paper\s*-\s*|\s*' + code + r'.*$', '', label).strip())
    rows = []
    for (key, comp), docs in sorted(found.items()):
        if 'question_paper' not in docs:
            continue
        rows.append({'series_key': key, 'component': comp, **docs})
    write_json(AUDIT / f'{code}-resources.json', {'qualification': code, 'assessment_url': assessment_url(code),
                                                   'papers': rows})
    print(code, len(rows), 'papers listed')
    return rows


def fetch(url, target):
    if not target.exists():
        data, _ = retrieve(url, pdf=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return target


def local(sources, code, url):
    return sources / code / urlparse(url).path.rsplit('/', 1)[-1]


COVER_MARKS = re.compile(r'total (?:number of )?marks? (?:for this paper )?is (\d+)', re.I)
HOURS = re.compile(r'(\d+)\s*hours?(?:\s*(?:and\s*)?(\d+)\s*min)?|(\d+)\s*minutes', re.I)


def cover(path):
    with fitz.open(path) as pdf:
        text = ' '.join(pdf[i].get_text() for i in range(min(2, len(pdf))))
    text = ' '.join(text.split())
    marks = COVER_MARKS.search(text)
    time = re.search(r'Time allowed:?\s*([^A-Z]{0,40})', text) or re.search(r'Duration:?\s*([^A-Z]{0,40})', text)
    minutes = None
    if time and (m := HOURS.search(time[1])):
        minutes = int(m[3]) if m[3] else int(m[1]) * 60 + int(m[2] or 0)
    return (int(marks[1]) if marks else None), minutes


def mcq_keys(pdf):
    """Section A keys printed as 'Question | Key (or Answer) | ...' rows: number then a single letter."""
    keys = {}
    for page in pdf:
        layout = list(rows(page))
        header = next((r for r in layout if re.match(r'Question\s+(?:Key|Answer|Correct)', r.text)), None)
        if header is None:
            continue
        for r in layout:
            if r.y > header.y and (m := re.match(r'^(\d{1,2})\s+([A-D])(?:\s|$)', r.text)):
                keys.setdefault(m[1], m[2])
    return keys


REF = re.compile(r'^(\d{1,2})?\s*((?:\([a-z]{1,4}\)\s*)*)$')
STOP = re.compile(r'Assessment Objectives? \(?AO\)? (?:grid|weighting)|AO grid|Summary of updates|^APPENDIX|^Appendix|OCR \(Oxford Cambridge and RSA Examinations\)', re.M)


def find_schemes(pdf, units, skip=()):
    """Find each part's band in the scheme tables: printed references, matched strictly in paper order."""
    order = [(u['question'], u['part']) for u in units if (u['question'], u['part']) not in skip]
    anchors, pointer, current = [], 0, None
    pages = []
    for index, page in enumerate(pdf):
        text = page.get_text()
        if anchors and STOP.search(text):
            break
        w, h = page.rect.width, page.rect.height
        words = page.get_text('words')
        foot = [x[1] for x in words if x[1] > h - 70 and ('©' in x[4] or re.fullmatch(r'\d{1,3}', x[4]))]
        bottom = min(foot, default=h - 30) - 2
        layout = [r for r in rows(page) if 45 < r.y < bottom]
        top = 45
        if layout and re.match(r'Question\b', layout[0].text):
            top = layout[0].end + 1
        pages.append((index, top, bottom, w))
        for r in layout:
            lead = []
            for x in r.words:
                t = x[4].rstrip('*')
                if x[0] < 115 and re.fullmatch(r'[a-h]|i{1,3}|iv|vi?', t):
                    t = f'({t})'
                if x[0] < 140 and (re.fullmatch(r'\d{1,2}', t) and not lead or re.fullmatch(r'(?:\([a-z]{1,4}\))+', t)):
                    lead.append(t)
                else:
                    break
            left = ' '.join(lead)
            m = REF.match(left) if left else None
            if not m or not (m[1] or m[2]):
                continue
            number = m[1] or (current[0] if current else None)
            label = ''.join(m[2].split())
            if number is None:
                continue
            ref = (number, label)
            if not m[1] and current and current[0] == number:  # '(ii)' under '21 (d)'
                letter = re.match(r'\([a-z]\)', current[1] or '')
                if label in ('(i)', '(ii)', '(iii)', '(iv)', '(v)', '(vi)') and letter:
                    ref = (number, letter[0] + label)
            if ref == current:
                continue
            candidates = [k for k in order[pointer:pointer + 4] if k == ref or (k[0] == ref[0] and ref[1] and k[1].startswith(ref[1]))]
            if not candidates:
                continue
            target = candidates[0]
            # A lone number in the answer column can be a denominator
            # (J560/01 November 2023, Q3). It must not advance over
            # intervening rows. Keep indented subpart labels and the
            # expected next row in layouts with a wider number column.
            if m[1] and not label and r.words[0][0] >= 115 and target != order[pointer]:
                continue
            pointer = order.index(target, pointer) + 1
            anchors.append((index, r.y - 3, target))
            current = ref if ref == target else target
    bands = {}
    info = {p[0]: p for p in pages}
    last_page = pages[-1][0] if pages else 0
    for i, (page, y, ref) in enumerate(anchors):
        end_page, end_y = (anchors[i + 1][0], anchors[i + 1][1]) if i + 1 < len(anchors) else (min(page + 2, last_page), None)
        regions = []
        for p in range(page, end_page + 1):
            _, top, bottom, w = info[p]
            y0 = y if p == page else top
            y1 = end_y if (p == end_page and end_y is not None) else bottom
            if end_y is None and p != page and (top <= 45 or STOP.search(pdf[p].get_text())):
                break  # the last part only runs on to pages that repeat the table header
            if y1 > y0 + 4:
                regions.append({'page': p + 1, 'bbox': [36, y0, w - 36, y1]})
        if regions:
            bands.setdefault(ref, []).extend(regions)
    return bands


def inked(pdf, region, minimum=3):
    page = pdf[region['page'] - 1]
    clip = fitz.Rect(region['bbox'])
    words = [w for w in page.get_text('words', clip=clip) if not re.fullmatch(r'[.\u2026_\-–]+|Turn|over|©.*|OCR', w[4])]
    if len(words) >= minimum:
        return True
    return any(fitz.Rect(i['bbox']).intersects(clip) for i in page.get_image_info())


def difficulty(marks):
    return 'easy' if marks <= 2 else 'medium' if marks <= 5 else 'hard'


def paper_meta(code, row):
    qual = QUALS[code]
    key, comp = row['series_key'], row['component']
    if key == 'SAMPLE':
        year, series = None, 'Sample'
    else:
        year, season = key.split('_')
        year, series = int(year), season.title()
    when = 'Official specimen' if year is None else f'{series} {year}'
    name = qual.get('paper_names', {}).get(comp) or row['question_paper'].get('title') or f'Component {comp}'
    tier = None
    if qual.get('tiered'):
        tier = 'Higher' if 'Higher' in name else 'Foundation'
    return {
        'paper_id': f'OCR_{code}_{key}_{comp}', 'paper_type': 'real_past_paper', 'subject_id': qual['sid'],
        'board': 'OCR', 'level': 'GCSE', 'subject': qual['subject'], 'spec_code': code, 'qualification_code': code,
        'is_sample': False, 'is_official_sample': year is None, 'is_as': False, 'year': year, 'series': series,
        'paper_code': comp, 'official_paper_code': f'{code}/{comp}', 'tier': tier, 'title': f'{when} · {name}',
        'total_marks': None, 'duration_minutes': None, 'resources_only': True, 'catalogue_verified': True,
        'question_ids': [], 'full_paper_pdf_url': row['question_paper']['url'],
        'full_mark_scheme_pdf_url': row.get('mark_scheme', {}).get('url'),
        'official_source_url': assessment_url(code),
        **({'examiner_report_url': row['examiner_report']['url']} if 'examiner_report' in row else {}),
    }


def build_pack(code, paper, row, sources):
    from tools.boards.ocr import reviewed_sections, written_recoveries
    qual = QUALS[code]
    qpath = local(sources, code, row['question_paper']['url'])
    mpath = local(sources, code, row['mark_scheme']['url'])
    pid, slug, total = paper['paper_id'], qual['slug'], paper['total_marks']
    if pid in reviewed_sections.SECTIONS:
        reviewed = reviewed_sections.rebuild(pid, slug, mpath, mpath.parent, qp=qpath, fetch=True)
        updated = reviewed['paper']
        entry = write_pack(slug, updated, reviewed['questions'], reviewed['assets'], repo=ROOT)
        return entry, updated, {'paper_id': pid, 'status': 'published',
                                'units': len(updated['question_ids']), 'marks': updated['total_marks'], 'held': []}
    if not total:
        raise ValueError('no printed total on the cover')
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
        if qdoc[0].get_text().count('[') > 3:
            raise ValueError('cover page carries questions')
        extracted = extract_questions(qdoc, range(1, len(qdoc)), total)
        excluded = [q.number for q in extracted if q.excluded]
        units = [{'question': u.number, 'part': u.label, 'marks': u.marks, 'question_regions': u.regions,
                  'context_regions': u.context, 'text': u.text} for q in extracted for u in q.units]
        known = {(u['question'], u['part']) for u in units}
        keys = mcq_keys(mdoc)
        # Only skip the table row if a one-mark key will actually replace it.
        # A multi-mark row can also start with a letter, e.g. J560/01 June 2025 Q15.
        standalone_keys = {(u['question'], ''): {'key': keys[u['question']]} for u in units
                           if not u['part'] and u['marks'] == 1 and u['question'] in keys}
        schemes = find_schemes(mdoc, units, standalone_keys)
        schemes.update(standalone_keys)
        missing = sorted(known - set(schemes), key=lambda k: (int(k[0]), k[1]))
        if len(missing) > max(1, len(known) // 12):
            raise ValueError(f'{len(missing)}/{len(known)} parts not found in mark scheme: '
                             + ', '.join(n + p for n, p in missing[:6]))
        repair_prompt_geometry(units, qdoc)
        for u in units:
            u['context_regions'] = [r for r in u['context_regions'] if r['bbox'][3] - r['bbox'][1] > 20 and inked(qdoc, r, 5)]
            u['question_regions'] = [r for r in u['question_regions'] if inked(qdoc, r, 1)]
        for key, value in schemes.items():
            if isinstance(value, list):
                schemes[key] = [r for r in value if inked(mdoc, r, 1)]
        qsha = hashlib.sha256(qpath.read_bytes()).hexdigest()
        msha = hashlib.sha256(mpath.read_bytes()).hexdigest()
        crops, questions, held = {}, [], []
        full_regions = {q.number: q.regions for q in extracted}
        written_recoveries.recover(pid, qsha, msha, units, schemes, full_regions, qdoc)

        def crop(doc, regions, name):
            if name not in crops:
                norm = []
                for r in regions:
                    w, h = doc[r['page'] - 1].rect.width, doc[r['page'] - 1].rect.height
                    x0, y0, x1, y1 = r['bbox']
                    norm.append({'page': r['page'], 'bbox': [max(0, x0 / w), max(0, y0 / h), min(1, x1 / w), min(1, y1 / h)]})
                crops[name] = render(doc, norm)
            return f'assets/{slug}/{pid}/{name}'

        insert = row.get('insert')
        point = f"OCR_{code}_COMPONENT_{paper['paper_code']}"
        counter = {}
        for u in units:
            n, label = u['question'], u['part']
            review = u.get('review', {})
            if n in excluded and not review.get('independent'):
                held.append({'label': n + label, 'marks': u['marks'], 'reason': 'OCR removed material for copyright.'})
                continue
            if (n, label) not in schemes or not schemes[(n, label)]:
                held.append({'label': n + label, 'marks': u['marks'], 'reason': 'Mark scheme band not located.'})
                continue
            # Keep every old ID when inserting a previously missed part.
            if review.get('restore'):
                name = review['id']
            else:
                counter[n] = counter.get(n, 0) + 1
                name = f'Q{int(n):02}' + (f'_U{counter[n]:02}' if label else '')
                if review and review['id'] != name:
                    raise ValueError(f'{pid}: reviewed ID changed for {n}{label}')
            qid = f'{pid}_{name}'
            resources = [{'kind': 'question_pdf', 'label': 'Official full question paper (PDF)',
                          'url': f"{row['question_paper']['url']}#page={u['question_regions'][0]['page']}"}]
            if insert:
                resources.append({'kind': 'source_booklet', 'label': 'Official resource booklet (PDF)', 'url': insert['url']})
            ctx = {'official_resources': resources, 'full_question_pdf_url': resources[0]['url'],
                   'full_scheme_pdf_url': row['mark_scheme']['url'], 'official_scheme_required': True}
            if u['context_regions']:
                ctx['stem_image_url'] = crop(qdoc, u['context_regions'], f'{name}_context.webp')
            if label and len(full_regions[n]) <= 3 and not review.get('independent'):
                ctx['full_question_image_url'] = crop(qdoc, full_regions[n], f'Q{int(n):02}_full.webp')
            scheme = schemes[(n, label)]
            if isinstance(scheme, dict):
                scheme_content = {'mark_scheme_html': f"<p>Correct answer: <strong>{scheme['key']}</strong></p>",
                                  'mark_scheme_image_url': ''}
                scheme_regions, scheme_url = [], row['mark_scheme']['url']
            else:
                scheme_content = {'mark_scheme_html': '', 'mark_scheme_image_url': crop(mdoc, scheme, f'{name}_scheme.webp')}
                scheme_regions, scheme_url = scheme, f"{row['mark_scheme']['url']}#page={scheme[0]['page']}"
            record = {
                'question_id': qid, 'subject_id': qual['sid'], 'subject': qual['subject'], 'board': 'OCR',
                'level': 'GCSE', 'spec_code': code, 'qualification_code': code, 'year': paper['year'],
                'series': paper['series'], 'is_as': False, 'is_official_sample': paper['is_official_sample'],
                'paper_id': pid, 'source_type': 'real_past_paper', 'is_sample': False,
                'subject_category': qual['category'], 'component': paper['paper_code'], 'tier': paper['tier'],
                'question_number': n, 'scheme_question_number': n + label, 'marks': u['marks'],
                'estimated_minutes': max(1, round(u['marks'] * (paper['duration_minutes'] or total) / total)),
                'difficulty': difficulty(u['marks']), 'extended_response': u['marks'] >= 6,
                'scheme_scope': 'part' if label else 'full_question',
                'primary_spec_points': [point], 'crossover_spec_points': [],
                'preview_text': ' '.join(u['text'].split())[:160], 'include_in_custom_pool': True,
                'context': ctx,
                'content': {'question_html': '', 'question_image_url': crop(qdoc, u['question_regions'], f'{name}.webp'),
                            **scheme_content},
                'provenance': {'review_status': 'source_verified', 'reviewer_type': 'model', 'tag_review': 'component_only',
                               'difficulty_basis': 'Printed tariff estimate',
                               'question_source_url': resources[0]['url'],
                               'scheme_source_url': scheme_url,
                               'question_source_sha256': qsha, 'scheme_source_sha256': msha,
                               'printed_tariffs': [u['marks']], 'original_parts': [label] if label else [],
                               'source_regions': u['question_regions'], 'context_regions': u['context_regions'],
                               'scheme_regions': scheme_regions, 'part_scheme_check': 'printed_reference_in_order'},
            }
            if label:
                record.update(part_label=label, parent_question_id=f'{pid}_Q{int(n):02}')
            if review.get('restore'):
                record['primary_spec_points'] = review['points']
                record['provenance'].update(reviewer_type='script', part_scheme_check='reviewed_printed_row',
                                            tag_review='source_reviewed', tag_basis='Reviewed printed task and marking criteria')
            if review.get('preview'):
                record['preview_text'] = review['preview']
            if review.get('note'):
                record['scheme_source_note'] = review['note']
            if review.get('requires'):
                record['depends_on_question_ids'] = [pid + '_' + review['requires']]
            questions.append(record)
    if not questions:
        raise ValueError('no publishable parts')
    available = sum(q['marks'] for q in questions)
    pack_paper = {k: v for k, v in paper.items() if k not in ('resources_only', 'catalogue_verified')}
    pack_paper.update(resources_only=False, question_ids=[q['question_id'] for q in questions],
                      question_source_sha256=qsha, scheme_source_sha256=msha)
    if insert:
        pack_paper['insert_pdf_url'] = insert['url']
    if held:
        pack_paper.update(coverage_status='partial', available_marks=available)
    written_recoveries.finalise(pack_paper, questions, held)
    if code in ('J204', 'J205', 'J383', 'J384', 'J560', '6993'):
        from tools.boards.common import table_rows
        table_rows.apply(code.lower(), pid, questions, crops, qpath, mpath)
    entry = write_pack(slug, pack_paper, questions, crops, repo=ROOT)
    return entry, pack_paper, {'paper_id': pid, 'status': 'published', 'units': len(questions),
                               'marks': pack_paper.get('available_marks', available),
                               'held': held}


def spec_tree(code, rows):
    qual, stem = QUALS[code], f'OCR_{code}'
    comps = {}
    for r in rows:
        comps.setdefault(r['paper_code'], r['title'].split(' · ', 1)[1])
    points = [{'id': f'{stem}_COMPONENT_{c}', 'code': c, 'title': t} for c, t in sorted(comps.items())]
    return {'subject_id': qual['sid'], 'title': f"OCR {qual['subject']} ({code})", 'source_url': assessment_url(code),
            'sections': [{'id': f'{stem}_WRITTEN', 'code': '', 'title': 'Written assessment',
                          'topics': [{'id': f'{stem}_COMPONENTS', 'code': '', 'title': 'Paper components',
                                      'points': points}]}]}


def subject_record(code, published, total):
    qual = QUALS[code]
    record = {
        'subject_id': qual['sid'], 'level': 'GCSE', 'subject': qual['subject'], 'board': 'OCR', 'spec_code': code,
        'spec_notes': qual['notes'], 'subject_category': qual['category'], 'category_group': qual['group'],
        'sp_prefix': f'OCR_{code}_COMPONENT', 'id_stem': f'OCR_{code}', 'official_url': assessment_url(code),
        'practice_modes': ['picker', 'timed_test'] if published else [], 'grade_scheme': 'gcse',
        'has_written_exam': True, 'extra_hard': False, 'has_catalogue': True,
        'catalogue_note': f'Official OCR question paper, mark scheme and examiner report links; '
                          f'{published} of {total} papers are split into interactive questions.',
    }
    if qual.get('tiered'):
        record['tiers'] = ['Foundation', 'Higher']
    return record


def build(sources, codes):
    subjects = json.loads((ROOT / 'data/subjects.json').read_text())
    at = {s['subject_id']: i for i, s in enumerate(subjects)}
    index = json.loads((ROOT / 'data/packs/index.json').read_text())
    for code in codes:
        qual = QUALS[code]
        rows = json.loads((AUDIT / f'{code}-resources.json').read_text())['papers']
        rows = [r for r in rows if r['series_key'] != 'SAMPLE' or r.get('mark_scheme', {}).get('url') != r['question_paper']['url']]
        jobs = [(r[k]['url'], local(sources, code, r[k]['url'])) for r in rows
                for k in ('question_paper', 'mark_scheme') if k in r]
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda job: fetch(*job), jobs))
        papers, ledger, published = [], [], 0
        index['packs'] = [e for e in index['packs'] if e['subject_id'] != qual['sid']]
        covers = {id(r): cover(local(sources, code, r['question_paper']['url'])) for r in rows}
        for row in rows:  # a cover the text layer cannot read takes its component's printed values
            if None in covers[id(row)]:
                same = {covers[id(r)] for r in rows if r['component'] == row['component'] and None not in covers[id(r)]}
                if len(same) == 1:
                    covers[id(row)] = same.pop()
        for row in rows:
            paper = paper_meta(code, row)
            paper['total_marks'], paper['duration_minutes'] = covers[id(row)]
            papers.append(paper)
            if 'mark_scheme' not in row:
                ledger.append({'paper_id': paper['paper_id'], 'status': 'catalogue_only', 'reason': 'no public mark scheme'})
                continue
            try:
                entry, pack_paper, result = build_pack(code, paper, row, sources)
            except Exception as error:  # noqa: BLE001 - recorded in the ledger, paper stays link-only
                ledger.append({'paper_id': paper['paper_id'], 'status': 'catalogue_only', 'reason': str(error)[:300]})
                continue
            paper['resources_only'] = False
            for key in ('coverage_status', 'available_marks', 'practice_coverage_note', 'excluded_questions',
                        'insert_pdf_url', 'full_paper_pdf_url',
                        'official_source_url', 'question_source_sha256', 'assessment_resources', 'assessment_note'):
                if key in pack_paper:
                    paper[key] = pack_paper[key]
            index['packs'].append(entry)
            ledger.append(result)
            published += 1
        papers.sort(key=lambda p: (-(p['year'] or 0), p['series'], p['paper_code']))
        sid = qual['sid']
        write_json(ROOT / 'data/papers' / f'{sid}.json', papers)
        questions = ROOT / 'data/questions' / f'{sid}.json'
        if not questions.exists():
            questions.write_text('[]\n')
        write_json(ROOT / 'data/specs' / f'{sid}.json', spec_tree(code, papers))
        record = subject_record(code, published, len(papers))
        if sid in at:
            subjects[at[sid]] = {**subjects[at[sid]], **record}
        else:
            at[sid] = len(subjects)
            subjects.append(record)
        write_json(AUDIT / f'{code}-ledger.json', {'subject_id': sid, 'published': published, 'papers': ledger})
        print(code, sid, f'{published}/{len(papers)} papers published',
              sum(r.get('units', 0) for r in ledger), 'parts', flush=True)
    write_json(ROOT / 'data/packs/index.json', index)
    write_json(ROOT / 'data/subjects.json', subjects)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', choices=('discover', 'build'))
    ap.add_argument('--sources', type=Path)
    ap.add_argument('codes', nargs='+')
    a = ap.parse_args()
    if a.command == 'discover':
        for c in a.codes:
            discover(c)
    else:
        build(a.sources, a.codes)
