"""Load source-specific crop and scenario corrections for AQA builders."""

from copy import deepcopy
from html import escape
import json
from pathlib import Path


# Some model answers are images below the last searchable line, sometimes
# at the top of the following page. Pin the source and the old text boundary.
ILLUSTRATIONS = json.loads(Path(__file__).with_name('scheme-illustrations.json').read_bytes())


def scheme_signature(pid):
    review = ILLUSTRATIONS.get(pid)
    return json.dumps(review, sort_keys=True).encode() if review else b''


def include_scheme_illustrations(pid, qp_sha, ms_sha, units, schemes):
    review = ILLUSTRATIONS.get(pid)
    if not review:
        return
    if (review['qp'], review['ms']) != (qp_sha, ms_sha):
        raise ValueError(f'{pid}: changed source for a worked diagram')
    marks = {u['label']: u['marks'] for u in units}
    for item in review['units'].values():
        label = item['label']
        if marks[label] != item['marks'] or schemes[label] not in (item['before'], item['s']):
            raise ValueError(f'{pid} {label}: recheck the worked diagram')
        schemes[label] = deepcopy(item['s'])


def load_source_review(path, paper_id, source_hash):
    correction = json.loads(path.read_text()).get(paper_id, {})
    if correction and correction['question_source_sha256'] != source_hash:
        raise ValueError(f'{paper_id}: reviewed crop source revision mismatch')
    return correction


def reviewed_dependencies(dependencies, scenarios):
    return list(dict.fromkeys([*dependencies, *(label for label, correction in scenarios.items()
                                               if correction.get('link'))]))


def apply_scenarios(scenarios, context, figures, reasons, put, qname):
    for label, correction in scenarios.items():
        if 'region' in correction:
            figures.append({
                'label': correction['label'],
                'source': 'question_paper',
                'image_url': put(f'{qname(label)}_scenario', [correction['region']]),
            })
            reasons.append(f'reviewed scenario from question {label}')
        if 'text' in correction:
            context['shared_stem_html'] = context.get('shared_stem_html', '') + f"<p>{escape(correction['text'])}</p>"
            reasons.append(f'reviewed reference from question {label}')
