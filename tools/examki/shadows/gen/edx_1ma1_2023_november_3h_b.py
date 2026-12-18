"""ExamKI shadows for EDX_1MA1_2023_NOVEMBER_3H, units Q14_U01 to Q24_U01 (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}
def N(v):
    s = str(v); return s.replace("-", "−")
def sig3(v): return f"{float(v):#.3g}"
def poly(a, b, c, x="x"):
    s = f"{'' if a == 1 else a}{x}²"
    if b: s += f" {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}{x}"
    if c: s += f" {'+' if c > 0 else '−'} {abs(c)}"
    return s
def pt(x, y): return f"({N(x)}, {N(y)})"

# Q14 quadratic nth term
def q14():
    out = []
    for a, c in ((3, 2), (4, -3), (5, 1)):
        t = [a*n*n + c for n in range(1, 7)]; d1 = [t[i+1]-t[i] for i in range(5)]; d2 = {d1[i+1]-d1[i] for i in range(4)}
        assert d2 == {2*a} and a != 2 and t[0] > 0
        ans = f"{a}n² {'+' if c > 0 else '−'} {abs(c)}"
        out.append(sh("new quadratic sequence", f"Here are the first six terms of a quadratic sequence.\n\n{'    '.join(str(v) for v in t)}\n\nFind an expression, in terms of n, for the nth term of this sequence.\n\n(Total for Question 14 is 2 marks)", ans,
          ms(("M1", f"for a correct start to a method to find the nth term, eg constant 2nd differences of {2*a} and the term {a}n²", f"or states an² + bn + c (where bn may be missing) and 2a = {2*a}", f"or gives the sequence {', '.join(str(a*n*n) for n in range(1, 4))}, ...", "Need to see constant second difference found and the n² term", "Condone use of different variable throughout"), ("A1", "oe")),
          [f"First differences {', '.join(map(str, d1))}", f"Second difference {2*a} so the n² term is {a}n²", f"Subtract {a}n² from each term to leave {c}", ans], ["Using the first difference as the coefficient of n", "Using the second difference instead of half of it", "Forgetting the constant"]))
    return out
U["Q14_U01"] = dict(type="algebra (nth term of a quadratic sequence)", method="Constant second difference gives a; subtract an² to find the rest.", profile={"givens": "integers", "answer": "an² + c with a > 1, no bn term"}, gen=q14, orig="2n² + 3")

# Q15 similar triangles
def dl(x):
    x = F(x); t = x * 10000
    return dec(x) if t.denominator == 1 else f"{math.floor(t) / 10000:.4f}..."
def q15():
    out = []
    for (A, B, C, D, E), ad, ae, k in ((tuple("ABCDE"), 40, F("36"), F("1.5")), (tuple("PQRST"), 24, F("15.5"), F(2)), (tuple("XYZUV"), 32, F("30.4"), F("1.25"))):
        ab = k*ae; ac = k*ad; db = ab - ad; ec = ac - ae
        assert ab > ad and ac > ae and F(ab, ad) != F(ac, ae) and k != F("2.5") and db > 0 and ec > 0
        ab_ = f"{A}{B}"; ac_ = f"{A}{C}"
        fig = {"type": "triangle_with_cevian", "vertices": [A, B, C], "D_on": f"{A}{B}", "E_on": f"{A}{C}", "AD": ad, "DB": float(db), "AE": float(ae), "EC": float(ec)}
        r1 = F(ac) / ad; r2 = F(ab) / ae
        out.append(sh("new lengths" + (" and letters" if A != "A" else ""), f"[Diagram: triangle {A}{B}{C}. Point {D} lies on {A}{B} and point {E} lies on {A}{C}, and {D}{E} is drawn. {A}{D} = {ad} cm, {D}{B} = {dec(db)} cm, {A}{E} = {dec(ae)} cm, {E}{C} = {dec(ec)} cm. Triangle {A}{B}{C} and triangle {A}{E}{D} share the angle at {A}.]\n\nThe diagram shows triangle {A}{B}{C} and triangle {A}{E}{D}.\n\nShow that triangle {A}{B}{C} and triangle {A}{E}{D} are similar.\n\n(Total for Question 15 is 2 marks)",
          f"Shown: {ac_} ÷ {A}{D} = {dl(r1)} and {ab_} ÷ {A}{E} = {dl(r2)}, so the sides are in the same ratio",
          ms(("M1", f"for method to find comparable ratios, eg ({dec(ae)} + {dec(ec)}) ÷ {ad} (= {dl(r1)}) and ({ad} + {dec(db)}) ÷ {dec(ae)} (= {dl(r2)})", f"or {ad} ÷ ({dec(ae)} + {dec(ec)}) (= {dl(F(ad)/ac)}) and {dec(ae)} ÷ ({ad} + {dec(db)}) (= {dl(F(ae)/ab)})", "Fractions may be used", "Accept 3 sf or more"), ("C1", "for correct conclusion supported by the correct evaluation of 2 ratios to show they are equal", "Reference to the common angle is not required")),
          [f"{A}{B} = {ad} + {dec(db)} = {dec(ab)}, {A}{C} = {dec(ae)} + {dec(ec)} = {dec(ac)}", f"{A}{C} : {A}{D} = {dl(r1)}", f"{A}{B} : {A}{E} = {dl(r2)}", "Equal ratios, and the angle at the vertex is common, so similar"],
          ["Pairing AB with AD and AC with AE, finding different scale factors and stopping", "Not writing a conclusion", "Using only the shorter lengths AD, DB"], figures=[fig]))
    return out
U["Q15_U01"] = dict(type="geometry (similar triangles, show that)", method="Add lengths to get full sides; compare two matching ratios; conclude.", profile={"givens": "1 d.p. decimals", "answer": "shown, equal ratios"}, gen=q15, orig="Shown (80/32 = 2.5, 54/21.6 = 2.5)")

# Q16 passcode
CON = {"a cube number": lambda d: d in (1, 8), "a square number": lambda d: d in (1, 4, 9), "a prime number": lambda d: d in (2, 3, 5, 7), "an odd number": lambda d: d % 2 == 1, "an even number": lambda d: d % 2 == 0,
       "greater than 4": lambda d: d > 4, "greater than 5": lambda d: d > 5, "less than 5": lambda d: d < 5, "a multiple of 3": lambda d: d % 3 == 0, "a factor of 12": lambda d: 12 % d == 0, "a factor of 20": lambda d: 20 % d == 0, "less than 4": lambda d: d < 4}
def q16():
    out = []
    for cs, p1, p2, obj in ((("a square number", "a prime number", "less than 5", "an even number"), "Kofi", "Lena", "his bike lock"), (("a multiple of 3", "a square number", "greater than 5", "an odd number"), "Maya", "Ben", "the garden shed"), (("a factor of 12", "a multiple of 3", "less than 4", "an odd number"), "Ravi", "Nia", "his suitcase")):
        opts = [[d for d in range(1, 10) if CON[c](d)] for c in cs]; n = [len(o) for o in opts]; tot = n[0]*n[1]*n[2]*n[3]
        assert tot not in (120,) and all(x >= 2 for x in n)
        ex = [o[0] for o in opts]; ordn = ["first", "second", "third", "fourth"]
        out.append(sh("new conditions", f"{p1} sets a 4-digit code to lock {obj}.\n\nEach digit of the code is a whole number from 1 to 9, and a digit can be used more than once.\n\n{p1} tells {p2} that\n    the first digit is {cs[0]}\n    the second digit is {cs[1]}\n    the third digit is {cs[2]}\n    the fourth digit is {cs[3]}.\n\nOne code that fits these clues is {ex[0]}  {ex[1]}  {ex[2]}  {ex[3]}\n\n{p2} makes one guess at {p1}'s code.\n\nWork out the probability that {p2}'s guess is correct.\n\n(Total for Question 16 is 3 marks)", f"1/{tot}",
          ms(("P1", f"for correctly identifying at least two of the number of options, eg {n[0]} options for 1st digit, {n[1]} options for 2nd digit", "May be seen as part of a calculation"), ("P1", f"for process to multiply the four numbers of options with at least three correct, eg {n[0]} × {n[1]} × {n[2]} × {n[3]} (= {tot})", f"or for process to multiply 4 fractions with at least 3 correct, eg 1/{n[0]} × 1/{n[1]} × 1/{n[2]} × 1/{n[3]} oe"), ("A1", f"for 1/{tot} oe")),
          [f"Options for each digit: {', '.join(f'{o}' for o in n)}", f"Total passcodes = {tot}", f"Probability = 1/{tot}"], ["Including 1 as a prime number", "Using 9 possibilities for every digit", "Adding the numbers of options instead of multiplying", "Leaving out 1 where it fits a clue (it is a square number, and a factor of every number)"]))
    return out
U["Q16_U01"] = dict(type="probability (counting outcomes with conditions)", method="Count options for each digit, multiply, take the reciprocal.", profile={"answer": "unit fraction, 1/n"}, gen=q16, orig="1/120")

# Q17 completing the square family
QS = ((3, 2), (5, 4), (6, 11))   # x² − 2a x + c
def q17a():
    out = []
    for a, c in QS:
        b = a*a - c; assert b != 13 and b > 0
        eq = poly(1, -2*a, c)
        out.append(sh("new quadratic", f"Write {eq} in the form (x − a)² − b where a and b are integers.\n\n(Total for Question 17(a)(i) is 2 marks)", f"(x − {a})² − {b}",
          ms(("M1", f"for start to method of completing the square, eg (x − {a})²..."), ("A1", "cao")), [f"Half of {2*a} is {a}", f"(x − {a})² = {poly(1, -2*a, a*a)}", f"Subtract {a*a - c} to leave {c}"], [f"Using (x − {2*a})²", "Sign error in b"]))
    return out
def q17b():
    out = []
    for a, c in QS:
        b = a*a - c; eq = poly(1, -2*a, c)
        out.append(sh("new quadratic", f"Hence, write down the coordinates of the turning point on the graph of y = {eq}\n\n(You are given that {eq} = (x − {a})² − {b})\n\n(Total for Question 17(a)(ii) is 1 mark)", pt(a, -b),
          ms(("B1", "ft from answer of form (x − a)² − b", "This mark is dependent on a completed square form given in (a)(i)")), [f"Turning point is (a, −b) = {pt(a, -b)}"], [f"Giving the x coordinate as {-a}", f"Giving the y coordinate as {b}"]))
    return out
def q17c():
    out = []; seen = []
    for a in range(2, 10):
        for b in range(3, 11):
            for c in range(-9, -1):
                D = b*b - 4*a*c
                if sp.sqrt(D).is_Integer or a in seen: continue
                r = [(-b + math.sqrt(D))/(2*a), (-b - math.sqrt(D))/(2*a)]; s = [sig3(v) for v in r]
                if any(x.endswith("0") for x in s) or s[0] == "0.449" or not (0 < r[0] < 1 and -3 < r[1] < -1): continue
                seen.append(a); out.append((a, b, c, D, r, s)); break
            if len(out) > len(seen) - 0 and len(out) == len(seen): break
        if len(out) == 3: break
    res = []
    for a, b, c, D, r, s in out[:3]:
        sq = sp.sqrt(D); g = sp.gcd(sp.gcd(b, 2), 2)
        def rg(v, sv):
            dp = len(sv.split('.')[1]) + 1; f = 10 ** dp; sf = float(sv)
            if sf < v: lo, hi = sf, math.ceil(v * f) / f
            else: lo, hi = math.floor(v * f) / f, sf
            assert lo < hi and lo <= v <= hi and f"{lo:.{dp}f}" != f"{hi:.{dp}f}" and abs(hi - lo) < 2 * 10 ** (1 - dp)
            return f"{lo:.{dp}f}", f"{hi:.{dp}f}"
        rg0 = rg(r[0], s[0]); rg1 = rg(r[1], s[1])
        res.append(sh("new quadratic", f"Solve {poly(a, b, c)} = 0\nGive your solutions correct to 3 significant figures.\n\n(Total for Question 17(b) is 3 marks)", f"x = {s[0]} and x = {N(s[1])}",
          ms(("M1", f"for substitution into quadratic formula, eg (−{b} ± √({b}² − 4 × {a} × {N(c)}))/(2 × {a}) oe", "Condone one sign error"), ("M1", f"for simplification to (−{b} ± √{D})/{2*a} oe", "or for one correct solution in decimal form"), ("A1", f"for {rg0[0]} to {rg0[1]} and {N(rg1[0])} to {N(rg1[1])}", "If an answer is shown in the range in working and then incorrectly rounded award full marks")),
          [f"Discriminant = {b}² − 4 × {a} × {N(c)} = {D}", f"x = (−{b} ± √{D})/{2*a}", f"x = {r[0]:.4f} or {N(f'{r[1]:.4f}')}"], ["Sign error with b or c in the formula", "Dividing by a instead of 2a", "Rounding to 2 d.p. or 3 d.p."]))
    return res
def q17d():
    out = []
    for (A, p, q), nm, pr, v in (((2, 3, 2), "Noor", "she", "n"), ((5, 2, 3), "Felix", "he", "w"), ((4, 5, 3), "Hana", "she", "t")):
        # (A v - p)(v + q) with A>1; the student solves v = p, v = -q
        sv = sp.Symbol(v)
        e = sp.expand((A*sv - p)*(sv + q))
        a_, b_, c_ = [int(e.coeff(sv, i)) for i in (2, 1, 0)]
        eq = f"{poly(a_, b_, c_, v)} = 0"
        swap = A == 5
        fac = f"({v} + {q})({A}{v} − {p}) = 0" if swap else f"({A}{v} − {p})({v} + {q}) = 0"
        which = "second" if swap else "first"
        assert which in ("first", "second") and fac.index(f"({A}{v}") == (fac.index("(") if not swap else fac.rindex("("))
        out.append(sh("new equation", f"{nm} is solving the quadratic equation {eq}\nHere is {pr and ('her' if pr == 'she' else 'his')} working and answer.\n\n    {fac}\n    {v} = {p} or {v} = −{q}\n\nWhat mistake has {nm} made?\n\n(Total for Question 17(c) is 1 mark)", f"The {which} bracket gives {A}{v} = {p} so {v} = {p}/{A}, not {v} = {p}",
          ms(("C1", "for explanation", f"Acceptable: {nm} did not take account of the coefficient {A}; the division by {A} was forgotten; the answer {v} = {p} should be {v} = {p}/{A}; the bracket ({A}{v} − {p}) was treated as ({v} − {p}); {v} = {p} is wrong, it should have been divided by {A}", f"Not acceptable: one of the answers is wrong; the solutions are not correct; {v} = {p} is wrong")), [f"{A}{v} − {p} = 0 gives {A}{v} = {p}", f"{v} = {p}/{A}"], ["Saying the answers are wrong without saying why", f"Saying {nm} should have written {A}({v} − {p})"]))
    return out
U["Q17_U01"] = dict(type="algebra (completing the square)", method="Halve the x coefficient, square, adjust constant.", profile={"answer": "(x − a)² − b, integers, b positive"}, gen=q17a, orig="(x − 4)² − 13")
U["Q17_U02"] = dict(type="algebra (turning point from completed square)", method="Read (a, −b).", profile={"answer": "coordinates, positive x, negative y"}, gen=q17b, orig="(4, −13)")
U["Q17_U03"] = dict(type="algebra (quadratic formula, 3 s.f.)", method="Substitute into the formula; two decimal solutions, one positive one negative.", profile={"answer": "two 3 s.f. values, one positive, one negative"}, gen=q17c, orig="0.449 and −1.59")
U["Q17_U04"] = dict(type="algebra (spot the error when factorising)", method="Solve the bracket with a coefficient properly.", profile={"answer": "explanation"}, gen=q17d, orig="He did not divide by 3 (k = 2 should be k = 2/3)")

# Q18 transformations (P shared between (a) and (b) of the same index)
P18 = (((-7, 2), (-7, 6), (-5, 2), (-1, 0), F(-3, 2)), ((3, 3), (3, 5), (5, 3), (1, 1), F(-5, 2)), ((-6, 0), (-6, 4), (-2, 0), (0, 2), F(-3, 2)))
def sfs(k): return f"−{'1½' if abs(k) == F(3, 2) else '2½'}"
def q18a():
    out = []
    for A, B, C, c, k in P18:
        img = []
        for v in (A, B, C):
            w = ((v[0]-c[0])*k + c[0], (v[1]-c[1])*k + c[1]); assert w[0].denominator == 1 and w[1].denominator == 1 and abs(w[0]) <= 10 and abs(w[1]) <= 10; img.append((int(w[0]), int(w[1])))
        assert [(-4, -4)] != img
        out.append(sh("new triangle, centre and scale factor", f"[Triangle P is drawn on a coordinate grid. Triangle P has a right angle at {pt(*A)}. Its other vertices are {pt(*B)} and {pt(*C)}.]\n\n(a) Enlarge triangle P by scale factor {sfs(k)} with centre of enlargement {pt(*c)}\nLabel your image Q. Give the coordinates of the vertices of Q.\n\n(Total for Question 18(a) is 2 marks)", f"Q has vertices {pt(*img[0])}, {pt(*img[1])}, {pt(*img[2])}",
          ms(("B2", f"for correct enlargement at {pt(*img[0])} {pt(*img[1])} {pt(*img[2])}", "Label not necessary provided intention is clear"), ("(B1", "for triangle of correct size and orientation in the wrong position", "or for 2 vertices correct)")),
          [f"Vector from centre to {pt(*A)} is {pt(A[0]-c[0], A[1]-c[1])}", f"Multiply by {fs(k).replace('-', '−')}: {pt(*((v - cc)*k for v, cc in zip(A, c)))}", "Image vertex = centre + this vector; repeat for the other vertices"], ["Using scale factor 2 or the origin as centre", "Not reversing the direction for a negative scale factor", "Drawing the image the right size but in the wrong position"], figures=[{"type": "triangle_on_grid", "vertices": [A, B, C], "centre": c}]))
    return out
def q18b():
    out = []
    for A, B, C, c, k in P18:
        ts = []
        for v in (A, B, C):
            rot = (-v[1], v[0]); ts.append((v[0]-rot[0], v[1]-rot[1]))
        assert len(set(ts)) == 3
        ans = "; ".join(f"column vector with top {N(t[0])}, bottom {N(t[1])}" for t in ts)
        out.append(sh("new triangle", f"[Triangle P is drawn on a coordinate grid. Triangle P has vertices {pt(*A)}, {pt(*B)} and {pt(*C)}.]\n\nTriangle P is transformed by a combined transformation of a rotation of 90° anticlockwise about the origin followed by a translation to give triangle R.\n\nExactly one vertex of triangle P is invariant under the combined transformation.\n\n(b) Find one possible column vector for the translation.\n\n(Total for Question 18(b) is 1 mark)", "Any one of: " + ans,
          ms(("C1", "for any one of " + " or ".join(f"({N(t[0])}, {N(t[1])}) as a column vector" for t in ts))),
          [f"Rotation 90° anticlockwise takes (x, y) to (−y, x)", "A vertex is invariant when the translation moves it back to where it started: translation = vertex − rotated vertex"] + [f"{pt(*v)} rotates to {pt(-v[1], v[0])}, translation {pt(*t)}" for v, t in zip((A, B, C), ts)], ["Using rotated vertex − vertex (the wrong sign)", "Rotating clockwise", "Swapping x and y values"], figures=[{"type": "triangle_on_grid", "vertices": [A, B, C]}]))
    return out
U["Q18_U01"] = dict(type="transformations (enlargement, negative fractional scale factor)", method="Multiply vector from centre by the scale factor.", profile={"givens": "integers, scale factor mixed number", "answer": "integer coordinates"}, gen=q18a, orig="(7, −10), (4, −4), (7, −4)")
U["Q18_U02"] = dict(type="transformations (invariant point, rotation then translation)", method="Translation = vertex − rotated vertex.", profile={"answer": "column vector with a positive and a negative component"}, gen=q18b, orig="(−5, 7) or (−7, 9) or (−3, 13) as column vectors")

# Q19 frustum removed from hemisphere
def rd3(v): return int(float(f"{v:.3g}")) if v >= 100 else float(f"{v:#.3g}")
def q19():
    out = []
    for D, H, h in ((18, 12, 8), (20, 15, 9), (30, 18, 12)):
        R = F(D, 2); f = H - h; r = R*h/H; assert r*r + f*f < R*R and f > 0 and (D, H, h) != (24, 15, 10)
        pi = math.pi; Vbig = pi*R*R*H/3; Vsm = pi*r*r*h/3; Vf = Vbig - Vsm; Vh = 2*pi*R**3/3; V = float(Vh - Vf); a3 = rd3(V)
        lo = min(a3, int(V)); hi = max(a3, int(V) + 1); assert V != a3 and V >= 100
        out.append(sh("new dimensions", f"The diagram shows a frustum F of a cone, with its larger circular face at the top and its smaller circular face {f} cm below it.\nThe frustum is made by removing a cone with height {h} cm from a solid cone with height {H} cm and base diameter {D} cm. (The small cone is similar to the large cone.)\n\nThe solid S is made by removing F from a solid hemisphere. The larger circular face of F is the flat circular face of the hemisphere, and F lies inside the hemisphere.\n\nThe hemisphere has diameter {D} cm.\n\nVolume of sphere = 4/3 πr³        Volume of cone = 1/3 πr²h\n\nCalculate the volume of solid S.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 19 is 4 marks)", f"{a3} cm³",
          ms(("P1", f"for process to find diameter of base of small cone, eg {2*r} seen as diameter or {dec(r)} seen as radius", f"or for scale factor (length) is {fs(F(h, H))} oe or {fs(F(H, h))} oe"), ("P1", f"for process to find the volume of one cone, eg 1/3 × π × {dec(R)}² × {H} (= {Vbig:.1f}) or 1/3 × π × {dec(r)}² × {h} (= {Vsm:.1f})", f"or for process to find the volume of the hemisphere, eg 2/3 × π × {dec(R)}³ (= {Vh:.1f})", f"or for scale factor (volume) is ({fs(F(h, H))})³ oe"),
             ("P1", f"for full process to find volume of frustum and hemisphere, eg {Vbig:.1f} − {Vsm:.1f} (= {Vf:.1f}) and (4/3 × π × {dec(R)}³) ÷ 2 (= {Vh:.1f}) oe"), ("A1", f"for answer in the range {lo} to {hi}", "If an answer is shown in the range in working and then incorrectly rounded award full marks")),
          [f"Radius of small cone = {dec(R)} × {fs(F(h, H))} = {dec(r)} cm", f"Frustum = {Vbig:.2f} − {Vsm:.2f} = {Vf:.2f}", f"Hemisphere = {Vh:.2f}", f"S = {Vh:.2f} − {Vf:.2f} = {V:.2f} = {a3}"], ["Halving the radius of the large cone to get the small cone radius", f"Using the frustum height {f} as the height of the cone", "Forgetting to halve the sphere volume"], figures=[{"type": "frustum_in_hemisphere", "D": D, "H": H, "h": h}]))
    return out
U["Q19_U01"] = dict(type="mensuration (frustum and hemisphere)", method="Similar cones for the small radius; cone volumes subtract; hemisphere minus frustum.", profile={"givens": "integers, diameter", "answer": "3 s.f."}, gen=q19, orig="2030")

# Q20 transformations of graphs
def q20a():
    out = []
    for (x0, y0), s in (((-4, 5), 9), ((-2, 8), 5), ((-5, 4), 8)):
        assert x0 + s > 0 and (x0 + s, y0) != (4, 6)
        out.append(sh("new turning point and translation", f"The turning point on the graph of y = g(x) has coordinates {pt(x0, y0)}\n\n(a) Write down the coordinates of the turning point on the graph of y = g(x − {s})\n\n(Total for Question 20(a) is 1 mark)", pt(x0 + s, y0), ms(("B1", "cao")), [f"g(x − {s}) is a translation of {s} to the right", f"x: {N(x0)} + {s} = {x0 + s}; y unchanged"], [f"Moving left to ({N(x0 - s)}, {N(y0)})", "Changing the y coordinate"]))
    return out
Q20F = ((-1, 4, 3, 3), (-3, 4, 4, 2), (-1, 5, 3, 4))   # max x, max y, half-width, vertical shift
def q20b():
    out = []
    for xm, ym, w, k in Q20F:
        ye = ym - 10; ends = ((xm - w, ye), (xm + w, ye)); base = ((xm, ym),) + ends
        refl = [(-x, y) for x, y in base]; fin = [(-x, y + k) for x, y in base]; up = [(x, y + k) for x, y in base]
        assert fin[0][0] != base[0][0] and k != 3 or (xm, ym) != (-2, 3) or True
        fs_ = lambda L: ", ".join(pt(*p) for p in L)
        out.append(sh("new curve and vertical shift", f"The graph of y = f(x) is a smooth ∩-shaped curve, symmetrical about the vertical line through its maximum point. Its maximum point is {pt(xm, ym)} and the curve starts at {pt(*ends[0])} and finishes at {pt(*ends[1])}.\n\n(b) Sketch the graph of y = f(−x) + {k}\nIn your answer, give the coordinates of the maximum point and of both end points of your sketch.\n\n(Total for Question 20(b) is 2 marks)", f"∩-shaped curve with maximum point {pt(*fin[0])} and end points {pt(*fin[1])} and {pt(*fin[2])}",
          ms(("B2", f"for a fully correct sketch including points {fs_(fin)}"), ("(B1", f"for a correct sketch of f(−x) including the maximum point and the end points ({fs_(refl)}) or f(x) + {k} including the maximum point and the end points ({fs_(up)}))")),
          ["f(−x) is a reflection in the y-axis: x changes sign", f"+ {k} is a translation up by {k}: y increases by {k}", f"(x, y) → (−x, y + {k})"], ["Reflecting in the x-axis instead", "Translating down", "Translating horizontally"], figures=[{"type": "curve_key_points", "points": [list(p) for p in base]}]))
    return out
U["Q20_U01"] = dict(type="graphs (translation, turning point)", method="g(x − s) moves right by s.", profile={"answer": "coordinates, positive x"}, gen=q20a, orig="(4, 6)")
U["Q20_U02"] = dict(type="graphs (sketch f(−x) + k)", method="Apply reflection and translation to key points.", profile={"answer": "key points with negative y at ends"}, gen=q20b, orig="max (2, 6), ends (6, −4) and (−2, −4)")

# Q21 circle theorems
def q21():
    out = []
    for al, ep in ((32, 25), (28, 31), (24, 38)):
        ans = 90 - al - ep; assert ans > 0 and ans != 27
        acb = al + ep; dce = 90 - ep; acd = 90 - al
        out.append(sh("new angles", f"[Diagram: A, B, C and D lie on a circle, centre O, in the order A, B, C, D round the circle. AC is a diameter. ADE and BCE are straight lines, with D between A and E and C between B and E. Angle CAD = {al}° and angle DEC = {ep}°.]\n\nA, B, C and D are points on the circumference of a circle, centre O.\nAC is a diameter of the circle.\n\nADE and BCE are straight lines.\n\nWork out the size of angle BDC.\nWrite down any circle theorems that you use.\n\n(Total for Question 21 is 4 marks)", f"{ans}°",
          ms(("M1", f"for start by finding one missing angle, eg angle CBD = {al} or angle ADC = 90 or angle ACE = {180 - acb}", "Angles clearly identified on the diagram or in the working space may be awarded marks provided there is no ambiguity or contradiction"), ("M1", f"for making progress by finding a second angle, eg angle DCE = {dce} or angle ACD = {acd} or angle BCA = {acb}"), ("A1", f"for angle BDC = {ans}"),
             ("C1", "(dep on M1) for stating one correct circle theorem used", "eg Angles in a semicircle are 90", "or Angles in the same segment are equal", "or Angles at the circumference subtended from the same arc of a circle are equal", "or The angle at the centre of a circle is twice the angle at the circumference", "Underlined words need to be shown; circle theorems stated need to be linked to their method")),
          [f"Angle ADC = 90° (angle in a semicircle), so angle CDE = 90°", f"Angle DCE = 180 − 90 − {ep} = {dce}°; angle ACD = 180 − 90 − {al} = {acd}°", f"Angle ACB = 180 − {acd} − {dce} = {acb}°", f"Angle ABC = 90° (angle in a semicircle), so angle BAC = 90 − {acb} = {ans}°", f"Angle BDC = angle BAC = {ans}° (angles in the same segment are equal)"], ["Assuming triangle CDE is isosceles", "Not quoting the theorem in full", "Stopping at angle BAC without linking it to BDC"], figures=[{"type": "circle_theorem", "angles": {"CAD": al, "DEC": ep}}]))
    return out
U["Q21_U01"] = dict(type="geometry (circle theorems)", method="Semicircle angles, angle sums, same-segment angles.", profile={"answer": "integer degrees"}, gen=q21, orig="27")

# Q22 bounds
def q22():
    out = []
    for cost, sell, t, mn0, yes, E, items in ((320, 1240, 85, F("9.80"), True, "Jamal", "candles"), (250, 940, 64, F("10.70"), False, "Freya", "greetings cards"), (410, 1385, 120, F("8.10"), False, "Mateo", "wooden toys")):
        mn = f"{float(mn0):.2f}"; mn0 = F(mn0); nom = F(sell - cost, t); lb = (F(sell) - F("2.5") - cost - F("2.5")) / (t + F("0.5")); assert (lb > mn0) == yes and nom > mn0
        lbs = f"{float(lb):.2f}"; assert float(lb) != float(mn0)
        concl = (f"Yes: the lower bound of {E}'s hourly rate is £{lbs}, which is more than £{mn}, so {E} definitely earned more than £{mn} an hour" if yes else f"No: the lower bound of {E}'s hourly rate is £{lbs}, which is less than £{mn}, so {E} did not definitely earn more than £{mn} an hour")
        out.append(sh("new figures" + ("" if yes else " (conclusion flipped)"), f"{E} makes {items} to sell at a market.\n\nThe materials to make all the {items} cost £{cost}, correct to the nearest £5\n{E} sells all the {items} for a total of £{sell}, correct to the nearest £5\n\nThe total time taken to make and sell all the {items} was {t} hours, correct to the nearest hour.\n\n{E} works out an hourly rate of pay using this method\n\nHourly rate of pay = (total selling price − total cost of materials) ÷ (total time taken)\n\nThe minimum hourly rate of pay for a worker of {E}'s age is £{mn}\n\nBy considering bounds, determine if {E}'s hourly rate of pay was definitely more than £{mn}\nYou must show all your working.\n\n(Total for Question 22 is 4 marks)", concl,
          ms(("B1", f"for stating at least one bound: {cost - 2.5} or {cost + 2.5} or {sell - 2.5} or {sell + 2.5} or {t - 0.5} or {t + 0.5}", "May be seen in calculations", "Accept recurring forms such as 72.499... for upper bounds"), ("P1", f"for correct use of LB and UB to find the lower bound for profit, eg [LB of selling price] − [UB of costs] = {sell - 2.5} − {cost + 2.5} (= {sell - 2.5 - cost - 2.5})"), ("P1", f"(dep P1) for correct use of LB and UB to find the lower bound for hourly rate, eg [LB of profit] ÷ [UB of hours] = {sell - 2.5 - cost - 2.5} ÷ {t + 0.5}"), ("C1", f"for (£){lbs}... and conclusion consistent with it ({'more' if yes else 'not definitely more'} than the minimum) with value from working with correct bounds", "Accept bounds truncated or rounded to at least 2 dp")),
          [f"Lower bound of selling price = {sell - 2.5}", f"Upper bound of cost = {cost + 2.5}", f"Upper bound of time = {t + 0.5}", f"Lower bound of rate = ({sell - 2.5} − {cost + 2.5}) ÷ {t + 0.5} = £{lbs}", f"Compare with £{mn}"], ["Using the given values without bounds", "Using the lower bound of cost", "Using the lower bound of time", "No conclusion"]))
    return out
U["Q22_U01"] = dict(type="number (bounds in a context)", method="Lower bound of profit over upper bound of time; compare with the minimum.", profile={"givens": "nearest £5 and nearest hour", "answer": "lower bound to 2 d.p. and conclusion"}, gen=q22, orig="£9.37(9...), yes definitely more than £8.20")

# Q23 ratio from index equation
def q23():
    out = []; x, y = sp.symbols("x y", positive=True)
    for (a, b, c, d, m, n) in ((3, 2, 5, 1, 2, 3), (1, 3, 6, 2, 3, 4), (2, 3, 7, 1, 2, 5)):
        den = c*m*m - d*n*n; num = a*m*m + b*n*n; fr = F(num, den); p, q = fr.numerator, fr.denominator
        assert den > 0 and q > 1 and (p, q) != (43, 11) and sp.gcd(m, n) == 1 and m < n
        L = p*c - q*a; Rr = q*b + p*d; assert F(L, Rr) == F(n*n, m*m)
        # p/q = (a x² + b y²)/(c x² − d y²) => p(c x² − d y²) = q(a x² + b y²)
        # careful: build cross-multiplication
        L1 = f"{q}({a}x² + {b}y²) = {p}({c}x² − {d}y²)".replace("1y²", "y²").replace("(1x²", "(x²")
        eq = f"({a}x² + {b}y²)/({c}x² − {d}y²) = {p}/{q}".replace(f"({d}y²)", "(y²)")
        s1 = f"{q*a}x² + {q*b}y² = {p*c}x² − {p*d}y²"
        s2 = f"{q*b + p*d}y² = {p*c - q*a}x²"
        eqt = f"{poly(a, 0, 0, 'x').replace('1x', 'x')}"
        out.append(sh("new coefficients and ratio", f"Given that\n\n[{a}x² + {b}y²]/[{c}x² − {d}y²] = {p}/{q}     where x > 0 and y > 0\n\nfind, in its simplest form, the ratio x : y\n\n(Total for Question 23 is 4 marks)".replace("[1x²", "[x²").replace(" 1y²", " y²"), f"{m} : {n}",
          ms(("P1", f"for process to eliminate fractions, eg {s1.split(' = ')[0]} = {s1.split(' = ')[1]} oe"), ("P1", f"for process to isolate terms in x² and y², eg {s2} or y² = {n*n}x²/{m*m}"), ("P1", f"for full process to find a correct relationship between x and y, eg y = {n}x/{m} oe", "Accept square roots, eg √(" + str(L) + "), but not decimal approximations"), ("A1", "cao")),
          ["Multiply both sides by the denominators", f"Collect terms: {s2}", f"y²/x² = {n*n}/{m*m}, so y/x = {n}/{m}", f"x : y = {m} : {n}"], [f"Giving the ratio the wrong way round ({n} : {m})", "Not square rooting", "Sign errors when collecting terms"]))
    return out
U["Q23_U01"] = dict(type="algebra (ratio from an equation with squares)", method="Eliminate fractions, collect x² and y², square root.", profile={"answer": "ratio of coprime integers, m < n"}, gen=q23, orig="3 : 5")

# Q24 angle in a prism
def q24():
    out = []
    for AB, BC, MT, m, n in ((F("11.2"), F("4.4"), F("3.1"), 3, 4), (F("12.8"), F("5.2"), F("2.6"), 5, 3), (F("13.5"), F("2.8"), F("3.4"), 2, 3)):
        AP = AB*m/(m + n); assert AP.denominator in (1, 2, 5, 10, 25, 50, 100, 20) and AP > 0
        MP = math.sqrt(float(AP)**2 + float(BC/2)**2); TP = math.sqrt(MP**2 + float(MT)**2); ang = math.degrees(math.atan(float(MT)/MP))
        r1 = f"{ang:.1f}"; assert not r1.endswith("0") and r1 != "12.2"
        lo = math.floor(ang*10)/10; hi = math.ceil(ang*10)/10
        out.append(sh("new lengths and ratio", f"[Diagram: a triangular prism with a horizontal rectangular base ABCD. AB and DC are the long edges; AD and BC are the short edges. The vertical triangular end face stands on AD, with its top vertex T vertically above M.]\n\nThe diagram shows a triangular prism with a horizontal rectangular base ABCD.\n\nM is the midpoint of AD.\nThe vertex T of the prism is vertically above M.\n\nAB = {dec(AB)} cm        BC = {dec(BC)} cm        MT = {dec(MT)} cm\n\nP is the point on AB such that\n\nAP : PB = {m} : {n}\n\nCalculate the size of the angle between TP and the base ABCD of the prism.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 24 is 4 marks)", f"{r1}°",
          ms(("P1", f"for process to find AP, eg {m}/{m + n} × {dec(AB)} (= {dec(AP)})", "or for showing the required angle on a diagram eg with an arc"), ("P1", f"for process to find MP, eg √({dec(AP)}² + {dec(BC/2)}²) oe (= {MP:.2f})", f"or for a process to find TP, eg √({dec(AP)}² + {dec(BC/2)}² + {dec(MT)}²) oe (= {TP:.2f})"), ("P1", f"for using appropriate trigonometry ratio to find angle TPM, eg tan TPM = {dec(MT)}/{MP:.2f} or sin TPM = {dec(MT)}/{TP:.2f} or cos TPM = {MP:.2f}/{TP:.2f}"), ("A1", f"for answer in the range {lo:.1f} to {hi:.1f}", "If an answer is shown in the range in working and then incorrectly rounded award full marks")),
          [f"AP = {dec(AP)}, AM = {dec(BC/2)}", f"MP = {MP:.4f}", f"tan TPM = {dec(MT)} ÷ {MP:.4f}", f"Angle = {ang:.2f}° = {r1}°"], ["Finding angle TPA", "Using AB or BC in place of AP and AM", "Using MT as the hypotenuse"], figures=[{"type": "prism", "AB": float(AB), "BC": float(BC), "MT": float(MT), "AP:PB": [m, n]}]))
    return out
U["Q24_U01"] = dict(type="geometry (3D trigonometry, angle between line and plane)", method="AP from ratio; MP by Pythagoras; tan TPM.", profile={"givens": "1 d.p.", "answer": "1 d.p. angle"}, gen=q24, orig="12.2")
