"""Reproduce exact AQA GCSE science marking evidence from official sources."""

import argparse
import base64
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import fitz
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.boards.aqa import gcse_stem_bank as archive  # noqa: E402
from tools.boards.aqa.science_choice_rows import complete_single_choice  # noqa: E402
from tools.boards.aqa.science_render import render  # noqa: E402

SHARDS = {
    'synergy-2022': ('AQA_GCSE_COMBSCI_8465', 'aqasynergy', '8465', 2022, r'[1-4][FH]'),
    'synergy-2023': ('AQA_GCSE_COMBSCI_8465', 'aqasynergy', '8465', 2023, r'[1-4][FH]'),
    'synergy-2024': ('AQA_GCSE_COMBSCI_8465', 'aqasynergy', '8465', 2024, r'[1-4][FH]'),
    'synergy-2025': ('AQA_GCSE_COMBSCI_8465', 'aqasynergy', '8465', 2025, r'[1-4][FH]'),
    'chemistry-2022': ('AQA_GCSE_CHEM_8462', 'aqagcsechem', '8462', 2022, r'[12][FH]'),
    'biology-2022': ('AQA_GCSE_BIOL_8461', 'aqagcsebio', '8461', 2022, r'[12][FH]'),
    'biology-2023': ('AQA_GCSE_BIOL_8461', 'aqagcsebio', '8461', 2023, r'[12][FH]'),
    'biology-2024': ('AQA_GCSE_BIOL_8461', 'aqagcsebio', '8461', 2024, r'[12][FH]'),
    'chemistry-2023': ('AQA_GCSE_CHEM_8462', 'aqagcsechem', '8462', 2023, r'[12][FH]'),
    'chemistry-2024': ('AQA_GCSE_CHEM_8462', 'aqagcsechem', '8462', 2024, r'[12][FH]'),
    'trilogy-2020-biology': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2020, r'B[12][FH]'),
    'trilogy-2021-biology': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2021, r'B[12][FH]'),
    'trilogy-2021-chemistry': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2021, r'C[12][FH]'),
    'trilogy-2022': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2022, r'[BC][12][FH]'),
    'trilogy-2023': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2023, r'(?:B[12][FH]|C1[FH]|C2F)'),
    'trilogy-2023-illustrated': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2023, r'(?:B[12][FH]|C1[FH]|C2F)'),
    'trilogy-2024': ('AQA_GCSE_COMBSCI_8464', 'aqatrilogy', '8464', 2024, r'(?:B[12][FH]|C1[FH]|C2F)'),
}
ARCHIVE_SHARDS = {
    'synergy-2022', 'synergy-2023', 'synergy-2024',
    'biology-2022', 'biology-2023', 'biology-2024', 'chemistry-2022',
    'trilogy-2020-biology', 'trilogy-2021-biology', 'trilogy-2021-chemistry', 'trilogy-2022',
    'trilogy-2023-illustrated',
}
# Each exact choice also has to pass the official source, crop and tariff checks.
APPROVED_ARCHIVE_CHOICES = frozenset({
    *archive.REVIEWED_CHOICE_ENDS,
    archive.SYNERGY_2024_3F + '_Q03_1',
    archive.SYNERGY_2024_1F + '_Q08_1',
    'AQA_8461_2022_JUNE_1F_Q01_3',
    'AQA_8461_2022_JUNE_1F_Q01_5',
    'AQA_8461_2022_JUNE_1F_Q05_5',
    'AQA_8461_2022_JUNE_1F_Q07_4',
    'AQA_8461_2022_JUNE_1H_Q01_4',
    'AQA_8461_2023_JUNE_1F_Q01_8',
    'AQA_8461_2023_JUNE_1F_Q04_3',
    'AQA_8461_2023_JUNE_1F_Q02_1',
    'AQA_8461_2023_JUNE_1F_Q02_7',
    'AQA_8461_2023_JUNE_1F_Q02_8',
    'AQA_8461_2023_JUNE_1F_Q05_2',
    'AQA_8461_2023_JUNE_2F_Q01_1',
    'AQA_8461_2023_JUNE_2F_Q01_5',
    'AQA_8461_2023_JUNE_2F_Q01_7',
    'AQA_8461_2024_JUNE_2F_Q01_3',
    'AQA_8461_2024_JUNE_2F_Q02_1',
})
ARCHIVE_VISUAL_HOLDS = {
    'AQA_8465_2022_JUNE_3F_Q01_1': 'question crop omits the sentence to complete',
    'AQA_8465_2023_JUNE_1F_Q07_3': 'stem includes an adjacent answer field',
    'AQA_8461_2023_JUNE_1F_Q03_2': 'stem includes the preceding part’s incomplete equation',
}
# These selected parts were independently checked for the meaning of the
# prompt and its stem. A source replay alone cannot establish that a part
# does not rely on a worked example, experiment, or stimulus elsewhere.
TRILOGY_2020_BIOLOGY_REVIEW = {
    'B1F': '01.2 01.7 03.4 03.7 04.2 04.4 04.5 06.1 06.8',
    'B1H': '02.1 02.8 03.1 03.2 03.4 04.3 04.4 04.5 05.1',
    'B2F': '03.1 03.2 04.3 04.4 05.2 05.3 06.2 06.4 07.4 07.5 07.6',
    'B2H': '01.2 01.4 02.4 02.5 03.1 03.2 03.3 03.4 05.2 05.4 06.1 07.3',
}
TRILOGY_2020_BIOLOGY_HOLDS = {
    ('B1F', '01.6'): 'restored conclusion shares the previous scored part’s crop boundary',
    ('B1F', '06.7'): 'the earlier villus cell image is required',
    ('B1H', '02.7'): 'the earlier villus cell image is required',
    ('B1H', '05.4'): 'the prompt refers to the learner’s earlier light-intensity answer and source graph',
    ('B2F', '06.7'): 'the earlier snail image is required',
    ('B2H', '01.7'): 'the earlier snail image is required',
    ('B2H', '06.3'): 'the scheme awards follow-through from the learner’s ammonite estimate',
}
TRILOGY_2020_PRINTED_STIMULUS = {
    ('B1F', '01.6'), ('B1F', '03.4'), ('B1F', '03.7'),
    ('B2F', '07.5'), ('B2F', '07.6'), ('B2H', '02.5'),
}
TRILOGY_2021_BIOLOGY_REVIEW = {
    'B1F': '02.7 02.8 02.9 03.2 03.3 03.8',
    'B1H': '03.1 04.2 06.5',
    'B2F': '01.3 01.5 02.2 02.3 02.8 05.1 05.2',
    'B2H': '03.1 03.3 03.4 03.5 05.1 05.3 05.4 06.1',
}
TRILOGY_2021_BIOLOGY_HOLDS = {
    ('B1F', '02.3'): 'microbiology practical outside this written review',
    ('B1F', '03.7'): 'earlier flask setup is missing from the crop',
    **{(form, label): 'earlier pondweed apparatus and method are missing from the crop'
       for form, labels in (('B1F', ('05.3', '05.4', '05.5')), ('B1H', ('01.3', '01.4', '01.5')))
       for label in labels},
}
TRILOGY_2021_CHEMISTRY_REVIEW = {
    'C1F': '02.6 04.3 04.4 07.3 07.4',
    'C1H': '02.3 02.4 04.2 04.3 05.1 05.2 07.1',
    'C2F': '02.3 02.4 03.1 03.4 04.1 04.5 05.2 05.3 05.4 07.5',
    'C2H': '02.4 02.5 03.1 03.2 03.3 03.5 05.1 05.2 05.4 05.5 05.6 06.1 06.2 06.3 06.4 06.6',
}
TRILOGY_2021_CHEMISTRY_PRINTED_STIMULUS = {
    ('C2F', '02.3'), ('C2F', '02.4'), ('C2F', '04.5'), ('C2H', '05.2'),
}
TRILOGY_2021_CHEMISTRY_HOLDS = {
    ('C1F', '05.1'): 'applying the rubric requires checking the apparatus shown with the method',
    ('C1F', '06.2'): 'the four atomic-model diagrams are required to select the correct option',
    ('C1F', '06.3'): 'the earlier atomic-model diagrams are required to identify the Chadwick model',
    ('C1H', '01.2'): 'the four atomic-model diagrams are required to select the correct option',
    ('C1H', '01.3'): 'the earlier atomic-model diagrams are required to identify the Chadwick model',
    ('C1H', '03.2'): 'applying the rubric requires checking the apparatus shown with the method',
    ('C1H', '06.2'): 'the original crucible and lid apparatus is required to assess the comparison',
    ('C2F', '02.1'): 'this part requires drawing a bar on the supplied axes',
    ('C2F', '04.3'): 'this part is marked on connecting lines between two printed option columns',
    ('C2H', '04.3'): 'the earlier copper-production graph is required to interpret the trend',
}
TRILOGY_INSPECTED_HOLDS = {
    'trilogy-2020-biology': TRILOGY_2020_BIOLOGY_HOLDS,
    'trilogy-2021-chemistry': TRILOGY_2021_CHEMISTRY_HOLDS,
}
TRILOGY_NOVEMBER_REVIEWS = {
    'trilogy-2020-biology': TRILOGY_2020_BIOLOGY_REVIEW,
    'trilogy-2021-biology': TRILOGY_2021_BIOLOGY_REVIEW,
    'trilogy-2021-chemistry': TRILOGY_2021_CHEMISTRY_REVIEW,
}
TRILOGY_2022_WRITTEN_REVIEW = {
    'B1F': '03.2 03.3 04.3 04.4 04.7 05.3 05.6 06.1 06.3 06.4',
    'B1H': '01.3 01.6 02.1 02.3 02.4 04.1 06.1',
    'B2F': '02.3',
    'B2H': '03.1',
    'C1F': '02.2 02.3 02.5 04.1 04.2 04.3 04.4 05.1 05.2 05.3 05.4',
    'C1H': '01.1 01.2 01.3 01.4 04.1 04.2 06.2 06.3 07.2 07.3 07.5 07.6',
    'C2H': '01.4 02.3 03.1 04.2 04.3 05.3 05.4 06.2 06.4 06.6',
}
TRILOGY_2022_CONTEXT_HOLDS = {
    ('B1H', '03.3'): 'earlier experimental method is absent from the marking evidence',
    ('B2F', '03.5'): 'the earlier insect stimulus is missing from the marking evidence',
    ('B2H', '06.3'): 'the polar bear narrative awaits attribution verification',
    ('C2H', '06.5'): 'the earlier balanced ammonia equation is missing from the marking evidence',
}
# Individually checked written answers with all necessary printed figures,
# tables, and response fields present. Approval is tied to the exact source
# revision and part, and permits only the names of included evidence.
TRILOGY_ILLUSTRATED_WORDS = frozenset({'figure', 'table'})
TRILOGY_ILLUSTRATED_REVIEW = {
    'AQA_8464_2022_JUNE_B1F': (
        'ac28d2ebee3b0fca06175b003f4b9faf562e7824cdc1b2ef16a78cc7b6a38a79',
        '01.7 01.9 02.1 02.3 02.6 02.7 04.6 05.4 06.2 06.5',
    ),
    'AQA_8464_2022_JUNE_B1H': (
        '4a3046f1ec3462d05337c447ccad8cf7519641a47622a01dec4a411cbccf2b66',
        '02.2 02.5 04.4',
    ),
    'AQA_8464_2022_JUNE_B2F': (
        'eee13c6ce15e96ad0719ebfada4e340869952075596be8ea9114eb08353f2222',
        '02.7 02.8 02.9 03.3',
    ),
    'AQA_8464_2022_JUNE_B2H': (
        'e9ac7770edf8340cb645ad8634bc58c75dae066155d081252ed78414795c4ecd',
        '06.1',
    ),
    'AQA_8464_2022_JUNE_C1F': (
        '67a5242dcc30e5bc00f319fcdbe70f1d0bc873b77f6ff7b795d7a31d2edf3ce9',
        '01.2 01.5 01.7 02.4 03.2 03.8 04.6',
    ),
    'AQA_8464_2022_JUNE_C1H': (
        '8501c6b7655f5e9aca958fc20ebcea08d0c3d3b88a3aad4d8aaddf12505c354d',
        '04.3 05.4',
    ),
    'AQA_8464_2023_JUNE_B1F': (
        'f7d4e208323f374a1d7f7defd515079c6272dbd05e3b26324e65fdb98ade925d',
        '01.3 06.4 06.6',
    ),
    'AQA_8464_2023_JUNE_B1H': (
        '75530377cb5a9e2caa34a6c2ba55e6db7b0ef123788812128d042a5c0c17675f',
        '01.4 01.6 06.2 07.7',
    ),
    'AQA_8464_2023_JUNE_B2H': (
        '59aeb3c59694eefd6296113f44eb239b8f6463d89fa117eb3c1b3727d04de36e',
        '05.5',
    ),
    'AQA_8464_2023_JUNE_C1F': (
        'f2d25ef677b180aca5f2b19c03a2b4fbbdfa4bc158e24d17475e24fc244562c8',
        '03.5 03.7',
    ),
    'AQA_8464_2023_JUNE_C1H': (
        '89ce47d98c17ff50cc5b624fffec07f6ad5db0c40c121378e81cc2f54757aba7',
        '04.2 05.3',
    ),
}
PART = re.compile(r'\d{2}\.\d{1,2}')
UNSUPPORTED = re.compile(
    r'\b(?:draw|plot|sketch|shade|label|circle|underline|highlight|join|annotate)\s+(?!one\b)'
    r'|\bdraw\b|\bplot\b|\bsketch\b|\b(?:insert|equation sheet|data (?:sheet|booklet)|'
    r'photograph|diagram|graph|figure|table|chart|another question|question \d|previous (?:part|question))\b',
    re.I)
