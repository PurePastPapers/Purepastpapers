#!/usr/bin/env python3
"""AQA Mathematics examiner commentary with scoped official source crops."""
from collections import defaultdict
import re

from tools.boards.aqa.maths import pdf_lines, region, render

QHEADING = re.compile(r'^Questions?\s+([0-9]{1,2})(.*)$', re.I)
GROUPED = re.compile(r'^\s*(?:[-–—]|to|and|&|,)\s*(\d{1,2})(.*)$', re.I)
PARTS = re.compile(r'^(?:\s*\(\s*[a-z]{1,3}\s*\))+', re.I)
EXPLICIT_PART = re.compile(r'\bparts?\s*((?:\s*\(\s*[a-z]{1,3}\s*\))+)', re.I)
END = re.compile(r'^(?:Mark Ranges and Award of Grades|Grade Boundaries|Further copies of this)', re.I)
SECTION = re.compile(r'^Section\s+[AB]\b', re.I)


def normalize(part):
    return re.sub(r'\s+', '', part).lower()


def report_heading(text, known):
    match = QHEADING.match(text)
    if not match:
        return None
    number, rest = str(int(match.group(1))), match.group(2).strip()
    if number not in known:
        return None
    if not rest or rest == ':':
        return [{'q': number, 'part': ''}]
    if sub := PARTS.match(rest):
        part = normalize(sub.group(0))
        if part in known[number] and re.fullmatch(r'[\s:.–—-]*', rest[sub.end():]):
            return [{'q': number, 'part': part}]
    if grouped := GROUPED.match(rest):
        last = str(int(grouped.group(1)))
        delimiter = rest[:grouped.start(1)].strip().lower()
        if grouped.group(2).strip():
            return None
        numbers = ([str(i) for i in range(int(number), int(last)+1)]
                   if delimiter in ('-', '–', '—', 'to') else [number, last])
        if all(n in known for n in numbers):
            return [{'q': n, 'part': ''} for n in numbers]
    return None


def start_part(text, known):
    """Accept a genuinely named opening reference; later mentions are cross-references."""
    prefix = re.split(r'[.;!?]', text, maxsplit=1)[0][:125]
    first = EXPLICIT_PART.search(prefix)
    if not first:
        return ''
    part = normalize(first.group(1))
    before = prefix[:first.start()].strip().lower()
    # Introductory part references can follow a short result phrase. A named
    # previous part in an already scoped passage is handled by continuation.
    if before and (len(before) > 83 or re.search(r'\b(?:then|using|in contrast to|than|from)\b', before)):
        return ''
    if part in known or any(item.startswith(part) for item in known):
        return part
    return ''


def extract_report(doc, paper, source, units, overrides=None):
    known = defaultdict(set)
    for unit in units:
        known[unit.number].add(unit.part)
    overrides = overrides or {}
    groups, general, active, count = [], [], [], defaultdict(int)
    target = []
    in_general = False
    for page in list(doc)[1:]:
        body = [line for line in pdf_lines(page) if 54 < line.box[1] < page.rect.height-60
                and 30 < line.box[0] < page.rect.width-25]
        starts = []
        prior = None
        for line in body:
            x, y, x1, y1 = line.box
            if x > 110 or not re.search(r'[A-Za-z]{2,}', line.text):
                continue
            is_heading = line.bold or line.font.endswith('-Medium')
            header = report_heading(line.text, known) if is_heading else None
            if END.match(line.text):
                starts.append((line, 'end', []))
                break
            is_general = is_heading and re.fullmatch(r'General(?: comments)?|Overall(?: comments)?', line.text, re.I)
            is_section = is_heading and SECTION.match(line.text)
            if header or is_general or is_section or not prior or y - prior.box[3] > 9:
                kind = 'question' if header else 'general' if is_general else 'section' if is_section else 'paragraph'
                starts.append((line, kind, header))
            prior = line
        for i, (start, kind, header) in enumerate(starts):
            if kind == 'end':
                break
            # Superscripts and radicals can precede the left-column text on
            # the same printed line. Allocate them to the following paragraph.
            top = start.box[1] - 4
            stop = starts[i+1][0].box[1] if i+1 < len(starts) else page.rect.height-60
            contents = [line for line in body if top <= line.box[1] < stop - 4]
            if kind in ('question', 'general', 'section'):
                target = header or []
                active = []   # No part is carried across a new printed heading.
                in_general = kind == 'general'
                contents = [line for line in contents if line != start]
            if not contents:
                continue
            if not target and not in_general:
                continue
            text = ' '.join(line.text for line in contents)
            q = target[0]['q'] if len(target) == 1 else ''
            current = target
            if q and not target[0]['part']:
                count[q] += 1
                explicit = start_part(text, known[q]) if len(known[q]) > 1 else ''
                chosen = overrides.get(f'{q}:{count[q]}', explicit)
                if paper['paper_id'] == 'AQA_7357_2023_JUNE_01':
                    if q == '11' and (start.text.startswith('This was the first time the limit') or
                                      start.text.startswith('students who did not score the mark')):
                        chosen = ['(c)(i)', '(c)(ii)']
                    if q == '16' and start.text.startswith('A routine for finding partial fractions'):
                        chosen = '(a)'
                if chosen == '_':
                    active = []
                elif chosen:
                    active = [{'q': q, 'part': part} for part in ([chosen] if isinstance(chosen, str) else chosen)]
                current = active or target
            boundary = (min(line.box[0] for line in contents)-4,
                        min(line.box[1] for line in contents)-3,
                        min(page.rect.width-25, max(line.box[2] for line in contents)+4),
                        min(stop-3.6, max(line.box[3] for line in contents)+3))
            record = {'page': page.number+1, 'text': text, 'region': region(page, boundary)}
            if not current:
                general.append(record)
            elif groups and groups[-1][0] == current:
                groups[-1][1].append(record)
            else:
                groups.append((current, [record]))

    images = {}

    def serialize(items, name):
        paras, pages = [], set()
        for number, item in enumerate(items, 1):
            key = f'{paper["paper_id"]}_{name}_{number}.webp'
            entry = {'k': 'p', 't': item['text']}
            try:
                raw, (w, h) = render(doc, [item['region']], zoom=1.35)
            except ValueError as error:
                if not str(error).startswith('Inkless crop'):
                    raise
                # A raised vector symbol may have a text object outside its
                # visible ink bounds. Keep the printed-text transcript and source link.
            else:
                images[key] = raw
                entry['img'] = [{'src': f'aqamaths/img/{key}', 'w': w, 'h': h}]
            paras.append(entry)
            pages.add(item['page'])
        return {'pages': sorted(pages), 'paras': paras, 'source_regions': [item['region'] for item in items]}

    sections = []
    for i, (targets, items) in enumerate(groups, 1):
        displays = [t['q']+t['part'] for t in targets]
        sections.append({'id': f's{i}', 'heading': 'Question' + ('s ' if len({t['q'] for t in targets}) > 1 else ' ') +
                         ', '.join(displays), 'targets': targets, **serialize(items, f's{i}')})
    report = {'format': 'examiner-report-text-v1', 'extractor_version': 1,
              'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'],
              'source_url': source['url'], 'source_sha256': source['sha256'],
              'source_pages': len(doc), 'review_status': 'unreviewed',
              'coverage_status': 'scoped' if sections else 'general_only' if general else 'pdf_only',
              'note': 'Source crops preserve printed notation and diagrams.',
              'general': serialize(general, 'g'), 'sections': sections}
    return report, images

