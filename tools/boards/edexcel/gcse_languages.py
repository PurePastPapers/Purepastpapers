#!/usr/bin/env python3
"""Build Edexcel GCSE language catalogues and practice packs from public Pearson sources.

Covers French 1FR1 and German 1GN1 (2024 specifications, public sample assessment
materials) and Italian 1IN0, Chinese 1CN0, Arabic 1AA0 and Urdu 1UR0 (2017
specifications, public past papers).

  python3 tools/boards/edexcel/gcse_languages.py fetch   # snapshot Pearson listings
  python3 tools/boards/edexcel/gcse_languages.py build --cache /tmp/edx-lang [--only 1IN0]
  python3 tools/boards/edexcel/gcse_languages.py listening-zip-guidance  # metadata only

Questions are cut at Pearson's printed "(Total for Question N = M marks)" lines,
so every unit carries the board's own tariff. Mark-scheme crops start at the row
for the question number and stop at the next question's row. Listening units get
the official MP3 with per-question start and end times taken from Pearson's
tracked recording (one track per question after the introduction). The two
reviewed specimen ZIPs instead contain a continuous MP3 and Pearson's timestamp PDF.
"""
import argparse
import io
import json
import re
import subprocess
import sys
import zipfile
from hashlib import sha256
from pathlib import Path
from urllib.parse import quote

import pymupdf as fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/boards/common'))
from packs import write_json, write_pack  # noqa: E402

HOST = 'https://qualifications.pearson.com'
SEARCH = HOST + '/services/pearson/algolia/GET.servlet?'
SOURCES = ROOT / 'data/imports/edexcel-gcse-languages/sources.json'
CREDIT = 'Pearson Education Ltd and its licensors'

SPECS = {
    '1FR1': dict(sid='EDX_GCSE_FREN_1FR1', lang='French', cat='gcse24-french', slug='edxfrench', v2024=True,
                 page='french-2024'),
    '1GN1': dict(sid='EDX_GCSE_GERM_1GN1', lang='German', cat='gcse24-german', slug='edxgerman', v2024=True,
                 page='german-2024'),
    '1IN0': dict(sid='EDX_GCSE_ITAL_1IN0', lang='Italian', cat='gcse17-italian', slug='edxitalian', v2024=False,
                 page='italian-2017'),
    '1CN0': dict(sid='EDX_GCSE_CHIN_1CN0', lang='Chinese', cat='gcse17-chinese', slug='edxchinese', v2024=False,
                 page='chinese-2017'),
    '1AA0': dict(sid='EDX_GCSE_ARAB_1AA0', lang='Arabic', cat='gcse17-arabic', slug='edxarabic', v2024=False,
                 page='arabic-2017'),
    '1UR0': dict(sid='EDX_GCSE_URDU_1UR0', lang='Urdu', cat='gcse17-urdu', slug='edxurdu', v2024=False,
                 page='urdu-2017'),
}
# Paper number -> skill, per specification generation.
SKILLS = {
    False: {1: 'Listening', 2: 'Speaking', 3: 'Reading', 4: 'Writing'},
    True: {1: 'Speaking', 2: 'Listening', 3: 'Reading', 4: 'Writing'},
}
SKILL_TITLES = {
    'Listening': 'Listening and understanding', 'Speaking': 'Speaking',
    'Reading': 'Reading and understanding', 'Writing': 'Writing',
}
SERIES_ORDER = {'June': 6, 'November': 11}
TOTAL = re.compile(r'\(\s*Total\s+for\s+Question\s+(\d{1,2})\s*=\s*(\d{1,2})\s*marks?\s*\)', re.I)
OPTION = re.compile(r'If you (?:answer|choose) Question\s*(\d{1,2})\s*\(([a-d])\)', re.I)
FILLER = re.compile(r'^[\s.•…_·\-]*$|^(?:BLANK PAGE|DO NOT WRITE|Turn over|TOTAL FOR (?:SECTION|PAPER)|'
                    r'QUESTION \d+ BEGINS|\*[A-Z0-9]+\*)', re.I)
