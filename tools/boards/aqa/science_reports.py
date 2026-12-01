"""Find page links under explicit printed labels in an AQA science examiner report."""
from collections import defaultdict
import re

import fitz

from .science_layout import canonical_label, lines

HEADING = re.compile(r'^Questions?\s+(\d{1,2}(?:\.\d{1,2})?)(?:\s*[–—:.-]\s*)?(?:\s+Calculation)?$', re.I)
PART = re.compile(r'^\s*(?:Q(?:uestion)?\s*)?(\d{1,2}\.\d{1,2})(?:\s|[:–—-]|$)', re.I)
PART_OF = re.compile(r'^\s*Part\s+(\d{1,2})(?:\s*[–—:.-]|\s|$)', re.I)
OPENING = re.compile(r'^(?:In|For|On|Answers? to|Responses? to)\s+(?:Question\s*)?(\d{1,2}\.\d{1,2})(?:\s|[,:–—-]|$)', re.I)
GENERAL = re.compile(r'^(?:General(?: comments)?|Overview|Introduction)$', re.I)
END = re.compile(r'^Mark ranges and award of grades|^Grade boundaries', re.I)
SECTION_B = re.compile(r'^Section B(?:\s*[:–—-]\s*Multiple.choice(?: questions)?)?$'
                       r'|^Multiple.choice questions?\s+\d{1,2}\s*[-–—]\s*\d{1,2}$', re.I)
SECTION_B_LABEL = re.compile(r'\bB(\d{1,2})\b')


def report_sections(path, report_source, paper, units, page_review=None):
    known = {u['label'] for u in units}
    parents = {label.partition('.')[0] for label in known}
    objective = {u['label'] for u in units if '.' not in u['label'] and u['multiple_choice']}
    pages = defaultdict(set)
    current_parent = None
    in_section_b = False
    with fitz.open(path) as doc:
        first_pages = ' '.join(page.get_text() for page in list(doc)[:3])
        season = 'June|Summer' if paper['series'] == 'June' else 'November|Autumn'
        if (not re.search(r'Report on the exam', first_pages, re.I)
                or not re.search(re.escape(paper['official_paper_code'])+r'(?![\w])', first_pages, re.I)
                or not re.search(rf'(?:{season})\s+{paper["year"]}', first_pages,re.I)):
            raise ValueError('Examiner report cover or running header does not match the component and series')
        for page in list(doc)[1:]:
            for row in sorted(lines(page), key=lambda r:(r.box.y0,r.box.x0)):
                if not (35 < row.box.x0 < 97 and 53 < row.box.y0 < page.rect.height-46):
                    continue
                if END.search(row.text):
                    current_parent = None
                    break
                if GENERAL.fullmatch(row.text):
                    current_parent = None
                    pages['general'].add(page.number+1)
                    continue
                if SECTION_B.fullmatch(row.text):
                    pages['section-b'].add(page.number+1)
                    in_section_b = True
                    continue
                if in_section_b:
                    for text in SECTION_B_LABEL.findall(row.text):
                        label = canonical_label(text)
                        if label in objective:
                            pages[label].add(page.number+1)
                    continue
                match = HEADING.fullmatch(row.text) or PART.match(row.text) or OPENING.match(row.text)
                if match:
                    label = canonical_label(match[1])
                    if label in known or label in parents:
                        pages[label].add(page.number+1)
                        current_parent = label.partition('.')[0]
                elif current_parent and (match := PART_OF.match(row.text)):
                    label = f'{current_parent}.{int(match[1])}'
                    if label in known:
                        pages[label].add(page.number+1)
        if page_review:
            if page_review['sha256'] != report_source['sha256']:
                raise ValueError('Examiner report page review belongs to a different PDF revision')
            for label, locations in page_review['parts'].items():
                if label not in known or not locations or any(
                        type(number) is not int or not 1 <= number <= len(doc) for number in locations):
                    raise ValueError(f'Examiner report page review has an invalid scope for {label}')
                pages[label].update(locations)
        sections = []
        for label, locations in pages.items():
            if label == 'general':
                continue
            if label == 'section-b':
                if objective:
                    target = {'section':'B','questions':[str(int(q)) for q in sorted(objective)]}
                    sections.append({'id':label, 'heading':'Section B', 'targets':[target],
                                     'pages':sorted(locations), 'paras':[]})
                continue
            parent, _, part = label.partition('.')
            target = {'q': str(int(parent)), **({'part': label} if part else {})}
            sections.append({'id': f'q-{label}', 'heading': f'Question {label}', 'targets': [target],
                             'pages': sorted(locations), 'paras': []})
        return {'format': 'examiner-report-text-v1', 'extractor_version': 'aqa-science-page-links-v1',
                'paper_id': paper['paper_id'], 'subject_id': paper['subject_id'],
                'source_url': report_source['url'], 'source_sha256': report_source['sha256'],
                **({'source_host': report_source['source_host']} if report_source.get('source_host') else {}),
                'source_pages': len(doc), 'review_status': 'unreviewed',
                'coverage_status': 'page_only' if sections else 'pdf_only',
                'general': {'pages': sorted(pages['general']), 'paras': []}, 'sections': sections}
