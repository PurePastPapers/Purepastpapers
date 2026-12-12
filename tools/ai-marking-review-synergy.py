"""Reproduce the scoped 8465 June 2025 marking evidence from official sources."""

import argparse
import base64
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

import fitz
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.boards.aqa import gcse_stem_bank as archive  # noqa: E402
from tools.boards.aqa.science_render import render  # noqa: E402

SUBJECT = 'AQA_GCSE_COMBSCI_8465'
BANK = 'aqasynergy'
PAPER = re.compile(r'AQA_8465_2025_JUNE_[1-4][FH]')
PART = re.compile(r'\d{2}\.\d{1,2}')
UNSUPPORTED = re.compile(
    r'\b(?:draw|plot|sketch|shade|label|circle|underline|highlight|join|annotate)\s+(?!one\b)'
    r'|\bdraw\b|\bplot\b|\bsketch\b|\b(?:insert|equation sheet|data (?:sheet|booklet)|'
    r'photograph|diagram|graph|figure|table|chart|another question|question \d|previous (?:part|question))\b',
    re.I)
MAX_PDF_BYTES = 8_000_000
# Exact findings from comparing the published crops with the original pages.
VISUAL_HOLDS = {
    ('1F', '06.3'): 'context contains the preceding part’s choices',
    ('1H', '05.3'): 'context contains the preceding calculation’s answer label',
    ('1H', '05.4'): 'selected crop omits the correct answer choice',
    ('2H', '04.5'): 'selected evidence omits the earlier graph needed for the comparison',
    ('2H', '04.7'): 'selected evidence omits the definition supplied before the question',
    ('3F', '04.7'): 'selected evidence omits the electrolyte identified earlier',
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_args):
        return None


def get_pdf(url, digest, path, fetch):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc) != ('https', 'www.aqa.org.uk') or not parts.path.startswith('/files/'):
        raise ValueError('Source must be a direct public AQA PDF')
    if not path.exists() and fetch:
        with build_opener(NoRedirect).open(url, timeout=35) as response:
            raw = response.read(MAX_PDF_BYTES + 1)
        if len(raw) > MAX_PDF_BYTES or sha256(raw).hexdigest() != digest or not raw.startswith(b'%PDF-'):
            raise ValueError(f'Official PDF bytes do not match the pack: {path.name}')
        path.write_bytes(raw)
    if path.stat().st_size > MAX_PDF_BYTES or sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Local copy differs from official source: {path.name}')
    return path


def read(path):
    return json.loads(path.read_text())


def covers_document(doc, component, is_scheme):
    cover = ' '.join(doc[0].get_text().split())
    session = r'\bJune 2025\b' if is_scheme else r'\b(?:May|June) 2025\b'
    return (re.search(rf'\b8465\s*/\s*{component}\b', cover) and re.search(session, cover, re.I)
            and bool(re.search(r'\bmark scheme\b', cover, re.I)) == is_scheme)


def region_text(doc, region):
    page = doc[region['page'] - 1]
    left, top, right, bottom = region['bbox']
    return page.get_textbox(fitz.Rect(left * page.rect.width, top * page.rect.height,
                                     right * page.rect.width, bottom * page.rect.height))


def scheme_labels(doc, regions):
    labels = []
    for region in regions:
        page = doc[region['page'] - 1]
        left, top, right, bottom = region['bbox']
        for line in archive.schemes.lines(page, split_marking_labels=True):
            if (max(left, .04) * page.rect.width <= line.box.x0 < min(right, .14) * page.rect.width
                    and top * page.rect.height < archive.schemes.center(line) < bottom * page.rect.height
                    and PART.fullmatch(line.text.strip())):
                labels.append(line.text.strip())
    return labels


def parent_positions(doc):
    positions = {}
    for page in list(doc)[1:]:
        rail = archive.layout.page_edges(page, archive.layout.table_rectangles(page))
        lines = sorted(archive.layout.lines(page, split_question_digits=True),
                       key=lambda row: (round(row.box.y0, 1), row.box.x0))
        for row in archive.layout.assemble_question_labels(lines, rail):
            label = archive.layout.question_label(row, rail)
            if label and label.isdecimal():
                positions.setdefault(label, (page.number + 1, row.box.y0))
    return positions


