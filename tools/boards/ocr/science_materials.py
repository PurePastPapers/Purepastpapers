"""Reviewed insert covers for OCR GCSE science and misdirected question links.

The catalogue is the shared source of these links. Packs inherit paper fields in
the content repository. Do not attach material based on the subject alone.
"""
import json
from pathlib import Path

SHEETS = json.loads(Path(__file__).with_name('science_sheets.json').read_text(encoding='utf-8'))
BY_PAPER = {}
for sheet in SHEETS:
    for component in sheet['components']:
        key = f"OCR_{sheet['code']}_{sheet['year']}_{sheet['series'].upper()}_{component}"
        if key in BY_PAPER:
            raise ValueError(f'Two science sheets for {key}')
        BY_PAPER[key] = sheet

# OCR's 753529 cover reads J260/06, Chemistry, 19 May 2025, 95 marks.
# The enlarged member of the official series ZIP reads J260/08, 9 June,
# 75 marks. SHA-256 2c7aed9fa41fcc863878c31c6364da1500e0f05f397834ff7ad1956bdb55cd4d.
WRONG_PDF = 'https://www.ocr.org.uk/Images/753529-question-paper-combined-science.pdf'
ALTERNATIVE = {
    'kind': 'question_paper',
    'label': 'Enlarged paper (OCR ZIP, open J260-08 QP A4 18pt Jun25.pdf)',
    'url': 'https://www.ocr.org.uk/Images/753531-modified-papers.zip',
}


# OCR download 704951 now serves the J248/02 mark scheme (SHA-256
# eba9411248659583846e5110502ad588ef1865f52d50a28c65f2fbcb50bc5278).
# The 704955 collection of modified papers also omits /02. Leave the
# existing paper and its original source digest in the bank.
CHEMISTRY_ANSWERS = 'https://www.ocr.org.uk/Images/704951-question-paper-paper-2.pdf'


def check_paper_link(paper):
    if (paper['paper_id'] == 'OCR_J248_2023_JUNE_02'
            and paper.get('full_paper_pdf_url') == CHEMISTRY_ANSWERS):
        if paper['official_paper_code'] != 'J248/02' or paper.get('total_marks') != 90:
            raise ValueError('Review the June 2023 J248/02 paper identity')
        paper.pop('full_paper_pdf_url')
        paper['assessment_note'] = (
            'OCR’s download for this question paper currently opens a mark scheme. '
            'Use the original questions in the practice bank.'
        )


def attach_science_materials(paper):
    check_paper_link(paper)
    pid = paper['paper_id']
    if pid not in BY_PAPER:
        return
    entry = BY_PAPER[pid]
    expected_code = f"{entry['code']}/{paper['paper_code']}"
    if (paper['official_paper_code'] != expected_code or paper['year'] != entry['year']
            or paper['series'] != entry['series'] or paper['paper_code'] not in entry['components']):
        raise ValueError(f'Paper identity changed for {pid}')
    items = paper.setdefault('assessment_resources', [])
    if pid == 'OCR_J260_2025_JUNE_08' and paper.get('full_paper_pdf_url') == WRONG_PDF:
        if not paper.get('resources_only') or paper['total_marks'] != 75:
            raise ValueError('Review J260/08 before publishing a new question bank')
        paper.pop('full_paper_pdf_url')
        paper['assessment_note'] = (
            'For J260/08, open Modified/J260-08 QP A4 18pt Jun25.pdf in the OCR ZIP. '
            'The standard download currently opens the wrong component. '
            'The enlarged paper has a different layout.'
        )
        if ALTERNATIVE not in items:
            items.append(ALTERNATIVE.copy())
    if not any(item['url'] == entry['url'] for item in items):
        items.append({'kind': 'science_sheet', 'label': entry['label'], 'url': entry['url']})
