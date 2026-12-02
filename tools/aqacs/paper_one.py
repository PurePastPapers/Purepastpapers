"""Reviewed source ranges and assessment resources for the on-screen 7517 component."""
from collections import defaultdict
from pathlib import PurePosixPath
from zipfile import ZipFile
import re

from tools.boards.aqa.maths import pdf_lines, region
from tools.boards.aqa.science_layout import canonical_label

# The language names are AQA's appendix headings. Pascal and Delphi have a
# single sample scheme, and Python 2 and Python 3 can have distinct samples.
LANGUAGE_HEADINGS = {
    'vb.net': 'VB.NET', 'python 2': 'Python 2', 'python2': 'Python 2',
    'python 3': 'Python 3', 'python3': 'Python 3',
    'c#': 'C#', 'pascal/delphi': 'Pascal/Delphi', 'java': 'Java',
}
LANGUAGE_EXTENSIONS = {
    '.cs': 'C#', '.java': 'Java', '.pas': 'Pascal/Delphi', '.dpr': 'Pascal/Delphi',
    '.py': 'Python', '.vb': 'VB.NET',
}
TARIFF = re.compile(r'^\[(\d{1,2}) marks?\]$', re.I)
PART = re.compile(r'^\d\s*\d(?:\s*\.\s*\d{1,2})$')
SHORT_LABEL = re.compile(r'^\d{2}$')
POSITIVE_INTEGER = re.compile(r'^\d{1,2}$')


def paper_resources(documents):
    result = []
    for kind, label in (
        ('preliminary_material', 'Official preliminary material (PDF)'),
        ('supplementary_archive', 'Official skeleton programs and supplementary files (ZIP)'),
    ):
        source, path = documents.get(kind, (None, None))
        if path:
            result.append({'kind': kind, 'label': label, 'url': source['url'],
                           'source_sha256': source['sha256']})
    return result


def verified_archive(documents):
    source, path = documents.get('supplementary_archive', (None, None))
    if not path:
        return None
    variants = defaultdict(list)
    data_files = []
    with ZipFile(path) as archive:
        if bad_file := archive.testzip():
            raise ValueError(f'{path.name}: CRC mismatch for {bad_file}')
        for name in archive.namelist():
            member = PurePosixPath(name)
            if member.is_absolute() or '..' in member.parts:
                raise ValueError(f'{path.name}: unexpected archive member {name}')
            extension = member.suffix.casefold()
            if extension == '.txt':
                data_files.append(name)
            if extension not in LANGUAGE_EXTENSIONS:
                continue
            language = LANGUAGE_EXTENSIONS[extension]
            if language == 'Python':
                version = re.search(r'python([23])', name, re.I)
                language = f'Python {version[1]}' if version else 'Python'
            variants[language].append(name)
    base_languages = {language.split()[0] for language in variants}
    if base_languages != {'C#', 'Java', 'Pascal/Delphi', 'Python', 'VB.NET'}:
        raise ValueError(f'{path.name}: incomplete source language inventory {base_languages}')
    return {'url': source['url'], 'sha256': source['sha256'],
            'languages': dict(sorted(variants.items())), 'data_files': sorted(data_files)}


def scheme_examples(doc, labels, source_url):
    """Link to AQA's language-specific sample code in the back of the PDF."""
    found = defaultdict(list)
    language = None
    for page in doc:
        lines = pdf_lines(page)
        headings = [LANGUAGE_HEADINGS[line.text.casefold()] for line in lines
                    if 65 < line.box[1] < 110 and line.text.casefold() in LANGUAGE_HEADINGS]
        if headings:
            language = headings[0]
        if not language:
            continue
        for line in lines:
            x, y, _, _ = line.box
            if not (45 < x < 68 and 72 < y < 785 and SHORT_LABEL.fullmatch(line.text)):
                continue
            part = next((candidate.text for candidate in lines if
                         75 < candidate.box[0] < 97 and abs(candidate.box[1]-y) < 3
                         and POSITIVE_INTEGER.fullmatch(candidate.text)), None)
            label = f'{line.text}.{part}'
            if label in labels and all(example['language'] != language for example in found[label]):
                found[label].append({'language': language, 'page': page.number + 1,
                                     'url': f'{source_url}#page={page.number + 1}'})
    return dict(found)


