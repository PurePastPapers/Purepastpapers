#!/usr/bin/env python3
"""Split the public Cambridge IGCSE French/Drama and OxfordAQA English Language papers into Practice questions.

One scored unit per printed question (Cambridge reading questions keep their lettered items
together, as the board totals them: "[Total : 7]"). A unit runs from the end of the previous
question to its own last tariff, so the passage or rubric printed before a question stays with it.
Mark scheme: the scheme rows for that question number, up to the next question.
French Listening papers are left as whole papers (they need the recording). The 2021 French
specimen schemes print landscape tables sideways on portrait pages: their pages are turned 90
degrees first (pypdf page.rotate(90), saved as <name>-rot90.pdf) so the rows read upright.

Owner rule (9 Dec 2026): every subject added goes into Practice.

    python3 tools/intlcatalogue/build_banks.py --sources /tmp/cie
"""
import argparse, base64, hashlib, json, re, sys
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'gcsemaths'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'igcsehist'))
from render import SourceRenderer  # noqa: E402
import build as HB  # noqa: E402
from build import Doc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CIE = 'https://www.cambridgeinternational.org/Images/'
OXA = 'https://www.oxfordaqa.com/wp-content/uploads/2026/07/'
DRAMA_EXTRACTS = {
    'CIE_0411_2024_JUNE_11': [('Hotel Sorrento', 2), ('Sotoba Komachi', 20)],
    'CIE_0411_SPECIMEN_01': [('Blood Wedding', 2), ('No-Good Friday', 13)],
}
TARIFF = re.compile(r'\[(\d{1,2})(?: marks?)?\]\s*$')
TOTAL = re.compile(r'\[Total\s*:\s*(\d{1,2})\]')

PAPERS = [
    # (slug, subject_id, paper_id, qp, ms, kind)
    ('ciefren', 'CIE_IGCSE_FREN_0520', 'CIE_0520_2024_JUNE_21', 'fr/569568-june-2024-question-paper-21.pdf', 'fr/569563-june-2024-mark-scheme-paper-21.pdf', 'fr_read'),
    ('ciefren', 'CIE_IGCSE_FREN_0520', 'CIE_0520_2024_JUNE_41', 'fr/569569-june-2024-question-paper-41.pdf', 'fr/569564-june-2024-mark-scheme-paper-41.pdf', 'fr_write'),
    ('ciefren', 'CIE_IGCSE_FREN_0520', 'CIE_0520_SPECIMEN_02', 'fr/503347-2021-specimen-paper-2.pdf', 'fr/503318-2021-specimen-paper-2-mark-scheme-rot90.pdf', 'fr_read'),
    ('ciefren', 'CIE_IGCSE_FREN_0520', 'CIE_0520_SPECIMEN_04', 'fr/503349-2021-specimen-paper-4.pdf', 'fr/503321-2021-specimen-paper-4-mark-scheme-rot90.pdf', 'fr_write'),
    ('ciedrama', 'CIE_IGCSE_DRAMA_0411', 'CIE_0411_2024_JUNE_11', 'dr/521278-june-2024-question-paper-11.pdf', 'dr/521276-june-2024-paper-11-mark-scheme.pdf', 'drama'),
    ('ciedrama', 'CIE_IGCSE_DRAMA_0411', 'CIE_0411_SPECIMEN_01', 'dr/554512-2022-speciman-paper-1.pdf', 'dr/554508-2022-specimen-paper-1-mark-scheme.pdf', 'drama'),
    ('oxaqaenglang', 'OXAQA_IGCSE_ENGLANG_9270', 'OXAQA_9270_2021_NOVEMBER_1', 'oaqa/9270-1-question-paper-1-international-gcse-english-language-nov21.pdf',
     'oaqa/9270-1-mark-scheme-paper-1-international-gcse-english-language-nov21.pdf', 'oaqa'),
]


