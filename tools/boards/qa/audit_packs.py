#!/usr/bin/env python3
"""Independently check staged A-level board packs against the cached publisher PDFs.

python tools/boards/qa/audit_packs.py --sources ../sources --sources /path/to/ocr/pdfs aqamaths
Use --require-complete to reject partial papers, --require-reviewed to require reviewed
Practice-eligible units, and --registered to check the runtime indexes.
A named bank with no packs is a failure. This tool never changes pack or source files.
"""
import argparse
import base64
from collections import Counter
from contextlib import ExitStack
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unicodedata

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BANKS = {
    'aqamaths': 'AQA_ALEVEL_MATH_7357', 'aqabiology': 'AQA_ALEVEL_BIO_7402',
    'aqachem': 'AQA_ALEVEL_CHEM_7405', 'aqaphysics': 'AQA_ALEVEL_PHYS_7408',
    'aqacs': 'AQA_ALEVEL_CS_7517', 'ocrbiology': 'OCR_ALEVEL_BIO_H420',
    'ocrphysics': 'OCR_ALEVEL_PHYS_H556', 'ocrfmaths': 'OCR_ALEVEL_FMATH_H645',
}
TARIFF = {'AQA': re.compile(r'\[\s*(\d{1,2})\s*marks?\s*\]', re.I),
          'OCR': re.compile(r'\[\s*(\d{1,2})\s*\]')}


def load(path):
    return json.loads(path.read_text())


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cached_pdfs(directories):
    index, inodes = {}, set()
    for directory in directories:
        for path in directory.rglob('*'):
            if path.suffix.lower() != '.pdf' and not re.fullmatch('[a-f0-9]{64}', path.name):
                continue
            stat = path.stat()
            inode = stat.st_dev, stat.st_ino
            if inode in inodes:
                continue
            inodes.add(inode)
            with path.open('rb') as stream:
                if stream.read(5) != b'%PDF-':
                    continue
                stream.seek(0)
                index[hashlib.file_digest(stream, 'sha256').hexdigest()] = path
    return index


def check(condition, message):
    if not condition:
        raise ValueError(message)


def region_boxes(pdf, regions):
    check(regions, 'no source regions')
    for band in regions:
        number = band['page']
        check(type(number) is int and 1 <= number <= len(pdf), f'invalid PDF page {number}')
        page = pdf[number - 1]
        if 'bbox_points' in band:
            rect = fitz.Rect(band['bbox_points'])
        else:
            box = band['bbox']
            check(len(box) == 4 and all(0 <= v <= 1 for v in box), f'invalid normalized box {box}')
            rect = fitz.Rect(*(v * (page.rect.width if i % 2 == 0 else page.rect.height)
                               for i, v in enumerate(box)))
        check(page.rect.contains(rect) and not rect.is_empty, f'invalid PDF rectangle {rect}')
        yield page, rect


def source_regions(pdf, regions):
    return normalized(' '.join(page.get_textbox(rect * page.derotation_matrix)
                               for page, rect in region_boxes(pdf, regions)))


def source_pixels(raw, pieces):
    """Compare every source pixel independently of the catalogue's own checksum."""
    with Image.open(io.BytesIO(raw)) as encoded:
        image = encoded.convert('RGB')
    # A PDF renderer rounds each clip edge out to the next pixel. Estimate the
    # scale from the largest width and test the standard importer scales first.
    width = max(rect.width for _, rect in pieces)
    estimate = image.width / width
    scales = dict.fromkeys([1.55, 1.65, 2.0, 1.5, 1.35, 150/72, 160/72,
                            round(estimate, 2), round(estimate, 1)])
    for scale in scales:
        if abs(scale * width - image.width) > 2:
            continue
        rendered = []
        for page, rect in pieces:
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect,
                                  alpha=False, colorspace=fitz.csRGB)
            rendered.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
        if max(piece.width for piece in rendered) != image.width:
            continue
        excess = image.height - sum(piece.height for piece in rendered)
        gap = excess // max(1, len(rendered) - 1)
        if not 0 <= gap <= 25 or excess != gap * (len(rendered) - 1):
            continue
        expected = Image.new('RGB', image.size, 'white')
        y = 0
        for piece in rendered:
            expected.paste(piece, (0, y))
            y += piece.height + gap
        if expected.tobytes() == image.tobytes():
            return True
    return False


