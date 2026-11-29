#!/usr/bin/env python3
"""Write the official Cambridge Technical learning-outcome trees for L3 Business and Sport.

Leaves are the units' printed learning outcomes (LO1, LO2, ...), titled as OCR prints them
(Business Units 1-3: unit specifications v3; Sport Units 1 and 3: v2 March 2016 and v8
November 2023). Earlier placeholder ids are migrated through legacy_ids: they named the
same outcomes except Business Unit 1, whose seven placeholders omitted LO7 (why businesses
plan) and called LO8 "1.7".
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

UNITS = {
    'OCR_L3_BUS_CTEC': ('OCR_L3BUS', [
        ('U1', 'Unit 1: The business environment', 'Externally examined · mandatory', [
            'Understand different types of businesses and their objectives',
            'Understand how the functional areas of businesses work together to support the activities of businesses',
            'Understand the effect of different organisational structures on how businesses operate',
            'Be able to use financial information to check the financial health of businesses',
            'Understand the relationship between businesses and stakeholders',
            'Understand the external influences and constraints on businesses and how businesses could respond',
            'Understand why businesses plan',
            'Be able to assess the performance of businesses to inform future business activities',
        ], {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 8}),
        ('U2', 'Unit 2: Working in business', 'Externally examined · mandatory', [
            'Understand protocols to be followed when working in business',
            'Understand factors that influence the arrangement of business meetings',
            'Be able to use business documents',
            'Be able to prioritise business tasks',
            'Understand how to communicate effectively with stakeholders',
        ], {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}),
        ('U3', 'Unit 3: Business decisions', 'Externally examined · optional', [
            'Understand factors to be taken into account when making business decisions',
            'Be able to use financial data to inform business decisions',
            'Understand how human resource information informs business decisions',
            'Understand how marketing information informs business decisions',
            'Be able to use resource, project and change management information to inform business decisions',
            'Be able to use information to make and justify business decisions',
        ], {}),
    ]),
    'OCR_L3_SPORT_CTEC': ('OCR_L3SPORT', [
        ('U1', 'Unit 1: Body systems and the effects of physical activity', 'Externally examined · mandatory', [
            'Understand the skeletal system in relation to exercise and physical activity',
            'Understand the muscular system in relation to exercise and physical activity',
            'Understand the cardiovascular system in relation to exercise and physical activity',
            'Understand the respiratory system in relation to exercise and physical activity',
            'Understand the different energy systems in relation to exercise and physical activity',
        ], {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}),
        ('U3', 'Unit 3: Sports organisation and development', 'Externally examined · mandatory', [
            'Understand how sport in the UK is organised',
            'Understand sports development',
            'Understand how the impact of sports development can be measured',
            'Understand sports development in practice',
        ], {1: 1, 2: 2, 3: 3, 4: 4}),
    ]),
}


def leaf(prefix, unit, n):
    return f'{prefix}_{unit}_LO{n}'


def main():
    for subject, (prefix, units) in UNITS.items():
        sections, order, legacy = [], [], {}
        for unit, title, note, outcomes, old in units:
            points = []
            for n, text in enumerate(outcomes, 1):
                pid = leaf(prefix, unit, n)
                points.append({'id': pid, 'code': f'LO{n}', 'title': text})
                order.append(pid)
            for o, n in old.items():
                legacy[f'{prefix}_{unit}_{unit[1:]}.{o}'] = [leaf(prefix, unit, n)]
            sections.append({'id': f'{prefix}_SEC_{unit}', 'title': title, 'note': note,
                             'topics': [{'id': f'{prefix}_{unit}', 'code': unit[1:], 'title': title.split(': ', 1)[1],
                                         'kind': 'topic', 'points': points}]})
        spec = {'subject_id': subject, 'sections': sections, 'legacy_ids': legacy, 'point_order': order}
        (REPO / 'data/specs' / f'{subject}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n')
        # Keep the seed source in step so `npm run seed` reproduces the same leaves.
        seed = REPO / 'tools/seed/specs/alevel-humanities.mjs'
        text = seed.read_text()
        block = re.search(rf'\n  {subject}: \[\n.*?\n  \],\n', text, re.S)
        lines = [f'\n  {subject}: [']
        for unit, title, note, outcomes, _ in units:
            lines.append(f"    {{ key: '{unit}', title: '{title}', note: '{note}', topics: [")
            lines.append(f"      ['{unit}', '{unit[1:]}', '{title.split(': ', 1)[1]}', [")
            lines += [f"        'LO{n}|{o}'," for n, o in enumerate(outcomes, 1)]
            lines.append('      ]],')
            lines.append('    ] },')
        lines.append('  ],\n')
        seed.write_text(text.replace(block.group(0), '\n'.join(lines)))
        print(subject, len(order), 'leaves', len(legacy), 'legacy ids')
    add_migrations()


def add_migrations():
    """Insert only these subjects' aliases. tools/write_spec_migrations.py would regenerate the
    whole file from data/specs and drop hand-maintained aliases of other subjects."""
    path = REPO / 'js/config/spec-id-migrations.js'
    text = path.read_text()
    entries = []
    for subject in UNITS:
        for old, new in json.loads((REPO / 'data/specs' / f'{subject}.json').read_text())['legacy_ids'].items():
            existing = re.search(rf'\n  "{re.escape(old)}": (\[.*?\])', text, re.S)
            if existing:
                if json.loads(existing.group(1)) != new:
                    raise ValueError(f'Conflicting alias {old}')
                continue
            entries.append(f'  "{old}": ' + json.dumps(new, indent=2).replace('\n', '\n  '))
    if entries:
        body, tail = text.rstrip().rsplit('\n});', 1)
        text = body.rstrip().rstrip(',') + ',\n' + ',\n'.join(entries) + '\n});\n'
        path.write_text(text)
    current = re.findall(r'^  "', text, re.M)
    print(len(current), 'legacy ids in total')


if __name__ == '__main__':
    main()
