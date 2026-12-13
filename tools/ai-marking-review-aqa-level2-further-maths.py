#!/usr/bin/env python3
"""Replay the individually checked AQA 8365 June 2022–25 marking cohort.

Pass a directory containing the official PDFs, named PAPER-question.pdf
and PAPER-scheme.pdf. The replay verifies source bytes, printed labels and
tariffs, the marking column, complete score regions and the published pixels.
Use --write to regenerate the runtime manifest from the reviewed cohort.
Use --repair-crops to apply the exact audited source repairs first.
"""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import sys

import fitz
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.written_bank import render  # noqa: E402

BANK = 'aqagcsefmath'
MANIFEST = ROOT / 'js/data/ai-marking-aqa-level2-further-maths-review.js'
Q9 = 'AQA_8365_2023_JUNE_02_Q09_P11'
CHECKED_DIAGRAMS = {
    Q9: 8,
    'AQA_8365_2025_JUNE_01_Q10_P13': 8,
    'AQA_8365_2025_JUNE_01_Q12_P15': 10,
}
COORDINATED_PROMPT = 'AQA_8365_2022_JUNE_02_Q19_P22'
SCOPED_PROMPTS = {
    COORDINATED_PROMPT: ('19', 3, ((17, (42, 331, 539, 374)),)),
    'AQA_8365_2025_JUNE_01_Q14_P17': ('14', 4, ((12, (42, 58, 539, 121)),)),
}
FACTOR_CONTEXT = 'AQA_8365_2022_JUNE_02_Q20_P24'
HELD_RUBRIC_AWARDS = {
    FACTOR_CONTEXT: 'M1 M1dep M1dep A1 | M1 M1dep M1dep A1 | M1 M1dep M1dep A1',
    'AQA_8365_2025_JUNE_01_Q04_P07': 'M1 A1 | M1 A1',
    'AQA_8365_2025_JUNE_01_Q18_P22': 'M1 M1dep A1ft A1 | M1 M1dep A1ft A1 | M1 M1dep A1ft A1',
    'AQA_8365_SAMPLE_02_Q12_P18': 'M1 M1dep A1',
    'AQA_8365_SAMPLE_02_Q13_P19': 'M1 A1',
}
SCOPED_REPAIRS = {
    'AQA_8365_2022_JUNE_01_Q07_P09': ('7', 3, ((11, 136, 544),)),
    'AQA_8365_2022_JUNE_02_Q17_P20': ('17', 5, ((29, 589, 729), (30, 73, 525), (31, 84, 701))),
    'AQA_8365_2022_JUNE_02_Q20_P23': ('20(a)', 2, ((36, 111, 383), (37, 96, 680))),
    'AQA_8365_2022_JUNE_02_Q20_P24': ('20(b)', 4, (
        (38, 124, 730), (39, 96, 463), (40, 99, 480), (41, 96, 730), (42, 99, 450),
    )),
    'AQA_8365_2024_JUNE_01_Q17_P20': ('17', 3, ((18, 107, 724),)),
    'AQA_8365_2024_JUNE_01_Q18_P21': ('18', 4, ((19, 107, 745),)),
    'AQA_8365_2024_JUNE_01_Q19_P22': ('19', 5, ((20, 107, 786),)),
    'AQA_8365_2023_JUNE_01_Q08_P11': ('8', 6, ((13, 105, 766), (14, 84, 546))),
    'AQA_8365_2023_JUNE_01_Q18_P22': ('18', 5, ((24, 105, 776), (25, 84, 786), (26, 84, 462))),
    'AQA_8365_2025_JUNE_01_Q04_P07': ('4(b)', 2, ((10, 115, 489),)),
    'AQA_8365_2025_JUNE_01_Q10_P13': ('10', 4, ((15, 119, 773), (16, 74, 291))),
    'AQA_8365_2025_JUNE_01_Q12_P15': ('12', 4, ((18, 109, 746), (19, 87, 550))),
    'AQA_8365_2025_JUNE_01_Q14_P17': ('14', 4, ((20, 112, 622), (21, 91, 696))),
    'AQA_8365_2025_JUNE_01_Q18_P22': ('18(b)', 4, ((24, 74, 784),)),
    'AQA_8365_2025_JUNE_01_Q19_P23': ('19(a)', 3, ((25, 112, 699), (26, 87, 305))),
    'AQA_8365_2025_JUNE_01_Q22_P27': ('22', 6, ((29, 110, 507), (30, 87, 683))),
    'AQA_8365_SAMPLE_02_Q12_P18': ('12(c)', 3, ((9, 129, 277),)),
    'AQA_8365_SAMPLE_02_Q13_P19': ('13(a)', 2, ((9, 287, 418),)),
}
# Exact two-strip prompts published by the coordinated question context audit.
AUDITED_PROMPTS = {
    'AQA_8365_2022_JUNE_02_Q17_P20': ((15, (42, 65, 539, 211)), (15, (100, 712, 535, 745))),
    'AQA_8365_2024_JUNE_01_Q19_P22': ((17, (42, 61, 539, 144)), (17, (128, 497, 534, 566))),
}

