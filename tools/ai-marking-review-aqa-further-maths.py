#!/usr/bin/env python3
"""Replay AQA 7367 core paper crops against official PDF pairs for individual written questions."""
import argparse
import base64
import hashlib
from collections import Counter
from pathlib import Path
import json
import re
import sys
from io import BytesIO

import fitz
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.boards.aqa.maths import LOST, TARIFF, extract_questions, extract_schemes, render  # noqa: E402
from tools.boards.aqa.maths_archive import archive_entries, extract_archived_schemes  # noqa: E402

SUBJECT = 'AQA_ALEVEL_FMATH_7367'
BANK = 'aqaalfmath'
PAPER = re.compile(r'AQA_7367_(202[2-5])_JUNE_(0[12])')
# Paper 2 Q08 prints the first vector entries above the question number.
EXPANDED_VECTOR_CROP = {
    'AQA_7367_2024_JUNE_02_Q08_U01': (
        '144f8bf024d29753a1b1258507b29a298dd01001e524977c1cc1e1ba9fad8fc1',
        [{'page': 7, 'bbox': [0.0755952, 0.0968851, 0.9092858, 0.1755367]}],
        [{'page': 7, 'bbox': [0.0755952, 0.0831051, 0.9092858, 0.1755367]}],
    ),
}

NEEDS_EVIDENCE = re.compile(
    r'\b(?:formulae? (?:and statistical tables )?booklet|data booklet|answer booklet|'
    r'(?:separate|additional) (?:sheet|insert)|(?:answer|result|value) (?:to|from|in) (?:question|part)|'
    r'(?:use|using) (?:your|their) (?:answer|result)|follow[- ]?through|'
    r'continued (?:on|from)|(?:see|refer to) (?:the )?(?:appendix|separate|insert))\b', re.I)


DRAWN_RESPONSE = re.compile(r'\b(?:sketch|draw|plot|shade|annotate)\b', re.I)
CROSS_PART = re.compile(
    r'\b(?:part\s*\([a-z]+\)|(?:earlier|previous) (?:part|question|answer|working)|'
    r'(?:ecf|error carried forward|follow[- ]?through)|from question\s+\d+)(?=\W|$)', re.I)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def box_for(doc, region):
    page = doc[region['page'] - 1]
    width, height = page.rect.width, page.rect.height
    left, top, right, bottom = region['bbox']
    return page, fitz.Rect(left * width, top * height, right * width, bottom * height)


def region_text(doc, regions):
    return ' '.join(re.sub(r'\s+', ' ', page.get_text(clip=box)) for page, box in
                    (box_for(doc, region) for region in regions))


def uses_raster(doc, regions):
    return any(fitz.Rect(image['bbox']).intersects(box)
               for page, box in (box_for(doc, region) for region in regions)
               for image in page.get_image_info())


def official_cover(doc, paper, scheme):
    year, component = PAPER.fullmatch(paper).groups()
    text = ' '.join(doc[0].get_text().casefold().split())
    correct_session = ('june ' + year) in text if scheme else ('jun' + year[-2:]) in text
    return ('a-level further mathematics' in text and f'7367/{int(component)}' in text
            and correct_session and ('mark scheme' in text) == scheme)


def crop_hash(doc, regions, published):
    source = render(doc, regions)[0]
    if len(published) > 2_000_000:
        return None
    current = base64.b64decode(published, validate=True)
    with Image.open(BytesIO(source)) as official, Image.open(BytesIO(current)) as bundled:
        if bundled.format != 'WEBP' or official.size != bundled.size:
            return None
        # Earlier encodings differ slightly in antialiasing. Reject shifts,
        # changed symbols and missing lines at the source pixel positions.
        difference = ImageChops.difference(official.convert('RGB'), bundled.convert('RGB'))
        if any(high > 24 for _, high in difference.getextrema()) or max(ImageStat.Stat(difference).mean) > 2:
            return None
    return digest(current)


def scheme_regions(doc, units, sha):
    try:
        return extract_schemes(doc, units)
    except ValueError:
        return extract_archived_schemes(doc, units, source_sha256=sha)


