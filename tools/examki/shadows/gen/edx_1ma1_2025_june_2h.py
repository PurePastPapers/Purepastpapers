"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2025 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2025_JUNE_2H"
U = {}; SKIP = {}
pf_str = lambda n: " × ".join((f"{p}^{e}" if e > 1 else str(p)) for p, e in sp.factorint(n).items())
pf_long = lambda n: ", ".join(str(p) for p, e in sp.factorint(n).items() for _ in range(e))
def r1(x, dp): return round(x + 1e-12, dp)

# ---------- Q01 prime factors, LCM ----------
def q01a():
    out = []
    for n in (375, 162, 392):
        out.append(sh("new number", f"(a) Write {n} as a product of its prime factors.\n\n(2)", pf_str(n),
          ms(("M1", f"for a complete method to find prime factors; could be shown on a complete factor tree with no more than one arithmetic error or by division by prime factors with no more than one error, or for {pf_long(n)}", "Condone the inclusion of 1s for this mark"),
             ("A1", f"accept {' × '.join(pf_long(n).split(', '))}")),
          [f"Divide {n} by primes repeatedly", f"{n} = {pf_str(n)}"], ["Listing the primes without multiplying signs or index form", "Including 1 as a prime factor", "Stopping at a composite factor"]))
    return out
def q01b():
    out = []
    for a, b in ((24, 36), (18, 45), (28, 42)):
        l = a * b // math.gcd(a, b); assert l != 150
        out.append(sh("new numbers", f"(b) Find the lowest common multiple (LCM) of {a} and {b}\n\n(2)", str(l),
          ms(("M1", f"for at least 3 multiples of both {a} and {b} (can include {a} and {b}), or the prime factors of {a} ({pf_long(a)}) and {b} ({pf_long(b)}) with no more than 1 arithmetic error, or for a different common multiple, eg {2*l}", "Condone the inclusion of 1s for this mark"),
             ("A1", f"{l} oe")),
          [f"{a} = {pf_str(a)}, {b} = {pf_str(b)}", f"LCM = {pf_str(l)} = {l}"], ["Giving the HCF instead", f"Giving {a}×{b} = {a*b} (a common multiple but not the lowest)"]))
    return out
U["Q01_U01"] = dict(type="maths calculation (prime factors)", method="Factor tree, then write in index form.", profile={"answer": "product of primes with an index"}, gen=q01a, orig="2 × 5^3")
U["Q01_U02"] = dict(type="maths calculation (LCM)", method="List multiples or use prime factors.", profile={"givens": "two 2-digit integers", "answer": "3-digit or 2-digit integer"}, gen=q01b, orig="150")

# ---------- Q02 share in a 3-part ratio ----------
def q02():
    out = []
    for names, tot, r in ((("Amir", "Beth", "Cara"), 8400, (3, 4, 5)), (("Dev", "Ella", "Finn"), 7200, (1, 3, 5)), (("Gus", "Hana", "Ivo"), 9100, (2, 5, 6))):
        s = sum(r); u = tot // s; assert u * s == tot
        sh_ = [u * k for k in r]; rev = [u * k for k in reversed(r)]
        out.append(sh("new amount and ratio", f"{names[0]}, {names[1]} and {names[2]} share £{tot} in the ratio {r[0]} : {r[1]} : {r[2]}\n\nWork out how much money each person receives.\n\n(Total for Question 2 is 3 marks)",
          ", ".join(f"{n} £{v}" for n, v in zip(names, sh_)),
          ms(("M1", f"for beginning to work with ratio, eg {tot} ÷ ({' + '.join(map(str, r))}) (= {u}) or one accurate value correctly assigned", "Award M0 for a correct value assigned to an incorrect person"),
             ("M1", f"for full method to find the value for two people, eg two of \"{u}\" × {r[0]} (= {sh_[0]}), \"{u}\" × {r[1]} (= {sh_[1]}), \"{u}\" × {r[2]} (= {sh_[2]})"),
             ("A1", f"for {names[0]} (£){sh_[0]}, {names[1]} (£){sh_[1]}, {names[2]} (£){sh_[2]}", f"If M1M0, award SCB2 for {names[0]} (£){rev[0]}, {names[1]} (£){rev[1]}, {names[2]} (£){rev[2]}")),
          [f"Total parts = {s}", f"One part = {tot} ÷ {s} = {u}", "Multiply by each share"], ["Dividing by the number of people (3) instead of total parts", "Assigning values to the wrong people", f"Dividing {tot} by each ratio number"]))
    return out
U["Q02_U01"] = dict(type="maths calculation (ratio)", method="Divide by total parts, multiply by each share.", profile={"givens": "4-digit total, 3-part ratio", "answer": "4-digit whole pounds"}, gen=q02, orig="1380, 2070, 3450")

# ---------- Q03 triangle minus circle, bags ----------
def q03():
    out = []
    for name, b, h, d, cov in (("Leila", 18, 12, 6, 12.5), ("Tomas", 20, 15, 8, 7.5), ("Priya", 14, 16, 6, 9.5)):
        # circle must fit inside the isosceles triangle: inradius >= d/2
        side = math.hypot(b / 2, h); r_in = (b * h / 2) / ((2 * side + b) / 2); assert r_in >= d / 2
        tri = b * h / 2; circ = math.pi * (d / 2) ** 2; sh_a = tri - circ; bags = math.ceil(sh_a / cov)
        assert sh_a / cov % 1 > 0 and bags != 6
        out.append(sh("new garden dimensions and coverage", f"Here is a plan of part of {name}'s garden.\n\nThere is a circle inside a triangle.\nThe circle has a diameter of {d} m.\n\n[Figure: triangle with circle]\n\n{name} will cover the shaded area with gravel.\n\nGravel is sold in bags.\nEach bag of gravel covers an area of {cov} m²\n\n(a) Work out the number of bags of gravel {name} will need.\n\n(4)", str(bags),
          ms(("P1", f"for a process to find a relevant area, eg {b} × {h} ÷ 2 (= {dec(tri)}) or π × ({fs(F(d, 2))})² (= {circ:.1f}...)"),
             ("P1", f"for a process to find the shaded area, eg \"{dec(tri)}\" − \"{circ:.1f}...\" (= {sh_a:.2f}...)"),
             ("P1", f"for a complete process to find the number of bags required for a full or partial area, eg \"{sh_a:.2f}...\" ÷ {cov} (= {sh_a/cov:.2f}...) or uses {cov} in a build up method to exceed [area]", "[area] can be any area but cannot be a length"),
             ("A1", "cao")),
          [f"Triangle = ½ × {b} × {h} = {dec(tri)}", f"Circle = π × {d/2:g}² = {circ:.2f}", f"Shaded = {sh_a:.2f}", f"{sh_a:.2f} ÷ {cov} = {sh_a/cov:.2f} → {bags} bags"],
          ["Using the diameter as the radius (examiner report)", "Forgetting to halve for the triangle area", "Rounding the number of bags down"],
          figures=[{"type": "geometry_diagram", "description": f"Isosceles triangle, base {b} m, perpendicular height {h} m, shaded, with an unshaded circle of diameter {d} m inside it", "length_labels": {"base": f"{b} m", "height": f"{h} m", "circle diameter": f"{d} m"}}]))
    return out