def include_reading_tariffs(regions, tariffs, sizes):
    """Keep part tariffs when they are printed on an answer line at a page break."""
    for region in regions:
        page = region['page']
        height = sizes[page - 1][1]
        bottom = max((row['bottom'] + 4 for row, _ in tariffs if row['page'] + 1 == page),
                     default=0)
        region['bbox'][3] = max(region['bbox'][3], round(min(bottom, height) / height, 6))

def reading_scheme_regions(path, first_page, question_numbers):
    """Crop each ruled Reading table with its header and introductory guidance."""
    regions = {}
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages[first_page:]:
            left, top, right, bottom = page.cropbox
            width, height = right - left, bottom - top
            for table in sorted(page.find_tables(), key=lambda table: table.bbox[1]):
                numbers = set()
                for row in table.extract():
                    label = re.fullmatch(r'(\d+)(?:\([a-z]\))?', (row[0] or '').strip())
                    if label:
                        numbers.add(int(label.group(1)))
                if not numbers:
                    continue
                if len(numbers) != 1:
                    raise ValueError(f'{path.name} page {page.page_number}: mixed Reading scheme questions {sorted(numbers)}')
                number = numbers.pop()
                x0, y0, x1, y1 = table.bbox
                bbox = [max(0, (x0 - left - 3) / width), max(0, (y0 - top - 2) / height),
                        min(1, (x1 - left + 3) / width), min(1, (y1 - top + 2) / height)]
                regions.setdefault(number, []).append({
                    'page': page.page_number,
                    'bbox': [round(coord, 6) for coord in bbox],
                })
    if list(regions) != question_numbers:
        raise ValueError(f'{path.name}: Reading scheme tables cover {list(regions)}, expected {question_numbers}')
    return regions


def qstart(kind, text):
    """The question number a row starts, or None."""
    m = re.match(r'^0\s+([1-9])\s+\S', text) if kind == 'oaqa' else re.match(r'^([1-9]|1[0-9])\s+\S', text)
    return int(m.group(1)) if m else None


def tag(kind, n, prefix):
    if kind == 'fr_read':
        return [f'{prefix}_P_R'], 'Paper 2 Reading'
    if kind == 'fr_write':
        return [f'{prefix}_P_W'], 'Paper 4 Writing'
    if kind == 'drama':
        code = 'A' if n <= 6 else 'B' if n <= 9 else 'C'
        return [f'{prefix}_C1_{code}'], {'A': 'Section A: Play extract', 'B': 'Section B: Play extract', 'C': 'Section C: Devised piece'}[code]
    return ([f'{prefix}_P1_A'], 'Section A: Literary non-fiction') if n <= 5 else ([f'{prefix}_P1_B'], 'Section B: Composition')


def drama_context(paper, question_number):
    if question_number >= 10:
        return {'shared_stem_html': (
            '<p>Use a devised piece you developed and performed. Briefly give its title, '
            'the stimulus you used and the part you played before answering. '
            'Those details help the examiner and carry no marks.</p>'
        )}
    extract_index = 0 if question_number <= 6 else 1
    play, page = DRAMA_EXTRACTS[paper['paper_id']][extract_index]
    resource = next(r for r in paper['assessment_resources'] if r['kind'] == 'insert')
    return {'official_resources': [{
        **resource,
        'url': f"{resource['url']}#page={page}",
        'label': f'Extract {extract_index + 1}: {play} (official pre-release PDF)',
    }]}


def oxford_passage_regions(doc):
    """The passage through line 68, without the four earlier questions."""
    regions = []
    for number in range(1, 5):
        intro = next(i for i, row in enumerate(doc.rows)
                     if re.fullmatch(rf'(?:Now read|Read) lines .+ and answer Question {number}\.', row['text']))
        end = next(i for i in range(intro + 1, len(doc.rows))
                   if doc.rows[i]['text'] == f'Question {number}')
        regions.extend(doc.regions(intro + 1, end - 1))
    return regions


