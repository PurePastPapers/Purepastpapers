#!/usr/bin/env python3
"""Extract review candidates from AQA 7262/W public question papers.

This is deliberately a review queue, not a pack publisher. It preserves source
coordinates and fails closed on numbering/tariff anomalies. Section B depends on a
separate insert and is not independently usable until context has been reviewed.
Usage: python tools/drama/aqa_extract.py SOURCE.pdf OUTPUT.json
"""
import hashlib, json, re, sys
from pathlib import Path
import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'politics'))
from extract import lines_of

START = re.compile(r'^(\d)\s+(\d)(?:\s*\.\s*(\d))?\s+\S')
TARIFF = re.compile(r'\[(\d+) marks?\]')

def extract(path):
    out=[]; errors=[]; active=None; previous=None
    with pdfplumber.open(path) as pdf:
        for page_no,page in enumerate(pdf.pages[1:], 2):
            for row in lines_of(page):
                t=row['text'].strip()
                m=START.match(t) if row['x0'] < 80 else None
                if m:
                    number=int(m[1]+m[2]); part=m[3]
                    if active:
                        errors.append(f"Unclosed {active['reference']} before page {page_no}: {t}")
                    active={'reference':str(number)+(('.'+part) if part else ''), 'page':page_no,
                            'top':round(row['top'],2),'text':[t]}
                elif active:
                    active['text'].append(t)
                tariff=TARIFF.search(t)
                if active and tariff:
                    active['marks']=int(tariff[1]); active['bottom']=round(row['bottom'],2)
                    if active['page'] != page_no:
                        errors.append(f"Cross-page question {active['reference']}")
                    active['bbox']=[20, max(0,active['top']-14), round(page.width-20,2), min(round(page.height,2),active['bottom']+9)]
                    active['text']='\n'.join(active['text'])
                    out.append(active); active=None
        if active: errors.append(f"Unclosed final question {active['reference']}")
    refs=[q['reference'] for q in out]
    if len(refs)!=len(set(refs)): errors.append('Duplicate question references')
    for q in out:
        if q['marks'] not in (10,25): errors.append(f"Unexpected tariff {q['reference']}: {q['marks']}")
    return {'source_file':Path(path).name,'source_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            'status':'unreviewed_candidates_do_not_publish','questions':out,'errors':errors}

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    result=extract(sys.argv[1]); Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(f"{len(result['questions'])} candidates; {len(result['errors'])} errors")
    for error in result['errors']: print(error)
