# ExamKI A-level 9MA0 2018-2020 shadows: human review sample

About 1 in 10 shadows, picked at random within each paper (at most one per question unit) so every paper and a spread of topics appear. Each entry: the original id, what changed, the shadow, the answer, the mark scheme and the blind-check score.

## EDX_9MA0_2018_JUNE_01 (75 shadows, 8 sampled)

### EDX_9MA0_2018_JUNE_01_Q05_U01_S2  (calculus (quotient rule, trig identities), 5 marks)
Original answer: A = 3/2. Variation: new coefficients

```
Given that

y = 4 sin θ / (3 sin θ + 3 cos θ),   −π/4 < θ < 3π/4

show that

dy/dθ = A / (1 + sin 2θ),   −π/4 < θ < 3π/4

where A is a rational constant to be found.

(5)
```

**Answer:** A = 4/3

**Mark scheme:**
- M1: Attempts the quotient rule (or product rule) to get dy/dθ = (±α cos θ(..) ± β sin θ(..))/(..)²
- A1: dy/dθ = [(3 sin θ + 3 cos θ)4 cos θ − 4 sin θ(3 cos θ − 3 sin θ)] / (3 sin θ + 3 cos θ)²
- M1: Expands and uses sin²θ + cos²θ = 1 in the numerator (or denominator)
- M1: Uses sin 2θ = 2 sin θ cos θ in the denominator
- A1: dy/dθ = 4/3/(1 + sin 2θ), so A = 4/3

Blind check: 5/5

### EDX_9MA0_2018_JUNE_01_Q08_U02_S3  (trigonometry (solving equations in context), 4 marks)
Original answer: 10:46 am. Variation: new model and threshold

```
The depth of water, D metres, in a harbour on a particular day is modelled by the formula

D = 7 + 3 sin (30t)°   0 ≤ t < 24

where t is the number of hours after midnight.

A boat enters the harbour at 6:30 am and it takes 2 hours 30 minutes to load its cargo.

The boat requires the depth of water to be at least 5.6 metres before it can leave the harbour.

(b) Find, to the nearest minute, the earliest time the boat can leave the harbour.
(Solutions based entirely on graphical or numerical methods are not acceptable.)

(4)
```

**Answer:** 11:04 am

**Mark scheme:**
- M1: Sets 7 + 3 sin(30t) = 5.6 and proceeds to sin(30t) = −0.466667
- A1: 30t = 332.2° (or 207.8°)
- dM1: Correct method to find the value of t after loading is complete: t = awrt 11.07
- A1: 11:04 am (or 11:05 am)

Blind check: 4/4 (Scheme alternative changed to the next minute up after the blind check.)

### EDX_9MA0_2018_JUNE_01_Q09_U02_S3  (calculus (implicit, vertical tangents), 5 marks)
Original answer: P(−5√3, −5√3/3). Variation: new curve

```
[Figure 4: sketch of the curve, with P the point furthest west and Q the point furthest east of O]

Figure 4 shows a sketch of the curve with equation x² − 6xy + 12y² = 96, for which dy/dx = (3y − x)/(12y − 3x)

The curve is used to model the shape of a cycle track with both x and y measured in km.

The points P and Q represent points that are furthest west and furthest east of the origin O, as shown in Figure 4.

Using dy/dx,

(b) find the exact coordinates of the point P.

(5)
```

**Answer:** P(−8√6, −2√6)

**Mark scheme:**
- M1: Deduces that the denominator is zero: 12y − 3x = 0, so x = 4y
- M1: Solves x = 4y and x² − 6xy + 12y² = 96 simultaneously
- A1: x = ±8√6 or y = ±2√6
- dM1: Uses x = 4y to find the other coordinate
- A1: P = (−8√6, −2√6) (Both coordinates negative, exact)

Blind check: 5/5

### EDX_9MA0_2018_JUNE_01_Q10_U02_S1  (modelling (maximum of a model), 1 marks)
Original answer: 5.53 m. Variation: new model

```
The height above ground, H metres, of a passenger on a roller coaster is modelled by H = 4e^(0.08 sin (0.5t)), where t is the time in seconds from the start of the ride.

(b) State the maximum height of the passenger above the ground.

(1)
```

**Answer:** 4e^0.08 = 4.33 m

**Mark scheme:**
- B1: Maximum height = 4e^0.08 = awrt 4.33 m (Condone lack of units)

Blind check: 1/1

### EDX_9MA0_2018_JUNE_01_Q11_U01_S3  (algebra (binomial expansion, rational powers), 6 marks)
Original answer: 1 + (5/2)x − (5/8)x². Variation: new expansion

```
(a) Use binomial expansions to show that √((1 + 12x)/(1 − 3x)) ≈ 1 + (15/2)x − (45/8)x²

(6)
```

**Answer:** 1 + (15/2)x − (45/8)x²

**Mark scheme:**
- B1: Writes as (1 + 12x)^(1/2)(1 − 3x)^(−1/2) o.e.
- M1: Attempts the binomial expansion of (1 + 12x)^(1/2): 1 + ½(12x) + (½)(−½)/2!(12x)²
- M1: Attempts the binomial expansion of (1 − 3x)^(−1/2): 1 + (−½)(−3x) + (−½)(−3/2)/2!(−3x)²
- A1: Both correct: (1 + 6x − 18x²)(1 + (3/2)x + (27/8)x²)
- dM1: Multiplies out to find the x and x² terms
- A1*: 1 + (15/2)x − (45/8)x² cso, with the x² terms shown

Blind check: 6/6

### EDX_9MA0_2018_JUNE_01_Q11_U02_S2  (algebra (validity of binomial expansions), 1 marks)
Original answer: |x| < 1/4. Variation: new expansion

```
√((1 + 8x)/(1 − x)) ≈ 1 + (9/2)x − (45/8)x²

A student substitutes x = 1/2 into both sides of this approximation in an attempt to find an approximation to a surd

(b) Give a reason why the student should not use x = 1/2

(1)
```

**Answer:** The expansion is only valid for |x| < 1/8, and x = 1/2 is outside this

**Mark scheme:**
- B1: The expansion is valid for |x| < 1/8; x = 1/2 > 1/8 so it should not be used (Accept |8x| < 1 with 8 × 1/2 > 1)

Blind check: 1/1

### EDX_9MA0_2018_JUNE_01_Q13_U01_S2  (integration (substitution or parts), 7 marks)
Original answer: (32/15)(2 + √2). Variation: new integrand and limit

```
Show that

∫ from 0 to 4 of 3x√(x + 5) dx = (4/5)(27 + 25√5)

(7)
```

**Answer:** (4/5)(27 + 25√5)

**Mark scheme:**
- M1: Chooses a suitable method: substitution u = x + 5 (or u² = x + 5) or integration by parts
- B1: Correct dx in terms of du (eg dx = du, or dx = 2u du)
- M1: Obtains an integral of the correct form, eg ∫ 3(u − 5)u^½ du
- dM1: Integrates to the form Au^(5/2) + Bu^(3/2) (or equivalent by parts)
- A1: Correct integrated expression, eg (6/5)u^(5/2) − 10u^(3/2)
- ddM1: Uses the correct limits (9 and 5 for u = x + 5) the correct way round
- A1*: (4/5)(27 + 25√5) cso with sufficient working

Blind check: 7/7 (CHANGED after blind check: needs a new blind solve)

### EDX_9MA0_2018_JUNE_01_Q14_U02_S2  (parametric equations (restricted domain, intersections), 8 marks)
Original answer: {k : 7 ≤ k < 37/4}. Variation: new parametric curve

```
A curve C has parametric equations

x = 4 + 2sin t,   y = 7 + 4cos 2t,   0 ≤ t < 2π

All points on C satisfy y = 11 − 2(x − 4)²

(b) (i) Sketch the curve C.
(ii) Explain briefly why C does not include all points of y = 11 − 2(x − 4)²,  x ∈ ℝ

(3)

The line with equation x + y = k, where k is a constant, intersects C at two distinct points.

(c) State the range of values of k, writing your answer in set notation.

(5)
```

