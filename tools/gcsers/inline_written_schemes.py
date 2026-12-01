#!/usr/bin/env python3
"""Extract each written item's complete official scheme, including continuations.

Provide SHA-256 verified source PDFs as INPUT/SERIES-COMPONENT.pdf. The
original PDF remains linked. Text preserves source line breaks and tables.
"""
import hashlib, html, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
source=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/gcsers-ms')
audit=json.loads((ROOT/'data/imports/gcsers/source-audit.json').read_text())
count=0
for path in sorted((ROOT/'data/packs/gcsers').glob('*.json')):
    pack=json.loads(path.read_text()); paper=pack['papers'][0]; comp=paper['paper_code']
    series=(('NOV' if paper['series']=='November' else 'JUN')+str(paper['year'])[-2:]) if paper['year'] else paper['paper_id'].split('_')[2]
    pdf=source/f'{series}-{comp}.pdf'; digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    assert digest==next(x['documents']['MS']['sha256'] for x in audit['pairs'] if x['series']==series and x['component']==comp),(series,comp)
    pages=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode().split('\f')
    # Remove only running headers and page numbers at the edges of PDF pages.
    clean=[]
    for page in pages:
        lines=page.splitlines()
        while lines and not lines[0].strip(): lines.pop(0)
        if lines and re.search(r'(?:MARK SCHEME|MARKING SCHEME).*RELIGIOUS STUDIES',lines[0],re.I): lines.pop(0)
        while lines and not lines[-1].strip(): lines.pop()
        if lines and re.fullmatch(r'\s*\d{1,3}\s*',lines[-1]): lines.pop()
        clean.append('\n'.join(lines))
    text='\n\n'.join(clean)
    spag_pages=[page for page in clean if re.search(r'(?i)performance descriptor',page) and re.search(r'(?i)threshold',page)]
    assert len(spag_pages)>=1,(series,comp,len(spag_pages))
    spag_page=spag_pages[0]
    spag_start=re.search(r'(?im)^.*performance descriptor.*$',spag_page)
    spag=spag_page[spag_start.start():].strip()
    def label(group,part):
        return rf'(?m)^\s*0\s*{group}\s*\.\s*{part}\s+' if paper['year'] else rf'(?m)^\s*0{group}\s+{part}\s+'
    for q in pack['questions']:
        group,part=map(int,q['part_label'].split('.'))
        if part==1: continue
        starts=list(re.finditer(label(group,part),text)); assert len(starts)==1,(series,comp,group,part,len(starts))
        following=(group,part+1) if part<5 else (group+1,1)
        end=list(re.finditer(label(*following),text)) if following[0] <= (6 if comp=='2A' else 2) else []
        assert len(end)==(1 if following[0] <= (6 if comp=='2A' else 2) else 0),(series,comp,following)
        section=text[starts[0].end():end[0].start() if end else len(text)]
        target=re.search(r'(?m)^\s*Target\s*:',section); assert target,(series,comp,group,part)
        section=section[target.start():].strip()
        if part==5 and end:
            # A new section heading and specimen table header precede its first label.
            boundary=re.search(r'(?im)^\s*(?:(?:0\s*[2-6]\s+)?(?:Theme [B-F]:|Christianity: Practices|Islam: Practices)|02\s+PRACTICES)',section)
            if boundary: section=section[:boundary.start()].rstrip()
        # Printed marks in the source question agree with the content tariff.
        intro=text[starts[0].end():starts[0].end()+target.start()]
        expected=q['marks']-q['provenance'].get('spag_marks_included',0)
        if paper['year']:
            assert re.search(rf'\[{expected}\s+marks?\]',intro),(series,comp,group,part,expected)
        else:
            assert re.search(rf'\b{expected}\b',intro.splitlines()[0]),(series,comp,group,part,expected)
        assert len(section)>30 and ('mark' in section.lower() or 'credit' in section.lower() or 'any one' in section.lower()),(series,comp,group,part)
        if part==5: assert re.search(r'\bLevel\b',section,re.I),(series,comp,group,part)
        # Convert private-use bullet glyphs from older specimen PDFs.
        if q['provenance'].get('spag_marks_included',0):
            section += '\n\nSpelling, punctuation and grammar (3 marks)\n' + spag
        section=section.replace('\uf0b7','•')
        paras=[p.strip() for p in re.split(r'\n\s*\n',section) if p.strip()]
        q['content']['mark_scheme_html']=''.join('<p>'+'<br>'.join(html.escape(line.strip()) for line in para.splitlines())+'</p>' for para in paras)
        q['provenance']['inline_scheme_source_sha256']=digest
        q['provenance']['inline_scheme_note']='Complete item section extracted from official scheme; source PDF retained.'
        count+=1
    path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')
assert count==360,count
print(f'Added {count} written schemes')
