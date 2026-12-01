"""Render the verified, public Edexcel 1SP1 sample prompts for Practice.

Use the original combined PDFs as inputs. Only the question-paper pages are
rendered. Photographs and their credits remain in the linked Pearson PDF.
"""

import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
from io import BytesIO
from itertools import pairwise
from pathlib import Path
import json
import re

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / 'data/packs/spanish'
ASSET_DIR = ROOT / 'data/gcsespanish-assets'
SOURCE_DIGESTS = {
    '2F': '20ed3477dcfe8e2534a975ecb9aeed1e2211e6e8874134fe1d5196f9230ba0bb',
    '2H': 'd6cce95a4aaf26889b7c589dabfe9b77081f27aa6f76653c316ab9ac901d85dd',
    '3F': 'ef282d4f188a0d78b444354e87183202d123be872f28ff7ec2aba77861cd6279',
    '3H': '4d57c2f206e029361647972b83944e2ce08ef971813e421f0fc66c8f41ff6f31',
    '4F': '5230271f83509ee223377f828863164292bc97cd8b57554aea20d9ca6b5c41e0',
    '4H': 'bdd2096f244609f6a0eec247522f6a04123d9631d02396198de43d2d709f47ce',
}
BODY_X = (69, 582)
FILLER = re.compile(r'^[\d\s.•…]+$|^(?:BLANK PAGE|TOTAL FOR|\(Source:|Turn over)', re.I)
FINAL_TOTAL = re.compile(r'\(Total for Question \d+ = \d+ marks?\)', re.I)
BOARD_TOTAL = re.compile(r'\(Total for Question (\d+) = (\d+) marks?\)', re.I)


def page_number(url):
    return int(url.rsplit('#page=', 1)[1])


def prompt_crops(page, is_writing_option):
    body = fitz.Rect(BODY_X[0], 76, BODY_X[1], 813)
    blocks = page.get_text('blocks', clip=body, sort=True)
    text = []
    for x0, y0, x1, y1, block, *_ in blocks:
        line = ' '.join(block.split())
        if not line or FILLER.search(line) or (is_writing_option and FINAL_TOTAL.fullmatch(line)):
            continue
        text.append((x0, y0, x1, y1))
    if not text:
        return [], False
    top = min(rect[1] for rect in text) - 5
    bottom = min(body.y1, max(rect[3] for rect in text) + 5)
    # Pearson's margin-strip image objects fall outside the question's text
    # frame. The internal photographs are separate, full-width bands on the
    # pinned pages. Remove the photograph band without obscuring adjacent text.
    photographs = [
        fitz.Rect(item['bbox']) for item in page.get_image_info()
        if fitz.Rect(item['bbox']).intersects(body)
    ]
    ranges = []
    for photo in sorted(photographs, key=lambda rect: rect.y0):
        if photo.y1 <= top or photo.y0 >= bottom:
            continue
        if any(fitz.Rect(rect).intersects(photo) for rect in text):
            raise ValueError(f'Photograph overlaps prompt text on page {page.number + 1}')
        if photo.y0 > top:
            ranges.append((top, photo.y0))
        top = photo.y1
    if top < bottom:
        ranges.append((top, bottom))
    return [fitz.Rect(BODY_X[0], start, BODY_X[1], stop) for start, stop in ranges], bool(photographs)


def encode_image(pieces):
    images = []
    for page, box in pieces:
        pixels = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8), clip=box, alpha=False, annots=False)
        images.append(Image.frombytes('RGB', (pixels.width, pixels.height), pixels.samples))
    gap = 14
    image = Image.new('RGB', (max(part.width for part in images),
                              sum(part.height for part in images) + gap * (len(images) - 1)), 'white')
    y = 0
    for part in images:
        image.paste(part, (0, y))
        y += part.height + gap
    with BytesIO() as buffer:
        image.save(buffer, 'WEBP', lossless=True, method=4)
        data = buffer.getvalue()
    return {'width': image.width, 'height': image.height, 'sha256': sha256(data).hexdigest(),
            'base64': b64encode(data).decode('ascii')}


def build(code, source):
    digest = sha256(source.read_bytes()).hexdigest()
    if digest != SOURCE_DIGESTS[code]:
        raise ValueError(f'Unexpected source revision for {code}')
    paper_id = f'EDX_1SP1_SAMPLE_1_{code}'
    path = PACK_DIR / f'{paper_id}.json'
    pack = json.loads(path.read_text(encoding='utf-8'))
    paper = pack['papers'][0]
    questions = pack['questions']
    scheme = page_number(paper['full_mark_scheme_pdf_url'])
    starts = [page_number(q['provenance']['question_source_url']) for q in questions]
    assets = {}
    with fitz.open(source) as doc:
        for q, (start, end) in zip(questions, pairwise([*starts, scheme]), strict=True):
            pieces = []
            options = '(' in q['question_number']
            photos = []
            totals = []
            for i in range(start, end):
                page = doc[i - 1]
                if 'TOTAL FOR PAPER' in page.get_text() and i != start and not pieces:
                    raise ValueError(f'Unexpected page layout in {paper_id}')
                boxes, has_photo = prompt_crops(page, options)
                pieces.extend((page, box) for box in boxes)
                totals.extend(BOARD_TOTAL.findall(' '.join(page.get_text().split())))
                if has_photo:
                    photos.append(i)
                if totals:
                    break
            if not options and (q['question_number'], str(q['marks'])) not in totals:
                raise ValueError(f'Could not reconcile the printed tariff for {q["question_id"]}: {totals}')
            if options:
                cover = doc[start - 1].get_text()
                if not re.search(rf'\({q["marks"]}\)', cover):
                    raise ValueError(f'Could not verify the option tariff for {q["question_id"]}')
            if not pieces:
                raise ValueError(f'No prompt crop for {q["question_id"]}')
            name = q['question_id'].removeprefix(paper_id + '_') + '.webp'
            assets[name] = encode_image(pieces)
            q['content']['question_image_url'] = f'assets/gcsespanish/{paper_id}/{name}'
            recording_start = q['provenance'].get('recording_start')
            q['content']['question_html'] = (
                f'<p>In the downloaded recording, start at {escape(recording_start)}.</p>'
                if recording_start else ''
            )
            resource_list = q['context']['official_resources']
            resource_list[:] = [r for r in resource_list if r['kind'] != 'figure_pdf']
            for page in photos:
                source_url = q['provenance']['question_source_url'].split('#', 1)[0]
                resource_list.append({'kind': 'figure_pdf', 'label': f'Open Pearson’s photograph (PDF, page {page})',
                                      'url': f'{source_url}#page={page}'})
            q['provenance']['question_source_sha256'] = digest
            q['provenance']['inline_prompt_pdf_pages'] = list(dict.fromkeys(page.number + 1 for page, _ in pieces))
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    (ASSET_DIR / f'{paper_id}.json').write_text(json.dumps({'paper_id': paper_id, 'assets': assets},
        separators=(',', ':')) + '\n', encoding='utf-8')
    path.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{code}: {len(assets)} question prompts')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path, help='Directory of verified <paper_code>.pdf sources')
    args = parser.parse_args()
    for component in SOURCE_DIGESTS:
        build(component, args.cache / f'{component}.pdf')