**Answer:** (b) ∩-shaped parabola arc from (2, 3) to (6, 3), vertex (4, 11); x = 4 + 2sin t so 2 ≤ x ≤ 6; (c) {k : 9 ≤ k < 121/8}

**Mark scheme:**
- M1: (b)(i) A ∩-shaped parabola
- A1: (b)(i) Fully correct with ends at (2, 3) and (6, 3)
- B1: (b)(ii) Suitable reason, eg as x = 4 + 2sin t, 2 ≤ x ≤ 6
- B1: (c) Finds the lower value k = 9 (line through (6, 3))
- M1: (c) Finds where x + y = k meets y = 11 − 2(x − 4)² and proceeds to a 3TQ in x (or y)
- A1: (c) Correct 3TQ
- M1: (c) Uses b² − 4ac = 0 to find k = 121/8
- A1: (c) {k : 9 ≤ k < 121/8} (Set notation needed; correct inequality signs)

Blind check: 8/8 (blind checker: Sketch described in words.)

## EDX_9MA0_2018_JUNE_02 (87 shadows, 9 sampled)

### EDX_9MA0_2018_JUNE_02_Q01_U01_S3  (functions (composite), 2 marks)
Original answer: 40/9. Variation: new function

```
g(x) = (2x + 7)/(x − 4),   x ≥ 6

(a) Find gg(6).

(2)
```

**Answer:** 52/11

**Mark scheme:**
- M1: Substitutes x = 6 into g(x) to get g(6) = 19/2 and substitutes this into g
- A1: gg(6) = 52/11 or awrt 4.73

Blind check: 2/2

### EDX_9MA0_2018_JUNE_02_Q04_U01_S2  (sequences and series (sigma notation), 4 marks)
Original answer: 131 798. Variation: new series

```
(i) Show that ∑ from r = 1 to 10 of (7 + 2r + 3ʳ) = 88 752

(4)
```

**Answer:** 88 752

**Mark scheme:**
- M1: Splits into separate sums, eg ∑7 + ∑2r + ∑3ʳ, or lists terms
- M1: Uses an arithmetic series sum, eg ∑(7 + 2r) = (10/2)(2×9 + 9×2) or 70 + 110
- M1: Uses a geometric series sum: 3(3^10 − 1)/(3 − 1) = 88572
- A1*: 88 752 with no errors

Blind check: 4/4

### EDX_9MA0_2018_JUNE_02_Q04_U02_S3  (sequences and series (periodic), 3 marks)
Original answer: 325/3. Variation: new sequence

```
(ii) A sequence u₁, u₂, u₃, … is defined by

uₙ₊₁ = 1/uₙ,   u₁ = 5/2

Find the exact value of ∑ from r = 1 to 50 of uᵣ

(3)
```

**Answer:** 145/2

**Mark scheme:**
- M1: Lists terms u₁ = 5/2, u₂ = 2/5, u₃ = 5/2, ... (can be implied)
- M1: ∑ = 25 × (5/2 + 2/5) o.e.
- A1: 145/2

Blind check: 3/3

### EDX_9MA0_2018_JUNE_02_Q06_U01_S3  (algebra (factor theorem, hidden quadratics), 6 marks)
Original answer: (x − 2)(−3x² + 2x − 5); y = ±√2; 3. Variation: new cubic

```
f(x) = −5x³ + 14x² − 9x + 2,   x ∈ ℝ

(a) (i) Calculate f(2)
(ii) Write f(x) as a product of two algebraic factors.

(3)

Using the answer to (a)(ii),

(b) prove that there are exactly two real solutions to the equation

−5y⁶ + 14y⁴ − 9y² + 2 = 0

(2)

(c) deduce the number of real solutions, for 3π ≤ θ < 8π, to the equation

5tan³θ − 14tan²θ + 9tanθ − 2 = 0

(1)
```

**Answer:** (a) f(2) = 0; f(x) = (x − 2)(−5x² + 4x − 1); (b) y² = 2 only, so y = ±√2; (c) 5

**Mark scheme:**
- B1: (a)(i) f(2) = 0
- M1: (a)(ii) Divides by (x − 2) or compares coefficients to get a 3-term quadratic
- A1: (a)(ii) (x − 2)(−5x² + 4x − 1)
- M1: (b) Sets x = y² and considers the discriminant of −5x² + 4x − 1: 4² − 4(−5)(−1) = −4 < 0
- A1: (b) Complete proof: y² = 2 gives exactly two real solutions y = ±√2, and the quadratic has no real roots
- B1: (c) Deduces there are 5 solutions (tanθ = 2 once per π interval)

Blind check: 6/6

### EDX_9MA0_2018_JUNE_02_Q07_U01_S1  (trigonometry (equations with sec, double angle), 4 marks)
Original answer: π/12, 5π/12. Variation: new equation

```
(i) Solve, for 0 ≤ x < π/2, the equation

2√2 sin x = sec x

(4)
```

**Answer:** x = π/8, 3π/8

**Mark scheme:**
- B1: Uses sec x = 1/cos x
- M1: Uses sin 2x = 2 sin x cos x to reach sin 2x = √2/2
- dM1: Solves for 2x and divides by 2, in the given range
- A1: x = π/8, 3π/8 only

Blind check: 4/4

### EDX_9MA0_2018_JUNE_02_Q08_U01_S1  (modelling (quadratic models), 6 marks)
Original answer: H = (3/100)x(40 − x); 37.3 m. Variation: new trajectory

```
[Figure 1: graph of the trajectory of a rugby ball: height H against horizontal distance x, a ∩-shaped curve from O]

Figure 1 is a graph showing the trajectory of a rugby ball.

The height of the ball above the ground, H metres, has been plotted against the horizontal distance, x metres, measured from the point where the ball was kicked.

The ball travels in a vertical plane.

The ball reaches a maximum height of 8 metres and hits the ground at a point 50 metres from where it was kicked.

(a) Find a quadratic equation linking H with x that models this situation.

(3)

The ball passes over the horizontal bar of a set of rugby posts that is perpendicular to the path of the ball. The bar is 3 metres above the ground.

(b) Use your equation to find the greatest horizontal distance of the bar from O.

(3)
```

**Answer:** (a) H = (8/625)x(50 − x) (= 0.64x − 0.0128x²); (b) 44.8 m

**Mark scheme:**
- M1: (a) Uses H = Ax(50 − x) or H = 8 − A(x − 25)²
- dM1: (a) Uses x = 25, H = 8 (or x = 50, H = 0) to find A
- A1: (a) H = (8/625)x(50 − x) o.e.
- M1: (b) Sets their H = 3
- dM1: (b) Solves the quadratic (formula, completing the square)
- A1: (b) Chooses the larger root: awrt 44.8 m

Blind check: 6/6

### EDX_9MA0_2018_JUNE_02_Q08_U02_S2  (modelling (limitations), 1 marks)
Original answer: bar modelled as a line etc. Variation: new trajectory

```
[Figure 1: graph of the trajectory of a Gaelic football: height H against horizontal distance x, a ∩-shaped curve from O]

Figure 1 is a graph showing the trajectory of a Gaelic football.

The height of the ball above the ground, H metres, has been plotted against the horizontal distance, x metres, measured from the point where the ball was kicked.

The ball travels in a vertical plane.

The ball reaches a maximum height of 6 metres and hits the ground at a point 32 metres from where it was kicked.

(c) Give one limitation of the model.

(1)
```

**Answer:** eg the crossbar is modelled as a line but it has thickness, so the ball must clear it by more

**Mark scheme:**
- B1: Any one valid limitation in context, eg the crossbar is modelled as a line but it has thickness, so the ball must clear it by more

Blind check: 1/1 (CHANGED after blind check: needs a new blind solve)

### EDX_9MA0_2018_JUNE_02_Q10_U02_S1  (modelling (limitations), 1 marks)
Original answer: eg not spherical. Variation: new sweet

