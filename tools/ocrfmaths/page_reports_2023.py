"""Generate source-linked page reports for the staged 2023 H645 papers.

Usage: python tools/ocrfmaths/page_reports_2023.py /path/to/source-pdfs
The OCR question headings are linked to individual question or part scopes.
The report remains page-only, preserving figures and mathematical notation in the PDF.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.boards.ocr.science_reports import report_data

source = Path(sys.argv[1])
inventory = json.loads((ROOT / 'data/imports/ocrfmaths/inventory.json').read_text())
for component in ('Y420', 'Y421', 'Y422', 'Y431', 'Y432', 'Y433', 'Y434', 'Y435'):
    pid = f'OCR_H645_2023_JUNE_{component}'
    entry = next(p for p in inventory['papers'] if p['paper_id'] == pid)
    pack = json.loads((ROOT / f'data/packs/ocrfmaths/{pid}.json').read_text())
    document = entry['documents']['examiner_report']
    report, rejected = report_data(source / document['file_name'], document,
                                   {**pack['papers'][0], 'spec_code': component, 'paper_code': '01'},
                                   pack['questions'], '2026-12-01', 0)
    report['sections'] = [s for s in report['sections'] if s['heading'].startswith('Question')]
    if rejected or not report['sections']:
        raise ValueError(f'{pid}: unrecognized report headings: {rejected}')
    for index, section in enumerate(report['sections'], start=1):
        section['id'] = f's{index}'
    target = ROOT / f'data/imports/ocrfmaths/reports/{pid}.json'
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
