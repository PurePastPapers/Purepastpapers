#!/usr/bin/env python3
"""Apply reviewed display corrections using checksum-matched Pearson PDFs."""
import argparse
import base64
import hashlib
import importlib.util
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
REPLACED_REASONS = {
    'builds on the previous answer',
    'earlier "show that" result',
    'names an earlier part',
}


def find_source(sources, paper, digest, kind):
    for path in (sources / f'{digest}.pdf', sources / f'{paper}-{kind}.pdf'):
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            return path
    return None

def resolve_source(sources, paper, provenance, key, kind):
    extracted = find_source(sources, paper, provenance[f'{key}_source_sha256'], kind)
    if extracted:
        return extracted, 0
    original = find_source(sources, paper, provenance[f'original_{key}_source_sha256'], kind)
    return original, provenance[f'{key}_page_offset']



def apply_overrides(sources, renderer_type, root=ROOT, paper_ids=None, require_sources=False, slug='maths'):
    if slug == 'physics':
        # Physics coordinates refer to the CropBox, including the rotated SAM tables.
        spec = importlib.util.spec_from_file_location('physics_render', ROOT / 'tools/physics/render.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        renderer_type = module.SourceRenderer
    reviewed = json.loads((root / f'data/imports/{slug}/part-display-overrides.json').read_text())
    by_paper = {}
    for qid, entry in reviewed.items():
        paper = qid.rsplit('_Q', 1)[0]
        by_paper.setdefault(paper, {})[qid] = entry

    applied = 0
    missing = []
    with TemporaryDirectory() as output:
        for paper, entries in by_paper.items():
            if paper_ids is not None and paper not in paper_ids:
                continue
            pack_path = root / f'data/packs/{slug}/{paper}.json'
            if not pack_path.exists():
                continue
            pack = json.loads(pack_path.read_text())
            first = next(question['provenance'] for question in pack['questions'] if question['question_id'] in entries)
            source, offset = resolve_source(sources, paper, first, 'question', 'qp')
            if source is None:
                missing.append(paper)
                continue
            scheme_renderer = None
            if any('scheme_regions' in entry or 'full_scheme_regions' in entry for entry in entries.values()):
                scheme, scheme_offset = resolve_source(sources, paper, first, 'scheme', 'ms')
                # The publisher's Physics collation has sideways pages. Its extracted
                # component from prepare_samples.py is rotated and checksum-pinned.
                if scheme is None or (slug == 'physics' and scheme_offset and '_SAMPLE_' in paper):
                    missing.append(paper)
                    continue
                scheme_renderer = renderer_type(str(scheme))
            catalogue_path = root / f'data/{slug}-assets/{paper}.json'
            catalogue_text = catalogue_path.read_text()
            catalogue = json.loads(catalogue_text)
            assets = catalogue['assets']
            # Legacy overrides use printer-page coordinates. New international
            # reviews can refer to the visible page used by gcsemaths.build.
            # Both conventions can occur in the same paper.
            renderers = {None: renderer_type(str(source))}
            if any(entry.get('question_region_box') == 'CropBox' for entry in entries.values()):
                spec = importlib.util.spec_from_file_location('gcse_render', ROOT / 'tools/gcsemaths/render.py')
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                renderers['CropBox'] = module.SourceRenderer(str(source))
            old_stems = set()
            reviewed_stems = {}

            def render(name, regions, renderer, offset):
                output_path = Path(output) / name
                adjusted = [{**item, 'page': item['page'] + offset} for item in regions]
                renderer.render(adjusted, output_path)
                data = output_path.read_bytes()
                assets[name] = {
                    'sha256': hashlib.sha256(data).hexdigest(),
                    'base64': base64.b64encode(data).decode('ascii'),
                }
                return f'assets/{slug}/{paper}/{name}'

            for question in pack['questions']:
                qid = question['question_id']
                if qid not in entries:
                    continue
                entry = entries[qid]
                pv = question['provenance']
                if 'marks' in entry and question['marks'] != entry['marks']:
                    raise ValueError(f'Mark tariff changed for {qid}')
                if pv['question_source_sha256'] != entry['source_sha256']:
                    raise ValueError(f'Source changed for {qid}')
                box = entry.get('question_region_box')
                if box not in renderers:
                    raise ValueError(f'Unknown question page box for {qid}')
                renderer = renderers[box]
                if box:
                    pv['question_region_box'] = box
                short_id = qid.removeprefix(f'{paper}_')
                context = question.setdefault('context', {})
                if 'part_label' in entry:
                    question['part_label'] = entry['part_label']
                    pv['original_parts'] = entry['original_parts']
                    # Further Maths stores the printed labels a second time
                    # alongside the single mark allocation they share.
                    if slug == 'fmaths' and 'original_tariffs' in pv:
                        tariffs = pv['original_tariffs']
                        if len(tariffs) != 1 or tariffs[0]['marks'] != question['marks']:
                            raise ValueError(f'Expected one unchanged mark allocation for {qid}')
                        tariffs[0].update(label=entry['part_label'], printed_labels=entry['original_parts'])
                if 'source_regions' in entry:
                    if pv['source_regions'] != entry['source_regions']:
                        # Pixel dimensions from an earlier answer-space trim
                        # describe its individual slices, not this PDF crop.
                        pv.pop('source_region_page_pixels', None)
                    pv['source_regions'] = entry['source_regions']
                    own_name = question['content']['question_image_url'].rsplit('/', 1)[-1]
                    question['content']['question_image_url'] = render(own_name, entry['source_regions'], renderer, offset)
                if 'full_question_regions' in entry:
                    regions = entry['full_question_regions']
                    name = context['full_question_image_url'].rsplit('/', 1)[-1]
                    render(name, regions, renderer, offset)
                if 'context_regions' in entry:
                    old_stem = context.get('stem_image_url')
                    if old_stem:
                        old_stems.add(old_stem.rsplit('/', 1)[-1])
                    regions = entry['context_regions']
                    if 'context_reasons' in entry:
                        pv['context_reasons'] = entry['context_reasons']
                        for field in ('context_bridge_text', 'context_includes_stem_image'):
                            pv.pop(field, None)
                    if regions:
                        owner = entry.get('share_context_with')
                        if owner:
                            shared = reviewed_stems.get(owner)
                            if not shared or shared[:2] != (question['parent_question_id'], regions):
                                raise ValueError(f'Expected a matching earlier introduction for {qid}')
                            context['stem_image_url'] = shared[2]
                        else:
                            context['stem_image_url'] = render(f'{short_id}_context.webp', regions, renderer, offset)
                        reviewed_stems[qid] = (question['parent_question_id'], regions, context['stem_image_url'])
                        pv['context_regions'] = regions
                        pv['context_regions_refined'] = regions
                    else:
                        context.pop('stem_image_url', None)
                        pv.pop('context_regions', None)
                        pv.pop('context_regions_refined', None)
                if entry.get('figures'):
                    context['figures'] = [{
                        'label': figure['label'],
                        'source': 'paper',
                        'image_url': render(f'{short_id}_figure_{index}.webp', [figure['region']], renderer, offset),
                    } for index, figure in enumerate(entry['figures'], 1)]
                if 'question_html' in entry:
                    question['content']['question_html'] = entry['question_html']
                    pv['prompt_context_review'] = entry['review']
                if 'shared_stem_html' in entry:
                    context['shared_stem_html'] = entry['shared_stem_html']
                if 'scheme_source_note' in entry:
                    if pv['scheme_source_sha256'] != entry['scheme_source_sha256']:
                        raise ValueError(f'Scheme source changed for {qid}')
                    question['scheme_source_note'] = entry['scheme_source_note']
                if 'full_scheme_regions' in entry:
                    if pv['scheme_source_sha256'] != entry['scheme_source_sha256']:
                        raise ValueError(f'Scheme source changed for {qid}')
                    full = (question['content']['mark_scheme_image_url'] if question['scheme_scope'] in ('full_question', 'whole_question')
                            else context.get('full_scheme_image_url'))
                    if not full:
                        raise ValueError(f'Missing full scheme for {qid}')
                    regions = entry['full_scheme_regions']
                    render(full.rsplit('/', 1)[-1], regions, scheme_renderer, scheme_offset)
                    for unit in pack['questions']:
                        if full == unit['content'].get('mark_scheme_image_url') or full == unit.get('context', {}).get('full_scheme_image_url'):
                            if unit['provenance']['scheme_source_sha256'] != entry['scheme_source_sha256']:
                                raise ValueError(f'Conflicting shared scheme for {qid}')
                            unit['provenance']['scheme_regions'] = regions
                            unit['provenance']['full_scheme_review'] = entry['review']
                if 'scheme_regions' in entry:
                    if pv['scheme_source_sha256'] != entry['scheme_source_sha256']:
                        raise ValueError(f'Scheme source changed for {qid}')
                    scheme_name = question['content']['mark_scheme_image_url'].rsplit('/', 1)[-1]
                    reference = entry.get('scheme_reference')
                    if reference:
                        if question['scheme_scope'] == 'full_question':
                            context['full_scheme_image_url'] = question['content']['mark_scheme_image_url']
                        scheme_name = f'{short_id}_scheme.webp'
                        question['scheme_scope'] = 'part'
                        question['scheme_question_number'] = reference
                        pv['part_scheme_check'] = 'reference_matched'
                    question['content']['mark_scheme_image_url'] = render(
                        scheme_name, entry['scheme_regions'], scheme_renderer, scheme_offset)
                    pv['part_scheme_regions'] = entry['scheme_regions']
                if 'lead_in_regions' in entry:
                    lead_in = entry['lead_in_regions']
                    # A source-verified lead-in may already have a different
                    # name. Retire it only if no other part still uses it.
                    if context.get('lead_in_image_url'):
                        old_stems.add(context['lead_in_image_url'].rsplit('/', 1)[-1])
                    pv.pop('source_lead_in_regions', None)
                    context['lead_in_image_url'] = render(f'{short_id}_leadin.webp', lead_in, renderer, offset)
                    pv['lead_in_regions'] = lead_in
                if 'add_dependencies' in entry:
                    required = entry['add_dependencies']
                    prior = {item['question_id'] for item in pack['questions'] if
                             item['parent_question_id'] == question['parent_question_id'] and item['question_id'] < qid}
                    if set(required) - prior:
                        raise ValueError(f'Invalid reviewed prerequisites for {qid}')
                    current = question.get('depends_on_question_ids', [])
                    question['depends_on_question_ids'] = list(dict.fromkeys(current + required))
                if 'context_from_linked_part' in entry:
                    linked_part = entry['context_from_linked_part']
                    if linked_part not in question.get('depends_on_question_ids', []):
                        raise ValueError(f'Context must come from a prerequisite for {qid}')
                    pv['context_from_linked_part'] = linked_part

                denied = set(entry.get('remove_dependencies', []))
                if denied:
                    remaining = [dep for dep in question.get('depends_on_question_ids', []) if dep not in denied]
                    if remaining:
                        question['depends_on_question_ids'] = remaining
                    else:
                        question.pop('depends_on_question_ids', None)
                    if 'reviewed_dependencies' in pv:
                        pv['reviewed_dependencies'] = [dep for dep in pv['reviewed_dependencies'] if dep not in denied]
                    for key in ('context_named_parts', 'dependency_detected'):
                        existing = pv.get(key)
                        if existing:
                            if isinstance(existing, dict):
                                kept = {key: reason for key, reason in existing.items() if key not in denied}
                            else:
                                kept = [dep for dep in existing if dep not in denied]
                            if kept:
                                pv[key] = kept
                            else:
                                pv.pop(key)
                    if not pv.get('dependency_detected'):
                        pv.pop('dependency_detected_on', None)
                    if pv.get('context_from_linked_part') in denied:
                        pv.pop('context_from_linked_part')
                    if not remaining and 'context_reasons' in pv:
                        pv['context_reasons'] = [reason for reason in pv['context_reasons'] if reason not in REPLACED_REASONS]
                pv['part_display_review'] = entry['review']
                pv['part_display_review_source'] = entry['source_sha256']
                applied += 1

            pack_text = json.dumps(pack, ensure_ascii=False, indent=2) + '\n'
            referenced = set(re.findall(rf'assets/{slug}/{paper}/([A-Za-z0-9_]+\.webp)', pack_text))
            for name in old_stems - referenced:
                assets.pop(name, None)
            pack_path.write_text(pack_text)
            newline = '\n' if catalogue_text.endswith('\n') else ''
            catalogue_path.write_text(json.dumps(catalogue, ensure_ascii=False, separators=(',', ':')) + newline)

    if missing and require_sources:
        raise ValueError(f'Missing checksum-matched Pearson PDFs for {", ".join(missing)}')
    return applied, missing


if __name__ == '__main__':
    from render import SourceRenderer

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--slug', choices=('maths', 'fmaths', 'edxigfpm', 'edxigmaths', 'biology', 'physics'), default='maths')
    args = parser.parse_args()
    count, _ = apply_overrides(args.sources, SourceRenderer, args.root, require_sources=True, slug=args.slug)
    print(f'Regenerated {count} reviewed part displays')
