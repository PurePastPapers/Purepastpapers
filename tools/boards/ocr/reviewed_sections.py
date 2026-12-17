"""Edition-pinned OCR reading and levels-of-response boundaries.

Keep the assigned unit IDs, topic selections and original prompt assets. Recut
the scheme from its PDF, including each task's level grid. For the two duplicate
June 2025 standard PDFs the separate A4 18pt edition supplies the actual tasks.
Use the named file inside OCR's ZIP, never the earlier paper under the 2025 URL.
"""
import base64
import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

import fitz

from tools.boards.common.packs import ROOT
from tools.boards.ocr.crop_regions import render

SECTIONS = json.loads(Path(__file__).with_suffix('.json').read_text())
JUDAISM = 'OCR_J625_2024_JUNE_03'


def checked(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'New OCR edition, review the source before rebuilding {expected[:10]}')
    return data


def regions(rows, prompt=False):
    edge = .035 if prompt else .019
    return [{'page': n, 'bbox': [edge, start, 1-edge, stop]} for n, start, stop in rows]


def assets_at(slug, pid):
    catalog = json.loads((ROOT / 'data' / f'{slug}-assets' / f'{pid}.json').read_text())
    return {name: checked(base64.b64decode(row['base64'], validate=True), row['sha256'])
            for name, row in catalog['assets'].items()}


def archived_units(slug, pid, old, assets, archive):
    """Retain the original prompts with their matching 2024 scheme for historical attempts only."""
    other_id = pid.replace('_2025_', '_2024_')
    source = json.loads((ROOT / 'data/packs' / slug / f'{other_id}.json').read_text())
    earlier = [q for q in source['questions'] if not q.get('historical_only')]
    previous_images = assets_at(slug, other_id)
    archived = []
    for q, previous in zip(old, earlier, strict=True):
        if any(q.get(k) != previous.get(k) for k in ('question_number', 'marks', 'part_label')):
            raise ValueError('The duplicate edition no longer matches the 2024 units')
        image = Path(q['content']['question_image_url']).name
        if assets[image] != previous_images[image]:
            raise ValueError('The historical prompt differs from the earlier sitting')
        v = previous['provenance']
        if (v.get('question_paper_sha256') or v.get('question_source_sha256')) != archive['superseded']:
            raise ValueError('Expected the verified earlier edition')
        entry = deepcopy(previous)
        # Keep the original asset namespace and IDs. Never record a prior
        # score against the different 2025 tasks even if their tariffs match.
        entry.update(historical_only=True, include_in_custom_pool=False, paper_id=pid,
                     question_id=q['question_id'], parent_question_id=q['parent_question_id'],
                     scheme_source_note='The original 2025 link supplied the June 2024 question. '
                                        'This saved attempt now shows the matching June 2024 mark scheme.')
        def relocate(value):
            if isinstance(value, dict):
                return {k: relocate(w) for k, w in value.items()}
            if isinstance(value, list):
                return [relocate(w) for w in value]
            if isinstance(value, str) and value.startswith(f'assets/{slug}/{other_id}/'):
                assets[Path(value).name] = previous_images[Path(value).name]
                return value.replace(other_id, pid)
            return value
        archived.append(relocate(entry))
    return archived


def alternate(paper, edition, directory, sources, fetch):
    info = edition['archive']
    archive = sources / Path(info['url']).name
    if not archive.exists() and fetch:
        # The two URLs and their checksums are fixed by the reviewed manifest.
        with urlopen(info['url'], timeout=60) as response:
            archive.write_bytes(checked(response.read(), info['sha256']))
    checked(archive.read_bytes(), info['sha256'])
    with ZipFile(archive) as z:
        qp = Path(directory) / 'question.pdf'
        qp.write_bytes(checked(z.read(info['name']), edition['qp']))
    resource = {'kind': 'question_archive', 'url': info['url'],
                'label': 'OCR ' + Path(info['name']).stem + ' (ZIP)'}
    existing = [r for r in paper.get('assessment_resources', []) if r['url'] != resource['url']]
    paper.update(full_paper_pdf_url=None, official_source_url=info['listing'], question_source_sha256=edition['qp'],
                 assessment_resources=[resource, *existing],
                 assessment_note='These questions use OCR’s June 2025 large-print edition. '
                                 'The standard link supplied the June 2024 paper. Use the 18pt paper inside the ZIP.')
    return qp, resource