```
A spherical mint of radius 6 mm dissolves in the mouth. In a simple model the rate of decrease of the radius of the mint is inversely proportional to the square of the radius.

(c) Suggest a limitation of the model.

(1)
```

**Answer:** eg the mint will not stay spherical; as r → 0 the model gives an infinite rate of decrease; the rate depends on how hard it is sucked

**Mark scheme:**
- B1: Any valid limitation, eg the mint may not remain a sphere; dr/dt becomes infinite as r → 0; sucking rate is not constant

Blind check: 1/1

### EDX_9MA0_2018_JUNE_02_Q11_U02_S1  (calculus (decreasing functions), 3 marks)
Original answer: f′(x) = −4/(x − 3)² − 4/(1 − 2x)² < 0. Variation: new fraction

```
f(x) = (9 + 8x − 6x²)/((x − 4)(1 − 3x)),   x > 4

Given that f(x) ≡ 2 + 5/(x − 4) − 3/(1 − 3x),

(b) Prove that f(x) is a decreasing function.

(3)
```

**Answer:** f′(x) = −5/(x − 4)² − 9/(1 − 3x)² < 0 for all x > 4

**Mark scheme:**
- M1: Differentiates to the form ±α(x − 4)⁻² ± β(1 − 3x)⁻²
- A1ft: f′(x) = −5(x − 4)⁻² − 9(1 − 3x)⁻²
- A1: Explains both terms are negative as the squares are positive, so f′(x) < 0 and f is decreasing

Blind check: 3/3

## EDX_9MA0_2018_JUNE_03 (72 shadows, 7 sampled)

### EDX_9MA0_2018_JUNE_03_Q03_U03_S2  (probability (first success), 2 marks)
Original answer: 0.06561. Variation: new experiment

```
In an experiment a group of students each repeatedly shoot a ball at a basketball hoop.

For each child, the random variable H represents the number of times the throw goes through the hoop in the first 8 throws.

Peta models H as B(8, 0.2)

For each child the random variable F represents the number of the throw on which the throw first goes through the hoop.

Using Peta's assumptions about this experiment,

(c) find P(F = 3)

(2)
```

**Answer:** 0.128

**Mark scheme:**
- M1: (0.8)^2 × 0.2
- A1: 0.128

Blind check: 2/2

### EDX_9MA0_2018_JUNE_03_Q03_U04_S3  (probability (discrete distributions, arithmetic series), 6 marks)
Original answer: α = 0.02; 0.09. Variation: new experiment

```
In an experiment a group of children each repeatedly try to throw a hoop over a peg.

For each child, the random variable H represents the number of times the throw lands over the peg in the first 15 throws.

Peta models H as B(15, 0.1)

For each child the random variable F represents the number of the throw on which the throw first lands over the peg.

Thomas assumes that in this experiment no child will need more than 10 throws for the throw to succeed for the first time. He models P(F = n) as

P(F = n) = 0.055 + (n − 1) × α

where α is a constant.

(d) Find the value of α

(4)

(e) Using Thomas' model, find P(F = 4)

(1)

(f) Explain how Peta's and Thomas' models differ in describing the probability that a throw succeeds in this experiment.

(1)
```

**Answer:** (d) α = 0.01; (e) 0.085; (f) Peta: the probability of success is the same on every throw; Thomas: the probability increases with each throw

**Mark scheme:**
- M1: (d) Uses ∑ P(F = n) = 1 for n = 1 to 10
- M1: (d) Forms 10 × 0.055 + α(0 + 1 + ... + 9) o.e. (arithmetic series)
- A1: (d) 0.55 + 45α = 1
- A1: (d) α = 0.01
- B1ft: (e) 0.055 + 3 × their α = 0.085
- B1: (f) Peta's model has a constant probability of success on each throw; Thomas' model has the probability (of success) increasing with each throw

Blind check: 6/6

### EDX_9MA0_2018_JUNE_03_Q04_U06_S1  (statistics (choosing measures), 2 marks)
Original answer: median and IQR (outliers). Variation: new data

```
[Box plot of the times  in minutes: lower whisker 15  Q₁ 22  median 35  Q₃ 49  upper whisker 68  outliers at 92 and 105]

Priya asks every one of the students the time  x minutes  it takes them to travel to school.

Priya's results are summarised by the box plot and summary statistics below.

n = 120   ∑x = 5280   ∑x² = 281 500

(f) State, giving a reason, whether you would recommend using the mean and standard deviation or the median and interquartile range to describe these data.

(2)
```

**Answer:** Median and IQR: there are outliers (92 and 105) which affect the mean and standard deviation

**Mark scheme:**
- B1: There are outliers (or the data are skewed) which affect the mean and s.d.
- dB1: Therefore use the median and IQR

Blind check: 2/2 (re-checked blind after box-plot fix)

### EDX_9MA0_2018_JUNE_03_Q04_U07_S3  (statistics (effect of changing data), 3 marks)
Original answer: median and Q3 lower. Variation: new data

```
[Box plot of the times  in minutes: lower whisker 5  Q₁ 12  median 21  Q₃ 33  upper whisker 52  outliers at 68 and 75]

Priya asks every one of the visitors the time  x minutes  it takes them to queue at a theme park ride.

Priya's results are summarised by the box plot and summary statistics below.

n = 150   ∑x = 3420   ∑x² = 107 900

Two of the visitors, Rana and David, change how they queue after Priya collected her data.

Rana's time has changed from 40 minutes to 15 minutes and David's time has changed from 36 minutes to 18 minutes.

Priya drew her box plot again and only had to change two values.

(g) Explain which two values Priya must have changed and whether each of these values has increased or decreased.

(3)
```

**Answer:** The median and the upper quartile both decrease; the lower whisker 5, Q₁ 12 and the outliers do not change

**Mark scheme:**
- B1: Lowest value 5, Q₁ = 12 and the outliers will not change (or states the median and Q₃ are the values that change)
- M1: Two values above Q₃ now lie below the median 21, so more values are below 21 than above: the median or Q₃ will be lower
- A1: Both the median and the upper quartile are lower

Blind check: 3/3 (re-checked blind after box-plot fix)

### EDX_9MA0_2018_JUNE_03_Q07_U01_S3  (mechanics (friction, forces at an angle), 8 marks)
Original answer: 0.396 m s⁻²; pushing increases R. Variation: new crate and force (flipped: pushed first, then pulled)

```
[Figure 1: crate of mass 15 kg on a horizontal floor, handle force 50 N at angle α above the horizontal]

A wooden crate of mass 15 kg is pushed in a straight line along a rough horizontal floor using a handle attached to the crate.

The handle is inclined at an angle α to the floor, as shown in Figure 1, where tan α = 5/12

The thrust in the handle is 50 N.

The coefficient of friction between the crate and the floor is 0.15

The crate is modelled as a particle and the handle is modelled as a light rod.

Using the model,

(a) find the acceleration of the crate.

(6)

The crate is now pulled along the same floor using the handle. The handle is again inclined at the same angle α to the floor, and the tension in the handle is 50 N as shown in Figure 2 below.

(b) Explain briefly why the acceleration of the crate would now be greater than the acceleration of the crate found in part (a).

(2)
```

**Answer:** (a) 1.41 m s⁻² (or 1.4); (b) Pulling decreases the normal reaction R (the vertical component of the tension now acts upwards), so the friction μR decreases and the acceleration is greater

**Mark scheme:**
- M1: (a) Resolves vertically
- A1: (a) R − 50 sin α = 15g, R = 166.23
- M1: (a) Resolves horizontally (N2L)
- A1: (a) 50 cos α − F = 15a
- B1: (a) F = 0.15R
- A1: (a) a = awrt 1.41 or 1.4 m s⁻²
- B1: (b) Pulling decreases R which decreases the (maximum) friction
- B1: (b) The resultant force is greater so the acceleration is greater

Blind check: 7/8 (Blind checker arithmetic slip (1.42 vs awrt 1.41); shadow fine.)

