"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2023 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2023_JUNE_3H"
U = {}; SKIP = {}
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
def sup(n): return "".join(SUP[int(c)] for c in str(n))
def pw(v, p): return "" if p == 0 else (v if p == 1 else v + sup(p))
def poly(var, co):
    """co: {power: coefficient}; descending powers, real minus signs, no SymPy syntax."""
    s = ""
    for p in sorted(co, reverse=True):
        c = int(co[p])
        if c == 0: continue
        a = abs(c); body = (str(a) if (a != 1 or p == 0) else "") + pw(var, p)
        s += (("−" if c < 0 else "") + body) if not s else (" − " if c < 0 else " + ") + body
    return s
def sfig(v, n=3): return f"{float(v):#.{n}g}"
def big(n): return f"{int(n):,}".replace(",", " ")
def idx(d): return " × ".join(f"{p}{sup(e) if e > 1 else ''}" for p, e in sorted(d.items()))
def frac_part(v): return float(v) - math.floor(float(v))

# ---------------------------------------------------------------- Q01 indices and expanding
def q01a():
    out = []
    for v, a, b in (("p", 4, 2), ("y", 3, 5), ("n", 2, 7)):
        r = a*b; assert r != 6
        out.append(sh("new letter and powers", f"(a) Simplify ({v}{sup(a)}){sup(b)}\n\n(1)", f"{v}{sup(r)}", ms(("B1", f"cao {v}{sup(r)}")), [f"Multiply the powers: {a} × {b} = {r}"], [f"Adding the powers to get {v}{sup(a + b)}", f"Writing {v}{sup(r)} as {v}^{a}{b}"], cw="Simplify"))
    return out
def q01b():
    out = []
    for v, a, b in (("y", 6, 9), ("k", 4, 10), ("n", 9, 7)):
        r = a + b; assert r != 13
        out.append(sh("new letter and powers", f"(b) Simplify {v}{sup(a)} × {v}{sup(b)}\n\n(1)", f"{v}{sup(r)}", ms(("B1", f"cao {v}{sup(r)}")), [f"Add the powers: {a} + {b} = {r}"], [f"Multiplying the powers to get {v}{sup(a*b)}", f"Writing 2{v}{sup(r)}"], cw="Simplify"))
    return out
def q01c():
    out = []
    for k, v, m in ((3, "k", 5), (5, "t", 4), (7, "m", 2)):
        a, b = k, k*m; assert (a, b) != (4, 12)
        out.append(sh("new coefficients and letter", f"(c) Expand {k}{v}({v}² + {m}{v})\n\n(2)", poly(v, {3: a, 2: b}),
          ms(("B2", f"for {poly(v, {3: a, 2: b})}", "Accept brackets removed with each term correct"), ("(B1", f"for expanding the bracket to get {v}³ + {m}{v}² or {a}{v}³ or {b}{v}²")),
          [f"{k}{v} × {v}² = {a}{v}³", f"{k}{v} × {m}{v} = {b}{v}²"], [f"Combining the two terms into one, eg {a + b}{v}⁵ (examiner report)", f"Writing {k}{v} × {v}² as {k}{v}²"], cw="Expand"))
    return out
U["Q01_U01"] = dict(type="algebra (power of a power)", method="Multiply the indices.", profile={"answer": "single power"}, gen=q01a, orig="m⁶")
U["Q01_U02"] = dict(type="algebra (multiplying powers)", method="Add the indices.", profile={"answer": "single power"}, gen=q01b, orig="x¹³")
U["Q01_U03"] = dict(type="algebra (expanding a single bracket)", method="Multiply each term inside by the outside term.", profile={"coefficients": "positive integers", "answer": "two-term expression"}, gen=q01c, orig="4p³ + 12p²")

# ---------------------------------------------------------------- Q02 percentage of people x cups x grams
Q02P = (("Priya", 900, "tea", "a wedding", 2, F(29, 10), 64, 58), ("Mo", 600, "hot chocolate", "a school fair", 3, F(193, 10), 72, 65), ("Chen", 840, "coffee", "a conference", 2, F(97, 10), 55, 50))
def q02vals(n, cups, g, p):
    people = F(n)*p/100; assert people.denominator == 1
    tot = people*cups*g; return people, tot
def q02ctx(c):
    nm, n, item, ev, cups, g, pa, pb = c
    return (f"{nm} wants to know how much {item} will be needed for {n} people at {ev}.\nEach person who drinks {item} will drink {cups} cups.\n{dec(g)} g of {item}{' powder' if item == 'hot chocolate' else ''} is needed for each cup.\n{nm} assumes {pa}% of the people will drink {item}.")
def q02a():
    out = []
    for c in Q02P:
        nm, n, item, ev, cups, g, pa, pb = c
        people, tot = q02vals(n, cups, g, pa); r = round(tot); assert tot.denominator != 1 and abs(frac_part(tot) - 0.5) > 0.2 and r != 11533
        lo, hi = sorted((float(tot), r))
        out.append(sh("new context and values", f"{q02ctx(c)}\n\n(a) Using this assumption, work out the amount of {item} {nm} needs.\nGive your answer correct to the nearest gram.\n\n{'' }(4)", f"{r} g",
          ms(("P1", f"for working with {pa}%, eg {n} × {pa/100:g} (= {people}) oe"), ("P1", f"for a correct process, other than that of finding a %, eg \"{people}\" × {cups} (= {people*cups}) or {dec(g)} × {cups} (= {dec(g*cups)}) or {n} × {cups} (= {n*cups})"),
             ("P1", f"for a full process to find the amount of {item} required, eg \"{people*cups}\" × {dec(g)} (= {dec(tot)}) or for an answer of {math.floor(tot)}"), ("A1", f"for answer in the range {lo:g} to {hi:g}", "An answer within the range shown in working but incorrectly rounded gets full marks")),
          [f"{pa}% of {n} = {people} people", f"{people} × {cups} cups = {people*cups} cups", f"{people*cups} × {dec(g)} = {dec(tot)} g", f"{r} g to the nearest gram"], [f"Dividing by {dec(g)} instead of multiplying (examiner report)", "Forgetting the number of cups each person drinks (examiner report)", "Not rounding to the nearest gram"]))
    return out
def q02b():
    out = []
    for c in Q02P:
        nm, n, item, ev, cups, g, pa, pb = c
        _, tot = q02vals(n, cups, g, pa); peo2, tot2 = q02vals(n, cups, g, pb); r, r2 = round(tot), round(tot2); assert pb < pa and tot2 < tot and r2 < r
        out.append(sh("assumption too high (flipped)", f"{q02ctx(c)}\n\n[In part (a), using this assumption, the amount of {item} needed is {r} g, correct to the nearest gram.]\n\n{nm}'s assumption is wrong.\nOnly {pb}% of the people will drink {item}.\n\n(b) How does this affect your answer to part (a)?\n\n(1)",
          f"Less {item} is needed (about {r2} g, which is {r - r2} g less than {r} g)",
          ms(("C1", "for a correct statement", f"Acceptable: the amount will be less; less {item} is needed; it is an overestimate; {nm}'s answer in part (a) is too big; figures, if given, must be correct but can allow ft", "Not acceptable: the amount will increase; the amount will change")),
          [f"{pb}% is less than {pa}%", f"Fewer people drinking means less {item}"], ["Saying the amount will change without saying whether it is more or less (examiner report)", "Quoting figures that are wrong (examiner report)", f"Saying more is needed because the percentage is different"]))
    return out
U["Q02_U01"] = dict(type="percentages and multi-step (amount needed)", method="Percentage of people, times cups, times mass per cup; round.", profile={"givens": "integer, integer, 1 d.p., whole %", "answer": "rounded integer"}, gen=q02a, orig="11533 g")
U["Q02_U02"] = dict(type="percentages (effect of a changed assumption)", method="Compare the new percentage with the old one.", profile={"answer": "statement"}, gen=q02b, orig="He needs more coffee")

