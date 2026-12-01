"""Source-pinned geometry for legacy AQA 7402 mark-scheme rows."""
from hashlib import sha256
from pathlib import Path
import re

import fitz

try:
    from .science_layout import canonical_label, lines, source_region
except ImportError:
    from science_layout import canonical_label, lines, source_region

LABEL = re.compile(r'^(?:(?:A|G|Auto)\s+)?(\d{1,2}(?:\s*\.\s*\d{1,2})?)(?:\s+Can see\b.*)?$', re.I)
PRINTED_MARK = re.compile(r'^(?:max\s+)?(?:\d{1,2}\s*[-–]\s*)?(\d{1,2})(?:\s+(?:max|marks?)\b|\s*$)', re.I)
PRINTED_CAP = re.compile(r'^\d{1,2}\s+max\s+(\d{1,2})\s*$', re.I)
COMBINED_MARK = re.compile(r"^(\d{1,2})\s*\+\s*(\d{1,2})$")
NUMBERED_MARK = re.compile(r'^M[1-9]\d?(?:\s|$)')
FULL_CREDIT = re.compile(r'\ball (?:students|candidates) were awarded full marks for this question\b', re.I)

# Each tuple gives the physical PDF page, the four printed table edges in PDF
# points, and the upper-left position of the printed award. Some PDF text
# lines join the award to the guidance column even though a rule separates them.
ROWS = {
    # June 2017, paper 1. Continued tables use their own question rails.
    'f875073d2e02fdefbcd6a612f04b80768f7e72fa1efc168786b56fbcca357064': {
        '05.5': (11, (49.8, 114.38, 545.52, 391.25), (397.42, 119.58)),
        '06.2': (13, (51.48, 114.38, 547.32, 548.35), (387.19, 119.57)),
        '06.3': (14, (49.8, 114.38, 545.52, 358.61), (397.42, 119.58)),
        '09.4': (18, (50.28, 139.22, 545.52, 264.26), (364.03, 144.43)),
    },
    # June 2017, paper 3. Marks in multi-column spans and a headerless table.
    '80100be6b873c3c62e614cc3e724b37d76d0fa55b1c53ac5e1b4695af02d2547': {
        '03.1': (8, (50.28, 145.22, 545.52, 322.13), (296.83, 151.91)),
        '03.3': (8, (50.28, 471.17, 545.52, 639.43), (296.83, 472.12)),
        '06.6': (12, (49.8, 114.38, 545.52, 189.50), (397.42, 121.06)),
        '06.7': (12, (50.28, 195.14, 545.52, 364.13), (385.39, 201.82)),
    },
    # June 2018, paper 1. The mark number is the first field in a joined span.
    'e43d55600f1851c5ffa0796173d79f55efc1de8a44ed52ad63bfb230b0a9ed2c': {
        '07.2': (16, (36.24, 352.49, 531.48, 594.07), (346.51, 363.69)),
        '07.4': (17, (36.24, 128.54, 531.48, 297.53), (346.51, 139.74)),
        '08.3': (19, (36.24, 128.54, 531.48, 594.07), (374.95, 139.74)),
        '10.2': (23, (37.44, 128.54, 531.72, 508.03), (367.75, 139.62)),
    },
    # June 2018, paper 3. The upper unlabelled band belongs to question 06.5.
    'c15512a18a7ba817978858e43d71b62a7b694485c59e97bc9e93bd86fdfc53ca': {
        '06.6': (12, (36.24, 280.49, 531.48, 562.99), (383.23, 285.70)),
    },
    # June 2019, paper 1. The mark cells include trailing space or guidance text.
    'f43201cd7a3335d9d39562f1ac7a7f0ba5621ccd04366a9c27d92dd6283d2f50': {
        '08.4': (19, (36.24, 305.69, 531.48, 475.39), (339.43, 310.89)),
        '10.1': (22, (36.24, 115.82, 531.48, 586.27), (367.75, 121.14)),
        '10.2': (23, (36.24, 128.54, 531.48, 707.50), (346.51, 133.74)),
    },
    # June 2019, paper 3. The first marked rows start before a printed header.
    '0fefccdf77bdd6e94dcfe4efc14538d0a5905576eee529c309cca7ad7e6188b1': {
        '02.1': (8, (35.76, 85.08, 531.48, 290.57), (347.11, 91.79)),
        '02.2': (8, (36.24, 296.21, 531.48, 534.43), (347.11, 302.89)),
    },
    # November 2020, paper 3. Labels sit in the wider continuation column.
    '6fd8946356324ff3ef56f42cf0db37dbfc4eb0dd69a1350f7ad9b82cb63c7c82': {
        '01.3': (7, (70.82, 72.00, 566.64, 259.58), (406.39, 160.07)),
        '03.4': (10, (71.30, 77.64, 566.64, 245.18), (401.83, 103.18)),
        '06.5': (14, (70.82, 72.00, 566.64, 419.57), (406.39, 239.99)),
        '06.6': (14, (70.82, 433.01, 566.64, 601.99), (418.39, 511.72)),
        '06.7': (15, (70.82, 72.00, 566.64, 305.57), (418.39, 78.82)),
    },
}


