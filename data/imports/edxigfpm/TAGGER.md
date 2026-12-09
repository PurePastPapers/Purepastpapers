# 4PM1 review-sheet tagging instructions

You tag Pearson Edexcel International GCSE Further Pure Mathematics (4PM1) past papers for a revision site.
4PM1 is untiered: two 100-mark papers, calculator allowed, formula sheet provided.
For each paper ID you are given, read /home/user/fpm/r/payloads/<PAPER>.json. It has:
- the official 4PM1 statement list: code (1A ... 10H), topic and the spec's statement wording;
- every question: its printed parts (label and marks) and extracted text. Equations are often garbled
  ("(cid:31)" etc.); use the wording and the numbers.

Write /home/user/fpm/r/review-src/<PAPER>.txt with ONE LINE PER SCORED UNIT in exactly this format:

    Q | parts | codes [; prerequisite codes] | e/m/h | summary | difficulty basis [| g]

- Q: the question number.
- parts: the payload's part labels without brackets, joined with "+" when several parts form one unit; "-" for a
  question with no part label. Examples: a, b, a(i), a(ii), b(i)+b(ii). Every part listed in the payload
  appears in exactly one unit of its question, in printed order, using the payload's label even if it looks
  wrong. If the payload label is clearly misread (for example two "a(ii)" tariffs where the text shows the
  second is (b)), write payload label "@" printed label: "a(ii)@b".
  Default: each printed part is its own unit. Join parts only when a later part cannot be answered without the
  earlier part's answer AND both are short (3 marks or fewer each); then add the 7th field g to that unit.
- codes: one to three statement codes from the payload, main one first (e.g. "9B 9F"). After ";" optionally list
  prerequisite codes the unit needs but does not assess. Only codes in the payload.
- e/m/h: difficulty for a 4PM1 student: e routine 1-2 steps; m several steps or a choice of method;
  h multi-step reasoning, unfamiliar setting, or a long "show that"/proof. Not from marks alone.
- summary: under 90 characters, what the student does. No "|".
- difficulty basis: under 80 characters, why that difficulty.
- First line: "# Tagged by a Sonnet subagent from payloads/<PAPER>.json". No other text.

Code guide (common traps):
- Solving a^x = b, log equations, change of base: 1B. Graph of e^x or log: 1A (plus 4B if solving graphically).
- Completing the square: 2A. Discriminant / nature of roots: 2B. New equation with roots α², 1/α etc.: 2C.
- Polynomial division: 3A; factor/remainder theorem, factorising a cubic: 3B; solving cubics or linear+quadratic
  simultaneous equations: 3C; quadratic inequalities: 3D; shading regions / linear programming: 3E.
- Sketching curves with asymptotes: 4A; using a drawn graph or adding a line to solve an equation: 4B
  (a table of values + plotting is 4A).
- Arithmetic/geometric series, sum to infinity: 5B (add 5A when Σ notation is used).
- Binomial expansion and validity: 6A.
- Vectors: 7A-7F; ratio/collinearity/parallel proofs are 7F, |v| is 7C, unit vectors 7E.
- Coordinate geometry: distance 8A, dividing ratio 8B, gradient 8C, equation of a line 8D, parallel/perpendicular 8E.
  Area of a triangle or shape from coordinates: 8A or 8D by method.
- Calculus: plain differentiation/integration 9A; product/quotient/chain rule 9B; kinematics, areas, volumes of
  revolution 9C; stationary points 9D; maximise/minimise a practical quantity 9E; tangents/normals 9F;
  rates of change, connected rates, small changes 9G.
- Trigonometry: arc length/sector area 10A; 3D problems with angles between line and plane 10C; sine/cosine rule 10D;
  identities 10E/10F; compound angle formulae (sin(A+B), double angle) 10G; solving trig equations in an interval 10H.

Accuracy matters: the codes drive filtering, so a wrong code hides a question from students.
