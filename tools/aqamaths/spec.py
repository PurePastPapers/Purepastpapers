#!/usr/bin/env python3
"""Build the AQA 7357 specification tree with publisher codes and page references."""
SUBJECT_ID = 'AQA_ALEVEL_MATH_7357'
SLUG = 'aqamaths'
PREFIX = 'AQA_MATH'
SPEC_URL = 'https://filestore.aqa.org.uk/resources/mathematics/specifications/AQA-7357-SP-2017.PDF'
ASSESSMENT_URL = 'https://www.aqa.org.uk/subjects/mathematics/a-level/mathematics-7357/assessment-resources'
COMPONENTS = {'1': 'Pure Mathematics', '2': 'Pure Mathematics and Mechanics',
              '3': 'Pure Mathematics and Statistics'}
SUBJECT = {'subject_id': SUBJECT_ID, 'level': 'A-Level', 'subject': 'Mathematics', 'board': 'AQA',
           'spec_code': '7357', 'spec_notes': 'Pure (Paper 1), Pure and Mechanics (Paper 2), Pure and Statistics (Paper 3)',
           'subject_category': 'STEM', 'sp_prefix': PREFIX, 'id_stem': 'AQA_7357',
           'official_url': ASSESSMENT_URL, 'category_group': 'stem',
           'practice_modes': ['timed_test', 'individual'], 'grade_scheme': 'alevel',
           'has_written_exam': True, 'has_catalogue': True,
           'qualifications': [{'code': '7357', 'label': 'A-Level'}],
           'content_year_source': 'introduced_year'}

# An ID suffix distinguishes different skills under the same printed specification code.
# Each line gives the ID suffix, first teaching year, specification PDF page and title.
POINTS = '''
A1 12 12 Deduction, exhaustion and disproof by counterexample
A1_CONTRADICTION 13 12 Proof by contradiction
B1 12 13 Laws of indices for rational exponents
B2 12 13 Manipulating surds and rationalising denominators
B3 12 13 Quadratics, completing the square and discriminants
B4 12 13 Simultaneous equations in two variables
B5 12 13 Linear and quadratic inequalities
B6 12 13 Polynomials, algebraic division and the factor theorem
B7 12 13 Graphs, intersections, asymptotes and proportionality
B7_MODULUS 13 13 Graphs involving the modulus function
B8 13 14 Composite and inverse functions
B9 12 14 Basic transformations of graphs
B9_COMBINED 13 14 Combined transformations of graphs
B10 13 14 Partial fractions
B11 12 14 Modelling with functions and evaluating models
C1 12 14 Straight-line equations, gradients and models
C2 12 14 Equations and geometric properties of circles
C3 13 14 Parametric and Cartesian forms of curves
C4 13 15 Modelling with parametric equations
D1 12 15 Binomial expansions with positive integer powers
D1_RATIONAL 13 15 Binomial expansions with rational powers and convergence
D2 13 15 Sequences, recurrence and behaviour
D3 13 15 Sigma notation
D4 13 15 Arithmetic sequences and series
D5 13 15 Geometric sequences, series and sums to infinity
D6 13 15 Modelling with sequences and series
E1 12 16 Triangle areas, sine rule and cosine rule
E1_RADIANS 13 16 Radians, arc lengths and sector areas
E2 13 16 Small-angle approximations
E3 12 16 Trigonometric graphs, periodicity and exact values
E4 13 16 Reciprocal and inverse trigonometric functions
E5 12 16 Basic sine, cosine and tangent identities
E5_RECIPROCAL 13 16 Identities for secant, cosecant and cotangent
E6 13 16 Addition and double-angle formulae, and harmonic form
E7 12 17 Solving trigonometric equations
E8 13 17 Proofs with trigonometric identities
E9 13 17 Trigonometric models in context
F1 12 17 Exponential functions and their graphs
F2 12 17 Gradients of exponential functions
F3 12 17 Logarithmic functions, inverses and graphs
F4 12 17 Laws of logarithms
F5 12 17 Solving exponential equations
F6 12 18 Logarithmic graphs and estimating model parameters
F7 12 18 Exponential growth and decay models
G1 12 18 Tangents, gradients, second derivatives and first principles
G1_ADVANCED 13 18 Concavity, inflection and first principles for trigonometry
G2 12 18 Differentiating powers, sums and differences
G2_ADVANCED 13 18 Derivatives of exponential, logarithmic and trigonometric functions
G3 12 18 Tangents, normals, stationary points and optimisation
G3_INFLECTION 13 18 Points of inflection
G4 13 18 Product, quotient and chain rules, and related rates
G5 13 19 Implicit and parametric differentiation
G6 13 19 Constructing differential equations
H1 12 19 Fundamental theorem of calculus
H2 12 19 Integrating powers, sums and differences
H2_ADVANCED 13 19 Integrating exponential, reciprocal and trigonometric functions
H3 12 19 Definite integrals and areas under and between curves
H4 13 19 Integration as the limit of a sum
H5 13 19 Integration by substitution and by parts
H6 13 19 Integration using partial fractions
H7 13 20 Solving separable differential equations
H8 13 20 Interpreting differential-equation models
I1 13 20 Locating roots by change of sign
I2 13 20 Iteration, convergence and Newton–Raphson
I3 13 20 Numerical integration and the trapezium rule
I4 13 20 Numerical methods in context
J1 12 20 Vectors in two dimensions
J1_3D 13 20 Vectors in three dimensions
J2 12 21 Vector magnitude, direction and components
J3 12 21 Vector addition and scalar multiplication
J4 12 21 Position vectors and distances
J5 12 21 Solving mathematical and contextual problems with vectors
K1 12 21 Populations, samples, sampling methods and inference
L1 12 21 Diagrams for single-variable data, including histograms
L2 12 22 Scatter diagrams, regression, correlation and causation
L3 12 22 Measures of centre and spread, including standard deviation
L4 12 22 Outliers, data cleaning and selecting presentation methods
M1 12 22 Mutually exclusive and independent events
M2 13 22 Conditional probability, trees, Venn diagrams and tables
M3 13 22 Probability models and their assumptions
N1 12 23 Discrete and binomial distributions
N2 13 23 The Normal distribution and its probabilities
N3 13 23 Choosing and evaluating a statistical distribution
O1 12 23 Hypotheses, significance, tails, critical regions and p-values
O1_CORRELATION 13 23 Hypothesis tests for correlation
O2 12 23 Binomial tests for a proportion
O3 13 23 Normal tests for a mean
P1 12 24 SI base and derived quantities and units
Q1 12 24 Position, displacement, speed, velocity and acceleration
Q2 12 24 Displacement–time and velocity–time graphs
Q3 12 24 Constant acceleration in a straight line
Q3_VECTOR 13 24 Constant acceleration in two dimensions
Q4 12 24 Calculus for motion in a straight line
Q4_VECTOR 13 24 Calculus for motion in two dimensions
Q5 13 24 Projectile motion
R1 12 24 Forces and Newton’s first law
R2 12 25 Newton’s second law in straight-line motion
R2_RESOLVING 13 25 Newton’s second law with resolved forces
R3 12 25 Weight and motion under gravity
R4 12 25 Newton’s third law, equilibrium and connected particles
R4_RESOLVING 13 25 Resolving coplanar forces in equilibrium
R5 13 25 Resultant forces and motion in a plane
R6 13 25 Friction, rough surfaces and limiting equilibrium
S1 13 25 Moments and static equilibrium
3.21.1 12 26 Using and interpreting AQA’s large data set
OT1.1 12 11 Construct and present mathematical arguments
OT1.2 12 11 Use mathematical language and notation
OT1.3 12 11 Understand and use set notation
OT1.4 12 11 Recognise and evaluate incorrect proofs
OT2.1 12 11 Recognise mathematical structures in context
OT2.2 12 11 Use mathematical models and procedures to solve problems
OT2.3 12 11 Interpret results in context
OT2.4 12 11 Understand and use problem-solving strategies
OT2.5 12 11 Evaluate solutions and check their reasonableness
OT2.6 12 11 Understand and use technology to solve problems
OT3.1 12 12 Translate situations into models and make assumptions
OT3.2 12 12 Use a model to explore a situation
OT3.3 12 12 Interpret model outputs in context
OT3.4 12 12 Evaluate and refine mathematical models
OT3.5 12 12 Understand and use modelling assumptions
'''
TOPICS = ['Proof', 'Algebra and functions', 'Coordinate geometry', 'Sequences and series',
          'Trigonometry', 'Exponentials and logarithms', 'Differentiation', 'Integration',
          'Numerical methods', 'Vectors', 'Statistical sampling', 'Data presentation and interpretation',
          'Probability', 'Statistical distributions', 'Statistical hypothesis testing',
          'Quantities and units in mechanics', 'Kinematics', 'Forces and Newton’s laws', 'Moments']