### EDX_9MA0_2018_JUNE_03_Q09_U02_S2  (mechanics (moments and resolving), 7 marks)
Original answer: x = 2a/3; tan β = 5/4. Variation: new plank

```
[Figure 3: horizontal plank AB with end A against a vertical wall; rope from B to C on the wall above A, at angle α to the plank; block P on the plank, AP = x]

A plank, AB, of mass M and length 2a, rests with its end A against a rough vertical wall.

The plank is held in a horizontal position by a rope. One end of the rope is attached to the plank at B and the other end is attached to the wall at the point C, which is vertically above A.

A small block of mass 4M is placed on the plank at the point P, where AP = x.

The plank is in equilibrium in a vertical plane which is perpendicular to the wall.

The angle between the rope and the plank is α, where tan α = 3/4, as shown in Figure 3.

The plank is modelled as a uniform rod, the block is modelled as a particle and the rope is modelled as a light inextensible string.

The tension in the rope is 5Mg(4x + a)/(6a)

The magnitude of the horizontal component of the force exerted on the plank at A by the wall is (8/3)Mg.

(b) Find x in terms of a.

(2)

The force exerted on the plank at A by the wall acts in a direction which makes an angle β with the horizontal.

(c) Find the value of tan β

(5)
```

**Answer:** (b) x = (3/4)a; (c) tan β = 9/8

**Mark scheme:**
- M1: (b) T cos α = (8/3)Mg (horizontal resolution) with their T
- A1: (b) x = (3/4)a
- M1: (c) Resolves vertically (or moments about B)
- A1ft: (c) Y + T sin α = 5Mg
- A1: (c) Y = 3Mg
- M1: (c) tan β = Y/X
- A1: (c) tan β = 9/8

Blind check: 7/7

### EDX_9MA0_2018_JUNE_03_Q09_U03_S2  (mechanics (limiting tension), 3 marks)
Original answer: x ≤ 5a/3. Variation: new plank

```
[Figure 3: horizontal plank AB with end A against a vertical wall; rope from B to C on the wall above A, at angle α to the plank; block P on the plank, AP = x]

A plank, AB, of mass M and length 2a, rests with its end A against a rough vertical wall.

The plank is held in a horizontal position by a rope. One end of the rope is attached to the plank at B and the other end is attached to the wall at the point C, which is vertically above A.

A small block of mass 4M is placed on the plank at the point P, where AP = x.

The plank is in equilibrium in a vertical plane which is perpendicular to the wall.

The angle between the rope and the plank is α, where tan α = 3/4, as shown in Figure 3.

The plank is modelled as a uniform rod, the block is modelled as a particle and the rope is modelled as a light inextensible string.

The tension in the rope is 5Mg(4x + a)/(6a)

The rope will break if the tension in it exceeds 6Mg.

(d) Explain how this will restrict the possible positions of P. You must justify your answer carefully.

(3)
```

**Answer:** 5Mg(4x + a)/(6a) ≤ 6Mg ⇒ x ≤ (31/20)a, so P must be no more than (31/20)a from A (it cannot be between (31/20)a and 2a from A)

**Mark scheme:**
- M1: Sets 5Mg(4x + a)/(6a) ≤ 6Mg and solves for x
- A1: x ≤ (31/20)a
- A1: Explains that P cannot be more than (31/20)a from A (as (31/20)a < 2a)

Blind check: 3/3

## EDX_9MA0_2019_JUNE_01 (60 shadows, 6 sampled)

### EDX_9MA0_2019_JUNE_01_Q02_U01_S2  (functions (roots from graphs), 2 marks)
Original answer: draw y = 2x + ½. Variation: new equation

```
[Figure 1: plot of part of the curve y = cos x, x in radians]

Figure 1 shows a plot of part of the curve with equation y = cos x where x is measured in radians.

(a) Use the graph to show why the equation

cos x − 4x − 1/2 = 0

has only one real root, giving a reason for your answer.

(2)
```

**Answer:** Draw y = 4x + 1/2: it meets y = cos x exactly once, so there is only one root

**Mark scheme:**
- M1: Draws the straight line y = 4x + 1/2 on the diagram
- A1: States there is only one intersection, so only one (real) root

Blind check: 2/2

### EDX_9MA0_2019_JUNE_01_Q04_U01_S3  (algebra (binomial expansion, negative fractional power), 4 marks)
Original answer: 1/2 + x/16 + 3x²/256. Variation: new expansion

```
(a) Find the first three terms, in ascending powers of x, of the binomial expansion of

1/√(25 − x)

giving each coefficient in its simplest form.

(4)
```

**Answer:** 1/5 + (1/250)x + (3/25000)x²

**Mark scheme:**
- B1: Takes out 25^(−1/2) = 1/5: (1/5)(1 − x/25)^(−1/2)
- M1: Binomial form 1 + (−½)(−x/25) + (−½)(−3/2)/2! (−x/25)²
- A1: Two correct terms
- A1: 1/5 + (1/250)x + (3/25000)x²

Blind check: 4/4

### EDX_9MA0_2019_JUNE_01_Q08_U01_S3  (integration (area under a cubic), 4 marks)
Original answer: 20/3. Variation: new cubic

```
[Figure 2: sketch of part of the curve y = x(x + 2)(x − 6), with region R₁ between the curve and the negative x-axis shaded]

Figure 2 shows a sketch of part of the curve with equation y = x(x + 2)(x − 6).

The region R₁ shown shaded in Figure 2 is bounded by the curve and the negative x-axis.

(a) Show that the exact area of R₁ is 28/3

(4)
```

**Answer:** 28/3

**Mark scheme:**
- B1: Expands: y = x³ − 4x² − 12x
- M1: Integrates: each power increased by one
- dM1: Uses the limits −2 and 0 the correct way round
- A1*: Area = 28/3

Blind check: 4/4

### EDX_9MA0_2019_JUNE_01_Q08_U02_S2  (integration (signed areas), 6 marks)
Original answer: (b + 2)²(3b² − 20b + 20); net area zero to 5.442. Variation: new cubic

```
[Figure 2: sketch of part of the curve y = x(x + 3)(x − 6), with regions R₁ (between −3 and 0) and R₂ (between 0 and x = b, below the x-axis) shaded]

The curve has equation y = x(x + 3)(x − 6). The region R₁, bounded by the curve and the negative x-axis, has area 135/4

The region R₂ is bounded by the curve, the positive x-axis and the line with equation x = b, where b is a positive constant and 0 < b < 6

Given that the area of R₁ is equal to the area of R₂

(b) verify that b satisfies the equation

(b + 3)²(1b² − 10b + 15) = 0

(4)

The roots of the equation 1b² − 10b + 15 = 0 are 1.838 and 8.162 to 3 decimal places.
The value of b is therefore 1.838 to 3 decimal places.

(c) Explain, with the aid of a diagram, the significance of the root 8.162

(2)
```

**Answer:** (b) verified; (c) b = 8.162 is where ∫ from −3 to b of y dx = 0: R₁ plus the area above the axis between 6 and 8.162 equals the area below the axis between 0 and 6

**Mark scheme:**
- M1: (b) Integrates from 0 to b and sets −(their integral) = 135/4
- dM1: (b) Multiplies out/rearranges to a quartic in b
- A1: (b) Correct quartic
- A1*: (b) Shows it equals (b + 3)²(1b² − 10b + 15) (expands or divides) with a conclusion
- B1: (c) Diagram showing the curve beyond x = 6 with the region between 6 and 8.162 above the axis
- B1: (c) Explains that the area above the axis (R₁ and the part between 6 and 8.162) equals the area below between 0 and 6, so the signed integral from −3 to 8.162 is zero

Blind check: 5/6 (CHANGED after blind check: needs a new blind solve checker slip: no diagram in (c))

### EDX_9MA0_2019_JUNE_01_Q10_U01_S3  (proof (by exhaustion/cases), 4 marks)
Original answer: n² + 2 not divisible by 4. Variation: new statement

```
(i) Prove that for all n ∈ ℕ, n² + 1 is not divisible by 3

(4)
```