def band(doc, page, top, bottom):
    return region(doc[page-1], (42, top, 545, bottom))


def fix_parts(doc, units, labels):
    """Recover known split part labels and tariffs below the science page rail."""
    for label, (page, top, bottom) in labels.items():
        crop = band(doc, page, top, bottom)
        rows = [line for line in pdf_lines(doc[page-1]) if top <= line.box[1] < bottom]
        source_label = next((line for line in rows if line.box[0] < 75 and
                             PART.fullmatch(line.text) and canonical_label(line.text) == label), None)
        parent = label.split('.')[0]
        if not source_label:
            for head in rows:
                if head.box[0] >= 75 or re.sub(r'\s+', '', head.text) != parent:
                    continue
                if any(75 < tail.box[0] < 109 and abs(head.box[1] - tail.box[1]) < 2 and
                       re.sub(r'\s+', '', tail.text) == label[len(parent):] for tail in rows):
                    source_label = head
                    break
        tariffs = [match for line in rows if line.box[0] > 400 and (match := TARIFF.fullmatch(line.text))]
        if source_label is None or len(tariffs) != 1:
            raise ValueError(f'{label} page {page}: cannot verify the printed part and tariff')
        if label not in units and parent in units and units[parent]['page'] == page:
            units.pop(parent)
        units[label] = {'label': label, 'parent': parent, 'marks': int(tariffs[0][1]), 'page': page,
                        'regions': [crop], 'context_regions': [], 'stem_regions': [], 'lead_in_regions': [],
                        'dependencies': [], 'removed': False, 'recovered_part': True}


def programming_tasks(doc, units, coding, skeleton_parts):
    for parent, (source, evidence) in coding.items():
        code, capture = units[f'{parent}.1'], units[f'{parent}.2']
        code['context_regions'] = [band(doc, *bounds) for bounds in source]
        capture['context_regions'] = [band(doc, *bounds) for bounds in evidence]
        code['response_type'] = 'source_code'
        capture['response_type'] = 'external_execution_evidence'
        capture['evidence_dependencies'] = [code['label']]
    for label in skeleton_parts:
        units[label]['requires_skeleton_program'] = True


def june_2022(doc, units):
    fix_parts(doc, units, {'12.1': (18, 632, 681), '13.2': (19, 761, 797)})
    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    # Figures either sit far below the caption or are reused in later parts.
    for label in ('02.1', '02.2', '02.5', '04.1', '04.2', '06.3', '06.4', '07.1', '07.3', '07.4',
                  '08.2', '08.3', '08.4', '09', '10'):
        context(label)
    for label in ('02.3', '02.4'):
        context(label, (3, 228, 500))
    context('04.3', (6, 321, 502), (7, 62, 308))
    context('04.4', (8, 62, 237))
    units['04.4']['regions'] = [band(doc, 8, 242, 515)]
    context('04.5', (8, 62, 237), (8, 520, 761))
    for label in ('04.6', '04.7'):
        context(label, (8, 520, 761))
    context('04.8', (6, 65, 719))
    for label in ('06.1', '06.2'):
        context(label, (12, 242, 458))
    context('07.2', (14, 405, 434))
    context('08.1', (15, 63, 313))

    # Each code and capture component has a separate tariff. The numbered
    # instructions above the response labels identify the work and test.
    coding = {
        '05': ([(10, 243, 672)], [(10, 243, 672)]),
        '11': ([(17, 217, 413)], [(17, 416, 553)]),
        '12': ([(18, 63, 457)], [(18, 461, 583)]),
        '13': ([(19, 63, 535)], [(19, 538, 655)]),
        '14': ([(20, 63, 632)], [(21, 64, 238)]),
    }
    skeleton_parts = ['06.1', '06.2', '08.1', '08.2', '08.3', '08.4', '09',
                      *(label for label in units if int(label.split('.')[0]) >= 11)]
    programming_tasks(doc, units, coding, skeleton_parts)
    return {'05': 'B', '06': 'C', '11': 'D'}


