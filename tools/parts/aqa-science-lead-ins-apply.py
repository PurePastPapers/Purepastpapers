import json,sys,glob,hashlib,base64,collections,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/ppp')
import fitz
from tools.boards.aqa.science_render import render
from tools.boards.aqa.science_layout import merge_regions
R='/home/user/ppp'
plans=json.load(open('/home/user/qa/plans.json'))
bypaper=collections.defaultdict(list)
for p in plans: bypaper[(p['slug'],p['qid'].rsplit('_Q',1)[0])].append(p)
def ov(a,b): return a['page']==b['page'] and a['bbox'][1]<b['bbox'][3]-.003 and b['bbox'][1]<a['bbox'][3]-.003
n=0; dropped=0; changed=[]
for (slug,pid),ps in bypaper.items():
  pf=f'{R}/data/packs/{slug}/{pid}.json'; af=f'{R}/data/{slug}-assets/{pid}.json'
  pack=json.load(open(pf)); cat=json.load(open(af))
  qs={q['question_id']:q for q in pack['questions']}
  owns=[r for q in pack['questions'] for r in q['provenance'].get('source_regions',[])]
  doc=fitz.open(f"/home/user/cache/{pack['questions'][0]['provenance']['question_source_sha256']}.pdf")
  for p in ps:
    q=qs[p['qid']]; pv=q['provenance']
    add=[]
    for r,w in zip(p['add'],p['why']+['']*len(p['add'])):
      if w.startswith('question') and any(ov(r,o) for o in owns): dropped+=1; continue
      add.append(r)
    if not add: continue
    ctx=merge_regions(pv['context_regions']+add)
    if ctx==pv['context_regions']: continue
    key=hashlib.sha256(json.dumps(ctx).encode()).hexdigest()[:16]; name=f'CTX_{key}.webp'
    if name not in cat['assets']:
      data=render(doc,ctx)
      cat['assets'][name]={'sha256':hashlib.sha256(data).hexdigest(),'base64':base64.b64encode(data).decode()}
    q['context']['stem_image_url']=f'assets/{slug}/{pid}/{name}'
    pv['context_regions']=ctx; pv['context_repair']='2026-12-07 lead-in/figure restored'
    n+=1; changed.append(q['question_id'])
  used=json.dumps(pack)
  for k in [k for k in cat['assets'] if k.startswith('CTX_') and k not in used]: del cat['assets'][k]
  open(pf,'w').write(json.dumps(pack,ensure_ascii=False,indent=2)+'\n'); open(af,'w').write(json.dumps(cat,separators=(',',':')))
print('changed',n,'dropped bands',dropped)
open('/home/user/qa/changed.txt','w').write('\n'.join(changed))