def pdfium_source_pixels(raw, document, regions):
    """Read the recorded rectangles directly from the official PDF using PDFium."""
    with Image.open(io.BytesIO(raw)) as encoded:
        actual = encoded.convert('RGB')
    y = 0
    max_width = 0
    for i, band in enumerate(regions):
        page = document[band['page'] - 1]
        try:
            w, h = page.get_size()
            a, b, c, d = band['bbox']
            bitmap = page.render(scale=1.5, crop=(w*a, h*(1-d), w*(1-c), h*b))
            try:
                expected = bitmap.to_pil().convert('RGB')
            finally:
                bitmap.close()
        finally:
            page.close()
        if i:
            y += 10
        max_width = max(max_width, expected.width)
        if expected.width > actual.width or y + expected.height > actual.height:
            return False
        if actual.crop((0, y, expected.width, y + expected.height)).tobytes() != expected.tobytes():
            return False
        if expected.width < actual.width and actual.crop((expected.width, y, actual.width, y + expected.height)).getextrema() != ((255, 255),) * 3:
            return False
        if i and actual.crop((0, y-10, actual.width, y)).getextrema() != ((255, 255),) * 3:
            return False
        y += expected.height
    return y == actual.height and max_width == actual.width


def ocr_mcq_numbers(pdf, regions):
    """Read the first column in display coordinates, independently of PDF text order."""
    numbers = []
    for page, rect in region_boxes(pdf, regions):
        words = []
        for word in page.get_text('words'):
            box = fitz.Rect(word[:4]) * page.rotation_matrix
            if rect.contains((box.tl + box.br) * .5):
                words.append((box.x0, box.y0, word[4]))
        if not words:
            continue
        left = min(x for x, _, _ in words)
        numbers.extend(value for x, y, value in sorted(words, key=lambda item: item[1])
                       if x < left+10 and re.fullmatch(r'\d{1,2}', value))
    return numbers


def walk_values(item):
    if isinstance(item, dict):
        for value in item.values():
            yield from walk_values(value)
    elif isinstance(item, list):
        for value in item:
            yield from walk_values(value)
    else:
        yield item


def part_key(part):
    part = (part or '').strip()
    return '.'.join(str(int(n)) for n in part.split('.')) if re.fullmatch(r'\d+\.\d+', part) else part


def verify_question_graphics(pid, unit, pieces):
    if pid != 'AQA_7517_2025_JUNE_02':
        return
    # These are the embedded source figures containing, respectively, the three
    # diagram nodes and the cells for the answer. Both extend below the tariff.
    for label, page_no, figure in [('6.2', 13, (146.3, 433.7, 439.5, 590.3)),
                                   ('12.5', 32, (129.3, 473.3, 534.5, 517.7))]:
        if part_key(unit.get('part_label')) == label:
            check(any(p.number + 1 == page_no and rect.contains(fitz.Rect(figure))
                      for p, rect in pieces), f'{label}: scored diagram or answer grid cut off')


def verify_ocr_stimuli(pid, unit, qdoc, evidence):
    # Required figure extents taken from the original printed pages, independently
    # of the extraction bounds. Figures can appear after a tariff or on another page.
    figures = {
        ('OCR_H420_2025_JUNE_03', '3(a)'): (8, (72.3, 529.1, 316.3, 712.1)),
        ('OCR_H420_2025_JUNE_03', '6(a)(i)'): (19, (72, 65, 512, 505)),
        ('OCR_H420_2025_JUNE_03', '6(a)(ii)'): (19, (72, 65, 512, 505)),
        ('OCR_H556_2025_JUNE_01', '18(c)'): (21, (73, 230, 544, 381)),
        ('OCR_H556_2025_JUNE_01', '20(b)'): (26, (79, 280, 515, 654)),
        ('OCR_H556_2025_JUNE_02', '23(b)(ii)'): (27, (57, 155, 538, 559)),
        ('OCR_H556_2025_JUNE_02', '23(b)(iii)'): (27, (57, 155, 538, 559)),
    }
    label = unit['scheme_question_number']
    if found := figures.get((pid, label)):
        page, bounds = found
        regions = list(unit['provenance']['source_regions'])
        regions.extend(band for stem in evidence if stem['document'] == 'question_paper' for band in stem['regions'])
        check(any(pg.number + 1 == page and rect.contains(fitz.Rect(bounds))
                  for pg, rect in region_boxes(qdoc, regions)), f'{label}: printed stimulus is incomplete')
    if (pid == 'OCR_H420_2025_JUNE_01' and label == '9') or (pid == 'OCR_H420_2019_JUNE_01' and label in ('4', '5')):
        check(unit['context'].get('required_stimulus_unavailable') and not unit['include_in_custom_pool'],
              f'{label}: missing publisher graphic must stay outside Practice')