IMPLICIT_REFERENCE = re.compile(
    r'\b(?:periodic table|equations? sheet|opposite page|previous page|answer booklet|answer sheet|shown (?:above|below)|'
    r'(?:ecf|carry forward|credit) from (?:part|question)|(?:earlier|following) (?:part|question))\b', re.I)
MAX_PDF_BYTES = 8_000_000
# Exact findings from comparing the published crops with the original pages.
SYNERGY_VISUAL_HOLDS = {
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


def open_public(url, timeout):
    request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return build_opener(NoRedirect).open(request, timeout=timeout)


def get_pdf(url, digest, path, fetch):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc) != ('https', 'www.aqa.org.uk') or not parts.path.startswith('/files/'):
        raise ValueError('Source must be a direct public AQA PDF')
    if not path.exists() and fetch:
        with open_public(url, timeout=35) as response:
            raw = response.read(MAX_PDF_BYTES + 1)
        if len(raw) > MAX_PDF_BYTES or sha256(raw).hexdigest() != digest or not raw.startswith(b'%PDF-'):
            raise ValueError(f'Official PDF bytes do not match the pack: {path.name}')
        path.write_bytes(raw)
    if path.stat().st_size > MAX_PDF_BYTES or sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Local copy differs from official source: {path.name}')
    return path


