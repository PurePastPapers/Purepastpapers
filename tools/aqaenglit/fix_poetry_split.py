"""AQA GCSE English Literature 8702: move each printed anthology poem back to its question.

In the anthology section each question prints its named poem on the page after the
question, so the crop of question N+1 (and of the first unseen-poetry question) began with question N's poem. This moves the part
of each anthology crop above the next cluster heading ("Power and conflict", ...) onto the
end of the previous anthology question's crop. Images live in the base64 catalogues
data/aqagcseenglit-assets/<paper>.json under unchanged names.

Usage: python3 tools/aqaenglit/fix_poetry_split.py [--write]
"""
import base64, glob, hashlib, io, json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parents[2]
WRITE = '--write' in sys.argv
HEAD = re.compile(r'^(powerandconflict|worldsandlives|loveandrelationships|thepoemsyouhavestudied|sectionc|unseenpoetry|answerbothquestion)', re.I)
ocr = RapidOCR()


def is_anthology(q, img_text):
    return 'anthology' in img_text or q['paper_id'].endswith('_1P') or (q.get('section') == 'Section B' and int(q['question_number']) >= 25)


def load(cat, name):
    return Image.open(io.BytesIO(base64.b64decode(cat[name]['base64']))).convert('RGB')


def store(cat, name, img):
    buf = io.BytesIO(); img.save(buf, 'WEBP', lossless=True); data = buf.getvalue()
    cat[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}


def split_row(img):
    """Top of the first cluster heading, moved up into the blank band above it; None if no heading or nothing above it."""
    res, _ = ocr(np.array(img))
    for box, text, _ in res or []:
        if HEAD.match(re.sub(r'\W', '', text).lower()):
            top = int(min(p[1] for p in box))
            if top < 60:
                return None
            g = np.array(img.convert('L'))
            y = top - 2
            while y > 0 and g[y].min() < 200:  # walk up to a blank row
                y -= 1
            return y
    return None


POETS = ['Lord Byron', 'Percy Bysshe Shelley', 'Robert Browning', 'Elizabeth Barrett Browning', 'Thomas Hardy', 'Maura Dooley',
         'Charlotte Mew', 'Cecil Day-Lewis', 'Charles Causley', 'Seamus Heaney', 'Simon Armitage', 'Carol Ann Duffy', 'Owen Sheers',
         'Daljit Nagra', 'Andrew Waterhouse', 'William Blake', 'William Wordsworth', 'Alfred Lord Tennyson', 'Wilfred Owen', 'Ted Hughes',
         'Jane Weir', 'Imtiaz Dharker', 'Carol Rumens', 'John Agard', 'Beatrice Garland', 'Emily Bronte', 'George Eliot', 'James Berry',
         'Raman Mundair', 'Shamshad Khan', 'Seni Seneviratne', 'Liz Berry', 'Louisa Adjoa Parker', 'Raymond Antrobus', 'Roger Robinson',
         'Grace Nichols', 'Caleb Femi']
POET = {re.sub(r'\W', '', p).lower() for p in POETS}


def poem_end(img):
    """Row just below the first anthology poem (its right-aligned poet credit and the frame under it); None if none."""
    res, _ = ocr(np.array(img))
    g = np.array(img.convert('L'))
    for box, text, _ in sorted(res or [], key=lambda r: r[0][0][1]):
        if re.sub(r'\W', '', text).lower().replace('e\u0308', 'e') in POET or re.sub(r'\W', '', text).lower() in POET:
            y = int(max(p[1] for p in box)) + 1
            limit = min(g.shape[0] - 1, y + 60)
            line = next((r for r in range(y, limit) if (g[r] < 128).mean() > 0.5), None)
            if line is not None:
                y = line
                while y < g.shape[0] - 1 and g[y].min() < 200:
                    y += 1
            return y if y < g.shape[0] - 40 else None
    return None


def main():
    changed = 0
    for pack in sorted(glob.glob(str(ROOT / 'data/packs/aqagcseenglit/AQA_8702_*.json'))):
        d = json.loads(Path(pack).read_text())
        if all(q.get('provenance', {}).get('extraction_version') == '8702-essay-grids-1' for q in d['questions']):
            continue  # The imported anthology pages already follow the verified PDF boundaries.
        pid = d['questions'][0]['paper_id']
        cpath = ROOT / f'data/aqagcseenglit-assets/{pid}.json'
        catalogue = json.loads(cpath.read_text()); cat = catalogue['assets']
        units = [q for q in d['questions'] if q['paper_id'].endswith('_1P') or
                 (q.get('section') == 'Section B' and q['question_number'].isdigit() and int(q['question_number']) >= 25)]
        units.sort(key=lambda q: int(q['question_number']))
        # the unseen-poetry crop that follows also began with the last anthology poem
        after = [q for q in d['questions'] if q.get('section') == 'Section C']
        if units and after:
            units.append(after[0])
        for prev, cur in zip(units, units[1:]):
            pn = prev['content']['question_image_url'].split('/')[-1]
            cn = cur['content']['question_image_url'].split('/')[-1]
            img = load(cat, cn)
            y = poem_end(img) if cur.get('section') == 'Section C' else split_row(img)
            if y is None:
                continue
            top, rest = img.crop((0, 0, img.width, y)), img.crop((0, y, img.width, img.height))
            p = load(cat, pn)
            w = max(p.width, top.width)
            joined = Image.new('RGB', (w, p.height + top.height + 20), 'white')
            joined.paste(p, (0, 0)); joined.paste(top, (0, p.height + 20))
            print(f'{pid}: move {y}px of Q{cur["question_number"]} onto Q{prev["question_number"]}')
            changed += 1
            if WRITE:
                store(cat, pn, joined); store(cat, cn, rest)
        if WRITE:
            cpath.write_text(json.dumps(catalogue, separators=(',', ':')) + '\n')
    print('moves:', changed)


if __name__ == '__main__':
    main()
