#!/usr/bin/env python3
"""Verify published AQA Environmental Science parts against pinned official PDF pairs."""

import argparse
import base64
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys

import fitz
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools/aqa-alevel'))
import alayout  # noqa: E402
from tools.boards.aqa.science_render import render  # noqa: E402

SUBJECT = 'AQA_ALEVEL_ENVSCI_7447'
BANK = 'aqaalenvsci'
PAPER = re.compile(r'AQA_7447_(202[01]_NOVEMBER|202[2-5]_JUNE)_0([12])')
SOURCE = re.compile(r'https://cdn\.sanity\.io/files/p28bar15/green/[0-9a-f]{40}\.pdf')
# The 2020–21 autumn series uses booklets typeset for the corresponding June sitting.
EARLIER_ANSWER = re.compile(
    r'\b(?:ecf|error carried forward|follow[- ]through|(?:your|their) (?:answer|result|value) '
    r'(?:to|from|for|in|above)|(?:previous|earlier) (?:calculation|part|question|answer)|'
    r'(?:this|these|those) (?:values|results) (?:from|calculated in)|'
    r'(?:[Uu]sing|[Uu]se|from|in|see|calculated in|described in) (?:the )?(?:question |part )?\d{2}\.\d{1,2}\b)',
    re.I)
NON_WRITTEN = re.compile(
    r'\b(?:draw|sketch|plot|annotate|label) (?:a |an |the |both |each |your )?(?:diagram|graph|curve|line|axes|figure|'
    r'map|chart|structure|drawing|bars?)\b|\b(?:answer booklet|separate sheet|source booklet|insert)\b', re.I)
EXTERNAL_STIMULUS = re.compile(r'\b(?:removed for copyright|permission not granted|image removed|copyright restrictions)\b', re.I)
NAMED_STIMULUS = re.compile(r'\b(figures?|tables?)\s+(\d+)(?:\s+and\s+(\d+))?\b', re.I)
LEVELS = re.compile(r'\blevel\s+[1-5]\b|\blevels? of response\b|\bindicative content\b', re.I)
NOVEMBER_2021_PAPER_1 = 'AQA_7447_2021_NOVEMBER_01'
NOVEMBER_2021_PAPER_2 = 'AQA_7447_2021_NOVEMBER_02'
# Read off the original pages with complete choice D and the isolated research setup.
# The former parser treated the other three choices as context for the next parts.
CHOICE_BOTTOM = 0.582
RESEARCH_SETUP = {'page': 6, 'bbox': [0.07008, 0.292, 0.903079, 0.448485]}
CHECKED_CHOICES = {(NOVEMBER_2021_PAPER_1, label) for label in ('03.3', '03.6')}
ALLOWED_CONTEXT = {'official_resources', 'full_question_pdf_url', 'full_scheme_pdf_url', 'official_scheme_required', 'stem_image_url'}

# Exact official question crops reviewed where the shared image is unneeded.
# Coordinates are the page and vertical bounds in original PDF points. An
# empty tuple means the selected prompt and rubric stand on their own.
IMAGE_CONTEXT_REPAIRS = {
    NOVEMBER_2021_PAPER_2: {
        '07.3': (),  # Standard deviations are compared, without reading values from the graph.
        '07.4': (),  # The trap estimate is a separate method with no graph input.
        '08.2': ((18, 60, 337),),  # Table 3 only. The inherited medfly text and conversion graphs are irrelevant.
        '10.6': ((30, 61, 99), (31, 61, 116)),  # The FEL definition and the circular-economy setup.
    },
    'AQA_7447_2022_JUNE_01': {
        '05.4': (),  # The independent container experiment does not use the loft-insulation costs.
        '07.1': ((19, 62, 163),),  # Keep the printed description of how the gravimetric analyser works.
        '07.2': ((19, 62, 163),),
        '07.4': ((19, 62, 86),),  # The definition of PM10, without apparatus or annual trends.
        '08.2': ((22, 62, 252),),  # The written El Niño and La Niña setup, without the graph.
        '08.4': (),
        '08.5': (),
    },
    'AQA_7447_2024_JUNE_01': {
        '02.3': (),  # The turbine comparison does not use the UK generation graph.
        '03.2': ((8, 62, 415),),  # Keep the complete USLE table, equation and variable definitions.
        '03.4': ((8, 375, 395),),  # The printed definition of the C factor.
        '04.2': ((10, 62, 98),),  # Keep the HS2 setup and omit the preceding soil table.
        '04.3': (),
        '04.5': ((13, 279, 326),),  # The printed correlation setup, independent of the measured values.
        '06.2': (),  # Neither the proxy-data explanation nor the following general questions use Figure 6.
        '06.3': (),
        '06.4': (),
        '07.2': (),  # The soil-fertility explanation is independent of the funnel.
        '08.2': (),  # Naming a technique other than drilling does not use the cross-section.
        '10.2': (),  # The statistical comparison is specified in the selected question.
    },
}