# ---------------------------------------------------------------- Q03 angles in parallel lines, isosceles
Q03P = ((130, 100, "ABCDEFG"), (115, 130, "PQRSTUV"), (122, 116, "KLMNWXY"))
def q03():
    out = []
    for a, b, L in Q03P:
        A, B, C, D, E, Fl, G = L
        acd = 180 - a; adc = 180 - b; cad = 180 - acd - adc
        assert cad == acd and acd != adc and cad > 0 and (acd, adc, cad) != (55, 70, 55) and a + b - 180 == 180 - a
        out.append(sh("new angles" + (" and letters" if L != "ABCDEFG" else ""),
          f"{A}{C}{Fl} and {A}{D}{G} are straight lines.\n{B}{C}{D} and {E}{Fl}{G} are parallel lines.\n\n[Diagram, not accurately drawn: {A} is the top vertex. The line {A}{C}{Fl} runs down and to the left from {A}, through {C} on the upper horizontal line, to {Fl} on the lower horizontal line. The line {A}{D}{G} runs down and to the right from {A}, through {D} on the upper horizontal line, to {G} on the lower horizontal line. On the upper line the points are in the order {B}, {C}, {D} from left to right; on the lower line they are in the order {E}, {Fl}, {G} from left to right. Angle {E}{Fl}{C} = {a}° and angle {C}{D}{G} = {b}°.]\n\nShow that triangle {A}{C}{D} is isosceles.\nGive a reason for each stage of your working.\n\n(Total for Question 3 is 5 marks)",
          f"Angle {C}{Fl}{G} = {180 - a}° (angles on a straight line add up to 180°), so angle {A}{C}{D} = {acd}° (corresponding angles are equal); angle {A}{D}{C} = {adc}° (angles on a straight line add up to 180°); angle {C}{A}{D} = 180 − {acd} − {adc} = {cad}° (angles in a triangle add up to 180°); angle {A}{C}{D} = angle {C}{A}{D} = {acd}°, so triangle {A}{C}{D} is isosceles",
          ms(("M1", f"for method to find angle {A}{C}{D} using parallel lines, eg angle {C}{Fl}{G} = 180 − {a} (= {acd}) and {A}{C}{D} = {C}{Fl}{G}, or {B}{C}{Fl} = {a} and {A}{C}{D} = 180 − {a} (= {acd})", "Angles must be clearly labelled on the diagram or otherwise identified"),
             ("M1", f"for method to find angle {A}{D}{C}, eg 180 − {b} (= {adc}), or for method to find angle {C}{A}{D}, eg 180 − (\"{adc}\" + \"{acd}\") (= {cad}) or {b} − \"{acd}\" (= {cad})"), ("A1", f"for angle {A}{C}{D} = {acd}° and angle {C}{A}{D} = {cad}°"),
             ("C1", "for one correct parallel lines reason linked to their method", "eg corresponding angles are equal; allied (co-interior) angles add up to 180°; alternate angles are equal"),
             ("C1", "for one other reason stated linked to their method", "eg angles on a straight line add up to 180°; angles in a triangle add up to 180°; vertically opposite angles are equal")),
          [f"Angle {C}{Fl}{G} = 180 − {a} = {acd} (angles on a straight line)", f"Angle {A}{C}{D} = {acd} (corresponding angles)", f"Angle {A}{D}{C} = 180 − {b} = {adc} (angles on a straight line)", f"Angle {C}{A}{D} = 180 − {acd} − {adc} = {cad} (angles in a triangle)", f"Two equal angles so triangle {A}{C}{D} is isosceles"],
          [f"Showing that triangle {A}{Fl}{G} (not {A}{C}{D}) is isosceles (examiner report)", f"Assuming angles {A}{C}{D} and {A}{D}{C} are equal (examiner report)", f"Assuming {A}{C}{D} is isosceles in order to find angle {C}{A}{D} (examiner report)", "Not giving a reason for each angle, or reasons not linked to the working (examiner report)", "Using a single letter for an angle, which is ambiguous"], cw="Show that",
          figures=[{"type": "parallel lines with transversals", "points": list(L), "straight_lines": [f"{A}{C}{Fl}", f"{A}{D}{G}"], "parallel": [f"{B}{C}{D}", f"{E}{Fl}{G}"], "angles": {f"{E}{Fl}{C}": f"{a}°", f"{C}{D}{G}": f"{b}°"}, "note": "Diagram NOT accurately drawn"}]))
    return out
U["Q03_U01"] = dict(type="angles (parallel lines, show isosceles with reasons)", method="Find ACD and ADC (or CAD) using parallel-line and straight-line facts, then compare two angles of the triangle.", profile={"angles": "integer degrees", "isosceles pair": "two angles at C and A"}, gen=q03, orig="ACD = 55°, ADC = 70°, CAD = 55°")

# ---------------------------------------------------------------- Q04 inverse proportion (pumps)
def q04():
    out = []
    for n1, t1, n2, who, what, thing in ((7, 9, 6, "machines", "fill", "tank"), (6, 13, 4, "workers", "paint", "fence"), (5, 11, 2, "pumps", "empty", "reservoir")):
        t2 = F(n1*t1, n2); assert t2.denominator == 2 and n2 < n1 and t2 > t1 and t2 != F(35, 2)
        if who == "workers": stem = f"It takes {t1} hours for {n1} workers, all working at the same rate, to paint a long fence.\n\nHow many hours would it take {n2} of these workers to paint another fence of the same length?"
        elif who == "machines": stem = f"It takes {t1} hours for {n1} identical machines to fill a large batch of bottles.\n\nHow many hours would it take {n2} of these machines to fill another batch of the same size?"
        else: stem = f"It takes {t1} hours for {n1} identical pumps to empty a reservoir.\n\nHow many hours would it take {n2} of these pumps to empty another reservoir of the same size?"
        out.append(sh("new context and numbers", f"{stem}\n\n(Total for Question 4 is 2 marks)", dec(t2),
          ms(("P1", f"for a first step, eg {n1} × {t1} (= {n1*t1}) or {t1} ÷ {n2} (= {sfig(t1/n2)}) or {n1} ÷ {n2} (= {sfig(n1/n2)}) or {n2} ÷ {n1} (= {sfig(n2/n1)})", "Could be done algebraically"), ("A1", "oe", f"{sfig(n2*t1/n1)}... as an answer scores no marks")),
          [f"Total work = {n1} × {t1} = {n1*t1} pump-hours", f"Time for {n2} = {n1*t1} ÷ {n2} = {dec(t2)} hours"], [f"Using direct proportion, giving {sfig(n2*t1/n1)}... hours, which is less time with fewer {who} (examiner report)", "Not checking the answer is sensible (more time with fewer workers)"]))
    return out
U["Q04_U01"] = dict(type="proportion (inverse, real-life)", method="Total work is constant: multiply then divide by the new number.", profile={"givens": "integers", "answer": "x.5"}, gen=q04, orig="17.5")

# ---------------------------------------------------------------- Q05 HCF and LCM from index form
Q05P = (({2: 3, 3: 2, 5: 1}, {3: 3, 5: 2}), ({2: 2, 5: 3, 7: 1}, {5: 2, 7: 2}), ({2: 4, 3: 2, 5: 1}, {2: 2, 5: 3}))
def hcf_lcm(a, b):
    h = l = 1
    for p in set(a) | set(b):
        h *= p**min(a.get(p, 0), b.get(p, 0)); l *= p**max(a.get(p, 0), b.get(p, 0))
    return h, l
def hl_dict(a, b, f):
    return {p: f(a.get(p, 0), b.get(p, 0)) for p in set(a) | set(b) if f(a.get(p, 0), b.get(p, 0)) > 0}
def q05a():
    out = []
    for a, b in Q05P:
        h, l = hcf_lcm(a, b); assert h != 63 and len(hl_dict(a, b, min)) == 2
        out.append(sh("new numbers in index form", f"A and B are numbers such that\n\nA = {idx(a)}\nB = {idx(b)}\n\n(a) Find the highest common factor (HCF) of A and B.\n\n(1)", str(h), ms(("B1", f"for {h}", f"Accept {idx(hl_dict(a, b, min))}")), ["Take the lowest power of each prime that is in both", str(h)], ["Giving the LCM", "Taking a prime that is not in both numbers", "Giving one prime factor only"], cw="Find"))
    return out
