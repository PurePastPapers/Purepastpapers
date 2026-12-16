"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2022 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2022_JUNE_2H"
U = {}
x, y = sp.symbols('x y')
SKIP = {"Q04_U02": "1-mark explanation: 1 m² = 10 000 cm² (scale factor squared); the answer is the same fact whatever the numbers.",
        "Q10_U01": "1-mark explanation: the quartiles hold the middle half of the data, not three quarters; the answer is the same fact.",
        "Q17_U02": "1-mark interpretation: a wider base with the same volume makes the solid shorter; same fact whatever the numbers."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v):
    v = F(v)
    return "" if v == 1 else (str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})")
def es(e):
    s = str(sp.expand(e)).replace('**4', '⁴').replace('**3', '³').replace('**2', '²').replace('*', '')
    return s.replace(' - ', ' − ').replace('-', '−')
def neg(v): return str(v).replace('-', '−')
def pt(p): return f"({neg(dec(p[0]))}, {neg(dec(p[1]))})"
def g3(v): return f"{v:#.3g}".rstrip('.') if v < 1000 else str(int(float(f"{v:.3g}")))
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
def sup(k): return ''.join('⁻' if c == '-' else SUP[int(c)] for c in str(k))

# Q01 algebra basics
def q01a():
    out = []
    for v, a, b in [("y", 4, 3), ("p", 2, 7), ("m", 6, 3)]:
        out.append(sh("new letter and powers", f"(a) Simplify ({v}{sup(a)}){sup(b)}\n\n(1)", f"{v}{sup(a*b)}", ms(("B1", "cao")), [f"Power of a power: multiply {a} × {b} = {a*b}"], [f"Adding the powers ({v}{sup(a+b)})"], cw="Simplify"))
    return out
def q01b():
    out = []
    for a, (p, q), b, (r, s) in [(3, (1, 5), 2, (6, -4)), (5, (2, -1), 3, (4, -1)), (6, (1, 2), 4, (3, -3))]:
        e = a * (p * x + q) + b * (r + s * x)
        txt = f"{a}({co(p)}x {'+' if q > 0 else '−'} {abs(q)}) + {b}({r} {'+' if s > 0 else '−'} {co(abs(s))}x)"
        out.append(sh("new expression", f"(b) Expand and simplify {txt}\n\n(2)", es(e),
          ms(("M1", f"for expanding one bracket, eg {es(a*(p*x+q))} or {es(b*(r+s*x))}"), ("A1", "oe")), [f"{es(a*(p*x+q))} + {es(b*(r+s*x))}".replace("+ −", "− "), f"Collect: {es(e)}"], ["Multiplying only the first term", "Sign errors"], cw="Expand and simplify"))
    return out
def q01c():
    out = []
    for e in [12 * x**3 + 4 * x**2 * y, 10 * x**2 * y + 15 * x * y**2, 18 * x**4 + 6 * x**3 * y]:
        f = sp.factor(e); txt = str(f).replace('**4', '⁴').replace('**3', '³').replace('**2', '²').replace('*', '')
        out.append(sh("new expression", f"(c) Factorise fully {es(e)}\n\n(2)", txt,
          ms(("M1", "for a correct partial factorisation, eg taking out a number or one letter"), ("A1", "cao")), ["Highest common factor of the numbers and of each letter", txt], ["Not factorising fully", "Errors with the powers left in the bracket"], cw="Factorise fully"))
    return out
U["Q01_U01"] = dict(type="maths calculation (index laws)", method="Multiply the powers.", profile={"answer": "power"}, gen=q01a, orig="x¹⁵")
U["Q01_U02"] = dict(type="algebra (expanding brackets)", method="Expand and collect.", profile={"answer": "linear expression"}, gen=q01b, orig="40 − 10x")
U["Q01_U03"] = dict(type="algebra (factorising)", method="Take out the HCF.", profile={"answer": "factorised"}, gen=q01c, orig="3x²(5x + y)")

# Q02 translation
def q02():
    out = []
    for Sv, (a, b) in [([(-3, 2), (-1, 2), (-1, 4)], (4, -3)), ([(1, 3), (3, 3), (3, 4), (1, 4)], (-2, -5)), ([(-4, -1), (-3, -3), (-5, -3)], (6, 1))]:
        T = [(px + a, py + b) for px, py in Sv]
        out.append(sh("new shapes", f"Shape S has vertices {', '.join(pt(p) for p in Sv)}.\nShape T has vertices {', '.join(pt(p) for p in T)}.\n\nDescribe fully the single transformation that maps shape S onto shape T." + tot(2, 2), f"Translation by the vector ({neg(a)} over {neg(b)})",
          ms(("B1", "for translation"), ("B1", f"for the vector ({neg(a)} over {neg(b)})", "Not as a coordinate")), [f"Same shape and way up: a translation", f"Each point moves {neg(a)} across and {neg(b)} up"], ["Writing the vector as coordinates", "Giving the vector from T to S"],
          figures=[{"type": "coordinate_grid", "shapes": [{"label": "S", "vertices": Sv}, {"label": "T", "vertices": T}]}], cw="Describe fully"))
    return out
U["Q02_U01"] = dict(type="geometry (translations)", method="Name it and give the column vector.", profile={"answer": "translation vector"}, gen=q02, orig="translation (−5 over 6)")