TRANSLATION = re.compile(r'translat|tradu|übersetz|翻译|翻譯|ترجم', re.I)


LISTENING_END_NOTICE = (
    'Follow Pearson’s recording to the end, even if the site timer reaches zero. '
    'You can keep editing your answers and choose Finish when the recording ends.'
)
LISTENING_READING_NOTE = 'Includes five minutes of reading time.'


# Cues from the timing PDFs enclosed in these exact Pearson ZIPs. Single
# cues are question-title starts so listeners keep all plays and pauses.
VERIFIED_LISTENING_ZIPS = {
    'EDX_1FR1_SAMPLE_1_2F': {
        'slug': 'edxfrench',
        'zip': HOST + '/content/dam/pdf/GCSE/French/2024/specification-and-sample-assessments/'
                      'gcse-french-paper-2-listening-foundation-audio-recording.zip',
        # GCSE_French_Paper_2_Listening_Foundation_audio_timestamps.pdf (v2.0)
        'first_title': 'Shopping',
        'cues': (
            '6:15', '8:06', '9:37', '12:03', '13:41', '15:47', '18:06', '20:21', '23:45', '26:32',
            '30:05 for 11(a) and 32:11 for 11(b)',
            '34:58 for the dictation instructions. The instructions and example for sentences 1–3 begin at 35:41. '
            'For sentences 4–6, they begin at 39:55',
        ),
    },
    'EDX_1GN1_SAMPLE_1_2H': {
        'slug': 'edxgerman',
        'zip': HOST + '/content/dam/pdf/GCSE/German/2024/specification-and-sample-assessments/'
                      'gcse-german-paper-2-listening-higher-audio-recording.zip',
        # GCSE German_Paper 2_Listening transcript_timestamps_Higher.pdf (v2.0)
        'first_title': 'Holiday destination',
        'cues': (
            '6:15', '8:40', '12:44', '16:08', '19:35', '24:02', '27:01',
            '33:00 for 8(a) and 36:57 for 8(b)',
            '40:48 for 9(a) and 44:42 for 9(b)',
            '48:56 for the dictation instructions. The instructions and example for sentences 1–2 begin at 49:44. '
            'For sentences 3–6, they begin at 53:10',
        ),
    },
}


def set_zip_listening_guidance(question, zip_url):
    verified = VERIFIED_LISTENING_ZIPS.get(question['paper_id'])
    if verified is None:
        question['content']['question_html'] = (
            '<p>Open the recording in Pearson’s ZIP. If a timing guide is provided, use it to find this question.</p>'
        )
        return
    if zip_url != verified['zip']:
        raise ValueError(f"{question['paper_id']}: ZIP URL does not match the reviewed timing guide")
    number = int(question['question_number'])
    if not 1 <= number <= len(verified['cues']):
        raise ValueError(f"{question['paper_id']}: no verified cue for question {number}")
    guidance = f"Open the MP3 in Pearson’s ZIP. Seek to {verified['cues'][number - 1]}."
    if number == 1:
        question['preview_text'] = f"{question['tier']} listening · Question 1: {verified['first_title']}"
        guidance += f' For a full-paper sitting, play from 0:00. {LISTENING_END_NOTICE}'
    question['content']['question_html'] = f'<p>{guidance}</p>'