def november_2020(doc, units):
    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    for label in ('01.1', '01.2'):
        context(label, (2, 178, 517))
    for label in ('01.3', '01.4'):
        context(label, (2, 178, 517), (3, 61, 149))
    for label in ('02.2', '02.3', '02.4', '02.5', '02.6'):
        context(label, (4, 381, 560))
    for label in ('03.5', '03.6', '03.7'):
        context(label, (7, 62, 216))
    for label in ('04.1', '04.2', '04.3', '07.3'):
        context(label)
    for label in ('06.1', '06.2'):
        context(label, (10, 243, 280))
    for label in ('08.1', '08.2', '08.3', '08.4'):
        context(label, (11, 63, 310))
    context('02.5', (4, 381, 560), (5, 472, 591))

    coding = {
        '05': ([(8, 243, 563)], [(8, 243, 563)]),
        '10': ([(12, 217, 498), (12, 646, 694)], [(12, 500, 644)]),
        '11': ([(14, 63, 296)], [(14, 299, 437)]),
        '12': ([(16, 63, 743), (17, 62, 111)], [(17, 113, 293)]),
        '13': ([(18, 63, 725), (19, 62, 231)], [(19, 232, 358)]),
    }
    programming_tasks(doc, units, coding,
                      [label for label in units if int(label.split('.')[0]) >= 6 and label != '07.3'])
    return {'05': 'B', '06': 'C', '10': 'D'}


def november_2021(doc, units):
    fix_parts(doc, units, {'07.1': (9, 635, 676), '12.1': (13, 603, 656),
                          '13.1': (14, 640, 696), '14.1': (15, 626, 680), '15.1': (18, 523, 575)})

    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    for label in ('01', '02.1', '02.5', '02.6', '09.3'):
        context(label)
    context('02.2', (4, 63, 340))
    context('02.3', (4, 362, 533), (5, 61, 378))
    context('02.4', (6, 61, 354))
    for label in ('06.1', '06.2'):
        context(label, (8, 63, 394))
    for label in ('08.1', '08.2'):
        context(label, (10, 243, 626))
    context('08.3', (10, 243, 294))

    coding = {
        '07': ([(9, 243, 592)], [(9, 243, 592)]),
        '12': ([(13, 217, 410)], [(13, 410, 559)]),
        '13': ([(14, 63, 438)], [(14, 438, 596)]),
        '14': ([(15, 63, 475)], [(15, 476, 582)]),
        '15': ([(16, 75, 679), (17, 61, 442), (18, 63, 342)], [(18, 342, 459)]),
    }
    programming_tasks(doc, units, coding, [label for label in units if int(label.split('.')[0]) >= 8
                                           and label not in {'08.1', '08.2', '09.3'}])
    return {'07': 'B', '08': 'C', '12': 'D'}


def june_2023(doc, units):
    fix_parts(doc, units, {'05.2': (11, 655, 798)})

    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    for label in ('01', '03.1', '03.2', '03.3', '03.4', '03.5', '03.6', '03.7',
                  '04.2', '04.3', '05.3', '05.4'):
        context(label)
    for label in ('05.1', '05.2'):
        context(label, (10, 62, 744))
    for label in ('07.1', '07.2'):
        context(label, (14, 243, 275))

    coding = {
        '06': ([(13, 251, 419)], [(13, 251, 419)]),
        '13': ([(16, 217, 466)], [(16, 466, 577)]),
        '14': ([(17, 63, 374)], [(17, 373, 521)]),
        '15': ([(18, 63, 436)], [(18, 436, 590)]),
        '16': ([(19, 63, 380)], [(19, 380, 488)]),
    }
    programming_tasks(doc, units, coding, [label for label in units if int(label.split('.')[0]) >= 7
                                           and label not in {'08', '10.2'}])
    return {'06': 'B', '07': 'C', '13': 'D'}