# Printed marking-column codes in order. A trailing B1 on a B2 rubric
# records the explicitly reduced award for partially correct work.
REVIEWED_CALCULATOR = {
    2023: {
        '2(a)': 'B2', '2(b)': 'B2', '5': 'M1 M1dep A1', '9(a)': 'M1 A1',
        '11': 'M1 M1dep M1 A1', '20': 'M1 M1 A1', '22': 'B3',
    },
    2024: {
        '2': 'B2', '3': 'M1 M1dep A1', '5(a)': 'M1 A1 A1', '6': 'B2',
        '8': 'B3', '9': 'B3', '14': 'M1 M1dep A1', '15': 'M1 M1dep A1',
        '16': 'B3 B2 B1', '18': 'M1 M1dep M1dep A1', '19': 'M1 M1 M1dep A1',
    },
    2025: {
        '1': 'M1 M1dep A1', '4': 'B2', '5': 'M1 M1dep A1', '7(a)': 'M1 A1',
        '8': 'M1 M1dep A1', '10': 'B2',
        '11(a)': 'M1 A1', '11(b)': 'B2 B1', '11(c)': 'B2 B1',
        '19': 'M1 M1 M1dep A1', '21(b)': 'B3',
    },
}

# Alternatives are separated at their printed headings. Each complete method
# must independently have the published tariff.
REVIEWED = {
    (2022, 1): {
        '1': 'M1 M1dep A1 | M1 M1dep A1',
        '7': 'M1 M1dep A1', '8': 'M1 M1dep A1', '9(b)': 'M1 M1 A1',
        '10': 'M1 M1dep A1 | M1 M1dep A1 | M1 M1dep A1',
        '11': 'M1 M1dep M1dep A1 | M1 M1dep M1dep A1 | M1 M1dep M1dep A1',
        '12(a)': 'M1 A1',
        '16': ('M1 M1dep M1dep A1 A1 A1 | M1 M1dep M1dep A1 A1 A1 | M1 M1dep M1 M1dep A1 A1 | '
               'M1 M1dep M1dep A1 A1 A1 | M1 M1dep M1dep A1 A1 A1 | M1 M1dep M1 M1dep A1 A1'),
        '19': 'M1 M1dep A1 | M1 M1dep A1',
    },
    (2022, 2): {
        '1': 'B2', '4': 'M1 M1 M1dep A1 | M1 M1 M1dep A1', '5': 'B3',
        '6': 'M1 M1dep A1 | M1 M1dep A1', '7': 'B2', '8(a)': 'M1 A1', '9(a)': 'B1',
        '12': 'M1 M1dep M1 M1dep A1', '13': 'B3 | M1 M1dep A1',
        '17': 'M1 M1dep M1dep A1 A1', '19': 'M1 M1 A1 | M1 M1 A1 | M1 M1 A1',
        '20(a)': 'M1 A1',
        '21': 'M1 M1 A2 | M1 M1 A2 | M1 M1 A2',
        '22': 'M1 M1dep M1dep A1 | M1 M1dep M1dep A1 | M1 M1dep M1dep A1 | M1 M1dep M1dep A1',
    },
    (2023, 1): {
        '1(a)': 'M1 A1', '2': 'B2', '3(a)': 'B1', '3(b)': 'M1 A1', '4(a)': 'M1 A1',
        '5': 'M1 M1dep A1', '6': 'M1 M1dep M1 A1', '10': 'M1 M1dep M1dep A1',
        '12(a)': 'B1', '12(b)': 'M1 M1dep A1', '15': 'M1 M1dep M1 A1',
        '8': 'B1 M1 M1 M1dep A1 A1 | B1 M1 M1 M1dep A1 A1',
        '18': 'M1 M1dep M1dep A1 A1 | M1 M1dep M1dep A1 A1 | M1 M1dep M1dep A1 A1 | M1 M1dep M1dep A1 A1',
    },
    (2024, 1): {
        '1': 'M1 A1', '2': 'B1', '4': 'M1 A1 | M1 A1', '5': 'M1 A1 A1',
        '6': 'B3', '7': 'M1 M1dep A1', '8': 'M1 M1dep A1',
        '11(a)': 'M1 A1 A1 | M1 A1 A1 | M1 A1 A1',
        '11(b)': 'M1 M1dep A1 | M1 M1dep A1 | M1 M1dep A1',
        '14(a)': 'M1 M1dep A1 | M1 M1dep A1', '14(b)': 'B1',
        '17': 'M1 M1dep A1 | M1 M1dep A1', '18': 'M1 M1dep M1dep A1',
        '19': 'M1 M1dep A1 M1dep A1', '21': 'M1 M1 M1dep M1dep A1', '23': 'B5',
    },
    (2025, 1): {
        '1(a)': 'B1', '1(b)': 'B2', '1(c)': 'M1 A1 | M1 A1', '3': 'M1 M1dep A1',
        '4(a)': 'M1 A1', '9': 'M1 M1dep A1 | M1 M1dep A1', '11': 'M1 M1 A1 A1 | M1 M1 A1 A1',
        '17': 'M1 M1dep A1', '19(b)': 'M1 A1',
        '10': 'M1 M1 M1dep A1 | M1 M1 M1dep A1',
        '12': 'M1 M1dep A1 B1 | M1 M1dep A1 B1 | M1 M1dep A1 B1 | M1 M1dep A1 B1',
        '14': 'M1 M1 M1dep A1 | M1 M1 M1dep A1 | M1 M1 M1dep A1',
        '19(a)': 'M1 M1dep A1 | M1 M1dep A1 | M1 M1dep A1 | M1 M1dep A1',
        '22': 'B1 B1 M1 A1 M1dep A1 | B1 B1 M1 A1 M1dep A1',
    },
}