def unrelated_leading_text(doc, regions, parent):
    if not parent:
        return bool(regions)
    for region in regions:
        number = region['page']
        if number > parent[0]:
            continue
        page = doc[number - 1]
        left, top, right, bottom = region['bbox']
        limit = bottom * page.rect.height if number < parent[0] else min(bottom * page.rect.height, parent[1])
        if top * page.rect.height < limit:
            prefix = page.get_textbox(fitz.Rect(left * page.rect.width, top * page.rect.height,
                                              right * page.rect.width, limit))
            if re.search(r'[A-Za-z]{2,}', prefix):
                return True
    return False


def crop_pin(doc, regions, asset):
    encoded = asset['base64']
    if len(encoded) > 2_000_000 or not encoded.startswith('UklGR') or not regions:
        raise ValueError('missing regions or incompatible image')
    for region in regions:
        left, top, right, bottom = region['bbox']
        if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1 and 1 <= region['page'] <= len(doc)):
            raise ValueError('out-of-bounds region')
    raw = base64.b64decode(encoded, validate=True)
    digest = sha256(raw).hexdigest()
    if digest != asset['sha256']:
        raise ValueError('bundle digest mismatch')
    with Image.open(io.BytesIO(raw)) as published, Image.open(io.BytesIO(render(doc, regions))) as expected:
        if published.format != 'WEBP' or published.size != expected.size:
            raise ValueError('render dimensions or format changed')
        delta = ImageChops.difference(published.convert('RGB'), expected.convert('RGB'))
        if max(high for _, high in delta.getextrema()) > 24:
            raise ValueError('render pixels differ')
    return digest, len(encoded)


def check_unit(q, unit, scheme, qdoc, sdoc, paper, bundle, source_hashes, parents):
    label, marks, pid = q.get('part_label', ''), q['marks'], paper['paper_id']
    p, context = q['provenance'], q.get('context', {})
    if (not PART.fullmatch(label) or q['question_id'] != archive.part_id(pid, label)
            or q['question_number'] != str(int(label.partition('.')[0]))
            or q['scheme_question_number'] != label or q['scheme_scope'] != 'part'
            or q['source_type'] != 'real_past_paper' or q['subject_id'] != SUBJECT
            or q['level'] != 'GCSE' or q['qualification_code'] != '8465'
            or p['review_status'] != 'auto_reconciled' or p['extraction_version'] != archive.VERSION):
        return 'scope or record type'
    if (not 1 <= marks <= 3 or not unit or not scheme or p['printed_tariffs'] != [marks]
            or p['original_parts'] != [label] or unit['marks'] != marks or unit.get('tariff_basis')
            or scheme['marks'] != marks or len(scheme['regions']) > 2):
        return 'independent tariff or scheme unresolved'
    if (q.get('depends_on_question_ids') or q.get('response_type') or unit['dependencies']
            or unit['removed'] or context.get('required_stimulus_unavailable')
            or p.get('scheme_fallback') or p.get('scheme_document_kind') or p.get('part_scheme_tariff_discrepancy')
            or UNSUPPORTED.search(unit['text']) or archive.layout.DEPENDENCY.search(unit['text'])):
        return 'response format, dependency or unavailable evidence'
    if reason := VISUAL_HOLDS.get((paper['paper_code'], label)):
        return reason
    if re.match(r'Complete the sentences?\.\s+Choose', unit['text'], re.I):
        return 'selected evidence omits part of the prompt'
    if set(context) - {'full_question_pdf_url', 'full_scheme_pdf_url', 'official_scheme_required', 'stem_image_url'}:
        return 'additional context not reviewed'
    if ([p['question_source_sha256'], p['scheme_source_sha256']] != source_hashes
            or p['question_source_url'] != f"{paper['full_paper_pdf_url']}#page={unit['page']}"
            or p['scheme_source_url'] != f"{paper['full_mark_scheme_pdf_url']}#page={scheme['regions'][0]['page']}"
            or p['source_regions'] != unit['regions'] or p['context_regions'] != unit['context_regions']
            or p['scheme_regions'] != scheme['regions']):
        return 'official source or regions differ from pack'
    if scheme_labels(sdoc, scheme['regions']) != [label]:
        return 'scheme has a different or additional part label'
    question_text = ' '.join(region_text(qdoc, region) for region in unit['regions'])
    if re.findall(r'\[(\d{1,2})\s+marks?\]', question_text, re.I) != [str(marks)]:
        return 'printed tariff missing from the question crop'
    context_text = ' '.join(region_text(qdoc, region) for region in unit['context_regions'])
    if (archive.layout.REMOVED.search(question_text + context_text) or UNSUPPORTED.search(context_text)
            or re.search(r'\[(?:\d{1,2})\s+marks?\]', context_text, re.I)):
        return 'shared context includes unsupported or scored material'
    if unrelated_leading_text(qdoc, unit['context_regions'], parents.get(unit['parent'])):
        return 'shared context includes text before the official parent heading'
    images = [
        (q['content']['question_image_url'], qdoc, unit['regions']),
        (q['content']['mark_scheme_image_url'], sdoc, scheme['regions']),
    ]
    if unit['context_regions']:
        images.append((context.get('stem_image_url', ''), qdoc, unit['context_regions']))
    elif context.get('stem_image_url'):
        return 'published context has no verified source region'
    assets, total = {}, 0
    try:
        for path, doc, regions in images:
            route = re.fullmatch(rf'assets/{BANK}/{pid}/([\w-]+\.webp)', path)
            if not route:
                return 'image route differs from the selected paper'
            name = route[1]
            digest, size = crop_pin(doc, regions, bundle[name])
            assets[name] = digest
            total += size
    except (KeyError, ValueError, OSError):
        return 'published crop bytes fail source comparison'
    if total > 6_500_000 or len(assets) != len(images):
        return 'evidence exceeds the marker limit or reuses a crop'
    return {'label': label, 'marks': marks, 'assets': assets}