**Answer:** Proof by cases: n = 3k: 9k² + 1; n = 3k + 1: 9k² + 6k + 2; n = 3k + 2: 9k² + 12k + 5 = 3(3k² + 4k + 1) + 2; none is a multiple of 3

**Mark scheme:**
- M1: Considers the cases (even/odd, or n = 3k, 3k ± 1) with a correct algebraic form
- A1: One case fully correct, shown not to be a multiple
- A1: Second (and every) case correct
- A1: Complete proof with conclusion: n² + 1 is not divisible by 3

Blind check: 4/4

### EDX_9MA0_2019_JUNE_01_Q12_U01_S1  (calculus and modelling (product rule, modulus), 10 marks)
Original answer: tan x = 4; 3.18 m. Variation: new model

```
f(x) = 8e^(−0.2x) sin x,   x ≥ 0

(a) Show that the x coordinates of the turning points of the curve with equation y = f(x) satisfy the equation tan x = 5

(4)

[Figure 3: sketch of part of the curve y = f(x), a decaying oscillation]

(b) Sketch the graph of H against t where

H(t) = |8e^(−0.2t) sin t|   t ≥ 0

showing the long-term behaviour of this curve.

(2)

The function H(t) is used to model the height, in metres, of a ball above the ground t seconds after it has been kicked.

Using this model, find

(c) the maximum height of the ball above the ground between the first and second bounce.

(3)

(d) Explain why this model should not be used to predict the time of each bounce.

(1)
```

**Answer:** (a) shown; (b) series of arches of decreasing height touching the t-axis at multiples of π, tending to 0; (c) 3.18 m; (d) the model has bounces every π seconds, but in reality the time between bounces decreases

**Mark scheme:**
- M1: (a) Product rule: f′(x) = −1.6e^(−0.2x) sin x + 8e^(−0.2x) cos x
- A1: (a) Correct f′(x)
- M1: (a) Sets f′(x) = 0, cancels the exponential and divides by cos x
- A1*: (a) tan x = 5
- M1: (b) Arches all above the t-axis touching it at multiples of π
- A1: (b) Decreasing heights tending to zero
- M1: (c) Solves tan t = 5 for the correct arch: t = 1π + arctan 5 = 4.515
- M1: (c) Substitutes into H(t)
- A1: (c) awrt 3.18 m
- B1: (d) eg the times between bounces are constant (π) in the model, which is unrealistic as they get shorter

Blind check: 10/10

## EDX_9MA0_2019_JUNE_02 (63 shadows, 6 sampled)

### EDX_9MA0_2019_JUNE_02_Q02_U01_S1  (numerical methods (trapezium rule in context), 4 marks)
Original answer: 415 m; overestimate. Variation: new data

```
The speed of a small jet aircraft was measured every 4 seconds.

The results are given in the table below with the time in seconds and the speed in m s⁻¹.

Time (s): 0 4 8 12 16 20
Speed (m s⁻¹): 0 3 8 15 24 35

Using all of this information,

(a) estimate the distance travelled by the aircraft in these 20 seconds.

(3)

Given that the aircraft accelerated smoothly, its acceleration increasing in these 20 seconds,

(b) explain whether your answer to part (a) is an underestimate or an overestimate of the distance travelled.

(1)
```

**Answer:** (a) 270 m; (b) overestimate: the speed–time graph is convex (curving upwards), so the trapezia lie above the curve

**Mark scheme:**
- M1: (a) Uses the trapezium rule structure (h/2)[y₀ + 2(y₁ + ... + y₄) + y₅] (or sums trapezia)
- M1: (a) Correct h = 4 and values
- A1: (a) 270 m
- B1ft: (b) Overestimate, with a reason: the graph curves upwards so the tops of the trapezia are above the curve

Blind check: 4/4

### EDX_9MA0_2019_JUNE_02_Q04_U01_S2  (parametric equations (intersection with a circle), 6 marks)
Original answer: S(5√2, −4). Variation: new curve, circle and quadrant

```
[Figure 2: the curve C₁ and the circle C₂ meeting at four points, one in each quadrant]

The curve C₁ with parametric equations

x = 8 cos t,   y = 4√2 sin t,   0 ≤ t < 2π

meets the circle C₂ with equation

x² + y² = 56

at four distinct points as shown in Figure 2.

Given that one of these points, S, lies in the 3rd quadrant, find the Cartesian coordinates of S.

(6)
```

**Answer:** S(−4√3, −2√2)

**Mark scheme:**
- M1: Substitutes the parametric equations into x² + y² = 56: 64cos²t + 32sin²t = 56
- M1: Uses cos²t + sin²t = 1 to get an equation in one trig function
- A1: sin²t = 1/4 (or cos²t = 3/4)
- dM1: Finds t (or sin t and cos t) giving a point in the 3rd quadrant
- M1: Substitutes to find x and y
- A1: S = (−4√3, −2√2)

Blind check: 6/6

### EDX_9MA0_2019_JUNE_02_Q06_U01_S2  (functions (composite, piecewise), 2 marks)
Original answer: 13. Variation: new function

```
[Figure 4: sketch of the graph of y = g(x)]

g(x) = (x − 1)² + 3   for x ≤ 1
g(x) = 2x + 1   for x > 1

(a) Find the value of gg(0).

(2)
```

**Answer:** 9

**Mark scheme:**
- M1: Full method: g(0) = 4, then uses the correct piece for g(4)
- A1: gg(0) = 9

Blind check: 2/2

### EDX_9MA0_2019_JUNE_02_Q09_U01_S2  (modelling (logarithmic graphs), 3 marks)
Original answer: k = 10^(−1.77) ≈ 0.017. Variation: new data

```
A research engineer is testing the braking system of a car in wet conditions.

The engineer records the braking distance, d metres, when the brakes are applied from a speed of V km h⁻¹.

A graph of log₁₀ d against log₁₀ V is a straight line which crosses the vertical axis at −1.92

(a) Explain how this graph would lead the engineer to believe that the braking distance should be modelled by the formula

d = kVⁿ   where k and n are constants

with k ≈ 0.012

(3)
```

**Answer:** log₁₀ d = n log₁₀ V + log₁₀ k is a straight line with gradient n and intercept log₁₀ k = −1.92, so k = 10^(−1.92) ≈ 0.012

**Mark scheme:**
- M1: Writes log₁₀ d = m log₁₀ V + c (straight line) or takes logs of d = kVⁿ
- A1: log₁₀ d = log₁₀ k + n log₁₀ V, so the straight line gives d = kVⁿ
- A1: log₁₀ k = −1.92 ⇒ k = 10^(−1.92) ≈ 0.012

Blind check: 3/3

### EDX_9MA0_2019_JUNE_02_Q09_U02_S3  (modelling (power law, logs, in context), 6 marks)
Original answer: d = 0.017V^2.08; 98.2 m < 100 m, stops. Variation: new data

```
A research engineer models the braking distance, d metres, of a car in wet conditions from a speed of V km h⁻¹ by d = kVⁿ.

A graph of d against V passes through the point (30, 22).

Using this information, with k = 0.024

(b) find a complete equation for the model giving the value of n to 3 significant figures.

(3)

Sam is driving this car at 50 km h⁻¹ in wet conditions when he notices a large puddle in the road 80 m ahead. It takes him 1.0 seconds to react before applying the brakes.

(c) Use your formula to find out if Sam will be able to stop before reaching the puddle.

(3)
```

**Answer:** (b) d = 0.024V^2.01; (c) reaction 13.9 m + braking 62.4 m = 76.3 m < 80 m, so he can stop before the puddle

**Mark scheme:**
- M1: (b) Substitutes (30, 22): 22 = 0.024 × 30ⁿ
- M1: (b) Uses logs to find n
- A1: (b) d = 0.024V^2.01
- M1: (c) Reaction distance: 50/3.6 × 1.0 = 13.89 m
- M1: (c) Braking distance 0.024 × 50^2.01 = 62.4 m, and adds
- A1: (c) Total 76.3 m (or awrt 75.2 m using unrounded n) < 80 m, so he will stop in time