def read(path):
    return json.loads(path.read_text())


def covers_document(doc, qualification, year, component, is_scheme):
    cover = ' '.join(doc[0].get_text().split())
    session = rf'\bJune {year}\b' if is_scheme else rf'\b(?:May|June) {year}\b'
    printed_component = r'\s*/?\s*'.join((component[0], component[1:])) if component[0].isalpha() else component
    matches_session = re.search(session, cover, re.I)
    # Archived question booklets can omit the human-readable exam date.
    # Its first-page identifier still encodes the series, qualification and tier.
    if not matches_session and year in {2020, 2021, 2022} and not is_scheme:
        matches_session = re.search(rf'\bJUN{year % 100:02}{qualification}{re.escape(component)}01\b', cover, re.I)
    return (re.search(rf'\b{qualification}\s*/\s*{printed_component}\b', cover) and matches_session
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


def label_positions(doc):
    positions = {}
    for page in list(doc)[1:]:
        rail = archive.layout.page_edges(page, archive.layout.table_rectangles(page))
        lines = sorted(archive.layout.lines(page, split_question_digits=True),
                       key=lambda row: (round(row.box.y0, 1), row.box.x0))
        for row in archive.layout.assemble_question_labels(lines, rail):
            label = archive.layout.question_label(row, rail)
            if label:
                positions.setdefault(label, (page.number + 1, row.box.y0))
    return positions


def labels_in_regions(doc, regions, positions):
    return [label for label, (page, top) in positions.items() if PART.fullmatch(label)
            and any(region['page'] == page and
                    region['bbox'][1] * doc[page - 1].rect.height <= top + 1 <
                    region['bbox'][3] * doc[page - 1].rect.height for region in regions)]


def earlier_text_baseline(doc, regions, parent, label):
    # The publisher positions the body sentence slightly above the printed
    # digits' bounding box, but on the same text baseline. Find the printed
    # parent at its known left-rail position and reject text above that row.
    if not parent:
        return bool(regions)
    parent_number, top = parent
    page = doc[parent_number - 1]
    baselines = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['bbox'][0] < page.rect.width * .15 and s['text'].strip()]
            number = re.sub(r'\s+', '', ''.join(s['text'] for s in spans))
            if number == label and abs(line['bbox'][1] - top) <= 1:
                baselines.extend(s['origin'][1] for s in spans)
    if not baselines:
        return bool(regions)
    baseline = min(baselines)
    for region in regions:
        number = region['page']
        if number > parent_number:
            continue
        page = doc[number - 1]
        left, top, right, bottom = region['bbox']
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                for span in line['spans']:
                    x, y = span['origin']
                    if (left * page.rect.width <= x < right * page.rect.width
                            and top * page.rect.height <= y < bottom * page.rect.height
                            and (number < parent_number or y < baseline - 2.5)
                            and re.search(r'[A-Za-z0-9]', span['text'])):
                        return True
    return False