U["Q03_U01"] = dict(type="geometry with a diagram (area, problem solving)", method="Triangle − circle, divide by coverage, round up.", profile={"givens": "integer lengths, coverage to 1 d.p.", "answer": "whole number of bags (rounded up)"}, gen=q03, orig="6")

Q03B = {"Leila": 11, "Tomas": 7.2, "Priya": 8}
def q03b():
    out = []
    for name, b, h, d, cov in (("Leila", 18, 12, 6, 12.5), ("Tomas", 20, 15, 8, 7.5), ("Priya", 14, 16, 6, 9.5)):
        a = b * h / 2 - math.pi * (d / 2) ** 2; old = math.ceil(a / cov); nc = Q03B[name]; new = math.ceil(a / nc)
        same = new == old
        ans = (f"No change: still needs {old} bags ({a:.2f} ÷ {nc} = {a/nc:.2f}...)" if same else f"More bags needed: {new} instead of {old}")
        out.append(sh("flipped: no change" if same else "new coverage", f"(Garden as in part (a): {b} m by {h} m triangle, circle diameter {d} m, bags cover {cov} m²; answer to (a) {old} bags.)\n\n{name} finds that each bag of gravel only covers an area of {nc} m²\n\n(b) How does this affect your answer to part (a)?\n\n(1)", ans,
          ms(("C1", "for a valid statement relating to effect on number of bags needed", ("Acceptable: there is no change, supported by calculation, eg " + f"{a:.2f} ÷ {nc} = {a/nc:.2f} so still {old}") if same else f"Acceptable: will need more bags; will now need {new} bags; he won't have enough", "Not acceptable: will cover less area; needs to change the number of bags; " + ("will need more bags" if same else "there is no change (unsupported)"))),
          [f"Shaded area = {a:.2f} m²", f"{a:.2f} ÷ {nc} = {a/nc:.2f} → {new} bags", "Compare with part (a)"], ["Saying 'more bags' without checking", "Saying 'covers less area' (not about the number of bags)"], cw="How does this affect"))
    assert sum(1 for o in out if o["variation"].startswith("flipped")) == 1
    return out
U["Q03_U02"] = dict(type="maths reasoning (effect of a changed assumption)", method="Recalculate with the new coverage and compare.", profile={"answer": "statement (more bags / no change)"}, gen=q03b, orig="needs more bags")

# ---------- Q04 locus mistake ----------
def q04():
    out = []
    for name, r, kind, wrong, right in (
        ("Owen", 3, "at least", "inside the circle of radius 3 cm", "outside (or on) the circle"),
        ("Kemi", 2, "less than", "outside the circle of radius 2 cm", "inside the circle"),
        ("Jas", 4, "at least", "inside the circle of radius 4 cm", "outside (or on) the circle")):
        out.append(sh(f"new radius; '{kind}' wording", f"The point C is shown on a centimetre grid.\n\n[Figure: grid with shaded region]\n\nA point P is {kind} {r} cm from the point C.\n{name} is asked to shade the region where point P could be.\n\nTheir answer is shown on the grid.\n\nExplain the mistake {name} has made.\n\n(Total for Question 4 is 1 mark)",
          f"They shaded {wrong}; P should be {right}.",
          ms(("C1", "for valid explanation identifying mistake", f"Acceptable: shaded on the wrong side of the circle; shaded {wrong.split(' the')[0]} the circle but should be {right}; shaded where P can't be", "Not acceptable: shading is wrong; region is in the wrong place; shaded a circle not a square")),
          [f"'{kind} {r} cm' means {right}", "Compare with what was shaded"], ["Saying only that 'the shading is wrong'", "Commenting on the shape (circle vs square)"],
          figures=[{"type": "locus_grid", "grid_cm": 2 * r + 3, "centre": "C at grid centre", "circle_radius_cm": r, "shaded": wrong}], cw="Explain"))
    return out
U["Q04_U01"] = dict(type="maths reasoning (loci)", method="Decide whether the locus is inside or outside the circle.", profile={"answer": "explanation"}, gen=q04, orig="Shaded inside, should be outside")

# ---------- Q05 reverse fraction decrease ----------
def q05():
    out = []
    for item, fr, now, unit in (("carrots", F(1, 4), 9000, "tonnes"), ("apples", F(2, 5), 4800, "tonnes"), ("wheat", F(1, 6), 7500, "tonnes")):
        last = F(now) / (1 - fr); assert last.denominator == 1 and last != 10000
        out.append(sh("new fraction and amount", f"This year the total weight of {item} grown on a farm is {fs(fr)} less than last year.\n\nThis year the total weight of {item} grown is {now} {unit}.\n\nWork out the total weight of {item} grown last year.\n\n(Total for Question 5 is 3 marks)", f"{last} {unit}",
          ms(("M1", f"for recognising {now} is {fs(1-fr)}, eg {now} ÷ {(1-fr).numerator} (= {F(now, (1-fr).numerator)}) or {fs(1-fr)}x = {now}"),
             ("M1", f"for a complete method, eg \"{F(now, (1-fr).numerator)}\" × {(1-fr).denominator} or {now} × {fs(1/(1-fr))}"), ("A1", "cao")),
          [f"This year = {fs(1-fr)} of last year", f"Last year = {now} ÷ {fs(1-fr)} = {last}"], [f"Adding {fs(fr)} of {now} to {now} (gives {now + now*fr})", f"Finding {fs(fr)} of {now} only"]))
    return out
U["Q05_U01"] = dict(type="maths calculation (reverse fractions)", method="This year is (1 − fraction) of last year; divide.", profile={"givens": "unit or simple fraction, 4-digit whole number", "answer": "whole number"}, gen=q05, orig="10000")

# ---------- Q06 means in a ratio ----------
def q06():
    out = []
    specs = (([312, 450, 198, 160, 230], [610, 480, None, 520, 215, 250], (2, 3)),
             ([148, 225, 307, 240], [410, None, 380, 125, 175], (5, 6)),
             ([520, 610, 470, 400], [240, 300, None, 260, 330, 280], (5, 3)))
    for A, B, (p, q) in specs:
        mA = F(sum(A), len(A)); mB = mA / p * q; tB = mB * len(B); x = tB - sum(b for b in B if b is not None)
        assert mA.denominator == 1 and mB.denominator == 1 and x.denominator == 1 and x > 0 and x != 370
        Bs = "    ".join("x" if b is None else str(b) for b in B)
        known = sum(b for b in B if b is not None)
        out.append(sh("new lists and ratio", f"Here are two lists of numbers.\n\nList A    {'    '.join(map(str, A))}\n\nList B    {Bs}\n\nmean of list A : mean of list B = {p} : {q}\n\nWork out the value of x.\n\n(Total for Question 6 is 5 marks)", str(x),
          ms(("P1", f"for finding the mean of list A, eg ({' + '.join(map(str, A))}) ÷ {len(A)} (= {mA}) OR an expression for the mean of list B, eg ({known} + x) ÷ {len(B)}"),
             ("P1", f"for beginning to work with ratio, eg \"{mA}\" ÷ {p} (= {mA/p})"),
             ("P1", f"for completing the work with ratio, eg \"{mA/p}\" × {q} (= {mB}) OR forms a suitable equation, eg \"{mA}\" × {q} = {p} × ({known} + x)/{len(B)}"),
             ("P1", f"for working with mean of list B, eg \"{mB}\" × {len(B)} (= {tB}) OR process to remove brackets and denominator"),
             ("A1", "cao")),
          [f"Mean A = {mA}", f"Mean B = {mA} ÷ {p} × {q} = {mB}", f"Total B = {mB} × {len(B)} = {tB}", f"x = {tB} − {known} = {x}"],
          ["Applying the ratio the wrong way round", f"Dividing by {len(B)-1} (forgetting x is one of the values)", "Using totals instead of means in the ratio"]))
    return out
