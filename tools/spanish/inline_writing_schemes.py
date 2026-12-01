"""Add Pearson 1SP1 writing assessment grids from the pinned sample PDFs.

Run with a directory containing 4F.pdf and 4H.pdf. Existing prompt assets are
preserved. The final translation includes the adjacent model-response page.
"""
import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DIGESTS = {'4F': '5230271f83509ee223377f828863164292bc97cd8b57554aea20d9ca6b5c41e0', '4H': 'bdd2096f244609f6a0eec247522f6a04123d9631d02396198de43d2d709f47ce'}
PAGES = {'4F': {'1': [18], '2': [19], '3': [20], '4': [24, 25]}, '4H': {'1': [18], '2': [22], '3': [23, 24]}}

def render(doc, pages):
    images = []
    for n in pages:
        page = doc[n - 1]
        pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False, annots=False)
        images.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
    image = Image.new('RGB', (max(i.width for i in images), sum(i.height for i in images) + 14 * (len(images)-1)), 'white')
    y = 0
    for i in images:
        image.paste(i, (0, y)); y += i.height + 14
    out = io.BytesIO(); image.save(out, 'WEBP', lossless=True, method=4); data = out.getvalue()
    return {'width': image.width, 'height': image.height, 'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode('ascii')}

for code, expected in DIGESTS.items():
    source = Path(sys.argv[1]) / (code + '.pdf')
    if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
        raise ValueError('Unexpected PDF: ' + str(source))
    paper_id = 'EDX_1SP1_SAMPLE_1_' + code
    asset_path = ROOT / 'data/gcsespanish-assets' / (paper_id + '.json')
    pack_path = ROOT / 'data/packs/spanish' / (paper_id + '.json')
    assets = json.loads(asset_path.read_text()); pack = json.loads(pack_path.read_text())
    with fitz.open(source) as doc:
        for number, pages in PAGES[code].items():
            assets['assets']['Q' + number + '_scheme.webp'] = render(doc, pages)
        for q in pack['questions']:
            number = q['question_number'].split('(')[0]
            q['content']['mark_scheme_image_url'] = f'assets/gcsespanish/{paper_id}/Q{number}_scheme.webp'
            q['provenance']['inline_scheme_pdf_pages'] = PAGES[code][number]
    asset_path.write_text(json.dumps(assets, separators=(',', ':')) + '\n')
    pack_path.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + '\n')
    print(code, len(pack['questions']))
