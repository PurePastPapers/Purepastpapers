"""Match published OCR examiner-report headings to active question scopes."""
import json
import re
from collections import defaultdict
from hashlib import sha256

import fitz

from tools.reports.computing import page_lines

HEADING = re.compile(r'^Questions?\s+\(?\d+\)?\b|^Questions?\s+\(\d+\)', re.I)
PART = re.compile(r'\(([a-z0-9]+)\)')
OVERVIEW = re.compile(r'^(?:Paper\s+(?:H\d+[/])?\d+\s+series|Section(?:\s+[AB])?)\s+overview$', re.I)
ENTRY = re.compile(r'(.+?)\s*\.{5,}\s*(\d+)$')


def scope_signature(report):
    payload = [report['source_sha256'], report['general']['pages'],
               [[s['heading'], s['targets'], s['pages']] for s in report['sections']]]
    return sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def targets_for(heading, scopes):
    heading = re.sub(r'^Questions?\s*', '', heading, flags=re.I)
    heading = re.sub(r'^\((\d+)\)', r'\1', heading).replace('*', '')
    # OCR sometimes encloses an entire roman-numeral range in one pair of parentheses.
    roman = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
    def expand(match):
        if match[2] not in roman or match[3] not in roman:
            return match.group()
        first, last = roman.index(match[2]), roman.index(match[3])
        return ' and '.join(match[1] + '(' + n + ')' for n in roman[first:last+1])
    heading = re.sub(r'(\([a-z]\))\s*\(([ivx]+)\s*[–-]\s*([ivx]+)\)', expand, heading)
    targets, number, parts = [], '', []
    for piece in re.split(r'\s*(?:,|\band\b|\bto\b|[––])\s*', heading):
        if match := re.match(r'^(\d+)\s*', piece):
            number = match[1]
            parts = []
            piece = piece[match.end():]
        if not number or number not in scopes:
            continue
        sub = PART.findall(piece)
        suffix = re.fullmatch(r'\s*(?:\([a-z0-9]+\)\s*)+(\d)\s*', piece)
        if suffix:
            sub.append(suffix[1])
        if len(sub) == 1 and len(parts) >= 2 and re.fullmatch(r'i|ii|iii|iv|v|vi|vii|viii|ix|x', sub[0]):
            sub.insert(0, parts[0])
        tag = ''.join(f'({p})' for p in sub)
        if tag and not any(s == tag or s.startswith(tag + '(') or tag.startswith(s + '(') for s in scopes[number] if s):
            suffixes = {s for s in scopes[number] if s.endswith(tag)}
            if len(suffixes) != 1:
                continue
            tag = suffixes.pop()
        if tag not in scopes[number]:
            ancestors = [s for s in scopes[number] if s and tag.startswith(s + '(')]
            if ancestors:
                tag = max(ancestors, key=len)
        targets.append({'q': number, 'part': tag})
        parts = sub
    return targets


def combined_2017(path, source, paper, scopes, checked):
    with fitz.open(path) as pdf:
        cover = ' '.join(pdf[0].get_text().split())
        if not all(x in cover for x in (paper['spec_code'], paper['subject'], 'June 2017')):
            raise ValueError(f'{path.name}: unexpected OCR Report to Centres identity')
        component = paper['spec_code'] + '/' + paper['paper_code']
        lines = [(p.number + 1, line) for p in pdf for line in page_lines(p)]
        boundaries = [(p,line) for p,line in lines if p > 4 and line.y < 100 and
                      re.match(rf'{paper["spec_code"]}/0[1-3]\b', line.text)]
        start = next((p for p,line in boundaries if line.text.startswith(component)), None)
        if start is None:
            raise ValueError(f'{path.name}: missing report component {component}')
        stop = next((p for p,_ in boundaries if p > start), len(pdf) + 1)
        markers = []
        for p, line in lines:
            if not start <= p < stop or not 55 < line.x < 97:
                continue
            heading = ' '.join(line.text.split())
            if re.fullmatch(r'Question \d{1,2}', heading, re.I):
                targets = targets_for(heading, scopes)
            elif m := re.match(r'^(\d{1,2})\s*(?:[-–]|to)\s*(\d{1,2})(?:$|\s)', heading):
                numbers = [str(n) for n in range(int(m[1]), int(m[2]) + 1) if str(n) in scopes]
                targets = [{'section': 'A', 'questions': numbers}] if numbers else []
                heading = f'Questions {m[1]}–{m[2]}'
            elif m := re.fullmatch(r'(\d{1,2})([a-z])(i{1,3}|iv|v|vi{1,3}|ix|x)?', heading):
                heading = f'Question {m[1]} ({m[2]})' + (f'({m[3]})' if m[3] else '')
                targets = targets_for(heading, scopes)
            elif m := re.match(r'^Q?(\d{1,2})((?:\([a-z]+\)){1,2}(?:\d)?)(?:$|\s)', heading):
                heading = f'Question {m[1]} {m[2]}'
                targets = targets_for(heading, scopes)
            else:
                continue
            if targets:
                markers.append((p, heading, targets))
        sections = []
        for i, (n, heading, targets) in enumerate(markers):
            next_page = markers[i+1][0] if i+1 < len(markers) else stop-1
            # A page boundary is verified by the next printed heading or the start of the next component.
            pages = list(range(n, max(n, next_page)+1))
            sections.append({'heading': heading, 'targets': targets, 'pages': pages, 'paras': []})
        return {'format': 'examiner-report-text-v1', 'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'],
                'coverage_status': 'page_only' if sections else 'document_only', 'source_url': source['url'],
                'source_pages': len(pdf), 'source_sha256': source['sha256'], 'extracted_on': checked,
                'source_host': source.get('source_host', 'publisher'), 'review_status': 'needs_review', 'general': {'pages': [start], 'paras': []}, 'sections': sections}


