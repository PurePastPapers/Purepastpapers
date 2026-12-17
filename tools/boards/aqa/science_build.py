"""Audit released AQA science sources and stage reconciled papers for review.

Run from the repository root with python -m tools.boards.aqa.science_build.
Question topics are accepted only from the per-paper review file. The public
subject, pack and report indexes are maintained independently of this importer.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from hashlib import sha1, sha256
import json
from pathlib import Path
import re

import fitz

from . import science_layout, science_schemes
from tools.boards.aqa import answer_format, response_areas
from .science_render import render
from .science_reports import credits_from_report, report_sections
from .science_spec import spec_tree
from ..common.packs import ROOT, write_json, write_pack

SUBJECTS = ('aqabiology', 'aqachem', 'aqaphysics')
SOURCE_NAME = re.compile(r'^AQA-(\d{4})([1-3][A-Z]{0,2})-(?:W-)?(QP|MS|WRE|INS|SQP|SMS)'
                         r'(?:-(JUN|NOV)(\d{2}))?(?:-CR)?\.PDF$', re.I)
KIND = {'QP': 'question_paper', 'MS': 'mark_scheme', 'SQP': 'question_paper',
        'SMS': 'mark_scheme', 'WRE': 'examiner_report', 'INS': 'insert'}
MONTHS = {'JUN': ('June', 'JUNE'), 'NOV': ('November', 'NOVEMBER')}


def load_json(path):
    return json.loads(path.read_text())


def source_groups(directory, config):
    result = {}
    for record in load_json(directory / 'manifest.json')['records']:
        name = record['file_name']
        match = SOURCE_NAME.fullmatch(name)
        if not match:
            continue
        code, component, kind, month, year = match.groups()
        if code != config['spec_code'] or component not in config['components']:
            continue
        # Specimen papers remain separate from this released examination bank.
        if not month:
            continue
        year = 2000 + int(year)
        series, id_series = MONTHS[month]
        paper_id = f'AQA_{code}_{year}_{id_series}_{component.zfill(2)}'
        group = result.setdefault(paper_id, {'paper_id': paper_id, 'component': component,
                                             'series': series, 'year': year, 'documents': {}})
        file_path = directory / name
        edition_path = directory / record['publisher_sha1'] / name
        if edition_path.is_file():
            file_path = edition_path
        if not file_path.is_file() and Path(record.get('local_path') or '/nonexistent').is_file():
            file_path = Path(record['local_path'])
        source = {k:record[k] for k in ('file_name','url','publisher_sha1','publication_date')}
        if file_path.is_file():
            raw = file_path.read_bytes()
            if raw.startswith(b'%PDF-') and len(raw) == record['bytes'] and sha1(raw).hexdigest() == record['publisher_sha1']:
                source.update(sha256=sha256(raw).hexdigest(), local_path=str(file_path))
        editions = group['documents'].setdefault(KIND[kind], [])
        if not any(known['publisher_sha1'] == source['publisher_sha1'] for known in editions):
            editions.append(source)
    archive = ROOT / 'data/imports' / config['slug'] / 'archive-sources.json'
    if archive.is_file():
        for entry in load_json(archive)['papers']:
            group = result.setdefault(entry['paper_id'], {**entry, 'documents':{}})
            for kind, record in entry['documents'].items():
                # Keep archive evidence separate from the catalogue digest list. A
                # publisher edition wins if AQA republishes the original resource.
                if group['documents'].get(kind):
                    continue
                path = directory / 'archive' / record['file_name']
                if path.is_file() and sha256(path.read_bytes()).hexdigest() == record['sha256']:
                    group['documents'][kind] = [{**record, 'local_path':str(path)}]
    series_years = {(row['series'],row['year']) for row in result.values() if row['year'] >= config['first_year']}
    for series,year in series_years:
        for component in config['components']:
            pid = f"AQA_{config['spec_code']}_{year}_{series.upper()}_{component.zfill(2)}"
            result.setdefault(pid,{'paper_id':pid,'component':component,'series':series,'year':year,'documents':{}})
    return result


def documents_for(group):
    documents, blockers = {}, []
    for kind in ('question_paper', 'mark_scheme', 'examiner_report', 'insert'):
        editions = group['documents'].get(kind, [])
        verified = [edition for edition in editions if 'local_path' in edition]
        if len(verified) == 1:
            documents[kind] = verified[0]
        elif kind in ('question_paper', 'mark_scheme'):
            state = 'ambiguous verified editions' if verified else 'public catalogue file unavailable locally' if editions else 'no public catalogue entry'
            blockers.append(f'{kind}: {state}')
    return documents, blockers


def cover(path):
    with fitz.open(path) as doc:
        return ' '.join(doc[0].get_text().split())


def check_identity(group, documents, config):
    code, paper = config['spec_code'], group['component']
    component = f'{code}/{paper}'
    pattern = re.compile(r'(?<!\d)'+component+r'(?![A-Z0-9])', re.I)
    season = 'June|Summer' if group['series'] == 'June' else 'November|Autumn'
    series = re.compile(rf'(?:{season})\s+{group["year"]}', re.I)
    for kind in ('question_paper', 'mark_scheme'):
        text = cover(documents[kind]['local_path'])
        legacy_identity = (paper.isdecimal() and re.search(rf'\b{code}\b',text)
                           and re.search(rf'\bPaper\s+{paper}\b',text,re.I))
        # AQA's November 2020 and 2021 entries use the original summer booklets
        # and schemes. The catalogue series and edition digests are authoritative.
        prepared_for_june = group['year'] in (2020,2021) and group['series'] == 'November'
        compact_months = 'Jun' if group['series'] == 'June' else 'Nov|Aut'
        if prepared_for_june:
            compact_months += '|Jun'
        year_digits = str(group['year'])[-2:]
        compact_date = re.search(rf'\b(?:{compact_months}){year_digits}\b',text,re.I)
        original_summer = prepared_for_june and re.search(rf'June\s+{group["year"]}',text,re.I)
        if (not (pattern.search(text) or legacy_identity) or not (series.search(text) or compact_date or original_summer)
                or config['subject'].upper() not in text.upper()):
            raise ValueError(f'{kind} cover does not match {component} {group["series"]} {group["year"]}')


def unit_id(paper_id, label):
    return f'{paper_id}_Q{label.replace(".", "_")}' + ('_W' if '.' not in label else '')


def reviewed_regions(doc, coordinates):
    return [
        science_layout.source_region(doc, page-1, fitz.Rect(bounds))
        for page, bounds in coordinates
    ]


def assemble_pack(group, config, component, documents, units, schemes, tags, leaves, evidence_reviewed):
    pid, slug = group['paper_id'], config['slug']
    source, scheme = documents['question_paper'], documents['mark_scheme']
    assets, series, year = {}, group['series'], group['year']
    refs = {'subject_id':config['subject_id'], 'subject':config['subject'], 'board':'AQA',
            'level':'A-Level', 'spec_code':config['spec_code'], 'qualification_code':config['spec_code'],
            'series':series, 'year':year, 'is_as':False}
    route = {'route':component['route']} if component.get('route') else {}
    paper = {**refs, **route, 'paper_id':pid, 'paper_type':'real_past_paper',
             'paper_code':group['component'], 'official_paper_code':f"{config['spec_code']}/{group['component']}",
             'title':f"{series} {year} · AQA {config['spec_code']}/{group['component']}: {component['name']}",
             'total_marks':component['marks'], 'duration_minutes':component['duration'],
             'question_ids':[unit_id(pid,u['label']) for u in units],
             'official_source_url':source['url'], 'full_paper_pdf_url':source['url'],
             'full_mark_scheme_pdf_url':scheme['url'],
             'question_source_sha256':source['sha256'], 'scheme_source_sha256':scheme['sha256']}
    if config['spec_code'] == '7408' and group['component'].startswith('3'):
        paper.update(component_of='7408/3',
                     duration_note='Paper 3 is two hours in total: about 70 minutes for Section A and 50 minutes for one Section B option.')
    if report := documents.get('examiner_report'):
        paper['examiner_report_url'] = report['url']
    if insert := documents.get('insert'):
        paper['data_sheet_url'] = insert['url']
    if component.get('choice_marks'):
        paper.update(choice_groups=[[unit_id(pid,u['label']) for u in units if u['marks']==component['choice_marks']]],
                     choice_choose=[1])

    def crop(doc, regions, name):
        if name not in assets:
            assets[name] = render(doc, regions)
        return f'assets/{slug}/{pid}/{name}'

    records = []
    from_report = any(row.get('document_kind') == 'examiner_report' for row in schemes.values())
    report_doc = fitz.open(documents['examiner_report']['local_path']) if from_report else nullcontext()
    with fitz.open(source['local_path']) as qdoc, fitz.open(scheme['local_path']) as mdoc, report_doc as rdoc:
        for unit in units:
            label, marks = unit['label'], unit['marks']
            primary = tags[label]['topics']
            crossover = tags[label].get('prerequisites', [])
            point_ids = [leaves[code]['id'] for code in primary]
            level = 13 if marks == 25 else max(leaves[code]['introduced_year'] for code in primary)
            parent, _, part = label.partition('.')
            name = f'Q{label.replace(".", "_")}'
            mark_row = schemes[label]
            automatic_credit = mark_row.get('automatic_credit', False)
            mark_kind = mark_row.get('document_kind', 'mark_scheme')
            mark_source = documents[mark_kind]
            mark_doc = rdoc if mark_kind == 'examiner_report' else mdoc
            eligible = evidence_reviewed and not unit['removed'] and not tags[label].get('review_blocker')
            ctx = {'full_question_pdf_url':source['url']+f"#page={unit['page']}",
                   'full_scheme_pdf_url':scheme['url'], 'official_scheme_required':True}
            if unit['context_regions']:
                fingerprint = sha256(json.dumps(unit['context_regions']).encode()).hexdigest()[:16]
                ctx['stem_image_url'] = crop(qdoc,unit['context_regions'],f'CTX_{fingerprint}.webp')
            if insert:
                ctx['official_resources'] = [{'kind':'data_sheet', 'label':'Open the data booklet or insert issued with this paper (PDF)',
                                              'url':insert['url']}]
            if unit['removed']:
                ctx['required_stimulus_unavailable'] = 'The AQA public question paper omits required source material.'
            elif reason := tags[label].get('review_blocker'):
                ctx['required_stimulus_unavailable'] = reason
            provenance = {'review_status':'model_reviewed' if eligible else 'source_aligned', 'qualification_code':config['spec_code'],
                          'question_source_url':source['url']+f"#page={unit['page']}",
                          'scheme_source_url':mark_source['url']+f"#page={mark_row['regions'][0]['page']}",
                          'question_source_sha256':source['sha256'], 'scheme_source_sha256':mark_source['sha256'],
                          **({'scheme_document_kind':mark_kind} if mark_kind != 'mark_scheme' else {}),
                          'extraction_version':science_layout.VERSION, 'source_regions':unit['regions'],
                          'scheme_regions':mark_row['regions'], 'context_regions':unit['context_regions'],
                          'part_scheme_check':'printed_label_and_tariff_reconciled',
                          'original_parts':[label], 'printed_tariffs':[] if unit.get('tariff_basis') else [marks],
                          'tariff_basis':unit.get('tariff_basis','question_paper'), 'official_codes':primary,
                          'content_year_basis':'AS co-teaching content' if level==12 else 'A-level content',
                          'difficulty_basis':'Printed tariff estimate',
                          'context_basis':'Official question-paper crop with supporting source regions'}
            if eligible:
                provenance.update(reviewer_type='model', source_review='Source question and scheme crop audit with reviewed topic associations')
            records.append({**refs, **route, 'paper_id':pid, 'question_id':unit_id(pid,label),
                            'parent_question_id':f'{pid}_Q{parent}', 'question_number':str(int(parent)),
                            **({'part_label':label} if part else {}), 'marks':marks,
                            'source_type':'real_past_paper', 'subject_category':'STEM',
                            'component':group['component'], 'introduced_year':level,
                            'estimated_minutes':max(1,round(marks*component['duration']/component['marks'])),
                            'difficulty':'easy' if marks <= 2 else 'medium' if marks <= 4 else 'hard',
                            'extended_response':marks >= 6,
                            'primary_spec_points':point_ids,
                            'crossover_spec_points':[leaves[code]['id'] for code in crossover if code not in primary],
                            'preview_text':tags[label].get('preview',leaves[primary[0]]['title']),
                            'include_in_custom_pool':eligible and not automatic_credit,
                            'scheme_scope':'part' if part else 'full_question',
                            **({'response_type':'automatic_credit'} if automatic_credit else {}),
                            'scheme_question_number':label, 'context':ctx, 'provenance':provenance,
                            'depends_on_question_ids':[unit_id(pid,other) for other in unit['dependencies']],
                            'content':{'question_html':(
                                           f'<p>AQA awarded all {marks} marks for this question. Record full credit.</p>'
                                           if automatic_credit else ''), 'mark_scheme_html':'',
                                       'question_image_url':crop(qdoc,unit['regions'],f'{name}.webp'),
                                       'mark_scheme_image_url':crop(mark_doc,mark_row['regions'],f'{name}_scheme.webp')}})
        response_areas.apply(pid, records, assets, qdoc, mdoc)
    return paper, records, assets


def process(job):
    group, config, reviews, leaves = job
    pid = group['paper_id']
    component = config['components'][group['component']]
    documents, blockers = documents_for(group)
    key = {k:group[k] for k in ('paper_id','component','series','year')}
    evidence = {**key, 'documents':{kind:[{k:v for k,v in doc.items() if k!='local_path'} for doc in choices]
                                   for kind,choices in group['documents'].items()}}
    evidence['examiner_report_status'] = ('verified_source' if 'examiner_report' in documents else
                                          'not_recovered' if 'examiner_report' in group['documents'] else 'no_public_catalogue_entry')
    if blockers:
        return {**evidence, 'status':'source_gap', 'blockers':blockers}
    review = reviews.get(pid, {})
    tags = review.get('units', {})
    revision_matches = (review.get('question_sha256') == documents['question_paper']['sha256']
                        and review.get('scheme_sha256') == documents['mark_scheme']['sha256'])
    scheme_layout = review.get('scheme_layout', {}) if revision_matches else {}
    try:
        check_identity(group,documents,config)
        questions = science_layout.extract(documents['question_paper']['local_path'])
        units = questions['units']
        answer_format.apply(pid, documents["question_paper"]["sha256"], documents["mark_scheme"]["sha256"], units)
        schemes, errors = science_schemes.extract(
            documents['mark_scheme']['local_path'], units,
            aliases=scheme_layout.get('label_aliases'),
            alternative_rows=scheme_layout.get('alternative_full_mark_rows', []),
            pinned_rows=scheme_layout.get('reviewed_rows'),
            automatic_credits=scheme_layout.get('automatic_credit_rows'),
            inherited_question_rail_pages=scheme_layout.get('inherited_question_rail_pages', []),
        )
        if report_review := scheme_layout.get('credit_from_examiner_report'):
            awards = credits_from_report(documents.get('examiner_report'), report_review, units)
            missing_rows = {f'{label}: marking row missing' for label in awards}
            if not missing_rows <= set(errors):
                raise ValueError('Examiner report credit conflicts with a printed mark-scheme row')
            schemes.update(awards)
            errors = [error for error in errors if error not in missing_rows]
    except (OSError, ValueError, RuntimeError) as error:
        return {**evidence, 'status':'source_alignment_gap', 'blockers':[str(error)]}
    paper_marks = component['marks']
    printed_choices = [u for u in units if component.get('choice_marks') == u['marks']]
    total = sum(u['marks'] for u in units)
    reconciled = total - (component.get('choice_marks',0) if len(printed_choices)==2 else 0)
    evidence.update(unit_count=len(units), scheme_count=len(schemes),
                    printed_tariff_sum=sum(u['marks'] for u in units if not u.get('tariff_basis')),
                    effective_tariff_sum=reconciled, expected_marks=paper_marks,
                    unavailable_stimulus=[u['label'] for u in units if u['removed']])
    if questions['expected_marks'] != paper_marks or reconciled != paper_marks or (component.get('choice_marks') and len(printed_choices)!=2):
        blockers.append(f"Source tariffs {total} and cover {questions['expected_marks']} do not reconcile to {paper_marks} marks")
    blockers.extend(questions['issues'])
    blockers.extend(errors)
    unconfirmed = [u['label'] for u in units if u.get('tariff_basis') and not schemes.get(u['label'],{}).get('answer_key')]
    if unconfirmed:
        blockers.append('Missing a corresponding official answer key: ' + ', '.join(unconfirmed))
    missing_prompt = [u['label'] for u in units if not u['text'] or not u['regions']]
    if missing_prompt:
        blockers.append('Scored prompts missing: ' + ', '.join(missing_prompt))
    if blockers or not tags:
        # Keep proven individual alignments even when a whole older layout fails
        # reconciliation. These coordinates are review evidence, never scored cards.
        labels = Counter(unit['label'] for unit in units)
        evidence['aligned_units'] = [
            {'label': u['label'], 'marks': u['marks'], 'page': u['page'],
             'source_regions': u['regions'], 'context_regions': u['context_regions'],
             'scheme_regions': schemes[u['label']]['regions'], 'dependencies': u['dependencies'],
             'required_stimulus_unavailable': u['removed']}
            for u in units if labels[u['label']] == 1 and u['label'] in schemes
            and u['text'] and u['regions']
        ]
    if blockers:
        return {**evidence, 'status':'source_alignment_gap', 'blockers':blockers}
    if not tags:
        return {**evidence, 'status':'topic_review_required'}
    if not revision_matches:
        return {**evidence, 'status':'review_revision_mismatch'}
    unit_labels = {u['label'] for u in units}
    if set(tags)!=unit_labels or any(not value.get('topics') or not set(value['topics']+value.get('prerequisites',[])) <= leaves.keys()
                                     for value in tags.values()):
        return {**evidence, 'status':'topic_review_incomplete', 'unreviewed_labels':sorted(unit_labels-tags.keys())}
    # Coordinates below are supplemental evidence from the exact publisher revision
    # pinned by the source hashes above.
    with (fitz.open(documents['question_paper']['local_path']) as question_pdf,
          fitz.open(documents['mark_scheme']['local_path']) as scheme_pdf):
        seen = set()
        for unit in units:
            review_unit = tags[unit['label']]
            for field, replacement, additional in (
                ('regions', 'replace_question_regions', 'additional_question_regions'),
                ('context_regions', 'replace_context', 'additional_context'),
            ):
                regions = unit[field]
                if replacement in review_unit:
                    regions = reviewed_regions(question_pdf, review_unit[replacement])
                if corrections := review_unit.get(additional):
                    regions = science_layout.merge_regions(regions + reviewed_regions(question_pdf, corrections))
                unit[field] = regions
            if (review_unit.get('independent_of_removed_stimulus') is True
                    and review_unit.get('replace_context') and not science_layout.REMOVED.search(unit['text'])):
                unit['removed'] = False
            if continuation := review_unit.get('additional_scheme_regions'):
                mark_row = schemes[unit['label']]
                mark_row['regions'] = science_layout.merge_regions(
                    mark_row['regions'] + reviewed_regions(scheme_pdf, continuation),
                )
            excluded = set(review_unit.get('exclude_dependencies', []))
            detected = [label for label in unit['dependencies'] if label not in excluded]
            dependencies = list(dict.fromkeys(detected + review_unit.get('required_previous_parts', [])))
            if not set(dependencies) <= seen:
                raise ValueError(f"{pid} {unit['label']}: dependency does not name a previous scored part")
            unit['dependencies'] = dependencies
            seen.add(unit['label'])
    paper, records, assets = assemble_pack(group,config,component,documents,units,schemes,tags,leaves,
                                           review.get('evidence_reviewed') is True)
    pack = write_pack(config['slug'],paper,records,assets)
    if report := documents.get('examiner_report'):
        try:
            summary = report_sections(report['local_path'],report,paper,units,review.get('examiner_report'))
        except ValueError as error:
            evidence['examiner_report_status'] = str(error)
        else:
            path = Path(config['slug']) / f'{pid}.json'
            write_json(ROOT / 'data/imports' / config['slug'] / 'reports' / path.name,summary)
            evidence['examiner_report_sections'] = len(summary['sections'])
            evidence['examiner_report_file'] = str(path)
    return {**evidence, 'status':'staged_source_aligned', 'pack':pack['file'],
            'reviewed_units':sum(q['include_in_custom_pool'] for q in records)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,required=True)
    parser.add_argument('--specs',type=Path,required=True)
    parser.add_argument('--subject',choices=SUBJECTS,action='append')
    parser.add_argument('--paper',action='append',help='only audit the named paper ID')
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    for slug in args.subject or SUBJECTS:
        config = load_json(ROOT / 'tools' / slug / 'config.json')
        code, sid = config['spec_code'], config['subject_id']
        data = ROOT / 'data'
        directory = data / 'imports' / slug
        spec, leaves = spec_tree(args.specs / f'{code}-spec.pdf',config)
        write_json(data / 'specs' / f'{sid}.json',spec)
        subject = {k:config[k] for k in ('subject_id','subject','spec_code','spec_notes','sp_prefix','official_url')}
        subject.update(level='A-Level', board='AQA', subject_category='STEM', category_group='stem',
                       grade_scheme='alevel', id_stem=f'AQA_{code}', content_year_source='introduced_year',
                       has_written_exam=True, has_catalogue=True, practice_modes=['individual','timed_test'])
        write_json(directory / 'subject.json',subject)
        for kind in ('papers','questions'):
            base = data / kind / f'{sid}.json'
            if not base.exists():
                write_json(base,[])
        review_path = ROOT / 'tools' / slug / 'topic-reviews.json'
        reviews = load_json(review_path) if review_path.exists() else {}
        groups = source_groups(args.sources / code,config)
        jobs = [(group,config,reviews,leaves) for pid,group in sorted(groups.items()) if not args.paper or pid in args.paper]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(process,jobs))
        audit = directory / 'alignment.json'
        previous = load_json(audit)['papers'] if args.paper and audit.is_file() else {}
        previous.update({row['paper_id']:row for row in results})
        write_json(audit,{'subject_id':sid,'extractor_version':science_layout.VERSION,
                          'release_status':'pending_review','papers':dict(sorted(previous.items()))})
        for status in sorted({row['status'] for row in results}):
            print(f"{slug}: {sum(row['status']==status for row in results)} {status}",flush=True)


if __name__ == '__main__':
    main()
