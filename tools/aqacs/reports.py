"""Scope AQA Computer Science examiner comments to printed question references."""
import re

from tools.boards.aqa.maths import pdf_lines

HEADING = re.compile(r'^Question\s+(\d{1,2})(?:\.(\d{1,2}))?$', re.I)
PART = re.compile(r'^(?:(?:for|in)\s+)?question\s+part\s+(\d{1,2})\.(\d{1,2})\b', re.I)
END = re.compile(r'^(?:Mark ranges|Grade boundaries|Further copies|Copyright)', re.I)
JUNE_2025_P2 = {
    'There were many good descriptions of how optical storage': ('1',),
    'Good responses to question part 6.5': ('5',),
    'Just under half of the students then went on to correctly describe the purpose of both outputs': ('2',),
    'Three quarters of students were able to select the correct Boolean expression': ('3',),
    'The purpose of compression was well known': ('1',),
    'For question parts 12.1 and 12.2': ('1', '2'),
    'Question part 12.3 asked students to convert': ('4',),  # The report repeats 12.3; the source prompt is 12.4.
    'For the final question part students had to calculate the relative error': ('6',),
}
JUNE_2024_P2 = {
    'Question parts 2.4 and 2.5 were about run-length encoding': ('4', '5'),
    'Students were required to name the labelled bus': ('1',),
    'Question part 4.3 was a conversion the other way': ('3', '4'),
    'Most students recognised that the IPv6 system would allow more unique IP addresses': ('7',),
    'Question parts 8.2 and 8.3 asked students to write': ('2', '3'),
    'For question part 10.1 students had to trace': ('1', '2'),
}
REVIEWED_PARAGRAPHS = {'AQA_7517_2024_JUNE_02': JUNE_2024_P2, 'AQA_7517_2025_JUNE_02': JUNE_2025_P2}
NOVEMBER_2020_P2 = {
    'This question was about the von Neumann and Harvard architectures.': ('3', '3'),
    'Just over half of the students were able to name all three': ('3', '4'),
    'Interrupts have not been asked about before': ('3', '5'),
    'The majority of students correctly worked out that with 10 bits': ('9', '1'),
    'Fewer than half of students were able to explain that immediate addressing': ('9', '2'),
    'Most students achieved some marks for writing the assembly language code': ('9', '3'),
    'Most students recognised that the problem with the pseudo-code for the Caesar Cipher': ('9', '4'),
    # The publisher repeats the 11.3 heading. This paragraph describes 11.2.
    'Good responses to this question part recognised that the function was recursive': ('11', '2'),
}
REVIEWED_TARGETS = {'AQA_7517_2020_NOVEMBER_02': NOVEMBER_2020_P2}


def extract_report(doc, paper, source, labels):
    targets = {}
    active, active_parts = None, ()
    paragraph_overrides = REVIEWED_PARAGRAPHS.get(paper['paper_id'], {})
    target_overrides = REVIEWED_TARGETS.get(paper['paper_id'], {})
    for page in list(doc)[2:]:
        paragraphs = []
        for line in pdf_lines(page):
            if not 55 < line.box[1] < page.rect.height - 62:
                continue
            if not paragraphs or line.box[1] - paragraphs[-1][-1].box[3] > 8 or HEADING.fullmatch(line.text):
                paragraphs.append([line])
            else:
                paragraphs[-1].append(line)
        for lines in paragraphs:
            if heading := HEADING.fullmatch(lines[0].text):
                active = str(int(heading[1]))
                active_parts = (heading[2],) if heading[2] else ()
                lines = lines[1:]
            if not lines or END.match(lines[0].text):
                continue
            paragraph = ' '.join(line.text for line in lines)
            if (match := PART.match(paragraph)) and str(int(match[1])) == active:
                active_parts = (str(int(match[2])),)
            active_parts = next((parts for prefix, parts in paragraph_overrides.items() if paragraph.startswith(prefix)), active_parts)
            for prefix, (question, part) in target_overrides.items():
                if paragraph.startswith(prefix):
                    active, active_parts = question, (part,)
                    break
            active_parts = tuple(part for part in active_parts if f'{int(active):02}.{part}' in labels)
            target = (active, active_parts)
            if target not in targets:
                q = ', '.join(f'{active}.{part}' for part in active_parts) if active_parts else active
                targets[target] = {'heading': f'Question {q}' if active else 'General comments',
                                   'targets': [{'q': active, 'part': f'{active}.{part}' if part else ''}
                                               for part in active_parts or ('',)] if active else [],
                                   'pages': [], 'paras': []}
            entry = targets[target]
            if page.number + 1 not in entry['pages']:
                entry['pages'].append(page.number + 1)
            entry['paras'].append({'k': 'p', 't': paragraph})
    general = targets.pop((None, ()), {'pages': [], 'paras': []})
    sections = [{'id': f's{i}', **section} for i, section in enumerate(targets.values(), 1)]
    return {'format': 'examiner-report-text-v1', 'extractor_version': 1, 'paper_id': paper['paper_id'],
            'subject_id': paper['subject_id'], 'source_url': source['url'], 'source_sha256': source['sha256'],
            'source_pages': len(doc), 'review_status': 'unreviewed',
            'coverage_status': 'scoped' if sections else 'general_only', 'general': general, 'sections': sections}
