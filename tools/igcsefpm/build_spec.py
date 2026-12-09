#!/usr/bin/env python3
"""Write data/specs/EDX_IGCSE_FPM_4PM1.json from Pearson's official 4PM1 specification.

Source: Pearson Edexcel International GCSE in Further Pure Mathematics (4PM1), Issue 1
(January 2016), first examination June 2019, section 2 "Further Pure Mathematics content"
(pages 17-25). The ten numbered topics become sections; their lettered "What students need
to learn" statements become the leaf points EDX_IGCSE_FPM_<topic>_<letter> (code "9B"),
with the statement wording copied from the specification. The content is small and stable,
so the statements are written out here and the source PDF is checked by checksum.

    python3 tools/igcsefpm/build_spec.py SPEC_PDF
"""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SID = 'EDX_IGCSE_FPM_4PM1'
SHA = '4d13a0fb7002e472c58ac3e136e3edb2ca33f9866597c75e871dbd5f06dcf5a6'
URL = ('https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/Further%20Pure%20Mathematics/'
       '2016/Specification%20and%20sample%20assessments/international-gcse-in-further-pure-mathematics-spec.pdf')
CONTENT = [
    ('1', 'Logarithmic functions and indices', 17, [
        ('A', 'The functions a^x and log_b x (where b is a natural number greater than one)'),
        ('B', 'Use and properties of indices and logarithms, including change of base'),
        ('C', 'Simple manipulation of surds'),
        ('D', 'Rationalising the denominator')]),
    ('2', 'The quadratic function', 18, [
        ('A', 'The manipulation of quadratic expressions (factorising, completing the square)'),
        ('B', 'The roots of a quadratic equation (the discriminant)'),
        ('C', 'Simple examples involving functions of the roots of a quadratic equation (α + β, αβ)')]),
    ('3', 'Identities and inequalities', 19, [
        ('A', 'Simple algebraic division'),
        ('B', 'The factor and remainder theorems'),
        ('C', 'Solutions of equations, including the simultaneous solution of one linear and one quadratic equation in two variables'),
        ('D', 'Simple inequalities, linear and quadratic'),
        ('E', 'The graphical representation of linear inequalities in two variables (including simple linear programming)')]),
    ('4', 'Graphs', 20, [
        ('A', 'Graphs of polynomials and rational functions with linear denominators (asymptotes)'),
        ('B', 'The solution of equations and transcendental functions by graphical methods')]),
    ('5', 'Series', 20, [
        ('A', 'Use of the ∑ notation'),
        ('B', 'Arithmetic and geometric series')]),
    ('6', 'The binomial series', 20, [
        ('A', 'Use of the binomial series (1 + x)^n, n a positive integer or rational with |x| < 1')]),
    ('7', 'Scalar and vector quantities', 21, [
        ('A', 'The addition and subtraction of coplanar vectors and the multiplication of a vector by a scalar'),
        ('B', 'Components and resolved parts of a vector'),
        ('C', 'Magnitude of a vector'),
        ('D', 'Position vector'),
        ('E', 'Unit vector'),
        ('F', 'Use of vectors to establish simple properties of geometrical figures')]),
    ('8', 'Rectangular Cartesian coordinates', 22, [
        ('A', 'The distance between two points'),
        ('B', 'The point dividing a line in a given ratio'),
        ('C', 'Gradient of a straight line joining two points'),
        ('D', 'The straight line and its equation'),
        ('E', 'The condition for two lines to be parallel or to be perpendicular')]),
    ('9', 'Calculus', 23, [
        ('A', 'Differentiation and integration of sums of multiples of powers of x, sin ax, cos ax and e^ax'),
        ('B', 'Differentiation of a product, quotient and simple cases of a function of a function'),
        ('C', 'Applications to simple linear kinematics and to determination of areas and volumes'),
        ('D', 'Stationary points and turning points'),
        ('E', 'Maxima and minima'),
        ('F', 'The equations of tangents and normals to the curve y = f(x)'),
        ('G', 'Application of calculus to rates of change and connected rates of change')]),
    ('10', 'Trigonometry', 24, [
        ('A', 'Radian measure, including use for arc length and area of sector'),
        ('B', 'The three basic trigonometric ratios of angles of any magnitude and their graphs'),
        ('C', 'Applications to simple problems in two or three dimensions (angles between a line and a plane and between two planes)'),
        ('D', 'Use of the sine and cosine formulae'),
        ('E', 'The identity cos²θ + sin²θ = 1'),
        ('F', 'Use of the identity tan θ = sin θ / cos θ'),
        ('G', 'The use of the basic addition formulae of trigonometry'),
        ('H', 'Solution of simple trigonometric equations for a given interval')]),
]


def main():
    if len(sys.argv) != 2 or hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != SHA:
        raise SystemExit('give the verified 4PM1 specification PDF (Issue 1, January 2016)')
    sections, order = [], []
    for code, title, page, statements in CONTENT:
        points = []
        for letter, text in statements:
            pid = f'EDX_IGCSE_FPM_{code}_{letter}'
            order.append(pid)
            points.append({'id': pid, 'code': f'{code}{letter}', 'title': text,
                           'official_reference': {'reference_id': f'4PM1-ISSUE1-{code}{letter}', 'code': f'{code}{letter}',
                                                  'content_heading': f'{code} {title}', 'statement': f'{letter} {text}',
                                                  'source_pages': [page]}})
        sections.append({'id': f'EDX_IGCSE_FPM_T{code}', 'code': code, 'title': title,
                         'topics': [{'id': f'EDX_IGCSE_FPM_T{code}_ALL', 'code': code, 'title': title, 'points': points}]})
    spec = {'subject_id': SID, 'specification_version': 'pearson-4pm1-issue1-2016-01', 'official_source_url': URL,
            'order_status': 'verified',
            'official_source': {'title': 'Pearson Edexcel International GCSE in Further Pure Mathematics (4PM1) specification',
                                'issue': 'Issue 1, January 2016', 'sha256_prefix': SHA[:16],
                                'papers': [['01', 'Paper 1'], ['02', 'Paper 2']]},
            'point_order': order, 'sections': sections}
    target = ROOT / 'data/specs' / f'{SID}.json'
    target.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n')
    print(target.relative_to(ROOT), len(order), 'statements in', len(sections), 'topics')


if __name__ == '__main__':
    main()