Blind check: 6/6

### EDX_9MA0_2019_JUNE_02_Q13_U02_S3  (calculus (optimisation), 6 marks)
Original answer: r = 1.05; 17 m². Variation: new volume

```
The surface area, A m², of a grain silo of radius r m is modelled by

A = 30/r + (5/3)πr²

The manufacturer needs to minimise the surface area of the grain silo.

(b) Use calculus to find the radius of the grain silo for which the surface area is a minimum.

(4)

(c) Calculate the minimum surface area of the grain silo, giving your answer to the nearest integer.

(2)
```

**Answer:** (b) r = 1.42 m; (c) 32 m²

**Mark scheme:**
- M1: (b) Differentiates: dA/dr = −30r⁻² + (10/3)πr
- A1: (b) Correct derivative
- M1: (b) Sets dA/dr = 0 and solves: r³ = 9/π
- A1: (b) r = awrt 1.42 m
- M1: (c) Substitutes their r into A
- A1: (c) 32 m²

Blind check: 6/6

## EDX_9MA0_2019_JUNE_31 (42 shadows, 4 sampled)

### EDX_9MA0_2019_JUNE_31_Q01_U01_S3  (statistics (tree diagrams), 6 marks)
Original answer: (b) 12/25; (c) 21/50. Variation: new bags

```
Three bags, A, B and C, each contain some red beads and some green beads.

Bag A contains 2 red beads and 8 green beads only
Bag B contains 1 red bead and 4 green beads only
Bag C contains 1 red bead and 2 green beads only

Priya selects at random one bead from bag A.
If it is red, Priya stops selecting.
If it is green, Priya continues by selecting at random one bead from bag B.
If it is red, Priya stops selecting.
If it is green, Priya continues by selecting at random one bead from bag C.

(a) Draw a tree diagram to represent this information.

(2)

(b) Find the probability that Priya selects 3 green beads.

(2)

(c) Find the probability that Priya selects at least 1 bead of each colour.

(2)
```

**Answer:** (a) A: red 1/5, green 4/5; then B: red 1/5, green 4/5; then C: red 1/3, green 2/3 (branches stop after red); (b) 32/75; (c) 28/75

**Mark scheme:**
- B1: (a) Correct tree shape: a red branch ends, a green branch continues, for A then B then C
- dB1: (a) Correct probabilities on all branches: 1/5, 4/5; 1/5, 4/5; 1/3, 2/3
- M1: (b) 4/5 × 4/5 × 2/3
- A1: (b) 32/75 oe
- M1: (c) 4/5 × 1/5 + 4/5 × 4/5 × 1/3 (or 1 − 1/5 − 32/75)
- A1: (c) 28/75 oe

Blind check: 6/6

### EDX_9MA0_2019_JUNE_31_Q03_U03_S3  (statistics (log models), 5 marks)
Original answer: a = 0.0151, n = 0.89. Variation: new context

```
Sam is investigating the relationship between the area, x km², and the number of fish species, y, for different lakes.

Sam takes a random sample of 22 lakes and finds the product moment correlation coefficient between x and y to be 0.401

Sam codes the data using m = log₁₀x and c = log₁₀y and obtains the model c = 0.63 + 0.27m

(c) Show that the relationship between y and x can be written in the form y = axⁿ where a and n are constants to be found.

(5)
```

**Answer:** y = 4.27x^0.27 (a = 4.27, n = 0.27)

**Mark scheme:**
- M1: log₁₀y = 0.63 + 0.27log₁₀x
- M1: Uses log laws: log₁₀y = log₁₀(10^0.63) + log₁₀(x^0.27)
- M1: y = 10^0.63 × x^0.27
- A1: a = awrt 4.27
- A1: n = 0.27

Blind check: 5/5

### EDX_9MA0_2019_JUNE_31_Q04_U02_S2  (statistics (binomial model), 5 marks)
Original answer: 0.703; 51.7; supports. Variation: new data (flipped: model does not fit)

```
Magda is studying the daily mean total cloud cover, in oktas, at a weather station in Norfolk. The daily mean total cloud cover for 150 days is summarised below.

Daily mean total cloud cover (oktas): 0 1 2 3 4 5 6 7 8
Frequency (number of days):           0 2 7 15 30 38 26 24 8

One of the 150 days is selected at random.

Magda models the daily mean total cloud cover with the random variable X ~ B(8, 0.6)

Using Magda's model,

(b) (i) find P(X ⩾ 6)

(2)

(ii) find, to 1 decimal place, the expected number of days in a sample of 150 days with a daily mean total cloud cover of 7

(2)

(c) Explain whether or not your answers to part (b) support the use of Magda's model.

(1)
```

**Answer:** (i) 0.315; (ii) 13.4; (c) No: 13.4 is not close to the observed 24 days with 7 oktas, so the model may not be suitable

**Mark scheme:**
- M1: (b)(i) 1 − P(X ⩽ 5) or P(6) + P(7) + P(8)
- A1: (b)(i) awrt 0.315
- M1: (b)(ii) 150 × P(X = 7) [= 150 × 0.0896…]
- A1: (b)(ii) awrt 13.4
- B1ft: (c) Does not support: compares 13.4 with 24 (or 0.315 with 0.387)

Blind check: 5/5

### EDX_9MA0_2019_JUNE_31_Q05_U03_S1  (statistics (test for a normal mean), 5 marks)
Original answer: p = 0.0468, reject H₀. Variation: new context (flipped: not significant)

```
A machine fills bags of sugar. The amount put into each, D g, follows a normal distribution with mean 1000 g

The machine is adjusted so that the standard deviation of the amount is now 4 g

Following the adjustments, Hannah believes that the mean amount put in each is less than 1000 g

She takes a random sample of 25 bags and finds the mean amount to be 998.8 g

(c) Test Hannah's belief at the 5% level of significance. You should state your hypotheses clearly.

(5)
```

**Answer:** H₀: μ = 1000, H₁: μ < 1000; P(D̄ < 998.8) = 0.0668 > 0.05 (or critical value 998.684); do not reject H₀: insufficient evidence to support Hannah's belief

**Mark scheme:**
- B1: H₀: μ = 1000, H₁: μ < 1000
- M1: D̄ ~ N(1000, 4²/25)
- A1: P(D̄ < 998.8) = awrt 0.0668 (z = −1.500) or critical value 998.684
- M1: Compares 0.0668 with 0.05 (or 998.8 with 998.684)
- A1: There is insufficient evidence to support Hannah's belief

Blind check: 5/5

## EDX_9MA0_2019_JUNE_32 (30 shadows, 3 sampled)

### EDX_9MA0_2019_JUNE_32_Q01_U01_S2  (mechanics (variable acceleration, vectors), 3 marks)
Original answer: 6i − 15j. Variation: new numbers

```
[In this question position vectors are given relative to a fixed origin O]

At time t seconds, where t ⩾ 0, a particle, P, moves so that its velocity v m s⁻¹ is given by

v = 2ti − 10t^(3/2)j

When t = 0, the position vector of P is (−60i + 400j) m.

(a) Find the acceleration of P when t = 9

(3)
```

**Answer:** (2i − 45j) m s⁻²

**Mark scheme:**
- M1: Differentiates v
- A1: a = 2i − 15t^(1/2)j
- A1: (2i − 45j) m s⁻²

Blind check: 3/3

### EDX_9MA0_2019_JUNE_32_Q02_U01_S3  (mechanics (constant acceleration vectors, direction), 4 marks)
Original answer: T = 8. Variation: new vectors

```
A particle, P, moves with constant acceleration (2i − 1j) m s⁻²

At time t = 0, the particle is at the point A and is moving with velocity (−4i + 3j) m s⁻¹

At time t = T seconds, P is moving in the direction of vector (3i − 1j)

(a) Find the value of T.

(4)
```

**Answer:** T = 5

**Mark scheme:**
- M1: v = u + at used
- A1: v = (−4i + 3j) + (2i − 1j)T
- M1: Sets the ratio of components equal: (−4 + 2T)/(3 − 1T) = 3/(−1)
- A1: T = 5