def report_examples(report):
    pid = report['paper_id']
    sections = report['sections']

    def scope(phrase, expected):
        matching = [s for s in sections if any(phrase in normalized(p.get('t', ''))
                                                for p in s.get('paras', []))]
        check(matching and all(set(expected).issubset(
            {(str(t['q']), part_key(t.get('part'))) for t in s['targets']}) for s in matching),
            f'report paragraph containing {phrase!r} has wrong target, expected {expected}')

    if pid == 'AQA_7357_2023_JUNE_01':
        check(any('average score' in normalized(p.get('t', '')) for p in report['general']['paras']),
              'printed general comments on PDF p3 missing')
        scope('limit of a sequence', [('11', '(c)(i)'), ('11', '(c)(ii)')])
        scope('had to be substituted', [('16', '(b)(iii)')])
    if pid == 'AQA_7517_2024_JUNE_02':
        scope('about run-length encoding', [('2', '2.4'), ('2', '2.5')])
        scope('allow more unique ip addresses', [('7', '7.7')])
        scope('asked students to write an insert into', [('8', '8.2'), ('8', '8.3')])
    if pid == 'AQA_7517_2025_JUNE_02':
        scope('about concurrent editing', [('6', '6.5')])
        scope('correctly describe the purpose of both outputs', [('9', '9.2')])
        scope('select the correct boolean expression', [('9', '9.3')])
        scope('convert a negative number from floating', [('12', '12.4')])
        scope('calculate the relative error', [('12', '12.6')])


def inspect_report(path, paper, units, pdfs):
    report = load(path)
    check(report['paper_id'] == paper['paper_id'] and report['subject_id'] == paper['subject_id'],
          'report identifies another paper or subject')
    check(report['source_url'] == paper['examiner_report_url'], 'report URL differs from the paper')
    check(report['source_sha256'] in pdfs, 'report PDF hash absent from source cache')
    with fitz.open(pdfs[report['source_sha256']]) as doc:
        check(report['source_pages'] == len(doc), 'report PDF page count differs')
        for section in [report.get('general') or {}, *report['sections']]:
            pages = section.get('pages', [])
            check(all(type(p) is int and 1 <= p <= len(doc) for p in pages), 'report page outside PDF')
            for target in section.get('targets', []):
                if 'q' in target:
                    q, part = str(target['q']), target.get('part') or ''
                    check(any(str(u['question_number']).lstrip('0') == q.lstrip('0') and
                              (not part or part_key(u.get('part_label')) == part_key(part) or
                               part_key(u.get('part_label')).startswith(part_key(part) + '(')) for u in units),
                          f'report target {q} {part} has no scored unit')
            for para in section.get('paras', []):
                words = normalized(para.get('t') or '').split()
                if len(words) < 8 or para.get('img'):
                    continue
                check(pages, 'text excerpt has no PDF page')
                bodies = [normalized(doc[p - 1].get_text(sort=sort))
                          for p in pages for sort in (False, True)]
                # Check separated anchors. Mathematical typesetting, ligatures and line order
                # can change the text layer, so image-based paragraphs use their source regions.
                matched = sum(any(' '.join(words[i:i+6]) in body for body in bodies)
                              for i in range(0, len(words)-5, 6))
                check(matched > 0, f'report excerpt absent on assigned pages {pages}: {words[:7]}')
            if section.get('source_regions'):
                source_regions(doc, section['source_regions'])
            regions = section.get('source_regions', [])
            for i, para in enumerate(section.get('paras', [])):
                for image in para.get('img', []):
                    relative = Path(image['src'])
                    check(not relative.is_absolute() and '..' not in relative.parts, 'invalid report image path')
                    # In the preview a report keeps its public slug-prefixed asset path.
                    image_path = path.parent.joinpath(*relative.parts[1:])
                    if not image_path.exists():
                        image_path = ROOT/'data/reports'/relative
                    check(image_path.is_file(), f'missing report crop {image["src"]}')
                    if len(regions) == len(section['paras']) and len(para['img']) == 1:
                        check(source_pixels(image_path.read_bytes(), list(region_boxes(doc, [regions[i]]))),
                              f'report crop {image["src"]} differs from its source region')
        report_examples(report)