def award_at(page, rows, point):
    x, y, *glyph = point
    if glyph:
        blocks = page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']
        return [1 for block in blocks for line in block['lines'] for span in line['spans']
                if span['text'].strip() == glyph[0] and abs(span['bbox'][0]-x) < 1.25 and abs(span['bbox'][1]-y) < 1.25]
    awards = []
    for row in rows:
        if abs(row.box.x0-x) >= 1.25 or abs(row.box.y0-y) >= 1.25:
            continue
        if match := PRINTED_CAP.fullmatch(row.text) or PRINTED_MARK.match(row.text):
            awards.append(int(match[1]))
        elif match := COMBINED_MARK.fullmatch(row.text):
            awards.append(int(match[1]) + int(match[2]))
        elif NUMBERED_MARK.match(row.text):
            awards.append(1)
    return awards


def reviewed_rows(path, doc, labels, supplied=None, automatic_credits=None):
    """Return only verified complete row crops for the exact known PDF."""
    archived = ROWS.get(sha256(Path(path).read_bytes()).hexdigest(), {})
    credits = automatic_credits or {}
    result = {}
    for label, review in {**archived, **(supplied or {}), **credits}.items():
        if label not in labels:
            continue
        if isinstance(review, dict):
            number, bounds = review['page'], review['bounds']
            expected_references = review['references']
            methods = review['award_groups']
        else:
            number, bounds, *mark_positions = review
            expected_references = [label]
            methods = [mark_positions]
        page = doc[number - 1]
        rect = fitz.Rect(bounds)
        rows = [row for row in lines(page) if rect.contains((row.box.tl + row.box.br) / 2)]
        references = []
        for row in rows:
            if row.box.x0 >= rect.x0 + 44:
                continue
            if row.text in expected_references:
                references.append(row.text)
            elif match := LABEL.fullmatch(row.text):
                references.append(canonical_label(match[1]))
        if sorted(references) != sorted(expected_references):
            raise ValueError(f'{label}: reviewed scheme row has unexpected labels {references}')
        crop = fitz.Rect(rect.x0 - 1, rect.y0 - 1, rect.x1 + 1, rect.y1 + 1)
        if label in credits:
            if not FULL_CREDIT.search(' '.join(page.get_text(clip=rect).split())):
                raise ValueError(f'{label}: scheme does not confirm automatic full credit')
        else:
            for method in methods:
                awards = [award_at(page, rows, point) for point in method]
                if any(len(cell) != 1 for cell in awards) or sum(map(sum, awards)) != labels[label]:
                    raise ValueError(f'{label}: reviewed scheme row has unexpected awards {awards}')
        result[label] = {'regions': [source_region(doc, page.number, crop)],
                         'html': '', 'marks': labels[label]}
        if label in credits:
            result[label]['automatic_credit'] = True
    return result
