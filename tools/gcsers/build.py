#!/usr/bin/env python3
"""Build the 2020–2025 RS religion booklets as official source-linked parts.

Requires PDFs at /tmp/gcsers/SERIES-{13,15}-{QP,MS}.pdf; checks
checksums against the committed audit before locating printed labels and source pages.
"""
import hashlib,json,re,sys
from difflib import SequenceMatcher
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]
SUBJECT='AQA_GCSE_RS_8062'
audit=json.loads((ROOT/'data/imports/gcsers/source-audit.json').read_text())
inventory=json.loads((ROOT/'data/imports/gcsers/source-discovery.json').read_text())
series = sys.argv[1] if len(sys.argv) > 1 else 'JUN25'
assert series in ('NOV20','NOV21','JUN22','JUN23','JUN24','JUN25')
year = 2000 + int(series[-2:]); session = 'November' if series.startswith('NOV') else 'June'
for comp, religion, spec in [('13','Christianity','CHR'),('15','Islam','ISL')]:
    source=next(x for x in inventory['papers'] if x['series']==series and x['component']==comp)
    validation=next(x for x in audit['pairs'] if x['series']==series and x['component']==comp)
    docs={}
    for kind in ('QP','MS'):
        path=Path('/tmp/gcsers')/f'{series}-{comp}-{kind}.pdf'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==validation['documents'][kind]['sha256']
        docs[kind]=fitz.open(path)
    pid=f'AQA_8062_{year}_{session.upper()}_{comp}'
    detected={}
    for kind in ('QP','MS'):
        detected[kind]={}
        for p in docs[kind]:
            if kind=='QP' and p.number==0: continue
            for m in re.finditer(r'(?m)^\s*0\s*([12])\s*\.\s*([1-5])\s*(.+)',p.get_text('text')):
                key=(int(m.group(1)),int(m.group(2)))
                assert key not in detected[kind], (series,comp,kind,key)
                detected[kind][key]=(p.number+1,m.group(3).strip())
        assert len(detected[kind])==10, (series,comp,kind,detected[kind])
    questions=[]
    for group in (1,2):
      for part in range(1,6):
        index=(group-1)*5+part-1
        label=f'{group}.{part}'
        starts=[]
        for kind in ('QP','MS'):
            page=detected[kind][(group,part)][0]
            text=docs[kind][page-1].get_text('text')
            match=re.search(rf'(?m)^\s*0\s*{group}\s*\.\s*{part}\s*(.+)',text)
            assert match,(comp,kind,label,page)
            starts.append(match.group(1).strip())
        assert SequenceMatcher(None, starts[0].lower().replace('’', "'").replace('‘', "'"), starts[1].lower().replace('’', "'").replace('‘', "'")).ratio() > .82,(series,comp,label,starts)
        segment=docs['QP'][detected['QP'][(group,part)][0]-1].get_text('text')
        match=re.search(rf'(?m)^\s*0\s*{group}\s*\.\s*{part}\s*(.+)',segment)
        printed=re.search(r'\[(\d+) marks?\]',segment[match.end():])
        base=[1,2,4,5,12][part-1]
        assert printed and int(printed.group(1))==base, (series,comp,label)
        marks=base+(3 if group==1 and part==5 else 0)
        urls={kind:source['documents'][kind]['url']+'#page='+str(detected[kind][(group,part)][0]) for kind in ('QP','MS')}
        qid=f'{pid}_Q{group:02}_P{part:02}'
        questions.append({'question_id':qid,'parent_question_id':f'{pid}_Q{group:02}','source_type':'real_past_paper','is_sample':False,'paper_id':pid,'subject_id':SUBJECT,'board':'AQA','level':'GCSE','subject':'Religious Studies (RE)','spec_code':'8062','year':year,'series':session,'component':comp,'question_number':str(group),'part_label':label,'marks':marks,'estimated_minutes':max(1,marks),'difficulty':'hard' if part==5 else 'medium' if part>=3 else 'easy','primary_spec_points':[f'AQA_GCSE_RS_{spec}_{1 if spec=="CHR" else 2}.{group}'],'crossover_spec_points':[],'preview_text':starts[0],'include_in_custom_pool':True,'extended_response':part==5,'multiple_choice':part==1,'content':{'question_html':'','question_image_url':None,'mark_scheme_html':'','mark_scheme_image_url':None},'context':{'official_resources':[{'kind':'question_pdf','label':f'Open official question {label} on page {detected["QP"][(group,part)][0]} (PDF)','url':urls['QP']}],'official_scheme_required':True},'scheme_scope':'part','scheme_question_number':label,'provenance':{'review_status':'source_linked','reviewer_type':'model','question_source_sha256':validation['documents']['QP']['sha256'],'scheme_source_sha256':validation['documents']['MS']['sha256'],'scheme_source_url':urls['MS'],'source_page':detected['QP'][(group,part)][0],'scheme_page':detected['MS'][(group,part)][0],'spag_marks_included':3 if group==1 and part==5 else 0,'difficulty_basis':'tariff and response type'}})
    paper={'paper_id':pid,'paper_type':'real_past_paper','subject_id':SUBJECT,'board':'AQA','level':'GCSE','subject':'Religious Studies (RE)','spec_code':'8062','year':year,'series':session,'paper_code':comp,'title':f'{session} {year} · Paper 1: {religion}','total_marks':51,'duration_minutes':50,'question_ids':[q['question_id'] for q in questions],'full_paper_pdf_url':source['documents']['QP']['url'],'full_mark_scheme_pdf_url':source['documents']['MS']['url'],'official_source_url':source['documents']['QP']['url'],'examiner_report_url':source['documents']['WRE']['url'],'choice_note':'This booklet is one of two religions in the 105-minute Paper 1 examination. AQA advises 50 minutes per religion; the beliefs evaluation includes 3 SPaG marks.'}
    out={'pack_id':pid.lower(),'papers':[paper],'questions':questions}
    dest=ROOT/'data/packs/gcsers'/f'{pid}.json'; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