def source_register(slug, paper_id):
    directory = ROOT/'data/imports'/slug
    if slug.startswith('aqa'):
        inventory = load(directory/'assessment-sources.json')
        by_paper = next((p for p in inventory['papers'] if p['paper_id'] == paper_id), None)
        register = {kind: [inventory['resources'][key] for key in hashes]
                    for kind, hashes in (by_paper or {}).get('documents', {}).items()}
        if (archive := directory/'archive-sources.json').is_file():
            archived = next((p for p in load(archive)['papers'] if p['paper_id'] == paper_id), None)
            for kind, record in (archived or {}).get('documents', {}).items():
                register.setdefault(kind, [record])
        check(register, 'paper absent from the publisher and verified archive registers')
        return register
    inventory = load(directory/'inventory.json')
    by_paper = next((p for p in inventory['papers'] if p['paper_id'] == paper_id), None)
    check(by_paper, 'paper absent from OCR publisher register')
    return {kind: [record] for kind, record in by_paper['documents'].items()}


def audit_pack(path, slug, pdfs, args):
    pack = load(path)
    paper, = pack['papers']
    pid, sid = paper['paper_id'], BANKS[slug]
    register = source_register(slug, pid)
    questions = pack['questions']
    ids = [q['question_id'] for q in questions]
    check(path.stem == pid and paper['subject_id'] == sid, 'filename or qualification mismatch')
    check(ids and len(ids) == len(set(ids)) and ids == paper['question_ids'], 'scored IDs or order differ')
    awarded = {q['question_id']: q['marks'] for q in questions}
    total = sum(awarded.values())
    for index, group in enumerate(paper.get('choice_groups') or []):
        options = [option if isinstance(option, list) else [option] for option in group]
        keys = set(key for option in options for key in option)
        check(keys <= awarded.keys(), 'paper choice names an unavailable scored unit')
        counts = paper.get('choice_choose', [])
        count = counts[index] if index < len(counts) else 1
        check(type(count) is int and 0 < count <= len(options), 'invalid paper choice count')
        best = sorted((sum(awarded[key] for key in set(option)) for option in options), reverse=True)
        total += sum(best[:count]) - sum(awarded[key] for key in keys)
    check(isinstance(paper['total_marks'], int) and total <= paper['total_marks'], 'paper total is inconsistent')
    if total < paper['total_marks']:
        check(not args.require_complete and re.search('partial|exclude|omit|incomplete', str(paper), re.I),
              f"only {total}/{paper['total_marks']} marks")
    duplicate = Counter((q['question_number'], q.get('part_label') or '') for q in questions)
    check(max(duplicate.values()) == 1, 'same printed label assigned to multiple units')
    prefix = f'assets/{slug}/{pid}/'
    assets = {v for v in walk_values(pack) if isinstance(v, str) and v.startswith('assets/')}
    check(all(v.startswith(prefix) for v in assets), 'reference points to another paper image')
    bundle_file = ROOT/'data'/f'{slug}-assets'/path.name
    check(bundle_file.exists(), 'missing runtime WebP catalogue')
    bundle = load(bundle_file)
    check(bundle['paper_id'] == pid, 'wrong catalogue identity')
    check(set(bundle['assets']) == {v.removeprefix(prefix) for v in assets}, 'bundle and references differ')
    for name, entry in bundle['assets'].items():
        raw = base64.b64decode(entry['base64'], validate=True)
        check(re.fullmatch(r'[a-zA-Z0-9_]+\.webp', name) and digest(raw) == entry['sha256'],
              f'{name}: invalid asset path or SHA-256')
        with Image.open(io.BytesIO(raw)) as image:
            hist = image.convert('L').histogram()
            check(image.format == 'WEBP' and sum(hist[:160]) >= 14, f'{name}: blank or invalid WebP')
    labels, docs, pdfium_docs = {}, {}, {}
    verified_stems = set()
    with ExitStack() as opened:
        for unit in questions:
            key = unit['question_id']
            check(unit['paper_id'] == pid and key.startswith(pid + '_') and
                  all(unit.get(k) == paper[k] for k in ('subject_id', 'board', 'level', 'year', 'series')),
                  f'{key}: printed paper identity mismatch')
            check(unit.get('qualification_code') == sid.split('_')[-1] and not unit.get('is_as') and
                  unit['level'] == 'A-Level', f'{key}: wrong qualification')
            if args.require_reviewed:
                check((unit.get('include_in_custom_pool') is True or unit.get('response_type') == 'automatic_credit') and
                      unit.get('provenance', {}).get('review_status') == 'model_reviewed' and
                      bool(unit.get('primary_spec_points')),
                      f'{key}: lacks reviewed Practice eligibility')
            check(type(unit['marks']) is int and unit['marks'] > 0, f'{key}: invalid marks')
            for field in ('question_image_url', 'mark_scheme_image_url'):
                check(unit['content'].get(field) in assets, f'{key}: missing {field}')
            prov = unit['provenance']
            own_text = {}
            for kind, regions in [('question', prov.get('source_regions')),
                                  ('scheme', prov.get('part_scheme_regions') or prov.get('scheme_regions'))]:
                sha = prov[kind + '_source_sha256']
                doc_kind = 'question_paper' if kind == 'question' else 'mark_scheme'
                url_key = 'full_paper_pdf_url' if kind == 'question' else 'full_mark_scheme_pdf_url'
                if kind == 'scheme' and prov.get('scheme_document_kind') == 'examiner_report':
                    check(unit.get('response_type') == 'automatic_credit', f'{key}: report used as a scoring rubric')
                    doc_kind, url_key = 'examiner_report', 'examiner_report_url'
                check(any(r['url'] == paper[url_key] and r.get('sha256') == sha
                          for r in register.get(doc_kind, [])), f'{key}: {kind} differs from publisher register')
                check(sha in pdfs, f'{key}: {kind} PDF hash absent from source cache: {sha}')
                if sha not in docs:
                    docs[sha] = opened.enter_context(fitz.open(pdfs[sha]))
                own_text[kind] = source_regions(docs[sha], regions)
                pieces = list(region_boxes(docs[sha], regions))
                if kind == 'question' and prov.get('answer_booklet_regions'):
                    booklet = prov['answer_booklet_source_sha256']
                    check(booklet in pdfs, f'{key}: answer booklet absent')
                    if booklet not in docs:
                        docs[booklet] = opened.enter_context(fitz.open(pdfs[booklet]))
                    pieces.extend(region_boxes(docs[booklet], prov['answer_booklet_regions']))
                field = 'question_image_url' if kind == 'question' else 'mark_scheme_image_url'
                if kind == 'question':
                    verify_question_graphics(pid, unit, pieces)
                name = Path(unit['content'][field]).name
                raw = base64.b64decode(bundle['assets'][name]['base64'])
                if slug in ('ocrbiology', 'ocrphysics'):
                    import pypdfium2 as pdfium
                    if sha not in pdfium_docs:
                        pdfium_docs[sha] = pdfium.PdfDocument(pdfs[sha])
                        opened.callback(pdfium_docs[sha].close)
                    matches = pdfium_source_pixels(raw, pdfium_docs[sha], regions)
                else:
                    matches = source_pixels(raw, pieces)
                check(matches,
                      f'{key}: {kind} image differs from its recorded PDF regions')
            if slug in ('ocrbiology', 'ocrphysics') and unit.get('question_type') == 'multiple_choice':
                # Some older answer grids put two consecutive answers between
                # adjacent ruling lines. A single-mark scheme must stop at its own row.
                answers = ocr_mcq_numbers(docs[prov['scheme_source_sha256']], prov['scheme_regions'])
                check(answers == [str(int(unit['question_number']))],
                      f'{key}: MCQ scheme shows answer rows {answers}')
            if slug in ('ocrbiology', 'ocrphysics'):
                evidence = prov.get('context_evidence', [])
                verify_ocr_stimuli(pid, unit, docs[prov['question_source_sha256']], evidence)
                check([x['image_url'] for x in evidence] == [x['image_url'] for x in unit['context'].get('intros', [])],
                      f'{key}: context sources differ from visible context')
                for stem in evidence:
                    sha = stem['sha256']
                    check(any(d.get('sha256') == sha for d in register.get(stem['document'], [])) and sha in pdfs,
                          f'{key}: context absent from publisher register')
                    if sha not in pdfium_docs:
                        pdfium_docs[sha] = pdfium.PdfDocument(pdfs[sha])
                        opened.callback(pdfium_docs[sha].close)
                    name = Path(stem['image_url']).name
                    signature = (name, sha, json.dumps(stem['regions'], sort_keys=True))
                    if signature not in verified_stems:
                        check(pdfium_source_pixels(base64.b64decode(bundle['assets'][name]['base64']),
                                                   pdfium_docs[sha], stem['regions']),
                              f'{key}: context image differs from its source')
                        verified_stems.add(signature)
                # Only count tariffs centred in the crop. PDF text boxes may return
                # a whole line when just its ascender or descender overlaps the edge.
                text = ' '.join(w[4] for pg, rect in region_boxes(docs[prov['question_source_sha256']], prov['source_regions'])
                                for w in pg.get_text('words') if rect.contains((fitz.Rect(w[:4]).tl + fitz.Rect(w[:4]).br) * .5))
            else:
                text = own_text['question']
            marks = TARIFF[paper['board']].findall(text)
            if marks:
                check(sum(int(m) for m in marks) == unit['marks'] if (pid, unit.get('scheme_question_number')) == ('OCR_H556_2022_JUNE_02', '16(b)') else [int(m) for m in marks] == [unit['marks']],
                      f'{key}: printed tariffs {marks} differ from {unit["marks"]}')
            qdoc = docs[prov['question_source_sha256']]
            ctx = source_regions(qdoc, prov['context_regions']) if prov.get('context_regions') else ''
            labels[(str(unit['question_number']).lstrip('0'), unit.get('part_label') or '')] = (
                own_text['question'], own_text['scheme'], ctx)
        verify_examples(pid, labels)
    report = ROOT/'data/imports'/slug/'reports'/path.name
    if not report.exists():
        report = ROOT/'data/reports'/slug/path.name
    if paper.get('examiner_report_url'):
        check(report.exists(), 'paper with an examiner report has no runtime report')
    if report.exists():
        provenance = load(report)
        check(any(r['url'] == provenance['source_url'] and r.get('sha256') == provenance['source_sha256']
                  for r in register.get('examiner_report', [])), 'report differs from publisher register')
        inspect_report(report, paper, questions, pdfs)
    if args.registered:
        index = load(ROOT/'data/packs/index.json')['packs']
        check({'subject_id': sid, 'file': f'{slug}/{path.name}'} in index, 'pack absent from runtime index')
        if report.exists():
            check(pid in load(ROOT/'data/reports/index.json')['papers'], 'report absent from runtime index')
    return f"{len(ids)} units, {total}/{paper['total_marks']} marks"


