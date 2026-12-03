#!/usr/bin/env python3
"""Locate the original 9PL0 essay options, source extracts and mark-scheme regions."""
import re
from dataclasses import dataclass

import fitz


GROUPS = {
    '01': [('1a', '1b'), ('2a', '2b'), ('3a', '3b')],
    '02': [('1a', '1b'), ('2a', '2b'), ('3a', '3b', '4a', '4b', '5a', '5b', '6a', '6b', '7a', '7b')],
    '3A': [('1a', '1b'), ('3a', '3b', '3c')],
    '3B': [('1a', '1b'), ('3a', '3b', '3c')],
}
CHOOSE = {'01': [1, 1, 1], '02': [1, 1, 1], '3A': [1, 2], '3B': [1, 2]}
IDEAS = {'3': 'Anarchism', '4': 'Ecologism', '5': 'Feminism', '6': 'Multiculturalism', '7': 'Nationalism'}
REF = re.compile(r'^(?:(\d)\s*)?\(([abc])\)\s*(\S.*)$')
SOURCE_REF = re.compile(r'^Source\s*1\s*\(([ab])\)$', re.I)
RUBRIC_END = re.compile(r'^(?:You must|In your (?:answer|response)|\(\s*\d+\s*\)$)', re.I)
STOP_QUESTION = re.compile(
    r'^(?:AND[/ ]?OR|OR|(?:AND )?EITHER|(?:Anarchism|Ecologism|Feminism|Multiculturalism|Nationalism)|'
    r'\(Total for Question .+|TOTAL FOR PAPER.+|\.{4,}|BLANK PAGE|Do not turn over|'
    r'Write your answer.+|Indicate which question.+|If you change.+|Mark your answer.+)$', re.I,
)


@dataclass
class Line:
    box: tuple
    text: str


def lines(page):
    data = page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)
    return sorted(
        (Line(tuple(line['bbox']), ' '.join(''.join(span['text'] for span in line['spans']).split()))
         for block in data['blocks'] for line in block.get('lines', [])
         if abs(line['dir'][1]) < .1),
        key=lambda line: (round(line.box[1], 1), line.box[0]),
    )


def region(page, lower_y, upper_y, left, right):
    w, h = page.rect.width, page.rect.height
    if not (0 <= lower_y < upper_y <= h and 0 <= left < right <= w):
        raise ValueError(f'Invalid crop on page {page.number + 1}: {lower_y}, {upper_y}, {left}, {right}')
    return {'page': page.number + 1, 'bbox': [round(value, 6) for value in
                                             (left / w, lower_y / h, right / w, upper_y / h)]}


def body(page):
    # Exclude vertical side labels via line direction, barcodes and folios by geometry.
    return [l for l in lines(page) if 35 < l.box[1] < page.rect.height - 40 and
            l.box[0] > 30 and l.text and not re.match(r'^(?:\*?[PS]\d{5}|Turn over$|\d{1,2}$)', l.text)]


def extract_insert(doc, start, stop):
    starts = {}
    for i in range(start, stop):
        for l in body(doc[i]):
            m = SOURCE_REF.fullmatch(l.text)
            if m:
                key = f'1{m[1].lower()}'
                if key in starts:
                    raise ValueError(f'Duplicate source title {key}')
                starts[key] = (i, l.box[1])
    if set(starts) != {'1a', '1b'}:
        raise ValueError(f'Expected both source booklet extracts, found {starts}')
    sources = {}
    for key, (begin, top) in starts.items():
        end = starts['1b'][0] if key == '1a' else stop
        regions = []
        for i in range(begin, end):
            page = doc[i]
            candidates = [l for l in body(page) if (i != begin or l.box[1] >= top - .1)
                          and not re.match(r'^(?:BLANK PAGE|Every effort has been made|Sources taken from)', l.text, re.I)]
            if not candidates:
                continue
            boxes = [l.box for l in candidates]
            image_boxes = [im['bbox'] for im in page.get_image_info() if im['bbox'][1] >= (top if i == begin else 40)
                           and im['bbox'][3] <= page.rect.height - 35]
            boxes.extend(image_boxes)
            regions.append(region(page, max(34, min(b[1] for b in boxes) - 5),
                                  max(b[3] for b in boxes) + 5, 36, page.rect.width - 42))
        if not regions:
            raise ValueError(f'Required source {key} is empty')
        sources[key] = regions
    return sources