def update_zip_listening_packs():
    # Apply the same wording as the full builder without touching source files
    # or rendering crops again.
    for paper_id, verified in VERIFIED_LISTENING_ZIPS.items():
        path = ROOT / 'data/packs' / verified['slug'] / f'{paper_id}.json'
        pack = json.loads(path.read_text())
        paper, = pack['papers']
        if paper['paper_id'] != paper_id or not any(
            link['url'] == verified['zip'] for link in paper.get('assessment_resources', [])
        ):
            raise ValueError(f'{paper_id}: pack does not contain the reviewed paper and recording')
        paper['duration_note'] = f'{LISTENING_READING_NOTE} {LISTENING_END_NOTICE}'
        questions = pack['questions']
        expected = [f'{paper_id}_Q{number:02d}' for number in range(1, len(verified['cues']) + 1)]
        if [question['question_id'] for question in questions] != expected:
            raise ValueError(f'{paper_id}: question IDs do not match the reviewed timing guide')
        for question in questions:
            downloads = [link['url'] for link in question['context']['official_resources']
                         if link['kind'] == 'recording_download']
            if downloads != [verified['zip']]:
                raise ValueError(f"{question['question_id']}: expected the exact reviewed ZIP")
            set_zip_listening_guidance(question, downloads[0])
        write_json(path, pack)


def norm(text):
    return ' '.join(text.split())


def curl(url, target=None, timeout=300):
    args = ['curl', '-sS', '-L', '--fail', '--max-time', str(timeout)]
    if target:
        args += ['-o', str(target)]
    return subprocess.run(args + [url], capture_output=True, check=True).stdout


# ----------------------------------------------------------------------------- listings

def cats(record, prefix):
    return [c.split('/', 1)[1] for c in record.get('category', []) if c.startswith(f'Pearson-UK:{prefix}/')]


def fetch():
    out = {}
    for code, spec in SPECS.items():
        url = SEARCH + 'fq=' + quote(f'category:"Pearson-UK:Specification-Code/{spec["cat"]}"')
        records = json.loads(curl(url, timeout=120))['searchResults']['algoliaRecords']
        keep = []
        for r in records:
            link = r.get('url', '')
            if not link.startswith('/content/dam/') or '/secure/' in link or r.get('gating'):
                continue
            keep.append({'title': norm(r.get('title', '')), 'url': HOST + quote(link, safe='/:()_-.'),
                         'types': cats(r, 'Document-Type'), 'series': cats(r, 'Exam-Series')})
        out[code] = sorted(keep, key=lambda r: r['url'])
        print(code, len(keep), 'public records')
    write_json(SOURCES, out)


def paper_of(title):
    m = re.search(r'Paper\s*(\d)\s*:?\s*([FH])\b', title, re.I) or re.search(r'\b(\d)([FH])\b', title)
    return f'{m[1]}{m[2].upper()}' if m else None


def classify(code, records):
    """Return {(series_key, paper): {kind: url}} for one specification."""
    spec = SPECS[code]
    out = {}
    for r in records:
        title, types = r['title'], set(r['types'])
        if spec['v2024']:
            if 'Sample-assessment-material' not in types:
                continue
            m = re.match(r'Paper (\d): [^,]+, (Foundation|Higher)', title)
            if not m or '25% extra' in title.lower():
                continue
            key = ('SAMPLE_1', f'{m[1]}{m[2][0]}')
            kind = 'audio_zip' if r['url'].endswith('.zip') else 'collated' if r['url'].endswith('.pdf') else None
        else:
            if not r['series']:
                continue
            sm = re.match(r'(June|November)-(20\d\d)$', r['series'][0])
            paper = paper_of(title)
            if not sm or not paper:
                continue
            key = (f'{sm[2]}_{sm[1].upper()}', paper)
            low = title.lower()
            if 'Question-paper' in types:
                kind = 'qp'
            elif types & {'Mark-scheme', 'Mark-Scheme'}:
                kind = 'ms'
            elif 'Examiner-report' in types:
                kind = 'er'
            elif 'Listening-Examinations-MP3' in types:
                kind = None if 'extra' in low else 'tracked' if 'tracked' in low else 'mp3' if r['url'].endswith('.mp3') else None
            elif types & {'Exam-support', 'exam-support'} and r['url'].endswith('.zip'):
                kind = 'speaking_zip'
            else:
                kind = None
        if kind:
            out.setdefault(key, {}).setdefault(kind, r['url'])
    return out


# ----------------------------------------------------------------------------- PDF cutting