def rebuild(pid, slug, scheme, sources, *, qp=None, fetch=False):
    edition = SECTIONS[pid]
    original = json.loads((ROOT / 'data/packs' / slug / f'{pid}.json').read_text())
    paper = original['papers'][0]
    checked(scheme.read_bytes(), edition['ms'])
    assets = assets_at(slug, pid)
    active = [q for q in original['questions'] if not q.get('historical_only')]
    old = [q for q in original['questions'] if q.get('historical_only')]
    english = pid.startswith('OCR_J351_')
    if pid == JUDAISM:
        if len(active) == 9:
            extra = deepcopy(active[-1])
            extra.update(question_id=pid+'_Q02_U05', part_label='(e)', scheme_question_number='2(e)',
                         marks=15, difficulty='hard', extended_response=True, estimated_minutes=14)
            active.append(extra)
        paper.update(available_marks=63, coverage_status='complete')
    with TemporaryDirectory() as directory:
        archive = edition.get('archive')
        if archive:
            qp, resource = alternate(paper, edition, directory, sources, fetch)
            old = archived_units(slug, pid, old or active, assets, archive)
        elif qp:
            checked(qp.read_bytes(), edition['qp'])

        for q, task in zip(active, edition['units'], strict=True):
            v = q['provenance']
            label = q['part_label'] if english else q['question_number'] + q['part_label']
            if (label != task['label'] or (not archive and q['marks'] != task['marks'])
                    or (v.get('mark_scheme_sha256') or v.get('scheme_source_sha256')) != edition['ms']):
                raise ValueError(f'{pid} {label}: changed label, tariff or scheme')
            if not archive and (v.get('question_paper_sha256') or v.get('question_source_sha256')) != edition['qp']:
                raise ValueError(f'{pid} {label}: changed question source')
            if archive:
                q['question_id'] = q['question_id'].removesuffix('_ED25') + '_ED25'
                q['parent_question_id'] = q['parent_question_id'].removesuffix('_ED25') + '_ED25'
                q['marks'] = task['marks']
                q['estimated_minutes'] = max(1, round(q['marks'] * paper['duration_minutes'] / paper['total_marks']))
                v.update(archive_sha256=archive['sha256'], archive_member=archive['name'])
                v['question_paper_sha256' if english else 'question_source_sha256'] = edition['qp']
                if not english:
                    v.pop('question_source_url', None)
                    v.update(context_regions=[], tag_basis='June 2025 OCR Islam paper and scheme',
                             tag_review='source_reviewed', printed_tariffs=[q['marks']])
                    v.pop('tag_confidence', None)
                    q['context'] = {'full_scheme_pdf_url': paper['full_mark_scheme_pdf_url'],
                                    'official_scheme_required': True, 'official_resources': [resource]}
            q['crossover_spec_points'] = [] if 'point' in task else q.get('crossover_spec_points', [])
            if 'point' in task:
                q['primary_spec_points'] = [task['point']]
            if english:
                q['section'] = 'Section A' if int(q['question_number']) <= 4 else 'Section B'
                if q['section'] == 'Section A':
                    insert = edition['insert']
                    if paper['insert_pdf_url'] != insert['url']:
                        raise ValueError('The OCR reading insert changed')
                    ctx = q.setdefault('context', {})
                    ctx['official_resources'] = [{'kind':'source_booklet', 'label':'Official reading insert (PDF)',
                                                  'url':insert['url']}]
                    v['insert_source_sha256'] = insert['sha256']
                    missing = insert.get('redacted_pages', [])
                    if 4 in missing or (5 in missing and q['question_number'] != '1'):
                        names = 'both reading texts' if 4 in missing else 'Text 2'
                        ctx['required_stimulus_unavailable'] = f'OCR removed {names} from the public insert.'
                        q['include_in_custom_pool'] = False
            stem = q['question_id'][len(pid)+1:]
            prefix = f'assets/{slug}/{pid}/'
            if task.get('prompt'):
                rr = regions(task['prompt'], prompt=True)
                v['question_regions' if english else 'source_regions'] = rr
                if not english:
                    with fitz.open(qp) as doc:
                        page = doc[rr[0]['page']-1]
                        clip = fitz.Rect(*(x * n for x,n in zip(rr[0]['bbox'], [page.rect.width, page.rect.height]*2)))
                        preview = ' '.join(re.sub(r'[_\.]{3,}', ' ', page.get_text(clip=clip)).split())
                        q['preview_text'] = preview[:160]
                if pid == JUDAISM:
                    v.update(printed_tariffs=[15], original_parts=['(e)'], context_regions=[],
                             tag_basis='Judaism, rites of passage and the role of women', tag_review='source_reviewed')
                    v.pop('tag_confidence',None)
                    url = paper['full_paper_pdf_url'] + '#page=8'
                    v['question_source_url'] = url
                    q['context'].update(full_question_pdf_url=url, official_resources=[
                        {'kind':'question_pdf', 'label':'Official full question paper (PDF)', 'url':url}])
                assets[stem+'.webp'] = render(qp, rr)
                q['content']['question_image_url'] = prefix+stem+'.webp'
            rr = regions(task['scheme'])
            v['scheme_regions'] = rr
            v['scheme_source_url'] = paper['full_mark_scheme_pdf_url'].split('#')[0] + '#page=' + str(rr[0]['page'])
            assets[stem+'_scheme.webp'] = render(scheme, rr)
            q['content']['mark_scheme_image_url'] = prefix+stem+'_scheme.webp'
    paper['question_ids'] = [q['question_id'] for q in active]
    if english:
        paper['choice_groups'] = [[[q['question_id']] for q in active[-2:]]]
    return {'paper': paper, 'questions': active + old, 'assets': assets}