def contains_raster(doc, regions):
    for region in regions:
        page = doc[region['page'] - 1]
        left, top, right, bottom = region['bbox']
        bounds = fitz.Rect(left * page.rect.width, top * page.rect.height,
                           right * page.rect.width, bottom * page.rect.height)
        if any(bounds.intersects(fitz.Rect(img['bbox'])) for img in page.get_image_info()):
            return True
    return False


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


def has_earlier_answer_rules(doc, regions, parent):
    if not parent:
        return False
    for region in regions:
        number = region['page']
        if number > parent[0]:
            continue
        page = doc[number - 1]
        left, top, right, bottom = region['bbox']
        start = top * page.rect.height
        end = bottom * page.rect.height if number < parent[0] else min(bottom * page.rect.height, parent[1])
        if end - start < 5:
            continue
        for drawing in page.get_drawings():
            box = drawing['rect']
            visible_width = min(right * page.rect.width, box.x1) - max(left * page.rect.width, box.x0)
            if box.height <= 1.5 and visible_width > .22 * page.rect.width and start <= box.y0 < end - 2:
                return True
    return False


def archive_boundary_hold(question, questions):
    if reason := ARCHIVE_VISUAL_HOLDS.get(question['question_id']):
        return reason
    if question['paper_id'] == 'AQA_8461_2023_JUNE_1H' and question['question_number'] == '3':
        return 'practical microbiology investigation outside the written archive review'
    p = question.get('provenance', {})
    regions = [*p.get('source_regions', []), *p.get('context_regions', [])]
    for other in questions:
        if other['question_id'] == question['question_id']:
            continue
        for a in regions:
            for b in other.get('provenance', {}).get('source_regions', []):
                if a['page'] != b['page']:
                    continue
                ax0, ay0, ax1, ay1 = a['bbox']
                bx0, by0, bx1, by1 = b['bbox']
                # Ignore small overlaps caused by the renderer's crop padding.
                if min(ax1, bx1) - max(ax0, bx0) > .02 and min(ay1, by1) - max(ay0, by0) > .003:
                    return 'crop overlaps the response area of another scoring unit'
    return None


