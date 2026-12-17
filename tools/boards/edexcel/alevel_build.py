#!/usr/bin/env python3
"""Build Edexcel A-level practice banks (9CH0, 9BI0, 9PS0, 9ST0, 9FR0, 9GN0, 9MU0) from
the public question papers and mark schemes found by alevel_discover.py.

One scored unit per printed question ("(Total for Question N = M marks)"), shown as the
source pixels of the question and of its own mark-scheme rows. A paper becomes practice
only when its mark scheme is public and indexes the question; questions that need exam
audio (listening sections, music listening) are left out and the paper keeps its PDF
links. Topics are suggested from the question text against the specification topics in
alevel_specs.py; untagged questions fall back to their paper's component topic.
Also writes data/papers, data/specs, data/questions and the subject records, and the
9FA0 Fine Art practical record (no written exam).
Usage: alevel_build.py --sources DIR [--only 9CH0 ...]
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'common'))
import alevel_extract as X  # noqa: E402
from language_paper_one import apply_written_sections, verify_written_sections  # noqa: E402
from music_essays import apply_essay  # noqa: E402
from alevel_assessments import reviewed_assessment, label_assessment, verify_assessment  # noqa: E402
from alevel_works import reviewed_works, label_work, select_works  # noqa: E402
from alevel_specs import SPECS, ART, AUDIO, PEARSON  # noqa: E402
from packs import write_pack, write_json  # noqa: E402

DATA = ROOT / 'data'
REUSE = '--reuse' in sys.argv
DISCOVERY = DATA / 'imports' / 'edexcel-alevel' / 'discovery.json'
MATERIALS = '.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials'


def points(code):
    spec = SPECS[code]
    return [(f'EDX_{code}_{pid}', title, kw.lower().split()) for _, rows in spec['sections'] for pid, title, kw in rows]


def spec_tree(code):
    spec = SPECS[code]
    sections = []
    for si, (title, rows) in enumerate(spec['sections'], 1):
        topics = [{'id': f'EDX_{code}_T{pid}', 'code': pid, 'title': t,
                   'points': [{'id': f'EDX_{code}_{pid}', 'code': pid, 'title': t}]} for pid, t, _ in rows]
        sections.append({'id': f'EDX_{code}_S{si}', 'code': str(si), 'title': title, 'topics': topics})
    if spec.get('reviewed_topics'):
        topics = [
            {'id': f'EDX_{code}_B_T{number}', 'code': str(number), 'title': title,
             'points': [{'id': f'EDX_{code}_B_{number}', 'code': str(number), 'title': title}]}
            for number, title in enumerate(spec['reviewed_topics'], 1)
        ]
        sections.append({'id': f'EDX_{code}_B_S1', 'code': '', 'title': 'Biology B specification topics', 'topics': topics})
    return {'subject_id': spec['sid'], 'title': f"Pearson Edexcel A level {spec['subject']} ({code})",
            'source_url': spec.get('specification_pdf', PEARSON + spec['page'] + '.html'), 'sections': sections}


def tag(code, comp, number, text, section):
    text = ' ' + re.sub(r'\s+', ' ', text.lower()) + ' '
    pts = points(code)
    if code in ('9FR0', '9GN0'):
        if comp == '02':
            return [f'EDX_{code}_TRANS_TL' if number == 1 else f'EDX_{code}_{"FILM" if section == "C" else "LIT"}']
        return [f'EDX_{code}_TRANS_EN' if re.search(r'translat|traduisez|übersetzen', text) and section == 'C' else f'EDX_{code}_READ']
    if code == '9PS0' and comp == '02' and section in ('CRIM', 'CHILD', 'HEALTH', 'CLIN'):
        return [f'EDX_9PS0_{section}']
    scores = []
    for pid, _, kws in pts:
        hits = sum(text.count(' ' + k) + text.count(k + ' ') for k in kws if len(k) > 3)
        phrases = re.findall(r'[a-z0-9\-]+(?: [a-z0-9\-]+)+', ' '.join(kws))
        if hits:
            scores.append((hits, pid))
    scores.sort(reverse=True)
    chosen = [pid for s, pid in scores[:3] if s >= max(2, scores[0][0] * 0.5)] if scores else []
    if not chosen:
        fallback = {'9PS0': {'01': 'EDX_9PS0_SOC', '02': 'EDX_9PS0_CLIN', '03': 'EDX_9PS0_RM'}}.get(code, {}).get(comp)
        chosen = [fallback or (scores[0][1] if scores else pts[0][0])]
    return chosen


def section_of(code, comp, text, current):
    if code in ('9FR0', '9GN0'):
        m = re.findall(r'SECTION\s*([ABC])\b', text)
        return m[-1] if m else current
    if code == '9PS0' and comp == '02':
        m = re.findall(r'OPTION\s*\d\s*:\s*(CRIMINOLOGICAL|CHILD|HEALTH)', text, re.I)
        if m:
            return {'criminological': 'CRIM', 'child': 'CHILD', 'health': 'HEALTH'}[m[-1].lower()]
        if re.search(r'SECTION\s*A\s*:?\s*CLINICAL', text, re.I):
            return 'CLIN'
        if re.search(r'CRIMINOLOGICAL PSYCHOLOGY', text):
            return 'CRIM'
    return current


def cover_facts(cover, qp_path):
    t = re.search(r'Time:\s*(\d+)\s*hours?(?:\s*(\d+)\s*minutes)?', cover)
    minutes = int(t.group(1)) * 60 + int(t.group(2) or 0) if t else None
    total = None
    try:
        import pdfplumber
        with pdfplumber.open(qp_path) as d:
            for p in reversed(d.pages[-4:]):
                m = re.search(r'TOTAL\s+FOR\s+PAPER\s*(?:=|IS)\s*(\d+)\s*MARKS', p.extract_text() or '', re.I)
                if m:
                    total = int(m.group(1)); break
    except Exception:
        pass
    return minutes, total


def difficulty(marks, rank, count):
    pos = rank / max(1, count - 1)
    score = pos + (0.35 if marks >= 12 else 0.15 if marks >= 6 else 0)
    return 'easy' if score < 0.45 else 'medium' if score < 0.95 else 'hard'


def preview(text):
    t = re.sub(r'\b(DO NOT WRITE IN THIS AREA|Answer ALL questions\.?|Write your answers in the spaces provided\.?)', ' ', text)
    t = re.sub(r'TOTAL FOR SECTION [A-D] = \d+ MARKS|SECTION [A-D]\b[^.]*?(?=\d)', ' ', t)
    t = re.sub(r'^\W*\d+\s+', '', re.sub(r'\s+', ' ', t).strip())
    t = re.sub(r'\s*\(\d+\)\s*', ' ', t)
    return (t[:110].rsplit(' ', 1)[0] + '…') if len(t) > 110 else t


def reviewed_topic_tags(code, references):
    topics = (reference.split('.', 1)[0] for reference in references)
    return [f'EDX_{code}_B_{topic}' for topic in dict.fromkeys(topics)]


def build_paper(code, rec, src, year_label):
    spec = SPECS[code]
    comp, year = rec['component'], rec['year']
    series = rec['series']
    pid = f"EDX_{code}_{year}_{series.upper()}_{comp}"
    name, default_total, default_minutes = spec['papers'][comp]
    qp_url, ms_url = rec['question_paper'].get('url'), rec['mark_scheme'].get('url')
    paper = {'paper_id': pid, 'paper_type': 'real_past_paper', 'subject_id': spec['sid'], 'board': 'Edexcel', 'level': 'A-Level',
             'subject': spec['subject'], 'spec_code': code, 'year': year, 'series': series, 'paper_code': comp,
             'tier': None, 'title': f'{series} {year} · {name}', 'total_marks': default_total, 'duration_minutes': default_minutes,
             'qualification_code': code, 'is_as': False, 'is_official_sample': False, 'question_ids': [],
             'full_paper_pdf_url': qp_url, 'full_mark_scheme_pdf_url': ms_url,
             'official_source_url': PEARSON + spec['page'] + MATERIALS}
    if rec.get('examiner_report', {}).get('url'):
        paper['examiner_report_url'] = rec['examiner_report']['url']
    local = lambda u: src / u.rsplit('/', 1)[1].lower()
    packed = DATA / 'packs' / spec['slug'] / f'{pid}.json'
    if REUSE and packed.exists() and code != '9MU0':
        pack = json.loads(packed.read_text())
        return pack['papers'][0], {'file': f"{spec['slug']}/{pid}.json", 'subject_id': spec['sid']}, 'reused'
    if not qp_url or not local(qp_url).exists():
        return paper, None, 'no question paper'
    works = reviewed_works(paper, local(qp_url), local(ms_url)) if ms_url else None
    assessment = None
    if works:
        qs, regions, edition = works
    else:
        qs, cover = X.questions(local(qp_url))
        minutes, total = cover_facts(cover, local(qp_url))
        paper['duration_minutes'] = minutes or default_minutes
        paper['total_marks'] = total or default_total
        if not ms_url or not local(ms_url).exists():
            return paper, None, 'no public mark scheme'
        if not qs:
            return paper, None, 'no question totals found'
        assessment = reviewed_assessment(paper, qs, local(qp_url), local(ms_url))
        if assessment:
            regions = {int(k): row['ms'] for k, row in assessment['questions'].items()}
        else:
            regions = X.scheme(local(ms_url), [q['number'] for q in qs], paper_id=pid)
    written = apply_written_sections(paper, qs, regions, local(qp_url), local(ms_url))
    essay = apply_essay(paper, qs, regions, local(qp_url), local(ms_url))
    reviewed_scheme = X.SCHEME_REGION_REVIEWS.get(pid, {}).get('questions', {})
    qr, sr = X.Renderer(local(qp_url)), X.Renderer(local(ms_url))
    units, assets, section, groups = [], {}, None, {}
    prefix = f"assets/{spec['slug']}/{pid}/"
    usable = [q for q in qs if q['regions']]
    for rank, q in enumerate(usable):
        if written and q['number'] < 5:
            continue
        section = q['section'] if 'section' in q else section_of(code, comp, q['text'], section)
        if code == '9MU0' and (q is not usable[-1] or q['marks'] < 30 or re.search(r'unfamiliar', q['text'], re.I)):
            continue  # Section A and the unfamiliar-piece essay need the exam audio
        # A psychology scenario can say 'listen to staff' and a statistics
        # question can describe a laughter track. Neither needs a recording.
        if (not written and code in ('9FR0', '9GN0', '9MU0') and re.search(AUDIO, q['text'])) or (
                code in ('9FR0', '9GN0') and comp == '01' and section in (None, 'A')):
            continue
        if q['number'] not in regions:
            continue
        n = q['number']
        qid = f'{pid}_Q{n:02d}'
        hold = spec.get('image_rights_holds', {}).get(pid, {}).get(n)
        topic_review = spec.get('question_topic_reviews', {}).get(pid, {}).get(str(n))
        if topic_review and hold:
            raise ValueError(f'A held question has a verified topic mapping: {qid}')
        if topic_review:
            tags = reviewed_topic_tags(code, topic_review)
            topic_basis = spec['reviewed_topic_basis']
        else:
            tags = tag(code, comp, n, q['text'], section)
            topic_basis = ('paper section' if code in ('9FR0', '9GN0') else
                           spec.get('topic_basis', 'keyword match against specification topic headings'))
        rate = paper['duration_minutes'] / max(1, paper['total_marks'])
        unit = {
            'question_id': f'{qid}_U01', 'parent_question_id': qid, 'source_type': 'real_past_paper', 'is_sample': False,
            'paper_id': pid, 'subject_id': spec['sid'], 'board': 'Edexcel', 'level': 'A-Level', 'subject': spec['subject'],
            'spec_code': code, 'qualification_code': code, 'is_as': False, 'is_official_sample': False,
            'subject_category': spec['category'], 'year': year, 'series': series, 'component': comp,
            'question_number': str(n), 'marks': q['marks'], 'estimated_minutes': max(1, round(q['marks'] * rate)),
            'difficulty': difficulty(q['marks'], rank, len(usable)),
            'primary_spec_points': tags, 'crossover_spec_points': [], 'preview_text': preview(q['text']),
            'include_in_custom_pool': True,
            'content': {'question_html': '', 'question_image_url': f'{prefix}Q{n:02d}_full.webp',
                        'mark_scheme_html': '', 'mark_scheme_image_url': f'{prefix}Q{n:02d}_scheme.webp'},
            'scheme_scope': 'full_question', 'scheme_question_number': str(n), 'context': {},
            'provenance': {'review_status': 'machine_extracted', 'reviewer_type': 'script',
                           'question_source_url': qp_url, 'scheme_source_url': ms_url,
                           'source_regions': q['regions'], 'scheme_regions': regions[n],
                           'topic_basis': topic_basis,
                           'difficulty_basis': 'position in paper and tariff (estimate)'},
            'question_type': 'extended_response' if q['marks'] >= 12 else 'structured',
        }
        if written:
            unit['estimated_minutes'] = q['minutes']
        if essay:
            unit['practice_work_options'] = essay
            unit['preview_text'] = 'Choose one essay on ' + ', '.join(x['title'].split(' · ')[0] for x in essay) + '.'
        if assessment:
            label_assessment(unit, assessment)
        if works:
            label_work(unit, q, edition)
        elif section in ('B', 'C') and code in ('9FR0', '9GN0') and comp == '02' or section in ('CRIM', 'CHILD', 'HEALTH'):
            groups.setdefault(section, []).append(unit['question_id'])
        if topic_review:
            unit['spec_tag_review'] = {'source_url': spec['specification_pdf'], 'references': topic_review}
        if hold:
            page, reason = hold
            del unit['content']['question_image_url']
            unit['include_in_custom_pool'] = False
            unit['context'].update(required_stimulus_unavailable=reason, official_resources=[{
                'kind': 'question_pdf', 'label': f'Open Question {n} in the official Pearson paper (PDF)',
                'url': f'{qp_url}#page={page}',
            }])
        try:
            mark = sr.crop(regions[n], preserve_color=str(n) in reviewed_scheme)
            if not hold:
                assets[f'Q{n:02d}_full.webp'] = qr.crop(q['regions'])
        except ValueError:
            if assessment or works or written or essay:
                raise
            continue
        assets[f'Q{n:02d}_scheme.webp'] = mark
        units.append(unit)
    if written:
        verify_written_sections(paper, units)
    if not units:
        return paper, None, 'no unit without audio and with an indexed scheme'
    paper['question_ids'] = [u['question_id'] for u in units]
    if works:
        select_works(paper, units)
    elif groups:
        if code == '9PS0':
            paper['choice_groups'] = [[groups[k] for k in ('CRIM', 'CHILD', 'HEALTH') if k in groups]]
        else:
            paper['choice_groups'] = [groups[k] for k in ('B', 'C') if k in groups]
    if assessment:
        verify_assessment(paper, units, assessment)
    entry = write_pack(spec['slug'], paper, units, assets)
    marks = sum(u['marks'] for u in units)
    return paper, entry, f'{len(units)}/{len(qs)} questions, {marks} marks'


def subject_record(code):
    spec = SPECS[code]
    return {'subject_id': spec['sid'], 'level': 'A-Level', 'subject': spec['subject'], 'board': 'Edexcel', 'spec_code': code,
            'spec_notes': spec['notes'], 'subject_category': spec['category'], 'sp_prefix': f'EDX_{code}', 'id_stem': f'EDX_{code}',
            'extra_hard': False, 'official_url': PEARSON + spec['page'] + MATERIALS, 'category_group': spec['group'],
            'practice_modes': ['timed_test', 'individual'], 'grade_scheme': 'alevel', 'has_written_exam': True, 'has_catalogue': True,
            'qualifications': [{'code': code, 'label': 'A-Level'}]}


def art_record():
    base = 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Art%20and%20Design/2015/'
    return {'subject_id': ART['sid'], 'level': 'A-Level', 'subject': ART['subject'], 'board': 'Edexcel', 'spec_code': ART['code'],
            'spec_notes': 'Fine Art · Personal Investigation (60%) and Externally Set Assignment (40%)', 'subject_category': 'Creative',
            'sp_prefix': 'EDX_9FA0', 'id_stem': 'EDX_9FA0', 'official_url': PEARSON + ART['page'] + '.coursematerials.html',
            'category_group': 'arts', 'practice_modes': [], 'grade_scheme': 'alevel', 'has_written_exam': False, 'extra_hard': False,
            'has_catalogue': False,
            'no_written_exam': 'Component 1 (Personal Investigation, including a 1,000-word minimum personal study) and Component 2 '
                               '(Externally Set Assignment, with a 15-hour supervised period) are marked by your centre and moderated by Pearson.',
            'assessment_references': ART.get('references', [])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--only', nargs='*')
    p.add_argument('--reuse', action='store_true')
    a = p.parse_args()
    disc = json.loads(DISCOVERY.read_text())
    registry = json.loads((DATA / 'subjects.json').read_text())
    at = {r['subject_id']: i for i, r in enumerate(registry)}
    index_path = DATA / 'packs' / 'index.json'
    index = json.loads(index_path.read_text())
    report = {}
    for code, spec in SPECS.items():
        if a.only and code not in a.only:
            continue
        papers, entries = [], []
        for key, rec in sorted(disc.items(), key=lambda kv: (kv[1]['year'], kv[1]['component'])):
            if rec['spec'] != code or not rec['question_paper'].get('url'):
                continue
            paper, entry, note = build_paper(code, rec, a.sources, None)
            print(code, paper['paper_id'], note, flush=True)
            report[paper['paper_id']] = note
            if entry:
                entries.append(entry)
                paper = {**paper, 'question_ids': []}  # the pack carries them
            else:
                paper['resources_only'] = True
            papers.append(paper)
        write_json(DATA / 'papers' / f"{spec['sid']}.json", papers)
        q = DATA / 'questions' / f"{spec['sid']}.json"
        if not q.exists():
            q.write_text('[]\n')
        write_json(DATA / 'specs' / f"{spec['sid']}.json", spec_tree(code))
        rec = subject_record(code)
        if spec['sid'] in at:
            registry[at[spec['sid']]] = {**registry[at[spec['sid']]], **rec}
        else:
            at[spec['sid']] = len(registry); registry.append(rec)
        keep = [e for e in index['packs'] if e.get('subject_id') != spec['sid']]
        index['packs'] = keep + entries
    if not a.only or '9FA0' in a.only:
        rec = art_record()
        if ART['sid'] in at:
            registry[at[ART['sid']]] = rec
        else:
            registry.append(rec)
        for name, value in (('papers', []), ('questions', [])):
            path = DATA / name / f"{ART['sid']}.json"
            if not path.exists():
                path.write_text('[]\n')
        write_json(DATA / 'specs' / f"{ART['sid']}.json", {
            'subject_id': ART['sid'], 'title': 'Pearson Edexcel A level Art and Design: Fine Art (9FA0)',
            'source_url': PEARSON + ART['page'] + '.html',
            'sections': [{'id': 'EDX_9FA0_NEA', 'code': '', 'title': 'Non-exam assessment', 'topics': [
                {'id': 'EDX_9FA0_COMPONENTS', 'code': '', 'title': 'Components', 'points': [
                    {'id': 'EDX_9FA0_C1', 'code': '1', 'title': 'Personal Investigation'},
                    {'id': 'EDX_9FA0_C2', 'code': '2', 'title': 'Externally Set Assignment'}]}]}]})
    write_json(DATA / 'subjects.json', registry)
    write_json(index_path, index)
    write_json(DATA / 'imports' / 'edexcel-alevel' / 'build-report.json', report)


if __name__ == '__main__':
    main()
