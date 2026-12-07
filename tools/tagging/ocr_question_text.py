"""OCR question images for banks that have no preview_text, caching text by question id.

Usage: python3 tools/tagging/ocr_question_text.py SUBJECT_ID [SUBJECT_ID ...]
Writes tools/tagging/ocr_cache/<SUBJECT_ID>.json ({question_id: text}).
Images come from data/<slug>-assets/<paper_id>.json base64 catalogues.
"""
import base64, io, json, sys
from pathlib import Path
from rapidocr_onnxruntime import RapidOCR
from PIL import Image
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from textclf import DATA, questions
OUT = Path(__file__).parent / 'ocr_cache'
OUT.mkdir(exist_ok=True)
ocr = RapidOCR()
ALL = '--all' in sys.argv  # also OCR questions that already have preview_text
for sid in [a for a in sys.argv[1:] if not a.startswith('--')]:
    path = OUT / f'{sid}.json'
    cache = json.loads(path.read_text()) if path.exists() else {}
    cats = {}
    for i, q in enumerate(questions(sid)):
        if len(cache.get(q['question_id'], '')) >= 15 or (len(q.get('preview_text') or '') >= 30 and not ALL):
            continue
        url = (q.get('content') or {}).get('question_image_url') or ''
        parts = url.split('/')  # assets/<slug>/<paper>/<file>
        if len(parts) < 4:
            continue
        cat = DATA / f'{parts[1]}-assets' / f'{parts[2]}.json'
        if cat not in cats:
            cats[cat] = json.loads(cat.read_text())['assets'] if cat.exists() else {}
        a = cats[cat].get(parts[3])
        if not a:
            continue
        img = Image.open(io.BytesIO(base64.b64decode(a['base64']))).convert('RGB')
        res, _ = ocr(np.array(img))
        if not res or sum(len(r[1]) for r in res) < 15:
            # thin strips defeat text detection: pad and upscale, then retry
            big = Image.new('RGB', (img.width + 80, img.height + 160), 'white')
            big.paste(img, (40, 80))
            res, _ = ocr(np.array(big.resize((big.width * 2, big.height * 2))))
        cache[q['question_id']] = ' '.join(r[1] for r in (res or []))[:600]
        if i % 50 == 0:
            path.write_text(json.dumps(cache, ensure_ascii=False))
    path.write_text(json.dumps(cache, ensure_ascii=False, indent=0))
    print(sid, len(cache), flush=True)
