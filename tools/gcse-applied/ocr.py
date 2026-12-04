"""Locate and verify OCR J203 written units and their printed scheme table rows."""
from collections import defaultdict
import re

import fitz

from tools.boards.aqa.science_layout import merge_regions, source_region
from tools.boards.ocr.science_schemes import table_rows
from tools.ocrhum.layout import locate

THEMES = {
    'criminal psychology':'CRIM', 'development':'DEV', 'psychological problems':'PROB',
    'social influence':'SOC', 'memory':'MEM', 'sleep and dreaming':'SLEEP',
}
COMPACT = re.compile(r'\s+')
ANSWER_LINK = re.compile(
    r'\b(?:using|use|in|on|from|shown in|you (?:drew|made|calculated|plotted))\b.{0,38}'
    r'\b(?:your (?:answer|scatter diagram|graph|results?)|you (?:drew|made|plotted|calculated))\b', re.I)
CONTINUATION = re.compile(r'^\s*(?:\(?continued\)?|[★*])?\s*$', re.I)


def part_label(cells):
    fields = [COMPACT.sub('',cell or '').lower().strip('*#') for cell in cells]
    if not fields or not re.fullmatch(r'\d{1,2}(?:\([a-zivx]+\))*',fields[0]):
        return None
    label = fields[0]
    for field in fields[1:]:
        if not field:
            continue
        if re.fullmatch(r'\(?[a-zivx]{1,4}\)?',field):
            label += '('+field.strip('()')+')'
        else:
            return None
    return label


def marks_for(cell):
    text = ' '.join((cell or '').split())
    if re.fullmatch(r'\[?\d{1,2}\]?',text):
        return int(text.strip('[]'))
    # A numeric tariff can be followed by an AO split, or printed as a sum.
    if match := re.fullmatch(r'(\d{1,2})\s*(?:[\[(]?(\d{1,2}(?:\s*\+\s*\d{1,2})+)[\])]?)',text):
        total = int(match[1])
        return total if total==sum(map(int,re.findall(r'\d+',match[2]))) else None
    if match := re.fullmatch(r'\[(\d{1,2}(?:\s*\+\s*\d{1,2})+)\]\s*(\d{1,2})',text):
        total = int(match[2])
        return total if total==sum(map(int,re.findall(r'\d+',match[1]))) else None
    if match := re.fullmatch(r'(\d{1,2})\s*[x×]\s*(\d{1,2})',text,re.I):
        return int(match[1])*int(match[2])
    if match := re.fullmatch(r'(\d{1,2})\s*\((\d{1,2})\s*[x×]\s*(\d{1,2})\)',text,re.I):
        total = int(match[1])
        return total if total==int(match[2])*int(match[3]) else None
    if match := re.match(r'^(\d{1,2})(?=\s+AO[1-3]\b)',text,re.I):
        return int(match[1])
    allocation = r'(\d{1,2})\s*(?:[x×]\s*)?AO[1-3]\b'
    if match := re.fullmatch(rf'(\d{{1,2}})\s+((?:{allocation}\s*)+)',text,re.I):
        total = int(match[1])
        return total if total==sum(map(int,re.findall(allocation,match[2],re.I))) else None
    if re.fullmatch(rf'(?:{allocation}\s*){{2,}}',text,re.I):
        return sum(map(int,re.findall(allocation,text,re.I)))
    return None


def ruled_candidates(doc, cover, expected, aliases):
    candidates = defaultdict(list)
    previous, parent, previous_parts = None, None, []
    for page in list(doc)[cover:]:
        rows, previous = table_rows(page, previous)
        for row in rows:
            tokens = row['tokens']
            if not tokens:
                continue
            if tokens[0].isdigit():
                parent, parts = tokens[0], tokens[1:]
            elif parent:
                parts = tokens
                if len(parts)==1 and len(previous_parts)>1 and re.fullmatch(r'[ivx]+',parts[0]):
                    parts = previous_parts[:-1]+parts
            else:
                continue
            previous_parts = parts
            printed = part_label([parent,*parts])
            label = aliases.get(printed,printed)
            if label in expected:
                candidates[label].append((marks_for(row['marks']),row['region'],printed))
    return candidates


