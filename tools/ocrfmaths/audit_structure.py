"""Produce a reproducible, provisional structural audit of all H645 sources.

Usage: python tools/ocrfmaths/audit_structure.py /path/to/downloads
A successful match checks anchors and tariffs, not mathematical fidelity, context,
rights, scheme completeness inside the band, or fitness for release.
"""
import hashlib
import json
import sys
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.boards.ocr.fmaths import extract_questions, scheme_tables

source=Path(sys.argv[1])
inventory=json.loads((ROOT/'data/imports/ocrfmaths/inventory.json').read_text())
results=[]
for paper in inventory['papers']:
    docs=paper['documents']; pid=paper['paper_id']
    row={'paper_id':pid,'expected_marks':paper['max_marks'],'status':'unreviewed', 'sources':{}}
    results.append(row)
    required=('question_paper','mark_scheme','answer_booklet')
    missing=[k for k in required if k not in docs or docs[k].get('availability') not in ('verified_public_pdf', 'verified_archive_identity')]
    if missing:
        row.update(status='missing_source',missing_sources=missing); continue
    try:
      for kind in required:
        path=source/docs[kind]['file_name']; sha=hashlib.sha256(path.read_bytes()).hexdigest()
        if sha != docs[kind]['sha256']: raise ValueError(f'{kind} source hash mismatch')
        row['sources'][kind]={'sha256':sha,'url':docs[kind]['url']}
      with fitz.open(source/docs['question_paper']['file_name']) as q,fitz.open(source/docs['mark_scheme']['file_name']) as m:
        start,end=0,len(m)
        if paper['is_sample']:
          start=next((i for i,p in enumerate(m) if 'SAMPLE MARK SCHEME' in p.get_text().upper()[:800]),None)
          if start is None: raise ValueError('No sample mark scheme boundary identified')
          end=next((i for i,p in enumerate(m) if i>start and 'Printed Answer Booklet' in p.get_text()[:450] and 'Time allowed' in p.get_text()[:550]),len(m))
        extracted=extract_questions(q,range(1,start if paper['is_sample'] else len(q)),paper['max_marks'])
        units=[u for item in extracted for u in item.units]
        known={(u.number,u.label) for u in units}
        schemes=scheme_tables(m,range(start,end),known)
        absent=sorted(known-set(schemes))
        row['printed_question_count']=len(extracted)
        row['tariff_count']=len(units)
        row['matched_scheme_count']=len(known)-len(absent)
        row['marks_found']=sum(u.marks for u in units)
        row['unmatched_scheme_refs']=[{'question':n,'part':p} for n,p in absent]
        row['units']=[{'question':u.number,'part':u.label,'marks':u.marks,
                       'question_regions':u.regions,'context_regions':u.context,
                       'scheme_regions':schemes.get((u.number,u.label),[])} for u in units]
        row['excluded_questions']=[{'question':x.number,'reason':x.excluded} for x in extracted if x.excluded]
        row['status']='scheme_references_unmatched' if absent else 'anchors_matched_review_required'
    except (ValueError, KeyError, OSError, RuntimeError) as exc:
      row.update(status='extraction_failed',reason=f'{type(exc).__name__}: {exc}')
    print(pid,row['status'],flush=True)
out={'format':'ocr-h645-structural-audit-v1','subject_id':'OCR_ALEVEL_FMATH_H645',
     'review_status':'automated_unreviewed',
     'limitations':'Automated detection only. A matched scheme reference does not establish correct content, visual crop boundaries, dependencies, or release readiness.',
     'papers':results}
(ROOT/'data/imports/ocrfmaths/structural-audit.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
target=ROOT/'data/imports/ocrfmaths/structural-audit.json'
target.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
