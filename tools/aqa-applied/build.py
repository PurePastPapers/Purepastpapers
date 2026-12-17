"""Stage approved AQA GCSE external written papers without editing shared registries."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import fitz

import layout
from reports import report_data
from tools.boards.aqa.science_render import render
from tools.boards.common.packs import write_json, write_pack

HERE = Path(__file__).resolve().parent
HANDOFF = Path('data/imports/aqa-applied-scored')
CONFIG = json.loads((HERE/'qualifications.json').read_text())
TOPICS = json.loads((HERE/'topics.json').read_text())
TAGS = json.loads((HERE/'reviewed-tags.json').read_text())
PART_HOLDS = {
    'AQA_8585_2022_JUNE_W': {
        '03.5': 'Question contains a quotation credited to the British Nutrition Foundation.',
    },
}


def checked_path(root, code, doc):
    base = root/code
    paths = [base/doc['file_name'], base/doc.get('publisher_sha1','')/doc['file_name']]
    path = next(p for p in paths if p.is_file())
    if hashlib.sha256(path.read_bytes()).hexdigest() != doc['sha256']:
        raise ValueError(f"Changed publisher PDF: {doc['file_name']}")
    return path


def check_acknowledgements(root, year, code):
    path = root/f'ack-{year%100:02}.pdf'
    with fitz.open(path) as doc:
        text = ' '.join(page.get_text() for page in doc)
    if f'June {year}' not in text or re.search(rf'(?<!\d){code}(?!\d)',text):
        raise ValueError(f'{code} June {year}: third-party citation review not cleared')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registration(code, config):
    sid = config['subject_id']
    return {
        'subject_id':sid,'subject':config['subject'],'level':'GCSE','board':'AQA','spec_code':code,
        'spec_notes':config['spec_notes'],'subject_category':config['subject_category'],
        'sp_prefix':sid.rsplit('_',1)[0],'id_stem':f'AQA_{code}','official_url':config['assessment_url'],
        'category_group':config['category_group'],'practice_modes':['picker','timed_test'],
        'grade_scheme':'gcse','has_written_exam':True,'extra_hard':False,'has_catalogue':True,
    }


def spec_tree(code, config, subject):
    prefix = subject['sp_prefix']
    leaves = {}
    topics = []
    for number, title, names in TOPICS[code]:
        points = []
        for i, name in enumerate(names,1):
            key=f'{number}.{i}'
            leaf={'id':f'{prefix}_{key}','code':key,'title':name}
            points.append(leaf)
            leaves[key]=leaf
        topics.append({'id':f'{prefix}_{number}','code':number,'title':title,'points':points})
    data={'subject_id':subject['subject_id'],'title':f"AQA GCSE {subject['subject']} ({code})",
          'source_url':config['spec_url'],'sections':[{'id':f'{prefix}_WRITTEN','code':'',
                                                       'title':'Written assessment content','topics':topics}]}
    return data,leaves


def url_at(doc,page):
    return f"{doc['url']}#page={page}"


def qid(pid,label):
    return pid+'_Q'+label.replace('.','_')


def paper_record(row, subject):
    docs = row['documents']
    qp, ms = [docs.get(role) for role in ('question_paper','mark_scheme')]
    if not all(doc and doc['availability']=='verified_public_pdf' for doc in (qp,ms)):
        return None
    sample = row['year'] is None
    title = 'Official specimen' if sample else f"{row['series']} {row['year']}"
    record={k:subject[k] for k in ('subject_id','subject','board','level','spec_code','subject_category')}
    record.update(paper_id=row['paper_id'],paper_type='real_past_paper',is_sample=False,is_official_sample=sample,
                  is_as=False,qualification_code=subject['spec_code'],paper_code=row['component'],
                  official_paper_code=row['official_paper_code'],title=f"{title} · {row['title']}",
                  total_marks=row['marks'],duration_minutes=row['minutes'],year=row['year'],series=row['series'],
                  resources_only=True,catalogue_verified=True,question_ids=[],
                  full_paper_pdf_url=qp['url'],full_mark_scheme_pdf_url=ms['url'],
                  official_source_url=qp['url'],question_source_sha256=qp['sha256'],scheme_source_sha256=ms['sha256'])
    if report := docs.get('examiner_report'):
        if report['availability']=='verified_public_pdf':
            record['examiner_report_url']=report['url']
    return record


def component(root, code, row, paper, leaves):
    pid, slug = row['paper_id'],CONFIG[code]['slug']
    qp, ms = (row['documents'][kind] for kind in ('question_paper','mark_scheme'))
    qpath, mpath = checked_path(root,code,qp),checked_path(root,code,ms)
    ack = check_acknowledgements(root,row['year'],code)
    units, problems = layout.extract_questions(qpath,qp,code,pid)
    if problems or sum(u['marks'] for u in units) != row['marks']:
        raise ValueError(f'{pid}: question marks do not reconcile {problems}')
    schemes = layout.extract_schemes(mpath,ms,code,units)
    tags = TAGS[pid]
    if len(tags) != len(units):
        raise ValueError(f'{pid}: wrong tag packet length')
    known = set()
    crops, records, held = {}, [], []
    with fitz.open(qpath) as qdoc, fitz.open(mpath) as mdoc:
        def crop(pdf,regions,name):
            if name not in crops:
                crops[name] = render(pdf,regions)
            return f'assets/{slug}/{pid}/{name}'
        for unit, point in zip(units,tags,strict=True):
            label, parent, marks = unit['label'],unit['parent'],unit['marks']
            reason = PART_HOLDS.get(pid, {}).get(label)
            if unit['removed'] or not set(unit['dependencies']) <= known:
                reason = reason or 'Missing source stimulus or held prerequisite.'
            if reason:
                held.append({'label':label,'marks':marks,'reason':reason})
                continue
            known.add(label)
            own, stem, scheme = unit['regions'],unit['context_regions'],schemes[label]['regions']
            name=qid(pid,label).removeprefix(pid+'_')
            own_url = url_at(qp, unit['page'])
            context_url = url_at(qp,min(b['page'] for b in own+stem))
            resources=[{'kind':'question_pdf','label':'Official full question (PDF)','url':context_url}]
            resources.extend({'kind':'source_booklet','label':f'Official case study Item {letter} (PDF)',
                              'url':url_at(qp,min(r['page'] for r in regions))}
                             for letter,regions in unit['case_regions'].items() if regions)
            ctx={'official_resources':resources,'full_question_pdf_url':context_url,
                 'full_scheme_pdf_url':ms['url'],'official_scheme_required':True}
            if stem:
                key=hashlib.sha256(json.dumps(stem).encode()).hexdigest()[:12]
                ctx['stem_image_url']=crop(qdoc,stem,f'CTX_{key}.webp')
            identity={k:paper[k] for k in ('subject_id','subject','board','level','qualification_code',
                                         'subject_category','year','series','is_as','is_official_sample')}
            record={**identity,'paper_id':pid,'question_id':qid(pid,label),'question_number':str(int(parent)),
                    'scheme_question_number':label,'component':row['component'],'source_type':'real_past_paper',
                    'section':unit['section'],'marks':marks,'introduced_year':10,
                    'estimated_minutes':max(1,round(marks*row['minutes']/row['marks'])),
                    'difficulty':'easy' if marks<=2 else 'medium' if marks<=4 else 'hard',
                    'extended_response':marks>=6,'scheme_scope':'part' if label!=parent else 'full_question',
                    'primary_spec_points':[leaves[point]['id']],'crossover_spec_points':[],
                    'preview_text':leaves[point]['title'],'include_in_custom_pool':True,
                    'depends_on_question_ids':[qid(pid,u) for u in unit['dependencies']],
                    'context':ctx,'content':{'question_image_url':crop(qdoc,own,f'{name}.webp'),
                                            'mark_scheme_image_url':crop(mdoc,scheme,f'{name}_scheme.webp')},
                    'provenance':{'review_status':'source_verified','reviewer_type':'model',
                                  'tag_review':'model_reviewed','difficulty_basis':'Printed tariff estimate',
                                  'question_source_url':own_url,'scheme_source_url':url_at(ms,scheme[-1]['page'] if len(scheme)==1 else scheme[0]['page']),
                                  'question_source_sha256':qp['sha256'],'scheme_source_sha256':ms['sha256'],
                                  'printed_tariffs':[marks],'original_parts':[label],'source_regions':own,
                                  'context_regions':stem,'scheme_regions':scheme,'case_regions':unit['case_regions'],
                                  'part_scheme_check':'printed_label_and_tariff_reconciled'}}
            if label!=parent:
                record.update(part_label=label,parent_question_id=f'{pid}_Q{parent}')
            records.append(record)
        if code == '8582':
            # In PE, an unscored parent can introduce a diagram or data
            # shared by several subparts. It is not the previous answer.
            from tools.boards.common import table_rows
            table_rows.apply('8582', pid, records, crops, qdoc, mdoc)
    total = sum(q['marks'] for q in records)
    paper.update(resources_only=False,question_ids=[q['question_id'] for q in records])
    if total != row['marks']:
        paper.update(coverage_status='partial',available_marks=total)
    if code=='8132':
        cases={}
        for unit in units:
            cases.update(unit['case_regions'])
        paper['assessment_resources']=[{'kind':'source_booklet','label':f'Official case study Item {letter} (PDF)',
                                        'url':url_at(qp,areas[0]['page'])} for letter,areas in sorted(cases.items()) if areas]
    return records,crops,units,{'units':len(records),'marks':total,'excluded_questions':held,
                               'copyright_acknowledgements_sha256':ack}


def run(root, repo):
    inventory = json.loads((repo/HANDOFF/'sources.json').read_text())
    subjects,packs,report_index,coverage = [],[],{},{}
    for code, config in CONFIG.items():
        subject=registration(code,config)
        subjects.append(subject)
        spec,leaves=spec_tree(code,config,subject)
        sid,slug=subject['subject_id'],config['slug']
        write_json(repo/'data/specs'/f'{sid}.json',spec)
        write_json(repo/'data/questions'/f'{sid}.json',[])
        papers, ledger = [],[]
        for row in inventory[code]['papers']:
            pid=row['paper_id']
            paper=paper_record(row,subject)
            details={'paper_id':pid,'component':row['component'],'year':row['year'],'series':row['series'],
                     'status':'catalogue_only' if paper else 'unpaired','units':0,'marks':0}
            if pid in TAGS:
                questions,crops,units,verified=component(root,code,row,paper,leaves)
                packs.append(write_pack(slug,paper,questions,crops,repo=repo))
                details.update(verified,status='scored_candidate')
                if report := row['documents'].get('examiner_report'):
                    if report['availability']=='verified_public_pdf':
                        target=f'{slug}/{pid}.json'
                        refs=report_data(checked_path(root,code,report),paper,report,units)
                        write_json(repo/HANDOFF/'reports'/target,refs)
                        report_index[pid]={'file':target,'source_url':report['url']}
                        details['report_heading_targets']=len(refs['sections'])
            else:
                if not paper:
                    details['reason']='No verified public question paper and corresponding mark scheme pair.'
                elif row['year'] is None:
                    details['reason']='Specimen source, stimulus and part credit review remains open.'
                else:
                    details['reason']='November series acknowledgement and stimulus review remains open.'
            if paper:
                papers.append(paper)
            ledger.append(details)
        coverage[code]={'rows':ledger,'unlisted_sittings':inventory[code]['unlisted_sittings'],
                        'assessment_only':config['assessment_only']}
        write_json(repo/'data/papers'/f'{sid}.json',papers)
        print(code,sum(p['status']=='scored_candidate' for p in ledger),'scored candidate papers',
              sum(p['units'] for p in ledger),'parts',sum(p['marks'] for p in ledger),'marks')
    write_json(repo/HANDOFF/'registry-fragment.json',{'subjects':subjects,'packs':packs,'reports':report_index})
    write_json(repo/HANDOFF/'coverage.json',coverage)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,required=True)
    parser.add_argument('--repo',type=Path,default=Path.cwd())
    config=parser.parse_args()
    run(config.sources,config.repo)