def verify_examples(pid, labels):
    """Independent observations from the printed pages; only assert units in this pack."""
    for (q, part), (prompt, scheme, context) in labels.items():
        if re.fullmatch(r'AQA_7405_2025_JUNE_0?1', pid) and q == '1':
            if part.endswith('.2'):
                check('flue gases in power stations' in prompt, '01.2 second printed Table 1 row is missing')
            if part.endswith('.3'):
                check('flue gases in power stations' not in context, '01.3 contains 01.2 table row')
        if pid == 'OCR_H645_2019_JUNE_Y434' and q == '1':
            values = {'(a)': 'standard mathematical notation', '(b)': 'cells c5 and c6',
                      '(c)': 'calculate the relative error', '(d)': 'approximations are all the same'}
            if part in values:
                check(values[part] in prompt, f'Y434 Q1{part} has another prompt')
                check(re.search(r'1\s*' + re.escape(part), scheme), f'Y434 Q1{part} scheme label absent')
        if re.fullmatch(r'AQA_7357_2023_JUNE_0?1', pid) and q == '1':
            check('coefficient' in prompt and 'circle your answer' in prompt and
                  '128' in prompt and '128' in scheme, 'Q1 options or scheme answer missing')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('banks', nargs='+', choices=BANKS)
    parser.add_argument('--sources', type=Path, action='append', required=True)
    parser.add_argument('--paper', action='append', help='Audit only this paper ID (repeatable)')
    parser.add_argument('--require-complete', action='store_true')
    parser.add_argument('--registered', action='store_true')
    parser.add_argument('--require-reviewed', action='store_true')
    args = parser.parse_args()
    pdfs = cached_pdfs(args.sources)
    failed = 0
    for slug in args.banks:
        files = sorted((ROOT/'data/packs'/slug).glob('*.json'))
        if args.paper:
            files = [path for path in files if path.stem in args.paper]
        if not files:
            print(f'FAIL {slug}: no generated packs')
            failed += 1
        for path in files:
            try:
                summary = audit_pack(path, slug, pdfs, args)
                print(f'PASS {path.stem}: {summary}')
            except (ValueError, KeyError, IndexError, OSError, TypeError) as error:
                print(f'FAIL {path.stem}: {error}')
                failed += 1
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
