"""Render bounded Food assets to virtual catalogues from pinned official PDFs."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MAPS = Path(__file__).with_name('maps')
# Each entry is (name, [(1-based page, rectangle in PDF points), ...]).
# Two adjacent photographs are stacked in their printed order.
STIMULUS = (75, 85, 520, 760)
ASSETS = {
    2018: [('page2.webp', [(2, STIMULUS)]), ('q2-graphs.webp', [(4, (54, 164, 540, 340))])],
    2019: [('page2.webp', [(2, STIMULUS)])],
    2020: [('page2.webp', [(2, STIMULUS)]), ('page5.webp', [(5, (95, 190, 500, 265))])],
    2021: [('page2.webp', [(2, STIMULUS)]), ('q2a.webp', [(5, (168, 162, 419, 391))])],
    2022: [('page2.webp', [(2, STIMULUS)]), ('page5.webp', [(5, (139, 162, 450, 450))]), ('page12.webp', [(12, (195, 130, 390, 421))])],
    2023: [('page2.webp', [(2, STIMULUS)]), ('page15.webp', [(15, (110, 118, 511, 386))])],
    2024: [('page2.webp', [(2, STIMULUS)]), ('q6a.webp', [(14, (238, 135, 357, 253))])],
    2025: [('page2.webp', [(2, STIMULUS)]),
           ('page9.webp', [(9, (61, 257, 192, 361)), (9, (60, 548, 193, 652))]),
           ('page10.webp', [(10, (61, 233, 192, 337)), (10, (60, 428, 193, 535))])],
}


def render(document, regions):
    frames = []
    for page, coordinates in regions:
        pix = document[page - 1].get_pixmap(matrix=fitz.Matrix(1.7, 1.7), clip=fitz.Rect(coordinates), alpha=False)
        frames.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
    image = Image.new('RGB', (max(f.width for f in frames), sum(f.height for f in frames) + 12 * (len(frames) - 1)), 'white')
    y = 0
    for frame in frames:
        image.paste(frame, (0, y))
        y += frame.height + 12
    output = BytesIO()
    image.save(output, format='WEBP', lossless=True, method=6)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True, help='Directory containing YEAR.pdf official question papers')
    parser.add_argument('years', nargs='*', type=int, help='Years to render; defaults to all')
    args = parser.parse_args()
    for year in args.years or sorted(ASSETS):
        config = json.loads((MAPS / f'{year}.json').read_text())
        source = args.sources / f'{year}.pdf'
        if sha256(source.read_bytes()).hexdigest() != config['question_source_sha256']:
            raise ValueError(f'{year}: unexpected question paper revision')
        with fitz.open(source) as pdf:
            assets = {}
            for name, regions in ASSETS[year]:
                payload = render(pdf, regions)
                assets[name] = {'sha256': sha256(payload).hexdigest(), 'base64': base64.b64encode(payload).decode('ascii')}
        paper_id = config['paper']['paper_id']
        output = ROOT / 'data/gcsefood-assets' / f'{paper_id}.json'
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({'format': 'lossless-webp-catalogue-v1', 'paper_id': paper_id, 'assets': assets}, separators=(',', ':')) + '\n')
        print(f'{paper_id}: {len(assets)} assets')


if __name__ == '__main__':
    main()