CODE = re.compile(r'[MAB][1-9](?:dep|ft)?')
LABEL = re.compile(r'[1-9][0-9]?(?:\([a-z]\))?')
EXTERNAL = re.compile(
    r'\b(?:insert|separate (?:sheet|booklet)|answer booklet|'
    r'(?:use|using) (?:your|their) (?:answer|result)|error carried forward|'
    r'follow[- ]through|(?:previous|earlier) (?:answer|result|part)|'
    r'(?:draw|sketch|plot|shade|annotate)\s+(?:a|an|the|on))\b', re.I)


def require(condition, label, evidence):
    if not condition:
        raise ValueError(f'{label}: {evidence}')


def sha(content):
    return hashlib.sha256(content).hexdigest()


def read(path):
    return json.loads(path.read_text())


def rectangles(doc, regions):
    for region in regions:
        page = doc[region['page'] - 1]
        x0, y0, x1, y1 = region['bbox']
        yield page, fitz.Rect(x0 * page.rect.width, y0 * page.rect.height,
                              x1 * page.rect.width, y1 * page.rect.height)


def source_text(page, clip=None):
    return ' '.join(page.get_text(clip=clip).split())


def raster_in_crop(page, clip):
    return any(fitz.Rect(image['bbox']).intersects(clip) for image in page.get_image_info())


