#!/usr/bin/env python3
"""Index scoped feedback from public AQA 7262/W examiner reports.

Run from repository root: python tools/drama/aqa_reports.py /path/to/7262
Preserve printed heading boundaries and link to the complete official report.
Source heading and page assertions guard against unreviewed changed inputs.
"""
import hashlib, json, re, sys
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'data/imports/aqadrama/assessment-sources.json'
OUT = ROOT / 'data/imports/aqadrama/reports'
INDEX = ROOT / 'data/imports/aqadrama/report-index.json'
SID = 'AQA_ALEVEL_DRAMA_7262'
# Checked against the publisher reports, not inferred from papers. Missing headings
# remain unasserted; Q19/Q20 whole-text overviews in 2023 are included separately.
EXPECTED = {
  2022: [*(str(n) for n in range(1, 15)), '15.1','15.2','15.3','16.1','16.2','16.3','17.1','17.2','17.3','18.1','18.2','18.3','19.1','19.2','19.3','20.1','20.2','20.3',*(str(n) for n in range(21,25))],
  2023: [*(str(n) for n in range(1, 21)), *(f'{n}.{p}' for n in range(15,21) for p in range(1,4)), *(str(n) for n in range(21,25))],
  2024: [*(str(n) for n in range(1,15)), *(f'{n}.{p}' for n in range(15,23) for p in range(1,4)), *(str(n) for n in range(23,27))],
  2025: [*(str(n) for n in range(1,23)), *(f'{n}.{p}' for n in range(15,23) for p in range(1,4)), *(str(n) for n in range(23,27))],
}
# 2025 Q15–18 have no report-level whole-question headings.
EXPECTED[2025] = [x for x in EXPECTED[2025] if x not in ('15','16','17','18')]
# In 2023 only 19 and 20 have report-level whole-text headings.
EXPECTED[2023] = [x for x in EXPECTED[2023] if x not in ('15','16','17','18')]
HEADING = re.compile(r'^Q\s*\.?\s*(\d{1,2})\s*(?:\.\s*(\d))?\s*(?:\.)?(?:\s+(?:Three Sisters|The Convert))?\s*$', re.I)
BARE_PART = re.compile(r'^(1[5-9]|2[0-2])\.\s*(1|2|3)$')
SECTION = re.compile(r'^Section\s+([ABC])$', re.I)


def extract_bullets(pdf, year, headings):
    """Collect printed bullet paragraphs after reviewed headings, with source pages.

    A new heading or section closes a paragraph. Unbulleted remarks are deliberately
    omitted; links retain access to the complete report. Headings for set texts are
    removed by detecting a standalone, unpunctuated line immediately before a question.
    """
    rows = []
    for page in list(pdf)[2:-1]:
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                text = ''.join(span['text'] for span in line['spans']).strip()
                y = line['bbox'][1]
                if text and 50 <= y < page.rect.height - 60 and not text.startswith('©') and not re.fullmatch(r'\d+ of \d+', text):
                    rows.append((page.number + 1, text))
    data = {}; current = None; paragraph = []; pages = set(); active = False
    ordered = [h[0] for h in headings]; next_heading = 0
    titles = {'Antigone', 'Much Ado about Nothing', 'A Servant to Two Masters', 'Hedda Gabler', 'Caucasian Chalk Circle', 'The Caucasian Chalk Circle', 'Accidental Death of an Anarchist', 'Jerusalem', 'Yerma', 'The Glass Menagerie', 'Metamorphosis', 'Our Country’s Good', 'Cloud Nine', 'Bronte', 'Brontë', 'Three Sisters', 'The Convert'}
    def flush():
        nonlocal paragraph, pages, active
        if current and paragraph:
            text = ' '.join(paragraph)
            text = re.sub(r'(?<=\w)- (?=\w)', '-', text)
            data.setdefault(current, []).append((text, sorted(pages)))
        paragraph = []; pages = set(); active = False
    for i, (page, text) in enumerate(rows):
        sec = SECTION.fullmatch(text)
        match = HEADING.fullmatch(text) or BARE_PART.fullmatch(text)
        ref = None
        if match:
            ref = str(int(match[1])) + ('.' + match[2] if match[2] else '')
            if ref not in EXPECTED[year]: ref = None
        if text == 'Question Paper Note':
            flush(); break
        if sec:
            flush(); current = 'section_' + sec[1].upper(); continue
        if text in titles:
            flush()
            if not (current and current.isdigit() and 15 <= int(current) <= 22): current = None
            continue
        if ref and next_heading < len(ordered) and ref == ordered[next_heading]:
            flush(); current = ref; next_heading += 1; continue
        if text == '•':
            flush(); active = True; continue
        if not active: continue
        paragraph.append(text); pages.add(page)
    flush()
    return data