def audit(cache, fetch, bundles):
    index = read(ROOT / 'data/packs/index.json')['packs']
    results, counts = {}, {}
    for entry in index:
        pid = Path(entry['file']).stem
        if (entry['subject_id'] != SUBJECT or entry.get('enabled') is False or not PAPER.fullmatch(pid)):
            continue
        pack = read(ROOT / 'data/packs' / entry['file'])
        paper, = pack['papers']
        qsrc, ssrc = (paper[key] for key in ('full_paper_pdf_url', 'full_mark_scheme_pdf_url'))
        source_hashes = [pack['questions'][0]['provenance'][key]
                         for key in ('question_source_sha256', 'scheme_source_sha256')]
        qpath = get_pdf(qsrc, source_hashes[0], cache / f'{pid}-question.pdf', fetch)
        spath = get_pdf(ssrc, source_hashes[1], cache / f'{pid}-scheme.pdf', fetch)
        bundle_path = bundles / f'{pid}.json'
        if bundle_path.stat().st_size > 12_000_000:
            raise ValueError(f'{pid}: bundle exceeds marker limit')
        bundle = read(bundle_path)['assets']
        with fitz.open(qpath) as qdoc, fitz.open(spath) as sdoc:
            if not covers_document(qdoc, paper['paper_code'], False) or not covers_document(sdoc, paper['paper_code'], True):
                raise ValueError(f'{pid}: official cover does not match paper identity')
            units = archive.layout.extract(qpath)['units']
            archive.extend_regions(qdoc, units)
            parents = parent_positions(qdoc)
            schemes, _ = archive.schemes.extract(spath, units)
            by_label = {unit['label']: unit for unit in units}
            if len(by_label) != len(units):
                raise ValueError(f'{pid}: official question labels collide')
            selected, held = {}, Counter()
            for q in pack['questions']:
                label = q.get('part_label')
                outcome = check_unit(q, by_label.get(label), schemes.get(label), qdoc, sdoc,
                                     paper, bundle, source_hashes, parents)
                if isinstance(outcome, str):
                    held[outcome] += 1
                else:
                    selected[q['question_id']] = outcome
            if selected:
                results[pid] = {'questionSource': source_hashes[0], 'schemeSource': source_hashes[1], 'parts': selected}
            counts[pid] = {'eligible': len(selected), 'held': dict(sorted(held.items()))}
    print(json.dumps(counts, indent=2), file=sys.stderr)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--fetch', action='store_true', help='Download missing official AQA PDFs into the cache.')
    parser.add_argument('--bundles', type=Path, default=ROOT / 'data' / f'{BANK}-assets',
                        help='Directory of the canonical published image bundles.')
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    result = audit(args.cache, args.fetch, args.bundles)
    # Executable module for the statically served browser and Supabase bundle.
    print('// Generated by tools/ai-marking-review-synergy.py.')
    print('export default ' + json.dumps(result, indent=2, sort_keys=True) + ';')