U["Q06_U01"] = dict(type="statistics (mean and ratio problem)", method="Mean A → mean B via ratio → total B → subtract known values.", profile={"givens": "3-digit integers", "answer": "3-digit integer"}, gen=q06, orig="370")

# ---------- Q07 tan ----------
def q07():
    out = []
    for opp, adj, ab, bc in ((9, 5, "9 cm", "5 cm"), (3, 8, "3 cm", "8 cm"), (11, 6, "11 cm", "6 cm")):
        x = math.degrees(math.atan(opp / adj)); ans = r1(x, 1); assert ans != 60.3
        out.append(sh("new side lengths", f"ABC is a right-angled triangle.\n\n[Figure: triangle ABC]\n\nAB = {ab}, BC = {bc}, angle ABC = 90°.\n\nWork out the size of the angle marked x° (angle BCA).\nGive your answer correct to 1 decimal place.\n\n(Total for Question 7 is 2 marks)", f"{ans:.1f}",
          ms(("M1", f"for tan x = {opp}/{adj} oe or a complete alternative method using Pythagoras and sin or cos"), ("A1", f"for answer in the range {ans-0.1:.1f} to {ans+0.12:.2f}")),
          [f"Opposite to x = AB = {opp}, adjacent = BC = {adj}", f"x = tan⁻¹({opp}/{adj}) = {x:.3f}...", f"= {ans:.1f}°"],
          ["Using tan x = adjacent/opposite", "Calculator in radians", "Using sin or cos with the wrong sides"],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "points": {"A": [0, bc], "B": [opp, bc], "C": [opp, 0]}, "right_angle_at": "B", "length_labels": {"AB": ab, "BC": bc}, "angle_labels": {"C": "x°"}}]))
    return out
U["Q07_U01"] = dict(type="geometry with a diagram (trigonometry)", method="Identify opposite/adjacent, inverse tan.", profile={"givens": "integer sides", "answer": "angle to 1 d.p."}, gen=q07, orig="60.3")

# ---------- Q08 density ----------
def q08():
    out = []
    for item, dens, vol, maxkg in (("Copper bars", 9, 800, 360), ("Concrete blocks", 2.5, 6000, 450), ("Aluminium sheets", 2.7, 2000, 216)):
        m = dens * vol; n = maxkg * 1000 / m; assert abs(n - round(n)) < 1e-9 and round(n) != 25
        out.append(sh("new material, volume and limit", f"{item} are made with density {dec(dens)} g/cm³\nEach one has a volume of {vol} cm³\n\nThe maximum mass that can be put on a trolley is {maxkg} kg.\n\nWork out the greatest number of {item.split()[1]} that can be put on the trolley.\n\n(Total for Question 8 is 3 marks)", str(round(n)),
          ms(("P1", f"for working with density, eg {dec(dens)} × {vol} (= {dec(m)})", "P marks can be awarded in either order"),
             ("P1", f"for a conversion, eg \"{dec(m)}\" ÷ 1000 (= {dec(m/1000)}) or {maxkg} × 1000 (= {maxkg*1000})"), ("A1", "cao")),
          [f"Mass of one = {dec(dens)} × {vol} = {dec(m)} g = {dec(m/1000)} kg", f"{maxkg} ÷ {dec(m/1000)} = {round(n)}"], ["Not converting kg to g", "Dividing density by volume"]))
    return out
U["Q08_U01"] = dict(type="maths calculation (density, units)", method="Mass = density × volume, convert units, divide.", profile={"givens": "density (integer or 1 d.p.), integer volume, integer kg", "answer": "whole number (exact division)"}, gen=q08, orig="25")

# ---------- Q09 indices a + bx^n ----------
def q09():
    out = []
    x = sp.symbols("x")
    for k, e1, p, q, e2 in ((5, -1, 2, -1, 3), (2, -2, 3, -1, 4), (4, -1, 6, -1, 3)):
        # expression k x^e1 (p x^? ...) -> designed so result a + b x^n
        expr = k * x**e1 * (p * x**(-e1) + q * x**e2)
        res = sp.expand(expr); a = res.subs(x, 0) if True else 0
        terms = sp.Add.make_args(res); const = [t for t in terms if t.is_number][0]; var = [t for t in terms if not t.is_number][0]
        b, n = var.as_coeff_exponent(x); assert (const, b, n) != (12, -3, 2)
        inner = f"{p}x{'' if -e1 == 1 else sp.pretty(-e1)} " if False else None
        ins = f"{p}{'x' if -e1 == 1 else 'x' + ('²' if -e1 == 2 else '')} {'+' if q > 0 else '−'} {'' if abs(q) == 1 else abs(q)}x{ {3: '³', 4: '⁴'}[e2] }"
        pre = f"{k}x{ {-1: '⁻¹', -2: '⁻²'}[e1] }"
        out.append(sh("new expression", f"Write {pre}({ins}) in the form a + bxⁿ where a, b and n are integers.\n\n(Total for Question 9 is 2 marks)", f"a = {const}, b = {b}, n = {n}",
          ms(("B2", "all correct", f"{const} {'+' if b > 0 else '−'} {abs(b)}x^{n} seen in working space gets B2 unless contradicted"), ("B1", "for one or two correct")),
          [f"{pre} × {ins.split(' ')[0]} = {const}", f"{pre} × {'' if q>0 else '−'}{ins.split(' ', 2)[2]} = {b}x^{n}"], ["Adding indices wrongly with the negative power", "Multiplying only the first term"]))
    return out
U["Q09_U01"] = dict(type="algebra (index laws)", method="Expand using x^a × x^b = x^(a+b).", profile={"answer": "integers incl. negative b"}, gen=q09, orig="12, -3, 2")

# ---------- Q10 linear equation with fraction ----------
def q10():
    out = []
    for a, d, k in ((13, 3, 3), (21, 2, 2), (8, 5, 3)):
        # (a − x)/d = kx  → a = (kd + 1)x
        xv = F(a, k * d + 1); assert not is_int(xv) and terminates(xv) and xv != F(7, 5)
        out.append(sh("new numbers", f"Solve  ({a} − x)/{d} = {k}x\n\n(Total for Question 10 is 2 marks)", dec(xv),
          ms(("M1", f"for a correct first step, eg ({a} − x)/{d} × {d} = {k}x × {d}", f"Only award M1 when you see {a} − x = {k*d}x"), ("A1", f"oe, eg {a}/{k*d+1}")),
          [f"{a} − x = {k*d}x", f"{a} = {k*d+1}x", f"x = {dec(xv)}"], [f"Multiplying only one side by {d}", f"Getting {k*d-1}x (sign error)"]))
    return out
