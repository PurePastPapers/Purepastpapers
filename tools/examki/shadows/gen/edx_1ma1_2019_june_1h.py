"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2019 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2019_JUNE_1H"
U = {}
x = sp.symbols('x')

def tot(q, m): return f"\n\n(Total for Question {q} is {m} marks)"

# ---------------- Q01 probability table ----------------
Q01 = [(("green", "white", "black"), F(4, 10), 14), (("purple", "orange", "silver"), F(6, 10), 18), (("pink", "grey", "brown"), F(8, 10), 32)]
def q01_stem(i):
    c, p, n = Q01[i]
    return c, p, n, (1 - p) / 2, (f"There are only {c[0]} cubes, {c[1]} cubes and {c[2]} cubes in a box.\n\nThe table shows the probability of taking at random a {c[0]} cube from the box.\n\n"
                     f"| Colour | {c[0]} | {c[1]} | {c[2]} |\n| Probability | {dec(p)} | | |\n\nThe number of {c[1]} cubes in the box is the same as the number of {c[2]} cubes in the box.\n\n")
def q01a():
    out = []
    for i in range(3):
        c, p, n, q, stem = q01_stem(i); assert (q * 10).denominator == 1 and q != F(4, 10)
        out.append(sh("new probability and colours", stem + "(a) Complete the table.\n\n(2)", f"{dec(q)}, {dec(q)}",
          ms(("P1", f"for process to find sum of unknown probabilities, eg 1 − {dec(p)} (= {dec(1-p)})", f"Award mark for any two probabilities given that sum to {dec(1-p)}, eg given in the table"),
             ("A1", f"{dec(q)} and {dec(q)} oe", f"Accept any equivalent fraction or {int(q*100)}%")),
          [f"Probabilities sum to 1: 1 − {dec(p)} = {dec(1-p)}", f"Equal numbers, so split equally: {dec(1-p)} ÷ 2 = {dec(q)} each"],
          ["Forgetting that the probabilities must sum to 1", f"Writing {dec(1-p)} in both spaces", "Splitting into unequal parts"], cw="Complete"))
    return out
def q01b():
    out = []
    for i in range(3):
        c, p, n, q, stem = q01_stem(i); t = F(n) / p; assert t.denominator == 1 and t != 60
        out.append(sh("same box as (a), new count", stem + f"There are {n} {c[0]} cubes in the box.\n\n(b) Work out the total number of cubes in the box.\n\n(2)", str(int(t)),
          ms(("P1", f"for complete process to find total number of cubes, eg {n} ÷ {dec(p)} oe", f"OR states 0.1 = {fs(F(n)/(p*10))}"), ("A1", "cao")),
          [f"P({c[0]}) = {dec(p)}, so {n} cubes is {dec(p)} of the total", f"Total = {n} ÷ {dec(p)} = {int(t)}"],
          [f"Multiplying {n} by {dec(p)}", "Using the probability of another colour"], cw="Work out"))
    return out
U["Q01_U01"] = dict(type="statistics (probability)", method="Probabilities sum to 1; split the rest equally between the two equal colours.", profile={"givens": "probability to 1 d.p.", "answer": "two equal probabilities to 1 d.p."}, gen=q01a, orig="0.4, 0.4")
U["Q01_U02"] = dict(type="statistics (probability)", method="Total = number of cubes ÷ probability of that colour.", profile={"givens": "whole-number count", "answer": "whole number"}, gen=q01b, orig="60")

# ---------------- Q02 recipe ----------------
Q02 = [("Ayla", "she", 40, 12, 3, 2, 48, 100), ("Rhys", "he", 30, 10, 4, 3, 70, 250), ("Noor", "she", 45, 15, 3, 2, 75, 100)]
def q02_stem(i):
    nm, pr, s, b, kf, kb, m, pack = Q02[i]
    w = {2: "two", 3: "three", 4: "four"}
    return nm, pr, s, b, kf, kb, m, pack, (f"{nm} needs {s} g of sugar to make {b} biscuits.\n\n{pr.capitalize()} also needs\n{w[kf]} times as much flour as sugar\n{w[kb]} times as much butter as sugar\n\n{nm} is going to make {m} biscuits.\n\n")
def q02a():
    out = []
    for i in range(3):
        nm, pr, s, b, kf, kb, m, pack, stem = q02_stem(i)
        sug = F(s * m, b); fl = sug * kf; assert sug.denominator == 1 and fl not in (600,)
        out.append(sh("new recipe amounts and multipliers", stem + "(a) Work out the amount of flour " + pr + " needs.\n\n____ g\n\n(3)", str(int(fl)),
          ms(("P1", f"for starting process to calculate amount of flour, eg {m} ÷ {b} (= {fs(F(m,b))}) or {kf} × {s} (= {kf*s})", f"implied by {int(sug)} g of sugar"),
             ("P1", f"for complete process eg {fs(F(m,b))} × \"{kf*s}\""), ("A1", "cao")),
          [f"Scale factor = {m} ÷ {b} = {fs(F(m,b))}", f"Sugar = {s} × {fs(F(m,b))} = {int(sug)} g", f"Flour = {kf} × {int(sug)} = {int(fl)} g"],
          [f"Giving the sugar ({int(sug)} g) instead of the flour", f"Using the flour for {b} biscuits only", "Adding instead of multiplying the multiplier"], cw="Work out"))
    return out
def q02b():
    out = []
    for i in range(3):
        nm, pr, s, b, kf, kb, m, pack, stem = q02_stem(i)
        but = F(s * m, b) * kb; n = math.ceil(but / pack); assert but.denominator == 1 and but % pack != 0 and n != 2
        out.append(sh("same recipe as (a), new pack size", stem + f"{nm} has to buy all the butter {pr} needs to make {m} biscuits.\n{pr.capitalize()} buys the butter in {pack} g packs.\n\n(b) How many packs of butter does {nm} need to buy?\n\n(2)", str(n),
          ms(("P1", f"for process to calculate amount of butter, eg {fs(F(m,b))} × {kb} × {s} (= {int(but)})", f"OR for process to calculate the number of packs of butter needed, eg [butter] ÷ {pack}"), ("A1", f"cao", f"{n} must not come from incorrect working")),
          [f"Butter = {kb} × {int(F(s*m,b))} = {int(but)} g", f"{int(but)} ÷ {pack} = {dec(but/pack)}", f"Round up: {n} packs"],
          [f"Rounding {dec(but/pack)} down to {n-1}", "Using the butter for the original batch"], cw="How many"))
    return out
U["Q02_U01"] = dict(type="maths calculation (recipe proportion)", method="Scale the sugar to the new number of biscuits, then multiply by the flour multiplier.", profile={"givens": "whole numbers", "answer": "whole number of grams"}, gen=q02a, orig="600")
U["Q02_U02"] = dict(type="maths reasoning (rounding up in context)", method="Work out the butter needed, divide by the pack size and round up.", profile={"givens": "whole numbers", "answer": "whole number, division not exact"}, gen=q02b, orig="2")