# The final page belongs to this task. A single page here means the
# entire inherited stem belongs to a previous question.
INHERITED_CONTEXT_REPAIRS = {
    NOVEMBER_2021_PAPER_1: {
        '06.1': (7, 8, 14), '06.3': (7, 8, 14), '07.1': (7, 8, 16),
    },
    NOVEMBER_2021_PAPER_2: {'06.1': (12,), '06.2': (12,)},
    'AQA_7447_2022_JUNE_01': {'04.4': (6, 10), '05.2': (6, 12)},
    'AQA_7447_2023_JUNE_01': {
        '05.2': (8, 12), '05.3': (8, 12),
    },
    'AQA_7447_2025_JUNE_02': {
        '04.1': (7, 8), '04.2': (7, 8), '04.3': (7, 8), '10.1': (28, 29),
    },
}



def digest(raw):
    return sha256(raw).hexdigest()


def official_cover(doc, year, component, scheme):
    text = ' '.join(doc[0].get_text().casefold().split())
    return ('environmental science' in text and f'7447/{component}' in text and
            (f'june {year}' in text if scheme else f'jun{year[-2:]}' in text) and
            ('mark scheme' in text) == scheme)


def boxes(doc, regions):
    for region in regions:
        page_no = region['page']
        left, top, right, bottom = region['bbox']
        if not (1 <= page_no <= len(doc) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError(f'Invalid PDF boundary {region}')
        page = doc[page_no - 1]
        width, height = page.rect.width, page.rect.height
        yield page, fitz.Rect(left * width, top * height, right * width, bottom * height)


def text_of(doc, regions):
    return '\n'.join(page.get_textbox(box) for page, box in boxes(doc, regions))


def contains_raster(doc, regions):
    return any(fitz.Rect(image['bbox']).intersects(box)
               for page, box in boxes(doc, regions) for image in page.get_image_info())


def scheme_tariff(doc, regions, marks):
    # AQA puts the tariff in the right-hand "Total marks" column. Do not guess
    # caps from numbers in the answer, the neighbouring AO column, or a heading.
    if len(regions) != 1:
        return False
    page, box = next(boxes(doc, regions))
    words = page.get_text('words')
    headers = [word for word in words if word[4].lower() == 'marks' and
               .71 * page.rect.width <= word[0] <= .83 * page.rect.width and word[1] <= box.y1 and
               any(total[4].lower() == 'total' and abs(total[0] - word[0]) <= 4 and
                   0 < word[1] - total[1] < 20 for total in words)]
    if not headers:
        return False
    above = [word for word in headers if word[1] <= box.y0 + 35]
    if not above:
        return False
    column = max(above, key=lambda word: word[1])
    start = max(column[3], box.y0)
    footer_rows = {word[1] for word in words if word[4].lower() == 'total' and word[1] >= start
                   and any(equal[4] == '=' and abs(equal[1] - word[1]) < 3 and
                           0 < equal[0] - word[2] < 10 for equal in words)}
    values = [int(word[4]) for word in words if word[4].isdigit() and
              column[0] <= (word[0] + word[2]) / 2 <= column[2] and start <= word[1] and word[3] <= box.y1 and
              not any(abs(word[1] - footer) < 3 for footer in footer_rows)]
    return values == [marks] or (len(values) > 1 and sum(values) == marks)


def pins_for(doc, regions, asset):
    if not asset or len(asset['base64']) > 2_000_000:
        return None
    data = base64.b64decode(asset['base64'], validate=True)
    sha = digest(data)
    if sha != asset.get('sha256'):
        return None
    expected = render(doc, regions)
    if data == expected:
        return sha
    with Image.open(BytesIO(expected)) as official, Image.open(BytesIO(data)) as bundled:
        if bundled.format != 'WEBP' or bundled.size != official.size:
            return None
        delta = ImageChops.difference(official.convert('RGB'), bundled.convert('RGB'))
        # Existing publication encoders can differ slightly at glyph edges.
        if max(hi for _, hi in delta.getextrema()) <= 24 and max(ImageStat.Stat(delta).mean) <= 2:
            return sha
    return None


def part_regions(pid, unit, qdoc):
    prompt, stem = unit['regions'], unit['context_regions']
    inherited = INHERITED_CONTEXT_REPAIRS.get(pid, {}).get(unit['label'])
    if inherited is not None:
        kept = inherited[-1:] if len(inherited) > 1 else ()
        if tuple(region['page'] for region in stem) not in (inherited, kept):
            raise ValueError(f'{pid} {unit["label"]}: inherited context no longer matches the reviewed source')
        return prompt, stem[-1:] if kept else []
    reviewed = IMAGE_CONTEXT_REPAIRS.get(pid, {}).get(unit['label'])
    if reviewed is not None:
        # These are text/table windows, never regenerated or transcribed data.
        stem = [
            {'page': page, 'bbox': [0.07008, round(top / qdoc[page - 1].rect.height, 7),
                                    0.903079, round(bottom / qdoc[page - 1].rect.height, 7)]}
            for page, top, bottom in reviewed
        ]
        return prompt, stem
    if pid != NOVEMBER_2021_PAPER_1 or unit['parent'] != '03':
        return prompt, stem
    part = unit['label']
    if part == '03.3':
        page, = prompt
        prompt = [{**page, 'bbox': [*page['bbox'][:3], CHOICE_BOTTOM]}]
    if part in {'03.2', '03.3', '03.4', '03.5', '03.6', '03.7'}:
        stem = [RESEARCH_SETUP, *(region for region in stem if region['page'] == 8)]
    return prompt, stem


def same_rubric(doc, published, replay):
    if published == replay:
        return True
    if not replay or len(published) != 1 or len(replay) != 1:
        return False
    old, new = published[0], replay[0]
    if (old['page'] != new['page'] or old['bbox'][:3] != new['bbox'][:3] or
            not 0 < new['bbox'][3] - old['bbox'][3] < 0.10):
        return False
    visible = ' '.join(text_of(doc, published).split())
    original = ' '.join(text_of(doc, replay).split())
    # A previous crop repair removed a repeated header introducing the next
    # part. The full rubric text and its marked tariff must still be present.
    return original in {visible, visible + ' Qu Part Marking guidance Comments Total marks AO'}


def check_unit(q, unit, paper, qdoc, sdoc, schemes, labels, bundle):
    pid = paper['paper_id']
    label = q['scheme_question_number']
    name = 'Q' + label.replace('.', '_')
    part = '.' in label
    if (not unit or unit['removed'] or q['question_id'] != f'{pid}_{name}' or q['paper_id'] != pid or
            q['subject_id'] != SUBJECT or q['board'] != 'AQA' or q['qualification_code'] != '7447' or
            q['level'] != 'A-Level' or q['source_type'] != 'real_past_paper' or q.get('is_official_sample') or
            q['scheme_scope'] != ('part' if part else 'full_question') or q.get('part_label') != (label if part else None) or
            q.get('parent_question_id') != (f"{pid}_Q{label.split('.')[0]}" if part else None) or
            q['question_number'] != str(int(unit['parent'])) or q.get('scheme_part')):
        return 'published identity or source scope differs'
    p, c, content = q['provenance'], q['context'], q['content']
    if q['marks'] != unit['marks'] or p.get('printed_tariffs') != [unit['marks']] or p.get('original_parts') != [label]:
        return 'printed question tariff or label differs'
    qp, sp = paper['full_paper_pdf_url'], paper['full_mark_scheme_pdf_url']
    qregions = p['source_regions']
    sregions = p['scheme_regions']
    if (p.get('question_source_sha256') != paper['question_source_sha256'] or
            p.get('scheme_source_sha256') != paper['scheme_source_sha256'] or
            p.get('question_source_url') != f"{qp}#page={unit['page']}" or c.get('full_question_pdf_url') != p['question_source_url'] or
            not sregions or p.get('scheme_source_url') != f"{sp}#page={sregions[0]['page']}" or c.get('full_scheme_pdf_url') != sp):
        return 'official source pair or page anchors differ'
    if q.get('depends_on_question_ids'):
        return 'learner prerequisite answer required'
    if q['marks'] >= 9 or q.get('extended_response'):
        return 'extended or levelled rubric needs separate verification'
    if q.get('response_type'):
        return 'nonstandard answer format needs separate verification'
    expected_prompt, expected_stem = part_regions(pid, unit, qdoc)
    if qregions != expected_prompt:
        return 'question crop bounds differ from source replay'
    if p.get('scheme_fallback') or p.get('scheme_document_kind') or p.get('part_scheme_tariff_discrepancy'):
        return 'scheme discrepancy or replacement scheme already recorded'
    if not same_rubric(sdoc, sregions, schemes.get(label)):
        return 'scheme boundaries differ from source replay'
    found = [hit for page, box in boxes(sdoc, sregions) for (number, y), hit, _ in labels
             if number == page.number and box.y0 <= y + 1 < box.y1]
    if set(found) != {label} or not scheme_tariff(sdoc, sregions, q['marks']):
        return 'isolated written rubric or marked tariff column needs review'
    prompt, scheme = text_of(qdoc, qregions), text_of(sdoc, sregions)
    if EARLIER_ANSWER.search(prompt) or EARLIER_ANSWER.search(scheme):
        return 'possible follow-through or earlier learner response'
    if LEVELS.search(scheme):
        return 'extended or levelled rubric needs separate verification'
    if NON_WRITTEN.search(prompt):
        return 'graphical or external answer format needs separate verification'
    stem = p['context_regions']
    if set(c) - ALLOWED_CONTEXT or stem != expected_stem:
        return 'shared context needs an ordered source review'
    resources = c.get('official_resources', [])
    if (len(resources) != 1 or resources[0].get('kind') != 'question_pdf' or
            resources[0].get('url') != c['full_question_pdf_url'] or c.get('official_scheme_required') is not True):
        return 'additional stimulus or scheme needed'
    context_text = text_of(qdoc, stem)
    if re.search(r'\[\s*\d+\s+marks?\s*\]', context_text, re.I):
        return 'stem includes another scored prompt'
    if re.search(r'\bshade\b', prompt, re.I) and (pid, label) not in CHECKED_CHOICES:
        return 'answer choices need full printed-order review'
    combined = context_text + '\n' + prompt
    if not prompt.strip() or not scheme.strip() or EXTERNAL_STIMULUS.search(combined + '\n' + scheme):
        return 'required source material absent'
    if contains_raster(qdoc, [*stem, *qregions]) or contains_raster(sdoc, sregions):
        return 'embedded raster requires item-specific review'
    for ref in NAMED_STIMULUS.finditer(prompt):
        kind = ref[1].lower().rstrip('s')
        for number in filter(None, (ref[2], ref[3])):
            if not re.search(rf'(?im)^\s*{kind} {number}\s*$', combined):
                return 'named figure or table is outside the verified crop'
    prefix = f'assets/{BANK}/{pid}/'
    question_file, scheme_file = name + '.webp', name + '_scheme.webp'
    if (content.get('question_html') or content.get('mark_scheme_html') or
            content.get('question_image_url') != prefix + question_file or
            content.get('mark_scheme_image_url') != prefix + scheme_file):
        return 'noncanonical question or scheme asset'
    entries = [(qdoc, qregions, question_file), (sdoc, sregions, scheme_file)]
    stem_path = c.get('stem_image_url')
    if bool(stem_path) != bool(stem) or (stem_path and (
            not stem_path.startswith(prefix) or not re.fullmatch(r'CTX_[a-f0-9]+\.webp', stem_path[len(prefix):]))):
        return 'required stem crop missing or changed'
    if stem_path:
        entries.append((qdoc, stem, stem_path[len(prefix):]))
    assets = {}
    for doc, regions, filename in entries:
        pin = pins_for(doc, regions, bundle.get(filename))
        if not pin:
            return 'published crop differs from official pixels'
        assets[filename] = pin
    return {'label': label, 'marks': q['marks'], 'questionPage': unit['page'],
            'schemePage': sregions[0]['page'], 'stem': stem_path and stem_path[len(prefix):], 'assets': assets}


def restore_crop(doc, regions, filename, bundle):
    raw = render(doc, regions)
    bundle['assets'][filename] = {'sha256': digest(raw), 'base64': base64.b64encode(raw).decode('ascii')}


def restore_2021_assets(pack, bundle, units, qdoc, sdoc, pid):
    prefix = f'assets/{BANK}/{pid}/'
    if pid == NOVEMBER_2021_PAPER_1:
        for q in pack['questions']:
            label = q['scheme_question_number']
            if label not in {'03.2', '03.3', '03.4', '03.5', '03.6', '03.7'}:
                continue
            prompt, stem = part_regions(pid, units[label], qdoc)
            prov = q['provenance']
            if label in {'03.3', '03.5'}:
                restore_crop(qdoc, prompt, Path(q['content']['question_image_url']).name, bundle)
                prov['source_regions'] = prompt
            name = 'CTX_' + digest(json.dumps(stem).encode())[:12] + '.webp'
            restore_crop(qdoc, stem, name, bundle)
            q['context']['stem_image_url'] = prefix + name
            prov['context_regions'] = stem
    elif pid == NOVEMBER_2021_PAPER_2:
        q = next(q for q in pack['questions'] if q['scheme_question_number'] == '01')
        restore_crop(sdoc, q['provenance']['scheme_regions'], 'Q01_scheme.webp', bundle)
    else:
        return
    # Keep unrelated assets and delete only the two replaced stems.
    referenced = {Path(q['context'].get('stem_image_url') or '').name for q in pack['questions']}
    for name in {'CTX_9ee60ab34714.webp', 'CTX_af9d526c28c7.webp'} - referenced:
        bundle['assets'].pop(name, None)
    bundle['assets'] = dict(sorted(bundle['assets'].items()))


def restore_image_context(pack, bundle, units, qdoc, pid):
    reviewed = IMAGE_CONTEXT_REPAIRS[pid]
    rows = {q['scheme_question_number']: q for q in pack['questions']}
    replaced = set()
    for label in reviewed:
        q, unit = rows[label], units[label]
        prov, context = q['provenance'], q['context']
        _, stem = part_regions(pid, unit, qdoc)
        original = unit['context_regions']
        if (prov['context_regions'] not in (original, stem) or not contains_raster(qdoc, original)
                or contains_raster(qdoc, stem)):
            raise ValueError(f'{q["question_id"]}: unexpected original or repaired image context')
        old_name = Path(context.pop('stem_image_url', '')).name
        if old_name:
            replaced.add(old_name)
        prov['context_regions'] = stem
        if stem:
            name = 'CTX_' + digest(json.dumps(stem).encode())[:12] + '.webp'
            restore_crop(qdoc, stem, name, bundle)
            context['stem_image_url'] = f'assets/{BANK}/{pid}/{name}'
    referenced = {Path(q['context'].get('stem_image_url', '')).name for q in pack['questions']}
    for name in replaced - referenced:
        bundle['assets'].pop(name)
    bundle['assets'] = dict(sorted(bundle['assets'].items()))


def restore_inherited_context(pack, bundle, units, qdoc, pid):
    reviewed = INHERITED_CONTEXT_REPAIRS[pid]
    by_label = {q['scheme_question_number']: q for q in pack['questions']}
    for label in reviewed:
        q, unit = by_label[label], units[label]
        provenance, context = q['provenance'], q['context']
        _, stem = part_regions(pid, unit, qdoc)
        old = provenance['context_regions']
        # The 2022 Q5.2 parser already isolates the graph. The former
        # published image also contained a table from Q2 on page 6.
        extra_table = (pid == 'AQA_7447_2022_JUNE_01' and label == '05.2'
                       and [r['page'] for r in old] == [6, 12] and old[1:] == stem)
        if old not in (unit['context_regions'], stem) and not extra_table:
            raise ValueError(f'{q["question_id"]}: inherited source was already changed')
        prefix = f'assets/{BANK}/{pid}/'
        old_name = Path(context.get('stem_image_url', '')).name
        if old and not pins_for(qdoc, old, bundle['assets'].get(old_name)):
            raise ValueError(f'{q["question_id"]}: original published crop could not be verified')
        if not stem:
            context.pop('stem_image_url', None)
            provenance['context_regions'] = []
            continue
        name = 'CTX_' + digest(json.dumps(stem).encode())[:12] + '.webp'
        restore_crop(qdoc, stem, name, bundle)
        provenance['context_regions'] = stem
        context['stem_image_url'] = prefix + name
    bundle['assets'] = dict(sorted(bundle['assets'].items()))


def review_paper(cache, pid, repair=False, repair_images=False, repair_inherited=False):
    pack_path = ROOT / f'data/packs/{BANK}/{pid}.json'
    bundle_path = ROOT / f'data/{BANK}-assets/{pid}.json'
    pack = json.loads(pack_path.read_text())
    bundle = json.loads(bundle_path.read_text())
    paper, = pack['papers']
    qp, sp = [cache / f'{pid}-{kind}.pdf' for kind in ('question', 'scheme')]
    hashes = [digest(path.read_bytes()) for path in (qp, sp)]
    urls = [paper['full_paper_pdf_url'], paper['full_mark_scheme_pdf_url']]
    series, component = PAPER.fullmatch(pid).groups()
    if (paper['paper_id'] != pid or paper['subject_id'] != SUBJECT or paper['is_official_sample'] or
            paper.get('insert_pdf_url')):
        raise ValueError(f'{pid}: paper identity or source outside the review')
    if (len(set(urls)) != 2 or not all(SOURCE.fullmatch(url) for url in urls) or
            hashes != [paper['question_source_sha256'], paper['scheme_source_sha256']]):
        raise ValueError(f'{pid}: published PDF pair differs')
    units, sections, issues = alayout.extract_questions(qp)
    _, _, total = alayout.choice_groups(units, sections, paper['total_marks'])
    if issues or total != paper['total_marks']:
        raise ValueError(f'{pid}: source paper totals differ from the catalogue')
    units_by_label = {unit['label']: unit for unit in units}
    if len(units_by_label) != len(units):
        raise ValueError(f'{pid}: source paper has conflicting printed labels')
    schemes = alayout.extract_schemes(sp, units)
    parts, ledger = {}, {}
    with fitz.open(qp) as qdoc, fitz.open(sp) as sdoc:
        if not official_cover(qdoc, series[:4], component, False) or not official_cover(sdoc, series[:4], component, True):
            raise ValueError(f'{pid}: document cover identity differs')
        if repair and pid in {NOVEMBER_2021_PAPER_1, NOVEMBER_2021_PAPER_2}:
            restore_2021_assets(pack, bundle, units_by_label, qdoc, sdoc, pid)
            if pid == NOVEMBER_2021_PAPER_1:
                pack_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + '\n')
            bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + '\n')
        repair_context = repair_images and pid in IMAGE_CONTEXT_REPAIRS
        if repair_context:
            restore_image_context(pack, bundle, units_by_label, qdoc, pid)
        repair_pinned = repair_inherited and pid in INHERITED_CONTEXT_REPAIRS
        if repair_pinned:
            restore_inherited_context(pack, bundle, units_by_label, qdoc, pid)
        labels = [hit for hit in alayout.label_hits(sdoc, 1) if hit[1] in units_by_label]
        for q in pack['questions']:
            if q.get('historical_only'):
                continue
            qid = q['question_id']
            outcome = check_unit(q, units_by_label.get(q['scheme_question_number']), paper, qdoc, sdoc, schemes, labels, bundle['assets'])
            ledger[qid] = {'marks': q['marks'], 'reason': outcome if isinstance(outcome, str) else 'verified'}
            if not isinstance(outcome, str):
                parts[qid] = outcome
            elif ((repair_context and q['scheme_question_number'] in IMAGE_CONTEXT_REPAIRS[pid]) or
                  (repair_pinned and q['scheme_question_number'] in INHERITED_CONTEXT_REPAIRS[pid])):
                raise ValueError(f'{qid}: repaired source still fails replay: {outcome}')
        if repair_context or repair_pinned:
            pack_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + '\n')
            bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + '\n')
    return dict(zip(('questionSource', 'schemeSource', 'questionUrl', 'schemeUrl'), hashes + urls), parts=parts), ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path, help='Directory containing the checked official PDF pairs.')
    parser.add_argument('--ledger', required=True, type=Path)
    parser.add_argument('--repair-2021', action='store_true', help='Restore the reviewed November 2021 crops before replay.')
    parser.add_argument('--repair-image-context', action='store_true',
                        help='Rebuild the individually reviewed text and table context crops from their official pages.')
    parser.add_argument('--repair-inherited-context', action='store_true',
                        help='Restore the pinned stems while retaining old archived images.')
    parser.add_argument('--paper', action='append',
                        help='Replay only these published paper IDs. Output covers only the selected papers.')
    args = parser.parse_args()
    packs = json.loads((ROOT / 'data/packs/index.json').read_text())['packs']
    papers = [Path(entry['file']).stem for entry in packs if entry.get('enabled') is not False and
              entry['subject_id'] == SUBJECT and entry['file'].startswith(BANK + '/')]
    if args.paper:
        if set(args.paper) - set(papers):
            parser.error('Each --paper must match an enabled Environmental Science paper.')
        papers = set(args.paper)
    data, ledger = {}, {}
    for pid in sorted(papers):
        if not PAPER.fullmatch(pid):
            parser.error(f'{pid} needs separate source verification')
        try:
            record, ledger[pid] = review_paper(args.sources, pid, args.repair_2021, args.repair_image_context,
                                                  args.repair_inherited_context)
        except (OSError, ValueError, KeyError) as error:
            parser.error(f'{pid}: {error}')
        if record['parts']:
            data[pid] = record
        print(pid, dict(Counter(row['reason'] for row in ledger[pid].values())), file=sys.stderr)
    args.ledger.write_text(json.dumps(ledger, indent=2, sort_keys=True) + '\n')
    print('// Generated from the official AQA Environmental Science source replay.\nexport default ' +
          json.dumps(data, indent=2, sort_keys=True) + ';')


if __name__ == '__main__':
    main()