# Q03 error interval
def q03():
    out = []
    for L, thing in [(65, "a swimming pool"), (120, "a running track straight"), (8, "a classroom")]:
        out.append(sh("new length", f"The length of {thing} is {L} metres, correct to the nearest metre.\n\nComplete the error interval for the length.\n\n____ m ≤ length < ____ m" + tot(3, 2), f"{L-0.5:g} ≤ length < {L+0.5:g}",
          ms(("B1", f"for {L-0.5:g} in the correct position"), ("B1", f"for {L+0.5:g} in the correct position")), [f"{L} ± 0.5"], [f"{L} ± 1", "≤ at the upper end"], cw="Complete"))
    return out
U["Q03_U01"] = dict(type="maths calculation (error intervals)", method="± half a unit.", profile={"answer": "bounds"}, gen=q03, orig="89.5 ≤ length < 90.5")

# Q04 area per person
def q04():
    out = []
    for A, na, (l, w), nb in [(60000, 350, (500, 1500), 4000), (90000, 480, (800, 1800), 6900), (72000, 400, (600, 2400), 7000)]:
        pa, pb = A / na, l * w / nb; d = pb - pa; assert d > 0 and abs(d - round(d)) != 0.5 and round(d) != 19
        out.append(sh("new festivals", f"Festival A will be in a rectangular field with an area of {A:,} m²\nThe greatest number of people allowed at Festival A is {na}\n\nFestival B will be in a rectangular field {l} m by {w} m.\nThe greatest number of people allowed at Festival B is {nb}\n\nThe area per person for Festival B is greater than the area per person for Festival A.\n\n(a) How much greater?\nGive your answer correct to the nearest whole number.\n\n____ m²\n\n(4)".replace(",", " "), str(round(d)),
          ms(("P1", f"for the area of festival B, {l} × {w} (= {l*w})"), ("P1", f"for area per person at one festival, eg {A} ÷ {na} (= {pa:.2f}...) or {l*w} ÷ {nb} (= {pb:.2f}...)"), ("P1", "for area per person at both festivals"), ("A1", f"for an answer in the range {d-0.3:.1f} to {d+0.3:.1f}")),
          [f"A: {A} ÷ {na} = {pa:.2f} m²", f"B: {l*w} ÷ {nb} = {pb:.2f} m²", f"Difference = {d:.2f} ≈ {round(d)} m²"], ["Dividing people by area", "Using the perimeter"], cw="How much greater"))
    return out
U["Q04_U01"] = dict(type="maths calculation (area per person, rates)", method="Area ÷ people for each, subtract.", profile={"answer": "nearest whole number"}, gen=q04, orig="19")

