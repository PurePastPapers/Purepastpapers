"""Build the AQA 7517 specification tree from the official 2023 combined PDF."""
from collections import defaultdict
import hashlib
import re

import fitz

from tools.boards.aqa.maths import pdf_lines

CODE = '7517'
SUBJECT_ID = 'AQA_ALEVEL_CS_7517'
SLUG = 'aqacs'
PREFIX = 'AQA_CS'
BASE = 'https://www.aqa.org.uk/subjects/computer-science/a-level/computer-science-7517'
ASSESSMENT_URL = f'{BASE}/assessment-resources'
SPEC_SHA1 = 'f166bc32cf15f0544176053d76db4544891e8399'
SPEC_URL = f'https://cdn.sanity.io/files/p28bar15/green/{SPEC_SHA1}.pdf'
SUBJECT = {'subject_id': SUBJECT_ID, 'level': 'A-Level', 'subject': 'Computer Science', 'board': 'AQA',
           'spec_code': CODE, 'spec_notes': 'On-screen programming (Paper 1), written computing theory (Paper 2) and the practical project',
           'subject_category': 'STEM', 'sp_prefix': PREFIX, 'id_stem': 'AQA_7517',
           'official_url': ASSESSMENT_URL, 'category_group': 'stem', 'practice_modes': ['timed_test', 'individual'],
           'grade_scheme': 'alevel', 'has_written_exam': True, 'has_catalogue': True,
           'qualifications': [{'code': CODE, 'label': 'A-Level'}], 'content_year_source': 'introduced_year'}
HEADING = re.compile(r'^([34](?:\.\d+){1,4})\s+([A-Z].+)$')
MULTILINE = {'4.7': 'Fundamentals of computer organisation and architecture',
             '4.8.1': 'Individual (moral), social (ethical), legal and cultural issues and opportunities',
             '4.14': 'Non-exam assessment – the computing practical project'}
PAPER_ONE = {1, 2, 3, 4, 13}
PAPER_TWO = {5, 6, 7, 8, 9, 10, 11, 12}


def spec_id(code):
    return f'{PREFIX}_{code}'


def component(section):
    number = int(section.split('.')[1])
    return ['7517/1'] if number in PAPER_ONE else ['7517/2'] if number in PAPER_TWO else []


def build_spec(path):
    data = path.read_bytes()
    if hashlib.sha1(data).hexdigest() != SPEC_SHA1:
        raise ValueError('Expected the official AQA 7517 specification version 1.6')
    with fitz.open(stream=data, filetype='pdf') as doc:
        contents = {}
        for page in list(doc)[10:116]:
            for line in pdf_lines(page):
                if not 53 < line.box[0] < 58 or not (match := HEADING.fullmatch(line.text)):
                    continue
                code, title = match.groups()
                if (page.number < 40 and code.startswith('3.')) or (page.number >= 40 and code.startswith('4.')):
                    contents[code] = (MULTILINE.get(code, title), page.number + 1)
    titles = {title.casefold() for code, (title, _) in contents.items() if code.startswith('3.')}
    chapters = {code: value for code, value in contents.items() if code.startswith('4.') and code.count('.') == 1}
    if list(chapters) != [f'4.{number}' for number in range(1, 15)]:
        raise ValueError('Missing AQA A-level Computer Science specification sections')
    all_points, topics, years = defaultdict(list), defaultdict(list), {}
    for code, (title, page) in contents.items():
        if not code.startswith('4.') or code.count('.') < 2:
            continue
        if any(other.startswith(code + '.') for other in contents):
            continue
        section = '.'.join(code.split('.')[:2])
        topic = '.'.join(code.split('.')[:3])
        point_year = 12 if title.casefold() in titles or code == '4.8.1' else 13
        years[code] = point_year
        all_points[topic].append({'id': spec_id(code), 'code': code, 'title': title, 'introduced_year': point_year,
                                  'official_reference': {'reference_id': f'7517-V1.6-{code}', 'code': code,
                                                         'source_pages': [page], 'printed_pages': [page],
                                                         'component_codes': component(section), 'source_url': SPEC_URL}})
    for topic, points in all_points.items():
        section = '.'.join(topic.split('.')[:2])
        topics[section].append({'id': f'{PREFIX}_TOP_{topic}', 'code': topic, 'kind': 'topic',
                                'title': contents[topic][0], 'points': points})
    sections = [{'id': f'{PREFIX}_SEC_{code}', 'code': code, 'title': title, 'topics': topics[code]}
                for code, (title, _) in chapters.items()]
    return {'subject_id': SUBJECT_ID, 'source_url': SPEC_URL, 'source_sha256': hashlib.sha256(data).hexdigest(),
            'spec_version': '1.6 (31 July 2023)', 'sections': sections}, years