def download(url, cache):
    name = sha256(url.encode()).hexdigest()[:16] + Path(url.split('?')[0]).suffix
    target = cache / name
    if not target.exists() or target.stat().st_size == 0:
        cache.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix('.part')
        curl(url, part)
        part.replace(target)
    return target


def body(page):
    w, h = page.rect.width, page.rect.height
    return fitz.Rect(34 * w / 595.3, 48, w - 33 * w / 595.3, h - 48)


def items(page, clip):
    """Horizontal text blocks and pictures inside the printable body, in reading order."""
    out = []
    for b in page.get_text('dict', clip=clip, sort=True)['blocks']:
        rect = fitz.Rect(b['bbox']) & clip
        if b['type'] == 1:
            if rect.width > 8 and rect.height > 8:
                out.append((rect, None))
            continue
        lines = [ln for ln in b['lines'] if abs(ln['dir'][1]) < 0.1]
        text = norm(' '.join(s['text'] for ln in lines for s in ln['spans']))
        if not text or FILLER.search(text):
            continue
        out.append((rect, text))
    return sorted(out, key=lambda it: (round(it[0].y0), it[0].x0))


def render(pieces, scale=1.8):
    images = []
    for page, box in pieces:
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=box, alpha=False, annots=False)
        images.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
    gap = 12
    canvas = Image.new('RGB', (max(i.width for i in images), sum(i.height for i in images) + gap * (len(images) - 1)),
                       'white')
    y = 0
    for i in images:
        canvas.paste(i, (0, y))
        y += i.height + gap
    with io.BytesIO() as buf:
        canvas.save(buf, 'WEBP', lossless=True, method=4)
        return buf.getvalue()


def cut_questions(doc, first, last):
    """Split pages [first, last) into question units keyed by (number, option)."""
    units, current, done = [], None, set()
    for pno in range(first, last):
        page = doc[pno]
        clip = body(page)
        for rect, text in items(page, clip):
            if current is None:
                current = {'pieces': {}, 'texts': [], 'option': None, 'parts': []}
            opt = OPTION.search(text or '')
            if opt and opt[2] != 'a' and current['pieces']:
                current['parts'].append(current_part(current))
                current = {'pieces': {}, 'texts': [], 'option': opt[2], 'parts': current['parts']}
            elif opt and opt[2] == 'a':
                current['option'] = 'a'
            current['pieces'].setdefault(pno, []).append(rect)
            if text:
                current['texts'].append(text)
            tot = TOTAL.search(text or '')
            if tot:
                number, marks = int(tot[1]), int(tot[2])
                parts = current['parts'] + [current_part(current)]
                for part in parts:
                    units.append({'number': number, 'marks': marks, **part})
                done.add(number)
                current = None
        if 'TOTAL FOR PAPER' in page.get_text().upper() and units:
            break
    numbers = sorted({u['number'] for u in units})
    if numbers != list(range(1, len(numbers) + 1)):
        raise ValueError(f'non-sequential questions {numbers}')
    return units


def current_part(cur):
    return {'option': cur['option'], 'pieces': cur['pieces'], 'texts': cur['texts']}


def piece_boxes(doc, pieces):
    out = []
    for pno, rects in sorted(pieces.items()):
        top = min(r.y0 for r in rects) - 6
        bottom = max(r.y1 for r in rects) + 6
        clip = body(doc[pno])
        out.append((doc[pno], fitz.Rect(clip.x0, max(clip.y0, top), clip.x1, min(clip.y1, bottom))))
    return out


SCHEME_ANCHOR = re.compile(r'^(?:Question\s+)?(\d{1,2})(?=\s*\(|\s|$|:|\.|–)', re.I)