U["Q10_U01"] = dict(type="algebra (linear equations)", method="Multiply by the denominator, collect x terms.", profile={"givens": "integers", "answer": "terminating decimal"}, gen=q10, orig="1.4")

# ---------- Q11 tree diagram ----------
Q11P = (("Jack", "Mia", "driving test", F(7, 10), F(65, 100)), ("Noor", "Leo", "exam", F(9, 10), F(55, 100)), ("Sami", "Zara", "audition", F(6, 10), F(95, 100)))
def q11_stem(i):
    a, b, ev, pa, pb = Q11P[i]
    return a, b, ev, pa, pb, f"{a} and {b} each do {"an" if ev[0] in "aeiou" else "a"} {ev}.\n\nThe probability that {a} will pass is {dec(pa)}\nThe probability that {b} will pass is {dec(pb)}\n\n"
def q11a():
    out = []
    for i in range(3):
        a, b, ev, pa, pb, st = q11_stem(i)
        out.append(sh("new people and probabilities", st + "(a) Complete the probability tree diagram.\n\n[Figure: tree diagram]\n\n(2)", f"{a} fail {dec(1-pa)}; {b} fail {dec(1-pb)}; lower branches {dec(pb)}, {dec(1-pb)}",
          ms(("B2", "all placed correctly"), ("B1", "for 2 or 3 placed correctly")), ["Branches from each point sum to 1", f"{b}'s probabilities do not depend on {a}"], ["Not repeating the second-stage probabilities on the lower branches"],
          figures=[{"type": "tree_diagram", "levels": [a, b], "given": {f"{a} pass": dec(pa), f"{b} pass (after pass)": dec(pb)}, "blanks": [f"{a} fail", f"{b} fail (after pass)", f"{b} pass (after fail)", f"{b} fail (after fail)"]}]))
    return out
def q11b():
    out = []
    for i in range(3):
        a, b, ev, pa, pb, st = q11_stem(i)
        one = pa * (1 - pb) + (1 - pa) * pb; assert one != F(29, 100)
        out.append(sh("same as (a)", st + f"(b) Work out the probability that only one of {a} and {b} will pass.\n\n(3)", dec(one),
          ms(("M1", f"for one correct product, eg {dec(pa)} × {dec(1-pb)} (= {dec(pa*(1-pb))}) or {dec(1-pa)} × {dec(pb)} (= {dec((1-pa)*pb)})", "ft their tree diagram"),
             ("M1", f"for a complete method, eg {dec(pa)} × {dec(1-pb)} + {dec(1-pa)} × {dec(pb)}"), ("A1", f"for {dec(one)} oe")),
          [f"P(pass, fail) = {dec(pa*(1-pb))}", f"P(fail, pass) = {dec((1-pa)*pb)}", f"Add: {dec(one)}"], ["Only one product", "Adding instead of multiplying along branches"]))
    return out
U["Q11_U01"] = dict(type="statistics (tree diagrams)", method="Complementary probabilities on each branch.", profile={"givens": "1 and 2 d.p.", "answer": "decimals"}, gen=q11a, orig="0.2, 0.15, 0.85, 0.15")
U["Q11_U02"] = dict(type="statistics (tree diagrams)", method="Sum of two products.", profile={"answer": "2 d.p."}, gen=q11b, orig="0.29")

# ---------- Q12 box plot ----------
Q12P = (("runners", "Time (minutes)", 40, 18, 75, 29, 51, 36, 10, 80, "median", "Yes".startswith("N")),
        ("plants", "Height (cm)", 48, 12, 66, 25, 44, 31, 0, 70, "median", False),
        ("students", "Mark", 60, 14, 95, 42, 71, 58, 0, 100, "lowest", True))
def q12_stem(i):
    what, lab, n, lo, hi, lq, uq, med, a0, a1, _, _ = Q12P[i]
    return f"The table gives some information about the {lab.split(' (')[0].lower()}s of {n} {what}.\n\n| Lowest | {lo} |\n| Highest | {hi} |\n| Lower quartile | {lq} |\n| Upper quartile | {uq} |\n| Median | {med} |\n\n"
def q12a():
    out = []
    for i in range(3):
        what, lab, n, lo, hi, lq, uq, med, a0, a1, *_ = Q12P[i]
        out.append(sh("new data", q12_stem(i) + "(a) Draw a box plot to represent this information.\n\n[Figure: axis]\n\n(3)", f"Box plot: min {lo}, LQ {lq}, median {med}, UQ {uq}, max {hi}",
          ms(("B3", "for a fully correct box plot"), ("B2", "for 3 or 4 correctly plotted values including box and whiskers/tails"), ("B1", "for 2 correctly plotted values including box or whiskers/tails or 5 correct values plotted and no box or whiskers")),
          ["Box from LQ to UQ with a line at the median", "Whiskers to lowest and highest"], ["Misreading the axis scale", "Drawing whiskers to the quartiles"],
          figures=[{"type": "blank_axis", "label": lab, "min": a0, "max": a1, "major_step": 10, "minor_step": 1}]))
    return out
