"""Check AQA Geography prompt margins and insert ends on the pinned catalogue only."""
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import fitz
from draw import file_hash, save_json, PIN, INVENTORY
from ledger import sample


def scan(work, output):
    inventory = work/'fresh/catalogue/inventory.jsonl'
    assert file_hash(inventory)==INVENTORY
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==PIN
    sys.path.insert(0,str(Path('tools/geography').resolve()))
    from figures import index_insert
    manifest = sample()
    eligible = {json.loads(line)['question_id'] for line in inventory.open() if 'AQA_7037_' in line or 'AQA_7036_' in line}
    processed, docs, hits = set(), {}, []
    stats = defaultdict(Counter)
    for path in sorted(Path('data/packs/geography').glob('*.json')):
        pid=path.stem
        pack=json.loads(path.read_text())
        questions=[q for q in pack['questions'] if q['question_id'] in eligible]
        if not questions:
            continue
        qp=work/'sources'/(pid+'-question_paper.pdf')
        insert=work/'sources'/(pid+'-insert.pdf')
        question_hash=file_hash(qp)
        docs[pid]=dict(questionPaper=question_hash)
        sources={'question_paper':fitz.open(qp)}
        if insert.is_file():
            figs=index_insert(insert)
            docs[pid]['insert']=figs['source_sha256']
            sources['insert']=fitz.open(insert)
        for q in questions:
            key=q['question_id']
            assert key not in processed
            processed.add(key)
            pv=q['provenance']
            assert pv['question_source_sha256']==question_hash
            scope='sampled' if key in manifest else 'outside'
            stats[scope]['ids']+=1
            def inspect(regions, kind, name):
                for region in regions:
                    page=sources[kind][region['page']-1]
                    stats[scope][kind+'Regions']+=1
                    if page.rotation!=0 or page.rect.width>page.rect.height:
                        stats[scope]['rotatedRegionsSkipped']+=1
                        continue
                    width,height=page.rect.width,page.rect.height
                    rect=fitz.Rect(*[x*s for x,s in zip(region['bbox'],(width,height,width,height))])
                    area=fitz.Rect(.90*width,0,width,.13*height) if kind=='question_paper' else fitz.Rect(.65*width,.9*height,width,height)
                    text={'outside','box','write','not','do','the'} if kind=='question_paper' else {'turn','over'}
                    overlap=[]
                    for x0,y0,x1,y1,word,*_ in page.get_text('words'):
                        word=word.lower()
                        r=fitz.Rect(x0,y0,x1,y1)
                        if word in text and r.intersects(area) and r.intersects(rect):
                            overlap.append(word)
                    if overlap:
                        stats[scope][kind+'Flags']+=1
                        hits.append(dict(question_id=key,scope=scope,source=kind,page=region['page'],asset=name,
                                         words=overlap))
            inspect(pv['source_regions'],'question_paper',q['content']['question_image_url'].split('/')[-1])
            for f in q.get('context',{}).get('figures',[]):
                if f.get('source')!='insert':
                    continue
                assert pv['insert_source_sha256']==docs[pid]['insert']
                definition=figs['figures'].get(f['label'])
                if not definition or definition.get('removed'):
                    stats[scope]['insertRegionsUnavailable']+=1
                    continue
                inspect(definition['regions'],'insert',f['image_url'].split('/')[-1])
        for pdf in sources.values():
            pdf.close()
    assert processed==eligible,(len(processed),len(eligible),list(eligible-processed)[:3])
    for scope in stats:
        stats[scope]['distinctFlagged']=len({h['question_id'] for h in hits if h['scope']==scope})
    save_json(output,dict(baseline=PIN,scope='Automated text-box intersections only. A flagged margin or insert needs visual verification. No review credit.',counts=stats,sources=docs,flags=hits))
    print(len(docs),'papers',len(processed),'IDs',dict(stats))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    scan(Path(sys.argv[1]),Path(sys.argv[2]))
