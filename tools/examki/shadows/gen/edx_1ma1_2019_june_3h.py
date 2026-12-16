"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2019 Paper 3H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2019_JUNE_3H"
U = {}
x, y = sp.symbols('x y')
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v): return fs(v) if F(v).denominator == 1 else f"({fs(v)})"
def r(v, d): return f"{round(float(v) + 1e-12, d):.{d}f}"
def st(s): return "{" + ", ".join(map(str, sorted(s))) + "}"

# ---------------- Q01 Venn ----------------
Q01 = [(set(range(1, 11)), {2, 3, 5, 7}, {1, 3, 5, 7, 9}), (set(range(1, 13)), {2, 4, 6, 8, 10, 12}, {3, 6, 9, 12}), (set(range(1, 10)), {2, 3, 4, 7}, {1, 3, 4, 7, 8})]
def q01_stem(i):
    E, A, B = Q01[i]; return E, A, B, f"ξ = {st(E)}\nA = {st(A)}\nB = {st(B)}\n\n"
def q01a():
    out = []
    for i in range(3):
        E, A, B, s = q01_stem(i); ab, ao, bo, nn = A & B, A - B, B - A, E - A - B
        out.append(sh("new sets", s + "(a) Complete the Venn diagram to represent this information.\n\n(3)", f"A ∩ B: {st(ab)}; A only: {st(ao)}; B only: {st(bo)}; outside: {st(nn)}",
          ms(("M1", f"for {', '.join(map(str, sorted(ab)))} in the intersection only"), ("M1", f"for {', '.join(map(str, sorted(ao)))} in set A only or {', '.join(map(str, sorted(bo)))} in set B only or {', '.join(map(str, sorted(nn)))} in (A ∪ B)' only"), ("C1", "for all numbers correctly placed in the Venn diagram")),
          ["Put the numbers in both sets in the overlap first", "Then A only and B only", "Numbers in neither go outside the circles"], ["Writing the overlap numbers twice", "Leaving out numbers that are in neither set"],
          figures=[{"type": "venn_blank", "sets": ["A", "B"]}], cw="Complete"))
    return out