def marking_tables(path, source, units, *, aliases=None):
    expected = {u['label']:u['marks'] for u in units}
    found, headers, current, blockers, discrepancies = {}, {}, None, [], {}
    with fitz.open(path) as doc:
        for page in list(doc)[source['cover_page']:]:
            for table in page.find_tables().tables:
                if table.col_count not in (4,5,6,7) or table.bbox[2]-table.bbox[0] < page.rect.width * .70:
                    continue
                for row, texts in zip(table.rows, table.extract()):
                    cells = texts[:-3]
                    label = part_label(cells)
                    marks = marks_for(texts[-2])
                    content = ' '.join(text or '' for text in texts[-3:])
                    q_label = (texts[0] or '').strip().lower()
                    key = round(table.bbox[0])
                    region = source_region(doc,page.number,fitz.Rect(row.bbox))
                    if q_label in ('question','qu','q') and 'mark' in content.lower():
                        headers[key] = region
                        continue
                    if label not in expected:
                        # A continuing row leaves the question cells blank on the next page.
                        if current and content.strip() and not any(cell and not CONTINUATION.fullmatch(cell) for cell in cells):
                            found[current]['regions'].append(region)
                        continue
                    if marks is not None and marks != expected[label]:
                        discrepancies[label] = {'scheme_marks':marks,'scheme_page':page.number+1}
                        blockers.append(f'{label}: scheme cap {marks} differs from printed {expected[label]}')
                        continue
                    if label not in found:
                        current = label
                        found[label] = {'regions':([headers[key]] if key in headers else [])+[region],
                                        'marks':marks,'basis':'printed_table_cells','cap_page':page.number+1,
                                        'scheme_label':label}
                    elif label == current and marks in (None,found[label]['marks']):
                        found[label]['regions'].append(region)
                    else:
                        blockers.append(f'{label}: repeated scheme row outside its continuation')
        # Decorative ruling can split a logical column into many PDF cells. Use
        # the board table's printed header and full-width row dividers in that case.
        ruled = ruled_candidates(doc,source['cover_page'],expected,aliases or {})
        for label, printed in expected.items():
            if found.get(label,{}).get('marks')==printed:
                continue
            candidates = [(marks,area,source_label) for marks,area,source_label in ruled[label] if marks is not None]
            if len(candidates)==1 and candidates[0][0]==printed:
                _, area, source_label = candidates[0]
                found[label] = {'regions':[area],'marks':printed,'basis':'printed_ruled_mark_column',
                                'cap_page':area['page'],'scheme_label':source_label}
                blockers = [issue for issue in blockers if not issue.startswith(f'{label}:')]
                discrepancies.pop(label,None)
            elif label not in found:
                if not any(issue.startswith(f'{label}:') for issue in blockers):
                    blockers.append(f'{label}: scheme row or explicit tariff not located')
            else:
                blockers.append(f'{label}: scheme cap not verified')
        return found, blockers, discrepancies


def questions(path, row):
    raw = locate(path,row)
    results, theme, research = [], None, []
    for unit in raw['units']:
        label = unit['label']
        parent = unit['question']
        context = [r for k in unit['stems'] for r in raw['stems'][k]['regions']]
        gap = raw['gaps'].get(label) or (raw['gaps'].get(parent) if not results or results[-1]['parent']!=parent else None)
        if gap:
            text = gap['text'].strip()
            if text.lower() in THEMES:
                theme = THEMES[text.lower()]
            elif re.search(r'^Section D\b.*Research Methods',text,re.I):
                theme, research = 'RM',gap['regions']
            elif results and re.match(r'^(?:Open Closed|Positive Negative|Type of Crime Example|TYPE OF CRIME EXAMPLE|'
                                      r'identify imitate internalise|Concept Definition|situational factor example)',text):
                results[-1]['regions'] = merge_regions(results[-1]['regions']+gap['regions'])
            elif text!='SPECIMEN':
                context += gap['regions']
        context += research if theme=='RM' else []
        refs = []
        if results and ANSWER_LINK.search(unit['text']):
            explicit = re.search(r'\b(?:question|part)\s*(\d{1,2}(?:\s*\([a-zivx]+\))*)',unit['text'],re.I)
            ref = COMPACT.sub('',explicit[1]).lower() if explicit else results[-1]['label']
            if ref in {r['label'] for r in results}:
                refs.append(ref)
        removed = bool(re.search(r'not reproduced|cannot be reproduced|has been removed|redacted due to copyright',unit['text'],re.I))
        results.append({**unit,'parent':parent,'page':unit['regions'][0]['page'],'context_regions':merge_regions(context),
                        'case_regions':{},'dependencies':refs,'removed':removed,'topic':theme})
    return results,raw['unresolved']