# Q05 extending a line in a ratio
def q05():
    out = []
    for L, M, (a, b) in [((-2, 4), (6, -2), (2, 1)), ((1, -3), (5, 7), (2, 5)), ((-4, -1), (2, 3), (4, 3))]:
        k = F(b, a); N = (M[0] + k * (M[0] - L[0]), M[1] + k * (M[1] - L[1])); assert N != (F(29, 2), 21)
        out.append(sh("new points and ratio", f"The points L, M and N are such that LMN is a straight line.\nThe coordinates of L are {pt(L)}\nThe coordinates of M are {pt(M)}\n\nGiven that LM : MN = {a} : {b},\nfind the coordinates of N." + tot(5, 4), pt(N),
          ms(("P1", f"for working with coordinates, eg {M[0]} − ({neg(L[0])}) (= {M[0]-L[0]}) or {M[1]} − ({neg(L[1])}) (= {M[1]-L[1]})"), ("P1", f"for using the ratio, eg ÷ {a} × {b}"), ("P1", "for a complete process for one coordinate of N"), ("A1", "oe")),
          [f"L to M: ({M[0]-L[0]}, {M[1]-L[1]})", f"M to N is {fs(k)} of that: ({dec(k*(M[0]-L[0]))}, {dec(k*(M[1]-L[1]))})", f"N = {pt(N)}"], [f"Using {b}/{a+b}", "Adding from L instead of M"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="algebra (coordinates and ratio)", method="Scale the L to M step and add to M.", profile={"answer": "coordinates"}, gen=q05, orig="(14.5, 21)")

# Q06 depreciation
def q06():
    out = []
    for P0, r, n, item in [(845, 6, 3, "laptop"), (1250, "3.5", 4, "bike"), (529, 8, 2, "games console")]:
        v = F(P0) * (1 - F(str(r)) / 100) ** n
        out.append(sh("new item and rate", f"A new {item} cost £{P0}\nThe value of the {item} decreases at a rate of {r}% per year.\n\nWork out the value of the {item} at the end of {n} years.\n\n£____" + tot(6, 3), f"{float(v):.2f}",
          ms(("M1", f"for one year's decrease, eg {P0} × {r} ÷ 100 or {P0} × {dec(1-F(str(r))/100)}"), ("M1", f"for a compound method, eg {P0} × {dec(1-F(str(r))/100)}^{n}"), ("A1", f"for {float(v)-0.02:.2f} to {float(v):.2f}")),
          [f"Multiplier = {dec(1-F(str(r))/100)}", f"{P0} × {dec(1-F(str(r))/100)}^{n} = {float(v):.4f}", f"£{float(v):.2f}"], ["Simple decrease (subtracting the same amount each year)", f"Using {dec(1+F(str(r))/100)}"], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="maths calculation (compound depreciation)", method="Multiplier to the power of the years.", profile={"answer": "money"}, gen=q06, orig="£600.74")

# Q07 best buy with currency (flipped: Sam correct)
def q07():
    out = []
    for c1, eur, lit, rate, c2, gbp, gal in [("Italy", "31.5", 21, "0.84", "Scotland", "47.25", 8), ("France", "26", 20, "0.86", "England", "52.20", 10), ("Portugal", "45.60", 30, "0.85", "Wales", "48.60", 8)]:
        a = F(eur) * F(rate) / lit; b = F(gbp) / (gal * F(9, 2)); assert a < b
        out.append(sh("new prices (flipped: this time Sam is correct)", f"In {c1}, Sam pays {eur} euros for {lit} litres of petrol.\nIn {c2}, Leo pays £{gbp} for {gal} gallons of the same type of petrol.\n\n1 euro = £{rate}\n4.5 litres = 1 gallon\n\nSam thinks that petrol is cheaper in {c1} than in {c2}.\nIs Sam correct?\nYou must show how you get your answer." + tot(7, 4), f"Yes: £{float(a):.3f} per litre in {c1} compared with £{float(b):.3f} per litre in {c2}",
          ms(("P1", f"for a litres/gallons conversion, eg {gal} × 4.5 (= {dec(gal*F(9,2))})"), ("P1", f"for a currency conversion, eg {eur} × {rate} (= {dec(F(eur)*F(rate))})"), ("P1", f"for finding unit prices, eg {dec(F(eur)*F(rate))} ÷ {lit} or {gbp} ÷ {dec(gal*F(9,2))}"), ("C1", f"for Yes with comparative figures, eg {float(a):.3f} and {float(b):.3f}")),
          [f"{c1}: {eur} × {rate} = £{dec(F(eur)*F(rate))} for {lit} L = £{float(a):.3f}/L", f"{c2}: {gal} gallons = {dec(gal*F(9,2))} L, £{gbp} ÷ {dec(gal*F(9,2))} = £{float(b):.3f}/L", f"{float(a):.3f} < {float(b):.3f}, so yes"], ["Dividing by the exchange rate the wrong way", "Comparing gallons with litres"], cw="Is ... correct"))
    return out
U["Q07_U01"] = dict(type="maths reasoning (best buy with unit and currency conversions)", method="Convert to the same units and currency, compare unit prices.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q07, orig="No")

# Q08 calculator
def q08():
    out = []
    for b, a, r in [("1.36", 70, "3.8"), ("2.05", 35, "9.1"), ("1.84", 50, "5.6")]:
        num = float(b) ** 4 + math.tan(math.radians(a)); v = num ** (1 / 3) / math.sqrt(float(r))
        out.append(sh("new numbers", f"Use your calculator to work out\n∛({b}⁴ + tan {a}°) ÷ √{r}\nGive your answer correct to 3 significant figures." + tot(8, 2), g3(v),
          ms(("M1", f"for partial evaluation, eg {float(b)**4:.4f}... or √{r} = {math.sqrt(float(r)):.4f}... or {num:.4f}..."), ("A1", f"for an answer in the range {v-0.003:.3f} to {v+0.003:.3f}")),
          [f"{b}⁴ + tan {a}° = {num:.5f}", f"Cube root = {num**(1/3):.5f}", f"÷ √{r} = {v:.5f} = {g3(v)}"], ["Calculator in radians", "Cube rooting only part of the numerator"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="maths calculation (calculator use, rounding)", method="Evaluate in stages, round to 3 s.f.", profile={"answer": "3 s.f."}, gen=q08, orig="0.739")

# Q09 pressure
def fmt(v):
    v = float(v)
    return f"{v:g}" if abs(v - round(v)) < 1e-9 else f"{v:.3f}"
def q09():
    out = []
    for f, p, l in [(300, 200, "2.5"), (90, "112.5", "0.5"), (420, 175, "1.6")]:
        A = F(f) / F(str(p)); xv = A / F(l); assert xv != F(4, 5)
        out.append(sh("new force and pressure", f"A box in the shape of a cuboid is placed on a horizontal floor.\npressure = force ÷ area\n\nThe box exerts a force of {f} newtons on the floor.\nThe box exerts a pressure of {p} newtons/m² on the floor.\nThe face in contact with the floor is a rectangle of length {l} metres and width x metres.\n\nWork out the value of x." + tot(9, 3), dec(xv),
          ms(("P1", f"for finding the area, eg {f} ÷ {p} (= {dec(A)})"), ("P1", f"for \"{dec(A)}\" ÷ {l}"), ("A1", "cao")), [f"Area = {f} ÷ {p} = {dec(A)} m²", f"x = {dec(A)} ÷ {l} = {dec(xv)}"], ["Multiplying force by pressure", "Dividing pressure by force"], cw="Work out"))
    return out
U["Q09_U01"] = dict(type="maths calculation (pressure)", method="Area = force ÷ pressure, then width = area ÷ length.", profile={"answer": "decimal"}, gen=q09, orig="0.8")

# Q10 box plots
Q10 = [((40, 120, 190, 300, 380), (20, 90, 240, 260, 340)), ((80, 150, 260, 320, 450), (50, 110, 180, 300, 400)), ((30, 100, 150, 280, 390), (60, 130, 210, 250, 330))]
def q10b():
    out = []
    for on, shp in Q10:
        out.append(sh("new data", f"The table shows information about the sales, in £000s, in a shop each month.\n\n| least value | {shp[0]} |\n| lower quartile | {shp[1]} |\n| median | {shp[2]} |\n| upper quartile | {shp[3]} |\n| greatest value | {shp[4]} |\n\n(b) On the grid, draw a box plot for this information.\n\n(2)", f"Box from {shp[1]} to {shp[3]} with median line at {shp[2]}; whiskers to {shp[0]} and {shp[4]}",
          ms(("B2", "for a fully correct box plot"), ("B1", "for a box and at least 3 correctly plotted values")), ["Box from LQ to UQ", "Line at the median", "Whiskers to the least and greatest values"], ["Plotting the mean", "Whiskers to the quartiles"], figures=[{"type": "box_plot", "x_label": "Sales (£000s)", "values": []}], cw="Draw"))
    return out
def q10c():
    out = []
    for on, shp in Q10:
        mo, ms_ = on[2], shp[2]; io, is_ = on[3] - on[1], shp[3] - shp[1]; assert io != is_ and mo != ms_
        hi = "online store" if mo > ms_ else "shop"; sp_ = "online store" if io > is_ else "shop"
        out.append(sh("new data", f"The box plot for the online store shows: least {on[0]}, lower quartile {on[1]}, median {on[2]}, upper quartile {on[3]}, greatest {on[4]} (sales in £000s).\nThe shop: least {shp[0]}, lower quartile {shp[1]}, median {shp[2]}, upper quartile {shp[3]}, greatest {shp[4]}.\n\n(c) Compare the distribution of the sales of the online store with the distribution of the sales in the shop.\n\n(2)",
          f"The median for the {hi} is higher ({max(mo, ms_)} vs {min(mo, ms_)}), so sales are generally higher there; the IQR for the {sp_} is larger ({max(io, is_)} vs {min(io, is_)}), so its sales are more varied",
          ms(("C1", f"for a correct comparison of medians, eg the median for the {hi} is greater"), ("C1", f"for a correct comparison of spread, eg the IQR for the {sp_} is greater ({max(io, is_)} vs {min(io, is_)})", "At least one comparison in context")),
          [f"Medians: online {mo}, shop {ms_}", f"IQRs: online {io}, shop {is_}", "Compare an average and a spread, in context"], ["Only quoting values without comparing", "Comparing the least values"], cw="Compare"))
    return out
U["Q10_U02"] = dict(type="statistics (drawing box plots)", method="Box LQ–UQ, median line, whiskers.", profile={"answer": "box plot"}, gen=q10b, orig="box plot")
U["Q10_U03"] = dict(type="statistics (comparing distributions)", method="Compare medians and IQRs in context.", profile={"answer": "two comparisons"}, gen=q10c, orig="online median higher, IQR larger")

# Q11 inverse proportion show
def q11():
    out = []
    for w1, d1, w2, lim, nm in [(5, "16.5", 12, 7, "Priya"), (8, "10.5", 13, 7, "Dan"), (4, "20.5", 12, 7, "Kieran")]:
        wd = w1 * F(d1); t = wd / w2; assert t < lim
        out.append(sh("new workers and days", f"{nm} has {w2} workers available for a job.\n{nm} knows that {w1} workers would take {d1} days to complete this job.\n\nShow that {nm} has enough workers to finish this job in less than {lim} days." + tot(11, 3), f"{w1} × {d1} = {dec(wd)} worker-days; {dec(wd)} ÷ {w2} = {float(t):.2f} days < {lim}",
          ms(("M1", f"for {w1} × {d1} (= {dec(wd)}) or {w2} × {lim} (= {w2*lim})"), ("M1", f"for {dec(wd)} ÷ {lim} (= {float(wd/lim):.2f}) or {dec(wd)} ÷ {w2} (= {float(t):.2f})"), ("C1", f"(dep M2) for {float(t):.2f} days or {float(wd/lim):.2f} workers, or {dec(wd)} and {w2*lim}")),
          [f"Work = {w1} × {d1} = {dec(wd)} worker-days", f"With {w2} workers: {dec(wd)} ÷ {w2} = {float(t):.2f} days", f"{float(t):.2f} < {lim}"], ["Using direct proportion", "Rounding the days down before comparing"], cw="Show that"))
    return out
U["Q11_U01"] = dict(type="maths calculation (inverse proportion)", method="Total worker-days, divide by the new number of workers.", profile={"answer": "show that"}, gen=q11, orig="6.69 days")

# Q12 parallel lines
def q12():
    out = []
    for (m, c), (A, B, C) in [((3, -1), (4, -12, 7)), ((-2, 5), (3, 6, -2)), ((F(2, 3), 1), (3, -2, 9))]:
        g = F(-B, A); assert g == m
        l1 = f"y = {'−' if m < 0 else ''}{co(abs(m))}x {'+' if c > 0 else '−'} {abs(c)}"; l2 = f"{A}y {'+' if B > 0 else '−'} {abs(B)}x {'+' if C > 0 else '−'} {abs(C)} = 0"
        out.append(sh("new lines", f"The equation of the line L1 is {l1}\nThe equation of the line L2 is {l2}\n\nShow that these two lines are parallel." + tot(12, 2), f"L2: y = {'−' if m < 0 else ''}{co(abs(m))}x {'+' if -C/A > 0 else '−'} {fs(abs(F(-C, A)))}; both gradients are {neg(fs(m))}",
          ms(("M1", f"for starting to rearrange L2, eg {A}y = {es(-B*x - C)}"), ("A1", f"for showing both gradients are {neg(fs(m))}")), [f"Rearrange L2: y = {neg(fs(m))}x {'+' if -C/A > 0 else '−'} {fs(abs(F(-C, A)))}", f"Both have gradient {neg(fs(m))}, so parallel"], ["Comparing the constant terms", "Not dividing by the y coefficient"], cw="Show that"))
    return out
U["Q12_U01"] = dict(type="algebra (parallel lines)", method="Rearrange to y = mx + c and compare gradients.", profile={"answer": "show that"}, gen=q12, orig="gradients both 2")

# Q13 negative enlargement
def q13():
    out = []
    for Sv, k in [([(1, 1), (3, 1), (1, 4)], -2), ([(1, 1), (2, 1), (2, 3), (1, 3)], -3), ([(4, 2), (8, 2), (8, 6)], F(-1, 2))]:
        im = [(k * a, k * b) for a, b in Sv]
        out.append(sh("new shape and scale factor", f"The shaded shape has vertices {', '.join(pt(p) for p in Sv)}.\n\nEnlarge the shaded shape by scale factor {neg(fs(k))} with centre of enlargement (0, 0)" + tot(13, 2), "Image vertices " + ", ".join(pt(p) for p in im),
          ms(("B2", "for a correct enlargement at " + ", ".join(pt(p) for p in im)), ("B1", "for correct size and orientation in the wrong position, or 3 vertices correct")), [f"Multiply each coordinate by {neg(fs(k))}", "The image is on the opposite side of the centre and upside down"], ["Using a positive scale factor", "Enlarging from a vertex"],
          figures=[{"type": "coordinate_grid", "shapes": [{"label": "shaded", "vertices": Sv}]}], cw="Enlarge"))
    return out
U["Q13_U01"] = dict(type="geometry (negative enlargement)", method="Multiply coordinates by the scale factor.", profile={"answer": "vertices"}, gen=q13, orig="(4, 8), (6, 4), (10, 4), (12, 8)")

# Q14 capture recapture
def q14():
    out = []
    for t, c, m, nm, what in [(120, 250, 40, "Tom", "fish in a lake"), (90, 160, 24, "Asha", "rabbits in a wood"), (200, 175, 28, "Ravi", "birds on an island")]:
        N = F(t * c, m); assert N.denominator == 1 and N != 1220
        out.append(sh("new numbers", f"{nm} wants to work out an estimate for the total number of {what}.\nOn day 1, {nm} catches {t} and tags each one, then lets them go.\nOn day 2, {nm} catches {c}.\n{m} of the {c} are tagged.\n\nWork out an estimate for the total number of {what.replace(" a ", " the ").replace(" an ", " the ")}." + tot(14, 3), str(N),
          ms(("P1", f"for {m}/{c} or {t}/{m} or {c}/{m}"), ("P1", f"for {m}/{c} = {t}/n or {t} × {c} ÷ {m}"), ("A1", "cao")), [f"{m}/{c} of the population is tagged", f"{t} ÷ ({m}/{c}) = {t} × {c} ÷ {m} = {N}"], [f"{t} × {m} ÷ {c}", "Adding the catches"], cw="Work out"))
    return out
U["Q14_U01"] = dict(type="statistics (capture-recapture)", method="Tagged proportion in the sample equals the proportion in the population.", profile={"answer": "integer"}, gen=q14, orig="1220")

# Q15 ratio change
def q15():
    out = []
    for (a, b), xv, d, (n1, n2) in [((4, 3), F(5, 2), 1, ("Ella", "Sam")), ((7, 5), 2, 2, ("Marta", "Khalid")), ((5, 4), F(16, 5), F(4, 5), ("Jo", "Raj"))]:
        M, K = a * xv, b * xv; r = F(M + d) / F(K + d); new = f"{r.numerator} : {r.denominator}"
        out.append(sh("new ratios and increase", f"The ratio of {n1}’s hourly pay to {n2}’s hourly pay is {a} : {b}\nBoth get an increase of £{float(d):.2f} in their hourly pay.\nThe ratio after this increase is {new}\n\nWork out the hourly pay before the increase for {n1} and for {n2}." + tot(15, 4), f"{n1} £{float(M):.2f}, {n2} £{float(K):.2f}",
          ms(("P1", f"for ({a}x + {float(d):g}) and ({b}x + {float(d):g})"), ("P1", f"for setting up an equation, eg ({a}x + {float(d):g})/({b}x + {float(d):g}) = {r.numerator}/{r.denominator}"), ("P1", f"for isolating x, eg x = {dec(xv)}"), ("A1", "cao")),
          [f"{r.denominator}({a}x + {float(d):g}) = {r.numerator}({b}x + {float(d):g})", f"x = {dec(xv)}", f"{n1} = {a} × {dec(xv)} = £{float(M):.2f}, {n2} = £{float(K):.2f}"], ["Adding the increase to the ratio numbers", "Cross-multiplying the wrong way"], cw="Work out"))
    return out
U["Q15_U01"] = dict(type="algebra (ratio problems with an equation)", method="Write both pays in x, form the new ratio equation, solve.", profile={"answer": "two money amounts"}, gen=q15, orig="Marta £18, Khalid £15")

# Q16 three-set Venn
Q16 = [(120, 5, 20, 9, 15, 70, 24), (80, 3, 11, 7, 10, 45, 16), (150, 6, 24, 12, 20, 84, 30)]
def q16_d(i):
    N, t, n, ab, bc, at, ct = Q16[i]; bco = bc - t; aco = ct - t - bco; ao = at - ab - t - aco; bo = N - n - ao - ab - t - aco - bco
    s = f"A shop manager asks {N} customers which of type A, type B or type C social media they use.\nOf these customers,\n{t} use all three types\n{n} do not use any of type A, type B or type C\n{ab} use both type A and type B, but not type C\n{bc} use both type B and type C\n{at} in total use type A\nall {ct} who use type C also use at least one of type A and type B.\n\n"
    return N, t, n, ab, bco, aco, ao, bo, at, s
def q16a():
    out = []
    for i in range(3):
        N, t, n, ab, bco, aco, ao, bo, at, s = q16_d(i); assert min(aco, ao, bo) > 0
        out.append(sh("new survey", s + "(a) Complete the Venn diagram for this information.\n\n(4)", f"A only {ao}, B only {bo}, C only 0, A∩B only {ab}, B∩C only {bco}, A∩C only {aco}, all three {t}, outside {n}",
          ms(("C4", "fully correct Venn diagram"), ("C3", "6 or 7 of the 8 regions correct"), ("C2", "4 or 5 regions correct"), ("C1", "2 or 3 regions correct")),
          [f"Centre {t}; A∩B only {ab}; B∩C only {Q16[i][4]} − {t} = {bco}", f"C only = 0, so A∩C only = {Q16[i][6]} − {t} − {bco} = {aco}", f"A only = {at} − {ab} − {t} − {aco} = {ao}", f"B only = {N} − everything else = {bo}"], ["Putting the B and C total in the B∩C only region", "Forgetting the 0 in C only"], figures=[{"type": "venn_blank", "sets": ["A", "B", "C"]}], cw="Complete"))
    return out
def q16b():
    out = []
    for i in range(3):
        N, t, n, ab, bco, aco, ao, bo, at, s = q16_d(i); v = F(ab + t, at); assert v != F(6, 31)
        out.append(sh("new survey", s + f"Venn diagram: A only {ao}, B only {bo}, C only 0, A∩B only {ab}, B∩C only {bco}, A∩C only {aco}, all three {t}, none {n}.\n\nOne of the customers is chosen at random.\nGiven that this customer uses type A,\n(b) find the probability that this customer also uses type B.\n\n(2)", fs(v),
          ms(("M1", f"for ({ab} + {t})/{at} or a/{at} or {ab+t}/b"), ("A1", "ft oe")), [f"Customers using A: {at}", f"Of these, using B: {ab} + {t} = {ab+t}", f"P = {ab+t}/{at} = {fs(v)}"], [f"Dividing by {N}", "Only counting A∩B only"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="probability (three-set Venn diagrams)", method="Fill from the centre out, using totals.", profile={"answer": "Venn diagram"}, gen=q16a, orig="Venn")
U["Q16_U02"] = dict(type="probability (conditional from a Venn diagram)", method="Restrict to set A.", profile={"answer": "fraction"}, gen=q16b, orig="12/62")

# Q17 cone + hemisphere
def q17():
    out = []
    for d, V in [(8, 100), (6, 80), (9, 200)]:
        r = d / 2; h = (V - 2 / 3 * r**3) * 3 / r**2; yv = h + r
        out.append(sh("new sizes and volume", f"A solid cone is joined to a solid hemisphere to make a solid T.\nVolume of sphere = (4/3)πr³    Volume of cone = (1/3)πr²h\n\nThe diameter of the base of the cone is {d} cm.\nThe diameter of the hemisphere is {d} cm.\nThe total volume of T is {V}π cm³\nThe total height of T is y cm.\n\n(a) Calculate the value of y.\nGive your answer correct to 3 significant figures.\n\n(4)", g3(yv),
          ms(("P1", f"for the volume of the hemisphere, eg ½ × (4/3) × π × {r:g}³ (= {fmt(2*r**3/3)}π) or the cone, (1/3)π × {r:g}² × (y − {r:g})"), ("P1", f"for an equation linking all three, eg {fmt(2*r**3/3)}π + (1/3)π × {r:g}²(y − {r:g}) = {V}π"), ("P1", "for isolating y or (y − r)"), ("A1", f"for an answer in the range {yv-0.1:.1f} to {yv+0.1:.1f}")),
          [f"Hemisphere = (2/3)π × {r:g}³ = {fmt(2*r**3/3)}π", f"Cone = {V}π − {fmt(2*r**3/3)}π = {fmt(V-2*r**3/3)}π", f"(1/3) × {r:g}² × h = {fmt(V-2*r**3/3)}, h = {h:.3f}", f"y = h + {r:g} = {yv:.3f} = {g3(yv)}"], ["Using the diameter as the radius", "Forgetting to add the hemisphere radius"], cw="Calculate"))
    return out
U["Q17_U01"] = dict(type="geometry (volume of composite solids)", method="Hemisphere + cone = total; solve for the cone height; add the radius.", profile={"answer": "3 s.f."}, gen=q17, orig="25.9")

# Q18 cosine rule then sine rule
def q18():
    out = []
    for pq, pr, P_, R_, S_ in [(12, 8.5, 31, 95, 37), (10, 7.8, 24, 82, 46), (13.5, 11, 29, 76, 52)]:
        qr = math.sqrt(pq**2 + pr**2 - 2 * pq * pr * math.cos(math.radians(P_))); qs = qr * math.sin(math.radians(R_)) / math.sin(math.radians(S_))
        out.append(sh("new triangles", f"PQR and QRS are triangles.\nPQ = {pq:g} cm, PR = {pr:g} cm and angle QPR = {P_}°.\nIn triangle QRS, angle QRS = {R_}° and angle QSR = {S_}°.\n\nCalculate the length of QS.\nGive your answer correct to 3 significant figures.\nYou must show all your working." + tot(18, 4), g3(qs),
          ms(("M1", f"for the cosine rule, eg QR² = {pq:g}² + {pr:g}² − 2 × {pq:g} × {pr:g} cos {P_}"), ("M1", f"for correct order of operations, QR = {qr:.3f}..."), ("M1", f"(dep) for the sine rule, eg QS = {qr:.3f} × sin {R_} ÷ sin {S_}"), ("A1", f"for an answer in the range {float(g3(qs))-0.05:.2f} to {float(g3(qs))+0.05:.2f} (3 s.f. answer {g3(qs)})", "No marks for a correct answer with no working")),
          [f"QR² = {pq:g}² + {pr:g}² − 2({pq:g})({pr:g})cos {P_}° ⇒ QR = {qr:.4f}", f"QS/sin {R_}° = QR/sin {S_}°", f"QS = {qs:.4f} = {g3(qs)} cm"], ["Using the sine rule in the first triangle", "Matching the sides to the wrong angles"], cw="Calculate"))
    return out
U["Q18_U01"] = dict(type="geometry (cosine and sine rules)", method="Cosine rule for the shared side, then sine rule.", profile={"answer": "3 s.f."}, gen=q18, orig="7.63")

# Q19 functions
Q19 = [("√(2x + 1)", lambda v: math.sqrt(2 * v + 1), 12, "3/x", "6/(x² − 1)", "(x² − 1)/2"), ("∛(x − 4)", lambda v: round((v - 4) ** (1 / 3)), 12, "2/x", "2/(x³ + 4)", "x³ + 4"), ("√(3x − 2)", lambda v: math.sqrt(3 * v - 2), 6, "1/x", "3/(x² + 2)", "(x² + 2)/3")]
def q19a():
    out = []
    for g, f, a, h, ans, ginv in Q19:
        v = f(a); assert v == int(v) and v != 3
        out.append(sh("new function", f"The function g is such that g(x) = {g}\n\n(a) Find g({a})\n\n(1)", str(int(v)), ms(("B1", "cao")), [f"g({a}) = {g.replace('x', str(a))} = {int(v)}"], ["Not taking the root"], cw="Find"))
    return out
def q19b():
    out = []
    for g, f, a, h, ans, ginv in Q19:
        out.append(sh("new functions", f"The functions g and h are such that\ng(x) = {g}    h(x) = {h}\n\n(b) Find hg⁻¹(x)\nGive your answer in terms of x in its simplest form.\n\n(3)", f"hg⁻¹(x) = {ans}",
          ms(("M1", f"for g⁻¹(x) = {ginv}"), ("M1", f"for h(g⁻¹(x)) = {h.replace('x', '(' + ginv + ')')}"), ("A1", f"{ans} oe")), [f"g⁻¹(x) = {ginv}", f"h of that: {h.replace('x', '(' + ginv + ')')} = {ans}"], ["Finding gh or g⁻¹h", "Errors inverting the root"], cw="Find"))
    return out
U["Q19_U01"] = dict(type="algebra (functions)", method="Substitute.", profile={"answer": "integer"}, gen=q19a, orig="3")
U["Q19_U02"] = dict(type="algebra (inverse and composite functions)", method="Find g⁻¹, then apply h.", profile={"answer": "expression"}, gen=q19b, orig="2/(x³ + 5)")

# Q20 circle theorems
def q20():
    out = []
    for bod, e in [(140, 22), (110, 25), (150, 12)]:
        bad = bod // 2; abe = 180 - bad - e; assert abe != 98
        out.append(sh("new angles", f"A, B, C and D are points on the circumference of a circle, centre O.\nADE and BCE are straight lines.\nAngle BOD = {bod}° and angle AEB = {e}°.\n\nWork out the size of angle CDE.\nGive a reason for each stage of your working." + tot(20, 4), f"{abe}°",
          ms(("M1", f"for BAD = {bod} ÷ 2 (= {bad})"), ("M1", f"for BCD = 180 − {bad} (= {180-bad}) or ABE = 180 − {bad} − {e} (= {abe})"), ("A1", f"for CDE = {abe}"), ("C1", "(dep M2) for a relevant circle theorem: angle at the centre is twice the angle at the circumference, or opposite angles of a cyclic quadrilateral add up to 180°")),
          [f"BAD = {bod}/2 = {bad}° (angle at centre is twice angle at circumference)", f"BCD = 180 − {bad} = {180-bad}° (opposite angles of a cyclic quadrilateral)", f"DCE = {bad}°, so CDE = 180 − {bad} − {e} = {abe}° (angles in a triangle; angles on a straight line)"], ["Halving the reflex angle", "Using the angle at the centre as BAD"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "circle centre O through A, B, C, D; ADE and BCE straight lines meeting at E outside", "angle_labels": {"BOD": f"{bod}°", "AEB": f"{e}°"}}], cw="Work out"))
    return out
U["Q20_U01"] = dict(type="geometry (circle theorems with reasons)", method="Centre angle halves, cyclic quadrilateral, triangle sum.", profile={"answer": "angle"}, gen=q20, orig="98°")

# Q21 graph transformations
def q21a():
    out = []
    for pts in [[(-4, 3), (-2, 0), (0, -1), (2, 1), (3, 4)], [(-3, -2), (-1, 2), (1, 0), (4, 3)], [(-5, 0), (-2, 3), (0, 2), (2, -2)]]:
        im = sorted((-a, b) for a, b in pts)
        out.append(sh("new graph", f"The graph of y = f(x) is made of straight lines joining {', '.join(pt(p) for p in pts)}.\n\n(a) Sketch the graph of y = f(−x)\n\n(1)", "Reflection in the y-axis: lines joining " + ", ".join(pt(p) for p in im),
          ms(("B1", "for an appropriate sketch, ie a reflection in the y-axis through " + ", ".join(pt(p) for p in im))), ["f(−x) reflects the graph in the y-axis", "Change the sign of each x-coordinate"], ["Reflecting in the x-axis", "Translating instead"], cw="Sketch"))
    return out
def q21b():
    out = []
    for Q, R in [((180, 0), (60, 3)), ((360, 0), (300, -2)), ((180, 0), (225, 4))]:
        a = R[0] - Q[0]; b = R[1]
        inner = f"x {'+' if -a > 0 else '−'} {abs(a)}"; ans = f"tan({inner})° {'+' if b > 0 else '−'} {abs(b)}"
        out.append(sh("new translation", f"Here is a sketch of y = tan x°. The point Q is ({Q[0]}, 0), where the graph crosses the x-axis.\nThe graph of y = tan x° is translated to give the graph of y = g(x).\nFollowing the translation the point Q moves to point R ({R[0]}, {neg(R[1])}).\n\n(b) Find an expression for g(x) in terms of x.\n\n(2)", f"g(x) = {ans} (or equivalent, as tan repeats every 180°)",
          ms(("M1", f"for describing one part of the translation, eg tan({inner}) or + {neg(b)}"), ("A1", f"{ans} oe")), [f"Translation ({neg(a)} over {neg(b)})", f"x-shift of {neg(a)} gives tan(x {'+' if -a > 0 else '−'} {abs(a)})", f"Then {'add' if b > 0 else 'subtract'} {abs(b)}"], ["Wrong sign inside the bracket", "Putting the vertical shift inside the bracket"], cw="Find"))
    return out
U["Q21_U01"] = dict(type="algebra (graph transformations: reflection)", method="f(−x) reflects in the y-axis.", profile={"answer": "sketch"}, gen=q21a, orig="reflection in y-axis")
U["Q21_U02"] = dict(type="algebra (graph transformations: translation of trig graph)", method="Inside bracket for horizontal shift (opposite sign), outside for vertical.", profile={"answer": "expression"}, gen=q21b, orig="tan(x + 270)° − 5")

# Q22 quadratic inequalities
def q22():
    out = []
    for k, (a, b), (c, d) in [(16, (2, 3), (1, -5)), (9, (2, -5), (1, 7)), (36, (4, -1), (1, -8))]:
        e = sp.expand((a * x + b) * (c * x + d)); r1 = sorted([F(-b, a), F(-d, c)]); s = int(math.isqrt(k))
        lo = min(-s, r1[0]); hi = max(s, r1[1]); ans = f"x < {neg(fs(lo))}, x > {fs(hi)}"; assert ans != "x < −7, x > 8"
        out.append(sh("new inequalities", f"Find algebraically the set of values of x for which\nx² − {k} > 0 and {es(e)} > 0" + tot(22, 5), ans,
          ms(("M1", f"for solving x² − {k} > 0, eg (x + {s})(x − {s}) or ±{s}"), ("A1", f"for x < −{s} and x > {s}"), ("M1", f"for solving {es(e)} > 0, eg {str(sp.factor(e)).replace('*', '')} or critical values {neg(fs(r1[0]))} and {fs(r1[1])}"), ("A1", f"for x < {neg(fs(r1[0]))} and x > {fs(r1[1])}"), ("A1", "cao")),
          [f"x² > {k}: x < −{s} or x > {s}", f"{str(sp.factor(e)).replace('*', '')} > 0: x < {neg(fs(r1[0]))} or x > {fs(r1[1])}", f"Both: {ans}"], ["Writing −{s} < x < {s}".format(s=s), "Combining with 'or' wrongly"], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (quadratic inequalities)", method="Critical values, sketch, combine the two solution sets.", profile={"answer": "set of values"}, gen=q22, orig="x < −7, x > 8")
