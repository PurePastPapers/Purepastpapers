import json,glob,re,pathlib,hashlib
root=pathlib.Path('.'); src=pathlib.Path('/tmp/drama-schemes')
# PDF pages, checked against the printed grids and item headings. The 2021
# scheme itself mislabels the Section A 1(b) heading as 2a.
maps={
'2018_JUNE':([4,4,5,5,6],[8,9,10,11,12],[16,17,18,19,20],22,15),
'2019_JUNE':([6,7,8,9,10],[12,13,14,15,16],[21,22,23,24,25],26,20),
'2020_AUTUMN':([6,7,8,9,10],[12,14,16,18,20],[25,27,29,31,32],33,24),
'2021_AUTUMN':([7,8,9,10,11],[14,15,16,17,18],[22,24,26,28,30],32,21),
'2022_JUNE':([6,6,7,7,8],[10,12,13,14,15],[20,23,25,28,31],34,19),
'2023_JUNE':([6,7,8,9,10],[12,14,16,18,19],[24,25,26,27,28],29,23),
'2024_JUNE':([6,7,7,8,8],[10,11,12,13,14],[19,20,21,22,23],25,18),
'SAM':([36,36,37,37,37],[39,39,40,40,41],[44,45,46,47,48],49,44),
'2027_AEMS':([60,61,62,63,64,65],[67,68,69,70,71,72],[76,78,79,80,81,82],83,76)}
for f in sorted(glob.glob('data/packs/drama/*.json')):
 p=json.load(open(f));paper=p['papers'][0];pid=paper['paper_id']; key=pid.removeprefix('EDUQAS_A690QS_').removesuffix('_C3')
 if key=='2025_JUNE':continue
 aa,bb,bc,cc,live=maps[key]; pdf=src/(pid+'.pdf'); data=pdf.read_bytes(); assert data.startswith(b'%PDF'); digest=hashlib.sha256(data).hexdigest(); pages=(src/(pid+'.txt')).read_text().split('\f'); base=paper['full_mark_scheme_pdf_url']
 for q in p['questions']:
  s=q['question_number'];m=re.fullmatch(r'(\d+)\(([ab])\)',s)
  if m:
   number=int(m[1]); page=(aa if m[2]=='a' else bb)[number-1]; label=f'Question {s}: text-specific indicative guidance (PDF page {page})';extra=[]
  elif s.isdigit() and int(s)<(13 if key=='2027_AEMS' else 11):
   start=7 if key=='2027_AEMS' else 6;page=bc[int(s)-start];label=f'Question {s}: set-text indicative guidance (PDF page {page})';extra=[{'label':f'Section B: live-theatre indicative guidance (PDF page {live})','url':base+f'#page={live}'}]
  else:
   page=cc;label=f'Question {s}: assessment grid and indicative guidance (PDF page {page} onward)';extra=[]
  assert 0<page<=len(pages) and pages[page-1].strip(),(pid,s,page)
  q['provenance']['scheme_source_url']=base+f'#page={page}'
  q['provenance']['scheme_source_sha256']=digest
  q['context']['mark_scheme_resources']=[{'label':label,'url':base+f'#page={page}'},*extra]
 fpath=pathlib.Path(f);fpath.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
for f in sorted(glob.glob('data/packs/gcsedrama/*.json')):
 p=json.load(open(f));paper=p['papers'][0];pid=paper['paper_id']
 if paper.get('year')==2025 and paper.get('series')=='June':continue
 pdf=src/(pid+'.pdf')
 if not pdf.exists() or not pdf.read_bytes().startswith(b'%PDF'):print('Unverified:',pid);continue
 digest=hashlib.sha256(pdf.read_bytes()).hexdigest(); pages=(src/(pid+'.txt')).read_text().split('\f');base=paper['full_mark_scheme_pdf_url']; questions=p['questions']; starts=[int(re.search(r'#page=(\d+)',q['provenance']['scheme_source_url'])[1]) for q in questions];
 if pid.endswith('_SAM_C3'): starts[-1]=64
 for idx,q in enumerate(questions):
  start=starts[idx]; end=starts[idx+1] if idx+1<len(starts) else len(pages)+1; s=q['question_number'];resources=[]
  m=re.fullmatch(r'(\d+)\.1–\1\.(\d+)',s)
  if m:
   group,total=map(int,m.groups())
   for part in range(1,total+1):
    pat=(rf'(?m)^\s*{group}{part}\b' if '2018_JUNE' in pid else rf'(?m)^\s*{group}\s*(?:\.\s*|\s+){part}\b')
    found=[i for i in range(start,end) if re.search(pat,pages[i-1])];assert len(found)==1,(pid,s,part,found)
    page=found[0];resources.append({'label':f'{group}.{part}: marking grid and guidance (PDF page {page} onward)','url':base+f'#page={page}'})
  elif re.fullmatch(r'\d+\(a\)–\(d\)',s):
   group=int(s[0]);resources.append({'label':f'{group}(a): marking guidance (PDF page {start} onward)','url':base+f'#page={start}'})
   for part in 'bcd':
    pat=rf'(?m)^\s*Q{group}\s+\({part}\)'
    found=[i for i in range(start,end) if re.search(pat,pages[i-1])];assert len(found)==1,(pid,s,part,found)
    page=found[0];resources.append({'label':f'{group}({part}): marking guidance (PDF page {page} onward)','url':base+f'#page={page}'})
  else:resources.append({'label':f'Question {s}: marking grid and guidance (PDF page {start} onward)','url':base+f'#page={start}'})
  if 'AEMS_2025' in pid:resources.insert(0,{'label':'Shared assessment grids (PDF page 48 onward)','url':base+'#page=48'})
  q['context']['mark_scheme_resources']=resources
  q['provenance']['scheme_source_url']=base+f'#page={start}'
  q['provenance']['scheme_source_sha256']=digest
 pathlib.Path(f).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
