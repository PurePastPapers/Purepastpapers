"""Record J203 source alignment and examiner-report page targets without reproducing content."""
import argparse
import hashlib
import json
from pathlib import Path

from inventory import QUALIFICATIONS
from ocr import marking_tables, questions
from reports import report_data
from tools.boards.common.packs import write_json

IMPORT = Path('data/imports/gcse-applied')


def source_path(root, doc):
    path = root / 'J203' / doc['file_name']
    if hashlib.sha256(path.read_bytes()).hexdigest() != doc['sha256']:
        raise ValueError(f"{doc['file_name']}: source fingerprint differs")
    return path


def run(root, repo):
    inventory = json.loads((repo/IMPORT/'source-inventory.json').read_text())['J203']
    sid = QUALIFICATIONS['J203']['subject_id']
    output = {}
    for paper in inventory['papers']:
        docs = paper['documents']
        units, unmatched = questions(source_path(root,docs['question_paper']),paper)
        sections, issues = marking_tables(source_path(root,docs['mark_scheme']),docs['mark_scheme'],units)
        reported = {}
        if report := docs.get('examiner_report'):
            details = report_data(source_path(root,report),{**paper,'subject_id':sid},report,units)
            for section in details['sections']:
                targets = [target.get('part',target['q']) for target in section['targets']]
                for label in targets:
                    reported.setdefault(label,set()).update(section['pages'])
        printed = sum(unit['marks'] for unit in units)
        result = {'scored_units_detected':len(units),'printed_marks_detected':printed,
                  'official_marks':paper['marks'],'unresolved_question_labels':unmatched,
                  'scheme_caps_matched':sum(sections.get(unit['label'],{}).get('marks')==unit['marks'] for unit in units),
                  'scheme_issues':issues,'report_part_pages':{label:sorted(pages) for label,pages in reported.items()},
                  'report_status':'verified_heading_targets' if reported else (
                      'paper_level_only' if 'examiner_report' in docs else 'no_public_report_listed')}
        if corrections := docs.get('erratum'):
            result['correction'] = {'part':'14(d)','printed_marks':3,'official_link':corrections['url'],
                                    'hold_reason':'The source was corrected after the exam and the official scheme gives automatic full credit.'}
        output[paper['paper_id']] = result
        print(paper['paper_id'],len(units),'units,',printed,'marks,',result['scheme_caps_matched'],
              'scheme caps,',len(result['report_part_pages']),'report page targets')
    write_json(repo/IMPORT/'ocr-structural-audit.json',output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',required=True,type=Path)
    parser.add_argument('--repo',default=Path.cwd(),type=Path)
    args = parser.parse_args()
    run(args.sources,args.repo)
