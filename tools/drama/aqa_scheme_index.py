#!/usr/bin/env python3
"""Build unreviewed question-specific AQA scheme boundary candidates.

Usage: python tools/drama/aqa_scheme_index.py SCHEME.pdf CANDIDATES.json OUTPUT.json
Boundaries require manual visual review. Common section level descriptors are not
included in this index. Never publish a candidate as an accepted scheme directly.
"""
import hashlib,json,re,sys
from pathlib import Path
import pdfplumber
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'politics'))
from extract import lines_of

def build(pdfpath, qpath):
    questions=json.loads(Path(qpath).read_text())['questions']
    matches={q['reference']:[] for q in questions}
    with pdfplumber.open(pdfpath) as pdf:
        for page_no,page in enumerate(pdf.pages,1):
            for row in lines_of(page):
                if row['x0']>105 or row['top']>780: continue
                t=row['text']
                for q in questions:
                    num,*part=q['reference'].split('.')
                    prefix=re.escape(num.zfill(2))+(r'\s*\.\s*'+part[0] if part else '')
                    if re.match('^'+prefix+r'(?:\s|$)',t):
                        matches[q['reference']].append({'page':page_no,'top':round(row['top'],2),'line':t})
    errors=[f"{ref}: {len(hits)} possible starts" for ref,hits in matches.items() if len(hits)!=1]
    return {'source_file':Path(pdfpath).name,'source_sha256':hashlib.sha256(Path(pdfpath).read_bytes()).hexdigest(),
            'status':'unreviewed_candidates_do_not_publish','starts':matches,'errors':errors}
if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit(__doc__)
    out=build(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(f"{len(out['starts'])} references; {len(out['errors'])} unresolved")
    for e in out['errors']:print(e)
