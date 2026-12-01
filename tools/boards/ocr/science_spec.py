#!/usr/bin/env python3
"""Extract the numbered written-exam content of OCR A-level science specifications."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import fitz

from tools.boards.ocr.discover import write_json

REPO = Path(__file__).resolve().parents[3]
MODULE = re.compile(r'^Module ([1-6]):\s*(.+)$', re.I)
SECTION = re.compile(r'^([1-6]\.\d+(?:\.\d+)?)\s+([A-Z].*)$')
OUTCOME = re.compile(r'^\(([a-z]{1,2})\)\s*(.*)')


def spec_tree(config, path):
    prefix, qual = config['sp_prefix'], config['qualification_code']
    sections, points = [], []
    module = topic = point = current = None
    with fitz.open(path) as document:
        cover = ' '.join(document[0].get_text().split())
        match = re.search(r'Version\s+\d+(?:\.\d+)+\s*\([A-Za-z]+\s+\d{4}\)', cover)
        if qual not in cover or not match:
            raise ValueError(f'Unidentified specification cover for {qual}')
        version = match[0]
        in_content = False
        for page in document:
            lines = [line for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']
                     for line in block['lines'] if line['dir'] == (1.0, 0.0)]
            for line in sorted(lines, key=lambda row: (round(row['bbox'][1]), row['bbox'][0])):
                x, y, _, _ = line['bbox']
                if y > page.rect.height - 35 or x < 36 or x > 300:
                    continue
                spans = line['spans']
                text = ' '.join(''.join(span['text'] for span in spans).replace('\x07', '').split())
                if re.match(r'2c\. Content of modules', text, re.I):
                    in_content = True
                if not in_content:
                    continue
                if re.match(r'2d\.\s*Prior knowledge', text, re.I):
                    in_content = False
                    break
                if match := MODULE.fullmatch(text):
                    number, title = match.groups()
                    module = {'id': f'{prefix}_M{number}', 'title': f'Module {number}: {title}', 'topics': []}
                    sections.append(module)
                    topic = point = current = None
                elif (match := SECTION.fullmatch(text)) and x < 100 and spans[0]['size'] >= 11.5:
                    code, title = match.groups()
                    if code == '1.2' or code.startswith('1.2.'):
                        topic = point = current = None
                        continue
                    if code.count('.') == 1:
                        topic = {'id': f'{prefix}_{code}', 'title': title, 'code': code, 'kind': 'topic', 'points': []}
                        module['topics'].append(topic)
                        point = current = None
                    elif topic and code.rsplit('.', 1)[0] == topic['code']:
                        point = {'id': f'{prefix}_{code}', 'title': title, 'code': code, 'content': [],
                                 'official_reference': {'section': code, 'component': qual,
                                                        'source_page': page.number + 1},
                                 'as_reference': int(code[0]) <= 4, 'a_level_only': int(code[0]) > 4}
                        topic['points'].append(point)
                        points.append(point['id'])
                        current = None
                elif point and 40 <= x <= 98 and y > 46 and (match := OUTCOME.match(text)):
                    letter, outcome = match.groups()
                    if len(letter) == 1:
                        point['content'].append(f'({letter}) {outcome}'.rstrip())
                        current = len(point['content']) - 1
                    elif current is not None:
                        point['content'][current] += f' {text}'
                elif point and current is not None and 59 <= x <= 155 and text and not text.startswith(
                        ('Cambridge OCR', 'Version ', 'Learning outcomes', 'Learners should')):
                    point['content'][current] += f' {text}'
            if sections and not in_content:
                break
    if len(sections) != 6 or len(points) != len(set(points)):
        raise ValueError(f'Expected six complete modules with unique points, got {len(sections)}')
    for section in sections:
        for topic in section['topics']:
            if not topic['points']:
                raise ValueError(f"Empty topic {topic['code']}")
            for point in topic['points']:
                if not point['content']:
                    point['content'] = [point['title']]
    specs = {}
    for component, item in config['components'].items():
        specs[f'{qual}/{component}'] = {k: item[k] for k in ('title', 'marks', 'minutes', 'modules')}
    return {
        'subject_id': config['subject_id'], 'sections': sections, 'point_order': points,
        'official_source_url': config['specification_url'], 'specification_version': version,
        'official_source': {'title': f"OCR A Level {config['subject']} A ({qual}) specification",
                            'url': config['specification_url'], 'version': version,
                            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()},
        'order_status': 'verified', 'components': specs,
        'notes': 'Official numbered OCR content in specification order. The separate practical endorsement is excluded.',
    }


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config', type=Path)
    cli.add_argument('pdf', type=Path)
    args = cli.parse_args()
    configuration = json.loads(args.config.read_text())
    output = spec_tree(configuration, args.pdf)
    write_json(REPO / 'data/specs' / f"{configuration['subject_id']}.json", output)
    print(configuration['qualification_code'], len(output['point_order']), output['specification_version'])