def check_unit(q, unit, scheme, qdoc, sdoc, paper, bundle, source_hashes, positions, subject, bank, qual, visual_holds, strict_review, allow_choice=False, baseline_review=False,
               illustrated=False):
    label, marks, pid = q.get('part_label', ''), q['marks'], paper['paper_id']
    p, context = q['provenance'], q.get('context', {})
    if (not PART.fullmatch(label) or q['question_id'] != archive.part_id(pid, label)
            or q['question_number'] != str(int(label.partition('.')[0]))
            or q['scheme_question_number'] != label or q['scheme_scope'] != 'part'
            or q['source_type'] != 'real_past_paper' or q['subject_id'] != subject
            or q['level'] != 'GCSE' or q['qualification_code'] != qual
            or p['review_status'] != 'auto_reconciled' or p['extraction_version'] != archive.VERSION):
        return 'scope or record type'
    if (not 1 <= marks <= 3 or not unit or not scheme or p['printed_tariffs'] != [marks]
            or p['original_parts'] != [label] or unit['marks'] != marks or unit.get('tariff_basis')
            or scheme['marks'] != marks or len(scheme['regions']) > 2):
        return 'independent tariff or scheme unresolved'
    if (q.get('depends_on_question_ids') or q.get('response_type') or unit['dependencies']
            or unit['removed'] or context.get('required_stimulus_unavailable')
            or p.get('scheme_fallback') or p.get('scheme_document_kind') or p.get('part_scheme_tariff_discrepancy')
            or any(not illustrated or match.group().casefold() not in TRILOGY_ILLUSTRATED_WORDS
                   for match in UNSUPPORTED.finditer(unit['text']))
            or archive.layout.DEPENDENCY.search(unit['text'])):
        return 'response format, dependency or unavailable evidence'
    if reason := visual_holds.get((paper['paper_code'], label)):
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
    reviewed_stem = archive.synergy_reviewed_stem(pid, source_hashes[0], label)
    if reviewed_stem:
        # These exact printed sentences refer to a figure but contain all facts
        # required by the rubric themselves. Their crops exclude the photographs.
        for region in reviewed_stem:
            page = qdoc[region['page'] - 1]
            left, top, right, bottom = region['bbox']
            width, height = page.rect.width, page.rect.height
            bounds = fitz.Rect(left * width, top * height, right * width, bottom * height)
            if any(bounds.intersects(fitz.Rect(image['bbox'])) for image in page.get_image_info()):
                return 'reviewed written context overlaps an image'
    reviewed_figure_description = bool(reviewed_stem and pid == archive.SYNERGY_2024_3F)
    unsupported_context = any(
        not (reviewed_figure_description and match.group().casefold() == 'figure'
             or illustrated and match.group().casefold() in TRILOGY_ILLUSTRATED_WORDS)
        for match in UNSUPPORTED.finditer(context_text)
    )
    if (archive.layout.REMOVED.search(question_text + context_text) or unsupported_context
            or re.search(r'\[(?:\d{1,2})\s+marks?\]', context_text, re.I)):
        return 'shared context includes unsupported or scored material'
    parent = positions.get(unit['parent'])
    has_earlier_text = (earlier_text_baseline(qdoc, unit['context_regions'], parent, unit['parent'])
                        if baseline_review else unrelated_leading_text(qdoc, unit['context_regions'], parent))
    if has_earlier_text:
        return 'shared context includes text before the official parent heading'
    if baseline_review and (contains_raster(sdoc, scheme['regions'])
                            or (not illustrated and contains_raster(qdoc, [*unit['regions'], *unit['context_regions']]))):
        return 'diagram or raster context awaits individual review'
    if strict_review:
        if labels_in_regions(qdoc, unit['regions'], positions) != [label] or labels_in_regions(
                qdoc, unit['context_regions'], positions):
            return 'question or context crop crosses a scored-unit boundary'
        scheme_text = ' '.join(region_text(sdoc, region) for region in scheme['regions'])
        if IMPLICIT_REFERENCE.search(' '.join((question_text, context_text, scheme_text))):
            return 'additional or preceding evidence not verified'
        if re.search(r'\b(?:tick|choose|select|match)\b', question_text, re.I) and (
                not allow_choice or not complete_single_choice(
                    unit, scheme, qdoc, positions, archive.layout.lines,
                    archive.REVIEWED_CHOICE_ENDS.get(q['question_id']))):
            return 'option-based crop awaits boundary and option-completeness review'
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
            route = re.fullmatch(rf'assets/{bank}/{pid}/([\w-]+\.webp)', path)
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
    part = {'label': label, 'marks': marks, 'assets': assets}
    default = f"Q{label.replace('.', '_')}"
    question, scheme = [path.rsplit('/', 1)[-1] for path, _, _ in images[:2]]
    if question != f'{default}.webp':
        part['questionAsset'] = question
    if scheme != f'{default}_scheme.webp':
        part['schemeAsset'] = scheme
    return part


