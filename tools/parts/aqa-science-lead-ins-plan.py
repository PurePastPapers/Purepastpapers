"""Work out missing context regions for AQA GCSE science archive parts."""
import json,glob,sys,warnings,collections,re,copy
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/ppp')
import tools.boards.aqa.gcse_stem_bank as g
from tools.boards.aqa import science_layout as layout
import fitz
SLUGS=['aqagcsebio','aqagcsechem','aqagcsephysics','aqatrilogy','aqasynergy']
FIG=re.compile(r'\b(Figure|Table|Diagram|Graph)\s+(\d{1,2}[a-z]?)\b',re.I)
TAR=re.compile(r'\[\d{1,2}\s+marks?\]',re.I)
LAB=re.compile(r'^\s*\d\s*\d\s*\.\s*\d')
def cov(r,regs):
  return any(c['page']==r['page'] and c['bbox'][1]<=r['bbox'][1]+.004 and c['bbox'][3]>=r['bbox'][3]-.004 for c in regs)
def covers_y(regs,page,y0,y1):
  return any(c['page']==page and c['bbox'][1]-.004<=y0 and y1<=c['bbox'][3]+.004 for c in regs)
def rows(page):
  out=[]
  for b in page.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
      t=''.join(s['text'] for s in l['spans']).strip()
      if t: out.append((list(l['bbox']),t))
  out.sort(key=lambda r:(r[0][1],r[0][0]))
  merged=[]
  for bb,t in out:
    if merged and abs(merged[-1][0][1]-bb[1])<4 and bb[0]>=merged[-1][0][0]:
      m=merged[-1]; m[0]=[min(m[0][0],bb[0]),min(m[0][1],bb[1]),max(m[0][2],bb[2]),max(m[0][3],bb[3])]; m[1]=m[1]+' '+t
    else: merged.append([bb,t])
  return [(tuple(b),t) for b,t in merged]
def ink_bottom(page,y0,y1):
  H=page.rect.height
  lows=[d['rect'].y1 for d in page.get_drawings() if d['rect'].y0>=y0-1 and d['rect'].y1<=y1 and d['rect'].width<page.rect.width*.8]
  lows+=[b[3] for b in page.get_text('blocks') if b[1]>=y0-1 and b[3]<=y1 and b[4].strip()]
  lows+=[r[3] for r in [i['bbox'] for i in page.get_image_info()] if r[1]>=y0-1 and r[3]<=y1]
  return max(lows,default=None)
def fig_band(doc,kind,num,before_page,x0,x1):
  """caption band for 'Figure N' printed on or before before_page"""
  best=None
  for p in range(before_page,0,-1):
    page=doc[p-1]; H=page.rect.height; rs=rows(page)
    for i,(bb,t) in enumerate(rs):
      if re.fullmatch(rf'{kind}\s+{num}',t,re.I) and abs((bb[0]+bb[2])/2-page.rect.width/2)<page.rect.width*.2:
        top=bb[1]
        # include "Figure N shows ..." sentence just above
        for bb2,t2 in reversed(rs[:i]):
          if bb[1]-bb2[3]<45 and re.search(rf'{kind}\s+{num}',t2,re.I) and not LAB.match(t2): top=bb2[1]
        nxt=[bb2[1] for bb2,t2 in rs[i+1:] if LAB.match(t2) or TAR.search(t2) or (len(t2)>60 and bb2[0]<page.rect.width*.25)]
        stop=min(nxt,default=H*.905)
        bot=ink_bottom(page,bb[1],stop-2) or bb[3]
        return {'page':p,'bbox':[x0,round((top-4)/H,6),x1,round(min(stop-2,bot+6)/H,6)]}
  return None
