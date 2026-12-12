"""Check the first J560 source review using local copies of the publisher PDFs."""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import sys

import fitz
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.science_render import render  # noqa: E402

PAPER = 'OCR_J560_2024_JUNE_01'
BANK = 'ocrgcsemaths'
UNITS = {
    '13': (3, 9, 14),
    '15': (2, 10, 15),
    '19': (3, 13, 18),
    '26': (3, 19, 21),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def image_pixels(data):
    with Image.open(io.BytesIO(data)) as image:
        return image.convert('RGB')


def check_crop(doc, region, name, assets):
    left, top, right, bottom = region['bbox']
    page = doc[region['page'] - 1]
    width, height = page.rect.width, page.rect.height
    require(0 <= left < right <= width and 0 <= top < bottom <= height, f'{name}: crop is out of bounds')
    normalised = {'page': region['page'], 'bbox': [left / width, top / height, right / width, bottom / height]}
    asset = assets[name]
    value = asset['base64']
    require(len(value) <= 2_000_000, f'{name}: exceeds marker image cap')
    published = base64.b64decode(value, validate=True)
    require(published.startswith(b'RIFF') and published[8:12] == b'WEBP', f'{name}: expected WebP')
    digest = hashlib.sha256(published).hexdigest()
    require(digest == asset['sha256'], f'{name}: bundle digest mismatch')
    original = image_pixels(published)
    rendered = image_pixels(render(doc, [normalised]))
    require(original.size == rendered.size, f'{name}: source and bundle dimensions differ')
    # MuPDF releases round antialiased edge colours differently. Bound every
    # channel of every pixel so a missing black stroke or figure still fails.
    max_delta = max(high for _, high in ImageChops.difference(original, rendered).getextrema())
    require(max_delta <= 24, f'{name}: pixels differ from the official source region ({max_delta})')
    return digest, len(value), max_delta


def verify(question_path, scheme_path):
    pack = json.loads((ROOT / 'data' / 'packs' / BANK / f'{PAPER}.json').read_text())
    bundle = ROOT / 'data' / f'{BANK}-assets' / f'{PAPER}.json'
    require(bundle.stat().st_size <= 12_000_000, 'bundle exceeds marker cap')
    assets = json.loads(bundle.read_text())['assets']
    paper, = (paper for paper in pack['papers'] if paper['paper_id'] == PAPER)
    digests = [hashlib.sha256(path.read_bytes()).hexdigest() for path in (question_path, scheme_path)]
    require(digests == [paper['question_source_sha256'], paper['scheme_source_sha256']],
            'official PDF bytes differ from the catalogue')

    checked = {}
    with fitz.open(question_path) as question_doc, fitz.open(scheme_path) as scheme_doc:
        for number, (marks, question_page, scheme_page) in UNITS.items():
            question_id = f'{PAPER}_Q{number}'
            unit, = (unit for unit in pack['questions'] if unit['question_id'] == question_id)
            p = unit['provenance']
            require(unit['paper_id'] == PAPER and unit['scheme_scope'] == 'full_question'
                    and unit['scheme_question_number'] == unit['question_number'] == number
                    and not unit.get('part_label') and not unit.get('depends_on_question_ids')
                    and not unit.get('response_type') and unit['marks'] == marks,
                    f'{question_id}: identity, response or tariff changed')
            context = unit.get('context', {})
            require(set(context) <= {'official_resources', 'full_question_pdf_url',
                                      'full_scheme_pdf_url', 'official_scheme_required'}
                    and all(item['kind'] == 'question_pdf' for item in context.get('official_resources', [])),
                    f'{question_id}: additional question or scheme context needs review')
            require(digests == [p['question_source_sha256'], p['scheme_source_sha256']],
                    f'{question_id}: source hashes differ from the official papers')
            question_region, = p['source_regions']
            scheme_region, = p['scheme_regions']
            require((question_region['page'], scheme_region['page']) == (question_page, scheme_page),
                    f'{question_id}: published source page changed')
            qwords = question_doc[question_page - 1].get_text('words', clip=fitz.Rect(question_region['bbox']))
            swords = scheme_doc[scheme_page - 1].get_text('words', clip=fitz.Rect(scheme_region['bbox']))
            require([word[4] for word in qwords if 45 <= word[0] <= 55] == [number]
                    and [word[4] for word in qwords if word[4].startswith('[')] == [f'[{marks}]'],
                    f'{question_id}: question label or printed tariff does not match')
            require([word[4] for word in swords if 45 <= word[0] <= 60] == [number]
                    and [word[4] for word in swords if 310 <= word[0] <= 337 and word[4].isdigit()] == [str(marks)],
                    f'{question_id}: scheme label, scope or tariff does not match')
            pins = {}
            edge_deltas = {}
            total = 0
            for field, name, doc, region in (
                ('question_image_url', f'Q{number}.webp', question_doc, question_region),
                ('mark_scheme_image_url', f'Q{number}_scheme.webp', scheme_doc, scheme_region),
            ):
                require(unit['content'][field] == f'assets/{BANK}/{PAPER}/{name}', f'{question_id}: wrong asset route')
                digest, size, max_delta = check_crop(doc, region, name, assets)
                pins[name] = digest
                edge_deltas[name] = max_delta
                total += size
            require(total <= 6_500_000, f'{question_id}: combined evidence exceeds marker cap')
            checked[question_id] = {
                'marks': marks, 'questionPage': question_page, 'schemePage': scheme_page,
                'assets': pins, 'maxRenderChannelDelta': edge_deltas,
            }
    return {'questionSource': digests[0], 'schemeSource': digests[1], 'parts': checked}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('question_pdf', type=Path)
    parser.add_argument('scheme_pdf', type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.question_pdf, args.scheme_pdf), indent=2))