def q05b():
    out = []
    for a, b in Q05P:
        h, l = hcf_lcm(a, b); assert l != 15876
        out.append(sh("new numbers in index form", f"A and B are numbers such that\n\nA = {idx(a)}\nB = {idx(b)}\n\n(b) Find the lowest common multiple (LCM) of A and B.\n\n(2)", str(l),
          ms(("M1", f"for at least two of {', '.join(f'{p}{sup(e)}' if e > 1 else str(p) for p, e in sorted(hl_dict(a, b, max).items()))}", f"or shows at least 3 multiples of {idx(a) and sp.prod([p**e for p, e in a.items()])}, and at least 3 multiples of {sp.prod([p**e for p, e in b.items()])}", f"(A =) {idx(a)} scores 0 marks"), ("A1", f"for {l} or {idx(hl_dict(a, b, max))} oe")),
          ["Take the highest power of each prime that appears in either number", f"{idx(hl_dict(a, b, max))} = {l}"], [f"Giving the HCF ({h}) on this line (examiner report)", f"Multiplying A and B together, or writing all the factors ({idx(a)} × {idx(b)}) (examiner report)", "Using the lowest power of each prime"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="number (HCF from index form)", method="Lowest power of each shared prime.", profile={"givens": "index form, A three primes, B two primes", "answer": "integer"}, gen=q05a, orig="63")
U["Q05_U02"] = dict(type="number (LCM from index form)", method="Highest power of each prime in either number.", profile={"givens": "index form", "answer": "integer"}, gen=q05b, orig="15 876")

# ---------------------------------------------------------------- Q06 rate, seconds to days
Q06P = (("Water flows into a reservoir at a constant rate of {r} m³/s.", "How many days does it take for {V} m³ of water to flow into the reservoir?", F(96, 10), 38500000),
        ("A pump moves water along a pipe at a constant rate of {r} m³/s.", "How many days does it take for the pump to move {V} m³ of water?", F(74, 10), 52000000),
        ("Oil flows through a pipeline at a constant rate of {r} m³/s.", "How many days does it take for {V} m³ of oil to flow through the pipeline?", F(147, 10), 125000000))
def q06():
    out = []
    for s1, s2, r, V in Q06P:
        secs = F(V)/r; days = secs/86400; fp = frac_part(days); assert 0.1 < fp < 0.45 and round(days) != 65
        rd = round(days)
        out.append(sh("new context, rate and volume", f"{s1.format(r=dec(r))}\n\n{s2.format(V=big(V))}\nGive your answer correct to the nearest day.\n\n(Total for Question 6 is 3 marks)", f"{rd} days",
          ms(("P1", f"for a correct process to find the number of seconds, eg {big(V)} ÷ {dec(r)} (= {float(secs):,.1f}...)".replace(",", " ") + f" or for a correct process to convert between seconds and days, eg 24 × 60 × 60 (= 86 400) oe, or {dec(r)} × 60 × 60 × 24 (= {dec(r*86400)})", "This mark may be awarded at any stage in the working"),
             ("P1", f"for a complete process, eg \"{float(secs):.1f}...\" ÷ \"86 400\" or {big(V)} ÷ \"{dec(r*86400)}\""), ("A1", f"accept answers in the range {rd} to {float(days):.1f} or {rd + 1}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"Seconds = {big(V)} ÷ {dec(r)} = {float(secs):,.0f}...".replace(",", " "), "Seconds in a day = 24 × 60 × 60 = 86 400", f"Days = {float(days):.2f}... = {rd}"], ["Multiplying the volume by the rate (examiner report)", "Using the wrong conversion factors, eg 60 × 24 or 60 × 60 × 12 (examiner report)", "Not converting seconds to days"]))
    return out
U["Q06_U01"] = dict(type="rates (volume, rate, time units)", method="Volume ÷ rate gives seconds; ÷ 86 400 gives days; round.", profile={"rate": "1 d.p.", "volume": "8 or 9 digit integer", "answer": "integer after rounding"}, gen=q06, orig="65 days")

# ---------------------------------------------------------------- Q07 quadratic graph: turning point and a root
Q07P = ((-4, 1), (-6, 4), (2, -4))   # y = x^2 + bx + c
def q07eq(b, c): return "y = " + poly("x", {2: 1, 1: b, 0: c})
def q07ctx(b, c):
    vx = F(-b, 2); xs = [int(vx) + d for d in range(-3, 4)]
    pts = ", ".join(f"({x}, {x*x + b*x + c})" for x in xs)
    return f"Here is the graph of {q07eq(b, c)}\n\n[The graph is a smooth ∪-shaped curve with a single lowest point. It passes through the points {pts}. It crosses the x-axis twice and the y-axis at (0, {c}).]"
def q07a():
    out = []
    for b, c in Q07P:
        vx = F(-b, 2); vy = vx*vx + b*vx + c; assert vx.denominator == 1 and (vx, vy) != (1, -3) and vy < 0 and (vx < 0) == (b > 0)
        out.append(sh("new quadratic", f"{q07ctx(b, c)}\n\n(a) Write down the coordinates of the turning point on the graph of {q07eq(b, c)}\n\n(1)", f"({vx}, {vy})", ms(("B1", "cao")), ["The turning point is the lowest point of the curve", "Complete the square or use the symmetry of the curve"], ["Writing the coordinates the wrong way round (examiner report)", "Giving the roots of the equation instead", "Giving the y-intercept"], cw="Write down",
          figures=[{"type": "quadratic graph", "equation": q07eq(b, c), "x_range": [int(vx) - 3, int(vx) + 3]}]))
    return out
def q07b():
    out = []
    for b, c in Q07P:
        d = b*b - 4*c; assert d > 0 and int(math.isqrt(d))**2 != d
        r1, r2 = (-b - math.sqrt(d))/2, (-b + math.sqrt(d))/2
        ranges = " or ".join(f"{round(r, 1) - 0.1:.1f} to {round(r, 1) + 0.1:.1f}" for r in (r1, r2))
        vx = F(-b, 2)
        out.append(sh("new quadratic", f"{q07ctx(b, c)}\n\n(b) Write down an estimate for one of the roots of {poly('x', {2: 1, 1: b, 0: c})} = 0\n\n(1)", f"{round(r1, 1):.1f} or {round(r2, 1):.1f} (either)".replace("-", "−"),
          ms(("B1", f"for an answer in the range {ranges}".replace("-", "−"))), ["The roots are where the curve crosses the x-axis", "Read the x-coordinate; an estimate to 1 d.p. is enough"], ["Giving both roots when only one is asked for (examiner report)", "Rounding to the nearest whole number (examiner report)", "Giving the y-intercept as the root (examiner report)", "Giving both x and y values where the graph crosses the axis (examiner report)"], cw="Write down",
          figures=[{"type": "quadratic graph", "equation": q07eq(b, c), "x_range": [int(vx) - 3, int(vx) + 3]}]))
    return out
U["Q07_U01"] = dict(type="graphs (turning point of a quadratic)", method="Read the lowest point of the curve.", profile={"answer": "integer coordinates, y negative"}, gen=q07a, orig="(1, −3)")
U["Q07_U02"] = dict(type="graphs (estimate a root)", method="Read where the curve crosses the x-axis.", profile={"answer": "1 d.p. estimate within a tolerance"}, gen=q07b, orig="−0.7 or 2.7")

# ---------------------------------------------------------------- Q08 density, mass
def q08():
    out = []
    for obj, mat, d, v in (("A solid cuboid", "metal", F(8), 65), ("A solid block", "aluminium", F("2.7"), 40), ("A solid cuboid", "brass", F("8.5"), 60)):
        m = d*v; assert m != 648 and m.denominator == 1; ds, ms_ = dec(d), str(int(m))
        out.append(sh("new density and volume", f"{obj} is made of {mat}.\nThe {mat} has a density of {ds} g/cm³\nThe volume of the {'cuboid' if 'cuboid' in obj else 'block'} is {v} cm³\n\nWork out the mass of the {'cuboid' if 'cuboid' in obj else 'block'}.\n\n(Total for Question 8 is 2 marks)", f"{ms_} g",
          ms(("M1", f"for substitution into the density formula, eg {ds} × {v} or {ds} = m/{v}"), ("A1", "cao")), ["Mass = density × volume", f"{ds} × {v} = {ms_}"], [f"Dividing {v} by {ds}, or {ds} by {v} (examiner report)", "Giving the answer in the wrong units"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="ratio and proportion (density, mass)", method="Mass = density × volume.", profile={"answer": "integer"}, gen=q08, orig="648 g")

# ---------------------------------------------------------------- Q09 percentage of a percentage
def q09():
    out = []
    for ctx, p1, p2 in (("a new phone", 60, 85), ("a new park in the town", 45, 80), ("a new school uniform", 90, 70)):
        r = F(p1*p2, 100); assert r.denominator == 1 and r != 56
        if "phone" in ctx: what = "a phone with a large screen"
        elif "park" in ctx: what = "a park with a children's play area"
        else: what = "a uniform with a blazer"
        out.append(sh("new context and percentages", f"Some people were asked if they wanted {ctx}.\n{p1}% of the people said yes.\n{p2}% of the people who said yes wanted {what}.\n\nWhat percentage of the people asked said they wanted {what}?\n\n(Total for Question 9 is 2 marks)", f"{r}%",
          ms(("P1", f"for {p1} × {p2} ÷ 100 oe or for the use of {p1/100:g} × {p2/100:g} (= {float(r)/100:g}) oe"), ("A1", "cao")), [f"{p2}% of {p1}% = {p1/100:g} × {p2/100:g}", f"= {r}%"], ["Giving 0.56-style decimals instead of a percentage (examiner report)", f"Adding or subtracting {p1}% and {p2}% (examiner report)", f"Expressing one percentage as a percentage of the other (examiner report)"], cw="What percentage"))
    return out
U["Q09_U01"] = dict(type="percentages (percentage of a percentage)", method="Multiply the two percentages as decimals.", profile={"answer": "whole-number percentage"}, gen=q09, orig="56%")

# ---------------------------------------------------------------- Q10 trigonometry in two right-angled triangles
def q10():
    out = []
    for ab, B, D in ((7.4, 38, 62), (5.9, 47, 58), (8.3, 33, 49)):
        ac = ab*math.sin(math.radians(B)); dc = ac/math.tan(math.radians(D)); r = round(dc, 1)
        assert abs(dc*10 - math.floor(dc*10) - 0.5) > 0.12 and r != 3.1 and dc != int(dc) and ac > dc
        out.append(sh("new length and angles", f"[Diagram, not accurately drawn: ABD is a triangle. C is a point on BD such that AC is perpendicular to BD (angle ACB = angle ACD = 90°). AB = {ab} cm, angle ABC = {B}° and angle ADC = {D}°.]\n\nWork out the length of DC.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 10 is 3 marks)", f"{r:.1f} cm",
          ms(("P1", f"for using sin to find the length of AC, eg {ab} × sin {B} (= {ac:.2f}...) or a full process to find AC or AD (AD = {ac/math.sin(math.radians(D)):.2f}...)", "Accept rounded or truncated figures"),
             ("P1", f"for a complete process to find a relationship involving DC, eg tan {D} = \"{ac:.2f}\"/DC or DC = \"{ac:.2f}\" ÷ tan {D} or cos {D} = DC/\"{ac/math.sin(math.radians(D)):.2f}\""), ("A1", f"answer in the range {r:.1f} to {r + 0.1:.1f}", "If a correct answer within the range is shown in working but is incorrectly rounded, award full marks")),
          [f"AC = {ab} × sin {B}° = {ac:.3f}...", f"tan {D}° = AC/DC so DC = {ac:.3f}... ÷ tan {D}°", f"DC = {dc:.3f}... = {r:.1f} cm"], ["Not finding AC first, or using AB as if it were the hypotenuse of the triangle with DC", f"Rearranging tan {D} = AC/DC wrongly, giving DC = AC × tan {D} (examiner report)", "Rounding too much earlier in the working (examiner report)", "Not checking that DC should be less than AC when angle D is bigger than 45°" if D > 45 else "Not checking the size of the answer is sensible"], cw="Work out",
          figures=[{"type": "triangle with altitude", "vertices": ["A", "B", "D"], "foot": "C", "AB": ab, "angle_B": B, "angle_D": D, "note": "Diagram NOT accurately drawn"}]))
    return out
U["Q10_U01"] = dict(type="trigonometry (two right-angled triangles)", method="AC = AB sin B, then DC = AC ÷ tan D.", profile={"givens": "1 d.p. length, integer angles", "answer": "1 d.p."}, gen=q10, orig="3.1 cm")

# ---------------------------------------------------------------- Q11 box plots
Q11P = (("the times taken by a group of adults to complete a puzzle", "the times taken by a group of children to complete the same puzzle", "Adults", "Children", "Time (minutes)", "minutes", "time", 10, 60, (18, 24, 27, 33, 41), (22.5, 28, 33, 38, 49.5), "least time", "greatest time"),
        ("the lengths of a group of trout", "the lengths of a group of salmon", "Trout", "Salmon", "Length (cm)", "cm", "length", 25, 65, (30, 35, 38, 42, 50), (33.5, 41, 45, 48, 58.5), "shortest length", "greatest length"),
        ("the heights of the tomato plants in one greenhouse", "the heights of the tomato plants in a second greenhouse", "Greenhouse A", "Greenhouse B", "Height (cm)", "cm", "height", 50, 95, (62, 70, 76, 81, 90), (55.5, 65, 69, 74, 84.5), "least height", "greatest height"))
def q11tab(c):
    d, d2, n1, n2, lab, u, w, lo, hi, A, B, mn, mx = c
    return f"The table shows some information about {d}.\n\n{mn} | {A[0]} {u}\n{mx} | {A[4]} {u}\nmedian | {A[2]} {u}\nlower quartile | {A[1]} {u}\nupper quartile | {A[3]} {u}"
def q11a():
    out = []
    for c in Q11P:
        d, d2, n1, n2, lab, u, w, lo, hi, A, B, mn, mx = c
        assert all(lo < v < hi for v in A + B) and list(A) == sorted(A) and list(B) == sorted(B) and A != (169, 174, 177, 180, 186)
        out.append(sh("new data", f"{q11tab(c)}\n\n(a) On the grid, draw a box plot for the information in the table.\n\n[Grid: the horizontal axis is labelled {lab} and runs from {lo} to {hi}, with 1 small square representing 1 {u} and a labelled line every 5 {u}. The box plot is to be drawn in a row labelled {n1}.]\n\n(3)",
          f"A box plot with a box from {A[1]} to {A[3]} with a line at {A[2]}, and whiskers from {A[1]} down to {A[0]} and from {A[3]} up to {A[4]}",
          ms(("B3", "for a fully correct box plot", "Box can be of any height. Accept ends that are marked (eg line, cross, dot) or defined by the end of the whiskers if clear"), ("(B2", f"for a box plot showing a box and whiskers and at least 3 correctly plotted values from {', '.join(str(v) for v in A)}"), ("(B1", "for at least 2 correctly plotted values including a box or whiskers")),
          ["Read each of the five values from the table", f"Draw a box from the lower quartile ({A[1]}) to the upper quartile ({A[3]}) with a line at the median ({A[2]})", f"Join whiskers to the {mn.split()[0]} ({A[0]}) and the greatest ({A[4]}) values"], ["Misreading the scale of the axis, so only one value is plotted correctly (examiner report)", "Drawing the median line at the middle of the box instead of at the median value", "Drawing the whiskers to the quartiles"], cw="Draw",
          figures=[{"type": "box_plot", "label": n1, "axis": {"label": lab, "min": lo, "max": hi}, "min": A[0], "lq": A[1], "median": A[2], "uq": A[3], "max": A[4], "status": "to be drawn by the student"}]))
    return out
ADJ = {"time": ("generally take longer", "generally take less time"), "length": ("are generally longer", "are generally shorter"), "height": ("are generally taller", "are generally shorter")}
def q11b():
    out = []
    for c in Q11P:
        d, d2, n1, n2, lab, u, w, lo, hi, A, B, mn, mx = c
        medA, medB = A[2], B[2]; iqA, iqB = A[3] - A[1], B[3] - B[1]; rA, rB = A[4] - A[0], B[4] - B[0]
        assert medA != medB and rA != rB
        hi_w, lo_w = ADJ[w]; s1 = f"the plants in {n1}" if w == "height" else f"the {n1.lower()}"; s2 = f"the plants in {n2}" if w == "height" else f"the {n2.lower()}"
        cmpm = f"the median {w} of {s1} ({medA} {u}) is {'greater' if medA > medB else 'lower'} than the median {w} of {s2} ({medB} {u}), so {s1} {hi_w if medA > medB else lo_w}"
        cmps = f"the interquartile range of {s1} ({iqA:g} {u}) is {'the same as' if iqA == iqB else ('greater than' if iqA > iqB else 'smaller than')} the interquartile range of {s2} ({iqB:g} {u})"
        cmpr = f"the range of {s2} ({rB:g} {u}) is {'greater' if rB > rA else 'smaller'} than the range of {s1} ({rA:g} {u})"
        txt = f"{q11tab(c)}\n\n[A box plot has been drawn for {s1} from the information in the table.]\n\nThe box plot below shows the distribution of {d2}.\n\n[The {n2} box plot is drawn on the same axis, {lab}, from {lo} to {hi}. It has left whisker end {B[0]}, left side of the box {B[1]}, median line {B[2]}, right side of the box {B[3]} and right whisker end {B[4]} {u}.]\n\n"
        out.append(sh("new data", f"{txt}(b) Compare the distribution of {d} with the distribution of {d2}.\n\n(2)", f"{cmpm[0].upper() + cmpm[1:]}; {cmps}; {cmpr}",
          ms(("C1", "(ft) for a correct comparison of medians, in context", f"eg the median {w} for {s1} is {'greater' if medA > medB else 'lower'} than the median {w} for {s2}, or {s1} {hi_w if medA > medB else lo_w}"),
             ("C1", "(ft) for a correct comparison of a measure of spread, in context", f"eg the interquartile range of {s1} ({iqA:g}) compared with the {n2} ({iqB:g}), or the range of {s1} ({rA:g}) compared with the {n2} ({rB:g})", "Comparisons for this mark can relate to the range or the IQR", "Simply quoting values for the median and range or IQR is insufficient: they must be compared. For 2 marks, at least one comparison must be in context. Figures need not be seen but if given they must be correct")),
          [f"Medians: {medA} and {medB}", f"IQRs: {iqA:g} and {iqB:g}", f"Ranges: {rA:g} and {rB:g}", "Compare each measure in words and in context"], ["Comparing only the greatest values or the least values (examiner report)", "Quoting values without comparing them (examiner report)", "Not referring to the context, so limiting the answer to one mark (examiner report)", "Using wrong figures in the comparison"], cw="Compare",
          figures=[{"type": "box_plot", "label": n1, "min": A[0], "lq": A[1], "median": A[2], "uq": A[3], "max": A[4]}, {"type": "box_plot", "label": n2, "min": B[0], "lq": B[1], "median": B[2], "uq": B[3], "max": B[4]}]))
    return out
U["Q11_U01"] = dict(type="statistics (drawing a box plot)", method="Plot min, LQ, median, UQ, max; draw box and whiskers.", profile={"givens": "five integers, median off-centre"}, gen=q11a, orig="box plot 169, 174, 177, 180, 186")
U["Q11_U02"] = dict(type="statistics (comparing box plots)", method="Compare a measure of average and a measure of spread, in context.", profile={"answer": "two comparisons"}, gen=q11b, orig="Adults have a higher median; IQRs the same")

# ---------------------------------------------------------------- Q12 expand three brackets
def q12():
    out = []
    for r in ((2, -4, 6), (3, -4, 2), (4, -2, -7)):
        x = sp.Symbol("x"); e = sp.expand((x - r[0])*(x - r[1])*(x - r[2])); c = [int(e.coeff(x, k)) for k in (3, 2, 1, 0)]
        assert c[1:] != [-3, -13, 15] and all(v != 0 for v in c) and c[0] == 1 and any(v < 0 for v in c[1:]) and any(v > 0 for v in c[1:])
        def br(v): return f"(x {'−' if v > 0 else '+'} {abs(v)})"
        first = sp.expand((x - r[0])*(x - r[1])); fc = [int(first.coeff(x, k)) for k in (2, 1, 0)]
        ex = " ".join(br(v) for v in r); final = poly("x", {3: c[0], 2: c[1], 1: c[2], 0: c[3]})
        out.append(sh("new brackets", f"Show that {ex} can be written in the form ax³ + bx² + cx + d\nwhere a, b, c and d are integers.\n\n(Total for Question 12 is 3 marks)", final,
          ms(("M1", f"for a method to find the product of two linear expressions (3 out of 4 terms correct or 4 correct terms ignoring signs), eg {poly('x', {2: 1, 1: fc[1], 0: fc[2]})}", "First product must be quadratic with at least 3 terms but need not be simplified or may be simplified incorrectly"),
             ("M1", "for a complete method to obtain all terms, half of which are correct (ft their first product)"), ("A1", f"for {final} shown")),
          [f"{br(r[0])}{br(r[1])} = {poly('x', {2: 1, 1: fc[1], 0: fc[2]})}", f"Multiply by {br(r[2])} and collect like terms", final], ["Sign errors when collecting terms (examiner report)", "Leaving out terms when multiplying the quadratic by the linear bracket (examiner report)", "Expanding all three brackets at once and missing terms"], cw="Show that"))
    return out
U["Q12_U01"] = dict(type="algebra (expand three brackets)", method="Expand two brackets, then multiply by the third; collect terms.", profile={"roots": "mixed signs", "coefficients": "integers, mixed signs"}, gen=q12, orig="x³ − 3x² − 13x + 15")

# ---------------------------------------------------------------- Q13 algebraic proof
def q13():
    out = []; n = sp.Symbol("n")
    # S1: consecutive oblong numbers
    e = sp.expand(n*(n + 1) + (n + 1)*(n + 2)); assert sp.simplify(e - 2*(n + 1)**2) == 0
    out.append(sh("oblong numbers: sum is twice a square", "An expression for the nth term of the sequence of oblong numbers is n(n + 1)\n\nProve that the sum of any two consecutive oblong numbers is twice a square number.\n\n(Total for Question 13 is 3 marks)", "n(n + 1) + (n + 1)(n + 2) = (n + 1)(2n + 2) = 2(n + 1)², which is twice a square number",
      ms(("M1", "for giving a general term for a consecutive oblong number, eg (n + 1)(n + 2) or (n − 1)n"), ("M1", "for n(n + 1) + (n + 1)(n + 2) or (n − 1)n + n(n + 1) oe"), ("C1", "for completing the proof to show twice a square number, eg 2(n + 1)² or 2n²")),
      ["The next oblong number is (n + 1)(n + 2)", "Add: n(n + 1) + (n + 1)(n + 2) = (n + 1)(2n + 2)", "= 2(n + 1)², twice a square number"], ["Substituting values for n, which is not a proof (examiner report)", "Writing the next term as n + 1(n + 2) with missing brackets (examiner report)", "Expanding to 2n² + 4n + 2 but not factorising it"], cw="Prove"))
    # S2: difference of squares of consecutive triangular numbers
    T = lambda m: m*(m + 1)/2
    e = sp.expand(T(n + 1)**2 - T(n)**2); assert sp.simplify(e - (n + 1)**3) == 0
    out.append(sh("triangular numbers: difference of squares is a cube", "An expression for the nth term of the sequence of triangular numbers is n(n + 1)/2\n\nProve that the difference between the squares of any two consecutive triangular numbers is a cube number.\n\n(Total for Question 13 is 3 marks)", "[(n + 1)(n + 2)/2]² − [n(n + 1)/2]² = (n + 1)²[(n + 2)² − n²]/4 = (n + 1)²(4n + 4)/4 = (n + 1)³, which is a cube number",
      ms(("M1", "for giving a general term for a consecutive triangular number, eg (n + 1)(n + 2)/2 or (n − 1)n/2"), ("M1", "for [(n + 1)(n + 2)/2]² − [n(n + 1)/2]² oe, or a method to factorise as a difference of two squares"), ("C1", "for completing the proof to show a cube number, eg (n + 1)³")),
      ["The next triangular number is (n + 1)(n + 2)/2", "Difference of squares: [(n + 1)(n + 2)/2]² − [n(n + 1)/2]² = (n + 1)²[(n + 2)² − n²]/4", "(n + 2)² − n² = 4n + 4, so the result is (n + 1)²(4n + 4)/4 = (n + 1)³"], ["Substituting values for n, which is not a proof (examiner report)", "Writing the next term as n + 1(n + 2)/2 with missing brackets (examiner report)", "Squaring only the numerator, or expanding (n + 2)² − n² incorrectly"], cw="Prove"))
    # S3: even numbers, sum of squares
    e = sp.expand((2*n)**2 + (2*n + 2)**2); assert sp.simplify(e - (8*n*(n + 1) + 4)) == 0
    out.append(sh("even numbers: sum of squares", "An expression for the nth even number is 2n\n\nProve that the sum of the squares of any two consecutive even numbers is 4 more than a multiple of 8.\n\n(Total for Question 13 is 3 marks)", "(2n)² + (2n + 2)² = 4n² + 4n² + 8n + 4 = 8n² + 8n + 4 = 8n(n + 1) + 4, which is 4 more than a multiple of 8",
      ms(("M1", "for giving a general term for a consecutive even number, eg 2n + 2 or 2(n + 1) or 2n − 2"), ("M1", "for (2n)² + (2n + 2)² or (2n − 2)² + (2n)² oe"), ("C1", "for completing the proof, eg 8n² + 8n + 4 = 8(n² + n) + 4, which is 4 more than a multiple of 8")),
      ["The next even number is 2n + 2", "Sum of squares: (2n)² + (2n + 2)² = 8n² + 8n + 4", "= 8(n² + n) + 4"], ["Substituting values for n, which is not a proof (examiner report)", "Squaring (2n + 2) as 4n² + 4", "Stopping at 8n² + 8n + 4 without a conclusion"], cw="Prove"))
    return out
U["Q13_U01"] = dict(type="algebra (proof with consecutive terms)", method="General term, build the expression, expand and factorise to show the form.", profile={"answer": "statement of a proof"}, gen=q13, orig="(n + 1)² is a square number")

# ---------------------------------------------------------------- Q14 cosine rule then sector area
def q14():
    out = []
    for ab, ao, A, th in ((8, 5, 40, 70), (11, 7, 28, 65), (10, 7, 50, 110)):
        ob2 = ab*ab + ao*ao - 2*ab*ao*math.cos(math.radians(A)); ob = math.sqrt(ob2); area = th/360*math.pi*ob2; a3 = sfig(area)
        assert not a3.endswith("0") and 10 <= area < 100 and a3 != "19.9" and ab > ao
        u = float(a3[-1]); step = 0.1
        lo, hi = float(a3) - step, float(a3) + step
        out.append(sh("new lengths and angles", f"[Diagram, not accurately drawn: OAB is a triangle with AB = {ab} cm, AO = {ao} cm and angle OAB = {A}°. OBC is a sector of a circle, centre O, with angle BOC = {th}°.]\n\nCalculate the area of OBC.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 14 is 4 marks)", f"{a3} cm²",
          ms(("P1", f"for substituting into the cosine rule to find OB, eg (OB²) = {ab}² + {ao}² − 2 × {ab} × {ao} × cos {A}"), ("P1", f"for using the correct order of operations, eg {ab*ab} + {ao*ao} − {2*ab*ao*math.cos(math.radians(A)):.2f} (= {ob2:.1f}...)", f"May be implied by OB = {ob:.2f}..., values may be rounded or truncated"),
             ("P1", f"for a process to find the area of the sector, eg {th}/360 × π × \"{ob:.2f}...\"²"), ("A1", f"for answer in the range {lo:.1f} to {hi:.1f}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"OB² = {ab}² + {ao}² − 2 × {ab} × {ao} × cos {A}° = {ob2:.2f}...", f"Area = {th}/360 × π × OB² = {area:.3f}...", f"{a3} cm²"], [f"Calculating {ab*ab + ao*ao} − {2*ab*ao} cos {A}... in the wrong order, eg {ab} cos {A} (examiner report)", "Using OB² as the radius of the sector instead of OB (examiner report)", f"Using 1/4 or another fraction instead of {th}/360 (examiner report)", f"Assuming the radius of the circle is {ao} cm (examiner report)"], cw="Calculate",
          figures=[{"type": "triangle and sector", "triangle": "OAB", "AB": ab, "AO": ao, "angle_A": A, "sector": "OBC", "angle_BOC": th, "note": "Diagram NOT accurately drawn"}]))
    return out
U["Q14_U01"] = dict(type="trigonometry (cosine rule then sector area)", method="Cosine rule for OB; sector area = θ/360 × π × OB².", profile={"givens": "integer lengths and angles", "answer": "3 s.f., 1 d.p."}, gen=q14, orig="19.9 cm²")

# ---------------------------------------------------------------- Q15 difference of two squares
def q15a():
    out = []
    for a, b in (("x", "y"), ("p", "q"), ("m", "n")):
        out.append(sh("new letters", f"(a) Factorise {a}² − {b}²\n\n(1)", f"({a} − {b})({a} + {b})", ms(("B1", f"for ({a} − {b})({a} + {b}) oe")), ["Difference of two squares: a² − b² = (a − b)(a + b)"], [f"Writing ({a} − {b})² (examiner report)", f"Writing ({a} − {b})({a} − {b})", "Giving only one bracket"], cw="Factorise"))
    return out
def q15b():
    out = []
    for k in (50, 30, 60):
        m = k//2; lo, hi = 2**m - 1, 2**m + 1; assert k % 2 == 0 and k != 40 and lo*hi == 2**k - 1
        out.append(sh("new power of 2", f"[Part (a) asked for the factorisation of a² − b².]\n\n(b) Show that 2{sup(k)} − 1 is the product of two consecutive odd numbers.\n\n(2)", f"2{sup(k)} − 1 = (2{sup(m)})² − 1² = (2{sup(m)} − 1)(2{sup(m)} + 1); 2{sup(m)} is even so 2{sup(m)} − 1 and 2{sup(m)} + 1 are consecutive odd numbers",
          ms(("M1", f"for factorising the expression, eg (2{sup(m)} − 1)(2{sup(m)} + 1) or for (2{sup(k)} =) (2{sup(m)})²", f"Note that {lo} and {hi} earns 2 marks as an alternative approach"), ("C1", f"for an explanation, eg 2{sup(m)} is even so 2{sup(m)} − 1 and 2{sup(m)} + 1 are odd (leading to the conclusion)")),
          [f"2{sup(k)} = (2{sup(m)})²", "Use a² − b² = (a − b)(a + b) with a = 2" + sup(m) + " and b = 1", f"2{sup(m)} is even, so the numbers either side of it are consecutive odd numbers"], ["Not linking the factorisation in part (a) to the number (examiner report)", "Writing (2n + 1)(2n − 1) without connecting it to the given number (examiner report)", "Not saying why the two numbers are odd"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="algebra (difference of two squares)", method="a² − b² = (a − b)(a + b).", profile={"answer": "two brackets"}, gen=q15a, orig="(a − b)(a + b)")
U["Q15_U02"] = dict(type="algebra (difference of two squares applied to a number)", method="Write 2^k − 1 as (2^(k/2))² − 1 and factorise.", profile={"givens": "even power of 2", "answer": "product of two consecutive odd numbers"}, gen=q15b, orig="(2²⁰ − 1)(2²⁰ + 1)")

# ---------------------------------------------------------------- Q16 enlargement, negative scale factor
Q16P = ((-2, (1, -1), ((-2, 0), (0, 0), (-1, 3))), (-3, (1, 0), ((2, 1), (4, 1), (3, 3))), (-2, (-1, 2), ((1, 0), (3, 0), (2, 3))))
def q16():
    out = []
    for k, c, T in Q16P:
        img = [(c[0] + k*(p[0] - c[0]), c[1] + k*(p[1] - c[1])) for p in T]
        assert all(-9 <= v <= 9 for p in T + tuple(img) for v in p) and k < 0
        fp = lambda L: ", ".join(f"({x}, {y})".replace("-", "−") for x, y in L)
        # centre outside the object triangle
        out.append(sh("new triangle, centre and scale factor", f"[Triangle T is drawn on a grid with x and y both from −9 to 9. Its vertices are {fp(T)}]\n\nOn the grid, enlarge triangle T by scale factor {k} with centre of enlargement ({c[0]}, {c[1]})\n\n(Total for Question 16 is 2 marks)".replace("-", "−"), f"Triangle with vertices {fp(img)}",
          ms(("M1", f"for the correct shape in the correct orientation in the wrong position or for two correct points, eg {fp(img[:2])}"), ("A1", "cao")),
          [f"Each vertex moves to {abs(k)} times its distance from the centre, on the opposite side", "Vector from the centre to each vertex × " + str(k), f"Image vertices {fp(img)}"], [f"Using a positive scale factor of {abs(k)}", f"Using scale factor 1/{abs(k)} or −1/{abs(k)} (examiner report)", "Counting squares carelessly, so that vertices are one square out (examiner report)", "Enlarging from the wrong centre"], cw="Enlarge",
          figures=[{"type": "triangle on grid", "grid": [-9, 9], "object": [list(p) for p in T], "image": [list(p) for p in img], "centre": list(c), "scale_factor": k}]))
    return out
U["Q16_U01"] = dict(type="transformations (enlargement, negative scale factor)", method="Multiply each centre-to-vertex vector by the scale factor.", profile={"scale factor": "negative integer", "answer": "triangle with integer vertices"}, gen=q16, orig="(6, −2), (4, 4), (8, 4)")

# ---------------------------------------------------------------- Q17 gradient of a curve by tangent
Q17P = (("volume of water, V litres, in a tank", "Volume (litres)", "Time (minutes)", lambda t: 1.4*t**3, lambda t: 4.2*t**2, 3.5, "litres per minute", "the rate at which the volume of water in the tank is changing (the rate at which water is flowing in)", "minutes", "litres"),
        ("mass, M grams, of a plant", "Mass (grams)", "Time (weeks)", lambda t: 2.5*1.8**t, lambda t: 2.5*math.log(1.8)*1.8**t, 2, "grams per week", "the rate of growth of the plant (how fast its mass is increasing)", "weeks", "grams"),
        ("number of bacteria, N thousand, in a dish", "Number of bacteria (thousands)", "Time (hours)", lambda t: 0.35*t**4, lambda t: 1.4*t**3, 3, "thousand per hour", "the rate at which the number of bacteria is increasing (the rate of growth of the population)", "hours", "thousand"))
def q17tab(c):
    what, ylab, xlab, f, g, t0, rate, meaning, tu, yu = c
    ts = [i/2 for i in range(9)]
    return f"[The graph of {what}, against time, is a smooth curve that gets steeper. It is drawn on a grid with {xlab.lower().split(' (')[0]} on the horizontal axis from 0 to 4 and {ylab.lower().split(' (')[0]} on the vertical axis from 0 to 100. Points on the curve:\n\n{xlab} | " + " | ".join(f"{t:g}" for t in ts) + f"\n{ylab} | " + " | ".join(f"{f(t):.1f}" for t in ts) + "]"
def q17a():
    out = []
    for c in Q17P:
        what, ylab, xlab, f, g, t0, rate, meaning, tu, yu = c
        d0 = f(t0); gr = g(t0); tx = t0 - d0/gr; lo, hi = 0.92*gr, 1.08*gr
        assert f(4) < 100 and 3.4 < gr and gr != 18 and tx > 0
        fmt = (lambda v: f"{v:.1f}") if gr < 10 else (lambda v: f"{v:.0f}")
        ta, tb = t0 - 0.5, t0 + 0.5; ya, yb = round(f(ta), 1), round(f(tb), 1); ch = (yb - ya)/(tb - ta)
        assert lo <= ch <= hi and ya < yb
        out.append(sh("new curve and time", f"Here is a graph of the {what}.\n\n{q17tab(c)}\n\n(a) Find an estimate of the gradient of the graph at time {t0:g} {tu}.\nYou must show how you get your answer, for example by using values from the table.\n\n(3)", f"About {fmt(gr)} {rate}",
          ms(("M1", f"for a method to estimate the tangent at {xlab.split(' (')[0].lower()} = {t0:g}, eg a tangent through two stated points such as ({tx:.1f}, 0) and ({t0:g}, {d0:.1f}), or two table values either side of {t0:g}, eg ({ta:g}, {ya:.1f}) and ({tb:g}, {yb:.1f})", "A tangent drawn on a copy of the graph is also acceptable; a drawing is not required if the points used are stated"), ("M1", f"(dep M1) for a complete method to find the gradient, eg ({d0:.1f} − 0) ÷ ({t0:g} − {tx:.1f}) (= {d0/(t0 - tx):.1f}) or ({yb:.1f} − {ya:.1f}) ÷ ({tb:g} − {ta:g}) (= {fmt(ch)})"), ("A1", f"for an answer in the range {fmt(lo)} to {fmt(hi)}, or ft an acceptable method", "Award 0 marks for a correct answer (in the range) with no (or incorrect) supportive working")),
          [f"Estimate the tangent at {t0:g} {tu}, eg using the table values either side: ({ta:g}, {ya:.1f}) and ({tb:g}, {yb:.1f})", f"Gradient = change up ÷ change across = ({yb:.1f} − {ya:.1f}) ÷ ({tb:g} − {ta:g}) = {fmt(ch)}, so about {fmt(gr)}", "Check the answer is sensible: the graph gets steeper"], ["Not drawing a tangent at the given time (examiner report)", "Rounding values too early, thinking \"estimate\" means round (examiner report)", "Not using the scales on the axes correctly (examiner report)", "Using change across ÷ change up (examiner report)", "Using two table values far apart on either side, so the chord is not close to the tangent"], cw="Find",
          figures=[{"type": "curve graph", "x_label": xlab, "y_label": ylab, "points": [[t/2, round(f(t/2), 1)] for t in range(9)], "tangent_at": t0}]))
    return out
def q17b():
    out = []
    for c in Q17P:
        what, ylab, xlab, f, g, t0, rate, meaning, tu, yu = c
        out.append(sh("new context (rate, not speed)", f"Here is a graph of the {what}, against time.\n\n(b) What does the gradient of the graph represent?\n\n(1)", meaning[0].upper() + meaning[1:],
          ms(("C1", f"eg {meaning.split(' (')[0]}", "Award if extra information is given provided not contradictory", f"Accept: {rate} at that point")), [f"Gradient = change in {ylab.split(' (')[0].lower()} ÷ change in time", "So it is a rate of change"], ["Saying speed or acceleration when the graph is not distance against time (examiner report: acceleration was the common error)", "Giving the total or the units only", "Saying how steep the graph is"], cw="What"))
    return out
U["Q17_U01"] = dict(type="graphs (gradient of a curve by tangent)", method="Draw a tangent at the point; find rise ÷ run using the axis scales.", profile={"answer": "estimate within about 8% tolerance"}, gen=q17a, orig="16.5 to 19.5")
U["Q17_U02"] = dict(type="graphs (meaning of a gradient)", method="Gradient = rate of change of the vertical quantity per unit of the horizontal quantity.", profile={"answer": "statement"}, gen=q17b, orig="speed")

# ---------------------------------------------------------------- Q18 frustum surface area
def q18():
    out = []
    for R, L, l in ((4, 15, 6), (6, 20, 8), (7, 20, 12)):
        r2 = F(R*l, L); assert r2.denominator in (5, 1, 10) and not is_int(r2) and terminates(r2) and l < L
        csa = math.pi*R*L - math.pi*float(r2)*l; tot = csa + math.pi*R*R + math.pi*float(r2)**2; a3 = sfig(tot).rstrip('.'); assert not a3.endswith("0") and a3 not in ("98.8",)
        lo, hi = float(a3) - 0.1, float(a3) + 0.1
        if tot >= 100: lo, hi = float(a3) - 1, float(a3) + 1
        sf = "{:.0f}" if tot >= 100 else "{:.1f}"
        out.append(sh("new lengths", f"A solid frustum is made by removing a small cone from a large cone.\n\n[Diagram: a large cone with base radius {R} cm and slant height {L} cm. A small cone with slant height {l} cm, on the same axis as the large cone, has been cut off the top, leaving a frustum with a circular base of radius {R} cm and a smaller circular top. The formula box shows: curved surface area of cone = πrl, where r is the base radius and l is the slant height.]\n\nThe slant height of the small cone is {l} cm.\nThe slant height of the large cone is {L} cm.\nThe radius of the base of the large cone is {R} cm.\n\nCurved surface area of cone = πrl\n\nCalculate the total surface area of the frustum.\nGive your answer correct to 3 significant figures.\n\n(Total for Question 18 is 5 marks)", f"{a3} cm²",
          ms(("P1", f"for a process to find the radius of the top of the frustum, eg {l} ÷ {L} × {R} (= {dec(r2)})", "Accept rounded or truncated values"), ("P1", f"for a process to find the curved surface area of the frustum, eg {R} × π × {L} − \"{dec(r2)}\" × π × {l} (= {csa:.1f}...)", "Accept multiples of π for process marks"),
             ("P1", f"for a process to find the area of either circular face, eg π × {R}² (= {math.pi*R*R:.2f}...) or π × \"{dec(r2)}\"² (= {math.pi*float(r2)**2:.2f}...)"), ("P1", f"for a process to find the curved surface area + the area of at least one circular face, eg {R} × π × {L} − \"{dec(r2)}\" × π × {l} + π × {R}² (= {csa + math.pi*R*R:.1f}...)"),
             ("A1", f"for an answer in the range {sf.format(lo)} to {sf.format(hi)}", "If a correct answer within the range is shown in working but incorrectly rounded award full marks")),
          [f"Radius of the top = {l}/{L} × {R} = {dec(r2)} cm", f"Curved surface of frustum = π × {R} × {L} − π × {dec(r2)} × {l} = {csa:.2f}...", f"Add the two circles: π × {R}² + π × {dec(r2)}² = {math.pi*R*R + math.pi*float(r2)**2:.2f}...", f"Total = {tot:.3f}... = {a3} cm²"],
          [f"Halving the base radius instead of using the ratio {l}/{L} (examiner report)", "Subtracting the whole surface area of the small cone from the large cone, so the top circle is missed (examiner report)", "Finding only the curved surface area, or leaving out one circular face", "Using the vertical height instead of the slant height in πrl"], cw="Calculate",
          figures=[{"type": "frustum", "base_radius": R, "large_slant": L, "small_slant": l, "top_radius": float(r2), "note": "Diagram NOT accurately drawn"}]))
    return out
U["Q18_U01"] = dict(type="mensuration (surface area of a frustum)", method="Top radius by similar cones; curved surface by subtraction; add both circular faces.", profile={"givens": "integers", "top radius": "1 d.p. decimal", "answer": "3 s.f."}, gen=q18, orig="98.8 cm²")

# ---------------------------------------------------------------- Q19 spotting an error in an exponential graph
def q19():
    return [
      sh("graph stops early", "Rhys needs to draw the graph of y = 2ˣ for 0 ≤ x ≤ 5\n\nHe draws the graph shown on the grid.\n\n[The grid has x from 0 to 6 and y from 0 to 34. Rhys's graph is a smooth curve through (0, 1), (1, 2), (2, 4), (3, 8) and (4, 16). The curve stops at x = 4.]\n\nWrite down one thing Rhys has done wrong.\n\n(Total for Question 19 is 1 mark)",
         "He has stopped at x = 4: the graph should continue to x = 5, where y = 32", ms(("C1", "for explanation", "Acceptable: the graph should go up to x = 5; it should go through (5, 32); it stops too soon; it does not cover the whole range", "Not acceptable: the graph has been drawn wrong; the axes are not labelled")),
         ["Check the points against 2⁰ = 1, 2¹ = 2 ... 2⁵ = 32", "Check the range of x asked for"], ["Saying the graph has been drawn wrong (too vague) (examiner report)", "Saying the axes are not labelled (examiner report)"], cw="Write down"),
      sh("wrong curve (y = 2^x drawn instead of 4^x)", "Amira needs to draw the graph of y = 4ˣ for 0 ≤ x ≤ 3\n\nShe draws the graph shown on the grid.\n\n[The grid has x from 0 to 4 and y from 0 to 70. Amira's graph is a smooth curve through (0, 1), (1, 2), (2, 4) and (3, 8).]\n\nWrite down one thing Amira has done wrong.\n\n(Total for Question 19 is 1 mark)",
         "When x = 1, y should be 4 (not 2): the graph should go through (1, 4), (2, 16) and (3, 64)", ms(("C1", "for explanation", "Acceptable: it should go through (1, 4); 4¹ = 4 not 2; at x = 3, y should be 64; she has drawn y = 2ˣ", "Not acceptable: the graph has been drawn wrong; the axes are not labelled")),
         ["Substitute x = 1, 2, 3 into y = 4ˣ", "Compare with the points on the graph"], ["Saying the graph has been drawn wrong (too vague) (examiner report)", "Saying the graph should start at 1 (too vague, and it does start at 1) (examiner report)"], cw="Write down"),
      sh("points joined with straight lines", "Jon needs to draw the graph of y = 3ˣ for 0 ≤ x ≤ 3\n\nHe plots the points (0, 1), (1, 3), (2, 9) and (3, 27) correctly. He then joins them with straight line segments.\n\n[The grid has x from 0 to 4 and y from 0 to 30. Jon's graph is made of three straight line segments joining the four points.]\n\nWrite down one thing Jon has done wrong.\n\n(Total for Question 19 is 1 mark)",
         "He should have drawn a smooth curve, not straight lines between the points", ms(("C1", "for explanation", "Acceptable: it should be a smooth curve; it is not a curve; the points should not be joined with straight lines", "Not acceptable: the graph has been drawn wrong; the axes are not labelled; a point is wrong")),
         ["The graph of y = 3ˣ is a smooth curve that gets steeper", "Join plotted points with a smooth curve"], ["Saying the graph has been drawn wrong (too vague) (examiner report)", "Saying a point is plotted wrongly when all four are correct"], cw="Write down")]
U["Q19_U01"] = dict(type="graphs (error in an exponential graph)", method="Check key points of y = a^x against the drawn graph.", profile={"answer": "statement"}, gen=q19, orig="It should go through (0, 1), not (0, 0)")

# ---------------------------------------------------------------- Q20 recurring decimal proof
def q20():
    out = []
    for d, ef in ((2, 45), (4, 16), (6, 12)):
        val = F(99*d + ef, 990); num = 99*d + ef
        assert val != F(61, 495) and val.denominator not in (990,) and ef % 11 != 0 and ef // 10 != ef % 10
        N = 100*d + ef; diff = N - d; assert diff == num and 990*val == diff
        s = f"0.{d}{ef}{ef}…"; s10 = f"{d}.{ef}{ef}…"; s1000 = f"{N}.{ef}{ef}…"
        out.append(sh("new decimal", f"Prove algebraically that 0.{d}{ef} (with the {ef} recurring, ie {s}) can be written as {val.numerator}/{val.denominator}\n\n(Total for Question 20 is 3 marks)", f"x = {s}; 1000x − 10x = {s1000} − {s10} = {diff}; 990x = {diff}; x = {diff}/990 = {val.numerator}/{val.denominator}",
          ms(("M1", f"for (10x =) {s10} or (1000x =) {s1000}", "Any recurring notation acceptable throughout. Proofs with terminating decimals (at least 5 figures) score M1M1C0"),
             ("M1", f"(dep M1) for a method using two recurring decimals that leads to a terminating decimal difference, using correct multiples of x, eg (1000x − 10x =) {s1000} − {s10} (= {diff}) or {diff}/990"), ("C1", f"for completing the algebra to {val.numerator}/{val.denominator}")),
          [f"Let x = {s}", f"10x = {s10} and 1000x = {s1000}", f"1000x − 10x = {diff}, so 990x = {diff}", f"x = {diff}/990 = {val.numerator}/{val.denominator}"], ["Not showing that the decimals recur, eg writing terminating decimals (examiner report)", "Subtracting multiples of x whose recurring parts do not line up", "Not simplifying the fraction to the form asked for"], cw="Prove"))
    return out
U["Q20_U01"] = dict(type="number (recurring decimal to fraction, proof)", method="Multiply by 10 and 1000, subtract to remove the recurring part.", profile={"answer": "fraction that simplifies from n/990"}, gen=q20, orig="61/495")

# ---------------------------------------------------------------- Q21 equation with algebraic fractions
Q21P = ((1, 5, 5, 1, 3), (1, 5, 3, 2, 2), (3, 5, 1, 2, 2))   # A/(x+p) + B/(c - d x) = 1
def q21():
    out = []; x = sp.Symbol("x")
    for A, p, B, c, d in Q21P:
        sol = sp.solve(sp.Eq(A/(x + p) + B/(c - d*x), 1), x); assert len(sol) == 2
        quad = sp.expand(((x + p)*(c - d*x) - A*(c - d*x) - B*(x + p))*-1); qa, qb, qc = (int(quad.coeff(x, k)) for k in (2, 1, 0))
        assert qa > 0 and sp.gcd_list([qa, qb, qc]) == 1 and all(s not in (-p, F(c, d)) for s in sol)
        roots = sorted(F(int(s.p), int(s.q)) for s in sol); assert roots != [-2, F(-3, 2)] and sum(is_int(r) for r in roots) == 1 and all(r < 1 for r in roots)
        A_ = '' if A == 1 else A; B_ = '' if B == 1 else B; fac = sp.factor(quad); first = sp.expand((x + p)*(c - d*x))
        rt = lambda r: ("−" if r < 0 else "") + (str(abs(r.numerator)) if r.denominator == 1 else f"{abs(r.numerator)}/{r.denominator}")
        out.append(sh("new fractions", f"Solve  {A}/(x + {p}) + {B}/({c} − {d}x) = 1\n\n(Total for Question 21 is 4 marks)".replace("1/(", "1/(") , f"x = {rt(roots[0])} and x = {rt(roots[1])}",
          ms(("M1", f"for writing a correct equation without fractions, eg ({c} − {d}x){' × ' + str(A) if A != 1 else ''} + {B_}(x + {p}) = ({c} − {d}x)(x + {p}) oe"), ("M1", f"for simplifying to a correct equation in the form ax² + bx + c (= 0), eg {poly('x', {2: qa, 1: qb, 0: qc})} (= 0)"),
             ("M1", f"for a method to solve a correct quadratic equation, eg {str(fac).replace('**2', '²').replace('*', '')} (= 0) or correct substitution into the formula or for correctly completing the square"), ("A1", f"for {rt(roots[0])} and {rt(roots[1])} oe")),
          [f"Multiply every term by (x + {p})({c} − {d}x)", f"{A_}({c} − {d}x) + {B_}(x + {p}) = (x + {p})({c} − {d}x)", f"{poly('x', {2: qa, 1: qb, 0: qc})} = 0", f"x = {rt(roots[0])} or x = {rt(roots[1])}"],
          ["Combining the fractions on the left first instead of multiplying through, and making errors (examiner report)", "Sign errors when collecting terms to one side (examiner report)", "Substituting three negative values for a, b and c in the quadratic formula (examiner report: multiply through by −1 first)", "Incorrect factorisation of the quadratic (examiner report)"], cw="Solve"))
    return out
U["Q21_U01"] = dict(type="algebra (equation with algebraic fractions)", method="Multiply through by both denominators, form a quadratic, solve.", profile={"solutions": "two distinct rationals, one integer and one non-integer fraction"}, gen=q21, orig="−2 and −3/2")

# ---------------------------------------------------------------- Q22 parallel vectors
def co(n): return '' if n == 1 else n
Q22P = (((3, 1), (5, 2), (13, 5)), ((6, 1), (2, 1), (14, 5)), ((4, 5), (8, 3), (11, 5)))
def q22():
    out = []; a, b, k = sp.symbols("a b k")
    for v1, v2, t in Q22P:
        sol = sp.solve([a*v1[0] + b*v2[0] - k*t[0], a*v1[1] + b*v2[1] - k*t[1]], [a, b], dict=True)[0]
        m = sp.simplify(sol[b]/sol[a]); assert m.is_Integer and m != 3 and m > 1
        sa, sb = sol[a], sol[b]
        def kk(e):
            c = sp.simplify(e/k); return "k" if c == 1 else (f"{'' if c.p == 1 else c.p}k/{c.q}" if c.q != 1 else f"{c.p}k") if c.is_Rational else str(e)
        mm = int(m)
        out.append(sh("new vectors", f"Given that the vector a({v1[0]}, {v1[1]}) + b({v2[0]}, {v2[1]}) is parallel to the vector ({t[0]}, {t[1]})\nfind an expression for b in terms of a.\n\n[All of the vectors in brackets are column vectors: the top number is written first.]\n\n(Total for Question 22 is 3 marks)", f"b = {mm}a",
          ms(("P1", f"for a({v1[0]}, {v1[1]}) + b({v2[0]}, {v2[1]}) = k({t[0]}, {t[1]}) oe, or for setting up a linear equation in a or b, eg {co(v1[0])}a + {co(v2[0])}b = {t[0]}k or {co(v1[1])}a + {co(v2[1])}b = {t[1]}k, k ≠ 0, 1, or for {co(v1[0])}a + {co(v2[0])}b = {t[0]} and {co(v1[1])}a + {co(v2[1])}b = {t[1]}", "Accept any non zero value substituted for k"),
             ("P1", f"for a process to solve the simultaneous equations to get b = {kk(sb)} and a = {kk(sa)}, or both {co(v1[0])}a + {co(v2[0])}b = {t[0]}k and {co(v1[1])}a + {co(v2[1])}b = {t[1]}k with a process to eliminate k"), ("A1", f"for b = {mm}a oe")),
          [f"{co(v1[0])}a + {co(v2[0])}b = {t[0]}k and {co(v1[1])}a + {co(v2[1])}b = {t[1]}k", f"Solve for a and b in terms of k: a = {kk(sa)}, b = {kk(sb)}", f"So b = {mm}a"], ["Forming simultaneous equations but using only one of them (examiner report)", "Finding the values of a and b in terms of k but not giving b in terms of a (examiner report)", "Not introducing the scalar multiple k for the parallel vector"], cw="Find"))
    return out
U["Q22_U01"] = dict(type="vectors (parallel column vectors)", method="Set the combination equal to k times the vector, solve simultaneously for a and b, then relate b to a.", profile={"givens": "positive integers", "answer": "b = integer × a"}, gen=q22, orig="b = 3a")

# ---------------------------------------------------------------- Q23 tangent to a circle at P: is the claimed intercept right?
Q23P = (("Sam", 10, (-8, 6)), ("Priya", 13, (-5, 12)), ("Jo", 15, (-9, 12)))
def ng(s):
    s = str(s); return f"({s})" if s.startswith('-') else s
def fsm(x): return fs(x).replace("-", "−")
def q23():
    out = []
    for nm, r, (px, py) in Q23P:
        assert px*px + py*py == r*r and px < 0 < py
        X = F(r*r, px); gr = F(py, px); gt = -1/gr; assert X != -8 and X < 0 and terminates(X)
        gq = F(py, 1)/(px - X)
        assert gq == gt
        eqc = F(py) - gt*px     # y = gt x + eqc
        out.append(sh("new circle and point; claim is correct (flipped)", f"A circle has equation x² + y² = {r*r}\nThe point P with coordinates ({px}, {py}) lies on the circle.\n\n{nm} says that the tangent to the circle at P crosses the x-axis at the point ({dec(X)}, 0)\n\nIs {nm} correct?\nYou must show how you get your answer.\n\n(Total for Question 23 is 4 marks)".replace("-", "−").replace("x−axis", "x-axis"), f"Yes: the tangent has gradient {fsm(gt)} and equation y = {fsm(gt)}x + {fsm(eqc)}, which crosses the x-axis at x = {dec(X)}".replace("-", "−").replace("+ −", "− ").replace("x−axis", "x-axis"),
          ms(("P1", f"for a first step, eg to find the gradient of the line (radius) joining (0, 0) to ({px}, {py}), eg ({py} − 0)/({px} − 0) (= {fsm(gr)})  OR  finds the length² for one side of the triangle, eg ({px} − {ng(dec(X))})² + {py}² (= {dec((px - X)**2 + py**2)}) or {ng(px)}² + {py}² (= {r*r}) or {dec(X*X)}", "Alternative processes may be seen and should be duly credited"),
             ("P1", f"for a second step, eg to find the gradient of the tangent, eg −1 ÷ \"{fsm(gr)}\" (= {fsm(gt)})  OR  finds the length² for two sides of the triangle"),
             ("P1", f"for a third step, eg to find the gradient of the line joining ({dec(X)}, 0) to ({px}, {py}), ({py} − 0)/({px} − {ng(dec(X))}) (= {fsm(gq)}), or finds the equation of the tangent, eg y = {fsm(gt)}x + {fsm(eqc)}  OR  for a process to use Pythagoras' rule, eg {r*r} + {dec((px - X)**2 + py**2)} (= {dec(r*r + (px - X)**2 + py**2)})"),
             ("C1", f"for Yes from correct figures and a complete process, eg the gradients of the tangent and of the line joining ({dec(X)}, 0) to ({px}, {py}) are both {fsm(gt)}, or the tangent crosses the x-axis at x = {dec(X)}, or {r*r} + {dec((px - X)**2 + py**2)} = {dec(X*X)}", "Award 0 marks for Yes without complete and correct supportive working")),
          [f"Gradient of OP = {py}/{px if px > 0 else f'({px})'} = {fsm(gr)}", f"Tangent is perpendicular to OP: gradient = {fsm(gt)}", f"Tangent: y − {py} = {fsm(gt)}(x {'+' if px < 0 else '−'} {abs(px)}), which gives y = 0 when x = {dec(X)}", f"This is the point claimed, so {nm} is correct"],
          ["Using the gradient of the radius as the gradient of the tangent", "Using the negative reciprocal wrongly (not turning the fraction upside down and changing the sign)", "Finding the equation of the tangent but not reaching a conclusion about the point (examiner report)", "Using Pythagoras' rule but not showing the triangle is right-angled or not (examiner report)", "Saying Yes without supporting figures"], cw="Is correct", 
          figures=[{"type": "circle with tangent", "centre": [0, 0], "radius": r, "P": [px, py], "claimed_x_intercept": float(X)}]))
    return out
U["Q23_U01"] = dict(type="algebra and geometry (tangent to a circle, claim to check)", method="Gradient of radius, perpendicular gradient, tangent equation, find x-intercept, compare.", profile={"point": "integer coordinates, x negative, y positive", "claimed intercept": "terminating decimal"}, gen=q23, orig="No (tangent crosses at (−25/3, 0))")

# ---------------------------------------------------------------- Q24 probability with algebra (two counters, same colour)
Q24P = ((3, 4, ("red", "yellow", "white"), "Kwame"), (5, 3, ("orange", "purple", "green"), "Ingrid"), (7, 2, ("pink", "blue", "green"), "Rashid"))
def q24():
    out = []; x = sp.Symbol("x")
    for k, b, (c1, c2, c3), nm in Q24P:
        y = k*x; g = y - x - b
        num = sp.expand(x*(x - 1) + b*(b - 1) + g*(g - 1)); den = sp.expand(y*(y - 1))
        nc = [int(num.coeff(x, i)) for i in (2, 1, 0)]; dc = [int(den.coeff(x, i)) for i in (2, 1)]
        assert sp.gcd_list(nc + dc) == 1 and (k, b) != (3, 5) and nc[0] > 0
        gs = sp.expand(g); gcoef = int(gs.coeff(x, 1)); gconst = int(gs.coeff(x, 0)); assert gcoef == k - 1 and gconst == -b
        ans = f"({poly('x', {2: nc[0], 1: nc[1], 0: nc[2]})})/({poly('x', {2: dc[0], 1: dc[1]})})"
        p_g = f"({gcoef}x − {b})/({k}x)"; p_g2 = f"({gcoef}x − {b + 1})/({k}x − 1)"
        out.append(sh("new ratio, counters and colours", f"There is a total of y counters in a box.\nThere are x {c1} counters and {b} {c2} counters in the box.\nThe rest of the counters are {c3}.\n\nx : y = 1 : {k}\n\n{nm} takes at random two counters from the box.\n\nFind, in terms of x, an expression for the probability that {nm} takes two counters of the same colour.\n\nGive your answer as a fraction in the form (ax² + bx + c)/(dx² + ex) where a, b, c, d and e are integers.\n\n(Total for Question 24 is 5 marks)", ans,
          ms(("P1", f"for using y = {k}x or x = y/{k} to obtain an expression for a probability in one variable", "This may be awarded at any time"), ("P1", f"for a correct second probability, eg (x − 1)/({k}x − 1) or {b - 1}/({k}x − 1) or ({gcoef}x − {b + 1})/({k}x − 1)"),
             ("P1", f"for forming a correct product, eg x/{k}x × (x − 1)/({k}x − 1) or {b}/{k}x × {b - 1}/({k}x − 1) or {p_g} × {p_g2}"), ("P1", f"for adding the 3 correct probabilities, eg x/{k}x × (x − 1)/({k}x − 1) + {b}/{k}x × {b - 1}/({k}x − 1) + {p_g} × {p_g2}", "Can be seen after processing of algebra"), ("A1", ans)),
          [f"y = {k}x so the number of {c3} counters is {k}x − x − {b} = {gcoef}x − {b}", f"P({c1}, {c1}) = x/({k}x) × (x − 1)/({k}x − 1), P({c2}, {c2}) = {b}/({k}x) × {b - 1}/({k}x − 1), P({c3}, {c3}) = {p_g} × {p_g2}", "Add the three probabilities over the common denominator", ans],
          [f"Using y = {k + 1}x instead of y = {k}x (examiner report)", f"Writing the probability of two {c3} counters as ({gcoef}x − {b})/({k}x) × ({gcoef}x − {b - 1})/({k}x − 1), with a sign error in the second factor (examiner report)", "Not reducing the number of counters in the box for the second counter (replacement)", "Giving the probability of one colour only"], cw="Find"))
    return out
U["Q24_U01"] = dict(type="probability (algebraic, without replacement)", method="Use y = kx; find three same-colour products; add; simplify to the form given.", profile={"answer": "algebraic fraction (quadratic over quadratic)", "ratio": "1 : k"}, gen=q24, orig="(5x² − 23x + 50)/(9x² − 3x)")
