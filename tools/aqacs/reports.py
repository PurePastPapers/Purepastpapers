"""Scope AQA Computer Science examiner comments to printed question references."""
import re

from tools.boards.aqa.maths import pdf_lines

HEADING = re.compile(r'^Question\s*(\d{1,2})(?:\.(\d{1,2}))?$', re.I)
PART = re.compile(r'^(?:(?:for|in)\s+)?question\s+part\s+(\d{1,2})\.(\d{1,2})\b', re.I)
PAPER_ONE_PART = re.compile(r'^(?:(?:for|in)\s+)?(?:question\s+(?:parts?\s+)?|parts?\s+)(\d{1,2}\.\d{1,2}(?:(?:,\s*|\s+and\s+|\s+to\s+)\d{1,2}\.\d{1,2})*)\b', re.I)
PART_REFERENCE = re.compile(r'(\d{1,2})\.(\d{1,2})')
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
JUNE_2022_P1 = {
    'Question 3 was a logic puzzle that most students were able to get some marks for.': ('1', '3'),
    'Most students were able to complete the adjacency matrix for part 4.4.': ('4',),
    'Most students were able to get some marks on this programming question': ('1',),
    'Part 6.1 was answered correctly by most students.': ('1', '2'),
    'For part 6.3, a significant number of students': ('3',),
    'Answers for part 6.4 often lacked precision': ('4',),
    'Question 7 was about the CardCollection class in the skeleton program. Part 7.1': ('1',),
    'Answers to part 7.2 often stated': ('2',),
    'The most commonly achieved mark point for 7.3': ('3', '4'),
    'Parts 8.1, 8.2 and 8.4 were answered well': ('1', '2', '3', '4'),
    'Question 11 required students to write a validation routine': ('1',),
    'There were some students who included screen captures': ('2',),
    'For question 12 students had to calculate': ('1',),
    'Some students had overly cropped their screen capture': ('2',),
    'For question 13 students had to implement': ('1',),
    'Some students did not get the mark for part 13.2': ('2',),
    'Students should be encouraged to attempt the longer programming questions': ('1',),
    'For question 14 students had to create': ('1',),
}
JUNE_2023_P1 = {
    'Answers for question part 3.6 were often vague': ('6',),
    'Many students gave answers for question part 3.7': ('7',),
    'Not many students were able to give a good answer to question part 5.2.': ('2',),
    'Most students were able to get some marks on this programming question': ('1',),
    'Many students were able to answer both question parts 9.2 and 9.3': ('2', '3'),
    'Question 13 required students to write': ('1',),
    'Question 14 required students to write': ('1',),
    'Question 15 required students to write': ('1',),
    'Question 16 required students to write': ('1',),
}
JUNE_2024_P1 = {
    'Questions 4.4 and 4.5 asked students to write regular expressions.': ('5', '6'),
    'About two-thirds of students got at least one mark when representing the infix': ('2',),
    'Students found question 6.3 more challenging': ('3',),
    'About a third of students correctly identified that the algorithm used a stack': ('4', '5'),
    'Most students were able to get some marks on this programming question': ('1',),
    'Most students were only able to give answers that showed a fairly superficial understanding': ('2', '3'),
    'Explanations for question 10.4 were often poorly written': ('4',),
    'Question 11 required students to write': ('1',),
    'There were some students who included screen captures': ('2',),
    'Question 12 required students to write': ('1',),
    'Question 13 required students to write': ('1',),
    'Question 14 required students to write': ('1',),
}
JUNE_2025_P1 = {
    'Most students gave answers to question part 1.3': ('3',),
    'More students were able to explain the reason for the time complexity': ('4', '5', '6', '7'),
    'Less than 20% of students gave the correct answer of 99': ('8',),
    'About three quarters of students could state the purpose of Dijkstra': ('1',),
    'Most students were able to give two correct answers for question part 3.2': ('2',),
    'Almost all students who got the mark for question part 3.4': ('4',),
    'Most students were able to get some marks on this programming question': ('1',),
    'Most students were able to give at least one advantage of using RPN': ('1', '2'),
    'About half of students gave a correct answer for question part 5.3': ('3',),
    'Almost all students obtained full marks for question part 6.1.': ('1',),
    'Students found question part 6.2 more challenging.': ('2',),
    'Less than 20% of students were able to explain why a regular expression': ('7',),
    'Over half of students got a mark for question 7.2': ('2',),
    'Question 9 required students to write': ('1',),
    'Question 10 required students to adapt': ('1',),
    'There were a significant number of students whose attempt at right-associativity': ('1', '2'),
    'Question 11 required students to write': ('1',),
    'Question 12 required students to write': ('1',),
}
REVIEWED_PARAGRAPHS = {
    'AQA_7517_2022_JUNE_01': JUNE_2022_P1, 'AQA_7517_2023_JUNE_01': JUNE_2023_P1,
    'AQA_7517_2024_JUNE_01': JUNE_2024_P1, 'AQA_7517_2025_JUNE_01': JUNE_2025_P1,
    'AQA_7517_2024_JUNE_02': JUNE_2024_P2, 'AQA_7517_2025_JUNE_02': JUNE_2025_P2,
}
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
    paper_one = paper['paper_code'] == '01'
    for page in list(doc)[2:]:
        paragraphs = []
        for line in pdf_lines(page):
            if not 55 < line.box[1] < page.rect.height - 62:
                continue
            source_part_start = paper_one and any(line.text.startswith(prefix) for prefix in paragraph_overrides)
            if not paragraphs or line.box[1] - paragraphs[-1][-1].box[3] > 8 or HEADING.fullmatch(line.text) or source_part_start:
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
            if paper_one and (match := PAPER_ONE_PART.match(paragraph)):
                refs = [int(part) for question, part in PART_REFERENCE.findall(match[1]) if str(int(question)) == active]
                if ' to ' in match[1] and len(refs) == 2:
                    refs = list(range(refs[0], refs[1] + 1))
                if refs:
                    active_parts = tuple(str(part) for part in refs)
            elif (match := PART.match(paragraph)) and str(int(match[1])) == active:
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
