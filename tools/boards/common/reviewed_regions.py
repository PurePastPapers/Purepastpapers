"""Replay source-checked part boundaries in a builder or against packed assets.

A review is indexed by paper and stable part key. Both publisher digests and
the part tariff must match. Areas are page numbers and the original builder's
coordinates (normalised unless the paper specifies PDF points).
A new edition always needs a separate review.
"""
from base64 import b64decode, b64encode
from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

import fitz

from tools.boards.common.packs import ROOT, write_json


def source_hashes(q):
    v = q['provenance']
    return (v.get('question_source_sha256') or v.get('question_paper_sha256'),
            v.get('scheme_source_sha256') or v.get('mark_scheme_sha256'))


def introductions(unit):
    # A nested task can use both a shared question and a part introduction.
    return [unit['intro']] if 'intro' in unit else unit.get('intros', [])


def apply(review, pid, questions, assets, qp, ms, render, *, resolve_insert=None):
    """Keep the existing asset identities so earlier saved tests can resolve them."""
    paper = review.get(pid)
    if paper is None:
        return
    by_id = {q['question_id']: q for q in questions}
    prefix = 'assets/' + paper['bank'] + '/' + pid + '/'
    published = None
    restored_intros = set()
    if paper.get('missing_audio'):
        for q in questions:
            if source_hashes(q) != (paper['qp'], paper['ms']):
                raise ValueError(f'{pid}: recheck the listening resources')
            q['include_in_custom_pool'] = False
            q['context']['required_stimulus_unavailable'] = paper['missing_audio']
    for key, spec in paper['units'].items():
        uid = pid + '_' + key
        q = by_id[uid]
        pv = q['provenance']
        if q['paper_id'] != pid or source_hashes(q) != (paper['qp'], paper['ms']):
            raise ValueError(f'{uid}: source changed')
        if q['marks'] != spec['marks']:
            raise ValueError(f'{uid}: tariff changed')
        for intro in introductions(spec):
            # Some OCR introductions contain a drawing between two printed
            # lines. Keep the original shared image and its position in the
            # question, including when it is the second of several intros.
            name, areas = intro['name'], intro['areas']
            url = prefix + name
            if not any(item['image_url'] == url for item in q['context']['intros']):
                raise ValueError(f'{uid}: shared introduction changed')
            if name not in restored_intros:
                for other in questions:
                    if any(item['image_url'] == url for item in other['context'].get('intros', [])):
                        other_key = other['question_id'][len(pid)+1:]
                        if intro not in introductions(paper['units'].get(other_key, {})):
                            raise ValueError(f'{uid}: unreviewed user of {name}')
                for region in areas:
                    x, y, right, bottom = region['bbox']
                    if not (1 <= region['page'] <= len(qp) and 0 <= x < right <= 1 and 0 <= y < bottom <= 1):
                        raise ValueError(f'{uid}: invalid printed introduction')
                assets[name] = render(qp, areas)
                restored_intros.add(name)
            evidence = pv.setdefault('context_evidence', [])
            evidence[:] = [item for item in evidence if item['image_url'] != url]
            evidence.append({'image_url': url, 'document': 'question_paper',
                             'sha256': paper['qp'], 'regions': deepcopy(areas)})
        if spec.get('figure_link'):
            # Keep the publisher's own linked page. A rendered crop of a PDF
            # hyperlink loses its target, especially when it is a text label.
            item = spec['figure_link']
            page = item['page']
            if not 1 <= page <= len(qp) or not any(
                (link.get('uri') or '').startswith('https://') for link in qp[page - 1].get_links()
            ):
                raise ValueError(f'{uid}: missing publisher link')
            pdf = pv['question_source_url'].split('#')[0]
            link = {'kind': 'question_pdf', 'label': item['label'], 'url': f'{pdf}#page={page}'}
            links = q['context'].setdefault('official_resources', [])
            # A first question can start on the page containing the external
            # link. Keep the descriptive figure label when both URLs match.
            links[:] = [v for v in links if v.get('url') != link['url'] or v.get('kind') != link['kind']]
            links.append(link)
        if spec.get('booklet'):
            # In Drama each play has a separate extract within the same PDF.
            tag = spec['booklet']
            booklet = paper['booklet'] if tag is True else paper['booklets'][tag]
            areas = booklet['areas']
            figures = []
            insert = booklet.get('insert')
            # The AQA written importer stores the PDF link on the paper.
            pdf = (pv.get('question_source_url') or booklet['url']).split('#')[0]
            if insert:
                path = resolve_insert(insert) if resolve_insert else None
                if not path or sha256(path.read_bytes()).hexdigest() != insert['sha256']:
                    raise ValueError(f'{uid}: missing or changed source booklet')
                pdf = pv['insert_source_url'] = insert['url']
                pv['insert_source_sha256'] = insert['sha256']
            with (fitz.open(path) if insert else nullcontext(qp)) as source:
                for i, area in enumerate(areas, 1):
                    n = area['page']
                    if not 1 <= n <= len(source):
                        raise ValueError(f'{uid}: invalid source booklet page')
                    name = f'Insert_{n}.webp' if insert else f'Booklet_{n}.webp'
                    if name not in assets:
                        assets[name] = render(source, [area])
                    suffix = f' ({i} of {len(areas)})' if len(areas) > 1 else ''
                    figures.append({'label': booklet['label'] + suffix,
                                    'source': 'resource_booklet' if insert else 'question_paper',
                                    'image_url': prefix + name, 'official_url': f'{pdf}#page={n}'})
            if q['context'].get('figures') not in (None, figures):
                raise ValueError(f'{uid}: conflicting booklet figures')
            q['context']['figures'] = figures
            pv['insert_regions' if insert else 'context_regions'] = deepcopy(areas)
        # A fragment attached to the wrong part can also appear in the
        # search snippet, or turn an opening "A" into a choice-only editor.
        for key_name in ('preview_text', 'multiple_choice', 'part_label', 'scheme_source_note', 'scheme_scope',
                         'scheme_question_number', 'depends_on_question_ids', 'primary_spec_points'):
            if key_name in spec:
                q[key_name] = deepcopy(spec[key_name])
        if spec.get('scheme_scope') == 'part':
            q.pop('scheme_part', None)
        if 'primary_spec_points' in spec:
            pv.update(tag_review='source_reviewed', tag_confidence=1,
                      tag_basis='Printed task and assessment guidance')
        for role, source, field, region_key in (
            ('q', qp, 'question_image_url', 'source_regions' if 'source_regions' in pv else 'question_regions'),
            ('c', qp, 'stem_image_url', 'context_regions'),
            ('s', ms, 'mark_scheme_image_url', 'part_scheme_regions' if pv.get('part_scheme_regions') else 'scheme_regions'),
        ):
            if role not in spec:
                continue
            areas = spec[role]
            container = 'context' if role == 'c' else 'content'
            if role == 'c' and not q['context'].get(field):
                # A text-only extraction can miss a purely graphical stem.
                # Allocate the same name the native OCR importer would use.
                q['context'][field] = prefix + key + '_context.webp'
            url = q[container][field]
            if not url.startswith(prefix) or any(
                other is not q and other.get(container, {}).get(field) == url
                and paper['units'].get(other['question_id'][len(pid)+1:], {}).get(role) != areas
                for other in questions
            ):
                raise ValueError(f'{uid}: ambiguous asset {url}')
            normalised = []
            for area in areas:
                left, top, right, bottom = area['bbox']
                if not 1 <= area['page'] <= len(source):
                    raise ValueError(f'{uid}: invalid source page')
                if paper.get('points'):
                    rect = source[area['page'] - 1].rect
                    left, right = left / rect.width, right / rect.width
                    top, bottom = top / rect.height, bottom / rect.height
                if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
                    raise ValueError(f'{uid}: invalid source region')
                normalised.append({'page': area['page'], 'bbox': [left, top, right, bottom]})
            pv[region_key] = deepcopy(areas)
            # The GCSE builder points all three question links at the first
            # prompt page. A moved fragment can otherwise leave them behind.
            if role == 'q' and pid.startswith('EDX_1') and '#page=' in pv.get('question_source_url', ''):
                old = pv['question_source_url']
                new = old.split('#')[0] + '#page=' + str(areas[0]['page'])
                pv['question_source_url'] = new
                context = q['context']
                if context.get('full_question_pdf_url') == old:
                    context['full_question_pdf_url'] = new
                for link in context.get('official_resources', []):
                    if link.get('kind') == 'question_pdf' and link.get('url') == old:
                        link['url'] = new
            if role == 's' and pid.startswith(('EDX_1', 'AQA_8582_')) and '#page=' in pv.get('scheme_source_url', ''):
                pdf = pv['scheme_source_url'].split('#')[0]
                pv['scheme_source_url'] = pdf + '#page=' + str(areas[0]['page'])
            name = url[len(prefix):]
            # A later extraction may lose a previously reviewed boundary. Restore
            # that region without changing a signed test just because the PDF
            # renderer changed. Never reuse bytes from another crop or edition.
            digest = spec.get('published', {}).get(role)
            if digest:
                if published is None:
                    path = ROOT / 'data' / (paper['bank'] + '-assets') / (pid + '.json')
                    published = json.loads(path.read_bytes())['assets'] if path.is_file() else {}
                entry = published.get(name)
                if entry and entry['sha256'] == digest:
                    raw = b64decode(entry['base64'], validate=True)
                    if sha256(raw).hexdigest() != digest:
                        raise ValueError(f'{uid}: damaged published {role} image')
                    assets[name] = raw
                    continue
            assets[name] = render(source, normalised)