plans=[];trims=[]
DROP={'AQA_8463_2024_JUNE_1F_Q01_7','AQA_8463_SAMPLE_1H_Q13_3','AQA_8465_2023_JUNE_4F_Q03_6','AQA_8465_2025_JUNE_3F_Q03_5','AQA_8465_2025_JUNE_4F_Q08_3','AQA_8465_2025_JUNE_4H_Q01_3','AQA_8463_2019_JUNE_2H_Q09_2'}
def stem_band(doc,parent,before_page,x0,x1):
  d1,d2=parent[0],parent[1]
  lab=re.compile(rf'^{d1}\s*{d2}(?!\s*\.\s*\d)(\s|$)'); part=re.compile(rf'^{d1}\s*{d2}\s*\.\s*\d')
  start=None
  for p in range(max(1,before_page-4),before_page+1):
    pg=doc[p-1]; W=pg.rect.width
    rr=rows(pg)
    for bb,t in rr:
      if bb[0]<W*.14 and lab.match(t) and not any(abs(b2[1]-bb[1])<4 and re.match(r'^\.\s*\d',t2) for b2,t2 in rr): start=(p,bb[1])
    if start: pass
  if not start: return None
  out=[]
  for p in range(start[0],before_page+1):
    pg=doc[p-1]; H=pg.rect.height; W=pg.rect.width
    rs=[(bb,t) for bb,t in rows(pg) if bb[1]>H*.06 and bb[3]<H*.905 and bb[0]<W*.85 and not re.fullmatch(r'(Do not write|outside the|box)',t)]
    if p==start[0]: rs=[x for x in rs if x[0][1]>=start[1]-1]
    stop=next((bb[1] for bb,t in rs if part.match(t) and bb[0]<W*.14),None)
    body=[x for x in rs if stop is None or x[0][3]<=stop]
    if body:
      top=body[0][0][1]-4; bot=(stop-6) if stop else (ink_bottom(pg,top,H*.905) or body[-1][0][3])+4
      out.append({'page':p,'bbox':[x0,round(top/H,6),x1,round(bot/H,6)]})
    if stop: return out
  return None

def option_rows(page):
  W=page.rect.width
  segs=[d['rect'] for d in page.get_drawings() if d['rect'].width<45 and d['rect'].x0>W*.5 and d['rect'].height<45]
  return segs
def genuine(doc,r):
  page=doc[r['page']-1]; H=page.rect.height; W=page.rect.width
  y0,y1=r['bbox'][1]*H,r['bbox'][3]*H
  segs=option_rows(page)
  rs=[(bb,t) for bb,t in rows(page) if bb[1]>=y0-2 and bb[3]<=y1+2 and bb[0]<W*.85 and not re.fullmatch(r'(Do not write|outside the|box)',t)]
  last=None
  for k,(bb,t) in enumerate(rs):
    cy=(bb[1]+bb[3])/2
    if any(sg.x0>bb[2]-2 and sg.y0-14<=cy<=sg.y1+14 for sg in segs): last=k
  while rs and not re.sub(r'[_\s.]+|\b(Reason|Answer|Explanation)\b','',rs[0][1] if last is None else 'x'): rs=rs[1:]
  if last is None:
    if not rs: return None
    r={'page':r['page'],'bbox':[r['bbox'][0],round((rs[0][0][1]-5)/H,6),r['bbox'][2],r['bbox'][3]]}
    real=re.sub(r'_+|\b(Reason|Answer|Explanation)\b','',' '.join(t for _,t in rs)).strip()
    if len(real)<25 and not re.search(r'\b(Figure|Table)\s+\d',real): return None
    return r
  rest=rs[last+1:]
  while rest and not re.sub(r'[_\s.]+|\b(Reason|Answer|Explanation)\b','',rest[0][1]): rest=rest[1:]
  if not rest: return None
  real=re.sub(r'_+|\b(Reason|Answer|Explanation)\b','',' '.join(t for _,t in rest)).strip()
  if len(real)<25 and not re.search(r'\b(Figure|Table)\s+\d',real): return None
  top=rest[0][0][1]-5
  return {'page':r['page'],'bbox':[r['bbox'][0],round(top/H,6),r['bbox'][2],r['bbox'][3]]}
