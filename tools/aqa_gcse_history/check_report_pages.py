#!/usr/bin/env python3
"""Check the exact question headings of every linked page in cached AQA reports."""

import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.aqa_gcse_history.build import open_verified
from tools.boards.common.packs import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    fetched = {row['publisher_sha1']: row for row in manifest['fetched']}
    published = {row['url']: row for row in manifest['records'] if row['kind'] == 'examiner_report'}
    report_dir = ROOT / 'data/imports/aqagcsehistory/reports'
    checked = 0
    documents = {}
    with ExitStack() as stack:
        for path in sorted(report_dir.glob('*.json')):
            record = json.loads(path.read_text())
            url = record['source_url']
            if url not in documents:
                doc, source = open_verified(published[url], fetched)
                documents[url] = stack.enter_context(doc), source['sha256']
            doc, digest = documents[url]
            assert digest == record['source_sha256'], path.name
            for section in record['sections']:
                target, = section['targets']
                number = int(target['q'])
                assert target['option'] == record['paper_id'].split('_')[-1], path.name
                for page in section['pages']:
                    heading = re.compile(f'Question 0?{number}[.:]?', re.I)
                    lines = doc[page - 1].get_text().splitlines()
                    assert any(heading.fullmatch(' '.join(line.split())) for line in lines), (path.name, number, page)
                    checked += 1
    print(f'Checked {checked} exact question-page headings across {len(documents)} public examiner reports')


if __name__ == '__main__':
    main()