def scheme_regions(doc, first, last, count, max_pages=5):
    """Return {question number: [(page, rect), ...]} from scheme pages [first, last)."""
    blocks = []
    for pno in range(first, last):
        page = doc[pno]
        h, w = page.rect.height, page.rect.width
        for b in page.get_text('blocks', sort=True):
            r = fitz.Rect(b[:4])
            if r.y0 < 25 or r.y1 > h - 40:
                continue
            blocks.append((pno, r, re.sub(r'^Question\s+number\s*', '', norm(b[4]), flags=re.I)))
    anchors, start = {}, 0
    for q in range(1, count + 1):
        for i in range(start, len(blocks)):
            pno, r, text = blocks[i]
            m = SCHEME_ANCHOR.match(text)
            limit = doc[pno].rect.width * 0.25
            if m and int(m[1]) == q and r.x0 < limit and not re.match(r'^\d{1,2}\s*[–-]\s*\d', text):
                anchors[q] = i
                start = i + 1
                break
        else:
            # Pearson sometimes prints the last question (e.g. dictation) under a section heading.
            section = next((i for i in range(start, len(blocks)) if q == count and
                            re.match(r'^(SECTION [B-D]|.*dictation)', blocks[i][2], re.I)), None)
            if section is None:
                return {}
            anchors[q] = section
    def top_of(i):
        pno0, r0, _ = blocks[i]
        top, first = r0.y0, i
        for k in range(i - 1, max(-1, i - 6), -1):
            pk, rk, tk = blocks[k]
            if pk == pno0 and r0.y0 - rk.y1 < 30 and re.search(r'Question|Answer|Mark|SECTION', tk):
                top, first = min(top, rk.y0), k
            else:
                break
        return pno0, top, first

    out = {}
    for q in range(1, count + 1):
        pno0, top, i = top_of(anchors[q])
        j = top_of(anchors[q + 1])[2] if q < count else len(blocks)
        j = max(j, anchors[q] + 1)
        pages = {}
        for k in range(i, j):
            pk, rk, tk = blocks[k]
            if not tk or re.fullmatch(r'[\d\s]+', tk) and rk.width < 30:
                continue
            pages.setdefault(pk, []).append(rk)
        boxes = []
        for pk, rects in sorted(pages.items())[:max_pages]:
            page = doc[pk]
            y0 = min(r.y0 for r in rects) - 4
            y1 = max(r.y1 for r in rects) + 2
            boxes.append((page, fitz.Rect(40, max(36, y0), page.rect.width - 40, min(page.rect.height - 36, y1))))
        out[q] = boxes
    return out


# ----------------------------------------------------------------------------- audio

def track_times(zip_path, count):
    """Start/end seconds per question from a tracked recording, or None."""
    from mutagen.mp3 import MP3
    with zipfile.ZipFile(zip_path) as z:
        names = sorted(n for n in z.namelist() if n.lower().endswith('.mp3') and not n.startswith('__MACOSX'))
        if len(names) != count + 1:
            return None
        lengths = [MP3(io.BytesIO(z.read(n))).info.length for n in names]
    times, t = {}, lengths[0]
    for q in range(1, count + 1):
        times[q] = (round(max(0, t - 1), 1), round(t + lengths[q], 1))
        t += lengths[q]
    return times


# ----------------------------------------------------------------------------- build

def cover_minutes(doc, first):
    text = norm(doc[first].get_text())
    m = re.search(r'Time\s*:?\s*(?:(\d) hours?)?\s*(?:(\d{1,2}) minutes)?', text)
    if m and (m[1] or m[2]):
        return int(m[1] or 0) * 60 + int(m[2] or 0)
    return None


def series_label(key):
    if key == 'SAMPLE_1':
        return 'Sample set 1', None, 'Sample set 1'
    year, month = key.split('_')
    month = month.capitalize()
    return f'{month} {year}', int(year), month


def first_heading(texts):
    for t in texts:
        if TOTAL.search(t) or re.match(r'^(SECTION [A-C]|Answer ALL|Some questions|answer, put|Choose either|If you answer)', t, re.I):
            continue
        t = re.sub(r'^\d{1,2}\s+', '', t)
        if len(t) > 3:
            return t[:90]
    return ''