def q01b():
    out = []
    for i in range(3):
        E, A, B, s = q01_stem(i); v = F(len(A & B), len(E)); assert v != F(2, 9)
        out.append(sh("new sets", s + "A number is chosen at random from the universal set ξ.\n\n(b) Find the probability that the number is in the set A ∩ B\n\n(2)", fs(v),
          ms(("M1", f"ft for identification of {len(A & B)} or {len(E)} or ft diagram", f"eg could be a ratio {len(A&B)} : {len(E)}"), ("A1", f"{len(A&B)}/{len(E)} oe or ft diagram", f"Accept {dec(round(float(v),4))} or equivalent fraction")),
          [f"A ∩ B = {st(A & B)}: {len(A & B)} numbers", f"ξ has {len(E)} numbers", f"P = {len(A&B)}/{len(E)} = {fs(v)}"], ["Using A ∪ B instead of A ∩ B", "Dividing by the number in A"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="statistics (Venn diagrams)", method="Place the intersection first, then each set only, then the rest.", profile={"answer": "sets of whole numbers"}, gen=q01a, orig="6, 9 in the overlap")
U["Q01_U02"] = dict(type="statistics (Venn probability)", method="Count the elements in A ∩ B over the number in ξ.", profile={"answer": "proper fraction"}, gen=q01b, orig="2/9")

# ---------------- Q02 compound interest ----------------
def q02():
    out = []
    for nm, P0, rate, n in [("Owen", 150000, F(25, 10), 3), ("Leah", 80000, F(32, 10), 5), ("Sam", 250000, F(18, 10), 4)]:
        tot_ = P0 * (1 + rate / 100) ** n; i = tot_ - P0; s = f"{float(i):.2f}"; assert s != "12272.70"
        first = P0 * rate / 100
        out.append(sh("new amount, rate and time", f"{nm} invests £{P0:,} in a savings account for {n} years.\nThe account pays compound interest at a rate of {dec(rate)}% per annum.\n\nCalculate the total amount of interest {nm} will get at the end of {n} years.\n\n£____".replace(",", " ") + tot(2, 3), s,
          ms(("M1", f"for evidence of using a correct first step eg {P0} × {dec(rate/100)} (= {dec(first)}) or {P0} × {dec(1 + rate/100)} (= {dec(P0*(1+rate/100))})"), ("M1", f"for evidence of a compound interest method eg {P0} × {dec(1 + rate/100)}^{n}", "values may be rounded or truncated to 2 dp"),
             ("A1", f"for {s} (accept {float(i) - 0.01:.2f} to {float(i) + 0.01:.2f})"), ("SC B2", f"for {float(tot_):.2f} (the total amount, not the interest)")),
          [f"Multiplier = {dec(1 + rate/100)}", f"Amount = {P0} × {dec(1 + rate/100)}^{n} = £{float(tot_):.2f}", f"Interest = {float(tot_):.2f} − {P0} = £{s}"],
          ["Giving the total amount instead of the interest", f"Using simple interest ({dec(first * n)})", "Rounding during the working"], cw="Calculate"))
    return out
U["Q02_U01"] = dict(type="maths calculation (compound interest)", method="Multiply by (1 + r/100)^n, then subtract the original amount.", profile={"answer": "money to 2 d.p."}, gen=q02, orig="12272.70")

# ---------------- Q03 grouped data ----------------
Q03 = [("plants", "Height (h cm)", "h", 10, [8, 15, 20, 12, 15, 10]), ("parcels", "Mass (m kg)", "m", 10, [12, 15, 11, 9, 8, 5]), ("cucumbers", "Length (l cm)", "l", 10, [4, 6, 8, 10, 20, 12])]
def q03_stem(i):
    nm, hd, v, w, fr = Q03[i]; n = sum(fr)
    rows = "\n".join(f"| {w*(j+1)} < {v} ≤ {w*(j+2)} | {f} |" for j, f in enumerate(fr))
    return nm, hd, v, w, fr, n, f"The table shows information about the {hd.split(' (')[0].lower()}s of {n} {nm}.\n\n| {hd} | Frequency |\n{rows}\n\n"
def q03a():
    out = []
    for i in range(3):
        nm, hd, v, w, fr, n, s = q03_stem(i); pos = F(n + 1, 2); cum = 0
        for j, f in enumerate(fr):
            cum += f
            if cum >= pos: break
        cls = f"{w*(j+1)} < {v} ≤ {w*(j+2)}"; assert cls != "40 < h ≤ 50"
        out.append(sh("new table", s + "(a) Find the class interval that contains the median.\n\n(1)", cls, ms(("B1", f"accept {w*(j+1)} – {w*(j+2)} oe")),
          [f"Median is the {dec(pos)}th value", "Add the frequencies until the running total reaches it", f"It is in {cls}"], ["Giving the modal class", "Giving the middle class of the table"], cw="Find"))
    return out
def q03b():
    out = []
    for i in range(3):
        nm, hd, v, w, fr, n, s = q03_stem(i); pts = [(w * (j + 1) + w // 2, f) for j, f in enumerate(fr)]
        out.append(sh("new table", s + "(b) On the grid, draw a frequency polygon for the information in the table.\n\n(2)", "Points " + ", ".join(f"({a}, {b})" for a, b in pts) + " joined with straight lines",
          ms(("B2", f"for fully correct polygon with points plotted at the midpoints: " + ", ".join(f"({a}, {b})" for a, b in pts), "Joining must be with line segments"),
             ("B1", "for points plotted correctly but not joined by straight lines, or joining points at correct heights consistently within intervals, or correct polygon with one point incorrect, or with first and last points joined")),
          ["Plot each frequency at the midpoint of its class", "Join the points with straight lines (do not join the first to the last)"], ["Plotting at the class ends", "Drawing a histogram or closing the polygon"],
          figures=[{"type": "blank_grid", "x_label": hd, "y_label": "Frequency", "x_axis": {"min": 0, "max": w * 8}, "y_axis": {"min": 0, "max": max(fr) + 4}}], cw="Draw"))
    return out
U["Q03_U01"] = dict(type="statistics (grouped data: median class)", method="Find the median position, then the class reached by the running total.", profile={"answer": "class interval"}, gen=q03a, orig="40 < h ≤ 50")
U["Q03_U02"] = dict(type="statistics (frequency polygons)", method="Plot frequencies at class midpoints and join with straight lines.", profile={"answer": "graph"}, gen=q03b, orig="polygon through midpoints")

# ---------------- Q04 misleading time series ----------------
Q04 = [("Mia", "ice creams sold, in hundreds, at a beach kiosk", ["the vertical axis starts at 20, not 0, and has no zigzag break", "the points are joined with a smooth curve instead of straight lines"], "Quarters 1 to 4 for 2017 and 2018; vertical axis labelled 20, 25, 30, 35"),
       ("Theo", "people, in thousands, using a leisure centre", ["the vertical scale is not linear (it goes 2, 4, 5, 8)", "quarter 3 of 2018 is missing from the horizontal axis"], "Quarters 1, 2, 4 shown for 2018 and 1 to 4 for 2019; vertical axis labelled 2, 4, 5, 8"),
       ("Ruby", "train tickets sold, in thousands, at a station", ["the vertical axis has no label or units", "the quarters are not equally spaced along the horizontal axis"], "Quarters 1 to 4 for 2016 and 2017 at uneven spacing; vertical axis numbered 0 to 12 with no title")]
def q04():
    out = []
    for nm, what, faults, desc in Q04:
        out.append(sh("new graph with different faults", f"{nm} has drawn a time series graph to show the numbers of {what}.\n\nWrite down two things that are wrong or could be misleading with this graph.\n\n1 ____\n2 ____" + tot(4, 2), "; ".join(faults),
          ms(("B2", "Two different statements", "Acceptable: " + "; ".join(faults)), ("B1", "One statement eg from those above")),
          ["Check the axes: start, scale, labels", "Check how the points are joined and whether every time period is shown"], ["Describing the trend instead of what is wrong", "Saying 'no title' (not a fault in the data display)"],
          figures=[{"type": "time_series_graph", "description": desc, "faults_built_in": faults}], cw="Write down"))
    return out
U["Q04_U01"] = dict(type="statistics (misleading graphs)", method="Check axes, scales, labels and joining for faults.", profile={"answer": "two statements"}, gen=q04, orig="axis does not start at 0; joined with a curve")

# ---------------- Q05 hexagon ----------------
def q05():
    out = []
    for b, k in [(126, 2), (132, 2), (140, 3)]:
        D = F(720 - 2 * b, 2 * (k + 1)); C = k * D; assert D.denominator == 1 and C < 180 and C != 162
        out.append(sh("new angle and ratio", f"The diagram shows a hexagon.\nThe hexagon has one line of symmetry.\n\nFA = BC\nEF = CD\nAngle ABC = {b}°\nAngle BCD = {k} × angle CDE\n\nWork out the size of angle AFE.\nYou must show all your working.\n\n____°" + tot(5, 4), f"{C}°",
          ms(("M1", "for method to find sum of the interior angles of a hexagon eg (6 − 2) × 180 (= 720) oe"), ("M1", f"for method to use ratio {k} : 1, eg ([angle sum of hexagon] − 2 × {b}) ÷ {2*(k+1)} (= {D}) or {b} + {b} + {k}x + {k}x + x + x = 720"),
             ("M1", f"for finding angle CDE = {D} or for complete process to find angle AFE"), ("C1", f"for accurate working leading to angle AFE = {C}", f"Award 0 marks for {C} without working")),
          ["Angle sum of a hexagon = 720°", f"By symmetry: angle BAF = {b}°, angle AFE = angle BCD, angle FED = angle CDE", f"{b} + {b} + {k}x + {k}x + x + x = 720, so x = {D}", f"AFE = {k} × {D} = {C}°"],
          ["Using 540° or 360° as the angle sum", "Not using the symmetry", f"Giving angle CDE ({D}°)"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "hexagon ABCDEF with one line of symmetry (through the midpoints of AB and DE)", "angle_labels": {"ABC": f"{b}°"}}], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="geometry with a diagram (angles in polygons)", method="Angle sum of a hexagon with symmetry and a ratio gives an equation.", profile={"answer": "whole-number angle"}, gen=q05, orig="162°")

# ---------------- Q06 paint for cylinders ----------------
def q06():
    out = []
    for nm, nt, d, h, cov, tins in [("Ellie", 4, 1.2, 1.5, 6, 6), ("Marcus", 2, 2.0, 2.4, 5, 9), ("Femi", 5, 1.0, 1.4, 2.5, 12)]:
        rr = d / 2; ends = 2 * math.pi * rr ** 2; curved = 2 * math.pi * rr * h; one = ends + curved; total = nt * one; have = cov * tins
        assert total < have  # flipped: original answer was No
        out.append(sh("new tanks and tins (this time there is enough)", f"{nm} has to cover {nt} tanks completely with paint.\nEach tank is in the shape of a cylinder with a top and a bottom.\nThe tank has a diameter of {d} m and a height of {h} m.\n\n{nm} has {tins} tins of paint.\nEach tin of paint covers {dec(F(str(cov)))} m²\n\nHas {nm} got enough paint to cover completely the {nt} tanks?\nYou must show how you get your answer." + tot(6, 5),
          f"Yes: {total:.2f} m² needed, {dec(F(str(have)))} m² available",
          ms(("P1", f"for finding the area of a circle eg π × {rr}² (= {math.pi*rr*rr:.3f}...)"), ("P1", f"for finding the curved surface area eg 2π × {rr} × {h} (= {curved:.3f}...)"),
             ("P1", f"for use of the coverage information with an area, or for process to find total coverage for comparison eg {dec(F(str(cov)))} × {tins} (= {dec(F(str(have)))})"),
             ("P1", f"(dep P1) for finding total surface area for {nt} tanks eg [total surface area] × {nt} (= {total:.2f}...)", f"or complete process to find the number of tins needed (= {total/cov:.2f}...)"),
             ("C1", f"for conclusion \"Yes\" supported by accurate figures eg {total:.1f} < {dec(F(str(have)))} or {total/cov:.2f} tins (< {tins})", f"A statement of \"Yes\" alone gets 0 marks")),
          [f"Two ends: 2 × π × {rr}² = {ends:.3f} m²", f"Curved surface: 2π × {rr} × {h} = {curved:.3f} m²", f"One tank: {one:.3f} m²; {nt} tanks: {total:.2f} m²", f"Paint covers {tins} × {dec(F(str(cov)))} = {dec(F(str(have)))} m², so yes"],
          ["Using the volume instead of the surface area", "Forgetting the top and bottom", "Using the diameter as the radius"],
          figures=[{"type": "solid_diagram", "description": "cylinder", "length_labels": {"diameter": f"{d} m", "height": f"{h} m"}}], cw="Has ... got enough"))
    return out
U["Q06_U01"] = dict(type="geometry problem solving (surface area, decision)", method="Total surface area of all the cylinders, compare with the paint coverage.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q06, orig="No")

# ---------------- Q07 calculator ----------------
def q07():
    out = []
    for a, fn, ang, b, c in [(3.6, "cos", 28, 6.4, 31.2), (4.8, "sin", 65, 9.1, 72.5), (1.9, "tan", 37, 5.3, 19.8)]:
        num = a * getattr(math, fn)(math.radians(ang)); den = b * b - c; v = math.sqrt(num / den); s = f"{v:#.3g}"; assert den > 0 and s != "0.319"
        out.append(sh("new numbers and trig function", f"Work out √[({a} × {fn} {ang}°) / ({b}² − {c})]\n\nGive your answer correct to 3 significant figures." + tot(7, 2), s,
          ms(("M1", f"for partial method eg {num:.4f}... or {den:.2f} or {num/den:.4f}..."), ("A1", f"for {v:.6f}...", f"Accept {s} or better")),
          [f"Numerator = {a} × {fn} {ang}° = {num:.4f}", f"Denominator = {b}² − {c} = {den:.2f}", f"√({num:.4f} ÷ {den:.2f}) = {s}"], ["Calculator in radians", "Not square rooting the whole fraction", "Rounding to 3 decimal places instead of 3 s.f."], cw="Work out"))
    return out
U["Q07_U01"] = dict(type="maths calculation (calculator use)", method="Evaluate numerator and denominator, divide, square root, round to 3 s.f.", profile={"answer": "3 s.f. decimal less than 1"}, gen=q07, orig="0.319")

# ---------------- Q08 spot the mistake ----------------
def q08a():
    out = []
    data = [((5, 13), "BC² = AB² + AC²\n= 5² + 13²\n= 194\nBC = 13.9", "She has added the squares: AC is the hypotenuse, so BC² = AC² − AB² = 13² − 5²", "wrong side as hypotenuse"),
            ((7, 9), "AC² = AB² + BC²\n= 7² + 9²\n= 130\nAC = 130", "She has not square rooted: AC = √130 = 11.4...", "forgot to square root"),
            ((6, 11), "AC² = AB² + BC²\n= 6² + 11²\n= 12 + 22\n= 34\nAC = 5.83", "She has doubled instead of squaring: 6² = 36 and 11² = 121", "squared wrongly")]
    for (a, b), meth, ans, var in data:
        q = "ABC is a right-angled triangle with the right angle at B.\nAB = {} cm and {} = {} cm\n\nHere is Sarah's method to find the length of {}.\n\n{}\n\n(a) What mistake has Sarah made in her method?\n\n(1)".format(a, "AC" if var == "wrong side as hypotenuse" else "BC", b, "BC" if var == "wrong side as hypotenuse" else "AC", meth)
        out.append(sh(var, q, ans, ms(("C1", "for statement describing the mistake", f"Acceptable: {ans}")),
          ["Identify the hypotenuse (opposite the right angle)", "Check each line of the working"], ["Saying 'she has not used Pythagoras correctly' without saying what is wrong", "Only giving the correct answer"], cw="What mistake"))
    return out
def q08b():
    out = []
    for k, used, P_ in [(2, 3, [(1, 1), (3, 1), (1, 2)]), (3, 2, [(1, 1), (2, 1), (1, 3)]), (F(5, 2), F(3, 2), [(1, 1), (3, 1), (1, 3)])]:
        C = (0, 0); X = [(F(px) * used, F(py) * used) for px, py in P_]
        out.append(sh("new scale factor", f"Roy is going to enlarge triangle PQR with centre C and scale factor {dec(F(k))}\nHe draws triangle XYZ.\n\nP = {P_[0]}, Q = {P_[1]}, R = {P_[2]}, C = (0, 0)\nRoy's triangle: X = ({dec(X[0][0])}, {dec(X[0][1])}), Y = ({dec(X[1][0])}, {dec(X[1][1])}), Z = ({dec(X[2][0])}, {dec(X[2][1])})\n\n(b) Explain why Roy's diagram is not correct.\n\n(1)",
          f"He has used scale factor {dec(F(used))}, not {dec(F(k))}", ms(("C1", "for explanation", f"Acceptable: the scale factor used is {dec(F(used))}; the scale factor is not {dec(F(k))}; Not acceptable: the grid is not large enough; he has used the wrong centre")),
          [f"Compare a distance from C: P is {P_[0]}, X is ({dec(X[0][0])}, {dec(X[0][1])})", f"That is × {dec(F(used))}, not × {dec(F(k))}"], ["Saying the centre is wrong", "Only redrawing the triangle without explaining"],
          figures=[{"type": "coordinate_grid", "shapes": [{"label": "PQR", "vertices": P_}, {"label": "XYZ", "vertices": [[float(a), float(b)] for a, b in X]}], "points": {"C": [0, 0]}}], cw="Explain"))
    return out
U["Q08_U01"] = dict(type="maths reasoning (spot the error: Pythagoras)", method="Check which side is the hypotenuse and each step of the working.", profile={"answer": "statement"}, gen=q08a, orig="should subtract: AC is the hypotenuse")
U["Q08_U02"] = dict(type="maths reasoning (spot the error: enlargement)", method="Compare distances from the centre to find the scale factor used.", profile={"answer": "statement"}, gen=q08b, orig="scale factor used is 2.5, not 1.5")

# ---------------- Q09 machine days ----------------
def q09():
    out = []
    for m, d, first in [(8, 6, (4, 5, 7)), (10, 7, (5, 7, 8)), (4, 15, (2, 2, 4))]:
        tot_ = m * d; left = tot_ - sum(first); assert left % m == 0; days = 3 + left // m; assert days != 10
        out.append(sh("new machines and days", f"A company has to make a large number of boxes.\nThe company has {m} machines.\nAll the machines work at the same rate.\nWhen all the machines are working, they can make all the boxes in {d} days.\n\nThe table gives the number of machines working each day.\n| day 1 | day 2 | day 3 | all other days |\n| {first[0]} | {first[1]} | {first[2]} | {m} |\n\nWork out the total number of days taken to make all the boxes." + tot(9, 3), str(days),
          ms(("P1", f"for a process to start to solve the problem eg {m} × {d} (= {tot_}) machine days needed or {first[0]} + {first[1]} + {first[2]} (= {sum(first)}) machine days used in first 3 days"), ("P1", f"for \"{left}\" ÷ {m} (= {left//m}) more days needed"), ("A1", "cao")),
          [f"Total work = {m} × {d} = {tot_} machine-days", f"First 3 days: {sum(first)} machine-days", f"Left: {left} ÷ {m} = {left//m} more days", f"Total = 3 + {left//m} = {days} days"], [f"Giving {left//m} (forgetting the first 3 days)", "Treating it as direct proportion"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="maths reasoning (inverse proportion, machine-days)", method="Total work in machine-days, subtract the first days, divide by the full rate.", profile={"answer": "whole number of days"}, gen=q09, orig="10")

# ---------------- Q10 interest rate from tax ----------------
def q10():
    out = []
    for nm, P0, tax, paid in [("Gwen", 12000, 20, F("45.60")), ("Ivan", 5000, 40, F(34)), ("Hana", 15000, 20, F(78))]:
        intr = paid * 100 / tax; rate = intr / P0 * 100; assert (rate * 10).denominator == 1 and rate != F(18, 10)
        out.append(sh("new amount, tax rate and tax paid", f"{nm} invests £{P0} in an account for one year.\nAt the end of the year, interest is added to the account.\n{nm} pays tax on this interest at a rate of {tax}%\n{nm} pays £{paid:.2f} tax.\n\nWork out the percentage interest rate for the account.\n\n____%".replace(f"{paid:.2f}", f"{float(paid):.2f}") + tot(10, 3), dec(rate),
          ms(("P1", f"process to find the amount of interest before tax eg {float(paid):.2f} ÷ {tax} × 100 (= {dec(intr)})", f"or for equation eg {dec(F(tax,100))} × {P0} × x = {float(paid):.2f}"), ("P1", f"process to find the interest rate eg \"{dec(intr)}\" ÷ {P0} × 100"), ("A1", "cao")),
          [f"Interest = {float(paid):.2f} ÷ {dec(F(tax,100))} = £{dec(intr)}", f"Rate = {dec(intr)} ÷ {P0} × 100 = {dec(rate)}%"], [f"Using the tax ({float(paid):.2f}) as the interest", "Dividing by the tax rate the wrong way"], cw="Work out"))
    return out
U["Q10_U01"] = dict(type="maths calculation (reverse percentages)", method="Tax ÷ tax rate gives the interest; interest ÷ amount gives the rate.", profile={"answer": "percentage to 1 d.p."}, gen=q10, orig="1.8")

# ---------------- Q11 standard form speed ----------------
Q11 = [("Earth and Jupiter", F(63, 10), 8, "Jupiter"), ("Earth and Venus", F(42, 10), 7, "Venus"), ("Earth and Mars", F(78, 10), 7, "Mars")]
def q11_stem(i):
    pl, a, e, tgt = Q11[i]
    return pl, a, e, tgt, f"In June 2020, the distance between {pl} was {dec(a)} × 10^{e} km.\nIn June 2020, a signal was sent from Earth to {tgt}.\n\nAssuming that the signal sent from Earth to {tgt} travelled at a speed of 3 × 10^5 km per second,\n"
def q11a():
    out = []
    for i in range(3):
        pl, a, e, tgt, s = q11_stem(i); t = a * 10 ** e / (3 * 10 ** 5); assert t.denominator == 1 and t != 130
        out.append(sh("new distance", s + f"(a) how long did the signal take to get to {tgt}?\n\n____ seconds\n\n(2)", str(int(t)),
          ms(("P1", f"for process to divide eg ({dec(a)} × 10^{e}) ÷ (3 × 10^5)", "Condone missing brackets"), ("A1", "cao", f"Accept {dec(t / 10 ** (len(str(int(t))) - 1))} × 10^{len(str(int(t))) - 1}")),
          ["time = distance ÷ speed", f"({dec(a)} × 10^{e}) ÷ (3 × 10^5) = {int(t)} seconds"], ["Multiplying instead of dividing", "Errors with the powers of 10"], cw="How long"))
    return out
def q11b():
    out = []
    for i in range(3):
        pl, a, e, tgt, s = q11_stem(i)
        out.append(sh("new distance; the actual speed was greater this time", s + f"The speed of the signal sent from Earth to {tgt} in June 2020 was actually more than 3 × 10^5 km per second.\n\n(b) How will this affect your answer to part (a)?\n\n(1)", f"The time will be less than {int(a * 10 ** e / (3 * 10 ** 5))} seconds (the signal arrives sooner)",
          ms(("C1", "Explanation referring to the time", "Acceptable: the time will be less; it will take less time; the answer will be smaller. Not acceptable: the answer will be wrong; the answer will be different")),
          ["A greater speed over the same distance means less time"], ["Saying the time will be more", "Saying only that the answer will be different"], cw="How will"))
    return out
U["Q11_U01"] = dict(type="maths calculation (standard form, speed)", method="time = distance ÷ speed with standard form.", profile={"answer": "whole number of seconds"}, gen=q11a, orig="130")
U["Q11_U02"] = dict(type="maths reasoning (effect of an assumption)", method="Faster speed over the same distance gives a shorter time.", profile={"answer": "statement (flipped)"}, gen=q11b, orig="the time will be more")

# ---------------- Q12 fractional index error ----------------
def q12():
    out = []
    for nm, b, k in [("Lily", 27, 3), ("Omar", 16, 4), ("Jess", 100, 2)]:
        root = round(b ** (1 / k)); assert root ** k == b
        wrong = F(b, k); wd = str(wrong) if wrong.denominator == 1 else dec(wrong)
        out.append(sh("new number and index", f"{nm} has to work out the exact value of {b}^(1/{k})\n\n{nm} says,\n\"1/{k} of {b} is {wd} so {b}^(1/{k}) = {wd}\"\n\nExplain what is wrong with what {nm} says." + tot(12, 1), f"{b}^(1/{k}) means the {['', '', 'square', 'cube', 'fourth'][k]} root of {b}, not {b} ÷ {k}; it equals {root}",
          ms(("C1", f"for explanation eg needs to find the {['', '', 'square', 'cube', 'fourth'][k]} root, or gives the correct answer of {root}", f"Acceptable: it should be {root}; it is asking what number to the power {k} gives {b}. Not acceptable: 'the expression is {b} to the power of 1/{k}'")),
          [f"A power of 1/{k} means the {['', '', 'square', 'cube', 'fourth'][k]} root", f"{root}^{k} = {b}, so {b}^(1/{k}) = {root}"], [f"Dividing by {k}", "Multiplying by 1/k"], cw="Explain"))
    return out
U["Q12_U01"] = dict(type="maths reasoning (fractional indices)", method="A power of 1/n is the nth root.", profile={"answer": "statement with the root"}, gen=q12, orig="64^(1/4) is the fourth root, 2.83")

# ---------------- Q13 density of a mixture ----------------
def q13():
    out = []
    for (l1, d1, v1), (l2, d2, v2), prod in [(("glycerol", "1.26", 35), ("water", "1.00", 90), "cleaning fluid"), (("olive oil", "0.92", 40), ("vinegar", "1.01", 25), "salad dressing"), (("syrup", "1.32", 50), ("juice", "1.04", 70), "cordial")]:
        mass = F(d1) * v1 + F(d2) * v2; vol = v1 + v2; dens = mass / vol; s = f"{float(dens):.2f}"; assert s[-1] != "0" and s != "1.01" and dens * 100 % 1 != 0
        out.append(sh("new liquids and volumes", f"The density of {l1} is {d1} g/cm³\nThe density of {l2} is {d2} g/cm³\n\n{v1} litres of {l1} are mixed with {v2} litres of {l2} to make {vol} litres of {prod}.\n\nWork out the density of the {prod}.\nGive your answer correct to 2 decimal places.\n\n____ g/cm³" + tot(13, 4), s,
          ms(("P1", f"for {d1} × {v1} (= {dec(F(d1)*v1)}) or {d2} × {v2} (= {dec(F(d2)*v2)})", "Note that the volumes may be converted to ml"), ("P1", f"for {d1} × {v1} and {d2} × {v2} or \"{dec(F(d1)*v1)}\" + \"{dec(F(d2)*v2)}\" (= {dec(mass)})"),
             ("P1", f"for a complete process to find the density eg ({dec(mass)}) ÷ {vol}"), ("A1", f"for answer in the range {float(dens)-0.01:.2f} to {s}", f"the correct value is {float(dens):.5f}...")),
          [f"Mass of {l1} ∝ {d1} × {v1} = {dec(F(d1)*v1)}", f"Mass of {l2} ∝ {d2} × {v2} = {dec(F(d2)*v2)}", f"Density = {dec(mass)} ÷ {vol} = {s} g/cm³"], ["Averaging the two densities", "Adding the densities", "Dividing the volume by the mass"], cw="Work out"))
    return out
U["Q13_U01"] = dict(type="maths calculation (density of a mixture)", method="Total mass (density × volume for each) divided by total volume.", profile={"answer": "2 d.p."}, gen=q13, orig="1.01")

# ---------------- Q14 rectangle and triangles ----------------
def q14():
    out = []
    for side, (p, q) in [(20, (1, 4)), (24, (3, 8)), (30, (1, 2))]:
        AB = F(side) * F(1, 2) * 2 * F(1, 2)  # 2 × ½ × side × AE × sin30 = AB × AE → AB = side/2
        AE = AB * q / p; assert AE.denominator == 1 and AE != 36
        out.append(sh("new side and ratio", f"The diagram shows a rectangle, ABDE, and two congruent triangles, AFE and BCD.\nAF = BC = {side} cm, angle FAE = angle CBD = 30°\n\narea of rectangle ABDE = area of triangle AFE + area of triangle BCD\nAB : AE = {p} : {q}\n\nWork out the length of AE.\n\n____ cm" + tot(14, 4), str(AE),
          ms(("P1", f"for process to find an expression for the area of triangle eg ½ × {side} × AE × sin 30 (= {co(F(side,4))}AE)"), ("P1", f"(dep P1) for process to link the area of rectangle with the area of the triangles eg 2 × ½ × {side} × AE × sin 30 (= {co(F(side,2))}AE) or for AB = {fs(AB)}"),
             ("P1", f"(indep) for use of given ratio eg AE = {co(F(q,p))}AB oe"), ("A1", "cao")),
          [f"Each triangle = ½ × {side} × AE × sin 30° = {co(F(side,4))}AE", f"Rectangle = AB × AE = 2 × {co(F(side,4))}AE, so AB = {fs(AB)}", f"AE = {fs(F(q,p))} × {fs(AB)} = {AE} cm"], ["Using ½ × base × height with 24 as the height", "Using the ratio the wrong way round"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "rectangle ABDE with triangle AFE on side AE and triangle BCD on side BD", "length_labels": {"AF": f"{side} cm", "BC": f"{side} cm"}, "angle_labels": {"FAE": "30°", "CBD": "30°"}}], cw="Work out"))
    return out
U["Q14_U01"] = dict(type="geometry problem solving (area with ½ab sin C)", method="Area of each triangle by ½ab sin C, equate to the rectangle, then use the ratio.", profile={"answer": "whole number"}, gen=q14, orig="36")

# ---------------- Q15 graph transformations ----------------
def q15():
    out = []
    for desc, (px, py), fn in [("y = f(−x) + 4", (5, -3), lambda a, b: (-a, b + 4)), ("y = −f(x) + 2", (4, 6), lambda a, b: (a, -b + 2)), ("y = f(−x) − 2", (-3, 5), lambda a, b: (-a, b - 2))]:
        qx, qy = fn(px, py); assert (qx, qy) != (-7, -1)
        out.append(sh("new transformation and point", f"The graph of the curve C with equation y = f(x) is transformed to give the graph of the curve S with equation {desc}\n\nThe point on C with coordinates ({px}, {py}) is mapped to the point Q on S.\n\nFind the coordinates of Q.\n\n( ____ , ____ )" + tot(15, 2), f"({qx}, {qy})",
          ms(("M1", "for a method which shows understanding of the type of transformation, or for x coordinate as " + str(qx) + " or y coordinate as " + str(qy), "\"Reflection\" or \"Translation\" alone is insufficient"), ("A1", f"for ({qx}, {qy})")),
          ["f(−x) reflects in the y-axis: x → −x" if "f(−x)" in desc else "−f(x) reflects in the x-axis: y → −y", "The constant added outside moves the graph up or down"], ["Applying the translation before the reflection for −f(x)", "Reflecting in the wrong axis"], cw="Find"))
    return out
U["Q15_U01"] = dict(type="algebra (graph transformations)", method="Apply the reflection and translation to the coordinates.", profile={"answer": "integer coordinates"}, gen=q15, orig="(−7, −1)")

# ---------------- Q16 quadratic nth term ----------------
def q16():
    out = []
    n = sp.symbols('n')
    for e in [3*n**2 - 5, n**2 + 2*n - 4, 2*n**2 - n - 4]:
        terms = [int(e.subs(n, k)) for k in range(1, 7)]; d2 = terms[2] - 2 * terms[1] + terms[0]
        es = str(e).replace('**2', '²').replace('*', '')
        out.append(sh("new sequence", f"Here are the first six terms of a quadratic sequence.\n\n{'   '.join(map(str, terms))}\n\nFind an expression, in terms of n, for the nth term of this sequence." + tot(16, 3), es,
          ms(("M1", "begins to work with 2nd differences", f"First differences {', '.join(str(terms[k+1]-terms[k]) for k in range(5))}; second differences {d2}"), ("M1", f"identifies {d2//2}n² as part of the expression"), ("A1", "oe")),
          [f"Second difference = {d2}, so the n² coefficient is {d2//2}", f"Subtract {d2//2}n² from each term and find the linear part", f"nth term = {es}"], ["Using the second difference as the n² coefficient", "Errors finding the linear part"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="algebra (quadratic sequences)", method="Halve the second difference for the n² coefficient, then find the remaining linear part.", profile={"answer": "quadratic in n with a negative constant"}, gen=q16, orig="2n² − 3")

# ---------------- Q17 match graphs ----------------
Q17 = [({"A": "exponential growth curve crossing the y-axis above O", "B": "straight line through the origin", "C": "wave (sine-type curve) through the origin", "D": "two-branch curve in the first and third quadrants (y = k/x)"},
        ["f(x) is inversely proportional to x", "f(x) is a trigonometrical function", "f(x) is an exponential function", "f(x) is directly proportional to x"]),
       ({"A": "parabola, U-shaped", "B": "two-branch curve in the first and third quadrants (y = k/x)", "C": "cubic curve with a turning point on each side of the y-axis", "D": "straight line through the origin"},
        ["f(x) is a quadratic function", "f(x) is inversely proportional to x", "f(x) is directly proportional to x", "f(x) is a cubic function"]),
       ({"A": "wave (cosine-type curve) crossing the y-axis at its maximum", "B": "exponential growth curve crossing the y-axis above O", "C": "parabola, U-shaped", "D": "two-branch curve in the first and third quadrants (y = k/x)"},
        ["f(x) is an exponential function", "f(x) is inversely proportional to x", "f(x) is a trigonometrical function", "f(x) is a quadratic function"])]
KEY = {"inversely": "k/x", "trigonometrical": "wave", "exponential": "exponential", "directly": "straight line", "quadratic": "parabola", "cubic": "cubic"}
def q17():
    out = []
    for graphs, descs in Q17:
        ans = []
        for d in descs:
            k = next(v for kk, v in KEY.items() if kk in d); ans.append(next(L for L, g in graphs.items() if k in g))
        a = ", ".join(ans); assert len(set(ans)) == 4 and a != "B, A, D, C"
        out.append(sh("new graphs and order", "Here are four graphs, A, B, C and D.\nThe graphs represent four different types of function f.\n\nMatch each description of the function in the table to the letter of its graph.\n\n" + "\n".join(f"| {d} | ____ |" for d in descs) + tot(17, 2), a,
          ms(("B2", "for all correct"), ("B1", "for two or three correct")), ["Recognise each graph shape", "Match each description to its shape"], ["Confusing the reciprocal and exponential shapes", "Confusing direct proportion with any straight line"],
          figures=[{"type": "graph_sketches", "graphs": graphs}], cw="Match"))
    return out
U["Q17_U01"] = dict(type="algebra (recognising graphs)", method="Recognise the shapes of standard function graphs.", profile={"answer": "four letters"}, gen=q17, orig="B, A, D, C")

# ---------------- Q18 expand three brackets; quadratic inequality ----------------
def q18a():
    out = []
    for f1, f2, f3 in [((3, 2), (1, 4), (2, 5)), ((1, 5), (2, 3), (4, 1)), ((5, 2), (1, 1), (2, 3))]:
        e = sp.expand((f1[0]*x + f1[1]) * (f2[0]*x + f2[1]) * (f3[0]*x + f3[1])); co = sp.Poly(e, x).all_coeffs()
        b = lambda f: f"({'' if f[0] == 1 else f[0]}x + {f[1]})"; es = f"{co[0]}x³ + {co[1]}x² + {co[2]}x + {co[3]}"
        assert es != "6x³ + 35x² + 58x + 21"
        first = sp.expand((f1[0]*x + f1[1]) * (f2[0]*x + f2[1]))
        out.append(sh("new brackets", f"(a) Show that {b(f1)}{b(f2)}{b(f3)} can be written in the form ax³ + bx² + cx + d where a, b, c and d are integers.\n\n(3)", es,
          ms(("M1", f"for a method to find the product of two linear expressions, 3 correct terms out of 4, eg {str(first).replace('**2','²').replace('*','')}"), ("M1", "for a complete method to obtain all terms, at least half of which are correct (ft their first product)"), ("A1", "cao", f"Accept a = {co[0]}, b = {co[1]}, c = {co[2]}, d = {co[3]}")),
          [f"{b(f1)}{b(f2)} = {str(first).replace('**2','²').replace('*','')}", f"Multiply each term by {b(f3)}", f"Collect like terms: {es}"], ["Missing terms when multiplying the third bracket", "Errors collecting like terms"], cw="Show that"))
    return out
def q18b():
    out = []
    for k, num, den in [(2, 4, 7), (1, 2, 3), (3, 1, 4)]:
        lo, hi = k - F(num, den), k + F(num, den); assert lo > 0 and (lo, hi) != (F(2, 5), F(8, 5))
        out.append(sh("new numbers", f"(b) Solve ({k} − x)² < {num*num}/{den*den}\n\n(3)", f"{fs(lo)} < x < {fs(hi)}",
          ms(("M1", f"for first step of finding the square root of both sides eg {k} − x < {num}/{den} and {k} − x > −{num}/{den}", f"OR for writing in the form ax² + bx + c (< 0)"), ("M1", f"for showing critical values {fs(lo)} and {fs(hi)} oe"), ("A1", f"for {fs(lo)} < x < {fs(hi)} oe", "Could be written as two separate inequalities")),
          [f"Square root: −{num}/{den} < {k} − x < {num}/{den}", f"Critical values x = {fs(lo)} and x = {fs(hi)}", f"{fs(lo)} < x < {fs(hi)}"], [f"Only taking the positive root (x > {fs(lo)})", "Reversing the inequality wrongly", "Writing x < both values"], cw="Solve"))
    return out
U["Q18_U01"] = dict(type="algebra (expanding three brackets)", method="Expand two brackets, then multiply by the third and collect terms.", profile={"answer": "cubic with positive integer coefficients"}, gen=q18a, orig="6x³ + 35x² + 58x + 21")
U["Q18_U02"] = dict(type="algebra (quadratic inequalities)", method="Square root both sides with ±, find the critical values, take the region between.", profile={"answer": "fraction < x < fraction"}, gen=q18b, orig="2/5 < x < 8/5")

# ---------------- Q19 bounds ----------------
Q19 = [(F("31.4"), 3, F("5.6"), 2, 1), (F("18.7"), 3, F("2.9"), 2, 1), (F("42.6"), 3, F("8.1"), 2, 2)]
def sig(v, n): return float(f"{float(v):.{n}g}")
def q19_b(i):
    u, us, a, as_, agree = Q19[i]
    hu, ha = F(1, 20), F(1, 20)
    ub = (u + hu) ** 2 / (2 * (a - ha)); lb = (u - hu) ** 2 / (2 * (a + ha))
    return u, a, ub, lb, agree
def q19a():
    out = []
    for i in range(3):
        u, a, ub, lb, ag = q19_b(i); s = f"{float(ub):.6g}"; assert s != "81.0662"
        out.append(sh("new measurements", f"D = u²/(2a)\n\nu = {dec(u)} correct to 3 significant figures\na = {dec(a)} correct to 2 significant figures\n\n(a) Calculate the upper bound for the value of D.\nGive your answer correct to 6 significant figures.\nYou must show all your working.\n\n(3)", s,
          ms(("M1", f"for one of {dec(u - F(1,20))} or {dec(u + F(1,20))} or {dec(a - F(1,20))} or {dec(a + F(1,20))}"), ("M1", f"for a correct process to find the upper bound for D: [UB of u]² ÷ [2 × LB of a], eg {dec(u + F(1,20))}² ÷ (2 × {dec(a - F(1,20))})"), ("A1", f"for answer given as {s} from correct working")),
          [f"UB of u = {dec(u + F(1,20))}, LB of a = {dec(a - F(1,20))}", "Largest D: biggest numerator, smallest denominator", f"D = {dec(u + F(1,20))}² ÷ (2 × {dec(a - F(1,20))}) = {s}"], ["Using the upper bound of a", "Using bounds ±0.5 or ±0.005 instead of ±0.05"], cw="Calculate"))
    return out
def q19b():
    out = []
    for i in range(3):
        u, a, ub, lb, ag = q19_b(i); v = sig(ub, ag); assert v == sig(lb, ag) and sig(ub, ag + 1) != sig(lb, ag + 1)
        vs = str(int(v)) if v == int(v) else str(v); assert vs != "80"
        out.append(sh("new measurements", f"D = u²/(2a)\n\nu = {dec(u)} correct to 3 significant figures\na = {dec(a)} correct to 2 significant figures\n\nThe upper bound for the value of D is {float(ub):.6g} and the lower bound for the value of D is {float(lb):.6g}, both correct to 6 significant figures.\n\n(b) By considering bounds, write down the value of D to a suitable degree of accuracy.\nYou must give a reason for your answer.\n\n(2)",
          f"{vs}; both bounds round to {vs} ({ag} s.f.)", ms(("B1", f"for {vs}"), ("C1", "for explanation relating to the bounds", f"Acceptable: bounds agree when rounded to {vs}; both bounds round to {ag} s.f. as {vs}")),
          [f"Round both bounds to 1 s.f., 2 s.f., ... until they stop agreeing", f"Both give {vs} at {ag} s.f.; at {ag+1} s.f. they differ"], ["Giving the bounds to more figures than they agree", "Averaging the bounds"], cw="Write down"))
    return out
U["Q19_U01"] = dict(type="maths calculation (upper and lower bounds)", method="Use the upper bound of the numerator and lower bound of the denominator.", profile={"answer": "6 s.f."}, gen=q19a, orig="81.0662")
U["Q19_U02"] = dict(type="maths reasoning (suitable degree of accuracy)", method="Round both bounds until they agree.", profile={"answer": "value both bounds round to"}, gen=q19b, orig="80")

# ---------------- Q20 linear + quadratic simultaneous ----------------
def q20():
    out = []
    for k, a, b, c, d in [(4, 3, 4, 21, 11), (1, 2, 1, 16, 7), (2, 3, 2, 14, 10)]:
        sols = sp.solve([x**2 - k*y**2 - c, a*x + b*y - d], [x, y]); assert len(sols) == 2
        ans = " or ".join(f"x = {fs(F(str(p[0])))}, y = {fs(F(str(p[1])))}" for p in sorted(sols, key=lambda p: float(p[0])))
        ky = "" if k == 1 else str(k)
        out.append(sh("new equations", f"Solve algebraically the simultaneous equations\n\nx² − {ky}y² = {c}\n{a}x + {'' if b == 1 else b}y = {d}" + tot(20, 5), ans.replace('-', '−'),
          ms(("M1", f"for substitution of a rearrangement eg x = ({d} − {'' if b == 1 else b}y)/{a} into x² − {ky}y² = {c}" if a != 1 else "for substitution of a rearrangement"), ("M1", "for correct expansion and substitution"),
             ("A1", "for forming a 3-term quadratic ready for solving"), ("M1", "ft a 3 term quadratic, factorising, formula or completing the square"), ("A1", f"correctly pairs x and y values: {ans}")),
          [f"Rearrange the linear equation for x or y", "Substitute into the quadratic and expand", "Solve the 3-term quadratic", "Substitute back and pair the values"], ["Squaring the bracket wrongly", "Not pairing the x and y values", "Only finding one solution"], cw="Solve"))
    return out
U["Q20_U01"] = dict(type="algebra (simultaneous equations, one quadratic)", method="Substitute the linear equation into the quadratic, solve, then pair the values.", profile={"answer": "one integer pair and one fractional pair, with negative y values"}, gen=q20, orig="x = 17/5, y = −4/5 or x = 5, y = −2")

# ---------------- Q21 histogram to pie chart ----------------
Q21 = [("potatoes", [(0, 40, 3), (40, 60, 6), (60, 80, 9), (80, 100, 6), (100, 160, 1)], 40, 100, "Weight (grams)"),
       ("carrots", [(0, 20, 2), (20, 50, 4), (50, 70, 8), (70, 80, 10), (80, 120, F(3, 2))], 50, 80, "Length (mm)"),
       ("apples", [(0, 30, 1), (30, 45, 4), (45, 60, 6), (60, 90, 3), (90, 150, F(1, 2))], 30, 90, "Weight (grams)")]
def q21():
    out = []
    for crop, bars, lo, hi, xl in Q21:
        fr = [(a, b, F(fd) * (b - a)) for a, b, fd in bars]; n = sum(f for *_, f in fr)
        mid = sum(f for a, b, f in fr if a >= lo and b <= hi); xv = mid / n * 360; assert xv.denominator == 1 and xv != 210 and all(f.denominator == 1 for *_, f in fr)
        out.append(sh("new histogram and limits", f"The histogram gives information about the distribution of the {xl.split(' (')[0].lower()}s of some {crop} grown by a farmer.\n\n{crop.capitalize()} less than {lo} {xl.split('(')[1][:-1]} are used for pickling.\n{crop.capitalize()} greater than {hi} {xl.split('(')[1][:-1]} are sold at the market.\nThe rest of the {crop} are sent to a food processing factory.\n\nA pie chart is drawn to show what the farmer does with the {crop}.\nThe angle of the sector for the {crop} sent to the food processing factory is x°.\n\nWork out the value of x.\n\nx = ____" + tot(21, 4), str(int(xv)),
          ms(("M1", f"for method to find total frequency, eg " + " + ".join(f"{b-a} × {dec(F(fd))}" for a, b, fd in bars) + f" (= {n})", "or for the total area of the bars"), ("M1", f"for finding the number sent to the factory (= {mid}) or the number used for pickling or sold at market (= {n - mid})"),
             ("M1", f"(dep M2) for \"{mid}\"/\"{n}\" × 360 oe"), ("A1", "cao")),
          [f"Frequency = class width × frequency density for each bar: " + ", ".join(str(f) for *_, f in fr), f"Total = {n}; factory ({lo} to {hi}) = {mid}", f"x = {mid}/{n} × 360 = {int(xv)}"], ["Using frequency density as frequency", "Using bar heights without class widths", "Dividing by 100 instead of the total"],
          figures=[{"type": "histogram", "x_label": xl, "y_label": "Frequency density", "bars": [[a, b, float(fd)] for a, b, fd in bars]}], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="statistics (histograms)", method="Frequency = width × frequency density; find the fraction and convert to a pie angle.", profile={"answer": "whole-number angle"}, gen=q21, orig="210")

# ---------------- Q22 circle and tangent ----------------
def q22():
    out = []
    for bx, (k1, k2) in [(20, (2, 1)), (18, (4, 1)), (12, (3, 2))]:
        OA = bx * F(1, 2); p = math.sqrt(float(OA) ** 2 / (k1 * k1 + k2 * k2)); s = f"{p:.1f}"; assert s[-1] != "0" and s != "2.5"
        P_ = f"({'' if k1 == 1 else k1}p, {'' if k2 == 1 else k2}p)"
        out.append(sh("new point B and point P", f"The diagram shows a circle, centre O.\nAB is the tangent to the circle at the point A.\nAngle OBA = 30°\nPoint B has coordinates ({bx}, 0)\nPoint P has coordinates {P_} and lies on the circle.\n\nFind the value of p.\nGive your answer correct to 1 decimal place.\nYou must show all your working.\n\np = ____" + tot(22, 4), s,
          ms(("P1", f"use of sin 30 = OA/{bx} to find OA (= {fs(OA)}) or angle OAB = 90°"), ("P1", "recognition that equation of circle is x² + y² = r²"), ("P1", f"correct substitution of p in x² + y² = r², eg ({k1}p)² + ({k2}p)² = {fs(OA)}²"), ("A1", f"for answer in the range {s} to {p:.2f}", "Award 0 marks for the answer without supportive working")),
          [f"Angle OAB = 90° (tangent ⟂ radius)", f"OA = {bx} sin 30° = {fs(OA)}", f"({k1}p)² + ({k2}p)² = {fs(OA)}² → {k1*k1+k2*k2}p² = {fs(OA*OA)}", f"p = {p:.3f}... = {s}"], ["Using cos 30 instead of sin 30", f"Writing ({k1}p)² as {k1}p²", "Using OB as the radius"],
          figures=[{"type": "coordinate_diagram", "caption": "Diagram NOT accurately drawn", "description": "circle centre O at the origin; B on the positive x-axis; AB a tangent at A; P on the circle in the first quadrant", "points": {"B": [bx, 0]}, "angle_labels": {"OBA": "30°"}}], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (circles and tangents)", method="Radius from right-angled triangle trig, then substitute P into x² + y² = r².", profile={"answer": "1 d.p."}, gen=q22, orig="2.5")

# ---------------- Q23 bearings ----------------
def brg(dx, dy): return (math.degrees(math.atan2(dx, dy)) + 360) % 360
def q23():
    out = []
    for names, d1, b1, d2, b2 in [(("Ashby", "Brook", "Carton"), 7, 52, 11, 160), (("Dunmere", "Elston", "Fallow"), 12, 24, 8, 135), (("Glenby", "Holt", "Ivybridge"), 10, 65, 6, 170)]:
        Bx, By = d1 * math.sin(math.radians(b1)), d1 * math.cos(math.radians(b1)); Cx, Cy = Bx + d2 * math.sin(math.radians(b2)), By + d2 * math.cos(math.radians(b2))
        bear = brg(Cx, Cy); s = f"{bear:05.1f}"; ABC = 180 - b2 + b1; AC = math.sqrt(d1*d1 + d2*d2 - 2*d1*d2*math.cos(math.radians(ABC)))
        assert abs(AC - math.hypot(Cx, Cy)) < 1e-9 and s != "098.6"
        A, B, C = names
        out.append(sh("new towns, distances and bearings", f"The diagram shows the positions of three towns, {A} (A), {B} (B) and {C} (C).\n\n{B} is {d1} km from {A} on a bearing of {b1:03d}°\n{C} is {d2} km from {B} on a bearing of {b2:03d}°\n\nFind the bearing of {C} from {A}.\nGive your answer correct to 1 decimal place.\nYou must show all your working.\n\n____°" + tot(23, 5), s,
          ms(("P1", f"for using bearings to determine ABC as {ABC}°"), ("P1", f"for using the cosine rule to find AC eg AC² = {d2}² + {d1}² − 2 × {d2} × {d1} × cos {ABC} or AC = {AC:.4f}..."),
             ("P1", "(dep P1) for using the sine rule or cosine rule to find angle BAC"), ("P1", f"for rearranging to find angle BAC = {bear - b1:.2f}..."), ("A1", f"for angle in the range {bear-0.1:.1f} to {s}", "If the correct answer is given without supportive evidence award 0 marks")),
          [f"Angle ABC = 180 − {b2} + {b1} = {ABC}° (co-interior angles with the north lines)", f"AC = {AC:.4f} km (cosine rule)", f"Angle BAC = {bear - b1:.2f}° (sine rule)", f"Bearing = {b1} + {bear - b1:.2f} = {s}°"],
          ["Getting angle ABC wrong from the north lines", "Giving angle BAC as the bearing", "Calculator in radians"],
          figures=[{"type": "bearings_diagram", "caption": "Diagram NOT accurately drawn", "points": {"A": [0, 0], "B": [round(Bx, 3), round(By, 3)], "C": [round(Cx, 3), round(Cy, 3)]}, "length_labels": {"AB": f"{d1} km", "BC": f"{d2} km"}}], cw="Find"))
    return out
U["Q23_U01"] = dict(type="geometry with a diagram (bearings, sine and cosine rules)", method="Find angle ABC from the bearings, AC by the cosine rule, angle BAC by the sine rule, then add the first bearing.", profile={"answer": "3-figure bearing to 1 d.p."}, gen=q23, orig="098.6")
