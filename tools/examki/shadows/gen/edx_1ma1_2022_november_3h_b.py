"""ExamKI shadows for Edexcel GCSE Maths 1MA1 Nov 2022 Paper 3H (calculator), units Q14_U01 to Q26_U01. 3 shadows per unit."""
from common import *
import sympy as sp
from math import gcd, floor, sin, cos, radians, sqrt
from functools import reduce
U = {}; SKIP = {}
x = sp.symbols('x')
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
def sup(n): return "" if n == 1 else str(n).translate(SUP)
def s3(v): return f"{float(v):#.3g}"
def pstr(e, v=x):
    """Polynomial in x as student text."""
    cs = sp.Poly(sp.expand(e), v).all_coeffs(); n = len(cs) - 1; out = ""
    for i, c in enumerate(cs):
        p = n - i; c = int(c)
        if c == 0: continue
        body = (str(abs(c)) if (abs(c) != 1 or p == 0) else "") + ("x" + sup(p) if p >= 1 else "")
        out += (("−" if c < 0 else "") + body) if not out else (" − " if c < 0 else " + ") + body
    return out
def lin(a, b):
    """ax + b as text."""
    return pstr(a*x + b)

def cf(k):
    return '' if k == 1 else str(k)

# ---------- Q14 (a) simplify (c x^p y^q)^n ----------
def q14a():
    out = []
    for c, p, q, n in ((2, 3, 5, 4), (5, 2, 7, 3), (2, 4, 3, 5)):
        ans = f"{c**n}x{sup(p*n)}y{sup(q*n)}"; assert ans != "81x²⁰y²⁴"
        out.append(sh("new coefficient and powers", f"(a) Simplify fully ({c}x{sup(p)}y{sup(q)}){sup(n)}\n\n(2)", ans,
          ms(("B2", f"cao", ), ("(B1", f"for two of {c**n}, x{sup(p*n)}, y{sup(q*n)}")),
          [f"Raise every part to the power {n}", f"{c}{sup(n)} = {c**n}, x: {p} × {n} = {p*n}, y: {q} × {n} = {q*n}"],
          [f"Writing {c}{sup(n)} as {c*n}", "Adding the powers instead of multiplying", f"Not raising the number {c} to the power {n}"], cw="Simplify"))
    return out
U["Q14_U01"] = dict(type="algebra (powers of a product)", method="Raise the number and each power to the outside power.", profile={"coefficient": "integer power", "answer": "monomial"}, gen=q14a, orig="81x²⁰y²⁴")

# ---------- Q14 (b) expand three brackets ----------
def q14b():
    out = []
    for a, b, c in ((3, -4, 6), (1, -5, 6), (-3, 4, 7)):
        e = sp.expand((x + a)*(x + b)*(x + c)); cs = sp.Poly(e, x).all_coeffs()
        assert cs[1] > 0 and cs[2] < 0 and cs[3] < 0 and cs != [1, 3, -10, -24] and all(v != 0 for v in cs)
        f = lambda k: f"(x {'+' if k > 0 else '−'} {abs(k)})"
        first = sp.expand((x + a)*(x + b)); sec = pstr(first)
        out.append(sh("new brackets", f"Expand and simplify {f(a)}{f(b)}{f(c)}\n\n(3)", pstr(e),
          ms(("M1", f"for method to find the product of any two linear expressions (3 out of 4 terms correct or 4 correct terms ignoring signs), eg x² {'+' if a > 0 else '−'} {cf(abs(a))}x {'+' if b > 0 else '−'} {cf(abs(b))}x {'+' if a*b > 0 else '−'} {abs(a*b)}"),
             ("M1", "for a complete method to find all terms, at least half of which are correct (ft their first product)"), ("A1", "cao")),
          [f"{f(a)}{f(b)} = {sec}", f"({sec}){f(c)}", f"= {pstr(e)}"], ["Sign errors with the negative constant", "Only multiplying one term of the quadratic by the third bracket", "Not collecting like terms"], cw="Expand and simplify"))
    return out
U["Q14_U02"] = dict(type="algebra (expanding three brackets)", method="Expand two brackets, then multiply by the third and collect.", profile={"answer": "cubic, one negative constant in the brackets"}, gen=q14b, orig="x³ + 3x² − 10x − 24")

