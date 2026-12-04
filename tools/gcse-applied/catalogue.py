"""Build assessment-resource catalogue entries, with no scored content or reproduced sources."""
import argparse
import json
from pathlib import Path

from inventory import QUALIFICATIONS, HERE
from tools.boards.common.packs import write_json

TOPICS = json.loads((HERE / 'topics.json').read_text())
IMPORT = Path('data/imports/gcse-applied')


def registration(code, config):
    sid = config['subject_id']
    return {'subject_id':sid,'subject':config['subject'],'level':'GCSE','board':config['board'],
            'spec_code':code,'spec_notes':config['spec_notes'],'subject_category':config['subject_category'],
            'sp_prefix':sid.rsplit('_',1)[0],'id_stem':f"{config['board']}_{code}",
            'official_url':config['assessment_url'],'category_group':config['category_group'],
            'practice_modes':[],'grade_scheme':'gcse','has_written_exam':True,'extra_hard':False,
            'has_catalogue':True}


def spec_tree(code, config, subject):
    prefix = subject['sp_prefix']
    topics = [{'id':f'{prefix}_{node}','code':node,'title':title,
               'points':[{'id':f'{prefix}_{node}.{n}','code':f'{node}.{n}','title':name}
                         for n,name in enumerate(details,1)]}
              for node,title,details in TOPICS[code]]
    return {'subject_id':subject['subject_id'],'title':f"{subject['board']} GCSE {subject['subject']} ({code})",
            'source_url':config['spec_url'],'sections':[{'id':f'{prefix}_WRITTEN','code':'',
            'title':'Written assessment content','topics':topics}]}


def official_pdf(document):
    if not document or document['availability'] != 'verified_public_pdf':
        return None
    url = document['url']
    return url+f"#page={document['cover_page']}" if document.get('cover_page',1)>1 else url


def paper_record(row, subject):
    docs = row['documents']
    question, scheme, report = (docs.get(key) for key in ('question_paper','mark_scheme','examiner_report'))
    question_url, scheme_url = official_pdf(question), official_pdf(scheme)
    if not question_url or not scheme_url:
        return None
    sample = row['year'] is None
    sitting = f"{row['series']} {row['year']}" if not sample else 'Official specimen'
    entry = {k:subject[k] for k in ('subject_id','subject','board','level','spec_code')}
    entry.update(paper_id=row['paper_id'],is_as=False,paper_type='real_past_paper',
                 qualification_code=subject['spec_code'],paper_code=row['component'],
                 official_paper_code=row['official_paper_code'],title=f"{sitting} · {row['title']}",
                 total_marks=row['marks'],duration_minutes=row['minutes'],year=row['year'],
                 series=row['series'],is_official_sample=sample,is_sample=False,
                 question_ids=[],catalogue_verified=True,resources_only=True,
                 official_source_url=question['url'],full_paper_pdf_url=question_url,
                 full_mark_scheme_pdf_url=scheme_url,question_source_sha256=question['sha256'],
                 scheme_source_sha256=scheme['sha256'])
    if url := official_pdf(report):
        entry['examiner_report_url'] = url
    if erratum := docs.get('erratum'):
        if url := official_pdf(erratum):
            entry['assessment_resources'] = [{'kind':'erratum','label':'Official correction to Question 14(d) (PDF)',
                                               'url':url}]
    return entry


def run(repo):
    source = json.loads((repo / IMPORT / 'source-inventory.json').read_text())
    registrations, coverage = [], {}
    for code, config in QUALIFICATIONS.items():
        subject = registration(code,config)
        registrations.append(subject)
        sid = subject['subject_id']
        papers, records = [], []
        for row in source[code]['papers']:
            entry = paper_record(row,subject)
            # An unpaired public scheme remains discoverable through the source inventory.
            if entry:
                papers.append(entry)
            records.append({'paper_id':row['paper_id'],'series':row['series'],'year':row['year'],
                            'component':row['component'],'untiered':True,'options':[],
                            'status':'verified_pdf_pair' if entry else 'verified_pair_unavailable',
                            'scored_bank':'held_pending_publishing_permission_and_source_qa',
                            'scored_units':0,'available_marks':0,
                            'report_status':('verified_publisher_pdf' if entry and entry.get('examiner_report_url')
                                             else 'specimen' if row['year'] is None
                                             else 'not_listed_in_public_catalogue' if 'examiner_report' in row['unavailable']
                                             else 'verified_report_link_not_available'),
                            'verified_roles':[kind for kind,doc in row['documents'].items()
                                              if doc['availability']=='verified_public_pdf'],
                            'unavailable_roles':row['unavailable']})
        write_json(repo/'data/specs'/f'{sid}.json',spec_tree(code,config,subject))
        write_json(repo/'data/papers'/f'{sid}.json',papers)
        write_json(repo/'data/questions'/f'{sid}.json',[])
        coverage[code] = {'subject_id':sid,'papers':records,'unlisted_sittings':source[code]['unlisted_sittings'],
                          'assessment_only':config['assessment_only']}
        print(code,len(papers),'verified PDF pairs,',sum(p['is_official_sample'] for p in papers),
              'specimens,',len(records)-len(papers),'unpaired or awaiting cover verification')
    write_json(repo/IMPORT/'registry-fragment.json',{'subjects':registrations,'packs':[],'reports':{}})
    write_json(repo/IMPORT/'coverage.json',coverage)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path.cwd())
    run(parser.parse_args().repo)
