#!/usr/bin/env python3
"""Link the archived OCR J587 examiner reports to the active scored questions.

Supply the archive PDFs under their original OCR filenames. Supply the active
question and mark scheme PDFs as PAPER_ID-paper.pdf and PAPER_ID-scheme.pdf.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

import fitz

from computing import question_targets
from extract import norm_part
from ocr_pages import (
    ROOT, QUESTION, SECTION, check_pack_sources, checksum, compact, paper_sections,
    read_json, read_markers, section_record, validate_toc, verify_identity,
)

ARCHIVE = 'https://pastpapers.papacambridge.com/directories/OCR/OCR-pastpapers/upload'
MIRROR = 'https://xtrapapers.co/papers/ocr/gcse/physical-education-9-1-j587-2016'
AUDIT = Path('data/imports/reports/ocr-source-audit.json')
PACKS = ROOT / 'data/packs'
COMPONENT_NAMES = {
    'P1': 'physical-factors-affecting-performance',
    'P2': 'socio-cultural-issues-and-sports-psychology',
}
# OCR document number, PDF pages, scoped sections, archive and mirror SHA-256.
SOURCES = {
    'OCR_J587_2018_JUNE_P1': (
        538184, 25, 26,
        '4ca1ffe14d46925b274e6210fef31cb08a5de657e48761d6a4c06fb89aa2af83',
        'd82bebce278cbcbaa2274d4ae62b82e06162385fdd2cc9531b06621acd50c5a3',
    ),
    'OCR_J587_2018_JUNE_P2': (
        538185, 19, 20,
        '4239cdc0dab71970ff39d12303da28c3dea2c85ec2de489900941bc003ef1e1a',
        '48e2c823bbaa853a3cf8342ed96948a28da2aeb16f632b54a8b8392b0855fa70',
    ),
    'OCR_J587_2019_JUNE_P1': (
        622573, 23, 29,
        'd8b83758b6554b337fc2b5def843a06871e8565c124c4ccfc9742a2e8b0373f6',
        '11b7bbca7c8d70cc3b0d39083c67b1afed9b8905f5ea57b52f2d8adc52794951',
    ),
    'OCR_J587_2019_JUNE_P2': (
        622574, 21, 34,
        'c9dbf9e9c024fe3613808444e7a2dd34627f2c5a23a0f4b3590c1778c06768c0',
        '53dc5795eca30b392ef88e64e12fc68cb2a1323fbccb9e5bf246ea7398e1c8c7',
    ),
    'OCR_J587_2020_AUTUMN_P1': (
        650901, 8, 0,
        '961df922f103855c218b62a7df863c05cad70e2bd27833e008f90fa372cef576',
        'eef452acc00c95b5438c8ed2bf3ca3eeb26c94a67ffae1776a668b0426bdf63e',
    ),
    'OCR_J587_2020_AUTUMN_P2': (
        650902, 8, 0,
        'f0a6ae51b2351c6b10304189a69c94408d0138788b404900d7a6be4276ea214d',
        '618ed735611c4c06aaf2e842878aead485f11202454f26b8cb7dc07e484fcd2c',
    ),
}
FIGURE_CONTINUATIONS = {
    ('OCR_J587_2018_JUNE_P1', 'Question 22(b)'): [19, 20, 21],
    ('OCR_J587_2019_JUNE_P1', 'Question 21 (b)'): [15, 16],
}
ALIGNMENT_NOTES = {
    'OCR_J587_2018_JUNE_P1': 'The Question 22(b) exemplar spans PDF pages 19–21. Page 20 contains only the handwritten continuation.',
    'OCR_J587_2018_JUNE_P2': 'The Section A divider has no overview text. The Section B overview and separate question comments are linked.',
    'OCR_J587_2019_JUNE_P1': 'Question 10 (i) and (ii) and Question 11 (i) and (ii) each have a shared comment on PDF page 8.',
    'OCR_J587_2019_JUNE_P2': 'The contents add a stray comma after Question 21 (a) (i). The body heading and booklet agree.',
    'OCR_J587_2020_AUTUMN_P2': 'The cover and first substantive overview paragraph identify J587/02. The running headers and overview heading wrongly identify Paper 1.',
}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def active_questions(numbered, overlay, paper_id):
    merged = {unit['question_id']: unit for unit in numbered}
    merged.update((unit['question_id'], unit) for unit in overlay if unit['paper_id'] == paper_id)
    return [unit for unit in merged.values() if not unit.get('historical_only')]


def relation(target, unit):
    if 'section' in target:
        return 'section' if unit['question_number'] in target['questions'] else None
    if unit['question_number'] != target['q']:
        return None
    expected = target['part']
    if not expected:
        return 'full_question'
    part = norm_part(unit.get('part_label', ''))
    if part == expected:
        return 'part'
    if part.startswith(expected + '('):
        return 'parent_part'
    return None


def verify_report(document, paper, expected_pages, general_only):
    paper_id = paper['paper_id']
    code = f"J587/0{paper['paper_code'][-1]}"
    season = 'Autumn' if general_only else 'Summer'
    cover = compact(document[0].get_text())
    if len(document) != expected_pages or not all(label in cover for label in (
        'GCSE', 'PHYSICAL EDUCATION', 'Examiners’ report', f"{code} {season} {paper['year']} series",
    )):
        raise ValueError(f'{paper_id}: unexpected report cover or page count')
    if general_only:
        # The /02 report has an /01 running header, but its cover and body agree.
        if f'{code} is one of two examined components' not in compact(document[2].get_text()):
            raise ValueError(f'{paper_id}: paper overview does not identify {code}')
        if 'Reports for the Autumn 2020 series will provide a broad commentary' not in compact(document[1].get_text()):
            raise ValueError(f'{paper_id}: expected the Autumn 2020 broad-commentary notice')
    else:
        verify_identity(document, paper, 'jpe', secondary=False)


def scoped_sections(document, paper_id, active, groups):
    toc, body, page_text = read_markers(document)
    if paper_id == 'OCR_J587_2019_JUNE_P2':
        toc = [(page, title.removesuffix(',') if title == 'Question 21 (a) (i),' else title)
               for page, title in toc]
    validate_toc(paper_id, toc, body)
    support_page = max(page_text)
    if not any(line.text == 'Supporting you' for line in page_text[support_page]):
        raise ValueError(f'{paper_id}: report support boundary missing')
    end = (support_page, 0, '')
    sections = []
    for start, stop in zip(body, body[1:] + [end], strict=True):
        _, _, heading = start
        if QUESTION.match(heading):
            targets = question_targets(paper_id, heading)
            if not all(any(relation(t, unit) for unit in active) for t in targets):
                raise ValueError(f'{paper_id}: {heading} has no matching active scored unit')
        elif (match := SECTION.match(heading)) and heading.endswith(' overview'):
            letter = match[1].upper()
            targets = [{'section': letter, 'questions': sorted(groups[letter], key=int)}]
        else:
            # Paper-wide commentary and the empty June 2018 Paper 2 divider.
            continue
        section = section_record(heading, targets, start, stop, page_text, assets=True)
        if continuation := FIGURE_CONTINUATIONS.get((paper_id, heading)):
            figure = next(f for f in section['figures'] if f.get('page') == continuation[0])
            figure.pop('page')
            figure['pages'] = continuation
            section['pages'] = sorted(set(section['pages']) | set(continuation))
        section['id'] = f's{len(sections) + 1}'
        sections.append(section)
    return sections


def scope_evidence(active, sections):
    counts = Counter(part=0, shared_part=0, parent_part=0, full_question=0, section=0,
                     section_supplement=0, paper=0)
    unscoped, undiscussed = [], []
    for unit in active:
        matches = set()
        for section in sections:
            for target in section['targets']:
                kind = relation(target, unit)
                if kind:
                    matches.add('shared_part' if kind == 'part' and len(section['targets']) > 1 else kind)
        strongest = next((kind for kind in ('part', 'shared_part', 'parent_part', 'full_question', 'section')
                          if kind in matches), None)
        if strongest:
            counts[strongest] += 1
            if strongest != 'section' and 'section' in matches:
                counts['section_supplement'] += 1
        else:
            unscoped.append(unit['question_id'])
        if strongest in (None, 'section'):
            undiscussed.append(unit['question_id'])
    if not sections:
        counts['paper'] = len(active)
        undiscussed = []
    return counts, unscoped, undiscussed


def build_archive(pdf_dir, paper_id, overlay, date):
    doc_number, page_count, section_count, digest, mirror_digest = SOURCES[paper_id]
    pack = read_json(PACKS / 'jpe' / f'{paper_id}.json')
    paper, = pack['papers']
    filename = f"{doc_number}-examiners-report-{COMPONENT_NAMES[paper['paper_code']]}.pdf"
    report_pdf = pdf_dir / filename
    question_pdf = pdf_dir / f'{paper_id}-paper.pdf'
    scheme_pdf = pdf_dir / f'{paper_id}-scheme.pdf'
    numbered = pack['questions']
    active = active_questions(numbered, overlay, paper_id)
    check_pack_sources(paper_id, numbered + active, question_pdf, scheme_pdf)
    if checksum(report_pdf) != digest:
        raise ValueError(f'{filename}: archived PDF differs from the reviewed file')
    general_only = section_count == 0
    with fitz.open(question_pdf) as document:
        groups = paper_sections(document, numbered)
    if groups != {'A': {str(n) for n in range(1, 21)}, 'B': {'21', '22', '23'}}:
        raise ValueError(f'{paper_id}: unexpected printed question-paper sections')
    with fitz.open(report_pdf) as document:
        verify_report(document, paper, page_count, general_only)
        sections = [] if general_only else scoped_sections(document, paper_id, active, groups)
    if len(sections) != section_count:
        raise ValueError(f'{paper_id}: expected {section_count} scoped sections, found {len(sections)}')

    source_url = f'{ARCHIVE}/{filename}'
    coverage = 'general_only' if general_only else 'page_only'
    general = [3, 4, 5, 6] if general_only else [4]
    report = {
        'format': 'examiner-report-text-v1',
        'paper_id': paper_id,
        'subject_id': paper['subject_id'],
        'coverage_status': coverage,
        'source_kind': 'examiner_report',
        'source_host': 'public_archive',
        'source_url': source_url,
        'source_pages': page_count,
        'source_sha256': digest,
        'extracted_on': date,
        'review_status': 'model_reviewed',
        'general': {'pages': general, 'paras': []},
        'sections': sections,
    }
    scopes, unscoped, undiscussed = scope_evidence(active, sections)
    if undiscussed:
        report['verified_undiscussed_question_ids'] = undiscussed
    mirror_series = 'november' if general_only else 'june'
    reason = (
        'The OCR-authored PDF is available from a verified public archive. The original OCR URL returned HTTP 404. '
        + ('The Autumn 2020 notice and substantive pages 3–6 provide broad paper commentary.'
           if general_only else 'The report headings and page ranges were aligned to the checksum-matched question paper and active scored parts.')
    )
    evidence = {
        'status': 'verified_published', 'units': len(active), 'checked_at': date,
        'source_url': source_url, 'source_host': 'public_archive', 'source_kind': 'examiner_report',
        'source_sha256': digest, 'source_pages': page_count,
        'checked_archival_url': f'https://www.ocr.org.uk/Images/{filename}',
        'direct_ocr_http_status': 404, 'archive_http_status': 200,
        'verification_mirror_url': f"{MIRROR}/{paper['year']}-{mirror_series}-series/{filename}/raw",
        'verification_mirror_sha256': mirror_digest,
        'verification_method': 'All pages have matching text after excluding the mirror watermark, and matching embedded image digests.',
        'question_source_url': paper['full_paper_pdf_url'],
        'question_source_sha256': checksum(question_pdf),
        'scheme_source_url': paper['full_mark_scheme_pdf_url'],
        'scheme_source_sha256': checksum(scheme_pdf),
        'coverage_status': coverage, 'scoped_sections': len(sections), 'scopes': scopes,
        'overview_pages': general, 'units_without_scoped_link': unscoped, 'reason': reason,
    }
    if undiscussed:
        evidence['verified_undiscussed_question_ids'] = undiscussed
    if note := ALIGNMENT_NOTES.get(paper_id):
        evidence['mapping_note'] = note
    return report, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', required=True, type=Path)
    parser.add_argument('--date', default='2026-12-01')
    args = parser.parse_args()
    packs = read_json(PACKS / 'index.json')['packs']
    if not any(entry['file'] == 'jpe-scored-parts.json' and entry.get('enabled') is not False for entry in packs):
        raise ValueError('Expected the active J587 scored-parts pack')
    overlay = read_json(PACKS / 'jpe-scored-parts.json')['questions']
    outputs = [build_archive(args.pdf_dir, paper_id, overlay, args.date) for paper_id in SOURCES]
    audit_path = ROOT / AUDIT
    audit = read_json(audit_path)
    for report, evidence in outputs:
        paper_id = report['paper_id']
        audit['papers'][paper_id].update(evidence)
        write_json(ROOT / f'data/reports/jpe/{paper_id}.json', report)
        print(f"{paper_id}: {len(report['sections'])} scoped sections, {evidence['units']} scored units")
    write_json(audit_path, audit)


if __name__ == '__main__':
    main()