def june_2024(doc, units):
    fix_parts(doc, units, {'06.2': (7, 365, 801), '11.1': (14, 624, 662), '13.1': (18, 446, 499)})

    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    for label in ('01', '03.1', '03.2', '04.4', '08.1', '09.2'):
        context(label)
    for label in ('04.5', '04.6'):
        context(label, (3, 527, 616))
    context('06.2', (6, 332, 472), (7, 63, 362))
    context('06.3', (6, 63, 317), (7, 63, 362))
    for label in ('06.4', '06.5'):
        context(label, (7, 63, 362))
    for label in ('08.2', '08.3'):
        context(label, (12, 255, 278))
    for label in ('13.3', '13.4'):
        context(label, (16, 63, 164))

    coding = {
        '07': ([(10, 275, 730)], [(10, 275, 730)]),
        '11': ([(14, 242, 454)], [(14, 453, 578)]),
        '12': ([(15, 63, 397)], [(15, 398, 624)]),
        '13': ([(16, 63, 748), (17, 61, 701), (18, 62, 276)], [(18, 276, 401)]),
        '14': ([(20, 63, 608)], [(20, 608, 769)]),
    }
    programming_tasks(doc, units, coding, [label for label in units if int(label.split('.')[0]) >= 8
                                           and label not in {'08.1', '09.2', '13.3', '13.4'}])
    return {'07': 'B', '08': 'C', '11': 'D'}


def june_2025(doc, units):
    fix_parts(doc, units, {'01.8': (2, 743, 792), '03.5': (7, 63, 799),
                          '06.6': (13, 729, 791), '10.2': (18, 767, 802)})

    def context(label, *ranges):
        units[label]['context_regions'] = [band(doc, *bounds) for bounds in ranges]

    for label in ('01.4', '01.5', '01.6', '01.7', '01.8', '03.1', '05.1', '05.2', '06.4', '06.5', '06.6'):
        context(label)
    for label in ('03.2', '03.3'):
        context(label, (3, 210, 400))
    context('03.4', (4, 328, 767))
    context('03.5', (6, 63, 676))
    context('06.2', (12, 62, 288), (13, 140, 274))
    context('06.3', (12, 62, 288), (13, 304, 454))
    context('06.7', (14, 63, 125))
    context('06.8', (14, 208, 330))
    context('12.3', (20, 63, 140))
    units['06.8']['preliminary_pages'] = [3]
    units['12.3']['preliminary_pages'] = [3, 4]
    units['06.4']['response_type'] = 'automatic_credit'

    coding = {
        '04': ([(8, 270, 765), (9, 63, 235)], [(8, 270, 765), (9, 63, 235)]),
        '09': ([(16, 243, 685), (17, 61, 512)], [(17, 513, 608)]),
        '10': ([(18, 62, 554)], [(18, 554, 661)]),
        '11': ([(19, 62, 291)], [(19, 291, 366)]),
        '12': ([(20, 63, 357)], [(20, 356, 450)]),
    }
    programming_tasks(doc, units, coding, ['05.3', '07.1', '07.2', '08',
                                           *(label for label in units if 9 <= int(label.split('.')[0]) <= 12
                                             and label != '12.3')])
    return {'04': 'B', '05': 'C', '09': 'D'}


REVIEWED_PAPER_ONE = {
    'AQA_7517_2020_NOVEMBER_01': november_2020,
    'AQA_7517_2021_NOVEMBER_01': november_2021,
    'AQA_7517_2022_JUNE_01': june_2022,
    'AQA_7517_2023_JUNE_01': june_2023,
    'AQA_7517_2024_JUNE_01': june_2024,
    'AQA_7517_2025_JUNE_01': june_2025,
}