def build_paper(code, key, paper, files, cache, rows, packs):
    spec = SPECS[code]
    sid, slug, lang = spec['sid'], spec['slug'], spec['lang']
    number, tier = int(paper[0]), 'Foundation' if paper[1] == 'F' else 'Higher'
    skill = SKILLS[spec['v2024']][number]
    label, year, series = series_label(key)
    pid = f'EDX_{code}_{key}_{paper}'
    collated = files.get('collated')
    qp_url, ms_url = collated or files.get('qp'), collated or files.get('ms')
    row = {
        'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': sid, 'board': 'Edexcel', 'level': 'GCSE',
        'subject': lang, 'spec_code': code, 'qualification_code': code, 'year': year, 'series': series,
        'paper_code': paper, 'official_paper_code': f'{code}/{paper}', 'tier': tier,
        'title': f'{label} Paper {number}: {SKILL_TITLES[skill]}', 'total_marks': None, 'duration_minutes': None,
        'question_ids': [], 'catalogue_verified': True,
        'official_source_url': f'{HOST}/en/qualifications/edexcel-gcses/{spec["page"]}.coursematerials.html'
                               '#filterQuery=category:Pearson-UK:Category%2FExam-materials',
        'full_paper_pdf_url': files.get('qp'), 'full_mark_scheme_pdf_url': files.get('ms'),
    }
    if key == 'SAMPLE_1':
        row['is_official_sample'] = True
    if files.get('er'):
        row['examiner_report_url'] = files['er']
    resources = []
    if files.get('mp3'):
        resources.append({'kind': 'audio', 'label': f'Official recording (Paper {paper})', 'url': files['mp3']})
    if files.get('tracked'):
        resources.append({'kind': 'source', 'label': 'Recording split into tracks (ZIP)', 'url': files['tracked']})
    if files.get('audio_zip'):
        resources.append({'kind': 'source', 'label': f'Download Pearson {tier} sample recording (ZIP)',
                          'url': files['audio_zip']})
    if files.get('speaking_zip'):
        resources.append({'kind': 'stimulus', 'label': f'{tier} speaking materials (ZIP)', 'url': files['speaking_zip']})
    if skill == 'Speaking' and collated:
        resources.append({'kind': 'stimulus', 'label': 'Sample speaking cards and mark scheme (PDF)', 'url': collated})
    if resources:
        row['assessment_resources'] = resources
    if skill == 'Speaking' or not qp_url or not ms_url:
        row['resources_only'] = True
        row['total_marks'] = (50 if spec['v2024'] else 70) if skill == 'Speaking' else None
        row['duration_label'] = ('7–9 min' if tier == 'Foundation' else '10–12 min') if skill == 'Speaking' else None
        row['assessment_note'] = ('Practise with a partner or teacher using the official materials.'
                                  if skill == 'Speaking' else 'Pearson’s public listing does not include this question paper or its mark scheme.')
        rows.append({k: v for k, v in row.items() if v is not None or k in ('year', 'full_paper_pdf_url', 'full_mark_scheme_pdf_url')})
        return
    qp = fitz.open(download(qp_url, cache))
    ms = qp if collated else fitz.open(download(ms_url, cache))
    cover = next((i for i, p in enumerate(qp) if 'Candidate' in p.get_text()
                  and ('surname' in p.get_text() or 'Number' in p.get_text())), 0)
    end = next((i + 1 for i in range(cover + 1, len(qp)) if 'TOTAL FOR PAPER' in qp[i].get_text().upper()), len(qp))
    units = cut_questions(qp, cover + 1, end)
    count = max(u['number'] for u in units)
    scheme_first = end if collated else 0
    if collated:
        scheme_first = next(i for i in range(end, len(ms)) if re.search(r'mark scheme', ms[i].get_text(), re.I))
    schemes = scheme_regions(ms, scheme_first, len(ms), count, 5 if skill == 'Writing' else 2)
    if not schemes:
        raise ValueError(f'{pid}: mark scheme anchors not found')
    if collated:
        row['full_paper_pdf_url'] = f'{collated}#page={cover + 1}'
        row['full_mark_scheme_pdf_url'] = f'{collated}#page={scheme_first + 1}'
    row['duration_minutes'] = cover_minutes(qp, cover)
    totals = {u['number']: u['marks'] for u in units}
    row['total_marks'] = sum(totals.values())
    times = None
    if skill == 'Listening' and files.get('tracked'):
        times = track_times(download(files['tracked'], cache), count)
    questions, assets, choice = [], {}, {}
    q_digest = sha256(download(qp_url, cache).read_bytes()).hexdigest()
    s_digest = sha256(download(ms_url, cache).read_bytes()).hexdigest()
    for u in units:
        n, opt = u['number'], u['option']
        suffix = f'Q{n:02d}' + (f'_{opt.upper()}' if opt else '')
        qid = f'{pid}_{suffix}'
        boxes = piece_boxes(qp, u['pieces'])
        assets[f'{suffix}.webp'] = render(boxes)
        if f'Q{n:02d}_scheme.webp' not in assets:
            assets[f'Q{n:02d}_scheme.webp'] = render(schemes[n])
        if opt:
            choice.setdefault(n, []).append(qid)
        text = ' '.join(u['texts'])
        translation = skill in ('Reading', 'Writing') and (TRANSLATION.search(text) or (not spec['v2024'] and n == count))
        point = {'Listening': 'LISTEN', 'Reading': 'READ', 'Writing': 'WRITE'}[skill]
        if translation:
            point = 'TRANS_EN' if skill == 'Reading' else 'TRANS_TL'
        qpage = min(u['pieces']) + 1
        spage = doc_page(schemes[n][0][0]) + 1
        number_label = f'{n}({opt})' if opt else str(n)
        heading = first_heading(u['texts'])
        q = {
            'question_id': qid, 'paper_id': pid, 'subject_id': sid, 'board': 'Edexcel', 'level': 'GCSE',
            'subject': lang, 'spec_code': code, 'qualification_code': code, 'tier': tier, 'year': year,
            'series': series, 'is_official_sample': key == 'SAMPLE_1', 'source_type': 'real_past_paper',
            'subject_category': 'Languages', 'question_number': number_label, 'marks': u['marks'],
            'estimated_minutes': max(1, round(u['marks'] * (row['duration_minutes'] or 60) / max(1, row['total_marks']))),
            'difficulty': 'medium', 'primary_spec_points': [f'EDX_{code}_{point}_{paper[1]}'], 'crossover_spec_points': [],
            'include_in_custom_pool': True, 'extended_response': skill == 'Writing' and u['marks'] >= 10,
            'preview_text': f'{tier} {skill.lower()} · Question {number_label}' + (f': {heading}' if heading else ''),
            'content': {
                'question_html': '', 'question_image_url': f'assets/{slug}/{pid}/{suffix}.webp',
                'mark_scheme_html': None, 'mark_scheme_image_url': f'assets/{slug}/{pid}/Q{n:02d}_scheme.webp',
            },
            'scheme_scope': 'full_question', 'scheme_question_number': str(n),
            'context': {
                'full_question_pdf_url': f'{qp_url.split("#")[0]}#page={qpage}',
                'full_scheme_pdf_url': f'{ms_url.split("#")[0]}#page={spage}',
                'official_resources': [],
            },
            'provenance': {
                'review_status': 'source_linked', 'qualification_code': code,
                'question_source_url': f'{qp_url.split("#")[0]}#page={qpage}',
                'scheme_source_url': f'{ms_url.split("#")[0]}#page={spage}',
                'question_source_sha256': q_digest, 'scheme_source_sha256': s_digest,
                'inline_prompt_pdf_pages': sorted(p + 1 for p in u['pieces']),
                'inline_scheme_pdf_pages': [doc_page(p) + 1 for p, _ in schemes[n]],
                'credit': CREDIT,
            },
        }
        res = q['context']['official_resources']
        if skill == 'Listening':
            if files.get('mp3'):
                audio = {'kind': 'audio', 'label': f'Official recording for Question {n}', 'url': files['mp3']}
                if times:
                    audio['start_seconds'], audio['end_seconds'] = times[n]
                    q['content']['question_html'] = '<p>The player starts at this question’s track in the official recording.</p>'
                res.append(audio)
            elif files.get('audio_zip'):
                res.append({'kind': 'recording_download', 'label': f'Download {tier} recording (ZIP)', 'url': files['audio_zip']})
                set_zip_listening_guidance(q, files['audio_zip'])
        questions.append(q)
    row['question_ids'] = [q['question_id'] for q in questions]
    if choice:
        row['choice_groups'] = list(choice.values())
        row['choice_note'] = 'Answer one option in each question with a choice.'
    if skill == 'Listening':
        row['duration_note'] = LISTENING_READING_NOTE
        verified_zip = VERIFIED_LISTENING_ZIPS.get(pid)
        if verified_zip and files.get('audio_zip') == verified_zip['zip'] and not files.get('mp3'):
            row['duration_note'] += f' {LISTENING_END_NOTICE}'
        row['assessment_note'] = ('Each question plays its own part of the official recording.' if times else
                                  'Use the official recording linked with each question.')
    packs.append(write_pack(slug, {k: v for k, v in row.items() if v is not None}, questions,
                            {f'assets/{slug}/{pid}/{name}': data for name, data in assets.items()}))
    rows.append({**{k: v for k, v in row.items() if v is not None}, 'question_ids': []})
    print(f'  {pid}: {len(questions)} units, {row["total_marks"]} marks, audio timings: {bool(times)}')


