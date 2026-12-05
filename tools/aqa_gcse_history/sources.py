#!/usr/bin/env python3
"""Cache byte-verified public AQA GCSE History source files outside the repository."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.aqa_gcse_history.build import CATALOGUE, FILE, REAL_SERIES
from tools.boards.aqa.discover import catalogue_records
from tools.boards.common.cache import cache_resource, fetch_bytes
from tools.boards.common.packs import ROOT, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--html', type=Path, help='Use an existing copy of the public AQA catalogue')
    args = parser.parse_args()
    destination = args.directory.resolve()
    if destination == ROOT or ROOT in destination.parents:
        parser.error('Store source PDFs outside the working tree')
    destination.mkdir(parents=True, exist_ok=True)
    html = args.html.read_text() if args.html else fetch_bytes(CATALOGUE).decode()
    records = catalogue_records(html, '8145')
    candidates = [record for record in records
                  if (identity := FILE.fullmatch(record['file_name']))
                  and identity[3].upper() in REAL_SERIES and identity[2].upper() != 'INS']

    def cache(record):
        target = destination / 'pdf' / record['publisher_sha1']
        target.mkdir(parents=True, exist_ok=True)
        try:
            return cache_resource(record, target, destination / 'sha256')
        except (ValueError, OSError) as error:
            return {**record, 'error': str(error)}

    with ThreadPoolExecutor(max_workers=8) as pool:
        fetched = list(pool.map(cache, candidates))
    write_json(destination / 'resolved.json', {'records': records, 'fetched': fetched})
    missing = sum('error' in record for record in fetched)
    print(f'{len(fetched) - missing} of {len(fetched)} public AQA files verified')
    return bool(missing)


if __name__ == '__main__':
    raise SystemExit(main())
