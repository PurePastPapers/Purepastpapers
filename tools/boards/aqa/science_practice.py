"""Build search-only GCSE practical and Synergy topic facets from pinned AQA schemes.

python -m tools.boards.aqa.science_practice DIR [--write]
DIR holds SHA-256-named scheme PDFs. No network, OCR or model calls.
Use the scheme reference column for this part only. These searchable details
do not change the specification records used by coverage, marking or progress.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

import fitz

from tools.boards.common.packs import ROOT

OUTPUT = ROOT / 'js/engine/aqa-science-practice-data.js'
RP = re.compile(r'\b(?:R\s*P(?:\s*A)?|required practical(?: activity)?)\s*\.?\s*([1-9]|1\d|2[01])\b', re.I)
TOPIC = re.compile(r'(?<![\d.])(4\.\d{1,2}\.\d{1,2})(?:\.\d{1,2})?(?![.\d])')

# Titles abridged from the required practical lists. The specification numbers
# are course-specific, even between the two combined science qualifications.
# 8461 §8.2 pp.85 ff.  8462 §8.2 pp.103 ff.  8463 §8.2 pp.89 ff.
# 8464 §10.2 pp.176 ff.  8465 §8.2 pp.162 ff.
BIOLOGY = [
    'Microscopy', 'Antimicrobials', 'Osmosis', 'Food tests', 'Enzymes and pH',
    'Photosynthesis', 'Reaction time', 'Plant responses', 'Population sampling', 'Decay',
]
CHEMISTRY = [
    'Making a soluble salt', 'Titration', 'Electrolysis', 'Temperature changes',
    'Rates of reaction', 'Paper chromatography', 'Identifying ions', 'Water analysis and purification',
]
PHYSICS = [
    'Specific heat capacity', 'Thermal insulation', 'Resistance', 'Current and potential difference',
    'Density', 'Force and extension', 'Force and acceleration', 'Waves', 'Light', 'Infrared radiation',
]
TRILOGY = [BIOLOGY[i-1] for i in (1, 3, 4, 5, 6, 7, 9)]
TRILOGY += [CHEMISTRY[i-1] for i in (1, 3, 4, 5, 6, 8)]
TRILOGY += [PHYSICS[i-1] for i in (1, 3, 4, 5, 6, 7, 8, 10)]
SYNERGY = [TRILOGY[i-1] for i in (17, 14, 1, 2, 20, 21, 3, 6, 12, 5, 13, 7, 18, 19, 16, 15, 8, 10, 11, 4, 9)]
PRACTICALS = dict(zip(('8461','8462','8463','8464','8465'), (BIOLOGY,CHEMISTRY,PHYSICS,TRILOGY,SYNERGY)))

# 8465 subject content and the position of each printed practical within it.
# The latter is used only on specimen rows that give an activity but no topic.
TOPICS = {
    '4.1.1': 'States of matter', '4.1.2': 'Atomic structure', '4.1.3': 'Cells in animals and plants',
    '4.1.4': 'Waves', '4.2.1': 'Systems in the human body', '4.2.2': 'Plants and photosynthesis',
    '4.3.1': 'Lifestyle and health', '4.3.2': 'Radiation and risk',
    '4.3.3': 'Preventing, treating and curing diseases', '4.4.1': 'The Earth’s atmosphere',
    '4.4.2': 'Ecosystems and biodiversity', '4.4.3': 'Inheritance', '4.4.4': 'Variation and evolution',
    '4.5.1': 'The periodic table', '4.5.2': 'Chemical quantities', '4.6.1': 'Forces and energy changes',
    '4.6.2': 'Structure and bonding', '4.6.3': 'Magnetism and electromagnetism', '4.7.1': 'Forces and motion',
    '4.7.2': 'Electricity', '4.7.3': 'Acids and alkalis', '4.7.4': 'The rate and extent of chemical change',
    '4.7.5': 'Atoms into ions and ions into atoms', '4.8.1': 'Carbon chemistry',
    '4.8.2': 'Resources of materials and energy',
}
PRACTICAL_TOPIC = ('4.1.1 4.1.1 4.1.3 4.1.3 4.1.4 4.1.4 4.2.1 4.2.1 4.2.2 4.2.2 4.4.1 4.4.2 '
                   '4.6.1 4.7.1 4.7.2 4.7.2 4.7.3 4.7.3 4.7.4 4.7.4 4.7.5').split()


def column(doc):
    """Positions of the printed reference cells in the displayed page coordinates."""
    rows = {}
    for page in doc:
        cells = []
        for block in page.get_text('dict', flags=3)['blocks']:
            for line in block.get('lines', []):
                rect = fitz.Rect(line['bbox']) * page.rotation_matrix
                if rect.x0 < .77 * page.rect.width:
                    continue
                text = ' '.join(''.join(span['text'] for span in line['spans']).split())
                if RP.search(text) or TOPIC.search(text):
                    cells.append(((rect.x0+rect.x1)/(2*page.rect.width),
                                  (rect.y0+rect.y1)/(2*page.rect.height), text))
        rows[page.number + 1] = cells
    return rows


def facets(question, rows, code):
    v = question['provenance']
    activities, topics = set(), set()
    for reg in v['scheme_regions']:
        left, top, right, bottom = reg['bbox']
        for x, y, text in rows[reg['page']]:
            if left <= x <= right and top <= y <= bottom:
                activities.update(int(i) for i in RP.findall(text))
                if code == '8465':
                    topics.update(TOPIC.findall(text))
    identifier = question['question_id']
    if any(i > len(PRACTICALS[code]) for i in activities):
        raise ValueError(f'{identifier}: unrecognised practical')
    if code == '8465':
        if not topics and activities and '_SAMPLE_' in identifier:
            topics = {PRACTICAL_TOPIC[i-1] for i in activities}
        # The Q4.3 skydiver explanation on p.13 has no printed reference.
        # Both surrounding tasks and the setup concern forces and motion.
        if (identifier == 'AQA_8465_2024_JUNE_4H_Q04_3' and not topics
                and v['scheme_source_sha256'] == '8cea79ce1b3a511778ea1c9e78839a9cbba95d749d947c130294df7a3a61bad4'
                and question['marks'] == 4):
            topics.add('4.7.1')
        if topics - TOPICS.keys() or not topics:
            raise ValueError(f'{identifier}: check Synergy topic references')
    if topics or activities:
        return [question['marks'], sorted(activities), sorted(topics)]


def build(sources):
    result, counts = {}, Counter()
    for row in json.loads((ROOT / 'data/packs/index.json').read_bytes())['packs']:
        path = ROOT / 'data/packs' / row['file']
        pid = path.stem
        if not re.match(r'^AQA_846[1-5]_', pid) or row.get('enabled') is False:
            continue
        code = pid[4:8]
        items = [q for q in json.loads(path.read_bytes())['questions']
                 if not q.get('historical_only') and q.get('include_in_custom_pool') is not False]
        if not items:
            continue
        digest, = {q['provenance']['scheme_source_sha256'] for q in items}
        path = sources / (digest + '.pdf')
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'{pid}: different mark scheme edition')
        with fitz.open(path) as doc:
            rows = column(doc)
        units = {}
        for q in items:
            data = facets(q, rows, code)
            if not data:
                continue
            key = q['question_id'].removeprefix(pid + '_')
            if not key.startswith('Q') or key in units:
                raise ValueError(f'{pid}: unexpected part {key}')
            units[key] = data
            counts[code] += int(bool(data[1]))
            counts['topics'] += int(bool(data[2]))
        if units:
            result[pid] = [digest, units]
    print(dict(counts))
    return result


def dump(item):
    return json.dumps(item, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    data = build(args.sources)
    output = ('// Generated by tools/boards/aqa/science_practice.py. Search only.\n'
              'export const activities = ' + dump(PRACTICALS) + ';\n'
              'export const topics = ' + dump(TOPICS) + ';\n'
              '// Scheme SHA-256 and exact part keys with [marks, activities, topics].\n'
              'export const sciencePractice = {\n'
              + ''.join('  ' + pid + ': ' + dump(v) + ',\n' for pid, v in sorted(data.items())) + '};\n')
    if args.write:
        OUTPUT.write_text(output, encoding='utf-8')
    elif OUTPUT.read_text(encoding='utf-8') != output:
        raise ValueError('Stale practical and topic index')