def doc_page(page):
    return page.number


def build(code, cache, sources):
    spec = SPECS[code]
    groups = classify(code, sources[code])
    rows, packs, failures = [], [], []
    def order(item):
        (key, paper) = item
        if key == 'SAMPLE_1':
            return (0, 0, paper)
        year, month = key.split('_')
        return (-int(year), -SERIES_ORDER[month.capitalize()], paper)
    for key, paper in sorted(groups, key=order):
        try:
            build_paper(code, key, paper, groups[(key, paper)], cache, rows, packs)
        except Exception as exc:  # keep the paper as a link-only catalogue row
            failures.append(f'{key} {paper}: {exc}')
            files = groups[(key, paper)]
            sub = []
            build_paper(code, key, paper, {k: v for k, v in files.items() if k not in ('qp', 'ms', 'collated')} | (
                {'qp': files.get('qp')} if files.get('qp') else {}), cache, sub, [])
            row = sub[0]
            row['full_mark_scheme_pdf_url'] = files.get('ms')
            row['assessment_note'] = 'Open the official question paper and mark scheme.'
            rows.extend(sub)
    write_json(ROOT / 'data/papers' / f'{spec["sid"]}.json', rows)
    return packs, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('fetch')
    sub.add_parser('listening-zip-guidance')
    b = sub.add_parser('build')
    b.add_argument('--cache', type=Path, required=True)
    b.add_argument('--only', action='append')
    args = parser.parse_args()
    if args.cmd == 'fetch':
        return fetch()
    if args.cmd == 'listening-zip-guidance':
        return update_zip_listening_packs()
    sources = json.loads(SOURCES.read_text())
    index_path = ROOT / 'data/packs/index.json'
    index = json.loads(index_path.read_text())
    report = {}
    for code in args.only or SPECS:
        print(code)
        packs, failures = build(code, args.cache, sources)
        sid = SPECS[code]['sid']
        index['packs'] = [p for p in index['packs'] if p['subject_id'] != sid] + packs
        report[code] = {'packs': len(packs), 'link_only_failures': failures}
        for f in failures:
            print('  FAILED', f)
    write_json(index_path, index)
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
