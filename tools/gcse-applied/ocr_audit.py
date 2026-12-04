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
# OCR titles the single question 16 as 16(a) in this scheme. In the same
# scheme, 19(a) prints as 19 immediately before the explicit 19(b) row.
LABEL_ALIASES = {
    ('b7cbdf8fe1a344fae9cf34a1db5ab452054d3af68db894a9af9fff9105bab5c5',
     '4fc9eb34302131bf606807e4833ecb893231458de55e67da8bfef11e8c858cb8'): {'16(a)':'16','19':'19(a)'},
}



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
        fingerprints = (docs['question_paper']['sha256'],docs['mark_scheme']['sha256'])
        aliases = LABEL_ALIASES.get(fingerprints,{})
        sections, issues, discrepancies = marking_tables(source_path(root,docs['mark_scheme']),docs['mark_scheme'],units,aliases=aliases)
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
                  'expected_caps':{unit['label']:unit['marks'] for unit in units},
                  'scheme_cap_evidence':{
                      label:{'marks':match['marks'],'pdf_page':match['cap_page'],
                             'printed_label':match['scheme_label'],'basis':match['basis']}
                      for unit in units
                      if (label:=unit['label']) and (match:=sections.get(label)) and match['marks']==unit['marks']},
                  'scheme_issues':issues,
                  'tariff_discrepancies':{
                      unit['label']:{'question_marks':unit['marks'],'question_page':unit['tariff']['page'],
                                     **discrepancies[unit['label']]}
                      for unit in units if unit['label'] in discrepancies},
                  'report_part_pages':{label:sorted(pages) for label,pages in reported.items()},
                  'report_status':'verified_heading_targets' if reported else (
                      'paper_level_only' if 'examiner_report' in docs else 'no_public_report_listed')}
        if aliases:
            result['verified_label_aliases'] = aliases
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