Blind check: 4/4

### EDX_9MA0_2019_JUNE_32_Q04_U02_S2  (mechanics (moments, rigid body in equilibrium), 9 marks)
Original answer: 67 or 66.5 N. Variation: new ramp

```
A ramp, AB, of length 10 m and mass 24 kg, rests in equilibrium with the end A on rough horizontal ground. The ramp rests on a smooth solid cylindrical drum which is partly under the ground. The drum is fixed with its axis at the same horizontal level as A.

The point of contact between the ramp and the drum is C, where AC = 7 m. The ramp is resting in a vertical plane which is perpendicular to the axis of the drum, at an angle θ to the horizontal, where tan θ = 5/12

The ramp is modelled as a uniform rod.

(b) Find the magnitude of the resultant force acting on the ramp at A.

(9)
```

**Answer:** 110 N

**Mark scheme:**
- M1: Takes moments about A (or another point) with N perpendicular to the ramp
- A1: 24g × 5cos θ = 7N, so N = 155.08
- M1: Resolves horizontally
- A1: F = N sin θ = 59.64
- M1: Resolves vertically
- A1: R + N cos θ = 24g, R = 92.05
- M1: Solves their equations for F and R
- M1: √(F² + R²)
- A1: Magnitude = 110 N

Blind check: 9/9 (CHANGED after blind check: needs a new blind solve)

## EDX_9MA0_2020_OCTOBER_01 (69 shadows, 7 sampled)

### EDX_9MA0_2020_OCTOBER_01_Q01_U01_S2  (binomial expansion (rational power), 5 marks)
Original answer: 1 + 4x − 8x² + 32x³; x = 1/32 gives √5/2. Variation: new expansion

```
(a) Find the first four terms, in ascending powers of x, of the binomial expansion of

(1 + 16x)^(1/2)

giving each term in simplest form.

(3)

(b) Explain how you could use x = 1/256 in the expansion to find an approximation for √17

There is no need to carry out the calculation.

(2)
```

**Answer:** (a) 1 + 8x − 32x² + 256x³; (b) with x = 1/256, (1 + 16x)^(1/2) = √(17/16) = √17/4, so √17 ≈ 4 × (1 + 8(1/256) − ...)

**Mark scheme:**
- M1: (a) Correct binomial form for at least the x² or x³ term with n = 1/2
- A1: (a) 1 + 8x + ...
- A1: (a) 1 + 8x − 32x² + 256x³
- M1: (b) Substitutes x = 1/256 into (1 + 16x)^(1/2) to get √(17/16) = √17/4
- A1ft: (b) Multiplies the value of the expansion by 4 to approximate √17

Blind check: 5/5

### EDX_9MA0_2020_OCTOBER_01_Q05_U01_S1  (sequences (arithmetic model), 3 marks)
Original answer: 62.8 km/h. Variation: new car

```
A car has 6 forward gears.

The fastest speed of the car
• in 1st gear is 30 km h⁻¹
• in 6th gear is 128 km h⁻¹

Given that the fastest speed of the car in successive gears is modelled by an arithmetic sequence,

(a) find the fastest speed of the car in 4th gear.

(3)
```

**Answer:** 88.8 km h⁻¹

**Mark scheme:**
- M1: Uses 128 = 30 + 5d ⇒ d = 19.6
- M1: Uses 30 + 3 × d
- A1: 88.8 km h⁻¹

Blind check: 3/3 (CHANGED after blind check: needs a new blind solve)

### EDX_9MA0_2020_OCTOBER_01_Q06_U01_S3  (trigonometry (R-form modelling), 7 marks)
Original answer: √5 sin(x + 1.107); 7.24 °C; 13:14. Variation: new coefficients

```
(a) Express 2sin x + 3cos x in the form R sin(x + α) where R and α are constants, R > 0 and 0 < α < π/2

Give the exact value of R and give the value of α in radians to 3 decimal places.

(3)

The temperature, θ °C, inside a room on a given day is modelled by the equation

θ = 15 + 2sin(πt/12 − 1) + 3cos(πt/12 − 1)   0 ⩽ t < 24

where t is the number of hours after midnight.

Using the equation of the model and your answer to part (a),

(b) deduce the maximum temperature of the room during this day,

(1)

(c) find the time of day when the maximum temperature occurs, giving your answer to the nearest minute.

(3)
```

**Answer:** (a) √13 sin(x + 0.983); (b) 15 + √13 = 18.61 °C; (c) t = 6.07, so 06:04 (6:04 am)

**Mark scheme:**
- B1: R = √13
- M1: tan α = 3/2 ⇒ α = ...
- A1: α = 0.983
- B1ft: (b) (15 + √13) °C or awrt 18.61 °C
- M1: (c) πt/12 − 1 + 0.983 = π/2 ⇒ t = ...
- A1: t = awrt 6.1
- A1: 06:04 or 6:04 am

Blind check: 7/7

### EDX_9MA0_2020_OCTOBER_01_Q07_U01_S2  (inequalities (regions), 5 marks)
Original answer: 3(x + 2)² + 13 < y < 6x + 25. Variation: new curve and line

```
A sketch shows a curve C with equation y = f(x) and a straight line l. The curve C meets l at the points (−3, 5) and (0, 23).

The region R is the finite region bounded by C and l (it lies above C and below l).

Given that
• f(x) is a quadratic function in x
• (−3, 5) is the minimum turning point of y = f(x)

use inequalities to define R.

(5)
```

**Answer:** 2(x + 3)² + 5 < y < 6x + 23 (or with ⩽)

**Mark scheme:**
- M1: Attempts the gradient of l
- A1: y = 6x + 23
- M1: Uses the vertex form y = a(x + 3)² + 5 with (0, 23) to find a
- A1: y = 2(x + 3)² + 5
- B1ft: 2(x + 3)² + 5 < y < 6x + 23 o.e.

Blind check: 5/5 (blind checker: Figure not supplied; region R inferred from text as between curve (below) and line l (above) for -1<=x<=0 (x between the two intersection points).)

### EDX_9MA0_2020_OCTOBER_01_Q09_U01_S3  (differentiation (product rule, exponentials), 3 marks)
Original answer: 8(2 + x − x²)e^(−2x). Variation: new function

```
f(x) = 5(x² − 12)e^(−2x)   x ∈ ℝ

(a) Show that f′(x) = 10(12 + x − x²)e^(−2x)

(3)
```

**Answer:** f′(x) = 10(12 + x − x²)e^(−2x) (shown)

**Mark scheme:**
- M1: Product rule: e^(−cx) × derivative of the bracket + bracket × (−c)e^(−cx)
- A1: f′(x) = 10xe^(−2x) − 10(x² − 12)e^(−2x)
- A1*: Factorises fully to the given answer

Blind check: 3/3

### EDX_9MA0_2020_OCTOBER_01_Q11_U01_S2  (circles (intersection, radians), 4 marks)
Original answer: 0.635 rad. Variation: new circles

```
Circle C₁ has equation x² + y² = 81
Circle C₂ has equation (x − 14)² + y² = 45

The circles meet at points A and B.

(a) Show that angle AOB = 0.802 radians to 3 significant figures, where O is the origin.

(4)
```

**Answer:** x = 58/7, y = ±3.5138; angle AOB = 2 tan⁻¹(3.5138/8.2857) = 0.8022 = 0.802 (shown)

**Mark scheme:**
- M1: Subtracts the equations to find x = 58/7
- A1: y = ±√(81 − x²) = ±3.514
- M1: Uses trigonometry (or the cosine rule) in triangle OAB to find angle AOB
- A1*: 0.8022… = 0.802

Blind check: 4/4

### EDX_9MA0_2020_OCTOBER_01_Q14_U01_S3  (differential equations (forming), 3 marks)
Original answer: dr/dt = −k/r². Variation: new shape/quantity