def render_scoped(path, sections=None, regions=None):
    audited = sections is not None
    scale = 2 if audited else 1.5
    mode = 'RGB' if audited else 'L'
    colorspace = fitz.csRGB if audited else fitz.csGRAY
    with fitz.open(path) as doc:
        if sections is None:
            sections = ((page.number + 1, box) for page, box in rectangles(doc, regions))
        strips = []
        for page, box in sections:
            bitmap = doc[page - 1].get_pixmap(matrix=fitz.Matrix(scale, scale), clip=fitz.Rect(box),
                                              colorspace=colorspace, alpha=False)
            strips.append(Image.frombytes(mode, (bitmap.width, bitmap.height), bitmap.samples))
    height = sum(strip.height for strip in strips) + 12 * (len(strips) - 1)
    canvas = Image.new(mode, (max(strip.width for strip in strips), height), 'white')
    offset = 0
    for strip in strips:
        canvas.paste(strip, (0, offset))
        offset += strip.height + 12
    buf = BytesIO()
    canvas.save(buf, 'WEBP', lossless=True, method=0)
    return buf.getvalue()


def pixels(path, regions, assets, filename, replacement=False, audited_prompt=None):
    entry = assets[filename]
    raw = base64.b64decode(entry['base64'], validate=True)
    require(sha(raw) == entry['sha256'], filename, 'bundle checksum differs')
    if replacement:
        # The two checked Q9(a) scheme strips were rendered with MuPDF
        # at 2x and joined with a white gutter. Recheck the published bytes.
        with fitz.open(path) as doc:
            strips = []
            for page, rect in rectangles(doc, regions):
                bitmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                region = tuple(round(v * 2) for v in rect)
                strips.append(Image.frombytes('RGB', (bitmap.width, bitmap.height), bitmap.samples).crop(region))
        with Image.open(BytesIO(raw)) as actual:
            require(actual.format == 'WEBP' and all(strip.width == actual.width for strip in strips),
                    filename, 'replacement width differs')
            gutter = actual.height - sum(strip.height for strip in strips)
            require(0 <= gutter <= 36, filename, 'replacement gutter differs')
            official = Image.new('RGB', actual.size, 'white')
            official.paste(strips[0], (0, 0))
            official.paste(strips[1], (0, strips[0].height + gutter))
            same_pixels(official, actual, filename)
    elif audited_prompt:
        with fitz.open(path) as doc:
            require(regions == normalized_regions(doc, audited_prompt), filename, 'audited prompt bounds differ')
        with Image.open(BytesIO(render_scoped(path, sections=audited_prompt))) as official, Image.open(BytesIO(raw)) as actual:
            same_pixels(official, actual, filename)
    else:
        if filename.endswith(('_official_scheme.webp', '_isolated_prompt.webp')):
            image = render_scoped(path, regions=regions)
        else:
            image = render(str(path), regions)
        with Image.open(BytesIO(image)) as official, Image.open(BytesIO(raw)) as actual:
            same_pixels(official, actual, filename)
    return entry['sha256']


def same_pixels(official, actual, filename):
    require(official.size == actual.size and actual.format == 'WEBP', filename, 'crop dimensions differ')
    diff = ImageChops.difference(official.convert('L'), actual.convert('L'))
    require(diff.getextrema()[1] <= 24 and ImageStat.Stat(diff).mean[0] <= 2,
            filename, 'published crop differs from official pixels')


def mark_columns(doc):
    # Some papers move the mark column between pages. A header must be on
    # the same line as both Answer and Comments. Continuations inherit it.
    columns = {}
    centre = None
    for page in list(doc)[4:]:
        words = page.get_text('words')
        anchors = [
            (x + right) / 2 for x, y, right, _, word, *_ in words
            if word == 'Mark' and 70 <= y <= 125 and 270 <= x <= 345
            and any(w == 'Answer' and left < x - 20 and abs(top - y) < 5
                    for left, top, _, _, w, *_ in words)
            and any(w == 'Comments' and left > right + 20 and abs(top - y) < 5
                    for left, top, _, _, w, *_ in words)
        ]
        if anchors:
            centre = anchors[0] if max(anchors) - min(anchors) < 2 else None
        columns[page.number] = centre
    return columns