for s in SLUGS:
  for f in sorted(glob.glob(f'/home/user/ppp/data/packs/{s}/*.json')):
    allq=json.load(open(f))['questions']
    qs=[q for q in allq if q['provenance'].get('extraction_version')=='aqa-gcse-stem-archive-v1']
    if not qs: continue
    path=f"/home/user/cache/{qs[0]['provenance']['question_source_sha256']}.pdf"
    raw=layout.extract(path); units=raw['units']
    doc=fitz.open(path)
    ext=copy.deepcopy(units); g.extend_regions(doc,ext)
    pub={q['part_label']:q for q in qs}
    labels=[u['label'] for u in units]
    for i,u in enumerate(units):
      q=pub.get(u['label'])
      if not q: continue
      pv=q['provenance']; ctx=pv['context_regions']; own=pv['source_regions']
      x0,x1=own[0]['bbox'][0],own[0]['bbox'][2]
      add=[];why=[]
      for r in u['lead_in_regions']:
        if not cov(r,ctx) and not cov(r,own):
          r2=genuine(doc,r)
          if r2:
            add.append(r2); why.append('own lead-in folded into previous part')
            if r2['bbox'][1]>r['bbox'][1]+.002: trims.append({'slug':s,'pid':q['paper_id'],'label':units[i-1]['label'] if i else None,'page':r['page'],'cut':r2['bbox'][1]})
      j=i-1
      while j>=0 and units[j]['parent']==u['parent'] and units[j]['label'] not in pub:
        for r in units[j]['lead_in_regions']:
          r2=genuine(doc,r) if not cov(r,ctx) and not cov(r,own) else None
          if r2 and not cov(r2,ctx): add.append(r2); why.append(f'lead-in of skipped {units[j]["label"]}')
        j-=1
      # missing label before this one (extraction issue)
      maj,_,mn=u['label'].partition('.'); prev=(f'{maj}.' + str(int(mn)-1)) if mn else ''
      if mn and int(mn)>1 and prev not in labels and not u['lead_in_regions']:
        page=doc[u['page']-1]; H=page.rect.height
        top=own[0]['bbox'][1]*H
        prior=[bb[3] for bb,t in rows(page) if bb[3]<top-2 and (LAB.match(t) or TAR.search(t))]
        if not prior:
          rs=[(bb,t) for bb,t in rows(page) if bb[1]>H*.065 and bb[3]<top-2 and bb[0]<page.rect.width*.85 and not re.match(r'^(Do not write|outside the|box)$',t)]
          if rs:
            r={'page':u['page'],'bbox':[x0,round((rs[0][0][1]-4)/H,6),x1,round((top-6)/H,6)]}
            add.append(r); why.append(f'text before {u["label"]} after unreadable {prev}')
      text=' '.join(doc[r['page']-1].get_text(clip=fitz.Rect(0,r['bbox'][1]*doc[r['page']-1].rect.height,9999,r['bbox'][3]*doc[r['page']-1].rect.height)) for r in own)
      have=' '.join(doc[r['page']-1].get_text(clip=fitz.Rect(0,r['bbox'][1]*doc[r['page']-1].rect.height,9999,r['bbox'][3]*doc[r['page']-1].rect.height)) for r in ctx+add)
      text=text.split('Copyright information')[0]
      # whole-question stem
      st=stem_band(doc,u['parent'],u['page'],x0,x1)
      if st:
        for r in st:
          pg=doc[r['page']-1]; H=pg.rect.height
          miss=[t for bb,t in rows(pg) if r['bbox'][1]*H<=bb[1] and bb[3]<=r['bbox'][3]*H and len(t)>15
                and not covers_y(ctx+own+add,r['page'],bb[1]/H,bb[3]/H)]
          if miss: add.append(r); why.append('question introduction missing')
      for kind,num in {(a.title(),b) for a,b in FIG.findall(text)}:
        if re.search(rf'(?m)^\s*{kind}\s+{num}\s*$',have) or re.search(rf'(?m)^\s*{kind}\s+{num}\s*$',text): continue
        band=fig_band(doc,kind,num,u['page'],x0,x1)
        if band and not cov(band,ctx) and not cov(band,own): add.append(band); why.append(f'{kind} {num} printed earlier')
        elif not band: why.append(f'UNFOUND {kind} {num}')
      fixed=[]
      for r in add:
        pg=doc[r['page']-1]; H=pg.rect.height
        t=' '.join(pg.get_text(clip=fitz.Rect(0,r['bbox'][1]*H,9999,r['bbox'][3]*H)).split())
        m=re.search(r'(Figure|Table)\s+(\d{1,2})\s*\.?$',t)
        if m and not re.search(r'(Figure|Table)\s+\d{1,2}\s*$',t[:-len(m[0])]) is None:
          pass
        if m:
          fb=fig_band(doc,m[1],m[2],r['page']+1,x0,x1)
          if fb and fb['page']==r['page'] and fb['bbox'][3]>r['bbox'][3]+.01: r={'page':r['page'],'bbox':[r['bbox'][0],r['bbox'][1],r['bbox'][2],fb['bbox'][3]]}
          elif fb and fb['page']==r['page']+1: fixed.append(r); r=fb
        if any(o['page']==r['page'] and o['bbox'][1]<r['bbox'][3]-.003 and r['bbox'][1]<o['bbox'][3]-.003 for o in own): continue
        fixed.append(r)
      add=fixed
      if q['question_id'] in DROP: add=[]
      if add or any(w.startswith('UNFOUND') for w in why):
        plans.append({'slug':s,'qid':q['question_id'],'add':add,'why':why})
json.dump(plans,open('/home/user/qa/plans.json','w'),indent=0);json.dump(trims,open('/home/user/qa/trims.json','w'),indent=0)
c=collections.Counter(w.split(' ')[0] if not w.startswith('lead-in') else 'skipped' for p in plans for w in p['why'])
print(len(plans),c)
for p in plans:
  if any(w.startswith('UNFOUND') or w.startswith('text') or w.startswith('Fig') or w.startswith('Tab') for w in p['why']): print(p['qid'],p['why'])
