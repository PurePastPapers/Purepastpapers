#!/usr/bin/env python3
"""Register Cambridge International and OxfordAQA subjects as past-paper catalogues (9 Dec 2026).

Cambridge IGCSE French (0520), Cambridge IGCSE Drama (0411), OxfordAQA International GCSE English
Language (9270) and English Literature (9275). These boards make only a few papers public:
Cambridge's syllabus pages list the June 2024 series and specimen papers (the rest are on the
School Support Hub, behind a login); OxfordAQA's page lists November 2021 English Language Paper 1.
Every public question paper is listed with its mark scheme; tools/intlcatalogue/build_banks.py then
splits all but the French Listening papers into Practice questions. Nothing behind a login is used. Specs are the syllabus's own skill areas and topic areas.

Writes data/specs/<id>.json, data/papers/<id>.json, data/questions/<id>.json ([]), and
data/imports/intlcatalogue/subject-registry-fragment.json (apply with tools/boards/apply_fragments.py).

    python3 tools/intlcatalogue/register.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CIE = 'https://www.cambridgeinternational.org/Images/'
OXA = 'https://www.oxfordaqa.com/wp-content/uploads/2026/07/'
FR_PAGE = 'https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-igcse-french-foreign-language-0520/past-papers/'
DR_PAGE = 'https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-igcse-drama-0411/past-papers/'
EL_PAGE = 'https://www.oxfordaqa.com/qualification/international-gcse-english-language-9270/'
LIT_PAGE = 'https://www.oxfordaqa.com/qualification/international-gcse-english-literature-9275/'
FRENCH_LISTENING = {
    '2024_JUNE_11': ('569573-june-2024-audio-paper-11.mp3', '569570-june-2024-transcript-paper-11.pdf'),
    'SPECIMEN_01': ('504536-2021-specimen-paper-1-audio.mp3', '503362-2021-specimen-paper-1-transcript.pdf'),
}


def french_listening_resources(key):
    audio, transcript = FRENCH_LISTENING[key]
    return [
        {'kind': 'listening_audio', 'label': 'Official listening audio (MP3)', 'url': CIE + audio},
        {'kind': 'listening_transcript', 'label': 'Official listening transcript (PDF)', 'url': CIE + transcript},
    ]


SUBJECTS = [
    dict(subject_id='CIE_IGCSE_FREN_0520', subject='French', board='Cambridge', spec_code='0520', label='IGCSE',
         category=('Languages', 'languages'), page=FR_PAGE, prefix='CIE_IGCSE_FREN',
         notes='Cambridge IGCSE French (Foreign Language). Paper 1 Listening (40 marks), Paper 2 Reading (45), Paper 3 Speaking, Paper 4 Writing (45).',
         spec_url=CIE + '664620-2025-2027-syllabus.pdf', spec_title='Cambridge IGCSE French 0520 syllabus for 2025, 2026 and 2027',
         sections=[('P', 'Papers and skills', [('L', 'Listening (Paper 1)', 'Understand recorded French in everyday contexts through multiple-choice and matching questions.'),
                                               ('R', 'Reading (Paper 2)', 'Understand written French, from short notices to longer texts; answers in French.'),
                                               ('S', 'Speaking (Paper 3)', 'Role plays and topic conversations, conducted and recorded by the teacher.'),
                                               ('W', 'Writing (Paper 4)', 'Short and longer written tasks in French on everyday and personal topics.')]),
                   ('T', 'Topic areas', [('A', 'Everyday activities', 'Time expressions, food and drink, the human body and health, travel and transport.'),
                                         ('B', 'Personal and social life', 'Self, family and friends, in the home, colours, clothes and accessories, leisure time.'),
                                         ('C', 'The world around us', 'People and places, the natural world and the weather, communications and technology, the built environment, measurements, materials.'),
                                         ('D', 'The world of work', 'Education and work, including jobs and careers.'),
                                         ('E', 'The international world', 'Countries, nationalities and languages; culture, customs, faiths and celebrations.')])],
         papers=[('2024_JUNE_11', 2024, 'June', '11', 'Paper 1 Listening', 40, 50, '569567-june-2024-question-paper-11.pdf', '569562-june-2024-mark-scheme-paper-11.pdf',
                  None),
                 ('2024_JUNE_21', 2024, 'June', '21', 'Paper 2 Reading', 45, 60, '569568-june-2024-question-paper-21.pdf', '569563-june-2024-mark-scheme-paper-21.pdf', None),
                 ('2024_JUNE_41', 2024, 'June', '41', 'Paper 4 Writing', 45, 60, '569569-june-2024-question-paper-41.pdf', '569564-june-2024-mark-scheme-paper-41.pdf', None),
                 ('SPECIMEN_01', None, 'Specimen', '1', 'Paper 1 Listening (specimen, exams from 2021)', 40, 50, '503345-2021-specimen-paper-1.pdf', '503297-2021-specimen-paper-1-mark-scheme.pdf',
                  None),
                 ('SPECIMEN_02', None, 'Specimen', '2', 'Paper 2 Reading (specimen, exams from 2021)', 45, 60, '503347-2021-specimen-paper-2.pdf', '503318-2021-specimen-paper-2-mark-scheme.pdf', None),
                 ('SPECIMEN_04', None, 'Specimen', '4', 'Paper 4 Writing (specimen, exams from 2021)', 45, 60, '503349-2021-specimen-paper-4.pdf', '503321-2021-specimen-paper-4-mark-scheme.pdf', None)],
         report=CIE + '569566-june-2024-examiner-report.pdf'),
    dict(subject_id='CIE_IGCSE_DRAMA_0411', subject='Drama', board='Cambridge', spec_code='0411', label='IGCSE',
         category=('Creative', 'arts'), page=DR_PAGE, prefix='CIE_IGCSE_DRAMA',
         notes='Cambridge IGCSE Drama. Component 1 written examination on pre-release extracts and a devised piece (80 marks, 2 hours 30 minutes); Component 2 coursework.',
         spec_url=CIE + '664602-2025-2027-syllabus.pdf', spec_title='Cambridge IGCSE Drama 0411 syllabus for 2025, 2026 and 2027',
         sections=[('C1', 'Component 1: Written examination', [('A', 'Section A: Extract 1 (pre-release)', 'Up to eight short-answer and longer questions on an extract from a published play (30 marks).'),
                                                                ('B', 'Section B: Extract 2 (pre-release)', 'Two extended-response questions on an extract from a different published play (25 marks).'),
                                                                ('C', 'Section C: Devised piece', 'Two extended-response questions on an original piece devised in a group from a pre-release stimulus (25 marks).')]),
                   ('C2', 'Component 2: Coursework', [('P', 'Practical performances', 'Individual and group performances, including a devised piece (teacher assessed).')])],
         papers=[('2024_JUNE_11', 2024, 'June', '11', 'Paper 11 Written examination', 80, 150, '521278-june-2024-question-paper-11.pdf', '521276-june-2024-paper-11-mark-scheme.pdf',
                  'Pre-release material: ' + CIE + '521274-june-2024-paper-11-pre-release-material.pdf'),
                 ('SPECIMEN_01', None, 'Specimen', '1', 'Paper 1 Written examination (specimen, exams from 2022)', 80, 150, '554512-2022-speciman-paper-1.pdf', '554508-2022-specimen-paper-1-mark-scheme.pdf',
                  'Pre-release material: ' + CIE + '554504-2022-speciman-paper-1-pre-release-material.pdf')],
         report=CIE + '667817-june-2024-examiner-report.pdf'),
    dict(subject_id='OXAQA_IGCSE_ENGLANG_9270', subject='English Language', board='OxfordAQA', spec_code='9270', label='International GCSE',
         category=('Humanities (Essay)', 'humanities'), page=EL_PAGE, prefix='OXAQA_IGCSE_ENGLANG',
         notes='OxfordAQA International GCSE English Language. Paper 1 Literary non-fiction and composition; Paper 2 Source-based reading and directed writing (80 marks, 2 hours each) or a non-exam assessment project.',
         spec_url=OXA + 'oxfordaqa-gcse-english-language-specification.pdf', spec_title='OxfordAQA International GCSE English Language (9270) specification',
         sections=[('P1', 'Paper 1: Literary non-fiction and composition', [('A', 'Section A: Literary non-fiction (reading)', 'Reading questions on literary non-fiction, eg autobiography, biography, letters, memoir and travel writing (40 marks).'),
                                                                            ('B', 'Section B: Composition (writing)', 'Narrative or descriptive writing (40 marks).')]),
                   ('P2', 'Paper 2: Source-based reading and directed writing', [('C', 'Section A: Source-based reading', 'Reading questions on texts about modern world themes and issues, some brief or visual (40 marks).'),
                                                                                  ('D', 'Section B: Directed writing', 'Writing for a set purpose, audience and form (40 marks).')])],
         papers=[('2021_NOVEMBER_1', 2021, 'November', '1', 'Paper 1 Literary non-fiction and composition', 80, 120,
                  '9270-1-question-paper-1-international-gcse-english-language-nov21.pdf', '9270-1-mark-scheme-paper-1-international-gcse-english-language-nov21.pdf', None)],
         report=None),
    dict(subject_id='OXAQA_IGCSE_ENGLIT_9275', subject='English Literature', board='OxfordAQA', spec_code='9275', label='International GCSE',
         category=('Humanities (Essay)', 'humanities'), page=LIT_PAGE, prefix='OXAQA_IGCSE_ENGLIT',
         notes='OxfordAQA International GCSE English Literature. Paper 1 Prose and drama (60 marks, 1 hour 30 minutes); Paper 2a Poetry and unseen texts (90 marks) or Paper 2b Poetry plus non-exam assessment. No past papers are public yet.',
         spec_url=OXA + 'oxfordaqa-international-gcse-englishliterature-specification_9275.pdf', spec_title='OxfordAQA International GCSE English Literature (9275) specification',
         sections=[('P1', 'Paper 1: Prose and drama', [('A', 'Section A: Prose fiction', 'One essay on a set novel or short stories (30 marks).'),
                                                      ('B', 'Section B: Drama', 'One essay on a set play, a whole-text or passage-based question (30 marks).')]),
                   ('P2', 'Paper 2: Poetry and unseen texts', [('C', 'Poetry', 'One essay on the poetry anthology (30 marks).'),
                                                              ('D', 'Unseen poetry', 'One essay on a poem not studied before (30 marks).'),
                                                              ('E', 'Unseen prose', 'One essay on a prose passage not studied before (30 marks, Paper 2a only).')])],
         papers=[], report=None),
]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def main():
    registry = []
    for s in SUBJECTS:
        sid, prefix = s['subject_id'], s['prefix']
        order, sections = [], []
        for scode, stitle, points in s['sections']:
            pts = []
            for code, title, statement in points:
                pid = f'{prefix}_{scode}_{code}'
                order.append(pid)
                pts.append({'id': pid, 'code': f'{scode}.{code}', 'title': title,
                            'official_reference': {'reference_id': f'{prefix}-{scode}.{code}', 'code': f'{scode}.{code}',
                                                   'content_heading': stitle, 'statement': statement}})
            sections.append({'code': scode, 'title': stitle, 'id': f'{prefix}_S{scode}',
                             'topics': [{'code': scode, 'title': stitle, 'id': f'{prefix}_T{scode}', 'points': pts}]})
        write(ROOT / 'data/specs' / f'{sid}.json',
              {'subject_id': sid, 'specification_version': f'{s["board"].lower()}-{s["spec_code"]}-2026', 'official_source_url': s['spec_url'],
               'order_status': 'verified', 'official_source': {'title': s['spec_title']}, 'point_order': order, 'sections': sections})
        base = CIE if s['board'] == 'Cambridge' else OXA
        stem = f"{'CIE' if s['board'] == 'Cambridge' else 'OXAQA'}_{s['spec_code']}"
        papers = []
        for key, year, series, code, title, marks, minutes, qp, ms, note in s['papers']:
            paper = {'paper_id': f'{stem}_{key}', 'paper_type': 'real_past_paper', 'subject_id': sid, 'board': s['board'],
                     'level': s['label'], 'subject': s['subject'], 'spec_code': s['spec_code'], 'qualification_code': s['spec_code'],
                     'is_sample': False, 'is_official_sample': year is None, 'is_as': False, 'year': year, 'series': series,
                     'paper_code': code, 'official_paper_code': f"{s['spec_code']}/{code}", 'tier': None,
                     'title': f"{series} {year} · {title}" if year else f'Official specimen · {title}',
                     'total_marks': marks, 'duration_minutes': minutes, 'resources_only': False, 'catalogue_verified': True,
                     'question_ids': [], 'full_paper_pdf_url': base + qp, 'full_mark_scheme_pdf_url': base + ms,
                     'official_source_url': s['page']}
            if s['report'] and year:
                paper['examiner_report_url'] = s['report']
            if s['spec_code'] == '0411':
                paper['assessment_resources'] = [{
                    'kind': 'insert',
                    'label': 'Official pre-release material (PDF)',
                    'url': note.removeprefix('Pre-release material: '),
                }]
            elif note:
                paper['catalogue_note'] = note
            if s['spec_code'] == '0520' and key in FRENCH_LISTENING:
                paper['assessment_resources'] = french_listening_resources(key)
                paper['assessment_note'] = 'Open the question paper and play the official recording. Use the transcript after listening.'
            papers.append(paper)
        write(ROOT / 'data/papers' / f'{sid}.json', papers)
        write(ROOT / 'data/questions' / f'{sid}.json', [])
        cat, group = s['category']
        n = len(papers)
        registry.append({'subject_id': sid, 'level': 'GCSE', 'subject': s['subject'], 'board': s['board'], 'spec_code': s['spec_code'],
                         'spec_notes': s['notes'], 'subject_category': cat, 'category_group': group,
                         'sp_prefix': prefix, 'id_stem': stem, 'official_url': s['page'],
                         'practice_modes': ['picker', 'timed_test'], 'grade_scheme': 'gcse', 'has_written_exam': True,
                         'extra_hard': False, 'has_catalogue': True,
                         'catalogue_note': (f'{n} public {s["board"]} paper{"s" if n != 1 else ""} with mark schemes, split into Practice questions'
                                            + (' (Listening papers are sat from the PDF with the recording)' if s['spec_code'] == '0520' else '')
                                            + '; the board keeps its other past papers behind a school login.') if n else
                                           'The board has not made any past papers public yet; the specification topics are listed.',
                         'qualifications': [{'code': s['spec_code'], 'label': s['label']}],
                         'display_pending_approval': "International level label and grade display await William's approval of the mock-ups (brief 8 Dec 2026)."})
    write(ROOT / 'data/imports/intlcatalogue/subject-registry-fragment.json', registry)
    print(len(registry), 'subjects;', sum(len(s['papers']) for s in SUBJECTS), 'papers')


if __name__ == '__main__':
    main()
