"""Replay reviewed 7367 prompts, response grids and supplied results.

A reviewed shared result is not another question. Use the source areas in
the order printed. Reuse an exact published image where possible so that
rebuilding with a new renderer does not invalidate a saved attempt.
"""
from base64 import b64decode
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

from tools.boards.aqa.maths import render
from tools.boards.common.packs import ROOT


REVIEWS = json.loads(Path(__file__).with_name('further-maths-prompts.json').read_bytes())


def draw(doc, item):
    areas = item['areas']
    for area in areas:
        left, top, right, bottom = area['bbox']
        if not (1 <= area['page'] <= len(doc) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError('Invalid source region for ' + item['name'])
    zoom = item.get('scale', 1.55)
    if not item.get('horizontal'):
        return render(doc, areas, zoom=zoom, gap=item.get('gap', 9), align=item.get('align', 'left'))[0]
    # The two terms of the centre-of-mass expression share a baseline.
    pieces = [Image.open(BytesIO(render(doc, [area], zoom=zoom)[0])).convert('RGB') for area in areas]
    line = Image.new('RGB', (sum(p.width for p in pieces), max(p.height for p in pieces)), 'white')
    x = 0
    for piece in pieces:
        line.paste(piece, (x, 0))
        x += piece.width
    output = BytesIO()
    line.save(output, format='WEBP', lossless=True)
    return output.getvalue()


def restore(pid, questions, assets, qp, ms, *, published=ROOT):
    review = REVIEWS.get(pid)
    if not review:
        return
    if (sha256(Path(qp.name).read_bytes()).hexdigest() != review['qp']
            or sha256(Path(ms.name).read_bytes()).hexdigest() != review['ms']):
        raise ValueError(f'{pid}: changed source for reviewed material')
    atlas = published / 'data/aqaalfmath-assets' / (pid + '.json')
    existing = json.loads(atlas.read_bytes())['assets'] if atlas.is_file() else {}
    rows = {q['question_id']: q for q in questions if not q.get('historical_only')}
    position = {uid: i for i, uid in enumerate(rows)}
    prefix = f'assets/aqaalfmath/{pid}/'

    def image(item):
        name = item['name']
        entry = existing.get(name)
        if entry and entry['sha256'] == item['sha256']:
            data = b64decode(entry['base64'], validate=True)
            if sha256(data).hexdigest() != item['sha256']:
                raise ValueError(f'{pid}: invalid original image {name}')
        else:
            data = draw(qp, item)
        assets[name] = data
        return prefix + name

    for key, rule in review['units'].items():
        uid = pid + '_' + key
        q = rows[uid]
        v = q['provenance']
        if (q['marks'] != rule['marks'] or v['original_parts'] != [rule['label']]
                or v['question_source_sha256'] != review['qp'] or v['scheme_source_sha256'] != review['ms']):
            raise ValueError(f'{uid}: changed source or task')
        if 'after' in rule:
            ids = [pid + '_' + item for item in rule['after']]
            if any(position[ref] >= position[uid] for ref in ids):
                raise ValueError(f'{uid}: changed prerequisite order')
            q['depends_on_question_ids'] = ids
        if 'prompt' in rule:
            v['source_regions'] = deepcopy(rule['prompt']['areas'])
            q['content']['question_image_url'] = image(rule['prompt'])
        if 'context' in rule:
            ctx = q['context']
            ctx.pop('stem_image_url', None)
            ctx.pop('intros', None)
            for field in ['between_parts_regions', 'named_context', 'context_dropped']:
                v.pop(field, None)
            v['context_regions'] = []
            for item in rule['context']:
                url = image(item)
                if 'label' in item:
                    ctx.setdefault('intros', []).append({'label': item['label'], 'image_url': url})
                elif 'stem_image_url' not in ctx:
                    ctx['stem_image_url'] = url
                else:
                    raise ValueError(f'{uid}: duplicated introductory material')
                v['context_regions'].extend(deepcopy(item['areas']))