def published_bundle(bank, pid):
    url = f'https://purepastpapers.com/data/{bank}-assets/{pid}.json'
    with open_public(url, timeout=30) as response:
        raw = response.read(12_000_001)
    if len(raw) > 12_000_000:
        raise ValueError(f'{pid}: published bundle exceeds marker limit')
    return json.loads(raw)['assets']


def audit(cache, fetch, bundles, shard, allow_published, selection, verified_choices=False, ledger=None, screen=False):
    subject, bank, qualification, year, component = SHARDS[shard]
    series = 'NOVEMBER' if shard in TRILOGY_NOVEMBER_REVIEWS else 'JUNE'
    paper_pattern = re.compile(rf'AQA_{qualification}_{year}_{series}_{component}')
    index = read(ROOT / 'data/packs/index.json')['packs']
    results, counts = {}, {}
    count_label = 'sourceChecksPassed' if screen else 'eligible'
    for entry in index:
        pid = Path(entry['file']).stem
        if (entry['subject_id'] != subject or entry.get('enabled') is False or not paper_pattern.fullmatch(pid)
                or (selection and pid not in selection)):
            continue
        pack = read(ROOT / 'data/packs' / entry['file'])
        paper, = pack['papers']
        qsrc, ssrc = (paper[key] for key in ('full_paper_pdf_url', 'full_mark_scheme_pdf_url'))
        source_hashes = [pack['questions'][0]['provenance'][key]
                         for key in ('question_source_sha256', 'scheme_source_sha256')]
        dispositions = {} if ledger is not None else None
        with TemporaryDirectory(dir=cache, prefix='paper-') as directory:
            source_dir = Path(directory) if allow_published else cache
            try:
                qpath = get_pdf(qsrc, source_hashes[0], source_dir / f'{pid}-question.pdf', fetch)
                spath = get_pdf(ssrc, source_hashes[1], source_dir / f'{pid}-scheme.pdf', fetch)
                bundle_path = bundles / f'{pid}.json'
                if bundle_path.is_file() and bundle_path.stat().st_size <= 12_000_000:
                    bundle = read(bundle_path)['assets']
                elif allow_published:
                    bundle = published_bundle(bank, pid)
                else:
                    raise ValueError(f'{pid}: local bundle missing or outside the marker limit')
                with fitz.open(qpath) as qdoc, fitz.open(spath) as sdoc:
                    selected, held = audit_paper(pack, paper, bundle, source_hashes, qpath, spath, qdoc, sdoc,
                                                 subject, bank, qualification, year, shard, verified_choices, dispositions, screen)
            except (OSError, ValueError) as error:
                counts[pid] = {count_label: 0, 'unverified': len(pack['questions']), 'reason': str(error)}
                if ledger is not None:
                    ledger[pid] = {'questionSource': source_hashes[0], 'schemeSource': source_hashes[1],
                                   'units': {q['question_id']: ledger_row(q, 'source_unverified', str(error))
                                             for q in pack['questions']}}
                continue
        if ledger is not None:
            ledger[pid] = {'questionSource': source_hashes[0], 'schemeSource': source_hashes[1], 'units': dispositions}
        if selected and not screen:
            results[pid] = {'questionSource': source_hashes[0], 'schemeSource': source_hashes[1], 'parts': selected}
        counts[pid] = {count_label: len(selected), 'held': dict(sorted(held.items()))}
    print(json.dumps(counts, indent=2), file=sys.stderr)
    return results