def update_assets(table, updated):
    """Replace only re-rendered images in the lossless catalogue."""
    images_changed = False
    for name, raw in updated.items():
        entry = {'sha256': sha256(raw).hexdigest(), 'base64': b64encode(raw).decode()}
        images_changed |= entry != table['assets'].get(name)
        table['assets'][name] = entry
    return images_changed


def replay(review, sources, render, write=False, *, amend=None, indent=2):
    for pid, spec in review.items():
        slug = spec['bank']
        path = ROOT / 'data/packs' / slug / (pid + '.json')
        images = ROOT / 'data' / (slug + '-assets') / (pid + '.json')
        pack = json.loads(path.read_bytes())
        table = json.loads(images.read_bytes())
        old = deepcopy(pack)
        updated = {}
        files = [sources / (spec[role] + '.pdf') for role in ('qp', 'ms')]
        for file in files:
            if sha256(file.read_bytes()).hexdigest() != file.stem:
                raise ValueError(f'{pid}: incorrect publisher file')
        with fitz.open(files[0]) as qp, fitz.open(files[1]) as ms:
            apply(review, pid, pack['questions'], updated, qp, ms, render,
                  resolve_insert=lambda item: sources / (item['sha256'] + '.pdf'))
            if amend:
                amend(pack['papers'][0], pack['questions'], updated, qp, ms, render)
        images_changed = update_assets(table, updated)
        changed = images_changed or pack != old
        if changed:
            if not write:
                raise ValueError(f'{pid}: stale reviewed crops')
            if images_changed:
                write_json(images, table, compact=True)
            if pack != old:
                if indent == 2:
                    write_json(path, pack)
                else:
                    path.write_text(json.dumps(pack, ensure_ascii=False, indent=indent) + '\n')
        print(pid, len(updated), 'updated' if changed else 'verified', flush=True)