def oxford_question_5_context():
    return {'shared_stem_html': (
        '<p>Question 5 uses the whole passage. The passage starts below (lines 1 to 68) '
        'and continues with the question (lines 69 to 94).</p>'
        '<img data-math-image="assets/oxaqaenglang/OXAQA_9270_2021_NOVEMBER_1/'
        'Passage_lines_1_68.webp" alt="The passage, lines 1 to 68" />'
    )}


def build(slug, sid, pid, qp_rel, ms_rel, kind, sources, catalogue):
    qp, msp = sources / qp_rel, sources / ms_rel
    doc, ms = Doc(qp), Doc(msp)
    keep, HB.FURNITURE = HB.FURNITURE, re.compile(r'(?!)')
    raw = Doc(qp)  # every row, answer lines included: Cambridge prints tariffs at the end of the dotted lines
    HB.FURNITURE = keep
    pos = lambda r: (r['page'], r['top'])
    paper = catalogue[pid]
    prefix = {'ciefren': 'CIE_IGCSE_FREN', 'ciedrama': 'CIE_IGCSE_DRAMA', 'oxaqaenglang': 'OXAQA_IGCSE_ENGLANG'}[slug]
    # question starts (left margin, in order 1, 2, 3 ...)
    starts, want = [], 1
    for i, r in enumerate(doc.rows):
        if r['x0'] < 62 and qstart(kind, r['text']) == want and not re.search(r'\.{8,}$', r['text']):
            starts.append((want, i))
            want += 1
    if not starts:
        raise ValueError(f'{pid}: no questions')
    first = starts[0][1]
    if kind == 'oaqa':  # the passage begins before Question 1
        first = next(i for i, r in enumerate(doc.rows) if r['text'].startswith('In the following passage'))
    # scheme starts
    mstarts, want = {}, 1
    for i, r in enumerate(ms.rows):
        t = r['text']
        if r['x0'] > 90:
            continue
        m = re.match(r'^(?:Q|0\s*)?([1-9]|1[0-9])(?:\(|\s|$)', t)
        if m and int(m.group(1)) == want and not re.match(r'^\d+\s*(marks?|Marks)\b', t):
            mstarts[want] = i
            want += 1
    if kind == 'fr_read':
        if 1 not in mstarts:
            raise ValueError(f'{pid}: no Reading scheme rows')
        reading_regions = reading_scheme_regions(msp, ms.rows[mstarts[1]]['page'], [n for n, _ in starts])
    renderer, srender = SourceRenderer(qp), SourceRenderer(msp)
    root = ROOT / 'assets' / slug / pid
    rel = lambda p: p.relative_to(ROOT).as_posix()
    records, rendered_paths, prev_end = [], [], first - 1
    for k, (n, si) in enumerate(starts):
        nxt = starts[k + 1][1] if k + 1 < len(starts) else len(doc.rows)
        rows = range(max(prev_end + 1, si if k else first), nxt)
        lo, hi = pos(doc.rows[si]), pos(doc.rows[nxt]) if nxt < len(doc.rows) else (10 ** 6, 0)
        span = [r for r in raw.rows if lo <= pos(r) < hi]
        tariffs = [(r, int(TARIFF.search(r['text']).group(1))) for r in span if TARIFF.search(r['text'])]
        totals = [(r, int(TOTAL.search(r['text']).group(1))) for r in span if TOTAL.search(r['text'])]
        last = max([pos(r) for r, _ in tariffs + totals], default=None)
        # the crop ends at the last printed row up to the last tariff (answer lines are left out)
        end = max([j for j in rows if last is None or pos(doc.rows[j]) <= last], default=si)
        if re.match(r'^(Question number|EITHER|OR)\b', doc.rows[end]['text']):
            end -= 1
        choice = bool(re.search(r'question \d\(a\) ou à la question', doc.text(si, min(si + 3, end))))
        marks = totals[-1][1] if totals else (max(m for _, m in tariffs) if choice else sum(m for _, m in tariffs)) if tariffs else None
        start = rows.start
        # Cambridge: start at the question number; rows before it belong to the previous page furniture
        if kind != 'oaqa':
            start = si
        elif n >= 2:
            start = next((j for j in range(prev_end + 1, si) if re.match(r'^(Now|Read)\b', doc.rows[j]['text'])), si)
        regions = doc.regions(start, end, pad_bottom=4)
        if kind == 'fr_read':
            include_reading_tariffs(regions, tariffs, doc.sizes)
        image = root / f'Q{n:02}_U01.webp'
        renderer.render(regions, image)
        rendered_paths.append(image)
        if kind == 'fr_read':
            scheme_regions = reading_regions[n]
        else:
            ms_start = mstarts.get(n)
            if ms_start is None:
                raise ValueError(f'{pid} Q{n}: no scheme rows')
            ms_end = (mstarts.get(n + 1) or len(ms.rows)) - 1
            while ms_end > ms_start and re.match(r'^Question\b', ms.rows[ms_end]['text']):
                ms_end -= 1
            scheme_regions = ms.regions(ms_start - 1 if ms_start and re.match(r'^Question\b', ms.rows[ms_start - 1]['text']) else ms_start, ms_end)
        scheme_image = root / f'Q{n:02}_U01_scheme.webp'
        srender.render(scheme_regions, scheme_image)
        rendered_paths.append(scheme_image)
        points, section = tag(kind, n, prefix)
        text = doc.text(si, end)
        preview = re.sub(r'^\d+\s+', '', text)
        preview = re.sub(r'\.{4,}|\[\d+( marks)?\]|\[Total : \d+\]', ' ', preview)
        preview = re.sub(r'\s+', ' ', preview).strip()[:240]
        context = {}
        if kind == 'drama':
            context = drama_context(paper, n)
        if kind == 'oaqa' and n == 5:
            passage = root / 'Passage_lines_1_68.webp'
            renderer.render(oxford_passage_regions(doc), passage)
            rendered_paths.append(passage)
            context = oxford_question_5_context()
        rec = {'question_id': f'{pid}_Q{n:02}_U01', 'parent_question_id': f'{pid}_Q{n:02}', 'source_type': 'real_past_paper',
               'is_sample': False, 'paper_id': pid, 'subject_id': sid, 'board': paper['board'], 'level': paper['level'],
               'subject': paper['subject'], 'tier': None, 'spec_code': paper['spec_code'], 'qualification_code': paper['spec_code'],
               'is_as': False, 'is_official_sample': paper['is_official_sample'], 'subject_category': {'ciefren': 'Languages', 'ciedrama': 'Creative', 'oxaqaenglang': 'Humanities (Essay)'}[slug],
               'year': paper['year'], 'series': paper['series'], 'component': paper['paper_code'],
               'question_number': str(n), 'marks': marks,
               'section': section,
               'primary_spec_points': points, 'crossover_spec_points': [], 'preview_text': preview,
               'include_in_custom_pool': True,
               'content': {'question_html': '', 'question_image_url': rel(image), 'mark_scheme_html': '', 'mark_scheme_image_url': rel(scheme_image)},
               'scheme_scope': 'whole_question', 'scheme_question_number': str(n), 'context': context,
               'provenance': {'review_status': 'rule_tagged_lead_checked', 'reviewer_type': 'model',
                              'question_source_sha256': hashlib.sha256(qp.read_bytes()).hexdigest(),
                              'scheme_source_sha256': hashlib.sha256(msp.read_bytes()).hexdigest(),
                              'question_page_offset': 0, 'scheme_page_offset': 0, 'source_regions': regions, 'scheme_regions': scheme_regions,
                              'original_parts': [''], 'original_tariff_indices': [0], 'context_basis': 'shared_stem' if context else 'independent',
                              'extraction_version': 'intl-banks-v1'}}
        records.append(rec)
        prev_end = end
    unknown = [r for r in records if r['marks'] is None]
    if len(unknown) == 1 and kind.startswith('fr_'):
        unknown[0]['marks'] = paper['total_marks'] - sum(r['marks'] for r in records if r['marks'] is not None)
        unknown[0]['provenance']['marks_basis'] = 'paper total minus the other questions (tariff not in the text layer)'
    elif unknown:
        raise ValueError(f'{pid}: no tariff for {[r["question_number"] for r in unknown]}')
    for r in records:
        m = r['marks']
        r['estimated_minutes'] = max(1, round(m * paper['duration_minutes'] / paper['total_marks']))
        r['difficulty'] = 'easy' if m <= 5 else 'medium' if m <= 12 else 'hard'
        r['extended_response'] = m >= 12
    ids = {int(r['question_number']): r['question_id'] for r in records}
    groups, choose = [], []
    if kind == 'drama':
        groups, choose = [[[ids[8]], [ids[9]]]], [1]
    if kind == 'oaqa':
        groups, choose = [[[ids[6]], [ids[7]], [ids[8]]]], [1]
    optional = {i for g in groups for o in g for i in o}
    total = sum(r['marks'] for r in records if r['question_id'] not in optional) + \
        sum(max(r['marks'] for r in records if r['question_id'] in [i for o in g for i in o]) for g in groups)
    if total != paper['total_marks']:
        raise ValueError(f'{pid}: units add to {total}, paper prints {paper["total_marks"]}: {[(r["question_number"], r["marks"]) for r in records]}')
    runtime = {k: v for k, v in paper.items() if k not in ('catalogue_verified', 'resources_only', 'is_sample')}
    runtime['question_ids'] = [r['question_id'] for r in records]
    if groups:
        runtime['choice_groups'], runtime['choice_choose'] = groups, choose
        runtime['choice_note'] = ('Section B: answer Question 7 and one other question.' if kind == 'drama'
                                  else 'Section B: answer one question.')
    if kind == 'fr_write':
        runtime['choice_note'] = 'Question 3: answer (a) or (b).'
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tools.boards.common import stimulus_review
    stimulus_review.apply(runtime, records)
    pack = {'pack_id': pid.lower(), 'papers': [runtime], 'questions': records}
    out = ROOT / 'data/packs' / slug / f'{pid}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + '\n')
    # lossless catalogue of this paper's crops
    assets = {}
    for p in sorted(rendered_paths):
        data = p.read_bytes()
        assets[p.name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}
    cat = ROOT / 'data' / f'{slug}-assets' / f'{pid}.json'
    cat.parent.mkdir(parents=True, exist_ok=True)
    cat.write_text(json.dumps({'format': 'lossless-webp-catalogue-v1', 'paper_id': pid, 'assets': assets}, separators=(',', ':')) + '\n')
    return pid, len(records), total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sources', type=Path, required=True)
    a = ap.parse_args()
    catalogue = {}
    for f in (ROOT / 'data/papers').glob('*.json'):
        if f.stem.startswith(('CIE_', 'OXAQA_')):
            for p in json.loads(f.read_text()):
                catalogue[p['paper_id']] = p
    built, packs = set(), []
    for args in PAPERS:
        pid, n, total = build(*args, a.sources, catalogue)
        built.add(pid)
        packs.append({'file': f'{args[0]}/{pid}.json', 'subject_id': args[1]})
        print(pid, n, 'questions,', total, 'marks')
    for f in (ROOT / 'data/papers').glob('*.json'):  # built papers now come from their packs
        if f.stem.startswith(('CIE_', 'OXAQA_')):
            rows = json.loads(f.read_text())
            f.write_text(json.dumps([p for p in rows if p['paper_id'] not in built], ensure_ascii=False, indent=2) + '\n')
    frag = ROOT / 'data/imports/intlcatalogue/pack-index-fragment.json'
    frag.write_text(json.dumps({'packs': packs}, indent=1) + '\n')


if __name__ == '__main__':
    main()