def extract_questions(doc, component, qp_start=0, qp_stop=None, insert_pages=None):
    qp_stop = len(doc) if qp_stop is None else qp_stop
    option_keys = {key for group in GROUPS[component] for key in group}
    expected = option_keys | ({'2'} if component.startswith('3') else set())
    result = {}
    for i in range(qp_start + 1, qp_stop):
        page = doc[i]
        ls = body(page)
        current = None
        for j, l in enumerate(ls):
            match = REF.match(l.text)
            if match and l.box[0] < page.rect.width * .18:
                number, suffix, _ = match.groups()
                if number:
                    current = number
                elif suffix == 'b' and not current and i == qp_start + 2 and component in ('01', '02'):
                    current = '1'
                elif not current and i == qp_start + 1 and component.startswith('3'):
                    current = '1'
                key = (current or '') + suffix
            elif component.startswith('3') and re.match(r'^2\s+Analy[sz]e\b', l.text):
                key = '2'
            else:
                continue
            if key not in expected:
                continue
            if key in result:
                raise ValueError(f'Duplicate question {key} in PDF page {i + 1}')
            candidates = []
            for line in ls[j + 1:]:
                if STOP_QUESTION.fullmatch(line.text) or line.text.startswith('Look at Source') or REF.match(line.text):
                    break
                candidates.append(line)
            top = l.box[1]
            prefix = ls[j - 1].text if j else ''
            if prefix.lower().startswith('look at source'):
                top = ls[j - 1].box[1]
            # Paper 3 Section C requires links across the chosen option. Retain the
            # printed connection rubric alongside every C prompt, without the choices.
            shared = []
            if component.startswith('3') and key.startswith('3'):
                for index, line in enumerate(ls[:j]):
                    if re.match(r'^In your answers? you should make connections', line.text):
                        shared = ls[index:index + 2]
                        break
            boxes = [l.box] + [line.box for line in candidates]
            x0 = min(b[0] for b in boxes)
            x1 = max(b[2] for b in boxes)
            y1 = max(b[3] for b in boxes)
            regions = []
            if shared:
                regions.append(region(page, shared[0].box[1] - 4, shared[-1].box[3] + 4,
                                      max(30, min(s.box[0] for s in shared) - 4),
                                      min(page.rect.width - 30, max(s.box[2] for s in shared) + 6)))
            regions.append(region(page, top - 4, min(page.rect.height - 37, y1 + 4), max(30, x0 - 6),
                                  min(page.rect.width - 31, x1 + 7)))
            prompt = [l.text]
            for line in candidates:
                if RUBRIC_END.match(line.text):
                    break
                prompt.append(line.text)
            text = ' '.join(prompt)
            # Inline-source questions start with the byline; use the actual
            # command stem for search and the reviewed specification cues.
            command = re.search(r'Using (?:the |Source [12]\w*|Source 1\([ab]\)).*?evaluate\b', text, re.I)
            if key in ('1a', '1b') and component in ('01', '02'):
                if command:
                    text = text[command.start():]
                else:
                    stem = next((line.text for line in candidates if re.search(r'evaluate the view', line.text, re.I)), '')
                    if stem:
                        text = stem
            result[key] = {'regions': regions, 'text': text, 'rubric': [line.text for line in candidates]}
    if set(result) != expected:
        raise ValueError(f'Question inventory mismatch: missing {sorted(expected - set(result))}')
    if insert_pages:
        for key, regions in extract_insert(doc, *insert_pages).items():
            result[key]['source_regions'] = regions
    if component in ('01', '02'):
        for key in ('1a', '1b'):
            row = result[key]
            if not row.get('source_regions') and len(row['rubric']) < 8:
                raise ValueError(f'Missing inline source for {key}')
            if any(re.search(r'cannot be reproduced|removed for copyright', line, re.I) for line in row['rubric']):
                raise ValueError(f'Publisher omitted essential stimulus for {key}')
    return result


def marks_for(component, question_key):
    if component.startswith('3'):
        return 30 if question_key.startswith('3') else 12
    return 30 if question_key[0] in '12' else 24