def verify_method_awards(doc, regions, columns, pattern, marks, qid):
    events = []
    for page, clip in rectangles(doc, regions):
        centre = columns.get(page.number)
        words = page.get_text('words', clip=clip)
        for block in page.get_text('dict', clip=clip)['blocks']:
            for line in block.get('lines', []):
                text = ''.join(span['text'] for span in line['spans']).strip()
                heading = re.match(r'^Alternative method\s*(\d+)\b', text, re.I)
                if heading:
                    events.append((page.number, line['bbox'][1], 'method', int(heading[1])))
        if centre is not None:
            events.extend((page.number, y, 'award', word)
                          for x, y, right, _, word, *_ in words
                          if abs((x + right) / 2 - centre) <= 3 and CODE.fullmatch(word))
    groups = [[]]
    headings = []
    for _, _, kind, token in sorted(events):
        if kind == 'method':
            if headings or groups[0]:
                groups.append([])
            headings.append(token)
        else:
            groups[-1].append(token)
    expected = [method.split() for method in pattern.split('|')]
    require(headings == (list(range(1, len(expected) + 1)) if len(expected) > 1 else []),
            qid, 'alternative method boundaries differ')
    require(groups == expected, qid, f'printed scheme awards differ: {groups}')
    require(all(sum(int(code[1]) for code in method) == marks for method in groups),
            qid, 'scheme method tariff differs')


def complete_text_lines(page, clip):
    # Exclude outer page furniture. A meaningful line that materially spans
    # a crop edge needs a source repair before the item can be admitted.
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            x, top, _, bottom = line['bbox']
            if 45 <= x <= 540 and top >= 58 and any(span['text'].strip() for span in line['spans']):
                if (top < clip.y0 - 3 and bottom > clip.y0 + 2
                        or top < clip.y1 - 2 and bottom > clip.y1 + 3):
                    return False
    return True


def check_part(question, codes, qdoc, sdoc, paths, hashes, assets, columns=None):
    qid, label, marks = (question[key] for key in ('question_id', 'part_label', 'marks'))
    provenance = question['provenance']
    qregions, sregions = provenance['question_regions'], provenance['scheme_regions']
    require((provenance['question_paper_sha256'], provenance['mark_scheme_sha256']) == hashes,
            qid, 'incorrect source PDF pair')
    audited_prompt = AUDITED_PROMPTS.get(qid)
    require(question['scheme_scope'] == 'part' and not question.get('scheme_part')
            and not question.get('depends_on_question_ids') and not question.get('response_type')
            and len(qregions) == (len(audited_prompt) if audited_prompt else 1),
            qid, 'part uses a different format or dependencies')
    prompt_regions = list(rectangles(qdoc, qregions))
    if columns is not None:
        require(all(complete_text_lines(page, rect) for page, rect in prompt_regions),
                qid, 'question crop clips printed text')
    prompt = ' '.join(source_text(page, rect) for page, rect in prompt_regions)
    qpage, qrect = prompt_regions[0]
    require(re.findall(r'\[(\d+) marks?\]', prompt) == [str(marks)], qid, 'printed tariff differs')
    match = re.match(r'(\d+)\(([a-z])\)', label)
    printed_label = rf'{match[1]}\s*\({match[2]}\)' if match else label
    require(re.search(r'(?<!\w)' + printed_label + r'(?!\w)', prompt), qid, 'printed question label absent')
    # These exact AQA prompts have a fully checked diagram. The published
    # crop must contain the complete original raster from its source page.
    raster_allowed = (CHECKED_DIAGRAMS.get(qid) == qpage.number + 1
                      and len(qpage.get_image_info()) == 1
                      and qrect.contains(fitz.Rect(qpage.get_image_info()[0]['bbox'])))
    require(not EXTERNAL.search(prompt) and (raster_allowed or not any(
        raster_in_crop(page, rect) for page, rect in prompt_regions)),
            qid, 'stimulus requires separate review')

    score_codes = []
    label_pages = set()
    for page, clip in rectangles(sdoc, sregions):
        if columns is not None:
            require(complete_text_lines(page, clip), qid, 'scheme crop clips printed text')
        words = page.get_text('words', clip=clip)
        labels = {word for x, y, _, _, word, *_ in words if x < 88 and y > 78 and LABEL.fullmatch(word)}
        require(labels <= {label}, qid, 'rubric contains a different part')
        if labels:
            label_pages.add(page.number)
        score_codes.extend(word for x, _, _, _, word, *_ in words if 292 <= x < 314 and CODE.fullmatch(word))
        require(not raster_in_crop(page, clip), qid, 'rubric includes unreviewed raster evidence')
    # Match all pages carrying this exact printed scoring label. Blank table
    # headers at the end of legacy crops are harmless and contain no score rows.
    source_label_pages = {p.number for p in sdoc if p.number >= 4 and any(
        word == label and x < 88 and 78 < y < p.rect.height - 55
        for x, y, _, _, word, *_ in p.get_text('words'))}
    require(label_pages == source_label_pages and label_pages, qid, 'scheme row or continuation absent')
    if columns is not None:
        verify_method_awards(sdoc, sregions, columns, codes, marks, qid)
    else:
        expected = codes.split()
        require(score_codes == expected, qid, f'printed scheme awards differ: {score_codes}')
        maximum = int(expected[0][1]) if expected[0].startswith('B') else sum(int(token[1]) for token in expected)
        require(marks == maximum, qid, 'scheme tariff differs')
    crop_names = [Path(question['content'][key]).name for key in ('question_image_url', 'mark_scheme_image_url')]
    return {
        'marks': marks,
        'label': label,
        'assets': {
            crop_names[0]: pixels(paths[0], qregions, assets, crop_names[0], audited_prompt=audited_prompt),
            crop_names[1]: pixels(paths[1], sregions, assets, crop_names[1], replacement=qid == Q9),
        },
    }