def q12b():
    out = []
    for i in range(3):
        what, lab, n, lo, hi, lq, uq, med, *_ = Q12P[i]
        assert n % 2 == 0 and n // 2 != 16
        out.append(sh("new data", q12_stem(i) + f"(b) Work out an estimate for the number of these {what} with a {lab.split(' (')[0].lower()} between {lq} and {uq}.\n\n(1)", str(n // 2),
          ms(("B1", "cao")), [f"Half the data lies between the quartiles: {n} ÷ 2 = {n//2}"], ["Giving the IQR instead", f"Giving {n}//4"]))
    return out
def q12c():
    out = []
    for i in range(3):
        what, lab, n, lo, hi, lq, uq, med, a0, a1, stat, yes = Q12P[i]
        q = lab.split(' (')[0].lower(); val = med if stat == "median" else lo
        claim = f"At least one of the {what} has a {q} of {val} because the {'median' if stat == 'median' else 'lowest ' + q} is {val}"
        if yes:
            ans = f"Yes, the lowest {q} is an actual value in the data, so one of the {what} must have {val}"
            sc = ms(("C1", f"Yes, with a reason, eg the lowest value is one of the data values"), )
        else:
            ans = f"No. There is an even number of {what} ({n}) so the median could be the mean of two middle values that are not {val}"
            sc = ms(("C1", "Acceptable examples: Not true as the median could be the average of two values; the median is not always one of the numbers in the data; there is an even amount so there are 2 in the middle that have a mean of " + str(val), "Not acceptable: 'Yes…'; 'because there is an even amount of numbers' with no further reason"))
        out.append(sh("flipped answer (Yes), lowest value" if yes else "new data, answer No", q12_stem(i) + f"Sam says,\n\"{claim}\"\n\n(c) Is Sam correct?\nGive a reason for your answer.\n\n(1)", ans, sc,
          ["Decide whether the statistic must be an actual data value"], ["Thinking the median is always a data value", "Answering with no reason"], cw="Give a reason"))
    return out
U["Q12_U01"] = dict(type="statistics (box plots)", method="Plot five-number summary.", profile={"answer": "drawing"}, gen=q12a, orig="drawn")
U["Q12_U02"] = dict(type="statistics (box plots)", method="Half the data lies in the IQR.", profile={"answer": "whole number"}, gen=q12b, orig="16")
U["Q12_U03"] = dict(type="maths reasoning (averages)", method="Is the statistic necessarily a data value?", profile={"answer": "Yes/No with reason"}, gen=q12c, orig="No")

# ---------- Q13 expand three brackets ----------
def q13():
    out = []; x = sp.symbols("x")
    for f in ((3*x - 2, x + 4, x - 1), (2*x + 5, x - 3, x + 1), (x + 4, 3*x - 1, x - 2)):
        e = sp.expand(f[0] * f[1] * f[2]); p = sp.Poly(e, x).all_coeffs(); assert p != [2, 5, -1, -6]
        s12 = sp.expand(f[0] * f[1])
        es = str(e).replace("**3", "³").replace("**2", "²").replace("*", "")
        out.append(sh("new brackets", f"Show that ({f[0]})({f[1]})({f[2]}) = {es}\n\n(Total for Question 13 is 3 marks)".replace("*", "").replace(" - ", " − "), "Shown",
          ms(("M1", f"for a method to find the product of any two linear expressions (3 out of 4 terms correct or 4 terms ignoring signs), eg {str(s12).replace('**2','²').replace('*','')}"),
             ("M1", "(dep on M1) for a complete method to obtain all terms, half of which are correct (ft their first product)"),
             ("C1", f"for {es} from correct working")),
          [f"({f[0]})({f[1]}) = {str(s12).replace('**2','²').replace('*','')}".replace("*", ""), f"Multiply by ({f[2]})", "Collect like terms"], ["Sign errors with negative terms", "Missing a term when multiplying out"], cw="Show that"))
    return out
U["Q13_U01"] = dict(type="algebra (expanding)", method="Expand two brackets, then multiply by the third.", profile={"answer": "cubic with integer coefficients"}, gen=q13, orig="shown")

# ---------- Q14 product rule ----------
def q14():
    out = []
    for a, an, b, bn in ((18, "rabbits", 10, "guinea pigs"), (13, "horses", 16, "ponies"), (20, "pies", 9, "cakes")):
        tot = a * (a - 1) * b * (b - 1); wrong = a * (a - 1) + b * (b - 1); assert tot != 27720
        out.append(sh("new numbers and context", f"There are {a} {an} in a show.\nOne is awarded first prize.\nA different one is awarded second prize.\n\nThere are {b} {bn} in another show.\nOne is awarded first prize.\nA different one is awarded second prize.\n\nWork out how many different ways these four prizes can be awarded.\n\n(Total for Question 14 is 3 marks)", str(tot),
          ms(("P1", f"for {a} × {a-1} (= {a*(a-1)}) or {b} × {b-1} (= {b*(b-1)}) or {a} × {b} (= {a*b})"), ("P1", f"for a complete method, eg {a} × {a-1} × {b} × {b-1}"), ("A1", "cao", f"SCB1 for an answer of {wrong} if P0 awarded")),
          [f"{a} × {a-1} = {a*(a-1)}", f"{b} × {b-1} = {b*(b-1)}", f"Multiply: {tot}"], [f"Adding the two results ({wrong})", f"Using {a} × {a} (allowing the same winner twice)"]))
    return out
U["Q14_U01"] = dict(type="maths calculation (product rule for counting)", method="Multiply choices at each stage.", profile={"givens": "2-digit integers", "answer": "5-digit integer"}, gen=q14, orig="27720")

# ---------- Q15 region ----------
def region(ineqs):
    """ineqs: list of (a,b,c,label) meaning a x + b y < c. Returns vertices (Fractions)."""
    pts = []
    for i in range(len(ineqs)):
        for j in range(i + 1, len(ineqs)):
            a1, b1, c1, _ = ineqs[i]; a2, b2, c2, _ = ineqs[j]; d = a1 * b2 - a2 * b1
            if d == 0: continue
            x = F(c1 * b2 - c2 * b1, d); y = F(a1 * c2 - a2 * c1, d)
            if all(a * x + b * y <= c for a, b, c, _ in ineqs): pts.append((x, y))
    return sorted(set(pts))
Q15P = (  # each (a,b,c,label) means a x + b y < c
    [(1, 1, 6, "x + y < 6"), (0, -1, 0, "y > 0"), (-1, 0, -1, "x > 1"), (0, 1, 6, "y < 6")],
    [(0, 1, 4, "y < 4"), (-1, 0, 0, "x > 0"), (-2, 1, 1, "y > 2x + 1")[0:0] or (2, -1, -1, "y > 2x + 1"), (1, 1, 7, "x + y < 7")],
    [(1, 1, 3, "x + y < 3"), (-1, 0, 2, "x > −2"), (0, -1, 3, "y > −3"), (-2, 1, 10, "y < 2x + 10")],
)
def q15_info(i):
    ineqs = Q15P[i]; V = region(ineqs); red = []
    for k in range(4):
        rest = ineqs[:k] + ineqs[k+1:]; V2 = region(rest)
        if V2 == V and V2: red.append(ineqs[k][3])
    assert len(V) >= 3 and len(red) == 1, (i, V, red)
    return ineqs, V, red[0]
def q15a():
    out = []
    for i in range(3):
        ineqs, V, red = q15_info(i)
        out.append(sh("new inequalities", "(a) On the grid, show by shading, the region that satisfies all of these inequalities.\n\n" + "     ".join(l for *_, l in ineqs) + "\n\nLabel the region R.\n\n[Figure: grid −6 to 6]\n\n(4)",
          "Region R with vertices " + ", ".join(f"({fs(x)}, {fs(y)})" for x, y in V),
          ms(("B4", "for a fully correct region identified", f"Can exclude {red} for B4; condone solid lines"), ("B3", "for drawing three correct lines"), ("B2", "for drawing two correct lines (must include at least one sloping line)"), ("B1", "for drawing one correct line")),
          ["Draw each boundary line", "Test a point to choose the side", "Shade the overlap and label R"], ["Shading the wrong side of a line", "Drawing y = x-lines as vertical/horizontal"],
          figures=[{"type": "blank_grid", "x_axis": {"min": -6, "max": 6, "major_step": 2, "minor_step": 1}, "y_axis": {"min": -6, "max": 6, "major_step": 2, "minor_step": 1}}]))
    return out
def q15b():
    out = []
    for i in range(3):
        ineqs, V, red = q15_info(i)
        out.append(sh("new inequalities", "     ".join(l for *_, l in ineqs) + "\n\nRon says, \"I can remove one of the four inequalities from the grid so that the region R will not change.\"\nRon is correct.\n\n(b) Which inequality can be removed so that the region R will not change?\n\n(1)", red,
          ms(("B1", f"(dep on B1 in (a)) for {red} or ft their diagram if 1 line is redundant", "Condone use of '=' or '≤'")), ["Find the line that does not touch the region R"], ["Choosing a line that forms an edge of R"]))
    return out
U["Q15_U01"] = dict(type="algebra (graphical inequalities)", method="Draw lines, pick sides, shade overlap.", profile={"answer": "region"}, gen=q15a, orig="region")
U["Q15_U02"] = dict(type="algebra (graphical inequalities)", method="Spot the redundant boundary.", profile={"answer": "an inequality"}, gen=q15b, orig="y < 3x − 2")

# ---------- Q16 similar volumes ----------
Q16P = ((40, 1000, 15), (54, 864, 14), (30, 1200, 18))
def q16a():
    out = []
    for vs, vl, H in Q16P:
        k = vl / vs; h = H / k ** (1/3); ans = r1(h, 1); assert abs(round(k ** (1/3)) - k ** (1/3)) > 0.05 and ans != 4.9
        out.append(sh("new volumes and height", f"Two jars are mathematically similar.\n\n[Figure: two jars]\n\nThe smaller jar has volume {vs} cm³ and height h cm.\nThe larger jar has volume {vl} cm³ and height {H} cm.\n\n(a) Work out the height, h cm, of the smaller jar.\nGive your answer correct to 1 decimal place.\n\n(4)", f"{ans:.1f}",
          ms(("P1", f"for beginning to work with scale factors, eg (h/{H})³ or {vs}/{vl} (= 1/{dec(k)}) or {vl}/{vs} (= {dec(k)})"),
             ("P1", f"for equating scale factors, eg (h/{H})³ = {vs}/{vl}, or finding the linear scale factor, eg ∛{dec(k)} (= {k**(1/3):.3f}...)"),
             ("P1", f"for a complete method, eg {H} × ∛({vs}/{vl}) or {H} ÷ ∛{dec(k)}"), ("A1", f"for answers in the range {ans-0.1:.1f} to {ans:.1f}")),
          [f"Volume scale factor = {dec(k)}", f"Length scale factor = ∛{dec(k)} = {k**(1/3):.4f}", f"h = {H} ÷ {k**(1/3):.4f} = {h:.3f} → {ans:.1f}"],
          [f"Dividing {H} by {dec(k)} (using the volume factor for length)", "Using the square root instead of the cube root"],
          figures=[{"type": "similar_shapes", "description": "Two similar jars", "labels": {"small": f"{vs} cm³, height h cm", "large": f"{vl} cm³, height {H} cm"}}]))
    return out
def q16b():
    out = []
    for vs, vl, H in Q16P:
        k = F(vl, vs); assert k.denominator == 1
        out.append(sh("same jars as (a)", f"Two mathematically similar jars have volumes {vs} cm³ and {vl} cm³.\n\nThe surface area of the smaller jar is A cm²\nThe surface area of the larger jar is pA cm²\n\n(b) Find the exact value of p.\n\n(1)", f"{k}^(2/3)",
          ms(("B1", f"for {k}^(2/3) or (∛{k})² or ∛{k*k}", "If given in an acceptable form, then given as a decimal, isw and award")),
          [f"Length factor = ∛{k}", f"Area factor = (∛{k})² = {k}^(2/3)"], [f"Giving a rounded decimal only ({float(k)**(2/3):.2f})", f"Using {k}^(1/3) or {k}"]))
    return out
U["Q16_U01"] = dict(type="geometry (similar shapes)", method="Volume factor → cube root → length.", profile={"givens": "integer volumes", "answer": "1 d.p."}, gen=q16a, orig="4.9")
U["Q16_U02"] = dict(type="geometry (similar shapes)", method="Area factor = (volume factor)^(2/3).", profile={"answer": "exact power"}, gen=q16b, orig="15^(2/3)")

# ---------- Q17 exponential k ----------
def q17():
    out = []
    for y in (F(9, 2), F(7, 2), F(15, 2)):
        k = 1 / y; assert not terminates(k) and k != F(2, 3)
        out.append(sh("new point", f"Here is a sketch of part of the graph of y = kˣ where k is a positive constant.\n\n[Figure: decreasing exponential through (−1, {dec(y)})]\n\nThe graph passes through the point with coordinates (−1, {dec(y)})\n\nFind the value of k.\n\n(Total for Question 17 is 2 marks)", fs(k),
          ms(("M1", f"for correct substitution, eg {dec(y)} = k⁻¹ oe or 1/{dec(y)}"), ("A1", f"oe but not 1/{dec(y)}", "Accept rounded or truncated to 2 dp or better")),
          [f"{dec(y)} = k⁻¹ = 1/k", f"k = 1/{dec(y)} = {fs(k)}"], [f"Giving k = −{dec(y)} or {dec(y)}", f"Leaving the answer as 1/{dec(y)}"],
          figures=[{"type": "graph_sketch", "function": "y = k^x, 0 < k < 1", "marked_point": [-1, float(y)]}]))
    return out
U["Q17_U01"] = dict(type="algebra (exponential graphs)", method="Substitute the point; k⁻¹ = y.", profile={"givens": "y ending .5", "answer": "non-terminating fraction"}, gen=q17, orig="2/3")

# ---------- Q18 iteration ----------
def q18():
    out = []
    for an, y0, p0, p1, yT, thr, gt in (("rabbits in a field", 2018, 5000, 5500, 2021, 6500, True), ("fish in a lake", 2020, 8000, 7200, 2024, 5500, False), ("bees in a hive", 2017, 2500, 2750, 2020, 3300, True)):
        K = F(p1, p0); n = yT - y0; v = p0 * K ** n
        assert (v > thr) == gt and abs(float(v) - thr) / thr < 0.12
        word = "greater" if gt else "less"
        out.append(sh("new population, growth/decay", f"At the start of year n, the number of {an} is Dₙ\nAt the start of the following year, the number is Dₙ₊₁\n\nDₙ₊₁ = K Dₙ   where K is a constant.\n\nAt the start of {y0}, the number was {p0}\nAt the start of {y0+1}, the number was {p1}\n\nShow that, at the start of {yT}, the number was {word} than {thr}\n\n(Total for Question 18 is 3 marks)", f"Shown ({dec(v)})",
          ms(("M1", f"for beginning to find K, eg {p1} = K × {p0} or K = {dec(K)} oe", "M marks can be awarded in either order"),
             ("M1", f"for a correct method to find the value for {yT-1} or {yT}, eg {p0} × \"{dec(K)}\"^{n} (= {dec(v)})"),
             ("C1", f"for comparative figures, eg {dec(v)} (and {thr})", f"If comparison made with {yT+1} or beyond do not award C1")),
          [f"K = {p1}/{p0} = {dec(K)}", f"{yT}: {p0} × {dec(K)}^{n} = {dec(v)}", f"{dec(v)} {'>' if gt else '<'} {thr}"], ["Using the wrong number of years", f"Adding {p1-p0} each year (linear)"], cw="Show that"))
    return out
U["Q18_U01"] = dict(type="algebra (iteration / growth)", method="Find multiplier, apply repeatedly, compare.", profile={"givens": "4-digit integers", "answer": "show that"}, gen=q18, orig="3456 > 3000")

# ---------- Q19 cuboid angle ----------
def q19():
    out = []
    for a1, a2, L in ((48, 31, 12), (55, 22, 18), (40, 35, 10)):
        BG = L * math.tan(math.radians(a2)); EG = L / math.cos(math.radians(a1)); ang = math.degrees(math.atan(BG / EG)); ans = round(ang)
        assert ans != 17 and abs(ang - ans) < 0.4
        out.append(sh("new angles and length", f"ABCDEFGH is a cuboid.\n\n[Figure: cuboid]\n\nAngle GEF = {a1}°\nAngle BHG = {a2}°\nEF = {L} cm\n\nWork out the size of angle GEB.\nGive your answer to the nearest degree.\n\n(Total for Question 19 is 4 marks)", str(ans),
          ms(("P1", f"for a process to use trigonometry to find BG, eg BG/{L} = tan {a2} or {BG:.2f}..."), ("P1", f"for a process to find EG, eg {L}/EG = cos {a1} or {EG:.2f}..."),
             ("P1", f"for a process to find angle GEB, eg tan GEB = \"{BG:.2f}...\"/\"{EG:.2f}...\""), ("A1", f"for an answer in the range {ans} to {ang + 0.6 if False else round(ang,1)+0.1:.1f}" if False else f"for an answer in the range {math.floor(ang*2)/2:g} to {math.floor(ang*2)/2+0.6:.1f}")),
          [f"GH = EF = {L}", f"BG = {L} tan {a2}° = {BG:.3f}", f"EG = {L}/cos {a1}° = {EG:.3f}", f"tan GEB = BG/EG → {ang:.2f}° → {ans}°"], ["Not recognising GH = EF", "Using the wrong right angle in triangle BGE"],
          figures=[{"type": "cuboid", "vertices": "ABCDEFGH as in original layout: bottom face GFEH, B above G", "angles": {"GEF": f"{a1}°", "BHG": f"{a2}°"}, "length_labels": {"EF": f"{L} cm"}}]))
    return out
U["Q19_U01"] = dict(type="geometry with a diagram (3D trigonometry)", method="Two right-angled triangles to get BG and EG, then tan.", profile={"givens": "integer angles and length", "answer": "nearest degree"}, gen=q19, orig="17")

# ---------- Q20 ratio point, surd gradient ----------
def q20():
    out = []
    for A, B, r, s, gnum, xq, thr in (((0, 12), (8, 0), (1, 3), 5, "√5", -3, -2), ((0, 10), (15, 0), (2, 3), 2, "√2", -4, -8), ((0, 9), (12, 0), (1, 2), 7, "√7", -1, -7)):
        t = F(r[0], sum(r)); D = (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])); assert all(is_int(c) for c in D)
        f = float(D[1]) - (float(D[0]) - xq) * math.sqrt(s)
        out.append(sh("new points, ratio and surd gradient", f"A is the point {A}\nB is the point {B}\n\nThe point D divides the line segment AB in the ratio {r[0]} : {r[1]}\nThe line L passes through D.\nThe gradient of L is {gnum}\n\nL passes through the point with coordinates ({xq}, f)\n\nShow that f < {thr}\n\n(Total for Question 20 is 5 marks)", f"f = {f:.3f}... < {thr}",
          ms(("M1", f"for the method to find a coordinate of D, eg {r[0]}/{sum(r)} × {B[0]} (= {D[0]}) or ({D[0]}, {D[1]}) labelled"),
             ("M1", f"for a correct form for L, eg y = {gnum}x + c OR ([{D[1]}] − f)/([{D[0]}] − {xq}) = {gnum}"),
             ("M1", f"for correct substitution to find c, eg [{D[1]}] = {gnum} × [{D[0]}] + c"),
             ("M1", f"(dep on previous M1) for the method to substitute in {xq}, eg f = [{D[1]}] − ([{D[0]}] − {xq}){gnum}"),
             ("C1", f"accurate figure, eg f = {f:.2f}... < {thr}")),
          [f"D = ({D[0]}, {D[1]})", f"c = {D[1]} − {D[0]}{gnum}", f"f = {f:.3f} < {thr}"], ["Using the ratio as a fraction of the wrong part (1/3 instead of 1/4)", "Sign errors substituting the negative x"], cw="Show that"))
        assert f < thr and f > thr - 2.5
    return out
