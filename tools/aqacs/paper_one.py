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
        ('insert', 'Official insert (PDF)'),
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


def programming_tasks(units, *, source_parts, evidence_parts, skeleton_parts):
    for label in source_parts:
        units[label]['response_type'] = 'source_code'
    for evidence, dependencies in evidence_parts.items():
        units[evidence]['response_type'] = 'external_execution_evidence'
        units[evidence]['evidence_dependencies'] = dependencies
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
    for parent, (source, evidence) in coding.items():
        context(parent + '.1', *source)
        context(parent + '.2', *evidence)
    evidence_parts = {f'{parent}.2': [f'{parent}.1'] for parent in coding}
    skeleton_parts = ['06.1', '06.2', '08.1', '08.2', '08.3', '08.4', '09',
                      *(label for label in units if int(label.split('.')[0]) >= 11)]
    programming_tasks(units, source_parts=[f'{parent}.1' for parent in coding],
                      evidence_parts=evidence_parts, skeleton_parts=skeleton_parts)
    return {'05': 'B', '06': 'C', '11': 'D'}


REVIEWED_PAPER_ONE = {'AQA_7517_2022_JUNE_01': june_2022}
