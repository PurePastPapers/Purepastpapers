"""Extract the H645 learning outcomes and module routes from the official specification."""
import argparse
import hashlib
from itertools import combinations
import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((Path(__file__).with_name('config.json')).read_text())
PREFIX = 'OCR_FMATH_H645'
SUBJECT = CONFIG['subject_id']
QUALIFICATION = CONFIG['qualification_code']
COMPONENTS = CONFIG['components']
REF = re.compile(r'[A-Za-z]{1,2}\d+[a-z]?|\*')


def section_id(component):
    return f'{PREFIX}_SEC_{component}'


def layout_lines(page):
    for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
        for line in block['lines']:
            text = ' '.join(''.join(span['text'] for span in line['spans']).split())
            bbox = fitz.Rect(line['bbox']) * page.rotation_matrix
            yield bbox, text


def specification(pdf_path):
    with fitz.open(pdf_path) as pdf:
        sections = [component_content(pdf, code, config) for code, config in COMPONENTS.items()]
    return {
        'subject_id': SUBJECT,
        'specification_version': 'ocr-h645-2.1-2026',
        'order_status': 'unverified',
        'extraction_status': 'provisional_math_glyphs_require_review',
        'extraction_note': 'Mathematical symbols can be omitted or misread in extracted outcome text; compare against the official PDF before release.',
        'official_source': {
            'code': QUALIFICATION, 'issue': 'Version 2.1', 'date': '2026',
            'url': CONFIG['specification_url'],
            'sha256': hashlib.file_digest(pdf_path.open('rb'), 'sha256').hexdigest(),
            'first_assessment': 'June 2019',
        },
        'sections': sections,
    }


def component_content(pdf, component, config):
    topics = {}
    title = config['title']
    stem = title.upper() + ':'
    current_title = None
    prefix = None
    uncoded = 0
    for index in range(config['content_pages'][0], config['content_pages'][1] + 1):
        page = pdf[index]
        lines = sorted(layout_lines(page), key=lambda item: (item[0].y0, item[0].x0))
        header = next((r for r, text in lines if text == 'Ref.'), None)
        if header is None:
            continue
        rows = [(r, text) for r, text in lines if text.upper().startswith(stem) or
                r.y0 > header.y1 and header.x0 - 6 < r.x0 < header.x1 + 2 and REF.fullmatch(text)]
        for i, (ref_bbox, code) in enumerate(rows):
            if code.upper().startswith(stem):
                current_title = code.split(':', 1)[1].strip().title()
                current_title = re.sub(r' \(([AB])\)$', lambda m: f' ({m[1].lower()})', current_title)
                if current_title not in topics:
                    topics[current_title] = {
                        'id': f'{PREFIX}_{component}_T{len(topics)+1:02}',
                        'title': current_title, 'code': f'{len(topics)+1}', 'points': [],
                    }
                continue
            top = ref_bbox.y0
            bottom = rows[i+1][0].y0 if i+1 < len(rows) else page.rect.height - 45
            # The right-hand end of the reference header is followed by the
            # learning outcome column. The notes column never begins in this band.
            candidates = [text for bbox, text in lines
                          if top - 1 < bbox.y0 < bottom - 0.5
                          and header.x1 + 8 < bbox.x0 < header.x1 + 33]
            outcome = ' '.join(candidates).strip()
            # Source-checked mathematical glyph corrections for Y434 outcomes.
            if component == 'Y434' and code == 'U2':
                outcome = 'Know how to calculate the error in f(x) when there is an error in x.'
            elif component == 'Y434' and code == 'f2':
                outcome = 'Be able to construct the interpolating polynomial of degree n given a set of n + 1 data points.'
            # Mathematical expressions lost in the PDF's font encoding, checked
            # against the printed Core Pure learning outcomes.
            core_corrections = {
                'Pj4': 'Be able to add, subtract, multiply and divide complex numbers given in the form x + yi, x and y real.',
                'Pj7': 'Be able to represent a complex number in modulus-argument form. Be able to convert between the forms z = x + yi and z = r(cos θ + i sin θ) where r is the modulus and θ is the argument of the complex number.',
                'Pj14': 'Understand the definition e^(iθ) = cos θ + i sin θ and hence the form z = re^(iθ).',
                'Pj16': 'Know that the distinct nth roots of re^(iθ) are: r^(1/n)[cos((θ + 2kπ)/n) + i sin((θ + 2kπ)/n)] for k = 0, 1 ... n − 1.',
                'Ps5': 'Be able to recognise and use the Maclaurin series of standard functions: eˣ, ln(1 + x), sin x, cos x and (1 + x)ⁿ.',
                'Pc4': 'Be able to use the method of partial fractions in integration, including where the denominator has a quadratic factor of form ax² + c and one linear term.',
                'Pc6': 'Recognise integrals of functions of the form (a² − x²)^(−1/2) and (a² + x²)^(−1) and be able to integrate related functions by using trigonometric substitutions.',
                'PP1': 'Understand and use polar coordinates (r, θ) and be able to convert from polar to cartesian coordinates and vice-versa.',
                'Pa4': 'Understand and use the identity cosh² x − sinh² x = 1.',
                'Pa8': 'Recognise integrals of functions of the form (x² + a²)^(−1/2) and (x² − a²)^(−1/2) and be able to integrate related functions by using substitutions.',
                'Pc11': 'Be able to solve differential equations of the form y″ + ay′ + by = 0, using the auxiliary equation.',
                'Pc13': 'Be able to solve differential equations of the form y″ + ay′ + by = f(x), by solving the homogeneous case and adding a particular integral to the complimentary function.',
                'Pc15': 'Be able to solve the equation for simple harmonic motion, x″ = −ω²x, and be able to relate the solution to the motion.',
            }
            # Full reference is determined below, so apply these corrections
            # after resolving shortened references.
            if not outcome:
                raise ValueError(f'{component} p{index+1} {code}: missing outcome or column misalignment')
            if code == '*':
                uncoded += 1
                full_code = f'UNCODED{uncoded}'
            else:
                letters = re.match(r'[A-Za-z]+', code)[0]
                if len(letters) == 2:
                    prefix = letters[0]
                    full_code = code
                else:
                    if prefix is None:
                        raise ValueError(f'{component}: shortened reference {code} before its prefix')
                    full_code = prefix + code
            if component == 'Y420':
                outcome = core_corrections.get(full_code, outcome)
            if current_title is None:
                raise ValueError(f'{component}: reference {code} before its topic')
            points = topics[current_title]['points']
            point_id = f'{PREFIX}_{component}_{full_code}'
            points.append({
                'id': point_id, 'code': '*' if code == '*' else full_code, 'title': outcome,
                'qualifications': [QUALIFICATION],
                'official_reference': {'printed_reference': code, 'pdf_page': index+1, 'component': component},
            })
    points = [point['id'] for topic in topics.values() for point in topic['points']]
    if not points or len(set(points)) != len(points):
        raise ValueError(f'{component}: missing or duplicate references')
    result = {'id': section_id(component), 'title': title, 'code': component, 'topics': list(topics.values())}
    if component == 'Y420':
        result['outcome_review'] = {'status': 'source_checked_math_corrections', 'note': 'Restored mathematical notation in 13 outcomes checked against the official PDF; remaining Core Pure outcomes require full review.'}
    if component == 'Y434':
        result['outcome_review'] = {'status': 'source_checked', 'pdf_pages': [108, 109, 110, 111, 112, 113, 114], 'note': 'All 21 learning outcomes checked against the official PDF; mathematical symbols restored in NU2 and Nf2.'}
    return result


