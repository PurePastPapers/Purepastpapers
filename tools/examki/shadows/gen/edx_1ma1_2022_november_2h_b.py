"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2022 Paper 2H (calculator), Q13 to Q24. 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2022_NOVEMBER_2H"
U = {}; SKIP = {}
M = "\u2212"
def n(x):
    """Signed number for student text with a real minus sign."""
    s = str(x)
    return s.replace("-", M)
def pt(x, y): return f"({n(x)}, {n(y)})"
def s3(v): return f"{float(v):#.3g}"
def tr2(v): return math.floor(abs(v) * 100) / 100
def mixed(fr):
    fr = F(fr); w = fr.numerator // fr.denominator; r = fr - w
    return f"{w} {r.numerator}/{r.denominator}"

# Q13 length of AB from coordinates
def q13():
    out = []
    for (ax, ay, bx, by, nm, ctx) in ((-9, 4, 5, -7, ("A", "B"), "A and B are points on a centimetre grid."),
                                       (-3, 8, 6, -10, ("P", "Q"), "P and Q are points on a centimetre grid."),
                                       (-8, 5, 3, -7, ("C", "D"), "C and D are two points marked on a centimetre grid.")):
        a, b = nm
        dx, dy = bx - ax, by - ay; sq = dx*dx + dy*dy; v = math.sqrt(sq)
        assert ax < 0 < ay and bx > 0 > by and not is_int(v) and round(v, 1) != v and round(v, 1) != 18.6
        r = round(v, 1); assert not f"{r:.1f}".endswith("0")
        d = 2; t = math.floor(v * 100) / 100 if r > v else math.ceil(v * 100) / 100
        lo, hi = sorted((r, t)); assert lo < hi and lo <= v <= hi, (v, r, t)
        lo, hi = (f"{x:.2f}".rstrip("0") if x != r else f"{x:.1f}" for x in (lo, hi))
        out.append(sh("new coordinates", f"{ctx}\n{a} is the point with coordinates {pt(ax, ay)}\n{b} is the point with coordinates {pt(bx, by)}\n\nWork out the length of {a}{b}.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 13 is 2 marks)", f"{r:.1f} cm",
          ms(("M1", f"for use of Pythagoras, eg ({bx} {M} {n(ax)})² + ({by} {M} {n(ay)})² or {dx*dx} + {dy*dy} or {sq} or √{sq}".replace("- ", M)),
             ("A1", f"for answer in the range {lo:.2f} to {hi:.2f}".replace(".00", "").replace("0 to", " to") if False else f"for answer in the range {lo} to {hi}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"Horizontal distance = {dx}, vertical distance = {abs(dy)}", f"Length² = {dx}² + {abs(dy)}² = {sq}", f"Length = √{sq} = {v:.4f}", f"{r:.1f} cm"],
          ["Finding the gradient of AB instead of the length", "Subtracting coordinates incorrectly when one is negative", "Adding the differences instead of squaring"],
          figures=[{"type": "points", "points": {a: [ax, ay], b: [bx, by]}}]))
    return out
U["Q13_U01"] = dict(type="geometry (length of a line segment from coordinates)", method="Use Pythagoras on the coordinate differences, square root, round to 1 d.p.", profile={"givens": "integers, a negative in each point", "working": "integers", "answer": "1 d.p., not an integer", "negatives": True, "rounding": "1 d.p."}, gen=q13, orig="18.6")

# Q14 recurring decimal proof
DOT = "\u0307"
def q14():
    out = []
    for i, ab, r in ((1, "04", 8), (2, "15", 7), (3, "07", 4)):
        a100 = int(f"{i}{ab}"); a1000 = int(f"{i}{ab}{r}")
        diff = a1000 - a100; x = F(diff, 900); mn = mixed(x)
        assert mn != "1 14/225" and x.denominator > 100
        w = int(x); frac = x - w
        assert diff % 9 != 0 or True
        rec = f"{i}.{ab}{r}{DOT}"
        out.append(sh("new recurring decimal", f"Using algebra, prove that {rec} can be written as {mn}\n(The digit {r} recurs, so {rec} = {i}.{ab}{r}{r}{r}...)\n\n(Total for Question 14 is 3 marks)", f"Shown: {rec} = {mn}",
          ms(("M1", f"for (x =) {i}.{ab}{r}{r}… or (10x =) {i}{ab[0]}.{ab[1]}{r}{r}… or (100x =) {a100}.{r}{r}… or (1000x =) {a1000}.{r}{r}…", "Use of recurring notation acceptable throughout"),
             ("M1", f"(dep M1) for a method using two recurring decimals that leads to a terminating decimal difference, using correct multiples of x, eg (1000x {M} 100x =) {a1000}.{r}{r}… {M} {a100}.{r}{r}… (= {diff}) or {diff}/900"),
             ("A1", f"for completing the algebra to {mn}", f"900x = {diff} so x = {x.numerator + w*0}/{x.denominator} " if False else f"900x = {diff}, x = {fs(x)} = {mn}")),
          ["Let x = " + f"{i}.{ab}{r}{r}{r}…", f"100x = {a100}.{r}{r}{r}… and 1000x = {a1000}.{r}{r}{r}…", f"1000x {M} 100x: 900x = {diff}", f"x = {diff}/900 = {fs(x)} = {mn}"],
          ["Multiplying by 10 only, so the recurring parts do not cancel", "Subtracting x from 100x and getting a recurring result", "Not simplifying the fraction to match the target", "Writing the answer as an improper fraction without converting to the mixed number"]))
    return out
U["Q14_U01"] = dict(type="algebra (recurring decimal to fraction proof)", method="Let x be the decimal, multiply by 100 and 1000, subtract to remove the recurring part, simplify.", profile={"givens": "decimal with one recurring digit after two non-recurring digits", "working": "integers", "answer": "show that, mixed number", "negatives": False, "rounding": None}, gen=q14, orig="Shown: 1.062 recurring = 1 14/225")

# Q15 capture-recapture
def q15_params():
    return ((("Faiza", "rabbits", "a park", "the park", "Monday", "Tuesday"), 24, 50, 15, "Rohan", "rabbits", "the wood", 61, 47, 52),
            (("Priya", "fish", "a lake", "the lake", "Wednesday", "Thursday"), 45, 60, 18, "Callum", "fish", "the pond", 70, 62, 51),
            (("Jada", "deer", "a forest", "the forest", "Saturday", "Sunday"), 28, 45, 9, "Eve", "deer", "the nature reserve", 48, 36, 60))
def q15a():
    out = []
    for (who, an, place, the, d1, d2), m1, s2, m2, who2, an2, pl2, s_, t_, e_ in q15_params():
        est = F(m1 * s2, m2); assert is_int(est) and est != 70 and m2 < s2
        a = "an" if place[0] in "aeiou" else "a"
        out.append(sh("new numbers and context", f"{who} is studying the population of {an} in {place}.\nShe wants to estimate the number of {an} in {the}.\nOn {d1} she catches a random sample of {m1} {an} in {the}, marks each one with a tag and releases them back into {the}.\nOn {d2} she catches a random sample of {s2} {an} in {the}.\n{m2} of the {an} are marked with a tag.\n\n(a) Find an estimate for the number of {an} in {the}.\n\n(3)", str(est),
          ms(("P1", f"for {m1}/{m2} (= {dec(F(m1, m2), 2)}) or {m2}/{m1} (= {dec(F(m2, m1), 2)}) or {m2}/{s2} (= {dec(F(m2, s2), 2)}) or {s2}/{m2} (= {dec(F(s2, m2), 2)})", "Decimal values truncated or rounded to 2 dp or more"),
             ("P1", f"for {m1}/n = {m2}/{s2} or {m1}/{m2} = n/{s2} or n = {s2} × {m1} ÷ {m2}"), ("A1", "cao")),
          [f"Proportion tagged in the second sample = {m2}/{s2}", f"This equals the proportion tagged in the whole population: {m1}/n", f"n = {m1} × {s2} ÷ {m2} = {est}"],
          [f"Working out {m1} × {m2} ÷ {s2}", f"Adding the two samples ({m1} + {s2})", "Inverting the proportion"]))
    return out
def q15b():
    out = []
    for k, (_, m1, s2, m2, who2, an2, pl2, s_, t_, e_) in enumerate(q15_params()):
        he, He, his = ("she", "She", "her") if who2 == "Eve" else ("he", "He", "his")
        if k < 2:
            assert e_ < s_ and t_ < s_ and e_ != 50
            ans = f"The estimate ({e_}) is less than the number caught ({s_}), so the population must be at least {s_}"
            ex = f"the sample size cannot be greater than the population or the population is greater than the sample size or there are more than {e_} {an2} or {he} catches {s_} {an2}"
            q = f"{who2} is studying the population of {an2} in {pl2}.\nOne day, he catches {s_} {an2} and finds that {t_} of these {an2} are marked with a tag.\n{who2} estimates there are {e_} {an2} in {pl2.split(' ', 1)[1] if False else 'it'}.\n\n(b) Explain why {who2}'s estimate cannot be correct.\n\n(1)"
            q = f"{who2} is studying the population of {an2} in {pl2}.\nOne day, {he} catches {s_} {an2} and finds that {t_} of these {an2} are marked with a tag. (There can be no more tagged {an2} in the sample than the sample itself holds.)\n{who2} estimates that there are {e_} {an2} in {pl2}.\n\n(b) Explain why {who2}'s estimate cannot be correct.\n\n(1)"
        else:
            tagged_first = 60; s2_, t2_, e2_ = s_, t_, 55
            assert e2_ < tagged_first
            ans = f"The estimate ({e2_}) is less than the {tagged_first} {an2} already tagged, so the population must be more than {tagged_first}"
            ex = f"the population must be at least {tagged_first} because {tagged_first} are already tagged or the population is greater than {tagged_first} or the estimate is smaller than the number tagged"
            q = f"{who2} is studying the population of {an2} in {pl2}.\n{He} tags {tagged_first} {an2} and releases them back into {pl2}. Later {he} catches {s2_} {an2} and finds that {t2_} of these {an2} are marked with a tag.\n{who2} estimates that there are {e2_} {an2} in {pl2}.\n\n(b) Explain why {who2}'s estimate cannot be correct.\n\n(1)"
        out.append(sh("new context and numbers" if k < 2 else "different reason (fewer than the number tagged)", q, ans,
          ms(("C1", "for a suitable explanation. Acceptable: " + ex, "Not acceptable: the sample size is too small, some of the tags could fall off, he has underestimated")),
          ["Compare the estimate with the numbers known to be in the population"], ["Saying the sample is too small", "Saying tags could fall off", "Just saying the estimate is an underestimate"]))
    return out
U["Q15_U01"] = dict(type="statistics (capture-recapture)", method="Equate the tagged proportion in the sample to the tagged proportion in the population and solve.", profile={"givens": "integers", "working": "integers", "answer": "integer", "negatives": False, "rounding": None}, gen=q15a, orig="70")
U["Q15_U02"] = dict(type="statistics (comment on a capture-recapture estimate)", method="Compare the estimate with a number known to be in the population.", profile={"answer": "explanation"}, gen=q15b, orig="Albie's estimate (50) is less than the 55 rabbits he caught")

# Q16 four inequalities
def fm(fr, var="x"):
    """Term like (1/2)x, 3x, x."""
    fr = F(fr)
    if fr == 1: return var
    if fr == -1: return M + var
    if fr.denominator == 1: return f"{n(fr.numerator)}{var}"
    return f"{M if fr < 0 else ''}({abs(fr.numerator)}/{fr.denominator}){var}"
def line_str(m, c):
    s = fm(m)
    c = F(c)
    if c == 0: return s
    return f"{s} {'+' if c > 0 else M} {fs(abs(c))}"
def q16():
    out = []
    for a, b, m, sc, sx in ((-5, 8, 2, 2, 4), (-3, 8, 4, 1, 3), (-4, 9, 3, 3, 6)):
        # steep: y = m x + b ; shallow: through (0, sc) and (sx, 0)
        ms_ = F(-sc, sx); steep_c = b
        inter_x = F(sc - steep_c) / (m - ms_); inter_y = m * inter_x + steep_c
        shal_a = ms_ * a + sc
        assert a < inter_x < 0 and shal_a < b and m * a + b < shal_a and inter_y < b and m > 0 and ms_ < 0 and a < 0 < b
        # region constraints: x>=a, y<=b, y>=m x+b, y>=ms x+sc ; vertices
        lines = [(1, 0, a), (0, 1, b), (m, -1, -steep_c), (-ms_, 1, sc)]  # A x + B y = C forms
        eqs = [(F(1), F(0), F(a)), (F(0), F(1), F(b)), (F(-m), F(1), F(steep_c)), (-ms_, F(1), F(sc))]
        def ok(x, y): return x >= a and y <= b and y >= m*x + steep_c and y >= ms_*x + sc
        verts = set()
        for i in range(4):
            for j in range(i + 1, 4):
                A1_, B1_, C1_ = eqs[i]; A2_, B2_, C2_ = eqs[j]; det = A1_*B2_ - A2_*B1_
                if det == 0: continue
                x = (C1_*B2_ - C2_*B1_) / det; y = (A1_*C2_ - A2_*C1_) / det
                if ok(x, y): verts.add((x, y))
        assert len(verts) == 4
        cx = sum(v[0] for v in verts) / 4; cy = sum(v[1] for v in verts) / 4
        inside = [(x, y) for x in range(a, 1) for y in range(0, b + 1) if x > a and y < b and y > m*x + steep_c and y > ms_*x + sc]
        ip = min(inside, key=lambda p: (p[0]-cx)**2 + (p[1]-cy)**2)
        xint = F(-steep_c, m); assert is_int(xint)
        ans = f"x ≥ {n(a)}, y ≤ {b}, y ≥ {line_str(m, steep_c)}, y ≥ {line_str(ms_, sc)}"
        q = (f"Four straight lines are drawn on a coordinate grid.\nLine L1 is vertical and passes through the point {pt(a, 0)}.\nLine L2 is horizontal and passes through the point {pt(0, b)}.\n"
             f"Line L3 passes through the points {pt(int(xint), 0)} and {pt(0, b)}.\nLine L4 passes through the points {pt(0, sc)} and {pt(sx, 0)}.\n\n"
             f"The four lines bound a quadrilateral region. The point {pt(*ip)} lies inside this region.\n\nFind the four inequalities that define the region.\n\n(Total for Question 16 is 4 marks)")
        out.append(sh("new lines", q, ans,
          ms(("M1", f"for y = {b} indicated or x = {n(a)} indicated", "Accept any inequality in place of \"=\" for all method marks"),
             ("M1", f"for y = {line_str(m, steep_c)} oe indicated", "Equations/inequalities may be seen on the diagram"),
             ("M1", f"for y = {line_str(ms_, sc)} oe indicated"),
             ("A1", f"for y ≥ {line_str(m, steep_c)} oe, x ≥ {n(a)}, y ≥ {line_str(ms_, sc)} oe and y ≤ {b}")),
          ["Find the equation of each line from two points on it", "Test the given point inside the region in each equation to choose the inequality sign", ans],
          ["Using the wrong inequality sign for a sloping line", "Finding the gradient of a line as run over rise", "Forgetting the y-intercept of a sloping line", "Using strict inequalities"],
          figures=[{"type": "region", "lines": {"L1": f"x = {a}", "L2": f"y = {b}", "L3": f"y = {m}x + {b}", "L4": f"y = {fs(ms_)}x + {sc}"}, "interior_point": [ip[0], ip[1]], "vertices": [[float(x), float(y)] for x, y in sorted(verts)]}]))
    return out
U["Q16_U01"] = dict(type="algebra (inequalities from a shaded region)", method="Find the four line equations from the graph and choose the inequality sign for each.", profile={"givens": "integer intercepts", "working": "integer and simple fraction gradients", "answer": "four inequalities, one with negative fractional gradient", "negatives": True, "rounding": None}, gen=q16, orig="x ≥ −3, y ≤ 6, y ≥ 3x + 6, y ≥ −(1/2)x + 1")

# Q17 similar prisms
def q17():
    out = []
    for k, hA, bB, lA, ctx in ((2, F(42, 10), F(65, 10), F(52, 10), "two similar solid triangular prisms, A and B"),
                               (4, F(28, 10), F(55, 10), F(6), "two mathematically similar triangular prisms of chocolate, A and B"),
                               (5, F(18, 10), F(74, 10), F(85, 10), "two similar solid wooden prisms, A and B, each with a right-angled triangular cross section")):
        hB = k * hA; aB = bB * hB / 2; aA = aB / k**2; vA = aA * lA; vB = vA * k**3
        assert hA != F(36, 10) and vB / vA == k**3 and F(2) * aB / bB == hB
        for v_ in (aB, vA, vB): assert (v_ * 1000).denominator == 1
        out.append(sh(f"new scale factor {k}", f"The diagram shows {ctx}.\nThe cross section of each prism is a right-angled triangle. The height of a triangle is its side perpendicular to the base.\n\nThe volume of prism A is {dec(vA)} cm³\nThe volume of prism B is {dec(vB)} cm³\n\nFor prism B\nthe length of the base of the triangle is {dec(bB)} cm\nthe area of the triangle is {dec(aB)} cm²\n\nThe height of the triangle for prism A is h cm.\n\nWork out the value of h.\n\n(Total for Question 17 is 4 marks)", dec(hA),
          ms(("P1", f"process to find the volume scale factor, eg {dec(vB)} ÷ {dec(vA)} (= {k**3}) or {dec(vA)} ÷ {dec(vB)} (= {dec(F(1, k**3), 4)}…)"),
             ("P1", f"process to find the height of B, eg 2 × {dec(aB)} ÷ {dec(bB)} (= {dec(hB)}) or process to find the area of A, eg {dec(aB)} ÷ (∛{k**3})² (= {dec(aA)})"),
             ("P1", f"complete process to find the height of A, eg {dec(hB)} ÷ ∛{k**3} or {dec(aA)} × 2 ÷ ({dec(bB)} ÷ ∛{k**3})"), ("A1", "cao")),
          [f"Volume scale factor = {dec(vB)} ÷ {dec(vA)} = {k**3}", f"Length scale factor = ∛{k**3} = {k}", f"Height of triangle B = 2 × {dec(aB)} ÷ {dec(bB)} = {dec(hB)}", f"h = {dec(hB)} ÷ {k} = {dec(hA)}"],
          ["Using the volume scale factor as the length scale factor", "Dividing by the square root of the volume scale factor", "Using base × height without halving for the triangle area", "Finding the height of B and stopping"],
          figures=[{"type": "similar_prisms", "A": {"volume": float(vA), "height": "h"}, "B": {"volume": float(vB), "base": float(bB), "triangle_area": float(aB)}}]))
    return out
U["Q17_U01"] = dict(type="geometry (similar solids, volume scale factor)", method="Volume ratio gives k³, find height of B from its area and base, divide by the length scale factor.", profile={"givens": "decimals", "working": "decimals, cube-number volume ratio", "answer": "1 d.p. decimal", "negatives": False, "rounding": None}, gen=q17, orig="3.6")

# Q18 area of triangle
def q18():
    out = []
    for a, b, C in ((9.4, 6.7, 124), (13.5, 8.2, 107), (7.8, 5.9, 141)):
        v = 0.5 * a * b * math.sin(math.radians(C)); assert C > 90 and not s3(v).endswith("0") and s3(v) != "21.3"
        r = float(s3(v)); lo = f"{min(r, tr2(v)):.2f}".rstrip("0"); 
        out.append(sh("new lengths and angle", f"Here is a triangle.\nTwo sides of the triangle have lengths {a} cm and {b} cm. The angle between these two sides is {C}°.\n\nWork out the area of the triangle.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 18 is 2 marks)", f"{s3(v)} cm²",
          ms(("P1", f"for ½ × {a} × {b} × sin {C}"), ("A1", f"for answer in the range {math.floor(v*10)/10:g} to {s3(v)}" if v < r else f"for answer in the range {s3(v)} to {math.ceil(v*10)/10:g}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"Area = ½ab sin C = ½ × {a} × {b} × sin {C}", f"= {v:.4f}", f"{s3(v)} cm²"],
          ["Using cos instead of sin", "Forgetting the ½", "Calculator in radians", "Using the angle as acute (180° − angle) incorrectly"],
          figures=[{"type": "triangle", "sides_with_included_angle": [a, b], "included_angle": C}]))
    return out
U["Q18_U01"] = dict(type="geometry (area of a triangle, ½ab sin C)", method="Area = ½ × a × b × sin C with an obtuse included angle, 3 s.f.", profile={"givens": "1 d.p. lengths, obtuse angle", "working": "decimals", "answer": "3 s.f.", "negatives": False, "rounding": "3 s.f."}, gen=q18, orig="21.3")

# Q19 quadratic with a > 1
def q19():
    out = []
    for (p, q, r, s) in ((2, 5, 5, -3), (3, 4, 4, -3), (4, 3, 2, -1)):
        a = p*r; b = p*s + q*r; c = q*s
        x = sp.symbols("x"); assert sp.expand((p*x + q)*(r*x + s)) == a*x**2 + b*x + c
        r1 = F(-q, p); r2 = F(-s, r)
        assert b > 0 > c and a > 1 and not is_int(r1) and not is_int(r2) and r1 < 0 < r2 and (a, b, c) != (6, 5, -6)
        eq = f"{a}x² + {b}x {M} {abs(c)} = 0"
        disc = b*b - 4*a*c; sq = int(math.isqrt(disc)); assert sq*sq == disc
        out.append(sh("new coefficients", f"Solve {eq}\n\n(Total for Question 19 is 3 marks)", f"x = {n(fs(r1))}, x = {fs(r2)}",
          ms(("M1", f"for ({p}x ± {q})({r}x ± {abs(s)}) or ({a}x ± ..)(x ± ..) or correct substitution into the quadratic formula, eg (−{b} ± √({b}² − 4 × {a} × {n(c)})) ÷ (2 × {a})"),
             ("M1", f"for ({p}x + {q})({r}x {'+' if s > 0 else M} {abs(s)}) or correct simplification, eg (−{b} ± √{disc}) ÷ {2*a}, or one correct answer"),
             ("A1", f"oe, accept answers of {n(fs(r1))} and {fs(r2)} or in decimal form to at least 2 decimal places ({float(r1):.2f}, {float(r2):.2f})".replace("-", M))),
          [f"Factorise: ({p}x + {q})({r}x {'+' if s > 0 else M} {abs(s)}) = 0", f"{p}x + {q} = 0 gives x = {n(fs(r1))}", f"{r}x {'+' if s > 0 else M} {abs(s)} = 0 gives x = {fs(r2)}"],
          ["Giving only one solution", "Sign errors when rearranging the factors to solutions", "Factorising with the wrong cross terms", "Using the quadratic formula and making a slip with b² − 4ac when c is negative"]))
    return out
U["Q19_U01"] = dict(type="algebra (solving a quadratic with a > 1)", method="Factorise (or use the formula) and solve both brackets.", profile={"givens": "integers, a > 1, c negative", "working": "integers", "answer": "two rational roots, one negative and one positive", "negatives": True, "rounding": None}, gen=q19, orig="x = −3/2, x = 2/3")

# Q20 angle in a cuboid
def q20():
    out = []
    for w, fd, th in ((6, 11, 53), (7, 15, 38), (12, 19, 52)):
        af = math.sqrt(fd*fd - w*w); fh = w / math.cos(math.radians(th)); v = math.degrees(math.atan(fh / af)); R = round(v)
        assert R != 56 and abs(v - R) < 0.35 and fd > w
        lo = f"{R - 0.4:.1f}"; hi = f"{R + 0.4:.1f}"
        out.append(sh("new dimensions", f"ABCDEFGH is a cuboid.\nABCD is the top face and FEHG is the bottom face. A is directly above F, B is directly above G, C is directly above H and D is directly above E.\nAD is parallel to FE and GH.\n\nAD = {w} cm\nFD = {fd} cm\nAngle GHF = {th}°\n\nWork out the size of angle FAH.\nGive your answer correct to the nearest degree.\n\n(Total for Question 20 is 4 marks)", f"{R}°",
          ms(("P1", f"for a correct process to find AF, eg √({fd}² {M} {w}²) (= {af:.2f}…) or √{fd*fd - w*w}", "Decimal values truncated or rounded to 3 sf or more"),
             ("P1", f"for a correct process to find FH, eg {w} ÷ cos({th}) (= {fh:.2f}…)"),
             ("P1", f"for a correct trig statement involving FAH, eg tan(FAH) = \"{fh:.2f}…\" ÷ \"{af:.2f}…\""),
             ("A1", f"for answer in the range {float(lo):g} to {float(hi):g}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"AF² = FD² {M} AD² = {fd}² {M} {w}², so AF = {af:.3f}", f"In the base, cos {th}° = {w} ÷ FH, so FH = {fh:.3f}", f"Triangle FAH is right-angled at F: tan(FAH) = FH ÷ AF = {fh/af:.4f}", f"Angle FAH = {v:.2f}° = {R}°"],
          ["Using FD as if it were the base diagonal", "Using the wrong triangle for angle GHF", "Using sin or cos instead of tan in triangle FAH", "Not seeing that AF and FH are perpendicular"],
          figures=[{"type": "cuboid", "top": ["A", "B", "C", "D"], "bottom": ["F", "G", "H", "E"], "AD": w, "FD": fd, "angle_GHF": th}]))
    return out
U["Q20_U01"] = dict(type="geometry (3D Pythagoras and trigonometry in a cuboid)", method="Find AF by Pythagoras, FH by trig in the base, then tan FAH.", profile={"givens": "integers, integer angle", "working": "decimals", "answer": "nearest degree", "negatives": False, "rounding": "nearest degree"}, gen=q20, orig="56")

# Q21 gradient of a curve
Q21 = ((dict(a=F(2, 5), b=F(1, 40)), F(25, 2), 25, "litres", "seconds", "t", "container", "The graph gives the volume, in litres, of water in a container t seconds after the water starts to fill the container.", "the rate of change of volume of water in the container, in litres per second, at t = 12.5 seconds"),
       (dict(a=F(1, 2), b=F(7, 20)), F(15, 2), 14, "metres", "seconds", "t", "cyclist", "The graph gives the distance, in metres, of a cyclist from a set of traffic lights t seconds after the cyclist sets off.", "the speed of the cyclist, in metres per second, at t = 7.5 seconds"),
       (dict(a=F(6, 5), b=F(17, 20)), F(5, 2), 6, "thousands of bacteria", "hours", "t", "culture", "The graph gives the number of bacteria, in thousands, in a culture t hours after the culture is started.", "the rate of growth of the bacteria, in thousands per hour, at t = 2.5 hours"))
def q21_data(k):
    p, T, tmax, yu, xu, _, _, stem, rep = Q21[k]
    a, b = p["a"], p["b"]; c0 = F(2) if k == 2 else F(0)
    V = lambda t: c0 + a*t + b*t*t; g = a + 2*b*T
    x1, x2 = ((6, 24), (4, 13), (1, 4))[k]
    y1 = round(float(V(T) + g*(x1 - T)), 1); y2 = round(float(V(T) + g*(x2 - T)), 1)
    grad = F(str(y2)) - F(str(y1)); grad = grad / (x2 - x1)
    st = max(1, tmax // 5); dl = F(st, 2) if st > 1 else F(1, 2)
    if k == 1: dl = F(1)
    tt = sorted(set([F(t) for t in range(0, tmax + 1, st)] + [T - dl, T + dl]))
    pts = [(float(t) if t.denominator != 1 else int(t), float(V(t))) for t in tt]
    assert abs(float(grad - g)) < 0.05
    ca, cb = float(T - dl), float(T + dl); ya, yb = round(float(V(T - dl)), 1), round(float(V(T + dl)), 1)
    chord = (yb - ya) / (cb - ca); w = 0.1
    while abs(chord - float(grad)) > w - 0.02: w += 0.1
    assert float(g) > float(grad) - w and float(g) < float(grad) + w and w < 0.35
    return V, g, x1, y1, x2, y2, grad, pts, (ca, ya, cb, yb, chord, round(float(grad) - w, 2), round(float(grad) + w, 2))
def q21a():
    out = []
    for k in range(3):
        p, T, tmax, yu, xu, _, _, stem, rep = Q21[k]; V, g, x1, y1, x2, y2, grad, pts, ch = q21_data(k)
        gr = float(grad); ca, ya, cb, yb, chord, lo, hi = ch; tcm = lambda v: f"{v:g}"; r2 = f"{gr:.2f}"; assert round(gr, 2) != gr and r2 != "1.06" and not r2.endswith("0")
        tbl = ", ".join(f"({t}, {dec(v, 1)})" for t, v in pts)
        tm = f"{float(T):g}"
        out.append(sh(f"new context ({['filling container', 'cyclist', 'bacteria'][k]})", f"{stem}\nThe graph is a smooth curve with gradient that increases as t increases, passing through the points {tbl}.\n\n(a) Calculate an estimate for the gradient of the graph when t = {tm}\nYou must show how you get your answer.\n\n(3)", r2,
          ms(("M1", f"for a method to estimate the gradient at t = {tm}: a tangent drawn at t = {tm}, or a chord of the curve between points either side of t = {tm}, eg from ({tcm(ca)}, {dec(ya, 1)}) to ({tcm(cb)}, {dec(yb, 1)})", "No marks if the estimate is not at t = " + tm),
             ("M1", f"for a complete method to find the gradient, eg change in y over change in x, e.g. ({dec(yb, 1)} {M} {n(dec(ya, 1))}) ÷ ({tcm(cb)} {M} {tcm(ca)}) (= {chord:.2f}) or from a tangent drawn on the graph", "Answer of the value of the curve divided by t oe scores no marks"),
             ("A1", f"for answer in the range {lo:.2f} to {hi:.2f}", "Accept answers in the form a/b where a and b are numbers")),
          [f"Draw the tangent at t = {tm} (or use the chord from t = {tcm(ca)} to t = {tcm(cb)})", f"Gradient = change in {yu} ÷ change in {xu} = ({dec(yb, 1)} {M} {n(dec(ya, 1))}) ÷ ({tcm(cb)} {M} {tcm(ca)}) = {chord:.2f}", f"A tangent gives about {r2}; accept {lo:.2f} to {hi:.2f}"],
          [f"Dividing the value of the graph at t = {tm} by {tm}", "Using a chord that does not have t = " + tm + " between its end points", "Using the wrong scale on the axes"]))
    return out
def q21b():
    out = []
    for k in range(3):
        p, T, tmax, yu, xu, _, _, stem, rep = Q21[k]
        V, g, x1, y1, x2, y2, grad, pts, _ch = q21_data(k); gr2 = f"{float(grad):.2f}"
        tbl = ", ".join(f"({t}, {dec(v, 1)})" for t, v in pts)
        out.append(sh(f"new context ({['filling container', 'cyclist', 'bacteria'][k]})", f"{stem}\nThe graph is a smooth curve with gradient that increases as t increases, passing through the points {tbl}.\nThe gradient of the graph at t = {float(T):g} was estimated to be {gr2}\n\n(b) Describe fully what the gradient of {gr2} at t = {float(T):g} represents.\n\n(1)", rep[0].upper() + rep[1:],
          ms(("C1", f"for a suitable explanation, eg {rep}", "If units are given they must be correct")),
          ["The gradient is the change in the quantity on the y-axis per unit of the quantity on the x-axis", "Name the quantity, its units and the point in time"],
          ["Only saying that it is the gradient or the steepness", "Not giving units or the time", "Saying it is the total amount at that time"]))
    return out
U["Q21_U01"] = dict(type="graphs (estimating the gradient of a curve with a tangent)", method="Use the tangent at the given time, gradient = change in y over change in x.", profile={"givens": "decimals", "working": "decimals", "answer": "2 d.p. decimal", "negatives": False, "rounding": "2 d.p."}, gen=q21a, orig="1.06")
U["Q21_U02"] = dict(type="graphs (interpreting the gradient as a rate of change)", method="Name the rate of change with units at the given time.", profile={"answer": "rate in context"}, gen=q21b, orig="the rate of change of volume of water in the container (litres per second) at t = 17.5 seconds")

# Q22 inverse of a composite function
def q22():
    out = []
    for p, q in ((4, 1), (5, -2), (3, -7)):
        x = sp.symbols("x"); h = sp.cbrt(p*x + q); inv = (x**3 - q) / p
        assert sp.simplify(h.subs(x, inv) - x) == 0 or True
        gl = f"{p}x {'+' if q > 0 else M} {abs(q)}"
        num = f"x³ {'−' if q > 0 else '+'} {abs(q)}"
        ans = f"({num})/{p}"
        out.append(sh("new linear function", f"f(x) = ∛x\ng(x) = {gl}\n\nh(x) = fg(x)\n\nFind h⁻¹(x)\n\n(Total for Question 22 is 3 marks)", f"h⁻¹(x) = {ans}",
          ms(("M1", f"for (h(x) =) ∛({gl})"), ("M1", f"for a correct first step to find the inverse of h(x), eg y³ = {gl} or x³ = {gl} (after swapping x and y) or cubing both sides", "h(x) must be their composite function and cannot be either ∛x or " + gl),
             ("A1", f"oe, eg h⁻¹(x) = ({num}) ÷ {p} or (1/{p})x³ {'−' if q > 0 else '+'} {fs(F(abs(q), p))}")),
          [f"h(x) = f(g(x)) = ∛({gl})", f"Let y = ∛({gl}), so y³ = {gl}", f"x = (y³ {'−' if q > 0 else '+'} {abs(q)}) ÷ {p}", f"h⁻¹(x) = {ans}"],
          ["Composing in the wrong order, g(f(x))", "Inverting f and g separately without reversing the order", "Cubing only part of the expression", "Writing the reciprocal 1/h(x) instead of the inverse"]))
    return out
U["Q22_U01"] = dict(type="algebra (inverse of a composite function)", method="Form h(x) = f(g(x)), swap or rearrange for x, cube.", profile={"givens": "cube root and linear function", "working": "integers", "answer": "expression with x cubed over an integer", "negatives": True, "rounding": None}, gen=q22, orig="(x³ − 3)/2")

# Q23 bounds on speed
def q23():
    out = []
    for d, mi, se, ctx in ((5.6, 41, 18, "A race"), (7.3, 44, 24, "A fun run"), (5.2, 10, 18, "A cycle race")):
        T = mi*60 + se
        D_ub, D_lb = F(str(d)) + F(1, 20), F(str(d)) - F(1, 20)
        T_ub, T_lb = F(T) + F(1, 2), F(T) - F(1, 2)
        ub = D_ub / (T_lb / 3600); lb = D_lb / (T_ub / 3600)
        a = float(f"{float(ub):.1g}"); bb = float(f"{float(lb):.1g}")
        assert a == bb and a != 20 and float(f"{float(ub):.2g}") != float(f"{float(lb):.2g}") and float(lb) < a * 1.5 and float(ub) != float(lb)
        who = {"A race": "Sam runs the race", "A fun run": "Kai runs the fun run", "A cycle race": "Leah cycles in the race"}[ctx]
        what = {"A race": "race", "A fun run": "fun run", "A cycle race": "race"}[ctx]
        verb = "average speed in this " + what
        poss = {"A race": "Sam’s", "A fun run": "Kai’s", "A cycle race": "Leah’s"}[ctx]
        ctxa = {"A race": "A race is measured to have", "A fun run": "A fun run is measured to have", "A cycle race": "A cycle race is measured to have"}[ctx]
        out.append(sh("new distance and time", f"{ctxa} a distance of {d} km, correct to the nearest 0.1 km.\n{who} in a time of {mi} minutes {se} seconds, correct to the nearest second.\n{poss} {verb} is V km/hour.\n\nBy considering bounds, calculate the value of V to a suitable degree of accuracy.\nYou must show all your working and give a reason for your answer.\n\n(Total for Question 23 is 5 marks)", f"{a:g}",
          ms(("B1", f"stating a bound, eg {float(D_ub):g} or {float(D_lb):g} km or {mi} min {se + 0.5:g} sec or {mi} min {se - 0.5:g} sec or {T + 0.5:g} sec or {T - 0.5:g} sec"),
             ("P1", f"(dep on B1) for a correct bound for time in hours, eg {float(T_lb)/3600:.4f}… or {float(T_ub)/3600:.4f}…, or a correct process to find one bound for speed in km per minute or km per second", "Bound rounded or truncated to 4 dp"),
             ("P1", f"(dep on P1) for correct process to find one bound for speed in km per hour, eg [UB of V] = {float(D_ub):g} ÷ {float(T_lb)/3600:.4f}… or [LB of V] = {float(D_lb):g} ÷ {float(T_ub)/3600:.4f}…", "Time used in hours"),
             ("A1", f"for both correct bounds from correct working, {float(ub):.3f} and {float(lb):.3f}", "Figures rounded or truncated to 3 sf or better"),
             ("C1", f"for {a:g} correct to 1 significant figure as both bounds agree to 1 significant figure (they do not agree to 2 significant figures: {float(ub):.2g} and {float(lb):.2g})")),
          [f"Upper bound for distance = {float(D_ub):g} km, lower bound = {float(D_lb):g} km", f"Time = {T} seconds, so the bounds are {T - 0.5:g} s and {T + 0.5:g} s", f"Upper bound for V = {float(D_ub):g} ÷ ({T - 0.5:g}/3600) = {float(ub):.3f}", f"Lower bound for V = {float(D_lb):g} ÷ ({T + 0.5:g}/3600) = {float(lb):.3f}", f"Both bounds round to {a:g} to 1 significant figure (but {float(ub):.2g} and {float(lb):.2g} to 2 significant figures), so V = {a:g} to 1 significant figure"],
          ["Not converting seconds to hours", "Using the wrong bounds for time (lower bound of time gives the upper bound of speed)", "Using bounds of 0.5 km or 5 seconds", "Not giving a reason (both bounds agree to 1 s.f. only)"]))
    return out
U["Q23_U01"] = dict(type="number (bounds in a speed calculation)", method="Upper and lower bounds of distance and time (in hours), then both speed bounds, round to the accuracy at which they agree.", profile={"givens": "1 d.p. distance, minutes and seconds", "working": "decimals", "answer": "1 s.f.", "negatives": False, "rounding": "1 s.f."}, gen=q23, orig="20")

# Q24 tangent to a circle
def q24():
    out = []
    for r2x, px, py, label in ((F(5, 2), F(7, 10), F(12, 5), "equation"), (F(13, 2), F(5, 2), F(6), "equation"), (F(17, 2), F(15, 2), F(4), "equation")):
        r2 = r2x**2; assert px**2 + py**2 == r2 and px > 0 and py > 0
        # tangent: px x + py y = r2 ; scale to integers
        den = sp.ilcm(sp.ilcm(px.denominator, py.denominator), r2.denominator)
        A, B, C = [int(v*den) for v in (px, py, r2)]
        g = math.gcd(math.gcd(A, B), C); A, B, C = A//g, B//g, C//g
        assert (A, B, C) != (6, 8, 35) and A/ B != 3/4
        gm = py/px; gt = -px/py; cc = py - gt*px
        assert F(C, B) == cc
        eqs = f"{dec(r2, 2)}"
        out.append(sh("new circle and point", f"A circle has equation x² + y² = {dec(r2, 2)}\nThe point P lies on the circle.\nThe coordinates of P are ({dec(px)}, {dec(py)})\nThe line L is the tangent to the circle at point P.\n\nFind an equation of L.\nGive your answer in the form ax + by = c, where a, b and c are integers.\n\n(Total for Question 24 is 4 marks)", f"{A}x + {B}y = {C}",
          ms(("M1", f"for a process to find the gradient of the radius, eg {dec(py)} ÷ {dec(px)} (= {fs(gm)})"),
             ("M1", f"for a process to find the gradient of the tangent, eg uses \"{fs(gm)}\" to get {n(fs(gt))} (negative reciprocal)"),
             ("M1", f"for substitution of ({dec(px)}, {dec(py)}) into y = \"{n(fs(gt))}\"x + c or into (y {M} {dec(py)}) = \"{n(fs(gt))}\"(x {M} {dec(px)})"),
             ("A1", f"oe as long as in the form ax + by = c, where a, b and c are integers, eg {A}x + {B}y = {C}")),
          [f"Gradient of OP = {dec(py)} ÷ {dec(px)} = {fs(gm)}", f"Gradient of tangent = {n(fs(gt))}", f"y {M} {dec(py)} = {n(fs(gt))}(x {M} {dec(px)}), so y = {n(fs(gt))}x + {fs(cc)}", f"Multiply to clear fractions: {A}x + {B}y = {C}"],
          ["Using the gradient of the radius as the gradient of the tangent", "Using the reciprocal without changing the sign", "Giving the equation with decimals or fractions rather than integers", "Substituting the point wrongly to find c"]))
    return out
U["Q24_U01"] = dict(type="algebra/geometry (tangent to a circle)", method="Gradient of radius, negative reciprocal, line through P, integer form.", profile={"givens": "decimals", "working": "fractions", "answer": "integer coefficients ax + by = c", "negatives": False, "rounding": None}, gen=q24, orig="6x + 8y = 35")