# ---------------- Q03 HCF ----------------
def pf(n): return " × ".join(str(p) for p in sp.factorint(n) for _ in range(sp.factorint(n)[p]))
def q03():
    out = []
    for a, b in [(48, 80), (84, 126), (75, 105)]:
        h = math.gcd(a, b); assert h != 18
        cf = [d for d in sp.divisors(h) if 1 < d < h][:2]
        out.append(sh("new numbers", f"Find the highest common factor (HCF) of {a} and {b}" + tot(3, 2), str(h),
          ms(("M1", f"for listing factors of {a} and {b}, at least 4 correct for each (with no more than 1 incorrect in each list), could be in factor pairs", f"OR for the prime factors of {a} ({pf(a)}) or {b} ({pf(b)})"),
             ("A1", f"for {h} or {pf(h)} oe"), ("SC B1", f"for answer of {' or '.join(map(str, cf))} if M0 scored")),
          [f"{a} = {pf(a)}", f"{b} = {pf(b)}", f"HCF = product of the common primes = {h}"],
          ["Giving the LCM", "Giving a common factor that is not the highest", "Listing the common primes without multiplying them"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="maths calculation (HCF)", method="Write both numbers as products of primes and multiply the common factors.", profile={"givens": "two 2-3 digit whole numbers", "answer": "whole number"}, gen=q03, orig="18")

# ---------------- Q04 3D sketch from plan and elevations ----------------
Q04 = [("triangular prism", {"plan": "rectangle 6 cm by 3 cm with a line along its middle (the top edge)", "front elevation": "isosceles triangle, base 6 cm, height 4 cm", "side elevation": "rectangle 3 cm wide by 4 cm high"},
        "triangular prism: triangular cross-section with base 6 cm and height 4 cm, length 3 cm", "triangle base 6 (cm), height 4 (cm) and length 3 (cm)"),
       ("cone", {"plan": "circle of diameter 6 cm with a dot at its centre", "front elevation": "isosceles triangle, base 6 cm, height 4 cm", "side elevation": "isosceles triangle, base 6 cm, height 4 cm"},
        "cone with base diameter 6 cm (radius 3 cm) and height 4 cm", "3 (cm) for radius or 6 (cm) for diameter and 4 (cm) for height"),
       ("square-based pyramid", {"plan": "square 4 cm by 4 cm with both diagonals drawn", "front elevation": "isosceles triangle, base 4 cm, height 5 cm", "side elevation": "isosceles triangle, base 4 cm, height 5 cm"},
        "square-based pyramid with base 4 cm by 4 cm and height 5 cm", "4 (cm) by 4 (cm) base and 5 (cm) for height")]
def q04():
    out = []
    for name, views, ans, dims in Q04:
        out.append(sh("different solid", "The diagram shows the plan, front elevation and side elevation of a solid shape, drawn on a centimetre grid.\n\nIn the space below, draw a sketch of the solid shape.\nGive the dimensions of the solid on your sketch." + tot(4, 2), ans,
          ms(("M1", f"for sketch of a {name}", "Hidden edges may or may not be shown"), ("A1", f"sketch of {name}, with dimensions shown", dims)),
          ["Use the plan for the view from above", "Use the elevations for the heights and the shape of the sides", f"Recognise the solid: {name}", "Label every dimension"],
          ["Drawing one of the 2D views instead of a 3D sketch", "Missing a dimension", "Using the diameter as the radius"],
          figures=[dict(type="plan_and_elevations", grid="1 cm squares", **views)], cw="Draw"))
    return out
U["Q04_U01"] = dict(type="geometry with a diagram (plans and elevations)", method="Combine the plan and two elevations into a 3D sketch and label its dimensions from the grid.", profile={"givens": "whole-centimetre grid views", "answer": "sketch with whole-number dimensions"}, gen=q04, orig="cylinder, radius 2 cm, height 5 cm")

# ---------------- Q05 reflection then translation ----------------
Q05 = [([(2, 1), (2, 4), (5, 1)], "x", (-5, -2)), ([(1, 2), (4, 2), (1, 6)], "y", (3, -7)), ([(-5, 2), (-2, 2), (-5, 4)], "x", (7, -1))]
def q05():
    out = []
    for A, ax, (c, d) in Q05:
        refl = [(px, -py) if ax == "x" else (-px, py) for px, py in A]
        B = [(px + c, py + d) for px, py in refl]
        assert all(-8 <= v <= 8 for p in A + B + refl for v in p) and (c, d) != (-6, -1) and c != d
        rl = ', '.join(f'({px}, {py})' for px, py in refl)
        out.append(sh(f"new triangle, reflection in the {ax}-axis", f"Shape A can be transformed to shape B by a reflection in the {ax}-axis followed by a translation (c, d) [column vector with c on top].\n\nFind the value of c and the value of d.\n\nc = ____\nd = ____" + tot(5, 3),
          f"c = {c}, d = {d}",
          ms(("M1", f"for reflection in {ax}-axis shown on diagram", f"Vertices {rl}"), ("A1", f"for c = {c} or d = {d}", "One correct value is M1A1 regardless of second value or diagram"),
             ("A1", f"for both c = {c} and d = {d}"), ("SC B2", f"for c = {d} and d = {c}")),
          [f"Reflect A in the {ax}-axis: {rl}", "Compare a vertex of the image with the matching vertex of B", f"Horizontal move {c}, vertical move {d}"],
          ["Reflecting in the wrong axis", "Translating A directly to B without reflecting first", "Giving c and d the wrong way round"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -8, "max": 8}, "y_axis": {"min": -8, "max": 8}, "shapes": [{"label": "A", "vertices": A}, {"label": "B", "vertices": B}]}], cw="Find"))
    return out
U["Q05_U01"] = dict(type="geometry with a diagram (transformations)", method="Reflect shape A in the axis, then read the column vector from the image to B.", profile={"givens": "integer coordinates", "answer": "two integers including a negative"}, gen=q05, orig="c = −6, d = −1")