U["Q20_U01"] = dict(type="algebra (coordinate geometry)", method="Point dividing a segment, line through it, substitute.", profile={"givens": "integer coordinates, surd gradient", "answer": "decimal compared with integer"}, gen=q20, orig="f = −4.39 < −4")

# ---------- Q21 quadratic inequality ----------
def q21():
    out = []
    for a, b, c, d in ((4, 3, 2, 5), (2, 1, 7, 3), (5, 4, 3, 2)):
        lo, hi = F(-d, c), F(b, a); assert (lo, hi) != (F(-2, 5), F(1, 3))
        out.append(sh("new brackets", f"Solve  ({a}x − {b})({c}x + {d}) < 0\n\n(Total for Question 21 is 2 marks)", f"{fs(lo)} < x < {fs(hi)}",
          ms(("B2", f"for {fs(lo)} < x < {fs(hi)} oe", "May be given as two separate inequalities"), ("B1", f"for correct critical values of {fs(lo)} and {fs(hi)} oe")),
          [f"Critical values {fs(hi)} and {fs(lo)}", "Graph is a ∪ shape, < 0 between the roots"], ["Giving x < lower or x > upper", "Wrong signs on critical values"]))
    return out
U["Q21_U01"] = dict(type="algebra (quadratic inequalities)", method="Critical values, between the roots for < 0.", profile={"answer": "fractions"}, gen=q21, orig="−2/5 < x < 1/3")

