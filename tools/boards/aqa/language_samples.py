"""Rebuild AQA 8652/8662/8692 specimen crops from the reviewed exercise map.

Run python -m tools.boards.aqa.language_samples DIR to verify, or add --write.
DIR contains official PDFs named by their original filename or SHA-256. The
compact map uses 1-based PDF pages and top/bottom fractions. Its keys are stable
record suffixes, even for a dictation where the original importer reused the
previous number. Its labels describe the original tariff sequence for checking
imports. Student references are taken from the actual section and exercise.

Keep a shared source, table, photo or example outside each answer box. Each
reading sentence has two separate one-mark grid rows. Writing alternatives get
their common rubric plus only the guidance for the option being marked.
"""
import argparse
from base64 import b64encode
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from tools.boards.aqa.written_bank import REPO, VERSION, render, slug_of

HERE = Path(__file__).resolve().parent
REVIEW = json.loads((HERE / 'language-samples.json').read_text())
SUBJECTS = {'8652': 'AQA_GCSE_FREN_8652', '8662': 'AQA_GCSE_GERM_8662', '8692': 'AQA_GCSE_SPAN_8692'}


def regions(items, scheme=False, translation=False):
    result = []
    for page, top, bottom in items:
        if not isinstance(page, int) or page < 1 or not 0 <= top < bottom <= 1:
            raise ValueError('Invalid language specimen region')
        # On translation grids the printed parent spans multiple sentences.
        # Skip that column when isolating a pair of marks.
        left = .114 if translation else .052
        result.append({'page': page, 'bbox': [left, top, .952 if scheme else .907, bottom]})
    return result


def inputs(paper, directory):
    review = REVIEW[paper['paper_id']]
    for key, url in [('qp', 'full_paper_pdf_url'), ('ms', 'full_mark_scheme_pdf_url')]:
        path = directory / Path(paper[url]).name
        if not path.is_file():
            path = directory / (review[key] + '.pdf')
        yield path


def apply(paper, questions, images, qp, ms, *, draw=True):
    pid = paper['paper_id']
    review = REVIEW[pid]
    slug = slug_of(paper['subject_id'])
    for path, name in [(qp, 'qp'), (ms, 'ms')]:
        if sha256(path.read_bytes()).hexdigest() != review[name]:
            raise ValueError(f'{pid} {name}: source edition changed')
    expected = [pid + '_' + key for key in review['units']]
    if expected != [q['question_id'] for q in questions] or expected != paper['question_ids']:
        raise ValueError(f'{pid}: check the question sequence')
    prefix = f'assets/{slug}/{pid}/'
    material = {}
    for key, (title, blocks) in review['material'].items():
        name = 'source_' + key + '.webp'
        locs = regions(blocks)
        if draw:
            images[name] = render(qp, locs)
        figure = {'source': 'question_paper', 'label': title, 'image_url': prefix + name}
        material[key] = (figure, locs)

    for q in questions:
        qid = q['question_id']
        suffix = qid[len(pid) + 1:]
        u = review['units'][suffix]
        prov = q['provenance']
        if (q['marks'], q['paper_id'], prov['question_paper_sha256'], prov['mark_scheme_sha256']) != (
                u['marks'], pid, review['qp'], review['ms']):
            raise ValueError(f'{qid}: check source and tariff')
        if (q.get('part_label') or q['question_number']) != u['label'] and (
                not u.get('reference') or q.get('printed_reference') != u['reference']):
            raise ValueError(f'{qid}: unexpected exercise')
        if 'reference' in u:
            q['printed_reference'] = u['reference']
        if u['task'] == 'Dictation':
            q['parent_question_id'] = pid + '_DICTATION'
            q['question_number'] = 'B'
            q.pop('part_label', None)
        if u.get('translation'):
            q['part_label'] = u['reference'].split(' · ')[1]
        q['assessment_section'] = u['task']
        q['primary_spec_points'] = u['points'][:1]
        q['crossover_spec_points'] = u['points'][1:]
        q['scheme_scope'] = u.get('scope', 'part' if q.get('part_label') != q['question_number'] else 'question')
        if u['task'] == 'Dictation':
            q['scheme_scope'] = 'question'
        ctx = q.setdefault('context', {})
        if paper['paper_code'].startswith('L'):
            audio = [r for r in ctx.get('official_resources', []) if r.get('url', '').endswith('.mp3')]
            if len(audio) != 1:
                raise ValueError(f'{qid}: check the listening track')
            audio[0]['kind'] = 'audio'
        if 'material' in u:
            shared = [material[key] for key in u['material']]
            ctx['figures'] = [fig for fig, _ in shared]
            prov['context_regions'] = [box for _, boxes in shared for box in boxes]
        prov.update(tag_review='source_reviewed', tag_confidence=1,
                    tag_basis='Printed exercise, task instructions and AQA GCSE themes for first exams in 2026',
                    question_regions=regions(u['prompt']),
                    scheme_regions=regions(u['scheme'], scheme=True, translation=u.get('translation', False)))
        for key, field, source, locs in [
            (suffix + '.webp', 'question_image_url', qp, prov['question_regions']),
            (suffix + '_scheme.webp', 'mark_scheme_image_url', ms, prov['scheme_regions']),
        ]:
            if q['content'][field] != prefix + key:
                raise ValueError(f'{qid}: unexpected asset name')
            if draw:
                images[key] = render(source, locs)


def replay(directory, write=False, code=None, available_only=False):
    completed = []
    for pid in REVIEW:
        subject_code = pid.split('_')[1]
        if code and code != subject_code:
            continue
        slug = slug_of(SUBJECTS[subject_code])
        path = REPO / 'data/packs' / slug / (pid + '.json')
        atlas = REPO / 'data' / (slug + '-assets') / (pid + '.json')
        pack = json.loads(path.read_bytes())
        before = deepcopy(pack)
        paper = pack['papers'][0]
        qp, ms = inputs(paper, directory)
        if available_only and (not qp.is_file() or not ms.is_file()):
            continue
        images = {}
        apply(paper, pack['questions'], images, qp, ms)
        catalogue = json.loads(atlas.read_bytes())
        new = {key: {'sha256': sha256(data).hexdigest(), 'base64': b64encode(data).decode()}
               for key, data in sorted(images.items())}
        if set(catalogue['assets']) - set(new):
            raise ValueError(f'{pid}: check the unrecognised images')
        pack['build_signature'] = sha256(json.dumps([paper, pack['questions']], sort_keys=True).encode()
                                         + VERSION.encode()).hexdigest()
        changed = pack != before or new != catalogue['assets']
        if changed:
            if not write:
                raise ValueError(f'{pid}: stale specimen content')
            catalogue['assets'] = new
            path.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + '\n')
            atlas.write_text(json.dumps(catalogue, separators=(',', ':')) + '\n')
        print(pid, len(pack['questions']), 'updated' if changed else 'verified', flush=True)
        completed.append(pid)
    return completed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    replay(args.sources, args.write)
