"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2021 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2021_NOVEMBER_1H"
U = {}
x, y, w = sp.symbols('x y w')
SKIP = {"Q09_U01": "1-mark recall: anything to the power 0 is 1; a shadow would only repeat the fact.",
        "Q13_U01": "1-mark explanation: with two recurring digits you must multiply by 100, not 10; the answer is the same fact whatever the decimal."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def es(e):
    s = str(sp.expand(e)).replace('**4', '⁴').replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def mixed(v):
    w_ = v.numerator // v.denominator; r = v - w_
    return f"{w_} {r.numerator}/{r.denominator}" if r else str(w_)
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(k): return ''.join('⁻' if c == '-' else SUP[int(c)] for c in str(k))

# ---------------- Q01 decimals without a calculator ----------------
def q01a():
    out = []
    for a, b in [("4.83", "3.6"), ("2.59", "6.4"), ("7.26", "5.3")]:
        v = F(a) * F(b); digits = str(int(F(a) * 100 * F(b) * 10))
        out.append(sh("new decimals", f"(a) Work out {a} × {b}\n\n(3)", dec(v),
          ms(("M1", f"for a complete method with relative place value correct, eg {a.replace('.', '')} × {b.replace('.', '')} by long multiplication or a grid"), ("A1", f"for digits {digits}"), ("A1", "(ft) dep on M1 for correct placement of the decimal point")),
          [f"{a.replace('.', '')} × {b.replace('.', '')} = {digits}", "3 decimal places in the question, so 3 in the answer", f"= {dec(v)}"], ["Misplacing the decimal point", "Not carrying correctly"], cw="Work out"))
    return out
def q01b():
    out = []
    for a, b in [("68.25", "2.5"), ("44.94", "1.4"), ("81.27", "2.7")]:
        v = F(a) / F(b); assert terminates(v)
        out.append(sh("new decimals", f"(b) Work out {a} ÷ {b}\n\n(3)", dec(v),
          ms(("M1", f"for a start to a method, eg {dec(F(a)*10)} ÷ {b.replace('.', '')} with a correct first digit"), ("A1", f"for digits {dec(v).replace('.', '')}"), ("A1", "(ft) dep on M1 for correct placement of the decimal point")),
          [f"Multiply both by 10: {dec(F(a)*10)} ÷ {b.replace('.', '')}", f"Short or long division gives {dec(v)}"], ["Not multiplying both numbers by 10", "Misplacing the decimal point"], cw="Work out"))
    return out
U["Q01_U01"] = dict(type="maths calculation (decimal multiplication)", method="Multiply as whole numbers then place the decimal point.", profile={"answer": "3 d.p. decimal"}, gen=q01a, orig="15.414")
U["Q01_U02"] = dict(type="maths calculation (decimal division)", method="Make the divisor whole, then divide.", profile={"answer": "1 d.p. decimal"}, gen=q01b, orig="37.4")

# ---------------- Q02 Venn ----------------
def st(s): return "{" + ", ".join(map(str, sorted(s))) + "}" if s else "(none)"
def q02():
    out = []
    for En, E, A, B in [("odd numbers less than 20", set(range(1, 20, 2)), {3, 9, 15}, {1, 3, 5, 15}), ("multiples of 3 up to 30", set(range(3, 31, 3)), {6, 12, 24}, {3, 6, 15, 24, 30}), ("whole numbers from 10 to 20", set(range(10, 21)), {12, 15, 18, 20}, {11, 12, 17, 20})]:
        out.append(sh("new sets", f"ξ = {{{En}}}\nA = {st(A)}\nB = {st(B)}\n\nComplete the Venn diagram for this information." + tot(2, 3), f"A ∩ B: {st(A&B)}; A only: {st(A-B)}; B only: {st(B-A)}; outside: {st(E-A-B)}",
          ms(("C1", "for one correct region"), ("C1", "for two correct regions"), ("C1", "for all regions correct")),
          ["Overlap first: numbers in both A and B", "Then A only and B only", "Every other member of ξ goes outside"], ["Writing overlap numbers twice", "Missing the numbers outside both circles"], figures=[{"type": "venn_blank", "sets": ["A", "B"]}], cw="Complete"))
    return out
U["Q02_U01"] = dict(type="statistics (Venn diagrams)", method="Place the intersection, then each set only, then the rest.", profile={"answer": "sets"}, gen=q02, orig="6, 18 in the overlap")

# ---------------- Q03 subtract mixed numbers ----------------
def q03():
    out = []
    for a, b in [(F(21, 4), F(17, 6)), (F(44, 7), F(7, 2)), (F(19, 6), F(7, 4))]:
        v = a - b; assert v > 0 and v != F(23, 15)
        out.append(sh("new mixed numbers", f"Work out {mixed(a)} − {mixed(b)}\nGive your answer as a mixed number." + tot(3, 3), mixed(v),
          ms(("M2", f"for a complete method, eg {fs(a)} − {fs(b)} with a common denominator (= {fs(v)})"), ("M1", "for two fractions with a correct common denominator, or both converted to improper fractions"), ("A1", f"{mixed(v)} oe", "Must be a mixed number")),
          [f"{mixed(a)} = {fs(a)}, {mixed(b)} = {fs(b)}", f"Common denominator {v.denominator if (a.denominator*b.denominator)%v.denominator==0 else ''}".strip(), f"Difference {fs(v)} = {mixed(v)}"], ["Subtracting the fractions the wrong way round (borrowing error)", "Not giving a mixed number"], cw="Work out"))
    return out
U["Q03_U01"] = dict(type="maths calculation (fractions)", method="Improper fractions over a common denominator, subtract, convert back.", profile={"answer": "mixed number"}, gen=q03, orig="1 8/15")

# ---------------- Q04 house values (flipped: higher start stays higher) ----------------
def q04():
    out = []
    for (n1, v1, d1), (n2, v2, u2), y1, y2 in [(("Tamsin", 250000, 10), ("Raj", 180000, 20), 2018, 2021), (("Gary", 300000, 15), ("Hana", 200000, 25), 2016, 2020), (("Olu", 180000, 5), ("Bea", 150000, 12), 2015, 2019)]:
        a = v1 * (100 - d1) // 100; b = v2 * (100 + u2) // 100; assert a > b
        out.append(sh("new values and percentages (flipped: this time the house that decreased is still worth more)", f"At the end of {y1}\nthe value of {n1}’s house was £{v1:,}\nthe value of {n2}’s house was £{v2:,}\n\nAt the end of {y2}\nthe value of {n1}’s house had decreased by {d1}%\nthe value of {n2}’s house had increased by {u2}%\n\nAt the end of {y2}, whose house had the greater value?\nYou must show how you get your answer.".replace("£" , "£").replace(f"{v1:,}", f"{v1:,}".replace(",", " ")).replace(f"{v2:,}", f"{v2:,}".replace(",", " ")) + tot(4, 4),
          f"{n1}: £{a:,} compared with £{b:,}".replace(",", " "),
          ms(("P1", f"for start to the process, eg {v1} × 0.{d1:02d} (= {v1*d1//100}) or {v2} × {u2/100:g} (= {v2*u2//100}) or 1 − {d1/100:g} or 1 + {u2/100:g}"), ("P1", f"for a complete process to find at least one new value, eg {v1} − \"{v1*d1//100}\" or {v2} × {1+u2/100:g}"), ("A1", f"for one correct value, {a} or {b}"), ("C1", f"for correct conclusion supported by correct figures, eg {n1}, {a} and {b}", "0 marks for a correct answer with no working")),
          [f"{n1}: {d1}% of {v1} = {v1*d1//100}, new value {a}", f"{n2}: {u2}% of {v2} = {v2*u2//100}, new value {b}", f"{a} > {b}, so {n1}"], ["Adding the percentages to the wrong house", "Comparing the percentage changes only"], cw="Whose"))
    return out
U["Q04_U01"] = dict(type="maths reasoning (percentage change, comparison)", method="Apply each percentage change and compare the new values.", profile={"answer": "name with figures (flipped)"}, gen=q04, orig="Rahim")

# ---------------- Q05 ratio difference ----------------
def q05():
    out = []
    for (a, b, c), d, (n1, n2, n3) in [((3, 5, 11), 18, ("Amy", "Ben", "Cara")), ((2, 9, 13), 20, ("Dev", "Ella", "Finn")), ((5, 8, 14), 30, ("Gus", "Holly", "Isla"))]:
        part = F(d, c - b); assert part.denominator == 1; ans = (c - a) * part; assert ans != 33
        out.append(sh("new ratio and difference", f"{n1}, {n2} and {n3} collect stickers.\n\nnumber of stickers {n1} has : number of stickers {n2} has : number of stickers {n3} has = {a} : {b} : {c}\n\n{n3} has {d} more stickers than {n2}.\n\n{n3} has more stickers than {n1}.\nHow many more?" + tot(5, 3), str(ans),
          ms(("P1", f"for relating {d} to {c-b} parts or 1 part = {d} ÷ {c-b} (= {part})"), ("P1", f"for {c} − {a} (= {c-a}) and {d} ÷ {c-b} (= {part}) or {c*part} and {a*part}"), ("A1", "cao")),
          [f"{c} − {b} = {c-b} parts = {d}, so 1 part = {part}", f"{c} − {a} = {c-a} parts", f"{c-a} × {part} = {ans}"], [f"Dividing {d} by the total number of parts", f"Finding how many {n3} has instead of the difference"], cw="How many more"))
    return out
U["Q05_U01"] = dict(type="maths calculation (ratio)", method="Use the difference to find one part, then the difference in parts.", profile={"answer": "whole number"}, gen=q05, orig="33")

# ---------------- Q06 prism height ----------------
def q06():
    out = []
    for b, L, V in [(6, 20, 840), (8, 15, 780), (4, 30, 900)]:
        h = F(2 * V, b * L); assert h.denominator == 1 and h != 12
        out.append(sh("new prism", f"The diagram shows a prism.\nThe cross section of the prism is a right-angled triangle.\nThe base of the triangle has length {b} cm\nThe prism has length {L} cm\nThe prism has volume {V} cm³\n\nWork out the height of the prism.\n\n____ cm" + tot(6, 3), str(h),
          ms(("P1", f"for a process to find the area of cross section, eg {V} ÷ {L} (= {fs(F(V, L))})"), ("P1", f"for a correct equation in h, eg ½ × {b} × h × {L} = {V}, or {fs(F(V,L))} × 2 ÷ {b}"), ("A1", "cao"), ("SC B1", f"for an answer of {h/2} if P0 scored")),
          [f"Cross-section area = {V} ÷ {L} = {fs(F(V, L))} cm²", f"½ × {b} × h = {fs(F(V, L))}", f"h = {h} cm"], ["Forgetting the ½ for the triangle", "Dividing by the base only"],
          figures=[{"type": "solid_diagram", "description": "triangular prism, right-angled triangle cross section", "length_labels": {"base of triangle": f"{b} cm", "length": f"{L} cm"}}], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="geometry (volume of a prism)", method="Volume ÷ length = cross-section area, then solve for the height.", profile={"answer": "whole number"}, gen=q06, orig="12")

# ---------------- Q07 cube and sphere ----------------
def q07():
    out = []
    for r in [6, 9, 15]:
        k = F(4 * r * r, 6); assert k.denominator == 1 and k != 6
        out.append(sh("new radius", f"The diagram shows a cube with edges of length x cm and a sphere of radius {r} cm.\nSurface area of sphere = 4πr²\n\nThe surface area of the cube is equal to the surface area of the sphere.\n\nShow that x = √(kπ) where k is an integer." + tot(7, 4), f"x = √({k}π)",
          ms(("M1", "for a correct expression for the surface area of the cube, eg 6 × x²"), ("M1", f"for a correct expression for the surface area of the sphere, eg 4 × π × {r}² (= {4*r*r}π)"), ("M1", f"for forming a suitable equation, eg 6x² = {4*r*r}π"), ("A1", f"for completing the method to x = √({k}π) or k = {k}")),
          ["Cube surface area = 6x²", f"Sphere surface area = 4π × {r}² = {4*r*r}π", f"6x² = {4*r*r}π, x² = {k}π", f"x = √({k}π), so k = {k}"], ["Using x³ for the cube", f"Using 4π × {r} (not squared)"], cw="Show that"))
    return out
U["Q07_U01"] = dict(type="maths proof (surface area equation)", method="Set the two surface areas equal and solve for x.", profile={"answer": "show that"}, gen=q07, orig="x = √(6π)")

# ---------------- Q08 quadratic ----------------
def q08():
    out = []
    for b, c in [(3, 28), (2, 35), (4, 45)]:
        r = sorted(sp.solve(x**2 - b * x - c, x), reverse=True)
        out.append(sh("new quadratic", f"Solve x² = {b}x + {c}" + tot(8, 3), f"{r[0]} and {str(r[1]).replace('-', '−')}",
          ms(("M1", f"for rearranging to x² − {b}x − {c} (= 0)"), ("M1", f"for (x − {r[0]})(x + {-r[1]}) or correct substitution into the formula"), ("A1", f"for {r[0]} and −{-r[1]}")),
          [f"Rearrange: x² − {b}x − {c} = 0", f"Factorise: (x − {r[0]})(x + {-r[1]}) = 0", f"x = {r[0]} or x = −{-r[1]}"], ["Not rearranging to = 0 first", "Sign errors in the solutions"], cw="Solve"))
    return out
U["Q08_U01"] = dict(type="algebra (solving quadratics)", method="Rearrange to zero and factorise.", profile={"answer": "two integers"}, gen=q08, orig="8 and −3")

# ---------------- Q09 indices ----------------
def q09b():
    out = []
    for bse, ps in [(2, (3, -5, 4)), (5, (1, -4, 5)), (10, (2, -6, 5))]:
        v = bse ** sum(ps); txt = " × ".join(f"{bse}{sup(p) if p != 1 else ''}" for p in ps)
        out.append(sh("new base and powers", f"(b) Find the value of {txt}\n\n(1)", str(v), ms(("B1", "cao")), [f"Add the powers: {' + '.join(str(p) for p in ps)} = {sum(ps)}".replace('+ -', '− '), f"{bse}{sup(sum(ps))} = {v}"], ["Multiplying the powers", "Treating a negative power as negative"], cw="Find"))
    return out
def q09c():
    out = []
    for bse, p in [(3, 2), (5, 3), (4, 3)]:
        out.append(sh("new base and power", f"(c) Find the value of {bse}{sup(-p)}\n\n(1)", f"1/{bse**p}", ms(("B1", "oe")), [f"{bse}{sup(-p)} = 1/{bse}{sup(p)} = 1/{bse**p}"], [f"Writing −{bse**p}", f"Writing −{bse*p}"], cw="Find"))
    return out
def q09d():
    out = []
    for N, r in [(64, 3), (125, 3), (16, 4)]:
        v = round(N ** (1 / r)); assert v ** r == N and v != 3
        out.append(sh("new number", f"(d) Find the value of {N}^(1/{r})\n\n(1)", str(v), ms(("B1", "cao")), [f"Power 1/{r} means the {'cube' if r == 3 else 'fourth'} root", f"{v}{sup(r)} = {N}"], [f"Dividing {N} by {r}", "Finding the square root"], cw="Find"))
    return out
U["Q09_U02"] = dict(type="maths calculation (index laws)", method="Add the powers.", profile={"answer": "integer"}, gen=q09b, orig="3")
U["Q09_U03"] = dict(type="maths calculation (negative indices)", method="Negative power means reciprocal.", profile={"answer": "unit fraction"}, gen=q09c, orig="1/16")
U["Q09_U04"] = dict(type="maths calculation (fractional indices)", method="Power 1/n means nth root.", profile={"answer": "integer"}, gen=q09d, orig="3")

# ---------------- Q10 estimate side (flipped: overestimate) ----------------
Q10 = [(5, 3595, 729, 27), (4, 1932, 484, 22), (9, 1755, 196, 14)]
def q10_s(n, T): return f"The diagram shows a shape made from {n} identical squares.\nThe total area of the shape is {T} cm²\n\n"
def q10a():
    out = []
    for n, T, sq, s in Q10:
        assert T % n == 0 and T // n < sq and round(math.sqrt(T / n)) == s
        out.append(sh("new shape", q10_s(n, T) + "(a) Find an estimate for the length of one side of each square.\nGive your answer correct to the nearest whole number.\n\n____ cm\n\n(3)", str(s),
          ms(("P1", f"for a start to the process, eg {T} ÷ {n} (= {T//n})"), ("P1", f"for a process to find the length of one side, eg √\"{T//n}\" ≈ √{sq}"), ("A1", f"for {s}")),
          [f"One square = {T} ÷ {n} = {T//n} cm²", f"{T//n} is close to {sq} = {s}²", f"Side ≈ {s} cm"], [f"Dividing by {4*n} (perimeter idea)", "Halving instead of square rooting"],
          figures=[{"type": "geometry_diagram", "description": f"shape made from {n} identical squares"}], cw="Find"))
    return out
def q10b():
    out = []
    for n, T, sq, s in Q10:
        out.append(sh("new shape (flipped: overestimate)", q10_s(n, T) + f"(a) Find an estimate for the length of one side of each square. (Answer: {s} cm)\n\n(b) Is your answer to part (a) an underestimate or an overestimate?\nYou must give a reason for your answer.\n\n(1)", f"Overestimate: {T//n} was rounded up to {sq}, so √{sq} = {s} is more than the real side",
          ms(("C1", "for a correct explanation based on their working in (a), eg overestimate because the area of one square was rounded up", "Must be based on the use of a rounded value")),
          [f"Real area of one square = {T//n}", f"You used {sq}, which is bigger", "So the estimate is too big"], ["Saying underestimate without looking at the rounding", "No reason given"], cw="Is ... an underestimate or an overestimate"))
    return out
U["Q10_U01"] = dict(type="maths calculation (estimation with square roots)", method="Area of one square, round to a square number, square root.", profile={"answer": "whole number"}, gen=q10a, orig="30")
U["Q10_U02"] = dict(type="maths reasoning (estimation)", method="Look at which way the value was rounded.", profile={"answer": "under/over with reason (flipped)"}, gen=q10b, orig="underestimate")

# ---------------- Q11 rearranging ----------------
def q11():
    out = []
    for (pa, qa, ra), (pb, qb, rb) in [((4, 3, 1), (5, 2, 3)), ((5, 1, 1), (3, 4, 2)), ((8, 2, 1), (9, 1, 4))]:
        # A: pa by (qa w + y); B: pb w by (qb y + rb)
        eq = sp.Eq(pa * (qa * w + y), pb * w * (qb * y + rb)); sol = sp.solve(eq, y)[0]; num, den = sp.fraction(sp.together(sol))
        if sp.expand(den).coeff(w, 0) < 0: num, den = -num, -den
        ans = f"{es(num)}/({es(den)})"
        A2 = f"{'' if qa == 1 else qa}w + y"; B2 = f"{qb}y + {rb}" if qb != 1 else f"y + {rb}"
        out.append(sh("new rectangles", f"The diagram shows two rectangles, A and B.\nRectangle A is {pa} cm by ({A2}) cm.\nRectangle B is {pb}w cm by ({B2}) cm.\n\nThe area of rectangle A is equal to the area of rectangle B.\n\nFind an expression for y in terms of w." + tot(11, 4), f"y = {ans}",
          ms(("P1", f"for forming an equation, eg {pa}({A2}) = {pb}w({B2})"), ("P1", f"for expanding brackets correctly and isolating y terms, eg {es(pa*y)} − {es(pb*qb*w*y)} = {es(pb*rb*w - pa*qa*w)}"), ("P1", "(dep on two terms in y) for factorising out the y"), ("A1", f"for y = {ans} oe")),
          [f"{pa}({A2}) = {pb}w({B2})", f"{es(pa*(qa*w+y))} = {es(pb*w*(qb*y+rb))}", "Collect y terms on one side and factorise", f"y = {ans}"], ["Not factorising out y", "Expanding pb w(qb y + rb) wrongly"], cw="Find"))
    return out
U["Q11_U01"] = dict(type="algebra (changing the subject)", method="Equate areas, expand, collect y terms, factorise, divide.", profile={"answer": "algebraic fraction"}, gen=q11, orig="y = 30w/(6 − 21w)")

# ---------------- Q12 cumulative frequency ----------------
Q12 = [("masses, in grams, of 60 tomatoes", "m", 10, [5, 9, 18, 15, 9, 4]), ("times, in minutes, that 80 people waited", "t", 6, [6, 14, 24, 20, 10, 6]), ("lengths, in cm, of 50 leaves", "l", 4, [3, 8, 16, 12, 7, 4])]
def q12_d(i):
    ctx, v, wd, fr = Q12[i]; cf = [sum(fr[:k + 1]) for k in range(len(fr))]; N = cf[-1]; ub = [wd * (k + 1) for k in range(len(fr))]
    half = F(N, 2); j = next(k for k in range(len(cf)) if cf[k] >= half); lo = cf[j - 1] if j else 0
    med = wd * j + F(half - lo, fr[j]) * wd
    rows = "\n".join(f"| 0 < {v} ≤ {u} | {c} |" for u, c in zip(ub, cf))
    return ctx, v, wd, cf, N, ub, med, f"The cumulative frequency table gives information about the {ctx}.\n\n| Value | Cumulative frequency |\n{rows}\n\n"
def q12a():
    out = []
    for i in range(3):
        ctx, v, wd, cf, N, ub, med, s = q12_d(i); pts = ", ".join(f"({u}, {c})" for u, c in zip(ub, cf))
        out.append(sh("new table", s + "(a) On the grid, draw a cumulative frequency graph for this information.\n\n(2)", f"Points plotted at {pts} (and (0, 0)), joined by a curve or line segments",
          ms(("M1", "for 5 or 6 points plotted correctly", "If histograms drawn, points must be identified"), ("A1", "for a fully correct graph", "Accept a smooth curve or line segments"), ("SC B1", "if 5 or 6 points plotted not at the end but consistent within each interval and joined")),
          ["Plot each cumulative frequency at the upper end of its class", "Join with a smooth curve"], ["Plotting at the midpoints", "Plotting frequencies, not cumulative frequencies"], figures=[{"type": "blank_grid", "x_label": "Value", "y_label": "Cumulative frequency", "x_axis": {"min": 0, "max": ub[-1]}, "y_axis": {"min": 0, "max": N}}], cw="Draw"))
    return out
def q12b():
    out = []
    for i in range(3):
        ctx, v, wd, cf, N, ub, med, s = q12_d(i); m = float(med); lo, hi = math.floor(m * 2 - 0.5) / 2, math.ceil(m * 2 + 0.5) / 2
        lo, hi = round(m - 0.6, 1), round(m + 0.6, 1)
        out.append(sh("new table", s + f"(b) Use the graph to find an estimate for the median.\n\n(1)", f"{m:.1f} (accept {lo} to {hi})",
          ms(("B1", f"for an answer in the range {lo} to {hi} or ft their cf graph")),
          [f"Median at cumulative frequency {N}/2 = {fs(F(N,2))}", f"Read across to the curve and down: about {m:.1f}"], [f"Reading at {N} instead of {fs(F(N,2))}", "Reading the wrong axis"], cw="Find"))
        assert abs(m - 13.5) > 1
    return out
U["Q12_U01"] = dict(type="statistics (cumulative frequency graph)", method="Plot at upper class boundaries and join.", profile={"answer": "graph"}, gen=q12a, orig="graph")
U["Q12_U02"] = dict(type="statistics (median from cumulative frequency)", method="Read across at half the total.", profile={"answer": "range"}, gen=q12b, orig="13 to 14")

# ---------------- Q14 compound shape area ----------------
def q14():
    out = []
    for top, step, left, bot in [((1, 2), 3, (1, 9), (2, 5)), ((1, 3), 5, (1, 8), (2, 7)), ((1, 4), 2, (1, 12), (3, 1))]:
        T = top[0] * x + top[1]; L = left[0] * x + left[1]; B = bot[0] * x + bot[1]; A = sp.expand(L * B - step * (B - T))
        f = lambda e: es(e)
        out.append(sh("new shape", f"Here is a shape with all its measurements in centimetres.\nIt is a rectangle {f(L)} tall and {f(B)} wide with a {step} by ({f(sp.expand(B - T))}) rectangle cut from the top right corner, leaving a top edge of length {f(T)}.\n\nThe area of the shape is A cm²\n\nShow that A = {f(A)}" + tot(14, 3), f"A = {f(A)}",
          ms(("M1", f"for a start, eg one correct area, eg {step}({f(T)}) or ({f(L)})({f(B)})"), ("M1", f"for a complete expression for the total area, eg ({f(L)})({f(B)}) − {step}({f(sp.expand(B-T))})"), ("A1", f"for a complete chain of reasoning with fully correct algebra leading to {f(A)}")),
          [f"Big rectangle: ({f(L)})({f(B)}) = {f(sp.expand(L*B))}", f"Cut-out: {step}({f(sp.expand(B-T))}) = {f(sp.expand(step*(B-T)))}", f"A = {f(A)}"], ["Using the wrong length for the cut-out", "Sign error when subtracting"],
          figures=[{"type": "geometry_diagram", "description": "L-shape (rectilinear), all right angles", "length_labels": {"top": f(T), "step down": str(step), "left side": f(L), "bottom": f(B)}}], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="algebra (area expression)", method="Split or subtract rectangles, expand and simplify.", profile={"answer": "show that"}, gen=q14, orig="2x² + 24x + 46")

# ---------------- Q15 algebraic fractions ----------------
def q15():
    out = []
    for (a, b, d), (p, q) in [((3, 2, 4), (2, 3)), ((5, -1, 3), (1, 4)), ((2, 5, 3), (4, 7))]:
        e = sp.together((a * x + b) / (d * x) + F(p, q)); L = sp.lcm(d, q); num = sp.expand((a * x + b) * (L // d) + p * (L // q) * x)
        assert sp.simplify(e - num / (L * x)) == 0
        out.append(sh("new fractions", f"Show that ({es(a*x+b)})/({d}x) + {p}/{q} can be written in the form (ax + b)/(cx) where a, b and c are integers." + tot(15, 3), f"({es(num)})/({L}x)",
          ms(("M1", f"for method to write at least one fraction with a suitable denominator, eg ({es((a*x+b)*(L//d))})/({L}x) or {p*(L//q)}x/({L}x)"), ("M1", "for method to combine the fractions"), ("A1", f"for correct algebra leading to ({es(num)})/({L}x) oe")),
          [f"Common denominator {L}x", f"({es((a*x+b)*(L//d))} + {p*(L//q)}x)/({L}x)", f"= ({es(num)})/({L}x)"], ["Adding numerators and denominators", "Multiplying only one term of the numerator"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="algebra (algebraic fractions)", method="Common denominator, combine, simplify.", profile={"answer": "show that"}, gen=q15, orig="(26x + 15)/(10x)")

# ---------------- Q16 without replacement ----------------
def q16():
    out = []
    for (r, rn), (y_, yn), nm in [((4, "red"), (6, "yellow"), "Jude"), ((5, "blue"), (4, "white"), "Mo"), ((3, "red"), (7, "yellow"), "Kit")]:
        N = r + y_; p1 = F(r * y_ * (y_ - 1), N * (N - 1) * (N - 2)); v = 3 * p1; assert v != F(15, 28)
        out.append(sh("new counters", f"There are only {r} {rn} counters and {y_} {yn} counters in a bag.\n{nm} takes at random 3 counters from the bag.\n\nWork out the probability that {nm} takes exactly one {rn} counter." + tot(16, 4), fs(v),
          ms(("P1", f"for {y_-1}/{N-1} or {r-1}/{N-1} or {y_}/{N-1} as a probability for the second counter"), ("P1", f"for one correct product, eg {r}/{N} × {y_}/{N-1} × {y_-1}/{N-2} (= {r*y_*(y_-1)}/{N*(N-1)*(N-2)})"), ("P1", f"for a complete process, eg 3 × {r*y_*(y_-1)}/{N*(N-1)*(N-2)}"), ("A1", f"{fs(v)} oe"), ("SC B1", f"for {fs(3*F(r,N)*F(y_,N)**2)} (with replacement)")),
          [f"P({rn[0].upper()}, {yn[0].upper()}, {yn[0].upper()}) = {r}/{N} × {y_}/{N-1} × {y_-1}/{N-2} = {fs(p1)}", "The red can be first, second or third: 3 orders", f"3 × {fs(p1)} = {fs(v)}"], ["Replacing the counters", "Using only one order"], cw="Work out"))
    return out
U["Q16_U01"] = dict(type="probability (without replacement)", method="Product along one order, times the number of orders.", profile={"answer": "fraction"}, gen=q16, orig="15/28")

# ---------------- Q17 region ----------------
Q17 = [("y < 2x + 1", "x < 2", "y > −x − 2", [(-1, -1), (2, 5), (2, -4)]), ("2y > x − 4", "x > −3", "y < 2 − x", [(-3, F(-7, 2)), (-3, 5), (F(8, 3), F(-2, 3))]), ("x + y < 4", "x > −2", "2y > x − 6", [(-2, -4), (-2, 6), (F(14, 3), F(-2, 3))])]
def pt(p): return f"({fs(p[0])}, {fs(p[1])})".replace("-", "−")
def q17():
    out = []
    for a, b, c, vs in Q17:
        lines = [i.replace("<", "=").replace(">", "=") for i in (a, b, c)]
        out.append(sh("new inequalities", f"On the grid show, by shading, the region that satisfies all of these inequalities.\n\n{a}    {b}    {c}\n\nLabel the region R." + tot(17, 3), f"Region R: inside the triangle with vertices {', '.join(pt(v) for v in vs)} (boundaries not included)",
          ms(("M1", f"for two of the lines {', '.join(lines)} correctly drawn", "Accept full or broken lines"), ("M1", "for all three lines correctly drawn"), ("A1", "for a fully correct region indicated", "Shading not needed if intention is clear")),
          [f"Draw {', '.join(lines)}", "Test a point such as (0, 0) in each inequality", f"R is the triangle with corners {', '.join(pt(v) for v in vs)}"], ["Shading the wrong side of a line", "Drawing x = 2 as y = 2"],
          figures=[{"type": "blank_grid", "x_axis": {"min": -6, "max": 6}, "y_axis": {"min": -6, "max": 6}}], cw="Show"))
    return out
U["Q17_U01"] = dict(type="algebra (graphical inequalities)", method="Draw the three boundary lines and shade the common region.", profile={"answer": "region"}, gen=q17, orig="region")

# ---------------- Q18 trapezium ----------------
def q18():
    out = []
    for bc, A, (p, q) in [(8, 62, (2, 3)), (10, 90, (3, 5)), (12, 78, (2, 3))]:
        h = F(bc, 2); s = 2 * A / h; ab = s * F(p, p + q); assert ab != F(88, 5)
        out.append(sh("new trapezium", f"Here is trapezium ABCD.\nAB is parallel to DC.\nBC = {bc} cm and angle BCD = 30°.\n\nThe area of the trapezium is {A} cm²\n\nthe length of AB : the length of CD = {p} : {q}\n\nFind the length of AB.\n\n____ cm" + tot(18, 5), dec(ab),
          ms(("P1", f"for correct trig statement, eg sin 30 = h/{bc}"), ("P1", f"for complete process to find h, eg {bc} × ½ (= {fs(h)})"), ("P1", f"for correct substitution into the area of a trapezium formula, eg ½(a + b) × {fs(h)} = {A} or a + b = {fs(s)}"), ("P1", f"for complete correct process to find AB, eg {fs(s)} ÷ {p+q} × {p}"), ("A1", "cao")),
          [f"h = {bc} sin 30° = {fs(h)} cm", f"½(AB + CD) × {fs(h)} = {A}, so AB + CD = {fs(s)}", f"AB = {fs(s)} × {p}/{p+q} = {dec(ab)} cm"], ["Using cos 30 for the height", f"Sharing in the ratio {p} : {q} wrongly"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "trapezium ABCD, AB parallel to DC, AB at the top", "length_labels": {"BC": f"{bc} cm"}, "angle_labels": {"BCD": "30°"}}], cw="Find"))
    return out
U["Q18_U01"] = dict(type="geometry (trapezium area with trigonometry and ratio)", method="Height from sin 30, sum of sides from the area, share in the ratio.", profile={"answer": "decimal"}, gen=q18, orig="17.6")

# ---------------- Q19 rationalise ----------------
def q19():
    out = []
    for p, m, q in [(7, 2, 4), (9, 2, 6), (11, 3, 4)]:
        e = sp.radsimp((p + m * sp.sqrt(3)) / (q + sp.sqrt(3))); e = sp.expand(e); b = sp.fraction(sp.together(e))[1]; a = sp.expand(e * b - sp.sqrt(3))
        assert a.is_integer and (a, b) != (17, 11)
        sq = m * m * 3; num = sp.expand((p + m * sp.sqrt(3)) * (q - sp.sqrt(3))); den = q * q - 3
        out.append(sh("new surds", f"Show that ({p} + √{sq})/({q} + √3) can be written in the form (a + √3)/b, where a and b are integers." + tot(19, 4), f"({a} + √3)/{b}",
          ms(("M1", f"(indep) for writing √{sq} as {m}√3"), ("M1", f"for method to rationalise the denominator, eg multiply by ({q} − √3)/({q} − √3)"), ("M1", "(dep) for expanding, condone one error"), ("A1", f"for a complete chain of reasoning leading to ({a} + √3)/{b}")),
          [f"√{sq} = {m}√3", f"Multiply top and bottom by {q} − √3", f"Numerator: {str(num).replace('sqrt(3)', '√3').replace('*', '')}, denominator {q}² − 3 = {den}", f"Divide by the common factor: ({a} + √3)/{b}"], ["Multiplying by the same bracket, not the conjugate", "Errors expanding (√3)² "], cw="Show that"))
    return out
U["Q19_U01"] = dict(type="maths calculation (rationalising surds)", method="Simplify the surd, multiply by the conjugate, expand, simplify.", profile={"answer": "show that"}, gen=q19, orig="(17 + √3)/11")

# ---------------- Q20 circle and line ----------------
def q20():
    out = []
    for r2, (m, c), lab in [("25", (1, 2), "y − x = 2"), ("20.25", (-2, 3), "y + 2x = 3"), ("36", (3, 2), "y − 3x = 2")]:
        R = float(r2); sols = sp.solve([x**2 + y**2 - sp.Rational(r2), y - m * x - c], [x, y]); sols = sorted((float(a), float(b)) for a, b in sols)
        txt = "; ".join(f"x = {a:.1f}, y = {b:.1f}" for a, b in sols)
        out.append(sh("new circle and line", f"The diagram shows the graph of x² + y² = {r2}\n\nUse the graph to find estimates for the solutions of the simultaneous equations\nx² + y² = {r2}\n{lab}" + tot(20, 3), txt + " (accept ± 0.1)",
          ms(("M1", f"for drawing the graph of {lab}"), ("A1", "for one correct pair of values, or both correct x values, or both correct y values"), ("A1", "for both correct pairs, correctly matched", "Accept answers within 0.1")),
          [f"Draw the line {lab} (y = {co(m) if m not in (1, -1) else ('' if m == 1 else '−')}x + {c})".replace("+ -", "− "), "Read off where it crosses the circle", txt], ["Drawing the line with the wrong gradient", "Mismatching the x and y values"],
          figures=[{"type": "curve_graph", "equation": f"x² + y² = {r2}", "x_axis": {"min": -7, "max": 7}, "y_axis": {"min": -7, "max": 7}}], cw="Use"))
    return out
U["Q20_U01"] = dict(type="algebra (graphical simultaneous equations with a circle)", method="Draw the line on the circle and read the intersections.", profile={"answer": "two coordinate pairs (1 d.p.)"}, gen=q20, orig="(2.1, 5.1), (−2.9, −4.7)")

# ---------------- Q21 functions ----------------
Q21 = [((2, 1), 6), ((1, 3), 8), ((4, -1), 5)]
def fdesc(a, b, k): return f"f(x) = {co(a)}x² {'+' if b > 0 else '−'} {abs(b)} for x > 0 and g(x) = {k}/x² for x > 0"
def q21a():
    out = []
    for (a, b), k in Q21:
        f1 = a + b; v = F(k, f1 * f1); assert v != F(1, 4)
        out.append(sh("new functions", f"The functions f and g are such that\n{fdesc(a, b, k)}\n\n(a) Work out gf(1)\n\n(2)", fs(v),
          ms(("M1", f"for f(1) = {f1} and a clear intention to find g({f1})"), ("A1", f"{fs(v)} oe")), [f"f(1) = {a} + {b} = {f1}".replace("+ -", "− "), f"g({f1}) = {k}/{f1}² = {fs(v)}"], ["Working out fg(1) instead", f"Squaring only part of f(1)"], cw="Work out"))
    return out
def q21b():
    out = []
    for (a, b), k in Q21:
        K = a * k * k; bb = f"x {'−' if b > 0 else '+'} {abs(b)}"
        out.append(sh("new functions", f"The functions f and g are such that\n{fdesc(a, b, k)}\n\nThe function h is such that h = (fg)⁻¹\n\n(b) Find h(x)\n\n(4)", f"h(x) = ⁴√({K}/({bb}))",
          ms(("M1", f"for finding fg(x), eg {co(a)}({k}/x²)² {'+' if b > 0 else '−'} {abs(b)} or {K}/x⁴ {'+' if b > 0 else '−'} {abs(b)}"), ("M1", f"for start of method to find the inverse, eg y {'−' if b > 0 else '+'} {abs(b)} = {K}/x⁴"), ("M1", f"for x⁴ = {K}/(y {'−' if b > 0 else '+'} {abs(b)})"), ("A1", f"⁴√({K}/({bb})) oe")),
          [f"fg(x) = {co(a)}({k}/x²)² {'+' if b > 0 else '−'} {abs(b)} = {K}/x⁴ {'+' if b > 0 else '−'} {abs(b)}", f"Let y = fg(x): x⁴ = {K}/(y {'−' if b > 0 else '+'} {abs(b)})", f"h(x) = ⁴√({K}/({bb}))"], ["Finding gf instead of fg", "Taking a square root instead of a fourth root"], cw="Find"))
    return out
U["Q21_U01"] = dict(type="algebra (composite functions)", method="Work out the inner function first.", profile={"answer": "fraction"}, gen=q21a, orig="1/4")
U["Q21_U02"] = dict(type="algebra (inverse of a composite function)", method="Form fg(x), swap and rearrange.", profile={"answer": "expression with a fourth root"}, gen=q21b, orig="⁴√(48/(x − 1))")

# ---------------- Q22 turning point ----------------
def q22():
    out = []
    for c, b, a in [(5, 16, -4), (7, -12, -2), (4, 30, -5)]:
        h = F(-b, 2 * a); k = c + b * h + a * h * h; e = c + b * x + a * x**2
        disp = f"y = {c} {'+' if b > 0 else '−'} {abs(b)}x − {-a}x²"
        out.append(sh("new quadratic", f"Find the coordinates of the turning point on the curve with equation {disp}\nYou must show all your working." + tot(22, 4), f"({fs(h)}, {fs(k)})".replace("-", "−"),
          ms(("P1", f"for factorising {a} from the expression, eg {a}(x² {'−' if b > 0 else '+'} {abs(F(b, -a))}x) + {c}".replace("+ -", "− ")), ("P1", f"for starting to complete the square, eg (x {'−' if h > 0 else '+'} {abs(h)})² − {h*h}"), ("P1", f"for completing the process, eg {a}(x {'−' if h > 0 else '+'} {abs(h)})² + {fs(k)}"), ("A1", "cao", "An answer only and no working is 0 marks")),
          [f"{disp[4:]} = {a}(x² {'−' if b > 0 else '+'} {abs(F(b, -a))}x) + {c}", f"= {a}[(x {'−' if h > 0 else '+'} {abs(h)})² − {h*h}] + {c}", f"= {a}(x {'−' if h > 0 else '+'} {abs(h)})² + {fs(k)}", f"Turning point ({fs(h)}, {fs(k)})".replace("-", "−")], ["Sign error on the x-coordinate", "Forgetting to multiply the −h² term by the factor"], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (completing the square, turning points)", method="Factor out the x² coefficient, complete the square, read the turning point.", profile={"answer": "coordinates"}, gen=q22, orig="(3, 36)")