# ---------- Q22 circle translation ----------
def q22():
    out = []
    for r2, v in ((16, (0, 3)), (36, (0, -4)), (100, (-6, 0))):
        r = int(math.isqrt(r2)); cx, cy = v
        h2 = r2 - cx * cx; hy = math.isqrt(h2); assert hy * hy == h2
        ys = sorted({cy + hy, cy - hy}); pts = [(0, y) for y in ys]
        out.append(sh("new circle and vector", f"The equation of circle A is x² + y² = {r2}\n\nCircle A is translated by the column vector (top {cx}, bottom {cy}) to give circle B.\n\nSketch circle B.\nShow the coordinates of\nthe centre of circle B\nand the points where circle B meets the y-axis.\n\n(Total for Question 22 is 3 marks)", f"Circle radius {r}, centre ({cx}, {cy}), meets y-axis at " + " and ".join(map(str, pts)),
          ms(("B3", f"for a correct sketch of a circle with centre ({cx}, {cy}) and intercepts {pts[0]} and {pts[1]} labelled", "Allow freehand circles; ignore intersections with x-axis"), ("B2", "for a sketch of a circle with two of the 3 points indicated, or correct centre and radius labelled or stated"), ("B1", "for a sketch with the correct centre or states correct centre and radius but does not sketch")),
          [f"Radius = {r}", f"Centre moves to ({cx}, {cy})", "y-axis points: x = 0 in (x − a)² + (y − b)² = r²"], ["Translating in the opposite direction", f"Using {r2} as the radius"],
          figures=[{"type": "blank_axes"}]))
    return out
U["Q22_U01"] = dict(type="algebra (circle graphs, transformations)", method="Translate the centre; find y-intercepts.", profile={"answer": "integer coordinates"}, gen=q22, orig="centre (0,−2), (0,3), (0,−7)")