# ---------- Q15 count combinations ----------
def q15():
    out = []
    for names, (g, t, a), who in ((("rabbits", "hamsters", "gerbils"), (6, 9, 4), "Priya"), (("ducks", "hens", "geese"), (8, 5, 3), "Callum"), (("red", "blue", "silver"), (5, 11, 6), "Amara")):
        n = g*a + t*a + g*t*a; assert n != 555
        if names[0] == "red":
            item = ("a red balloon", "a blue balloon", "a silver balloon"); intro = f"A party shop has\n\n  {g} red balloons\n  {t} blue balloons\n  {a} silver balloons."
            c1, c2, c3 = "a red balloon and a silver balloon", "a blue balloon and a silver balloon", "a red balloon, a blue balloon and a silver balloon"; thing = "balloons"
        else:
            sing = {"rabbits": "rabbit", "hamsters": "hamster", "gerbils": "gerbil", "ducks": "duck", "hens": "hen", "geese": "goose"}
            intro = f"A farm shop has\n\n  {g} {names[0]}\n  {t} {names[1]}\n  {a} {names[2]}." if names[0] == "ducks" else f"A pet shop has\n\n  {g} {names[0]}\n  {t} {names[1]}\n  {a} {names[2]}."
            n0, n1, n2 = (sing[v] for v in names)
            c1 = f"a {n0} and a {n2}"; c2 = f"a {n1} and a {n2}"; c3 = f"a {n0}, a {n1} and a {n2}"; thing = "animals"
        out.append(sh("new numbers and context", f"{intro}\n\n{who} is going to choose one of the following combinations\n\n  {c1}\nor {c2}\nor {c3}.\n\nShow that there are {n} different ways for {who} to choose.\n\n(Total for Question 15 is 2 marks)", f"{g} × {a} + {t} × {a} + {g} × {t} × {a} = {g*a} + {t*a} + {g*t*a} = {n}",
          ms(("M1", f"for one correct product, eg {g} × {a} (= {g*a}) or {t} × {a} (= {t*a}) or {g} × {t} × {a} (= {g*t*a})", "Ignore additional products"), ("C1", f"for showing three correct products added, eg {g*a} + {t*a} + {g*t*a} = {n}", f"There is no need to show the three products sum to {n}")),
          [f"First option: {g} × {a} = {g*a}", f"Second option: {t} × {a} = {t*a}", f"Third option: {g} × {t} × {a} = {g*t*a}", f"Total {g*a} + {t*a} + {g*t*a} = {n}"], [f"Adding {g}, {t} and {a} instead of multiplying", "Missing one of the three options", "Multiplying the three totals together"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="number (counting combinations, show that)", method="Multiply for each option, then add the options.", profile={"givens": "three integers", "answer": "target 3-digit integer"}, gen=q15, orig="555")

# ---------- Q16 cyclic quadrilateral with ratio ----------
def q16():
    out = []
    for (A_, B_, C_, D_, E_), th, (m, n) in ((("A", "B", "C", "D", "E"), 40, (3, 1)), (("P", "Q", "R", "S", "T"), 50, (3, 2)), (("W", "X", "Y", "Z", "V"), 54, (2, 1))):
        t = F(180 - th, m + n); assert t.denominator == 1
        ang_n = int(n*t); ang_m = int(m*t); bde = 180 - ang_m; assert bde == ang_n + th and ang_n != 40 and 0 < bde < 180 and 180 - bde - 0 > 0
        a, b, c, d, e = A_, B_, C_, D_, E_
        # cyclic quadrilateral a b d e, a-b-c straight, e-d-c straight, angle dbc = th, angle eab : angle bcd = m : n
        out.append(sh("new angle and ratio", f"[Diagram: {a}{b}{d}{e} is a cyclic quadrilateral, with its four vertices on a circle in the order {a}, {b}, {d}, {e}. {a}{b}{c} is a straight line with {b} between {a} and {c}. {e}{d}{c} is a straight line with {d} between {e} and {c}. Angle {d}{b}{c} is marked as {th}°.]\n\n{a}{b}{d}{e} is a cyclic quadrilateral.\n{a}{b}{c} and {e}{d}{c} are straight lines.\nAngle {d}{b}{c} = {th}°\n\nGiven that\n\n  size of angle {e}{a}{b} : size of angle {b}{c}{d} = {m} : {n}\n\nwork out the size of angle {b}{c}{d}.\nYou must show all your working.\n\n(Total for Question 16 is 4 marks)", f"{ang_n}°",
          ms(("M1", f"for angle {a}{b}{d} = {180 - th} and angle {a}{e}{d} = {th}, or for using the properties of a cyclic quadrilateral, eg {e}{a}{b} + {b}{d}{e} = 180", "Angles may be shown on the diagram"),
             ("M1", f"for using the ratio of {m} : {n}, eg showing angles {e}{a}{b} = {cf(m)}x and {b}{c}{d} = {cf(n)}x", "May be expressed using algebra"),
             ("M1 (dep)", f"for linking an angle from the cyclic quadrilateral with angle(s) in the triangle {b}{c}{d}, eg {cf(n)}x + {th} = 180 − {cf(m)}x, or {b}{d}{e} = {b}{c}{d} + {d}{b}{c}"),
             ("A1", f"for {b}{c}{d} = {ang_n} from correct working")),
          [f"Let {e}{a}{b} = {cf(m)}x and {b}{c}{d} = {cf(n)}x", f"Opposite angles of a cyclic quadrilateral add to 180°: angle {b}{d}{e} = 180 − {cf(m)}x", f"Exterior angle of triangle {b}{c}{d}: angle {b}{d}{e} = {cf(n)}x + {th}", f"180 − {cf(m)}x = {cf(n)}x + {th}, so {m + n}x = {180 - th}, x = {t}", f"Angle {b}{c}{d} = {n} × {t} = {ang_n}°"],
          [f"Using angle {e}{a}{b} = angle {b}{c}{d}", "Using the exterior angle of the triangle wrongly (subtracting)", "Not using the ratio to form an equation", "Thinking opposite angles of a cyclic quadrilateral are equal"],
          figures=[{"type": "circle_quadrilateral", "vertices": [a, b, d, e], "extra_point": c, "lines": [f"{a}{b}{c}", f"{e}{d}{c}"], "angles": {f"{d}{b}{c}": f"{th}°"}, "note": "Diagram NOT accurately drawn"}]))
    return out
U["Q16_U01"] = dict(type="geometry (circle theorems, cyclic quadrilateral with ratio)", method="Ratio in x, opposite angles add to 180, exterior angle of triangle, solve.", profile={"answer": "integer angle", "equation": "linear, positive x"}, gen=q16, orig="40")

# ---------- Q17 four boxes ratio ----------
def q17():
    out = []
    for k, a, b, c, d, names in ((2, 3, 5, 4, 5, "ABCD"), (4, 2, 5, 2, 5, "PQRS"), (3, 3, 4, 1, 4, "WXYZ")):
        r = F(k*(c + d)*b, d*(a + b)); B, D = r, F(1); A, C = B*a/b, D*c/d
        L = reduce(lambda u, v: u*v//gcd(u, v), [v.denominator for v in (A, B, C, D)]); v = [int(z*L) for z in (A, B, C, D)]; g = reduce(gcd, v); v = [z//g for z in v]
        assert A + B == k*(C + D) and max(v) <= 100 and v != [42, 63, 15, 20] and reduce(gcd, v) == 1
        N = names; pct = int(F(c, d)*100)
        out.append(sh("new relationships", f"There are four boxes on a shelf, {N[0]}, {N[1]}, {N[2]} and {N[3]}.\n\nThe total weight of {N[0]} and {N[1]} is {k} times the total weight of {N[2]} and {N[3]}.\n\nThe weight of {N[0]} is {a}/{b} of the weight of {N[1]}.\nThe weight of {N[2]} is {pct}% of the weight of {N[3]}.\n\nFind the ratio\n\nweight of {N[0]} : weight of {N[1]} : weight of {N[2]} : weight of {N[3]}\n\n(Total for Question 17 is 4 marks)", " : ".join(map(str, v)),
          ms(("P1", f"for a first step to write a relationship between 2 weights, eg {N[0]} + {N[1]} : {N[2]} + {N[3]} = {k} : 1 or {N[0]} : {N[1]} = {a} : {b} or {N[2]} : {N[3]} = {c} : {d}, or {N[0]} + {N[1]} = {k}({N[2]} + {N[3]}) or {N[0]} = ({a}/{b}){N[1]} or {N[2]} = ({c}/{d}){N[3]}"),
             ("P1", "for giving all 3 relationships in the same form"),
             ("P1", f"for a complete process to link all 4 weights, eg ({a}/{b}){N[1]} + {N[1]} = {k}(({c}/{d}){N[3]} + {N[3]})"),
             ("A1", "oe")),
          [f"{N[0]} : {N[1]} = {a} : {b}, {N[2]} : {N[3]} = {c} : {d}", f"Let {N[3]} = d: {N[2]} = ({c}/{d})d, so {N[2]} + {N[3]} = ({c + d}/{d})d", f"{N[0]} + {N[1]} = ({a + b}/{b}){N[1]} = {k}({c + d}/{d})d, so {N[1]} = {fs(r)}d", f"Ratio {' : '.join(map(str, v))} (scaled to whole numbers)"],
          ["Adding the weights given instead of finding a relationship between all four", "Using the percentage as a ratio of 1 : percentage", "Treating 'k times' as 'k more'", "Leaving the ratio with fractions"], cw="Find"))
    return out
U["Q17_U01"] = dict(type="ratio (linking four quantities)", method="Convert each relationship to a ratio, link through B and D.", profile={"answer": "integer ratio, no common factor"}, gen=q17, orig="42 : 63 : 15 : 20")

# ---------- Q18 two reflections ----------
def q18():
    out = []
    for (ax1, v1, v2) in (("x", 1, 7), ("y", 6, 1), ("x", -3, 2)):
        d = 2*(v2 - v1); vec = (d, 0) if ax1 == "x" else (0, d); assert abs(d) != 8
        dirn = (f"{abs(d)} units to the {'right' if d > 0 else 'left'}" if ax1 == "x" else f"{abs(d)} units {'up' if d > 0 else 'down'}")
        out.append(sh("new mirror lines", f"Shape A is reflected in the line with equation {ax1} = {v1} to give shape B.\nShape B is reflected in the line with equation {ax1} = {v2} to give shape C.\n\nDescribe fully the single transformation that maps shape A onto shape C.\n\n(Total for Question 18 is 2 marks)", f"Translation by the vector ({vec[0]}, {vec[1]}), that is {dirn}",
          ms(("C1", "for translation", "Award no marks if more than one transformation"), ("C1", f"for the vector ({vec[0]}, {vec[1]}) written as a column vector, or described as {dirn}")),
          ["Two reflections in parallel lines give a translation", f"The distance moved is 2 × ({v2} − {f"({v1})" if v1 < 0 else v1}) = {d}", f"Direction is along the {ax1}-axis direction"],
          ["Saying the answer is another reflection", "Saying enlargement", "Giving the distance between the lines only (not doubling it)", "Giving the wrong direction"], cw="Describe fully"))
    return out
U["Q18_U01"] = dict(type="transformations (two reflections in parallel lines)", method="Two parallel reflections give a translation of twice the distance between the mirror lines.", profile={"answer": "translation, vector with one zero"}, gen=q18, orig="Translation by (8, 0)")

# ---------- Q19 counters ----------
def q19():
    out = []
    for item, cols, p, (m, n), N in (("counters", ("blue", "red", "green"), F(3, 10), (3, 4), 60), ("beads", ("yellow", "white", "black"), F(35, 100), (5, 8), 80), ("discs", ("silver", "gold", "copper"), F(55, 100), (4, 5), 60)):
        ans = (1 - p)*F(n, m + n)*N; assert ans.denominator == 1 and ans != 16 and m < n
        pc = dec(p)
        out.append(sh("new probability, ratio and number of trials", f"There are only {cols[0]} {item}, {cols[1]} {item} and {cols[2]} {item} in a box.\n\nThe probability that a {item[:-1]} taken at random from the box will be {cols[0]} is {pc}\nThe ratio of the number of {cols[1]} {item} to the number of {cols[2]} {item} is {m}:{n}\n\nSameena takes at random a {item[:-1]} from the box.\nShe records its colour and puts the {item[:-1]} back in the box.\nSameena does this a total of {N} times.\n\nWork out an estimate for the number of times she takes a {cols[2]} {item[:-1]}.\n\n(Total for Question 19 is 3 marks)".replace("Sameena", "Imran").replace("She records", "He records").replace("she takes", "he takes"), str(ans),
          ms(("P1", f"for Prob({cols[1]} or {cols[2]}) = 1 − {pc} (= {dec(1 - p)}), or the number of {cols[1]} or {cols[2]} {item} = {N} − {pc} × {N} (= {(1 - p)*N})", "or for use of the ratio, eg [probability] × " + f"{n}/{m + n}" + " or [number] × " + f"{n}/{m + n}"),
             ("P1", f"for a complete process to find the number of {cols[2]} {item}, eg (1 − {pc}) × {n}/{m + n} × {N}"), ("A1", "cao")),
          [f"Prob({cols[1]} or {cols[2]}) = 1 − {pc} = {dec(1 - p)}", f"Prob({cols[2]}) = {dec(1 - p)} × {n}/{m + n} = {fs((1 - p)*F(n, m + n))}", f"Estimate = {fs((1 - p)*F(n, m + n))} × {N} = {ans}"],
          [f"Adding {pc}, {m} and {n}", f"Using {n}/{m + n} as the probability without removing {cols[0]}", f"Using {pc} × {N}"], cw="Work out"))
    return out
U["Q19_U01"] = dict(type="probability (ratio and expected number)", method="1 − P(first colour), share in the ratio, multiply by number of trials.", profile={"probability": "1 or 2 d.p. decimal", "answer": "integer"}, gen=q19, orig="16")

# ---------- Q20 congruent triangles ----------
def q20():
    out = []
    for (pts, apex, ra, rb), (i, j) in ((("ABCD", "E", 2, 3), (0, 3)), (("PQRS", "T", 1, 4), (0, 3)), (("KLMN", "O", 3, 2), (0, 3))):
        A, B, C, D = pts; E = apex
        assert ra > 0 and rb > 0
        out.append(sh("new labels and ratio", f"[Diagram: {A}, {B}, {C} and {D} are points in this order on a straight line. {E} is a point not on the line, joined to {A}, {B}, {C} and {D} to make triangles.]\n\nThe diagram shows a triangle {A}{D}{E}, with {B} and {C} on {A}{D}.\n\n{A}{E} = {D}{E}\n{A}{B}:{B}{C}:{C}{D} = {ra}:{rb}:{ra}\n\nProve that triangle {A}{C}{E} is congruent to triangle {D}{B}{E}.\n\n(Total for Question 20 is 3 marks)",
          f"{A}{E} = {D}{E} (given); angle {E}{A}{C} = angle {E}{D}{B} (base angles of isosceles triangle {A}{D}{E}); {A}{C} = {D}{B} (since {A}{B} = {C}{D}, so {A}{C} = {A}{B} + {B}{C} = {C}{D} + {B}{C} = {D}{B}); so triangles {A}{C}{E} and {D}{B}{E} are congruent (SAS)",
          ms(("C1", f"for angle {E}{A}{C} = angle {E}{D}{B} (base angles of an isosceles triangle are equal), or for an explanation that {A}{B} + {B}{C} = {B}{C} + {C}{D} using the ratio, so {A}{C} = {D}{B}", "Reasons must be linked to their method"), ("C1", f"for at least 2 correct pairings with reasons, eg {A}{E} = {D}{E} (given) and {A}{C} = {D}{B}"),
             ("C1", "for a complete proof including all reasons given and SAS")),
          [f"{A}{E} = {D}{E} (given)", f"Isosceles triangle {A}{D}{E}: angle {E}{A}{C} = angle {E}{D}{B}", f"{A}{B} = {C}{D} = {ra} parts, so {A}{C} = {ra + rb} parts = {D}{B}", "Two sides and the included angle equal: SAS"],
          [f"Writing '{A}{E} = {D}{E}' without saying it is given", "Not giving a reason for the equal angles", "Not showing why the two bases are equal", "Not stating the congruence condition (SAS)", "Using AAA or SSA"], figures=[{"type": "triangle_with_cevians", "base_points": list(pts), "apex": E, "note": "Diagram NOT accurately drawn"}], cw="Prove"))
    return out
U["Q20_U01"] = dict(type="geometry (congruent triangles proof)", method="Isosceles base angles and ratio give SAS.", profile={"answer": "proof"}, gen=q20, orig="Proof (SAS)")

# ---------- Q21 complete the square, turning point ----------
def q21():
    out = []
    for a, h in ((3, 4), (5, 3), (2, 9)):
        k = -a*h*h; b = 2*a*h; assert b != 56 and (h, k) != (7, -196) and h > 0 and k < 0
        eq = f"y = {a}x² − {b}x"; tp = f"({h}, −{-k})"
        out.append(sh("new quadratic", f"The equation of a curve is {eq}\nThe curve has one turning point.\n\nBy completing the square, show that the coordinates of the turning point are {tp}\nYou must show all your working.\n\n(Total for Question 21 is 3 marks)", f"y = {a}(x − {h})² − {a*h*h}, so the turning point is {tp}",
          ms(("P1", f"for a process as far as {a}(x² − {2*h}x) or {a}(x − {h})² + c", f"c may be 0, or for (x − {h})² − {h*h}"), ("P1", f"for a full process to complete the square, eg {a}((x − {h})² − {h*h})"), ("A1", f"for a conclusion from correct use of completing the square, eg minimum when x = {h}, giving y = −{a*h*h}, so {tp}")),
          [f"{eq[4:]} = {a}(x² − {2*h}x)", f"= {a}((x − {h})² − {h*h})", f"= {a}(x − {h})² − {a*h*h}", f"Minimum value −{a*h*h} when x = {h}: turning point {tp}"],
          ["Not taking the factor out of the x² and x terms", "Forgetting to multiply the constant by the coefficient of x²", f"Writing the turning point as (−{h}, −{a*h*h}) (sign of the bracket)", "Not stating a conclusion"], cw="Show that"))
    return out
U["Q21_U01"] = dict(type="algebra (completing the square, turning point)", method="Factor out a, complete the square, read off the vertex.", profile={"answer": "(positive integer, negative integer)"}, gen=q21, orig="(7, −196)")

# ---------- Q22 algebraic fractions ----------
def q22():
    out = []
    for (p, q, s, t, c, r) in ((3, 2, 1, -5, 4, 4), (2, -1, 3, 7, 5, 3), (4, 1, 1, -3, 5, 6)):
        assert p + s == c
        N1 = sp.expand((p*x + q)*(x + r)); N2 = sp.expand((s*x + t)*(x - r)); N3 = sp.expand(c*(x**2 - r*r))
        tot = sp.expand(N1 + N2 - N3); co = sp.Poly(tot, x).all_coeffs(); assert len(co) == 2
        a, b = int(co[0]), int(co[1]); assert (a, b) != (4, 110) and a != 0 and b != 0
        f = lambda u, v, sgn: f"({pstr(u*x + v)})/(x {sgn} {r})"
        out.append(sh("new fractions", f"{f(p, q, '−')} + {f(s, t, '+')} − {c} can be written in the form (ax + b)/(x² − {r*r}) where a and b are integers.\n\nWork out the value of a and the value of b.\nYou must show all your working.\n\n(Total for Question 22 is 3 marks)", f"a = {a}, b = {b}",
          ms(("M1", f"for writing at least one of the 3 terms with a denominator of (x² − {r*r}) or (x − {r})(x + {r}), eg ({pstr(p*x + q)})(x + {r})/(x² − {r*r}) or {c}(x² − {r*r})/(x² − {r*r})", f"Students may work with a denominator of (x − {r})(x + {r})"),
             ("M1", f"for ({pstr(p*x + q)})(x + {r})/(x² − {r*r}) + ({pstr(s*x + t)})(x − {r})/(x² − {r*r}) − {c}(x² − {r*r})/(x² − {r*r}) oe, or for ({pstr(N1 + N2)})/(x² − {r*r}) (− {c})"),
             ("A1", f"for a = {a} and b = {b}")),
          [f"Common denominator (x − {r})(x + {r}) = x² − {r*r}", f"({pstr(p*x + q)})(x + {r}) = {pstr(N1)}, ({pstr(s*x + t)})(x − {r}) = {pstr(N2)}, {c}(x² − {r*r}) = {pstr(N3)}", f"Numerator: {pstr(N1)} + ({pstr(N2)}) − ({pstr(N3)}) = {pstr(tot)}", f"a = {a}, b = {b}"],
          [f"Sign error: −{c}(x² − {r*r}) written as −{c}x² − {r*r*c}", "Adding the numerators and the denominators", "Not multiplying the whole of the −" + f"{c} by the denominator"], cw="Work out"))
    return out
U["Q22_U01"] = dict(type="algebra (combining algebraic fractions)", method="Common denominator x² − r², expand, subtract the whole third term, collect.", profile={"a": "integer", "b": "integer", "x² terms cancel": True}, gen=q22, orig="a = 4, b = 110")

# ---------- Q23 (a) sketch y = f(x + s) ----------
def q23a():
    out = []
    for (r1, r2, r3), s, nm in (((-1, 1, 3), 3, "f"), (((-2, 1, 2)), 1, "f"), ((-1, 1, 3), 2, "f")):
        c0 = (0 - r1)*(0 - r2)*(0 - r3); nr = tuple(r - s for r in (r1, r2, r3)); assert 0 < c0 <= 6 and all(-6 <= v <= 6 for v in nr) and nr != (-3, -1, 0)
        assert -6 <= -s <= 6 and abs((s - r1)*(s - r2)*(s - r3)) <= 5
        fv = (s - r1)*(s - r2)*(s - r3)
        pt = (-s, c0); rs = ", ".join(f"({v}, 0)".replace("(-", "(−") for v in nr)
        r_txt = ", ".join(f"({v}, 0)".replace("(-", "(−") for v in (r1, r2, r3))
        out.append(sh("new cubic and translation", f"The graph of y = f(x) is shown on the grid below.\n\n[Grid with x from −6 to 6 and y from −6 to 6. The graph of y = f(x) is a smooth cubic curve with positive x³ coefficient. It crosses the x axis at {r_txt} and crosses the y axis at (0, {c0}). It goes down to the bottom left and up to the top right.]\n\n(a) The graph of y = f(x + {s}) is a translation of the graph of y = f(x).\nWrite down the coordinates of the points where the graph of y = f(x + {s}) crosses the x axis and the coordinates of the point where it crosses the y axis.\n\n(1)", f"The graph of y = f(x) translated {s} units to the left: crossing the x axis at {rs} and the y axis at (0, {fv})".replace("(-", "(−"),
          ms(("B1", f"for all three x axis crossings {rs} and the y axis crossing (0, {fv}) correct", "Accept the points given as x = values with y = 0")),
          [f"f(x + {s}) is a translation of {s} units to the left, vector ({-s}, 0)", f"Subtract {s} from every x coordinate: {r_txt} → {rs}", f"The y axis crossing of y = f(x + {s}) is f({s}) = {fv}, so (0, {fv})"],
          [f"Translating {s} units to the right (sketching f(x − {s}))", f"Translating {s} units up (sketching f(x) + {s})", "Moving the curve the wrong distance"], figures=[{"type": "cubic_graph", "roots": [r1, r2, r3], "y_intercept": c0, "x_range": [-6, 6], "y_range": [-6, 6]}], cw="Sketch"))
    return out
U["Q23_U01"] = dict(type="graphs (transformation f(x + a), key points)", method="Translate the graph a units to the left.", profile={"shift": "positive integer, to the left", "answer": "coordinates of the crossing points"}, gen=q23a, orig="Sketch with roots at (−3, 0), (−1, 0), (0, 0)")

# ---------- Q23 (b) reflection equation ----------
def q23b():
    out = []
    # (function letter, A description, B description, answer, mirror): original answer is y = -g(x), so S2 (x axis) uses a different function letter
    cases = (
        ("g", "a U-shaped curve with its minimum at (2, −1), crossing the x axis at (1, 0) and (3, 0) and the y axis at (0, 3)", "a U-shaped curve with its minimum at (−2, −1), crossing the x axis at (−3, 0) and (−1, 0) and the y axis at (0, 3)", "y = g(−x)", "y axis"),
        ("h", "a curve that touches the x axis at (2, 0), crosses the x axis at (0, 0), and passes through (1, 1) and (3, 3)", "a curve that touches the x axis at (−2, 0), crosses the x axis at (0, 0), and passes through (−1, 1) and (−3, 3)", "y = h(−x)", "y axis"),
        ("k", "an increasing curve that passes through (0, 1), (1, 2) and (2, 4), and gets very close to the negative x axis on the left", "a decreasing curve that passes through (0, 1), (−1, 2) and (−2, 4), and gets very close to the positive x axis on the right", "y = k(−x)", "y axis"))
    for fn, Ad, Bd, ans, mir in cases:
        alt = "g(−x)" if mir == "y axis" else "−g(x)"
        alt = alt.replace("g", fn)
        out.append(sh("new curve and mirror line", f"[Diagram: two graphs, A and B, drawn on the same pair of axes.]\n\nGraph A is {Ad}.\nGraph B is {Bd}.\n\nGraph A has been reflected to give graph B.\nThe equation of graph A is y = {fn}(x)\n\nWrite down an equation of graph B.\n\n(1)", ans,
          ms(("B1", f"for {ans} oe", f"Accept the equivalent form {alt.replace('−x', '−x') if mir == 'y axis' else '−y = ' + fn + '(x)'}")),
          ["Compare the points on A and B: " + ("every x coordinate has changed sign, the y coordinate is the same" if mir == "y axis" else "every y coordinate has changed sign, the x coordinate is the same"), f"A reflection in the {mir} gives " + (f"y = {fn}(−x)" if mir == "y axis" else f"y = −{fn}(x)")],
          [("Writing y = −" + fn + "(x) (reflection in the x axis)") if mir == "y axis" else ("Writing y = " + fn + "(−x) (reflection in the y axis)"), "Writing y = " + fn + "(x) + c or y = " + fn + "(x − c)"], figures=[{"type": "two_curves", "A": Ad, "B": Bd}], cw="Write down"))
    return out
U["Q23_U02"] = dict(type="graphs (equation of a reflected graph)", method="Identify the mirror line from the points and write the matching function transformation.", profile={"answer": "y = g(−x)"}, gen=q23b, orig="y = −g(x)")

# ---------- Q24 vector proof ----------
def q24():
    out = []
    a_, b_ = sp.symbols("a b")
    for fe, ed, cd, lam in ((1, 1, 3, 2), (1, 1, 4, 3), (2, 3, 6, 2)):
        FE, ED, CD = fe*a_, ed*b_, cd*a_
        CE = sp.expand(CD - ED); EP = sp.expand(lam*CE); CP = sp.expand(CE + EP); CF = sp.expand(CE - FE); DP = sp.expand(-ED + EP)
        k = sp.simplify(DP/CF); assert k.is_number and k != 0 and (k != 2 or lam != 1) and lam != 1
        t = lambda e_: str(sp.factor(e_)).replace("**", "^").replace("*", "")
        def fmt(e_):
            e_ = sp.expand(e_); ca, cb = e_.coeff(a_), e_.coeff(b_)
            parts = []
            for cc, nm in ((ca, "a"), (cb, "b")):
                if cc == 0: continue
                s_ = (str(abs(cc)) if abs(cc) != 1 else "") + nm
                parts.append(("−" if cc < 0 else "") + s_ if not parts else (" − " if cc < 0 else " + ") + s_)
            return "".join(parts)
        ratio_txt = f"{lam}CE" if lam != 1 else "CE"
        out.append(sh("new vectors and ratio", f"[Diagram: CDEF is a quadrilateral. C and D are the top two vertices and F and E the bottom two, with CD parallel to FE. D is above and to the right of E, and F is below and to the right of C.]\n\nCDEF is a quadrilateral.\n\n→FE = {fmt(FE)}     →ED = {fmt(ED)}     →CD = {fmt(CD)}\n\nThe point P is such that CEP is a straight line and that EP = {ratio_txt}\n\nUse a vector method to prove that CF is parallel to DP.\n\n(Total for Question 24 is 4 marks)",
          f"→CE = {fmt(CE)}, →CF = {fmt(CF)}, →EP = {fmt(EP)}, →DP = {fmt(DP)} = {k}({fmt(CF)}) = {k}→CF, so CF is parallel to DP",
          ms(("C1", f"for →CE = {fmt(CE)} oe"), ("C1", f"for →EP = {ratio_txt} = {fmt(EP)} oe, or for →CP = {fmt(CP)} oe"), ("C1", f"for →CF = {fmt(CF)} oe, or →DP = {fmt(DP)} oe"),
             ("C1", f"for →CF = {fmt(CF)} and →DP = {fmt(DP)} (or {k}({fmt(CF)})) leading to a conclusion that CF and DP are parallel because one is a multiple of the other", "For the first 3 marks, expressions may not be simplified")),
          [f"→CE = →CD + →DE = {fmt(CD)} − ({fmt(ED)}) = {fmt(CE)}", f"→EP = {lam} × →CE = {fmt(EP)}", f"→CF = →CE + →EF = {fmt(CE)} − ({fmt(FE)}) = {fmt(CF)}", f"→DP = →DE + →EP = −({fmt(ED)}) + {fmt(EP)} = {fmt(DP)} = {k}→CF", "Multiples of the same vector: parallel"],
          ["Using →DE = b instead of −b", "Getting →EF wrong sign when finding →CF", "Not stating the conclusion that DP is a multiple of CF", "Not showing that the vectors are multiples of each other"], cw="Prove"))
        assert all(kk == k for kk in [k]) and fmt(CF) != "a − b"
    return out
U["Q24_U01"] = dict(type="vectors (geometric proof of parallel lines)", method="Build →CE, →CF and →DP from the given vectors and show one is a multiple of the other.", profile={"vectors": "linear in a and b with a negative b", "answer": "proof"}, gen=q24, orig="Proof (DP = 2CF)")

# ---------- Q25 pyramid density ----------
def q25():
    out = []
    for m1, d1, m2, dav, nm in ((F("118.4"), F("3.2"), F("1104.6"), F("5.2"), "A"), (F("87.5"), F("3.5"), F("1245.0"), F("6.2"), "B"), (F("146.4"), F("2.4"), F("1383.6"), F("6.8"), "C")):
        V1 = m1/d1; M = m1 + m2; V = M/dav; pc = V1/V*100; Vb = V - V1; d2 = m2/Vb
        fr = float(pc)*10 - floor(float(pc)*10); assert 0.1 < fr < 0.4 or 0.6 < fr < 0.9
        assert d1 < dav < d2 and 5 < float(pc) < 40 and float(V1) == int(V1) and f"{float(pc):.1f}" != "14.1"
        q1 = lambda v: f"{float(v):.1f}"
        ans = f"{float(pc):.1f}"; hi = f"{float(ans) + 0.1:.1f}"
        out.append(sh("new masses and densities", f"[Diagram: a square-based pyramid {nm} is cut by a plane parallel to its base into two parts, a smaller pyramid at the top and a bottom part.]\n\nThe pyramid {nm} is formed from two parts made of different materials.\n\nThe top part of {nm} has a mass of {q1(m1)} g and is made from material with a density of {q1(d1)} g/cm³\nThe bottom part of {nm} has a mass of {q1(m2)} g\nThe average density of {nm} is {q1(dav)} g/cm³\n\nCalculate the volume of the top part of {nm} as a percentage of the total volume of {nm}.\nGive your answer correct to 1 decimal place.\nYou must show all your working.\n\n(Total for Question 25 is 5 marks)", f"{ans}%",
          ms(("P1", f"for a process to find the volume of the top, eg {q1(m1)} ÷ {q1(d1)} (= {V1})", "Values can be truncated or rounded"), ("P1", f"for finding the total mass of {nm}, eg {q1(m1)} + {q1(m2)} (= {q1(M)})"),
             ("P1", f"for finding the total volume of {nm}, eg {q1(M)} ÷ {q1(dav)} (= {float(V):.4f})"), ("P1 (dep P2)", f"for \"{V1}\"/[total volume] × 100", "For this mark, [total volume] does not have to come from a correct process but is the value that the student believes is the total volume"),
             ("A1", f"for answer in the range {ans} to {hi}")),
          [f"Volume of top = {q1(m1)} ÷ {q1(d1)} = {V1} cm³", f"Total mass = {q1(m1)} + {q1(m2)} = {q1(M)} g", f"Total volume = {q1(M)} ÷ {q1(dav)} = {float(V):.1f} cm³", f"Percentage = {V1} ÷ {float(V):.2f} × 100 = {ans}%"],
          ["Using the average density to find the volume of the bottom part", "Dividing mass by density the wrong way round", "Not adding both masses before finding the total volume", "Finding the top as a percentage of the bottom part"], cw="Calculate"))
    return out
U["Q25_U01"] = dict(type="mass, density and volume (percentage)", method="V = m ÷ d for the top, total V from total mass ÷ average density, then a percentage.", profile={"givens": "1 d.p. masses and densities", "answer": "1 d.p. percentage"}, gen=q25, orig="14.1%")

# ---------- Q26 regular heptagon, diagonal from triangle area ----------
def q26():
    out = []
    for lab, area in (("PQRSTUV", 45), ("KLMNOPQ", 24), ("HJKLMNO", 52)):
        th = 900/7; a = sqrt(2*area/sin(radians(th))); gb = 2*a*sin(radians(th/2))
        assert abs(sqrt(2*round(a, 2)**2 - 2*round(a, 2)**2*cos(radians(th))) - gb) < 0.01 and s3(gb) != "15.8" and abs(gb - 2*a*cos(radians(180 - th)/2)*1) < 1e-9
        v = lab; apex, nb1, nb2 = v[0], v[1], v[-1]
        out.append(sh("new area and vertex labels", f"[Diagram: a regular heptagon {v}, with its vertices labelled in order round the shape. The diagonal {nb2}{nb1} is drawn, joining the two vertices next to {apex}, to make the triangle {apex}{nb1}{nb2}.]\n\n{v} is a regular heptagon.\n\nThe area of triangle {apex}{nb1}{nb2} is {area} cm²\n\nCalculate the length of {nb2}{nb1}.\nGive your answer correct to 3 significant figures.\nYou must show all your working.\n\n(Total for Question 26 is 5 marks)", f"{s3(gb)} cm",
          ms(("P1", f"starts the process by finding an angle, eg exterior angle = 360 ÷ 7 (= 51.42...) or interior angle = 900/7 (= 128.57...) or 180 − (360 ÷ 7)", "Accept values to 3 figures rounded or truncated"),
             ("P1", f"start of process to find the length of a side using area, eg ½ × {apex}{nb1} × {apex}{nb2} × sin {nb1}{apex}{nb2} = {area} oe, or ½ × x × x × sin [128.5...] = {area}", "[128.5...] does not have to come from a correct process but is the value the student believes is the interior angle"),
             ("P1", f"for a process to find the length of a side of the heptagon, eg √(2 × {area} ÷ sin \"128.5...\") (= {a:.2f})"),
             ("P1", f"for a complete process to find {nb2}{nb1}, eg √({a:.2f}² + {a:.2f}² − 2 × {a:.2f}² × cos \"128.5...\") or 2 × {a:.2f} × sin \"64.2...\" oe"),
             ("A1", f"for answer in the range {gb - 0.05:.1f} to {gb + 0.05:.1f}")),
          ["Interior angle = 900° ÷ 7 = 128.57...°", f"½ × x² × sin 128.57...° = {area} gives x = {a:.2f} cm", f"{nb2}{nb1}² = x² + x² − 2x² cos 128.57...°", f"{nb2}{nb1} = {gb:.2f}, so {s3(gb)} cm"],
          ["Using 360 ÷ 7 as the interior angle", "Using ½ × base × height with the wrong height", "Using the area as a side length", "Rounding the angle too early"], cw="Calculate"))
    return out
U["Q26_U01"] = dict(type="geometry (regular polygon, area of triangle, cosine rule)", method="Interior angle, area formula for the side, cosine rule for the diagonal.", profile={"givens": "integer area", "answer": "3 s.f."}, gen=q26, orig="15.8")