TOPICS = dict(zip('ABCDEFGHIJKLMNOPQRS', TOPICS)) | {
    '3.21': 'Large data set', 'OT1': 'Mathematical argument, language and proof',
    'OT2': 'Mathematical problem solving', 'OT3': 'Mathematical modelling',
}
GROUPS = (
    ('PURE', 'Pure Mathematics', list('ABCDEFGHI'), [1, 2, 3]),
    ('VECTOR', 'Vectors', ['J'], [2]),
    ('MECH', 'Mechanics', list('PQRS'), [2]),
    ('STATS', 'Statistics', list('KLMNO') + ['3.21'], [3]),
    ('THEMES', 'Overarching themes', ['OT1', 'OT2', 'OT3'], [1, 2, 3]),
)
POINT_ROWS = [line.split(maxsplit=3) for line in POINTS.strip().splitlines()]
POINT_YEARS = {key: int(year) for key, year, *_ in POINT_ROWS}


def spec_id(key):
    return f'{PREFIX}_{key}'


def topic_code(key):
    if '.' in key:
        return key.rsplit('.', 1)[0]
    return key[0]


def build_spec():
    sections = []
    for slug, name, codes, components in GROUPS:
        topics = []
        for code in codes:
            points = []
            for key, year, page, title in POINT_ROWS:
                if topic_code(key) != code:
                    continue
                official = key.split('_')[0]
                points.append({'id': spec_id(key), 'code': official, 'title': title, 'introduced_year': int(year),
                               'official_reference': {'reference_id': f'7357-V1.3-{official}', 'code': official,
                                                      'source_pages': [int(page)], 'printed_pages': [int(page)],
                                                      'component_codes': [f'7357/{n}' for n in components],
                                                      'source_url': SPEC_URL}})
            topics.append({'id': f'{PREFIX}_TOP_{code}', 'code': code, 'kind': 'topic',
                           'title': TOPICS[code], 'points': points})
        sections.append({'id': f'{PREFIX}_SEC_{slug}', 'title': name, 'topics': topics})
    return {'subject_id': SUBJECT_ID, 'source_url': SPEC_URL, 'spec_version': '1.3 (31 January 2018)',
            'sections': sections}