```
A cube of ice is melting. At time t seconds the cube has edge length x cm and surface area A cm²

The surface area of the cube is modelled as decreasing at a constant rate.

(a) Using this model, show that

dx/dt = −k/x

where k is a positive constant.

(3)
```

**Answer:** dx/dt = −k/x (shown), with k = c/12

**Mark scheme:**
- B1: Rate of change of the quantity = −c (constant rate of decrease)
- M1: A = 6x², dA/dx = 12x, and uses the chain rule
- A1*: dx/dt = −k/x with k = c/12

Blind check: 3/3 (CHANGED after blind check: needs a new blind solve)

## EDX_9MA0_2020_OCTOBER_02 (81 shadows, 8 sampled)

### EDX_9MA0_2020_OCTOBER_02_Q02_U01_S3  (vectors (ratio), 3 marks)
Original answer: q = (1/3)(r + 2p). Variation: new ratio

```
Relative to a fixed origin, points P, Q and R have position vectors p, q and r respectively.

Given that
• P, Q and R lie on a straight line
• Q lies three fifths of the way from P to R

show that

q = (1/5)(3r + 2p)

(3)
```

**Answer:** q = (1/5)(3r + 2p) (shown)

**Mark scheme:**
- M1: PQ = (3/5)PR or q − p = (3/5)(r − p)
- M1: q = p + (3/5)(r − p)
- A1*: q = (1/5)(3r + 2p)

Blind check: 3/3

### EDX_9MA0_2020_OCTOBER_02_Q03_U01_S1  (logarithms (equations), 3 marks)
Original answer: x² − 9x + 8 = 0. Variation: new equation

```
(a) Given that

2 log(5 − x) = log(x + 7)

show that

x² − 11x + 18 = 0

(3)
```

**Answer:** x² − 11x + 18 = 0 (shown)

**Mark scheme:**
- M1: Uses the power law: log(5 − x)² = log(x + 7)
- M1: Removes logs: (5 − x)² = x + 7
- A1*: Expands and rearranges to x² − 11x + 18 = 0

Blind check: 3/3

### EDX_9MA0_2020_OCTOBER_02_Q03_U02_S2  (logarithms (valid solutions), 2 marks)
Original answer: 1, 8; 8 rejected. Variation: new equation

```
Given that 2 log(6 − x) = log(x + 6) leads to

x² − 13x + 30 = 0

(b) (i) Write down the roots of the equation x² − 13x + 30 = 0

(ii) State which of the roots in (b)(i) is not a solution of 2 log(6 − x) = log(x + 6), giving a reason for your answer.

(2)
```

**Answer:** (i) x = 3, 10; (ii) x = 10 is not a solution because 6 − 10 = −4 ⩽ 0 and you cannot take the log of a negative number

**Mark scheme:**
- B1: (i) x = 3, 10
- B1: (ii) x = 10, as log(6 − 10) = log(−4) is not defined

Blind check: 2/2

### EDX_9MA0_2020_OCTOBER_02_Q06_U01_S3  (integration (algebraic division), 7 marks)
Original answer: A=1, B=6, C=−15; 54 − 30 ln 2. Variation: new fraction and limits

```
(a) Given that

(x² + 6x − 5)/(x + 4) ≡ Ax + B + C/(x + 4)   x ≠ −4

find the values of the constants A, B and C

(3)

(b) Hence, using algebraic integration, find the exact value of

∫ from 0 to 4 of (x² + 6x − 5)/(x + 4) dx

giving your answer in the form a + b ln 2 where a and b are integers to be found.

(4)
```

**Answer:** (a) A = 1, B = 2, C = −13; (b) 16 − 13 ln 2

**Mark scheme:**
- M1: Divides or compares coefficients
- A1: Two of A, B, C correct
- A1: A = 1, B = 2, C = −13
- M1: Integrates to the form px² + qx + r ln(x + 4)
- A1ft: x²/2 + 2x − 13 ln(x + 4)
- M1: Applies limits 0 and 4 and combines logs
- A1: 16 − 13 ln 2

Blind check: 7/7

### EDX_9MA0_2020_OCTOBER_02_Q09_U01_S3  (modelling (exponential), 6 marks)
Original answer: θ = 69.6 − 51.6e^(−0.07t); never reaches 78 °C. Variation: new liquid and data

```
A quantity of water was heated until it reached boiling point.

The temperature of the water, θ °C, at time t seconds after heating began, is modelled by the equation

θ = A − Be^(−0.03t)

where A and B are positive constants.

Given that
• the initial temperature of the water was 18 °C
• after 10 seconds the temperature of the water was 30 °C

(a) find a complete equation for the model, giving the values of A and B to 3 significant figures.

(4)

Water has a boiling point of approximately 100 °C

(b) Use this information to evaluate the model.

(2)
```

**Answer:** (a) θ = 64.3 − 46.3e^(−0.03t); (b) the model's maximum temperature is 64.3 °C, which is below 100 °C, so the water would never boil: the model is not suitable

**Mark scheme:**
- M1: t = 0: 18 = A − B
- M1: t = 10: 30 = A − Be^(−0.3)
- dM1: Solves simultaneously
- A1: θ = 64.3 − 46.3e^(−0.03t)
- M1: (b) Uses the limiting value A = 64.3 and compares with 100
- A1: (b) Not suitable: it never reaches 100 °C

Blind check: 6/6 (blind checker: Evaluate part is open-ended.)

### EDX_9MA0_2020_OCTOBER_02_Q12_U03_S2  (parametric modelling, 5 marks)
Original answer: 2.40 m. Variation: new curve

```
The curve shown has parametric equations

x = 9 sin t   y = 2 sin 2t   0 ⩽ t ⩽ π/2

The region R is bounded by the curve and the x-axis.

Part of the curve is used to model the profile of a small dam. Using the model and given that
• x and y are in metres
• the vertical wall of the dam is 1.5 metres high
• there is a horizontal walkway of width MN along the top of the dam, at height 1.5 m, between the two points of the curve at that height

(b) calculate the width of the walkway.

(5)
```

**Answer:** 4.50 m

**Mark scheme:**
- M1: 2 sin 2t = 1.5 ⇒ sin 2t = 0.75
- A1: t = 0.4240…, 1.1468…
- M1: Substitutes both t values into x
- M1: Finds the difference of the x values
- A1: Width = 4.50 m

Blind check: 5/5

### EDX_9MA0_2020_OCTOBER_02_Q13_U02_S3  (differentiation (quotient rule, proof), 3 marks)
Original answer: g′ = 1/(x(ln x − 2)²) > 0. Variation: new function

```
The function g is defined by

g(x) = (5 ln x − 22)/(ln x − 4)   x > 0, x ≠ e⁴

(b) Prove that g′(x) > 0 for all values of x in the domain of g.

(3)
```

**Answer:** g′(x) = 2/(x(ln x − 4)²) > 0 since x > 0 and the square is positive

**Mark scheme:**
- M1: Quotient rule
- A1: g′(x) = [(5/x)(ln x − 4) − (5 ln x − 22)(1/x)]/(ln x − 4)² = 2/(x(ln x − 4)²)
- A1: States x > 0 and (ln x − 4)² > 0 so g′(x) > 0

Blind check: 3/3

### EDX_9MA0_2020_OCTOBER_02_Q14_U01_S1  (coordinate geometry (circle and line), 3 marks)
Original answer: 5x² + (2r − 48)x + (r² − 24r + 144) = 0. Variation: new line

```
A circle C with radius r
• lies only in the 1st quadrant
• touches the x-axis and touches the y-axis

The line l has equation 3x + y = 15

(a) Show that the x coordinates of the points of intersection of l with C satisfy

10x² + (4r − 90)x + (r² − 30r + 225) = 0

(3)
```

**Answer:** 10x² + (4r − 90)x + (r² − 30r + 225) = 0 (shown)

**Mark scheme:**
- B1: Circle (x − r)² + (y − r)² = r²
- M1: Substitutes y = 15 − 3x
- A1*: 10x² + (4r − 90)x + (r² − 30r + 225) = 0

Blind check: 3/3