# ---------------- Q06 packs and ratio ----------------
Q06 = [(("blue", "black", "red"), (4, 6, 5), (3, 5, 2), 5, 1), (("red", "green", "purple"), (2, 8, 3), (6, 2, 5), 6, 2), (("black", "blue", "green"), (5, 3, 4), (4, 7, 3), 3, 0)]
def q06():
    out = []
    for cols, pk, r, mult, ask in Q06:
        pens = [a * b for a, b in zip(pk, r)]; T = sum(pens) * mult; ans = pens[ask] * mult; assert ans != 96
        cl = "\n".join(f"{n} pens in each pack of {c} pens" for n, c in zip(pk, cols))
        out.append(sh("new pack sizes, ratio and total", f"A shop sells packs of {cols[0]} pens, packs of {cols[1]} pens and packs of {cols[2]} pens.\n\nThere are\n{cl}\n\nOn Monday,\nnumber of packs of {cols[0]} pens sold : number of packs of {cols[1]} pens sold : number of packs of {cols[2]} pens sold = {r[0]} : {r[1]} : {r[2]}\n\nA total of {T} pens were sold.\n\nWork out the number of {cols[ask]} pens sold." + tot(6, 4), str(ans),
          ms(("P1", f"for process to find the ratio of the number of pens of each colour sold, eg {pk[0]} × {r[0]} : {pk[1]} × {r[1]} : {pk[2]} × {r[2]} (= {pens[0]} : {pens[1]} : {pens[2]})", "Does not have to be seen as a ratio but all three needed"),
             ("P1", f"for process to find the proportion of {cols[ask]} pens sold, eg {T}/(\"{pens[0]}\" + \"{pens[1]}\" + \"{pens[2]}\") or \"{pens[ask]}\"/(\"{pens[0]}\" + \"{pens[1]}\" + \"{pens[2]}\")"),
             ("P1", f"for a complete process to find the number of {cols[ask]} pens sold, eg {T}/{sum(pens)} × \"{pens[ask]}\"", f"P3 can be implied by the values {', '.join(str(p*mult) for p in pens)}"), ("A1", "cao")),
          [f"Pens in the ratio {pens[0]} : {pens[1]} : {pens[2]}", f"{T} ÷ {sum(pens)} = {mult}", f"{cols[ask].capitalize()} pens = {pens[ask]} × {mult} = {ans}"],
          [f"Sharing {T} in the ratio {r[0]} : {r[1]} : {r[2]} (packs, not pens)", "Giving the number of packs instead of pens"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="maths calculation (ratio problem solving)", method="Turn the pack ratio into a pen ratio, then share the total in that ratio.", profile={"givens": "whole numbers", "answer": "whole number"}, gen=q06, orig="96")

# ---------------- Q07 two rectangles ----------------
Q07 = [(8, 52, 32), (12, 54, 24), (6, 39, 34)]
def q07():
    out = []
    for qr, area, per in Q07:
        pq = F(area, qr); ab = (per - 2 * pq) / 2; assert ab.denominator == 2 and pq.denominator == 2 and ab != F(17, 2)
        out.append(sh("new lengths, area and perimeter", f"Here are two rectangles, ABCD and PQRS.\n\nQR = {qr} cm\nBC = PQ\nThe perimeter of ABCD is {per} cm\nThe area of PQRS is {area} cm²\n\nFind the length of AB.\n\n____ cm" + tot(7, 4), dec(ab),
          ms(("P1", f"for process to use the area of PQRS to find the length of PQ, eg {qr}y = {area} or {area} ÷ {qr} (= {dec(pq)})"),
             ("P1", f"for process to use the perimeter of ABCD, eg 2x + 2 × \"{dec(pq)}\" = {per} or {per} − 2 × \"{dec(pq)}\" (= {dec(per-2*pq)}) or {per} ÷ 2 (= {dec(F(per,2))})"),
             ("P1", f"for process to use length of BC to find length of AB, eg ({per} − 2 × \"{dec(pq)}\") ÷ 2 or \"{dec(F(per,2))}\" − \"{dec(pq)}\""),
             ("A1", f"for {dec(ab)} or {fs(ab)}")),
          [f"PQ = {area} ÷ {qr} = {dec(pq)} cm, so BC = {dec(pq)} cm", f"2 × AB = {per} − 2 × {dec(pq)} = {dec(per-2*pq)}", f"AB = {dec(ab)} cm"],
          ["Subtracting BC only once from the perimeter", "Not halving at the end", "Using the area of PQRS as its perimeter"],
          figures=[{"type": "geometry_diagram", "caption": "Diagrams NOT accurately drawn", "description": "Rectangle ABCD (AB horizontal, BC vertical) and rectangle PQRS (PQ vertical, QR horizontal) side by side", "length_labels": {"QR": f"{qr} cm"}}], cw="Find"))
    return out
U["Q07_U01"] = dict(type="geometry problem solving (area and perimeter)", method="Use the area to find the shared side, then the perimeter to find the other side.", profile={"givens": "whole numbers", "working": "halves", "answer": "decimal to 1 d.p. (a half)"}, gen=q07, orig="8.5")

# ---------------- Q08 estimate, powers, negative index ----------------
def sf1(v): return float(f"{v:.1g}")
Q08a = [(35.6, 99.3, 36), (24.7, 100.6, 25), (81.4, 98.9, 81)]
def q08a():
    out = []
    for a, b, sq in Q08a:
        a1, b1 = sf1(a), sf1(b); vals = [math.sqrt(a1 * b1), math.sqrt(sq * 100), math.sqrt(a * b)]; lo, hi = math.floor(min(vals)), math.ceil(max(vals))
        assert a1 != sq and (lo, hi) != (75, 81)
        out.append(sh("new numbers", f"(a) Work out an estimate for the value of √({a} × {b})\n\n(2)", f"{lo} to {hi}",
          ms(("B2", f"for answer in the range {lo} to {hi}"), ("B1", f"for {int(a1)} or {int(b1)} or {int(a1*b1)} or {sq*100}")),
          [f"Round: {a} ≈ {sq} (a square number near it) and {b} ≈ 100", f"√({sq} × 100) = {int(math.sqrt(sq))} × 10 = {int(math.sqrt(sq*100))}"],
          [f"Rounding {a} to 1 s.f. ({int(a1)}) and then being unable to find the square root", "Forgetting to square root"], cw="Work out"))
    return out
Q08b = [(2.6, 5), (1.9, 7), (3.2, 4)]
def q08b():
    out = []
    for a, n in Q08b:
        v = float(f"{a**n:.3g}"); small = v / 10 ** n
        s_small = f"{small:.{max(0, n + 2 - len(str(int(v))) + 1)}f}".rstrip('0') if small < 1 else str(small)
        s_small = f"{F(str(v)) / 10**n}"; s_small = dec(F(str(v)) / 10 ** n)
        assert s_small != "0.000148"
        out.append(sh("new base and power", f"({a})^{n} = {v:g} correct to 3 significant figures.\n\n(b) Find the value of ({dec(F(str(a))/10)})^{n} correct to 3 significant figures.\n\n(1)", s_small,
          ms(("B1", f"for {s_small} oe", "Can use standard form")),
          [f"({dec(F(str(a))/10)})^{n} = ({a} ÷ 10)^{n} = {v:g} ÷ 10^{n}", f"= {s_small}"],
          [f"Dividing by 10 instead of 10^{n}", "Moving the decimal point the wrong number of places"], cw="Find"))
    return out
def q08c():
    out = []
    for b, n in [(4, 3), (3, 4), (6, 2)]:
        v = F(1, b ** n)
        out.append(sh("new base and power", f"(c) Find the value of {b}^−{n}\n\n(1)", fs(v),
          ms(("B1", f"for {fs(v)}", f"or {dec(v)}" if terminates(v) else "oe")),
          [f"{b}^−{n} = 1 / {b}^{n}", f"= {fs(v)}"], [f"Giving −{b**n}", f"Giving −{b*n} or {fs(F(1,b*n))}"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="maths calculation (estimation)", method="Round to a nearby square number so the square root is exact.", profile={"givens": "1 d.p. decimals", "answer": "range of whole numbers"}, gen=q08a, orig="75 to 81")
U["Q08_U02"] = dict(type="maths calculation (powers and place value)", method="Dividing the base by 10 divides the power n by 10^n.", profile={"givens": "3 s.f. value", "answer": "small decimal to 3 s.f."}, gen=q08b, orig="0.000148")
U["Q08_U03"] = dict(type="maths calculation (negative indices)", method="a^−n = 1/a^n.", profile={"givens": "integer base, negative integer power", "answer": "unit fraction"}, gen=q08c, orig="1/25")

# ---------------- Q09 mixed numbers ----------------
def mixed(v):
    w = v.numerator // v.denominator; r = v - w
    return f"{w} {r.numerator}/{r.denominator}"
def q09():
    out = []
    for a, b in [(F(7, 3), F(9, 5)), (F(7, 4), F(8, 3)), (F(9, 4), F(11, 6))]:
        p = a * b; raw = f"{a.numerator*b.numerator}/{a.denominator*b.denominator}"; assert p.denominator > 1 and p != F(28, 5) and F(a.numerator*b.numerator, a.denominator*b.denominator) == p
        out.append(sh("new mixed numbers", f"Work out {mixed(a)} × {mixed(b)}\n\nGive your answer as a mixed number in its simplest form." + tot(9, 3), mixed(p),
          ms(("M1", f"for writing as improper fractions with at least one correct, eg {fs(a)} × {fs(b)} oe"), ("M1", f"(dep) for multiplying improper fractions, eg {raw} oe"), ("A1", "cao")),
          [f"{mixed(a)} = {fs(a)}, {mixed(b)} = {fs(b)}", f"{fs(a)} × {fs(b)} = {raw}", f"= {mixed(p)}"],
          ["Multiplying whole numbers and fractions separately", "Not simplifying the final fraction", "Leaving the answer as an improper fraction"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="maths calculation (fractions)", method="Convert to improper fractions, multiply, simplify and convert back to a mixed number.", profile={"givens": "mixed numbers", "answer": "mixed number"}, gen=q09, orig="5 3/5")

# ---------------- Q10 graphical simultaneous equations ----------------
Q10 = [((2, 4, F(3, 4)), (-1, 3, F(-7, 2))), ((3, 1, F(1, 4)), (1, -2, F(16, 3))), ((1, 4, F(5, 6)), (-3, 2, F(-31, 4)))]   # (a, b, c): a x + b y = c
def leq(a, b, c):
    t = lambda k, v, first: ("" if first and k > 0 else (" + " if k > 0 else (" − " if not first else "−"))) + ("" if abs(k) == 1 else str(abs(k))) + v
    return f"{t(b,'y',True)}{t(a,'x',False)} = {fs(c)}"
def q10():
    out = []
    for e1, e2 in Q10:
        X, Y = sp.symbols('X Y'); s = sp.solve([e1[0]*X + e1[1]*Y - sp.Rational(e1[2].numerator, e1[2].denominator), e2[0]*X + e2[1]*Y - sp.Rational(e2[2].numerator, e2[2].denominator)], [X, Y])
        xv, yv = F(str(s[X])), F(str(s[Y]))
        for v in (xv, yv): fr = (abs(v) * 10) % 1; assert 0.2 < fr < 0.8 and abs(v) < 3.5
        rng = lambda v: (math.floor(float(v) * 10) / 10, math.floor(float(v) * 10) / 10 + 0.1)
        rx, ry = rng(xv), rng(yv)
        ans = f"x = {rx[0]:.1f} to {rx[1]:.1f}, y = {ry[0]:.1f} to {ry[1]:.1f}"
        out.append(sh("new pair of lines", f"The graphs with equations {leq(*e1)} and {leq(*e2)} have been drawn on the grid below.\n\nUsing the graphs, find estimates of the solutions of the simultaneous equations\n{leq(*e1)}\n{leq(*e2)}\n\nx = ____\ny = ____" + tot(10, 2), ans,
          ms(("M1", "for recognition of use of intersection point, one of the solutions given, solutions reversed or solutions given as a coordinate"), ("A1", f"x given in the range {rx[0]:.1f} to {rx[1]:.1f}, y given in the range {ry[0]:.1f} to {ry[1]:.1f}")),
          ["The solution is where the two lines cross", "Read the x-coordinate and y-coordinate of the crossing point"],
          ["Giving the y-intercepts", "Giving x and y the wrong way round", "Reading the scale wrongly"],
          figures=[{"type": "line_graph", "lines": [leq(*e1), leq(*e2)], "x_axis": {"min": -1, "max": 4, "minor_step": 0.1}, "y_axis": {"min": -4, "max": 4, "minor_step": 0.1}, "exact_intersection": [float(xv), float(yv)]}], cw="Find"))
    return out
U["Q10_U01"] = dict(type="algebra (graphs: simultaneous equations)", method="Read the coordinates of the point where the two lines cross.", profile={"givens": "linear equations with fractional constants", "answer": "x and y as 1 d.p. ranges, one negative"}, gen=q10, orig="x = 2.2 to 2.3, y = −1.3 to −1.4")

# ---------------- Q11 quartiles and comparisons ----------------
Q11 = [("A", [38, 40, 45, 47, 51, 55, 58, 60, 61, 63, 66, 68, 69, 70, 72, 73, 75, 77, 78, 80, 82, 86, 88], dict(med=64, lq=57, uq=70, lo=44, hi=79)),
       ("X", [22, 25, 27, 30, 31, 33, 34, 36, 38, 39, 41, 44, 45, 47, 49, 50, 52, 54, 58], dict(med=35, lq=30, uq=41, lo=24, hi=55)),
       ("P", [19, 23, 24, 28, 30, 31, 35, 36, 37, 40, 42, 43, 46, 47, 48, 52, 55, 57, 59, 60, 62, 64, 66, 67, 70, 73, 75], dict(med=44, lq=38, uq=50, lo=27, hi=68))]
def q11_stats(i):
    nm, d, other = Q11[i]; n = len(d); assert n % 4 == 3 and d == sorted(d)
    med, lq, uq = d[(n - 1) // 2], d[(n + 1) // 4 - 1], d[3 * (n + 1) // 4 - 1]
    oname = {"A": "B", "X": "Y", "P": "Q"}[nm]
    return nm, oname, d, n, med, lq, uq, other
def q11_stem(i, part):
    nm, on, d, n, med, lq, uq, o = q11_stats(i); veh = nm.split()[0] if " " in nm else "coach"
    a = nm if " " in nm else f"coach {nm}"; b = on if " " in on else f"coach {on}"
    s = (f"A bus company recorded the ages, in years, of the people on {a} and the people on {b}.\n\nHere are the ages of the {n} people on {a}.\n\n" + " ".join(map(str, d)) + "\n\n")
    if part >= 2:
        s += (f"(a) Complete the table below to show information about the ages of the people on {a}.\n| Median | {med} |\n| Lower quartile | {lq} |\n| Upper quartile | {uq} |\n| Least age | {d[0]} |\n| Greatest age | {d[-1]} |\n\n"
              f"Here is some information about the ages of the people on {b}.\n| Median | {o['med']} |\n| Lower quartile | {o['lq']} |\n| Upper quartile | {o['uq']} |\n| Least age | {o['lo']} |\n| Greatest age | {o['hi']} |\n\n")
    return nm, on, d, n, med, lq, uq, o, a, b, s
def q11a():
    out = []
    for i in range(3):
        nm, on, d, n, med, lq, uq, o, a, b, s = q11_stem(i, 1); assert (med, lq, uq) != (59, 53, 66)
        out.append(sh("new data set", s + f"(a) Complete the table below to show information about the ages of the people on {a}.\n| Median | |\n| Lower quartile | |\n| Upper quartile | |\n| Least age | {d[0]} |\n| Greatest age | {d[-1]} |\n\n(2)",
          f"Median {med}, LQ {lq}, UQ {uq}", ms(("B2", f"for Median = {med}, LQ = {lq}, UQ = {uq}", "may be seen in working"), ("B1", "for one correct")),
          [f"Median is the {(n+1)//2}th value = {med}", f"LQ is the {(n+1)//4}th value = {lq}", f"UQ is the {3*(n+1)//4}th value = {uq}"],
          ["Using n/4 instead of (n + 1)/4 for the position", "Giving the position instead of the value"], cw="Complete"))
    return out
def q11b():
    out = []
    for i in range(3):
        nm, on, d, n, med, lq, uq, o, a, b, s = q11_stem(i, 2); assert med > o['med']
        out.append(sh("new data; this time the claim is wrong", s + f"Richard says that the people on {a} are younger than the people on {b}.\n\n(b) Is Richard correct?\nYou must give a reason for your answer.\n\n(1)", f"No, the median for {a} ({med}) is higher than the median for {b} ({o['med']})",
          ms(("C1", "for No and comment comparing median ages, ft from (a)", f"Acceptable: \"{med}\" > {o['med']}; median is higher for {a}; the middle age is higher on {a}", f"Not acceptable: median for {a} is \"{med}\" and {b} is {o['med']} (no comparison); comparing only oldest or youngest ages")),
          ["Compare the medians (averages)", f"{med} > {o['med']}, so {a} people are older on average"], ["Comparing the greatest or least ages", "Stating both medians without comparing them"], cw="Is ... correct"))
    return out
def q11c():
    out = []
    for i in range(3):
        nm, on, d, n, med, lq, uq, o, a, b, s = q11_stem(i, 2); R, I = d[-1] - d[0], uq - lq; Ro, Io = o['hi'] - o['lo'], o['uq'] - o['lq']; assert R > Ro and I > Io
        out.append(sh("new data; this time the claim is right", s + f"Richard says that the people on {a} vary more in age than the people on {b}.\n\n(c) Is Richard correct?\nYou must give a reason for your answer.\n\n(1)", f"Yes, the IQR for {a} ({I}) is greater than for {b} ({Io}) and the range ({R}) is greater than {Ro}",
          ms(("C1", "for Yes and comment comparing spreads of ages from ranges or IQRs, ft from (a)", f"Working: {a}: Range = {R}, IQR = \"{I}\"; {b}: Range = {Ro}, IQR = {Io}", f"Acceptable: {R} > {Ro} or \"{I}\" > {Io}; the range is wider on {a}", "Not acceptable: quartiles are greater for one coach; stating both ranges without comparing")),
          [f"Range: {a} {R}, {b} {Ro}", f"IQR: {a} {I}, {b} {Io}", f"Both are greater for {a}, so yes"], ["Comparing medians instead of spreads", "Comparing the quartiles themselves instead of the IQR"], cw="Is ... correct"))
    return out
U["Q11_U01"] = dict(type="statistics (quartiles)", method="Find the median and quartiles of an ordered list from their positions.", profile={"givens": "whole-number ages, n = 4k + 3", "answer": "three whole numbers"}, gen=q11a, orig="59, 53, 66")
U["Q11_U02"] = dict(type="statistics (comparing distributions)", method="Compare medians to judge which group is older.", profile={"answer": "Yes/No with a median comparison (flipped)"}, gen=q11b, orig="Yes")
U["Q11_U03"] = dict(type="statistics (comparing distributions)", method="Compare ranges or IQRs to judge which group varies more.", profile={"answer": "Yes/No with a spread comparison (flipped)"}, gen=q11c, orig="No")

# ---------------- Q12 repeated percentage increase ----------------
Q12 = [("cubes", ("A", "B", "C"), 25, 25), ("cylinders", ("X", "Y", "Z"), 20, 20), ("spheres", ("P", "Q", "R"), 50, 20)]
def q12():
    out = []
    for sol, (p, q, r), a, b in Q12:
        ans = 1 / ((1 + F(a, 100)) * (1 + F(b, 100))); assert ans != F(4, 9) and ans.denominator > 1
        m1, m2 = 1 + F(a, 100), 1 + F(b, 100)
        out.append(sh("new percentages" if a == b else "two different percentages", f"Here are three {sol}.\n\nThe volume of {sol[:-1]} {q} is {a}% more than the volume of {sol[:-1]} {p}.\nThe volume of {sol[:-1]} {r} is {b}% more than the volume of {sol[:-1]} {q}.\n\nFind the volume of {sol[:-1]} {p} as a fraction of the volume of {sol[:-1]} {r}." + tot(12, 3), fs(ans),
          ms(("P1", f"for process to find link between volume of {q} and volume of {p} or between volume of {r} and volume of {q}, eg {q} = {dec(m1)}{p} or two values in the ratio 1 : {dec(m1)}"),
             ("P1", f"for process to find link between volume of {r} and volume of {p}, eg {dec(m1)} × {dec(m2)} : 1 (= {dec(m1*m2)} : 1) or two values in the ratio 1 : {dec(m1*m2)}"), ("A1", f"for {fs(ans)} oe fraction", f"Accept {p} = {fs(ans)}{r}")),
          [f"{q} = {dec(m1)} × {p}", f"{r} = {dec(m2)} × {q} = {dec(m1*m2)} × {p}", f"{p} = {r} ÷ {dec(m1*m2)} = {fs(ans)} of {r}"],
          [f"Adding the percentages ({a + b}% more)", f"Subtracting {a + b}% from 100%", "Giving R as a fraction of P"], cw="Find"))
    return out
U["Q12_U01"] = dict(type="maths reasoning (repeated percentage change)", method="Multiply the two multipliers, then take the reciprocal as a fraction.", profile={"givens": "whole-number percentages", "answer": "proper fraction"}, gen=q12, orig="4/9")

# ---------------- Q13 proof ----------------
Q13 = [(3, "n(n + 3)", "n and n + 3"), (5, "n(n + 5)", "n and n + 5"), (-7, "n(n − 7)", "n and n − 7")]
def q13():
    out = []
    n = sp.symbols('n')
    for k, fac, pair in Q13:
        e = n**2 + k*n; assert sp.factor(e) == n*(n + k) and k % 2 == 1
        for t in range(-6, 7): assert (t*t + k*t) % 2 == 0
        es = f"n² {'+' if k > 0 else '−'} {abs(k)}n"
        out.append(sh("new expression", f"Given that n can be any integer such that n > 1, prove that {es} is never an odd number." + tot(13, 2), f"{es} = {fac}; one of {pair} is even (they differ by an odd number), so the product is always even",
          ms(("C2", "for complete argument", f"eg {fac}: {pair} differ by {abs(k)} (odd), so one of them is even and the product is even", f"or gives correct reasoning for n odd and n even, eg n odd: odd² {'+' if k>0 else '−'} odd = even; n even: even² {'+' if k>0 else '−'} even = even"),
             ("C1", f"for factorising, eg {fac}", "OR gives correct reasoning for n odd or n even only")),
          [f"Factorise: {fac}", f"{pair} differ by an odd number, so one is even and one is odd", "even × anything = even, so never odd"],
          ["Testing a few values instead of proving", "Considering only n even (or only n odd)"], cw="Prove"))
    return out
U["Q13_U01"] = dict(type="algebra proof (odd and even)", method="Factorise and argue that one factor must be even, or consider n odd and n even.", profile={"answer": "proof"}, gen=q13, orig="n(n − 1) is even")

# ---------------- Q14 exact trig values ----------------
TV = {("sin", 30): sp.Rational(1, 2), ("cos", 30): sp.sqrt(3)/2, ("tan", 30): 1/sp.sqrt(3), ("sin", 60): sp.sqrt(3)/2, ("cos", 60): sp.Rational(1, 2), ("tan", 60): sp.sqrt(3), ("sin", 45): 1/sp.sqrt(2)}
TS = {("cos", 30): "√3/2", ("tan", 30): "1/√3 (= √3/3)", ("sin", 60): "√3/2", ("tan", 60): "√3"}
def q14():
    out = []
    for f1, op, f2 in [(("sin", 60), "×", ("cos", 30)), (("tan", 60), "×", ("cos", 30)), (("tan", 30), "÷", ("sin", 60))]:
        v = sp.nsimplify(TV[f1] * TV[f2] if op == "×" else TV[f1] / TV[f2]); assert v.is_rational and v != sp.Rational(1, 2)
        vs = str(v)
        out.append(sh("new trig functions" + (" (division)" if op == "÷" else ""), f"Find the exact value of {f1[0]} {f1[1]}° {op} {f2[0]} {f2[1]}°\n\nGive your answer in its simplest form." + tot(14, 2), vs,
          ms(("M1", f"for {TS[f1]} {op} {TS[f2]}", f"OR {f1[0]}{f1[1]} = {TS[f1]} or {f2[0]}{f2[1]} = {TS[f2]}"), ("A1", f"for {vs}" + (f" or {dec(F(vs))}" if terminates(F(vs)) else ""))),
          [f"{f1[0]} {f1[1]}° = {TS[f1]}", f"{f2[0]} {f2[1]}° = {TS[f2]}", f"{TS[f1].split(' ')[0]} {op} {TS[f2]} = {vs}"],
          ["Mixing up the exact values for 30° and 60°", "Not simplifying the surds"], cw="Find"))
    return out
U["Q14_U01"] = dict(type="maths calculation (exact trig values)", method="Use the exact values of sin, cos and tan for 30° and 60°, then simplify.", profile={"answer": "rational fraction"}, gen=q14, orig="1/2")

# ---------------- Q15 cone on hemisphere ----------------
def q15():
    out = []
    for d, h in [(6, 8), (12, 5), (6, 14)]:
        r = F(d, 2); cone = F(1, 3) * r * r * h; hemi = F(2, 3) * r ** 3; k = cone + hemi
        sc = F(1, 3) * d * d * h + F(2, 3) * d ** 3
        assert k.denominator == 1 and k != 48 and cone.denominator == 1
        out.append(sh("new dimensions", f"The diagram shows a solid shape.\nThe shape is a cone on top of a hemisphere.\n\nVolume of a cone = (1/3)πr²h\nVolume of a sphere = (4/3)πr³\n\nThe height of the cone is {h} cm.\nThe base of the cone has a diameter of {d} cm.\nThe hemisphere has a diameter of {d} cm.\n\nThe total volume of the shape is kπ cm³, where k is an integer.\n\nWork out the value of k.\n\nk = ____" + tot(15, 4), str(int(k)),
          ms(("M1", f"for method to use a volume formula with correct substitution for the cone, sphere or hemisphere, eg 1/3 × π × {fs(r)}² × {h} or 4/3 × π × {fs(r)}³ or 2/3 × π × {fs(r)}³", f"must use the correct radius of {fs(r)}"),
             ("M1", f"for complete method to find total volume, eg 1/3 × π × {fs(r)}² × {h} + 2/3 × π × {fs(r)}³"), ("M1", f"(dep first M1) for correct partial simplification, eg {int(cone)}π or {fs(hemi)}π"),
             ("A1", "cao", f"Accept {int(k)}π"), ("SC B2", f"for answer of {fs(sc)} or {fs(sc)}π (diameter used as radius)")),
          [f"r = {fs(r)} cm", f"Cone = 1/3 × π × {fs(r)}² × {h} = {int(cone)}π", f"Hemisphere = 1/2 × 4/3 × π × {fs(r)}³ = {fs(hemi)}π", f"k = {int(cone)} + {fs(hemi)} = {int(k)}"],
          ["Using the diameter as the radius", "Using a whole sphere instead of a hemisphere"],
          figures=[{"type": "solid_diagram", "description": "cone on top of a hemisphere, same diameter", "length_labels": {"cone height": f"{h} cm", "diameter": f"{d} cm"}, "caption": "Diagram NOT accurately drawn"}], cw="Work out"))
    return out
U["Q15_U01"] = dict(type="geometry (volume of composite solids)", method="Add the cone volume and half the sphere volume, leaving π as a factor.", profile={"givens": "whole-number lengths", "answer": "integer coefficient of π"}, gen=q15, orig="48")

# ---------------- Q16 counting ----------------
Q16 = [(3, 6, "1, 2, 3, 4, 5, 6", "246"), (4, 4, "1, 2, 3, 4", "3313"), (3, 7, "1, 2, 3, 4, 5, 6, 7", "717")]
def q16_stem(nd, nv, vals, eg):
    w = {3: "three", 4: "four"}[nd]
    return f"There are {w} dials on a combination lock.\nEach dial can be set to one of the numbers {vals}\n\nThe {w} digit number {eg} is one way the dials can be set.\n\n", w
def q16a():
    out = []
    for nd, nv, vals, eg in Q16:
        s, w = q16_stem(nd, nv, vals, eg); t = nv ** nd; assert t != 125
        out.append(sh("new number of dials and digits", s + f"(a) Work out the number of different {w} digit numbers that can be set for the combination lock.\n\n(2)", str(t),
          ms(("M1", f"for method to find the number of {w} digit combinations, eg {nv}^{nd} or {nv}^{nd} − 1"), ("A1", f"for {t} or {t-1}")),
          [f"{nv} choices for each of {nd} dials", f"{nv}^{nd} = {t}"], [f"{nv} × {nd} = {nv*nd}", f"Using {nv} × {nv-1} × ... (no repeats allowed)"], cw="Work out"))
    return out
def q16b():
    out = []
    for nd, nv, vals, eg in Q16:
        s, w = q16_stem(nd, nv, vals, eg); t = math.perm(nv, nd); assert t != 60
        prod = " × ".join(str(nv - i) for i in range(nd))
        out.append(sh("new number of dials and digits", s + f"(b) How many of the possible {w} digit numbers have {w} different digits?\n\n(2)", str(t),
          ms(("M1", f"for method to find the number of combinations with {w} different digits, eg {prod}", f"or finds there are {nv**nd - t} combinations that do not have {w} different digits"), ("A1", "cao")),
          [f"{prod} = {t}"], [f"{nv}^{nd} − {nv}", "Dividing by the number of orders (treating it as a selection)"], cw="How many"))
    return out
U["Q16_U01"] = dict(type="maths calculation (product rule for counting)", method="Multiply the number of choices for each dial.", profile={"answer": "whole number"}, gen=q16a, orig="125")
U["Q16_U02"] = dict(type="maths calculation (product rule for counting)", method="Choices fall by one each time when no digit may repeat.", profile={"answer": "whole number"}, gen=q16b, orig="60")

# ---------------- Q17 ratio to quadratic ----------------
def q17():
    out = []
    for m, nhalf in [(1, 7), (2, 9), (3, 7)]:
        b, c = nhalf - 2 * m, m * nhalf; assert b > 0
        roots = sorted(sp.solve(2*x**2 - b*x - c, x)); assert roots == [-m, sp.Rational(nhalf, 2)] and (b, c) != (3, 5)
        lin = f"{'' if b == 1 else b}x + {c}"; fa = sp.factor(2*x**2 - b*x - c)
        out.append(sh("new linear expression", f"Given that\nx² : ({lin}) = 1 : 2\nfind the possible values of x." + tot(17, 4), f"{-m}, {dec(F(nhalf,2))}",
          ms(("P1", f"for process to form an equation, eg x²/({lin}) = 1/2 or 2x² = {lin}"), ("P1", f"for writing in a suitable form ready for solution, eg 2x² − {'' if b == 1 else b}x − {c} (= 0)"),
             ("P1", f"(dep 1st P1) for process to solve quadratic equation of form ax² + bx + c (= 0), eg {str(fa).replace('*','')} (= 0) or the quadratic formula"), ("A1", f"for {-m}, {dec(F(nhalf,2))} oe")),
          [f"2x² = {lin}", f"2x² − {'' if b == 1 else b}x − {c} = 0", f"{str(fa).replace('*','')} = 0", f"x = {-m} or x = {dec(F(nhalf,2))}"],
          [f"Writing x² = 2({lin})", "Giving only the positive solution", "Sign errors when factorising"], cw="Find"))
    return out
U["Q17_U01"] = dict(type="algebra (ratio leading to a quadratic)", method="Turn the ratio into an equation, rearrange to a quadratic and factorise.", profile={"answer": "one negative integer and one positive half"}, gen=q17, orig="−1, 2.5")

# ---------------- Q18 surds ----------------
def q18a():
    out = []
    for b, k in [(5, 9), (2, 16), (7, 9)]:
        v = sp.sqrt(b) + sp.sqrt(b * k); a = 1 + int(sp.sqrt(k)); assert sp.simplify(v - a * sp.sqrt(b)) == 0 and (a, b) != (3, 3)
        out.append(sh("new surds", f"(a) Express √{b} + √{b*k} in the form a√{b} where a is an integer.\n\n(2)", f"{a}√{b}",
          ms(("M1", f"for working unambiguously with √{b*k}, eg √{k} × √{b} or {int(sp.sqrt(k))}√{b}"), ("A1", "cao")),
          [f"√{b*k} = √{k} × √{b} = {int(sp.sqrt(k))}√{b}", f"√{b} + {int(sp.sqrt(k))}√{b} = {a}√{b}"], [f"Adding under the root: √{b + b*k}", f"Forgetting the 1 × √{b}"], cw="Express"))
    return out
def q18b():
    out = []
    for b, n in [(2, 5), (5, 3), (2, 7)]:
        v = sp.nsimplify((1/sp.sqrt(b))**n); c = sp.denom(v) if False else None
        den = sp.sqrt(b)**n  # b^(n//2) * sqrt(b)
        cc = b ** (n // 2) * b; ans = f"√{b}/{cc}"; assert sp.simplify(v - sp.sqrt(b)/cc) == 0 and ans != "√3/81"
        out.append(sh("new base and power", f"(b) Express (1/√{b})^{n} in the form √b/c where b and c are integers.\n\n(3)", ans,
          ms(("M1", f"for simplifying the power, eg (√{b})^{n} = {b**(n//2)}√{b}"), ("M1", f"for method to rationalise the denominator, eg multiplying by √{b}/√{b}", "May be seen as the first step"), ("A1", f"for √{b}/{cc} or equivalent fraction in the form √b/c, eg √{b**n}/{b**n}")),
          [f"(1/√{b})^{n} = 1/(√{b})^{n} = 1/({b**(n//2)}√{b})", f"Multiply by √{b}/√{b}: √{b}/{cc}"], [f"Writing (√{b})^{n} = {b**n}", "Rationalising incorrectly (multiplying only the denominator)"], cw="Express"))
    return out
U["Q18_U01"] = dict(type="maths calculation (surds)", method="Simplify the larger surd and collect like surds.", profile={"answer": "a√b, a integer"}, gen=q18a, orig="3√3")
U["Q18_U02"] = dict(type="maths calculation (surds and indices)", method="Simplify the odd power of a surd, then rationalise the denominator.", profile={"answer": "√b/c"}, gen=q18b, orig="√3/81")

# ---------------- Q19 completing the square ----------------
Q19 = [(8, 5), (10, 7), (4, -3)]
def q19_e(B, C): return f"x² − {B}x {'+' if C > 0 else '−'} {abs(C)}"
def q19i():
    out = []
    for B, C in Q19:
        a = B // 2; b = a * a - C; assert sp.expand((x - a)**2 - b - (x**2 - B*x + C)) == 0 and b > 0 and (a, b) != (3, 8)
        out.append(sh("new quadratic", f"Given that {q19_e(B, C)} = (x − a)² − b for all values of x,\n(i) find the value of a and the value of b.\n\na = ____\nb = ____\n\n(2)", f"a = {a}, b = {b}",
          ms(("M1", f"for a = {a}, may be seen in working or as part of an expression, eg (x − {a})² − {a*a}"), ("A1", f"for a = {a}, b = {b}")),
          [f"Halve {B}: a = {a}", f"(x − {a})² = x² − {B}x + {a*a}", f"{q19_e(B, C)} = (x − {a})² − {a*a} {'+' if C > 0 else '−'} {abs(C)}, so b = {b}"],
          [f"Giving b = {-b} (sign error)", f"Using a = {B}"], cw="Find"))
    return out
def q19ii():
    out = []
    for B, C in Q19:
        a = B // 2; b = a * a - C
        out.append(sh("same quadratic as (i)", f"Given that {q19_e(B, C)} = (x − a)² − b for all values of x,\n(i) find the value of a and the value of b.\n(ii) Hence write down the coordinates of the turning point on the graph of y = {q19_e(B, C)}\n\n( ____ , ____ )\n\n(1)", f"({a}, {-b})",
          ms(("B1", f"for ({a}, −{b}) or ft (i)")), [f"Turning point of (x − a)² − b is (a, −b) = ({a}, −{b})"], [f"Giving ({-a}, −{b}) or ({a}, {b})"], cw="Write down"))
    return out
U["Q19_U01"] = dict(type="algebra (completing the square)", method="Halve the x coefficient for a, then subtract a² from the constant to find b.", profile={"answer": "positive integers a and b"}, gen=q19i, orig="a = 3, b = 8")
U["Q19_U02"] = dict(type="algebra (turning points)", method="The turning point of (x − a)² − b is (a, −b).", profile={"answer": "coordinates with a negative y"}, gen=q19ii, orig="(3, −8)")

# ---------------- Q20 linked proportion ----------------
Q20 = [(8, 256, 8), (6, 100, 20), (5, 225, 6)]
def q20():
    out = []
    for h, t, p in Q20:
        k = h * p; K = F(p) / F(int(math.isqrt(t))); assert math.isqrt(t) ** 2 == t
        c = F(k) / K; assert c.denominator == 1 and c != 120
        out.append(sh("new values", f"h is inversely proportional to p\np is directly proportional to √t\n\nGiven that h = {h} and t = {t} when p = {p}\nfind a formula for h in terms of t" + tot(20, 4), f"h = {int(c)}/√t",
          ms(("P1", "for setting up a proportional relationship between h and p, eg h = k/p", "OR a proportional relationship between p and t, eg p = K√t; condone ∝ for the first two P marks"),
             ("P1", f"for process to substitute at least 2 values, eg {h} = k/{p} (k = {k}) or {p} = K√{t} (K = {dec(K)})"), ("P1", f"for full process leading to h = \"{k}\"/p and p = \"{dec(K)}\"√t", "Both constants must come from a correct process"),
             ("A1", f"h = {int(c)}/√t oe", f"eg h = {k}/({dec(K)}√t); does not need to be in simplest form")),
          [f"h = k/p: {h} = k/{p}, k = {k}", f"p = K√t: {p} = K × {math.isqrt(t)}, K = {dec(K)}", f"h = {k}/({dec(K)}√t) = {int(c)}/√t"],
          ["Using p ∝ t instead of √t", "Using direct proportion for h and p", "Leaving the answer in terms of p"], cw="Find"))
    return out
U["Q20_U01"] = dict(type="algebra (direct and inverse proportion)", method="Find both constants, then substitute p in terms of t into the formula for h.", profile={"givens": "whole numbers, t a square", "working": "decimal constant", "answer": "h = c/√t, c integer"}, gen=q20, orig="h = 120/√t")

# ---------------- Q21 functions ----------------
Q21 = [((4, -3), 2, 2), ((5, 2), 1, 2), ((2, -3), 3, 3)]   # f = a x + b, g = x^2 + c, fg = k gf
def q21_fs(i):
    (a, b), c, k = Q21[i]
    fe = f"{a}x {'+' if b > 0 else '−'} {abs(b)}"; ge = f"x² + {c}"
    return a, b, c, k, fe, ge
def q21a():
    out = []
    for i in range(3):
        a, b, c, k, fe, ge = q21_fs(i)
        inv = f"(x {'−' if b > 0 else '+'} {abs(b)})/{a}"; y = sp.symbols('y'); assert sp.simplify((a*((x - b)/a) + b) - x) == 0 and inv != "(x + 1)/3"
        out.append(sh("new linear function", f"The functions f and g are such that\nf(x) = {fe} and g(x) = {ge}\n\n(a) Find f⁻¹(x)\n\nf⁻¹(x) = ____\n\n(2)", inv,
          ms(("M1", f"first step to change the subject of y = {fe} or x = {a}y {'+' if b > 0 else '−'} {abs(b)}, eg y {'−' if b > 0 else '+'} {abs(b)} = {a}x"), ("A1", f"{inv} oe")),
          [f"y = {fe}", f"x = (y {'−' if b > 0 else '+'} {abs(b)})/{a}", f"f⁻¹(x) = {inv}"], [f"Giving 1/({fe})", "Doing the inverse operations in the wrong order"], cw="Find"))
    return out
def q21b():
    out = []
    for i in range(3):
        a, b, c, k, fe, ge = q21_fs(i)
        fg = sp.expand(a * (x**2 + c) + b); gf = sp.expand((a*x + b)**2 + c); e = sp.expand(k * gf - fg)
        co = sp.Poly(e, x).all_coeffs(); g = math.gcd(*[int(v) for v in co]); co = [int(v) // g for v in co]
        A, B, C = co; tgt = f"{A}x² {'+' if B > 0 else '−'} {abs(B)}x {'+' if C > 0 else '−'} {abs(C)} = 0"
        assert A > 0 and len(set(sp.solve(e, x))) == 2 and tgt != "15x² − 12x − 1 = 0"
        kw = {2: "2", 3: "3"}[k]
        out.append(sh("new functions" + (" and multiplier" if k != 2 else ""), f"The functions f and g are such that\nf(x) = {fe} and g(x) = {ge}\n\nGiven that fg(x) = {kw}gf(x),\n(b) show that {tgt}\n\n(5)", f"Shown: {tgt}",
          ms(("M1", f"for method to find fg(x), eg fg(x) = {a}(x² + {c}) {'+' if b > 0 else '−'} {abs(b)}"), ("M1", f"for method to find gf(x), eg gf(x) = ({fe})² + {c}"),
             ("M1", f"(dep on previous two M marks) for setting up equation, eg {a}(x² + {c}) {'+' if b > 0 else '−'} {abs(b)} = {kw}[({fe})² + {c}]"),
             ("M1", f"(dep 2nd M1) for correct expansion of ({fe})², eg {a*a}x² {'+' if a*b > 0 else '−'} {abs(a*b)}x {'+' if a*b > 0 else '−'} {abs(a*b)}x + {b*b}"), ("C1", f"for {tgt} from correct working")),
          [f"fg(x) = {str(fg).replace('**2','²').replace('*','')}", f"gf(x) = ({fe})² + {c} = {str(gf).replace('**2','²').replace('*','')}", f"{str(fg).replace('**2','²').replace('*','')} = {kw}({str(gf).replace('**2','²').replace('*','')})", f"Rearrange: {tgt}"],
          ["Confusing fg(x) with gf(x)", f"Expanding ({fe})² as {a*a}x² + {b*b}", f"Multiplying only part of gf(x) by {kw}"], cw="Show that"))
    return out
U["Q21_U01"] = dict(type="algebra (inverse functions)", method="Write y = f(x), make x the subject, then swap.", profile={"answer": "linear expression over an integer"}, gen=q21a, orig="(x + 1)/3")
U["Q21_U02"] = dict(type="algebra show-that (composite functions)", method="Form fg(x) and gf(x), set up the equation, expand and rearrange.", profile={"answer": "show-that quadratic with integer coefficients"}, gen=q21b, orig="Shown: 15x² − 12x − 1 = 0")

# ---------------- Q22 counters and probability ----------------
def q22_find(p, q, ar, ag, t):
    # g/(r+g) = p/q ; (g+ag)/(r+g+ar+ag) = t
    out = []
    for xx in range(1, 20):
        g, r = p * xx, (q - p) * xx
        if F(g + ag, r + g + ar + ag) == t: out.append((r, g))
    return out
Q22 = [(2, 5, 3, 1, F(3, 8)), (3, 8, 4, 3, F(5, 13)), (4, 9, 1, 3, F(1, 2))]
def q22():
    out = []
    for p, q, ar, ag, t in Q22:
        sol = q22_find(p, q, ar, ag, t); assert len(sol) == 1 and sol[0] != (12, 9); r, g = sol[0]
        out.append(sh("new probabilities and numbers added", f"There are only r red counters and g green counters in a bag.\n\nA counter is taken at random from the bag.\nThe probability that the counter is green is {p}/{q}\n\nThe counter is put back in the bag.\n\n{ar} more red counter{'s' if ar > 1 else ''} and {ag} more green counter{'s' if ag > 1 else ''} are put in the bag.\n\nA counter is taken at random from the bag.\nThe probability that the counter is green is {fs(t)}\n\nFind the number of red counters and the number of green counters that were in the bag originally.\n\nred counters ____\ngreen counters ____" + tot(22, 5), f"{r} red, {g} green",
          ms(("P1", f"for process to find a relationship between r and g, eg g/(r + g) = {p}/{q} or g/r = {p}/{q-p}"), ("P1", f"for process to find a second relationship between r and g, eg (g + {ag})/(r + {ar} + g + {ag}) = {fs(t)}"),
             ("P1", "(dep P2) for start to process of solving pair of equations, eg eliminates one variable from the equations or removes fractions from both equations"), ("P1", "(dep P3) for complete process to solve equations to find g or r"), ("A1", "cao"),
             ("Alternative", f"P1 for two of {p}x + {ag}, {q-p}x + {ar} and {q}x + {ar+ag}; P1 for ({p}x + {ag})/({q}x + {ar+ag}) = {fs(t)}; P1 (dep) for removing fractions; P1 (dep) for complete process; A1 cao")),
          [f"Green = {p}x, red = {q-p}x", f"({p}x + {ag})/({q}x + {ar+ag}) = {fs(t)}", f"Solve: x = {g//p}", f"red = {r}, green = {g}"],
          ["Adding the extra counters to only one part of the fraction", "Giving x instead of the numbers of counters", "Swapping red and green"], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (probability equations)", method="Write both probabilities as equations in the numbers of counters and solve simultaneously.", profile={"givens": "proper fractions", "answer": "two whole numbers"}, gen=q22, orig="12 red, 9 green")