def check_unit(q, unit, all_units, stems, qdoc, sdoc, official_schemes, anchors, paper, hashes, bundle):
    if q.get('depends_on_question_ids'):
        return 'learner prerequisite answer required'
    number = q['question_number']
    part = q.get('part_label') or ''
    count = sum(u.number == number for u in all_units)
    if part and not q['question_id'].endswith('_U01'):
        return 'later-part context and scoring review pending'
    if (q.get('scheme_scope') != ('part' if part else 'full_question') or
        q.get('scheme_part') != (part or None) or
        q.get('parent_question_id') != (f'{paper["paper_id"]}_Q{int(number):02}' if part else None)):
        return 'part scope differs from the printed question'
    base = f'Q{int(number):02}_U01'
    identity = (q['question_id'], q['subject_id'], q['qualification_code'], q['level'],
                q['source_type'], q['paper_id'], q['scheme_question_number'])
    if identity != (f'{paper["paper_id"]}_{base}', SUBJECT, '7367', 'A-Level',
                    'real_past_paper', paper['paper_id'], number):
        return 'part identity or qualification mismatch'
    prov = q['provenance']
    if (not unit or unit.part != part or (count > 1) != bool(part) or
        next(u for u in all_units if u.number == number) != unit or
        q['marks'] != unit.marks or prov.get('printed_tariffs') != [unit.marks] or
        prov.get('original_parts') != [unit.label] or q.get('response_type') or
        prov.get('scheme_fallback') or prov.get('scheme_document_kind') or
        prov.get('part_scheme_tariff_discrepancy')):
        return 'source scope or printed tariff differs'
    if ((prov.get('question_source_sha256'), prov.get('scheme_source_sha256')) != hashes
        or prov.get('question_source_url') != paper['full_paper_pdf_url']
        or prov.get('scheme_source_url') != paper['full_mark_scheme_pdf_url']):
        return 'source pairing differs'
    context = q.get('context') or {}
    resources = context.get('official_resources', [])
    unscored = [region for lead in stems if lead.number == number and part.startswith(lead.part)
                for region in lead.regions] if part else []
    path = f'assets/{BANK}/{paper["paper_id"]}/'
    stem_name = f'{base}_context.webp' if unscored else None
    display_full = f'Q{int(number):02}_full.webp' if part else None
    allowed_context = {'official_resources', 'full_scheme_pdf_url', 'official_scheme_required'}
    if stem_name:
        allowed_context.add('stem_image_url')
    if display_full:
        allowed_context.add('full_question_image_url')
    if (set(context) != allowed_context or context.get('official_scheme_required') is not True
        or context['full_scheme_pdf_url'] != paper['full_mark_scheme_pdf_url']
        or len(resources) != 1 or resources[0].get('kind') != 'question_pdf'
        or resources[0].get('url') != paper['full_paper_pdf_url']
        or context.get('stem_image_url') != (path + stem_name if stem_name else None)
        or context.get('full_question_image_url') != (path + display_full if display_full else None)
        or (prov.get('context_regions') or []) != unscored):
        return 'additional or differing prompt context'
    qregions, sregions = prov.get('source_regions'), prov.get('scheme_regions')
    question_regions = unit.regions
    correction = EXPANDED_VECTOR_CROP.get(q['question_id'])
    if correction and correction[:2] == (hashes[0], question_regions):
        question_regions = correction[2]
    if (qregions != question_regions or sregions != official_schemes.get(unit.label)
        or not qregions or not sregions):
        return 'published crop boundaries differ from official replay'
    prompt, scheme = region_text(qdoc, qregions), region_text(sdoc, sregions)
    setup = region_text(qdoc, unscored)
    if not prompt.strip() or not scheme.strip() or LOST.search(' '.join([setup, prompt, scheme])):
        return 'required source material absent'
    if any(NEEDS_EVIDENCE.search(text) for text in (setup, prompt, scheme)):
        return 'separate resource or marking dependency'
    if part and (TARIFF.search(setup) or any(CROSS_PART.search(text) for text in (setup, prompt, scheme))):
        return 'setup or rubric refers to scoring another part'
    if part and DRAWN_RESPONSE.search(prompt):
        return 'drawn response needs exact workspace and image-required scoring review'
    if uses_raster(qdoc, qregions + unscored) or uses_raster(sdoc, sregions):
        return 'raster stimulus requires separate source and rights review'
    tariffs = [int(match) for match in TARIFF.findall(prompt)]
    if tariffs != [unit.marks]:
        return 'prompt crop does not contain exactly one matching tariff'
    row_labels = {label for (page, _), label, line in anchors for band in sregions
                  if page == band['page'] - 1 and box_for(sdoc, band)[1].contains(fitz.Rect(line.box))}
    if row_labels != {unit.label}:
        return 'scheme crop row anchors incomplete or overlapping'
    content = q['content']
    if (content.get('question_html') or content.get('mark_scheme_html') or
        content.get('question_image_url') != path + f'{base}.webp' or
        content.get('mark_scheme_image_url') != path + f'{base}_scheme.webp'):
        return 'canonical published crop missing'
    crops = [(f'{base}.webp', qdoc, qregions), (f'{base}_scheme.webp', sdoc, sregions)]
    if stem_name:
        crops.append((stem_name, qdoc, unscored))
    assets = {}
    for name, doc, regions in crops:
        asset = bundle.get(name, {})
        raw = asset.get('base64')
        sha = crop_hash(doc, regions, raw) if raw else None
        if not sha or sha != asset.get('sha256'):
            return 'official replay pixels differ from published crop'
        assets[name] = sha
    review = {'marks': unit.marks, 'assets': assets}
    if part:
        review.update(partLabel=part, stem=stem_name)
    return review


