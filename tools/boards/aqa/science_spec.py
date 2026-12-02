"""Use the AQA source PDF's own numbered table of contents as the science topic tree."""
from collections import defaultdict
import hashlib
import re

import fitz

HEADING = re.compile(r'^(3\.\d+(?:\.\d+)*)\s+(.+)$')
PRACTICAL_LABEL = 'Practical skills to be assessed in written papers'


def content_year(code, config):
    _,domain,*leaf = map(int,code.split('.'))
    subject = config['subject']
    if subject == 'Chemistry':
        return 12 if leaf and leaf[0] <= {1:7,2:3,3:6}[domain] else 13
    return 12 if domain <= (4 if subject=='Biology' else 5) else 13


def component_codes(code, config):
    subject, spec = config['subject'], config['spec_code']
    domain = int(code.split('.')[1])
    if subject=='Biology':
        return [f'{spec}/{p}' for p in (('1','3') if domain<=4 else ('2','3'))]
    if subject=='Chemistry':
        if domain==2:
            papers=('1','3')
        elif domain==3:
            papers=('2','3')
        else:
            p1={'3.1.1','3.1.2','3.1.3','3.1.4','3.1.6','3.1.7','3.1.8','3.1.10','3.1.11','3.1.12'}
            p2={'3.1.2','3.1.3','3.1.4','3.1.5','3.1.6','3.1.9','3.1.10'}
            section='.'.join(code.split('.')[:3])
            papers=tuple(p for p,eligible in [('1',p1),('2',p2)] if section in eligible)+('3',)
        return [f'{spec}/{p}' for p in papers]
    if domain >= 9:
        paper=next(k for k,v in config['components'].items() if v.get('section')==f'3.{domain}')
        return [f'{spec}/{paper}']
    paper1=domain<6 or code.startswith('3.6.1')
    return [f'{spec}/1',f'{spec}/2',f'{spec}/3A'] if paper1 else [f'{spec}/2',f'{spec}/3A']


def spec_tree(path, config):
    headings = {}
    with fitz.open(path) as doc:
        toc = doc.get_toc()
        for _,entry,page in toc:
            text = ' '.join(entry.split())
            match = HEADING.fullmatch(text)
            if match and page > 1:
                title = re.sub(r'\s*\(A-level only\)$','',match[2])
                headings[match[1]] = (title,page)
    prefix = config['sp_prefix']
    topics, leaves = [], []
    for code,(title,page) in headings.items():
        if code.count('.')!=1:
            continue
        topic={'id':f'{prefix}_{code}','code':code,'title':title,'kind':'topic','points':[]}
        routes={component: meta for component,meta in config['components'].items() if meta.get('section')==code}
        if routes:
            component,meta=next(iter(routes.items()))
            topic.update({'kind':'option','route':meta['route'],'official_reference':{'component':f"{config['spec_code']}/{component}"}})
        sections = [c for c in headings if c.startswith(code+'.')]
        parent_codes = {c.rpartition('.')[0] for c in sections}
        for child in sections:
            if child in parent_codes:
                continue
            name,source_page=headings[child]
            year=content_year(child,config)
            reference={'code':child,'source_pages':[source_page],'component_codes':component_codes(child,config),
                       'also_in_as_specification':year==12}
            point={'id':f'{prefix}_{child}','code':child,'title':name,'introduced_year':year,'official_reference':reference}
            topic['points'].append(point)
            leaves.append(point)
        topics.append(topic)
    practicality = re.compile(r'^(\d+\.\d+)\s+'+PRACTICAL_LABEL,re.I)
    valid = [(m[1],page) for _,title,page in toc if page>1 and (m:=practicality.match(title))]
    if valid:
        practical,page=valid[-1]
        point={'id':f'{prefix}_{practical}','code':practical,'title':PRACTICAL_LABEL,'introduced_year':12,
               'official_reference':{'code':practical,'source_pages':[page],
                                     'component_codes':[f"{config['spec_code']}/{p}" for p in config['components'] if not p.startswith('3B')]}}
        topics.append({'id':f'{prefix}_PRACTICAL','code':'Practical','title':'Practical assessment','kind':'topic','points':[point]})
        leaves.append(point)
    if len(leaves)<30:
        raise ValueError('Official science outline missing or incomplete')
    tree={
        'subject_id':config['subject_id'],'specification_version':config['specification_version'],
        'official_source_url':config['specification_pdf'],'source_document_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'review_status':'source_extracted_official_pdf_outline','order_status':'verified',
        'year_basis':'AS co-teaching content is Year 12. The remaining topics are A-level-only.',
        'point_order':[leaf['id'] for leaf in leaves],
        'sections':[{'id':f'{prefix}_CONTENT','title':f"AQA {config['subject']} specification",'topics':topics}]
    }
    return tree,{point['code']:point for point in leaves}