def registry_subject():
    modules = []
    for code, config in COMPONENTS.items():
        module = {
            'id': code, 'title': config['title'], 'papers': {QUALIFICATION: [code]},
            'sections': {QUALIFICATION: section_id(code)},
        }
        if config.get('mandatory'):
            module['mandatory'] = True
        if config.get('last_assessment'):
            module['last_assessment'] = config['last_assessment']
        modules.append(module)
    minors = [code for code in COMPONENTS if code.startswith('Y43')]
    options = [
        *(('A', ('Y421', minor)) for minor in minors if minor != 'Y431'),
        *(('B', ('Y422', minor)) for minor in minors if minor != 'Y432'),
        *(('C', trio) for trio in combinations(minors, 3)),
    ]
    routes = [{
        'code': '+'.join(codes), 'title': ' + '.join(COMPONENTS[code]['title'] for code in codes),
        'official_route': route, 'modules': list(codes),
    } for route, codes in options]
    return {
        'subject_id': SUBJECT, 'level': 'A-Level', 'subject': 'Further Mathematics',
        'board': 'OCR', 'spec_code': QUALIFICATION,
        'spec_notes': 'Further Mathematics B (MEI): Core Pure and a permitted combination of major and minor options',
        'subject_category': 'STEM', 'sp_prefix': PREFIX, 'id_stem': 'OCR_H645',
        'extra_hard': True, 'official_url': CONFIG['assessment_url'],
        'category_group': 'stem', 'practice_modes': ['timed_test', 'individual'],
        'grade_scheme': 'alevel', 'has_written_exam': True, 'has_catalogue': True,
        'qualifications': [{'code': QUALIFICATION, 'label': 'A-Level'}],
        'module_routes': {
            'source': CONFIG['specification_url'], 'modules': modules,
            'routes': {QUALIFICATION: routes},
            'rules': 'All candidates take Core Pure. Choose a major plus a compatible minor, or three minors. Further Pure with Technology ends after June 2028.',
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification_pdf', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'data/specs' / f'{SUBJECT}.json')
    args = parser.parse_args()
    spec = specification(args.specification_pdf)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + '\n')
    for section in spec['sections']:
        print(section['code'], len(section['topics']), sum(len(topic['points']) for topic in section['topics']))


if __name__ == '__main__':
    main()
