"""AQA GCSE Economics, one complete prompt and one key cell per question.

The ten multiple-choice questions have a tariff above the choices. A table
heading can start after the tariff, and the next prompt can start on another
page. The official key is two side-by-side columns (1–5, 6–10). Pin the page
and four normalized edges per prompt and cell to each source edition.
"""
from hashlib import sha256
import json
from pathlib import Path

REVIEW = json.loads(Path(__file__).with_name('economics-rows.json').read_text())


def apply(pid, questions, assets, qp, ms, render, *, draw=True):
    review = REVIEW.get(pid)
    if not review:
        return
    if (sha256(qp.read_bytes()).hexdigest(), sha256(ms.read_bytes()).hexdigest()) != (review['qp'], review['ms']):
        raise ValueError(f'{pid}: new source edition needs its own key layout')
    by_id = {q['question_id']: q for q in questions}
    for i, (key, item) in enumerate(review['units'].items(), 1):
        q = by_id[pid + '_' + key]
        source = q['provenance']
        if (q['marks'] != 1 or q['question_number'] != str(i)
                or source['question_paper_sha256'] != review['qp']
                or source['mark_scheme_sha256'] != review['ms']):
            raise ValueError(f'{pid}: changed multiple-choice unit {key}')
        for kind, path, bounds, field in [
            ('question', qp, item['q'], 'question_image_url'),
            ('scheme', ms, item['s'], 'mark_scheme_image_url'),
        ]:
            page, *box = bounds
            if not (0 < box[0] < box[2] <= 1 and 0 < box[1] < box[3] <= 1):
                raise ValueError(f'{pid} {key}: invalid {kind} region')
            source[kind + '_regions'] = [{'page': page, 'bbox': box}]
            if draw:
                filename = Path(q['content'][field]).name
                assets[filename] = render(path, source[kind + '_regions'])
        q['scheme_scope'] = 'part'
