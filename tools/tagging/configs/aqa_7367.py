SUBJECT = 'AQA_ALEVEL_FMATH_7367'
STEM = 'AQA_7367'
SOURCE_NOTE = 'AQA A-level Further Mathematics 7367 subject content areas; questions tagged by keyword rules and a text model'
P12 = ['1', '2']
SECTIONS = [
 {'code': 'PURE', 'title': 'Compulsory content', 'components': P12, 'topics': [
  {'code': 'A', 'title': 'Proof', 'points': [('A1', 'Proof by induction', r'induction|for all (positive )?integers|n\s*[≥>]\s*1')]},
  {'code': 'B', 'title': 'Complex numbers', 'points': [
    ('B1', 'Complex arithmetic, conjugates and roots of polynomials', r'complex|conjugate|\bi\b|real and imaginary|z\s*\*'),
    ('B2', 'Argand diagrams and loci', r'argand|loci|locus|\|z|\barg\b'),
    ('B3', 'Modulus-argument form and de Moivre\'s theorem', r'de moivre|modulus|argument|e\s*i\s*θ|cos\s*nθ|sin\s*nθ|nth roots?|roots of unity|cube roots of')]},
  {'code': 'C', 'title': 'Matrices', 'points': [
    ('C1', 'Matrix algebra, determinants and inverses', r'matri|determinant|inverse of|singular|transpose|(?-i:\bA\s*T\b|\bM\b|\bAB\b)'),
    ('C2', 'Linear transformations and invariance', r'transformation|invariant|shear|stretch|enlargement|rotation|reflection'),
    ('C3', 'Eigenvalues, eigenvectors and diagonalisation', r'eigen|diagonal|characteristic equation'),
    ('C4', 'Systems of linear equations in three variables', r'three planes|planes .* meet|sheaf|prism|consistent|unique solution')]},
  {'code': 'D', 'title': 'Further algebra and functions', 'points': [
    ('D1', 'Roots of polynomials', r'roots? α|α\s*,\s*β|αβ|α\s*\+\s*β|cubic equation .* roots|quartic'),
    ('D2', 'Summation of series and method of differences', r'∑|sum(mation)? of|method of differences|r\s*=\s*1|series'),
    ('D3', 'Maclaurin series', r'maclaurin|series expansion|first (three|two|four) (non-zero )?terms'),
    ('D4', 'Inequalities and rational functions', r'inequalit|rational function|asymptote|oblique'),
    ('D5', 'Conic sections (parabola, ellipse, hyperbola)', r'ellipse|hyperbola|parabola|conic|x\s*2\s*/\s*a'),
    ('D6', 'Graphs of reciprocal and modulus functions; transformations', r'y\s*=\s*1\s*/\s*f|sketch .* graph|modulus function')]},
  {'code': 'E', 'title': 'Further calculus', 'points': [
    ('E1', 'Improper integrals', r'improper|∞|infinity|converge|diverge'),
    ('E2', 'Volumes of revolution and mean value', r'volume|revolution|rotated|mean value'),
    ('E3', 'Integration techniques, reduction formulae', r'reduction formula|(?-i:\bI\s*n\b)|integrat|partial fraction'),
    ('E4', 'Arc length and surface area of revolution', r'arc length|length of the arc|surface area|parametric')]},
  {'code': 'F', 'title': 'Further vectors', 'points': [
    ('F1', 'Lines and planes', r'plane|line l|lines? l\d|cartesian equation of the line|vector equation|skew|intersect'),
    ('F2', 'Scalar and vector products', r'scalar product|vector product|×|cross product|shortest distance|perpendicular distance')]},
  {'code': 'G', 'title': 'Polar coordinates', 'points': [('G1', 'Polar curves and areas', r'polar|r\s*=\s*\d*\s*(\+|-)?\s*\d*\s*(cos|sin)|pole|initial line')]},
  {'code': 'H', 'title': 'Hyperbolic functions', 'points': [('H1', 'Hyperbolic functions and their inverses', r'sinh|cosh|tanh|arsinh|arcosh|artanh|hyperbolic|sech|cosech|coth')]},
  {'code': 'I', 'title': 'Differential equations', 'points': [
    ('I1', 'First-order differential equations and integrating factors', r'integrating factor|first[- ]order|dy\s*/\s*dx\s*\+'),
    ('I2', 'Second-order differential equations', r'second[- ]order|auxiliary|complementary function|particular integral|general solution|d\s*2\s*y'),
    ('I3', 'Modelling with differential equations: SHM, damping, coupled systems', r'simple harmonic|shm|damp|oscillat|coupled|predator|prey|extension|elastic|spring|string|displacement|particle')]},
  {'code': 'J', 'title': 'Numerical methods', 'points': [('J1', 'Numerical solution of differential equations and integration', r'euler|step length|mid-?point formula|numerical|trapezium rule|simpson')]},
 ]},
 {'code': 'MECH', 'title': 'Optional: Mechanics', 'components': ['3M'], 'topics': [
  {'code': 'M', 'title': 'Mechanics', 'points': [
    ('M1', 'Dimensional analysis', r'dimension'),
    ('M2', 'Momentum, impulse and collisions', r'momentum|impulse|collision|collides|coefficient of restitution|rebound|bounce|sphere'),
    ('M3', 'Work, energy and power', r'work done|energy|power|watt|\bW\b|kinetic|potential|hooke|elastic|spring|extension'),
    ('M4', 'Circular motion', r'circular|circle|angular speed|rad\s*s|conical|vertical circle|string .* rotat|horizontal circle'),
    ('M5', 'Centres of mass and moments', r'centre of mass|lamina|moment|rod|equilibrium|toppl|suspended|hang'),
    ('M6', 'Variable forces and motion in a line', r'variable force|resistance .* v|f\s*=\s*.*v|dv\s*/\s*dt|velocity|acceleration')]}]},
 {'code': 'STAT', 'title': 'Optional: Statistics', 'components': ['3S'], 'topics': [
  {'code': 'S', 'title': 'Statistics', 'points': [
    ('S1', 'Discrete random variables', r'discrete random|probability distribution|E\s*\(\s*X|Var\s*\(|expectation|variance'),
    ('S2', 'Poisson distribution', r'poisson|Po\s*\('),
    ('S3', 'Type I and Type II errors', r'type (I|II|1|2) error'),
    ('S4', 'Continuous random variables', r'continuous random|probability density|f\s*\(\s*x\s*\)\s*=|cumulative distribution|pdf|median|lower quartile'),
    ('S5', 'Chi-squared tests', r'chi|χ|contingency|goodness of fit|expected frequenc'),
    ('S6', 'Exponential distribution', r'exponential'),
    ('S7', 'Confidence intervals and t-tests', r'confidence interval|t-test|t-distribution|\bt\b test|sample mean|hypothes|significance')]}]},
 {'code': 'DISC', 'title': 'Optional: Discrete', 'components': ['3D'], 'topics': [
  {'code': 'D', 'title': 'Discrete', 'points': [
    ('D1', 'Graphs: Euler, planarity, isomorphism', r'planar|euler|isomorph|bipartite|complete graph|degree|vertices|kuratowski|hamiltonian|subgraph'),
    ('D2', 'Networks: spanning trees, shortest paths, route inspection, travelling salesperson', r'spanning tree|prim|kruskal|dijkstra|route inspection|chinese postman|travelling salesperson|nearest neighbour|tour|upper bound|lower bound'),
    ('D3', 'Network flows', r'flow|cut|capacit|source|sink|super-?source'),
    ('D4', 'Linear programming and the simplex method', r'simplex|linear programming|objective|maximise|minimise|slack|tableau|constraint'),
    ('D5', 'Critical path analysis', r'critical|activity|precedence|float|earliest|latest|gantt|project'),
    ('D6', 'Group theory', r'group|cayley|binary operation|identity element|inverse element|order of|subgroup|closure|associativ|commutativ|generator'),
    ('D7', 'Game theory', r'game|pay-?off|strategy|zero-sum|dominat|saddle point|play-safe|player')]}]},
]