def review_paper(root, cache, paper_id):
    entry = json.loads((root / 'data/packs' / BANK / f'{paper_id}.json').read_text())
    bundle = json.loads((root / f'data/{BANK}-assets' / f'{paper_id}.json').read_text())['assets']
    paper, = entry['papers']
    qpath, spath = [cache / f'{paper_id}-{kind}.pdf' for kind in ('question', 'scheme')]
    hashes = tuple(digest(path.read_bytes()) for path in (qpath, spath))
    if paper['paper_id'] != paper_id or hashes != (paper['question_source_sha256'], paper['scheme_source_sha256']):
        raise ValueError(f'{paper_id} published source identity differs')
    if paper['subject_id'] != SUBJECT or paper['qualification_code'] != '7367' or paper['is_official_sample']:
        raise ValueError(f'{paper_id} is outside the authorized written-paper cohort')
    with fitz.open(qpath) as qdoc, fitz.open(spath) as sdoc:
        if not official_cover(qdoc, paper_id, False) or not official_cover(sdoc, paper_id, True):
            raise ValueError(f'{paper_id} official session, document type or component differs')
        segments, maximum = extract_questions(qdoc)
        units = [unit for unit in segments if unit.marks is not None]
        stems = [segment for segment in segments if segment.marks is None]
        if maximum != paper['total_marks'] or len(units) != len(entry['questions']):
            raise ValueError(f'{paper_id} published paper scoring denominator differs')
        by_label = {unit.label: unit for unit in units}
        schemes = scheme_regions(sdoc, units, hashes[1])
        anchors, _, _, _ = archive_entries(sdoc, {unit.label: unit.marks for unit in units})
        verified, dispositions = {}, {}
        for q in entry['questions']:
            qid = q['question_id']
            label = q['question_number'] + (q.get('part_label') or '')
            result = check_unit(q, by_label.get(label), units, stems, qdoc, sdoc, schemes, anchors, paper, hashes, bundle)
            row = {'part': label, 'marks': q['marks']}
            if isinstance(result, str):
                row.update(status='held', reason=result)
            else:
                verified[qid] = result
                row['status'] = 'source-verified'
            dispositions[qid] = row
    manifest = {'questionSource': hashes[0], 'schemeSource': hashes[1],
                'questionUrl': paper['full_paper_pdf_url'], 'schemeUrl': paper['full_mark_scheme_pdf_url'],
                'parts': verified}
    return manifest, dispositions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path, help='Directory containing checked official question and scheme PDFs.')
    parser.add_argument('--paper', required=True, action='append', help='Exact core paper ID. Repeat for multiple papers.')
    parser.add_argument('--ledger', required=True, type=Path)
    args = parser.parse_args()
    if len(args.paper) != len(set(args.paper)) or any(not PAPER.fullmatch(paper) for paper in args.paper):
        parser.error('Choose unique real June 2022–25 core paper IDs for AQA 7367.')
    data, ledger = {}, {}
    for paper in args.paper:
        try:
            data[paper], ledger[paper] = review_paper(ROOT, args.sources, paper)
        except (OSError, ValueError, KeyError) as error:
            parser.error(f'{paper}: {error}')
        print(paper, dict(Counter(row.get('reason', 'source-verified') for row in ledger[paper].values())), file=sys.stderr)
    args.ledger.write_text(json.dumps(ledger, indent=2, sort_keys=True) + '\n')
    print('// Generated from the official source replay.\nexport default ' + json.dumps(data, indent=2, sort_keys=True) + ';')


if __name__ == '__main__':
    main()