def main(source_dir):
    inventory = json.loads(SRC.read_text())['records']
    entries = {}
    OUT.mkdir(parents=True, exist_ok=True)
    for year in EXPECTED:
        name = f'AQA-7262W-WRE-JUN{year % 100:02d}.PDF'
        record = next(r for r in inventory if r['file_name'] == name)
        path = source_dir / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != record['sha256']:
            raise ValueError(f'{name}: checksum mismatch')
        pdf = fitz.open(path)
        headings = []
        section = None
        for page in list(pdf)[2:]:
            for text in page.get_text('text').splitlines():
                line = text.strip()
                sec = SECTION.fullmatch(line)
                if sec:
                    section = sec[1].upper()
                    continue
                match = HEADING.fullmatch(line)
                if not match:
                    match = BARE_PART.fullmatch(line)
                if not match: continue
                number, part = int(match[1]), match[2]
                if not 1 <= number <= 26: continue
                ref = str(number) + ('.' + part if part else '')
                # Errant body text such as “Q 1.” is not a reviewed heading.
                if ref not in EXPECTED[year] or any(x[0] == ref for x in headings): continue
                headings.append((ref, page.number + 1, section))
        found = {x[0] for x in headings}
        missing = set(EXPECTED[year]) - found
        if missing: raise ValueError(f'{year}: missing reviewed headings: {sorted(missing)}')
        extracted = extract_bullets(pdf, year, headings)
        sections = []
        for ref, page, section in headings:
            number, _, part = ref.partition('.')
            targets = [{'q': ref}]
            if not part and 15 <= int(number) < (21 if year in (2022, 2023) else 23):
                targets = [{'q': f'{number}.{p}'} for p in range(1, 4)]
            bullets = extracted.get(ref, [])
            # Two reviewed non-bullet report statements are useful shared context.
            if year == 2022 and ref == '21':
                bullets = [('So few students selected Q 21 that it is not possible to offer a report on this option.', [22])]
            if year == 2025 and ref == '22':
                bullets = [('Very few students appear to have studied this play, and these comments are based on the work of a very small number of students.', [20])]

            pages = sorted({page, *(p for _, pp in bullets for p in pp)})
            sections.append({'id': 'q'+ref.replace('.','_'), 'heading': 'Question '+ref,
                             'targets': targets, 'pages': pages,
                             'paras': [{'k': 'p', 't': text} for text, _ in bullets]})
        # Section C remarks precede individual question headings, so share only
        # with the live-theatre questions for the corresponding paper.
        section_bullets = extracted.get('section_C', [])
        if section_bullets:
            start = 21 if year in (2022, 2023) else 23
            sections.insert(0, {'id': 'section_c', 'heading': 'Section C feedback',
                'targets': [{'section': 'C', 'questions': [str(n) for n in range(start, start + 4)]}],
                'pages': sorted({p for _, pp in section_bullets for p in pp}),
                'paras': [{'k': 'p', 't': text} for text, _ in section_bullets]})
        paper_id = f'AQA_7262_{year}_JUNE_W'
        report = {'format': 'examiner-report-text-v1', 'paper_id': paper_id,
                  'subject_id': SID, 'source_url': record['url'], 'source_sha256': digest,
                  'source_pages': len(pdf), 'source_kind': 'examiner_report',
                  'coverage_status': 'partial',
                  'verification': {'method': 'Manual inspection of extracted PDF heading text, sampled paragraph boundaries and page numbers; source SHA-256 checked against AQA catalogue inventory', 'verifier': 'Codex AQA report mapping', 'visual_page_review': False},
                  'note': 'Printed bullet feedback and two reviewed non-bullet statements are transcribed under their question headings. Other unbulleted remarks are omitted; use the linked official PDF for full context. Whole-text headings cover all three parts. Absence of a comment is not asserted.',
                  'sections': sections}
        (OUT / f'{paper_id}.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
        entries[paper_id] = {'file': f'aqadrama/{paper_id}.json', 'source_url': record['url'], 'source_kind': 'examiner_report',
                            'sections': len(sections)}
        print(year, len(sections), 'headings;', sum(bool(s['paras']) for s in sections), 'with bullet text;', sum(len(s['paras']) for s in sections), 'paragraphs')
    INDEX.write_text(json.dumps({'papers': entries}, ensure_ascii=False, indent=2)+'\n')

if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
