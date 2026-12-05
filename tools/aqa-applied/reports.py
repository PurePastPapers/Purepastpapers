"""Map official report headings to verified PDF pages, with no report excerpts."""
from collections import defaultdict
import re

import fitz

HEADING = re.compile(r'^Questions?\s+(.+)$', re.I)
AQA_LABEL = re.compile(r'\d{1,2}(?:\.\d{1,2})?')
OCR_LABEL = re.compile(r'\d{1,2}(?:\s*\([a-zivx]+\))*', re.I)
RANGE = re.compile(r'\s*(?:,|and|&|/|–|−|-|to)\s*',re.I)


def aqa_label(text):
    major, _, part = text.partition('.')
    return f'{int(major):02}' + (f'.{int(part)}' if part else '')


def aqa_labels(heading, unit_labels):
    pieces = RANGE.split(heading.strip().rstrip(':'))
    if not pieces or not all(AQA_LABEL.fullmatch(s) for s in pieces):
        return []
    labels = [aqa_label(s) for s in pieces]
    if len(labels) == 2 and re.search(r'\bto\b|[-–−]', heading) and all(s in unit_labels for s in labels):
        start, end = (unit_labels.index(s) for s in labels)
        if 0 <= end-start < 20:
            return unit_labels[start:end+1]
    return labels


def ocr_labels(heading):
    raw = re.sub(r'\.{2,}\s*\d+\s*$', '', heading).strip().rstrip(':')
    pieces = RANGE.split(raw)
    labels = []
    for piece in pieces:
        text = re.sub(r'\s+', '',piece).lower().strip('*')
        if OCR_LABEL.fullmatch(text):
            labels.append(text)
            continue
        shorthand = re.fullmatch(r'\(([a-zivx]+)\)',text)
        if not shorthand or not labels:
            return []
        previous = labels[-1]
        parts = re.findall(r'\(([a-zivx]+)\)',previous,re.I)
        parent = re.match(r'\d{1,2}',previous)[0]
        if parts and len(parts)>1 and re.fullmatch(r'[ivx]+',shorthand[1]):
            parent += f'({parts[0]})'
        labels.append(parent+text)
    return labels


def report_data(path, paper, doc, units):
    labels = [u['label'] for u in units]
    ocr = paper['paper_id'].startswith('OCR_')
    known = set(labels)
    parents = {u['parent'] for u in units}
    sections = {}
    with fitz.open(path) as pdf:
        for page in list(pdf)[doc['cover_page']:]:
            if ocr and re.search(r'^Contents\s*$', page.get_text(), re.M):
                continue
            for block in page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
                for line in block['lines']:
                    text = ' '.join(''.join(span['text'] for span in line['spans']).split())
                    if not (35 < line['bbox'][0] < 100 and 45 < line['bbox'][1] < page.rect.height-45):
                        continue
                    match = HEADING.fullmatch(text)
                    if not match or re.search(r'\.{2,}',match[1]):
                        continue
                    refs = ocr_labels(match[1]) if ocr else aqa_labels(match[1],labels)
                    refs = [label for label in refs if label in known or label in parents]
                    if refs:
                        key = tuple(refs)
                        sections.setdefault(key,set()).add(page.number+1)
        output = []
        for refs, pages in sorted(sections.items(),key=lambda record: (min(record[1]), record[0])):
            targets = []
            for label in refs:
                if ocr:
                    parent = re.match(r'\d+',label)[0]
                else:
                    parent = label.partition('.')[0]
                target = {'q':str(int(parent))}
                if label != parent:
                    target['part'] = label
                targets.append(target)
            output.append({'id':'q-'+'-'.join(re.sub(r'[^a-z0-9]+','_',q).rstrip('_') for q in refs),
                           'heading':('Question ' if len(refs)==1 else 'Questions ')+', '.join(refs),
                           'targets':targets,'pages':sorted(pages),'paras':[]})
        return {'format':'examiner-report-text-v1','extractor_version':'gcse-applied-heading-links-v1',
                'paper_id':paper['paper_id'],'subject_id':paper['subject_id'],'source_url':doc['url'],
                'source_sha256':doc['sha256'],'source_pages':len(pdf),'review_status':'source_heading_verified',
                'coverage_status':'page_only' if output else 'pdf_only',
                'general':{'pages':[],'paras':[]},'sections':output}