# ---------- Q23 quadrilateral ----------
def q23():
    out = []
    for AD, DC, CB, angA, angC in ((5, 10, 11, 120, 55), (7, 8, 13, 130, 62), (4, 9, 10, 115, 50)):
        DB2 = CB**2 + DC**2 - 2 * CB * DC * math.cos(math.radians(angC)); DB = math.sqrt(DB2)
        sCBD = DC * math.sin(math.radians(angC)) / DB; sABD = AD * math.sin(math.radians(angA)) / DB
        assert DC < max(CB, DB) and sABD < 1
        cbd = math.degrees(math.asin(sCBD)); abd = math.degrees(math.asin(sABD)); ang = cbd + abd; ans = round(ang)
        assert ans != 73 and abs(ang - ans) < 0.4
        out.append(sh("new sides and angles", f"ABCD is a quadrilateral.\n\n[Figure: quadrilateral ABCD]\n\nAD = {AD} cm, DC = {DC} cm, CB = {CB} cm\nAngle DAB = {angA}°, angle DCB = {angC}°\n\nFind the size of angle ABC.\nGive your answer correct to the nearest degree.\n\n(Total for Question 23 is 5 marks)", str(ans),
          ms(("P1", f"for process to work with cosine, eg (DB² =) {CB}² + {DC}² − 2 × {CB} × {DC} × cos {angC} (= {DB2:.2f}...)"),
             ("P1", f"for a correct order of operations to find DB, eg √\"{DB2:.2f}...\" (= {DB:.3f}...)", "Can be implied by correct use in subsequent calculations"),
             ("P1", f"for working with sine rule and {angC}°, eg sin CBD/{DC} = sin {angC}/[DB] or CBD = {cbd:.2f}...", "3rd and 4th P1 can be awarded in any order"),
             ("P1", f"for working with sine rule and {angA}°, eg sin ABD/{AD} = sin {angA}/[DB] or ABD = {abd:.2f}..."),
             ("A1", f"for answer within the range {ans-0.5} to {ans+0.5}")),
          [f"DB² = {DB2:.3f}, DB = {DB:.3f}", f"CBD = {cbd:.2f}°", f"ABD = {abd:.2f}°", f"ABC = {ang:.2f}° → {ans}°"], ["Using the sine rule in a triangle without a known pair", "Premature rounding of DB"],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "description": "Quadrilateral ABCD with diagonal DB not drawn", "length_labels": {"AD": f"{AD} cm", "DC": f"{DC} cm", "CB": f"{CB} cm"}, "angle_labels": {"A": f"{angA}°", "C": f"{angC}°"}}]))
    return out
U["Q23_U01"] = dict(type="geometry with a diagram (sine and cosine rules)", method="Cosine rule for DB, sine rule twice, add angles.", profile={"givens": "integer sides and angles", "answer": "nearest degree"}, gen=q23, orig="73")

# ---------- Examiner-report traps (Pearson 1MA1 2H June 2025 report) ----------
ER = {
 "Q01_U01": ["Writing the prime factors as a list with commas, not a product (examiner report)", "Arithmetic errors in the factor tree"],
 "Q01_U02": ["Finding the HCF instead of the LCM (examiner report)", "Listing multiples but stopping too early"],
 "Q02_U01": ["Dividing the total by each number in the ratio (examiner report)", "Assigning amounts to the wrong people", "Arithmetic slips when dividing"],
 "Q03_U01": ["Using the diameter as the radius or finding the circumference (examiner report)", "Forgetting to halve for the triangle (examiner report)", "Rounding the number of bags down"],
 "Q03_U02": ["Saying it 'covers less area' rather than about the number of bags", "Not checking with a calculation whether the number of bags changes (examiner report)"],
 "Q04_U01": ["Talking about squares or diagonals instead of the side of the circle (examiner report)", "Vague answers such as 'the shading is wrong'"],
 "Q05_U01": ["Dividing by the denominator and adding on (examiner report: 9600 in the original)", "Treating it as a forward fraction change"],
 "Q06_U01": ["Not counting x as a value, so dividing by one fewer (examiner report)", "Using the ratio the wrong way round", "Errors finding the mean of list A"],
 "Q07_U01": ["Writing the tan ratio the wrong way round (examiner report)", "Premature rounding with Pythagoras then sin/cos (examiner report)"],
 "Q08_U01": ["Using 100 instead of 1000 to convert kg and g (examiner report)", "Not matching units, so dividing the wrong way round (examiner report)"],
 "Q09_U01": ["Getting a term in x instead of a constant when multiplying by x⁻¹ (examiner report)", "Giving b as positive on the answer line (examiner report)"],
 "Q10_U01": ["Adding x instead of x/d to both sides (examiner report)", "Multiplying the numerator wrongly when clearing the fraction (examiner report)", "Reversing the final division (examiner report)"],
 "Q11_U01": ["Getting the last two values on the lower branches wrong (examiner report)"],
 "Q11_U02": ["Subtracting the correct answer from 1 (examiner report)", "Using only one product"],
 "Q12_U01": ["Misreading the scale", "Drawing whiskers to the quartiles"],
 "Q12_U02": ["Not knowing the box holds 50% of the data (examiner report)", "Giving the IQR instead of a number of people"],
 "Q12_U03": ["Just saying 'we don't know the exact values' (examiner report: not enough)", "Saying the median is the middle value with no link to the number of values (examiner report)"],
 "Q13_U01": ["Sign errors with the negative terms (examiner report)", "Missing powers in the final answer (examiner report)", "Misreading a − as + in a bracket (examiner report)"],
 "Q14_U01": ["Adding the two results instead of multiplying (examiner report)", "Dividing the product by 2 or 4 (examiner report)"],
 "Q15_U01": ["Swapping the x = and y = lines (examiner report)", "Drawing the sloping line through the wrong intercept (examiner report)", "Shading the wrong side of a line"],
 "Q15_U02": ["Naming a line that is an edge of the region"],
 "Q16_U01": ["Using the volume scale factor on the lengths (examiner report)", "Premature rounding of the scale factor (examiner report)"],
 "Q16_U02": ["Giving a rounded decimal instead of an exact value (examiner report)", "Using the volume or length factor instead of the area factor"],
 "Q17_U01": ["Not knowing k⁻¹ = 1/k, so cannot rearrange (examiner report)", "Leaving the answer as 1/(decimal)"],
 "Q18_U01": ["Subtracting to get a constant increase per year (examiner report: no credit)", "Going past the year asked for (examiner report: loses the C mark)", "Cannot divide to find K (examiner report)"],
 "Q19_U01": ["Long Pythagoras routes with premature rounding (examiner report)", "Using the wrong right angle in triangle BGE"],
 "Q20_U01": ["Assuming the lines are perpendicular (examiner report)", "Using the wrong fraction of AB for D", "Sign errors substituting the negative x"],
 "Q21_U01": ["Expanding and using the formula instead of the factorised form (examiner report)", "Leaving critical values with '=' or wrong inequality direction (examiner report)", "Wrong signs when reading roots from brackets (examiner report)"],
 "Q22_U01": ["Translating in the wrong direction", "Using r² as the radius"],
 "Q23_U01": ["Calculation errors in the cosine rule (examiner report)", "Premature rounding of DB", "Using the sine rule in a triangle without a known pair"],
}
def _wrap(g, errs):
    def w():
        out = g()
        for s in out: s["common_errors"] = errs
        return out
    w.__name__ = g.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)
