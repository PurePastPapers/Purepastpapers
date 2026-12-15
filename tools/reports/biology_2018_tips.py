"""Recover Examiner Tip boxes whose labels live in embedded publisher images."""
from collections import defaultdict
import hashlib
import re
import unicodedata

CHECKSUM = 'da7a551e2674daa5a06e72b4f059f5936222c6cf0bc6f6433c4ab0351dd42412'
TIP_IMAGE = '6a95df01bf01307019938fe36e797bd0'


def key(text):
    return re.sub(r'\W', '', unicodedata.normalize('NFKC', text).casefold())


def classify_tips(pdf, report):
    import fitz

    if hashlib.sha256(pdf.read_bytes()).hexdigest() != CHECKSUM:
        raise ValueError('Unreviewed edition of the June 2018 Biology report')
    corrections = defaultdict(list)
    evidence = []
    with fitz.open(pdf) as doc:
        for page in doc:
            for image in page.get_image_info(hashes=True):
                if image['digest'].hex() != TIP_IMAGE:
                    continue
                logo = fitz.Rect(image['bbox'])
                boxes = [shape['rect'] for shape in page.get_drawings() if shape['rect'].contains(logo)]
                if len(boxes) != 1:
                    raise ValueError(f'Ambiguous tip box on report page {page.number + 1}')
                region = fitz.Rect(boxes[0])
                region.y0 = logo.y1
                printed = key(page.get_text(clip=region))
                matches = []
                for section in report['sections']:
                    if page.number + 1 not in section['pages']:
                        continue
                    paragraphs = section['paras']
                    for start, paragraph in enumerate(paragraphs):
                        if paragraph['k'] not in ('ex', 'tip') or not key(paragraph['t']):
                            continue
                        matched = ''
                        for end in range(start, len(paragraphs)):
                            matched += key(paragraphs[end]['t'])
                            if not printed.startswith(matched):
                                break
                            if matched == printed:
                                matches.append((section['id'], start, end + 1))
                                break
                if len(matches) != 1:
                    raise ValueError(f'Could not align the complete tip box on report page {page.number + 1}')
                sid, start, end = matches[0]
                corrections[sid].append((start, end))
                evidence.append({'page':page.number+1, 'section':sid, 'bodyBox':list(region), 'paragraphs':end-start})
    if len(evidence) != 20:
        raise ValueError('Tip box count differs from the reviewed Biology report')
    for section in report['sections']:
        for start, end in sorted(corrections[section['id']], reverse=True):
            rows = section['paras'][start:end]
            # A short continuation can have been detached as general prose.
            if rows[-1]['k'] == 'p' and len(rows) > 1:
                rows[-2]['t'] += ' ' + rows.pop()['t']
            section['paras'][start:end] = [{**row, 'k':'tip'} for row in rows]
    return evidence