def replay(source_dir):
    manifest = {}
    legacy = {(year, 2): cohort for year, cohort in REVIEWED_CALCULATOR.items()}
    for (year, component), cohort in sorted((legacy | REVIEWED).items()):
        paper = f'AQA_8365_{year}_JUNE_{component:02d}'
        pack = read(ROOT / f'data/packs/{BANK}/{paper}.json')
        assets = read(ROOT / f'data/{BANK}-assets/{paper}.json')['assets']
        paths = [source_dir / f'{paper}-{role}.pdf' for role in ('question', 'scheme')]
        hashes = tuple(sha(path.read_bytes()) for path in paths)
        with fitz.open(paths[0]) as qdoc, fitz.open(paths[1]) as sdoc:
            question_cover = source_text(qdoc[0]).lower()
            scheme_cover = source_text(sdoc[0]).lower()
            require(f'jun{year % 100}' in question_cover and f'8365/{component}' in question_cover
                    and 'further mathematics' in question_cover and 'mark scheme' not in question_cover,
                    paper, 'wrong question cover')
            require(f'june {year}' in scheme_cover and f'8365/{component}' in scheme_cover
                    and 'further mathematics' in scheme_cover and 'mark scheme' in scheme_cover,
                    paper, 'wrong scheme cover')
            columns = mark_columns(sdoc) if (year, component) in REVIEWED else None
            parts = {
                q['question_id']: check_part(q, cohort[q['part_label']], qdoc, sdoc, paths, hashes, assets, columns)
                for q in pack['questions'] if q['part_label'] in cohort
            }
        require(len(parts) == len(cohort), paper, 'reviewed part missing')
        inserts = {q['context']['official_resources'][0]['url'] for q in pack['questions']
                   if q['question_id'] in parts and q['context'].get('official_resources')}
        require(len(inserts) <= 1, paper, 'mixed paper-wide inserts')
        manifest[paper] = {
            'questionSource': hashes[0], 'schemeSource': hashes[1],
            **({'insert': inserts.pop()} if inserts else {}),
            'parts': parts,
        }
    return manifest


def normalized_regions(doc, boxes):
    return [{'page': page, 'bbox': [
        round(value / (doc[page-1].rect.width if index % 2 == 0 else doc[page-1].rect.height), 7)
        for index, value in enumerate(box)
    ]} for page, box in boxes]