def ledger_row(q, status, reason=None):
    row = {'stem': q.get('question_number'), 'part': q.get('part_label'), 'marks': q.get('marks'), 'status': status}
    if reason:
        row['reason'] = reason
    return row


def audit_paper(pack, paper, bundle, source_hashes, qpath, spath, qdoc, sdoc, subject, bank, qualification, year, shard,
                verified_choices=False, dispositions=None, screen=False):
    pid = paper['paper_id']
    if (not covers_document(qdoc, qualification, year, paper['paper_code'], False)
            or not covers_document(sdoc, qualification, year, paper['paper_code'], True)):
        raise ValueError(f'{pid}: official cover does not match paper identity')
    visual_holds = SYNERGY_VISUAL_HOLDS if shard == 'synergy-2025' else {}
    november_review = TRILOGY_NOVEMBER_REVIEWS.get(shard)
    older_trilogy = shard == 'trilogy-2020-biology'
    inspected_holds = TRILOGY_INSPECTED_HOLDS.get(shard, {})
    pending_status = 'awaiting_review' if screen or shard in TRILOGY_INSPECTED_HOLDS else 'held'
    if november_review is not None:
        # AQA's public November catalogue uses the June-version booklets.
        # Require the matching November link format as well as both covers.
        code = f"{qualification}{paper['paper_code']}"
        prefix = f'.{year}.november.AQA-{code}-'
        suffix = f'-NOV{year % 100:02}_PDF/'
        scheme_kind = 'W-MS' if older_trilogy else 'MS'
        if (paper.get('series') != 'November'
                or prefix + 'QP' + suffix not in paper['full_paper_pdf_url']
                or prefix + scheme_kind + suffix not in paper['full_mark_scheme_pdf_url']):
            raise ValueError(f'{pid}: publisher November catalogue links do not match')
        if shard == 'trilogy-2021-biology':
            visual_holds = TRILOGY_2021_BIOLOGY_HOLDS
    units = archive.layout.extract(qpath)['units']
    archive.extend_regions(qdoc, units)
    archive.restore_reviewed_source_regions(pid, source_hashes[0], units)
    archive.response_areas.extend_archive_prompts(pid, source_hashes[0], units)
    archive.answer_format.apply(pid, source_hashes[0], source_hashes[1], units)
    positions = label_positions(qdoc)
    schemes, _ = archive.schemes.extract(spath, units)
    by_label = {unit['label']: unit for unit in units}
    if len(by_label) != len(units):
        raise ValueError(f'{pid}: official question labels collide')
    selected, held = {}, Counter()
    approved_source, approved_labels = TRILOGY_ILLUSTRATED_REVIEW.get(pid, ('', ''))
    illustrated_labels = set(approved_labels.split()) if approved_source == source_hashes[0] else set()
    for q in pack['questions']:
        label = q.get('part_label')
        unit = by_label.get(label)
        illustrated = label in illustrated_labels and shard in {'trilogy-2022', 'trilogy-2023-illustrated'}
        # This previously reviewed written answer shares the pH graph on
        # page 22 with 05.6. Only 05.7 asks for an explanation. Keep the
        # numeric read-off and all other illustrated questions out of this exception.
        if (shard == 'biology-2023' and pid == archive.BIOLOGY_2023_1F and label == '05.7'
                and source_hashes[0] == archive.BIOLOGY_2023_1F_SHA and unit
                and unit['context_regions'][-1:] == [
                    {'page': 22, 'bbox': [0.07008, 0.073544, 0.902977, 0.3979]}]):
            illustrated = True
        key = paper['paper_code'], label
        if reason := inspected_holds.get(key):
            held[reason] += 1
            if dispositions is not None:
                dispositions[q['question_id']] = ledger_row(q, 'inspected_hold', reason)
            continue
        table_review = (older_trilogy and key in TRILOGY_2020_PRINTED_STIMULUS
                        or shard == 'trilogy-2021-biology' and key in {('B2H', '05.3'), ('B2H', '05.4')}
                        or shard == 'trilogy-2021-chemistry' and key in TRILOGY_2021_CHEMISTRY_PRINTED_STIMULUS)
        if table_review:
            illustrated = bool(unit and not contains_raster(qdoc, [*unit['regions'], *unit['context_regions']]))
        if shard == 'trilogy-2023-illustrated' and not illustrated:
            reason = 'part awaits individual illustrated-context review'
            held[reason] += 1
            if dispositions is not None:
                dispositions[q['question_id']] = ledger_row(q, 'awaiting_review', reason)
            continue
        if shard in ARCHIVE_SHARDS:
            reason = archive_boundary_hold(q, pack['questions'])
            if not reason and unit and re.search(r'\bcomplete the sentences?\b', unit['text'], re.I):
                reason = 'sentence-completion prompt requires a verified full blank and surrounding text'
            if not reason and unit and has_earlier_answer_rules(
                    qdoc, unit['context_regions'], positions.get(unit['parent'])):
                reason = 'stem crop shows ruled response space from before the parent question'
            if reason:
                held[reason] += 1
                if dispositions is not None:
                    dispositions[q['question_id']] = ledger_row(q, pending_status, reason)
                continue
        outcome = check_unit(q, unit, schemes.get(label), qdoc, sdoc, paper, bundle, source_hashes,
                             positions, subject, bank, qualification, visual_holds, shard != 'synergy-2025',
                             verified_choices and shard in ARCHIVE_SHARDS and q['question_id'] in APPROVED_ARCHIVE_CHOICES,
                             baseline_review=november_review is not None or shard in {'trilogy-2022', 'trilogy-2023-illustrated'},
                             illustrated=illustrated)
        if (not screen and shard == 'trilogy-2022' and not illustrated and isinstance(outcome, dict)
                and label not in TRILOGY_2022_WRITTEN_REVIEW.get(paper['paper_code'], '').split()):
            outcome = TRILOGY_2022_CONTEXT_HOLDS.get((paper['paper_code'], label), 'part awaits individual context review')
        if (not screen and november_review is not None and isinstance(outcome, dict)
                and label not in november_review.get(paper['paper_code'], '').split()):
            if dispositions is not None:
                dispositions[q['question_id']] = ledger_row(q, 'awaiting_review', 'individual source review pending')
            held['individual source review pending'] += 1
            continue
        if isinstance(outcome, str):
            held[outcome] += 1
            if dispositions is not None:
                dispositions[q['question_id']] = ledger_row(q, pending_status, outcome)
        else:
            selected[q['question_id']] = outcome
            if dispositions is not None:
                dispositions[q['question_id']] = ledger_row(q, 'source_checks_passed' if screen else 'verified')
    return selected, held


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--shard', action='append', choices=SHARDS, help='Audit one or more named shards.')
    parser.add_argument('--paper', action='append', default=[], help='Limit checks to an exact canonical paper ID.')
    parser.add_argument('--fetch', action='store_true', help='Download missing official AQA PDFs into the cache.')
    parser.add_argument('--bundles', type=Path, help='Directory of the canonical published image bundles.')
    parser.add_argument('--published-bundles', action='store_true',
                        help='Use the official site bundles when local copies are missing and discard fetched PDFs per paper.')
    parser.add_argument('--verified-choices', action='store_true', help='Include the individually reviewed archive choices.')
    parser.add_argument('--ledger', type=Path, help='Write exact part dispositions by paper and printed stem as JSON.')
    parser.add_argument('--screen', action='store_true', help='Print JSON review priorities. This mode never emits a runtime manifest.')
    args = parser.parse_args()
    if args.screen and (not args.shard or any(shard not in ARCHIVE_SHARDS for shard in args.shard)):
        parser.error('--screen requires explicit archive shards')
    args.cache.mkdir(parents=True, exist_ok=True)
    result = {}
    ledger = {} if args.ledger or args.screen else None
    for shard in args.shard or ['synergy-2025']:
        bundles = args.bundles or ROOT / 'data' / f'{SHARDS[shard][1]}-assets'
        result.update(audit(args.cache, args.fetch, bundles, shard, args.published_bundles, set(args.paper),
                            args.verified_choices, ledger, args.screen))
    if args.ledger:
        args.ledger.write_text(json.dumps(ledger, indent=2, sort_keys=True) + '\n')
    if args.screen:
        ranked = [
            {'paper': paper, 'sourceChecksPassed': sum(row['status'] == 'source_checks_passed' for row in record['units'].values())}
            for paper, record in ledger.items()
        ]
        ranked.sort(key=lambda item: (-item['sourceChecksPassed'], item['paper']))
        print(json.dumps({'mode': 'preselection_only', 'reviewOrder': ranked, 'papers': ledger}, indent=2, sort_keys=True))
        sys.exit(0)
    # Executable module for the statically served browser and Supabase bundle.
    print('// Generated by tools/ai-marking-review-synergy.py.')
    print('export default ' + json.dumps(result, indent=2, sort_keys=True) + ';')
