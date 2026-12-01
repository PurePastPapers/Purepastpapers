#!/usr/bin/env python3
"""Add verified one-mark answers from SHA-256 checked official mark schemes.

Download each MS from source-discovery.json as INPUT/SERIES-COMPONENT.pdf.
The known specimen erratum is explained alongside the official scheme.
"""
import hashlib, html, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
source=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/gcsers-ms')
audit=json.loads((ROOT/'data/imports/gcsers/source-audit.json').read_text())
normalise=lambda x: re.sub(r'[^a-z0-9]', '', html.unescape(x).lower())
count=0; skipped=[]
for path in sorted((ROOT/'data/packs/gcsers').glob('*.json')):
    pack=json.loads(path.read_text()); paper=pack['papers'][0]; comp=paper['paper_code']
    series=(('NOV' if paper['series']=='November' else 'JUN')+str(paper['year'])[-2:]) if paper['year'] else paper['paper_id'].split('_')[2]
    pdf=source/f'{series}-{comp}.pdf'
    digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    assert digest==next(x['documents']['MS']['sha256'] for x in audit['pairs'] if x['series']==series and x['component']==comp),(series,comp)
    text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode()
    for q in pack['questions']:
        if not q.get('multiple_choice'): continue
        group,part=map(int,q['part_label'].split('.')); assert part==1 and q['marks']==1
        label=rf'(?m)^\s*0\s*{group}\s*\.\s*1\s+' if paper['year'] else rf'(?m)^\s*0{group}\s+1\s+'
        m=re.search(label,text); assert m,(series,comp,group)
        next_label=rf'(?m)^\s*0\s*{group}\s*\.\s*2\s+' if paper['year'] else rf'(?m)^\s*0{group}\s+2\s+'
        end=re.search(next_label,text[m.end():]); assert end,(series,comp,group)
        section=text[m.end():m.end()+end.start()]
        a=re.search(r'(?m)^\s*Answer:\s*([A-D]):?\s+([^\n]+)',section); assert a,(series,comp,group)
        letter,answer=a.groups()
        choice=re.search(r'<li>'+letter+r'\.\s*([^<]+)</li>',q['content']['question_html']); assert choice
        if normalise(answer)!=normalise(choice.group(1)):
            if q['question_id'] == 'AQA_8062_SAM2_15_Q01_P01':
                assert letter == 'A' and normalise(answer) == 'justice'
                assert '<li>B. Justice.</li>' in q['content']['question_html']
                q['content']['mark_scheme_html'] = '<p><strong>Mark-scheme correction.</strong> The scheme gives “Justice” but labels it A. In the published question paper, Justice is option B. Award the mark for B (Justice).</p>'
                q['provenance']['inline_scheme_source_sha256'] = digest
                q['provenance']['inline_scheme_note'] = 'Question paper and scheme both print B. Justice in the choices. The answer line in the scheme reads A Justice.'
                count += 1
                continue
            skipped.append(f'{series}-{comp} {group}.1: scheme {answer!r}, question {choice.group(1)!r}')
            continue
        q['content']['mark_scheme_html']='<p>Answer: '+letter+' '+html.escape(answer.strip())+'</p>'
        q['provenance']['inline_scheme_source_sha256']=digest
        q['provenance']['inline_scheme_note']='Official one-mark answer; checked against printed choice.'
        count+=1
    path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')
print(f'Added {count} inline multiple-choice schemes')
for item in skipped: print('Skipped:',item)
