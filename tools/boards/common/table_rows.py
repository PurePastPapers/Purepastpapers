"""Reproduce verified question and marking rows from the original editions.

python3 -m tools.boards.common.table_rows j560 /path/to/sha256-pdfs [--write]
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path

import fitz

from tools.boards.aqa.science_render import render
from tools.boards.common import reviewed_regions


@lru_cache(None)
def review(code):
    return json.loads(Path(__file__).with_name(f'table-{code}.json').read_bytes())


def apply(code, pid, questions, assets, qpath, mpath):
    entries = review(code)
    if pid in entries:
        with fitz.open(qpath) as qp, fitz.open(mpath) as ms:
            reviewed_regions.apply(entries, pid, questions, assets, qp, ms, render)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code')
    parser.add_argument('sources', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    entries = review(args.code)
    slug = next(iter(entries.values()))['bank']
    indent = 1 if slug.startswith(('edx', 'btec', 'wjec')) else 2
    reviewed_regions.replay(entries, args.sources, render, args.write, indent=indent)
