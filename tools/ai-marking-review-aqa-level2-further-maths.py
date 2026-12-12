#!/usr/bin/env python3
"""Replay the individually checked AQA 8365/2 June 2023–25 marking cohort.

Pass a directory containing the six official PDFs, named PAPER-question.pdf
and PAPER-scheme.pdf. The replay verifies source bytes, printed labels and
tariffs, the marking column, complete score regions and the published pixels.
Use --write to regenerate the runtime manifest from the reviewed cohort.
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

# Printed marking-column codes in order. A trailing B1 on a B2 rubric
# records the explicitly reduced award for partially correct work.
REVIEWED = {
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

CODE = re.compile(r'[MAB][1-9](?:dep)?')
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


def pixels(path, regions, assets, filename, replacement=False):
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
    else:
        with Image.open(BytesIO(render(str(path), regions))) as official, Image.open(BytesIO(raw)) as actual:
            same_pixels(official, actual, filename)
    return entry['sha256']


def same_pixels(official, actual, filename):
    require(official.size == actual.size and actual.format == 'WEBP', filename, 'crop dimensions differ')
    diff = ImageChops.difference(official.convert('L'), actual.convert('L'))
    require(diff.getextrema()[1] <= 24 and ImageStat.Stat(diff).mean[0] <= 2,
            filename, 'published crop differs from official pixels')


def check_part(question, codes, qdoc, sdoc, paths, hashes, assets):
    qid, label, marks = (question[key] for key in ('question_id', 'part_label', 'marks'))
    provenance = question['provenance']
    qregions, sregions = provenance['question_regions'], provenance['scheme_regions']
    require((provenance['question_paper_sha256'], provenance['mark_scheme_sha256']) == hashes,
            qid, 'incorrect source PDF pair')
    require(question['scheme_scope'] == 'part' and not question.get('scheme_part')
            and not question.get('depends_on_question_ids') and not question.get('response_type')
            and len(qregions) == 1, qid, 'part uses a different format or dependencies')
    qpage, qrect = next(rectangles(qdoc, qregions))
    prompt = source_text(qpage, qrect)
    require(re.findall(r'\[(\d+) marks?\]', prompt) == [str(marks)], qid, 'printed tariff differs')
    match = re.match(r'(\d+)\(([a-z])\)', label)
    printed_label = rf'{match[1]}\s*\({match[2]}\)' if match else label
    require(re.search(r'(?<!\w)' + printed_label + r'(?!\w)', prompt), qid, 'printed question label absent')
    # Q9(a) contains AQA’s labelled cuboid drawing for this exact question.
    # It is included in the complete prompt crop and does not use an insert.
    raster_allowed = qid == Q9 and len(qpage.get_image_info()) == 1 and qrect.contains(
        fitz.Rect(qpage.get_image_info()[0]['bbox']))
    require(not EXTERNAL.search(prompt) and (raster_allowed or not raster_in_crop(qpage, qrect)),
            qid, 'stimulus requires separate review')

    score_codes = []
    label_pages = set()
    for page, clip in rectangles(sdoc, sregions):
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
    expected = codes.split()
    require(score_codes == expected, qid, f'printed scheme awards differ: {score_codes}')
    maximum = int(expected[0][1]) if expected[0].startswith('B') else sum(int(token[1]) for token in expected)
    require(marks == maximum, qid, 'scheme tariff differs')
    crop_names = [Path(question['content'][key]).name for key in ('question_image_url', 'mark_scheme_image_url')]
    return {
        'marks': marks,
        'label': label,
        'assets': {
            crop_names[0]: pixels(paths[0], qregions, assets, crop_names[0]),
            crop_names[1]: pixels(paths[1], sregions, assets, crop_names[1], replacement=qid == Q9),
        },
    }


def replay(source_dir):
    manifest = {}
    for year, cohort in REVIEWED.items():
        paper = f'AQA_8365_{year}_JUNE_02'
        pack = read(ROOT / f'data/packs/{BANK}/{paper}.json')
        assets = read(ROOT / f'data/{BANK}-assets/{paper}.json')['assets']
        paths = [source_dir / f'{paper}-{role}.pdf' for role in ('question', 'scheme')]
        hashes = tuple(sha(path.read_bytes()) for path in paths)
        with fitz.open(paths[0]) as qdoc, fitz.open(paths[1]) as sdoc:
            question_cover = source_text(qdoc[0]).lower()
            scheme_cover = source_text(sdoc[0]).lower()
            require(f'jun{year % 100}' in question_cover and '8365/2' in question_cover
                    and 'further mathematics' in question_cover and 'mark scheme' not in question_cover,
                    paper, 'wrong question cover')
            require(f'june {year}' in scheme_cover and '8365/2' in scheme_cover
                    and 'further mathematics' in scheme_cover and 'mark scheme' in scheme_cover,
                    paper, 'wrong scheme cover')
            parts = {
                q['question_id']: check_part(q, cohort[q['part_label']], qdoc, sdoc, paths, hashes, assets)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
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