def repair_scopes(source_dir, write):
    papers = {qid.rsplit('_Q', 1)[0] for qid in SCOPED_REPAIRS}
    for paper in sorted(papers):
        path = ROOT / f'data/packs/{BANK}/{paper}.json'
        bundle_path = ROOT / f'data/{BANK}-assets/{paper}.json'
        pack, bundle = read(path), read(bundle_path)
        assets = bundle['assets']
        question_path = source_dir / f'{paper}-question.pdf'
        scheme_path = source_dir / f'{paper}-scheme.pdf'
        hashes = (sha(question_path.read_bytes()), sha(scheme_path.read_bytes()))
        prefix = f'assets/{BANK}/{paper}/'

        def check_asset(source, q, key, name, regions, field):
            raw = render_scoped(source, regions=regions)
            entry = {'sha256': sha(raw), 'base64': base64.b64encode(raw).decode()}
            route = prefix + name
            if write:
                require(name not in assets or entry == assets[name], name, 'existing asset differs')
                assets[name] = entry
                q['content'][key] = route
                q['provenance'][field] = regions
            require(assets.get(name) == entry and q['content'][key] == route and q['provenance'][field] == regions,
                    q['question_id'], 'scoped repair does not match official pixels')

        with fitz.open(question_path) as qdoc, fitz.open(scheme_path) as sdoc:
            for q in pack['questions']:
                qid = q['question_id']
                if qid not in SCOPED_REPAIRS and qid not in SCOPED_PROMPTS:
                    continue
                sources = q['provenance']
                require((sources['question_paper_sha256'], sources['mark_scheme_sha256']) == hashes,
                        qid, 'incorrect official source pair')
                suffix = qid.removeprefix(paper + '_')
                if qid in SCOPED_PROMPTS:
                    prompt_label, prompt_marks, prompt_boxes = SCOPED_PROMPTS[qid]
                    require((q['part_label'], q['marks']) == (prompt_label, prompt_marks),
                            qid, 'part identity changed')
                    regions = normalized_regions(qdoc, prompt_boxes)
                    check_asset(question_path, q, 'question_image_url', suffix + '_isolated_prompt.webp',
                                regions, 'question_regions')
                if qid not in SCOPED_REPAIRS:
                    continue
                label, cap, ranges = SCOPED_REPAIRS[qid]
                require((q['part_label'], q['marks'], q['scheme_scope']) == (label, cap, 'part'),
                        qid, 'part or tariff differs')
                regions = normalized_regions(sdoc, ((p, (15, top, 580.3, bottom)) for p, top, bottom in ranges))
                check_asset(scheme_path, q, 'mark_scheme_image_url', suffix + '_official_scheme.webp',
                            regions, 'scheme_regions')
                if qid in HELD_RUBRIC_AWARDS:
                    for page, clip in rectangles(sdoc, regions):
                        labels = {word for x, y, _, _, word, *_ in page.get_text('words', clip=clip)
                                  if x < 88 and y > 78 and LABEL.fullmatch(word)}
                        require(labels <= {label}, qid, 'held scheme includes another part')
                    verify_method_awards(sdoc, regions, mark_columns(sdoc), HELD_RUBRIC_AWARDS[qid], cap, qid)
                if qid == FACTOR_CONTEXT:
                    context_regions = normalized_regions(qdoc, ((18, (42, 68, 478, 121)),))
                    name = 'q20_original_polynomial_and_printed_factor.webp'
                    raw = render_scoped(question_path, regions=context_regions)
                    evidence = {'sha256': sha(raw), 'base64': base64.b64encode(raw).decode()}
                    intro = [{'label': 'Original polynomial and factor given in part (a)', 'image_url': prefix + name}]
                    if write:
                        require(name not in assets or assets[name] == evidence, qid, 'existing context differs')
                        assets[name] = evidence
                        q['context']['intros'] = intro
                        sources['context_regions'] = context_regions
                    require(q['context']['intros'] == intro and sources['context_regions'] == context_regions
                            and assets[name] == evidence, qid, 'factor context differs from the official crop')
        if write:
            old_line = path.read_text().splitlines()[1]
            indent = len(old_line) - len(old_line.lstrip())
            path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + '\n')
            bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--repair-crops', action='store_true')
    args = parser.parse_args()
    repair_scopes(args.sources, args.repair_crops)
    data = replay(args.sources)
    generated = ('// Generated by tools/ai-marking-review-aqa-level2-further-maths.py.\n'
                 'export default ' + json.dumps(data, indent=2) + ';\n')
    if args.write:
        MANIFEST.write_text(generated)
    else:
        require(MANIFEST.read_text() == generated, MANIFEST, 'stale manifest')
    print(json.dumps({paper: len(entry['parts']) for paper, entry in data.items()}))


if __name__ == '__main__':
    main()