def report_data(path, source, paper, questions, checked, multiple_choice, reviewed_pages=None):
    checksum = sha256(path.read_bytes()).hexdigest()
    if checksum != source['sha256']:
        raise ValueError(f"{paper['paper_id']}: examiner report checksum differs from inventory")
    scopes = defaultdict(set)
    for q in questions:
        scopes[q['question_number']].add(q.get('part_label', ''))
    if source.get('combined_report'):
        return combined_2017(path, source, paper, scopes, checked), []
    headings, toc, body, rejected = [], set(), {}, []
    with fitz.open(path) as pdf:
        cover = ' '.join(pdf[0].get_text().split())
        season = 'Summer|June' if paper['series'] == 'June' else 'Autumn|November|October'
        component = paper['spec_code'] + '/' + paper['paper_code']
        if (component not in cover or paper['subject'].lower() not in cover.lower()
                or not re.search(rf'(?:{season})\s+{paper["year"]}', cover, re.I)):
            raise ValueError(f'{path.name}: report cover does not match the paper')
        series_heading = None
        for page in pdf:
            n = page.number+1
            if n == 1:
                continue
            lines = page_lines(page)
            is_toc = any(ENTRY.fullmatch(' '.join(line.text.split())) for line in lines)
            for line in lines:
                text = ' '.join(line.text.split())
                if is_toc:
                    if (m := ENTRY.fullmatch(text)) and (HEADING.match(m[1]) or OVERVIEW.fullmatch(m[1])):
                        toc.add((int(m[2]), m[1]))
                    continue
                if line.x < 100 and (line.size >= 12.4 or (n, text) in toc):
                    if text == 'Supporting you' or text == 'Need to get in touch?':
                        break
                    if HEADING.match(text) or OVERVIEW.fullmatch(text):
                        headings.append((n, line.y, text))
                        if re.match(r'Paper\s+(?:H\d+[/])?\d+', text):
                            series_heading = n
            else:
                if not is_toc:
                    body[n] = lines
                continue
            break
        sections = []
        for i, (n, y, title) in enumerate(headings):
            after = next((h for h in headings[i+1:]), (max(body, default=n)+1, 0, ''))
            pages = [n]
            for page in range(n+1, after[0]+1):
                if any(line.y < (after[1]-3 if page == after[0] else 725) and line.y > 56
                       for line in body.get(page, [])):
                    pages.append(page)
            if HEADING.match(title):
                targets = targets_for(title, scopes)
                if not targets:
                    rejected.append({'heading': title, 'page': n})
                    continue
            elif match := re.fullmatch(r'Section ([AB]) overview', title, re.I):
                numbers = sorted((q for q in scopes if (int(q) <= multiple_choice) == (match[1].upper() == 'A')), key=int)
                targets = [{'section': match[1].upper(), 'questions': numbers}] if numbers else []
            else:
                continue
            if targets:
                sections.append({'heading': title, 'targets': targets, 'pages': pages, 'paras': []})
        if reviewed_pages:
            series_heading = reviewed_pages['overview']
            by_label = defaultdict(list)
            for page, labels in reviewed_pages['questions'].items():
                page = int(page)
                if not 1 <= page <= len(pdf):
                    raise ValueError(f'{component}: report reference to missing page {page}')
                for label in labels:
                    by_label[label].append(page)
            for label, pages in by_label.items():
                title = f'Question {label}'
                targets = targets_for(title, scopes)
                if not targets:
                    raise ValueError(f'{component}: unknown reviewed report question {label}')
                sections.append({'heading': title, 'targets': targets, 'pages': pages, 'paras': []})
        return {'format': 'examiner-report-text-v1', 'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'],
                'coverage_status': 'page_only' if sections else 'document_only', 'source_url': source['url'],
                'source_pages': len(pdf), 'source_sha256': checksum, 'extracted_on': checked,
                'source_host': source.get('source_host', 'publisher'), 'review_status': 'needs_review', 'general': {'pages': [series_heading] if series_heading else [], 'paras': []},
                'sections': sections}, rejected
