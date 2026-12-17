"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2020 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2020_NOVEMBER_1H"
U = {}
x, n = sp.symbols('x n')
SKIP = {"Q16_U02": "1-mark explanation fixed by the method: lost marks always make the capture-recapture estimate too big, so a shadow only repeats the same fact."}
def tot(q, m): return f"\n\n(Total for Question {q} is {m} mark{'' if m == 1 else 's'})"
def co(v): return fs(v) if F(v).denominator == 1 else f"({fs(v)})"
def mixed(v):
    w = v.numerator // v.denominator; r = v - w
    return f"{w} {r.numerator}/{r.denominator}" if r else str(w)
def es(e): return str(sp.expand(e)).replace('**2', '²').replace('**3', '³').replace('*', '')

# ---------------- Q01 nth term ----------------
def q01():
    out = []
    for a, d in [(5, 6), (-2, 4), (7, 5)]:
        terms = [a + d * k for k in range(5)]; c = a - d; ans = f"{d}n {'+' if c > 0 else '−'} {abs(c)}"; assert ans != "3n − 2"
        out.append(sh("new sequence", f"The first five terms of an arithmetic sequence are\n\n{'   '.join(map(str, terms))}\n\nWrite down an expression, in terms of n, for the nth term of this sequence." + tot(1, 2), ans,
          ms(("B2", f"for {ans} oe", "Accept a different variable"), ("B1", f"for {d}n + k where k ≠ {c} or is absent")),
          [f"Common difference = {d}, so {d}n", f"{d} × 1 = {d}; first term is {a}, so add {c}", ans], [f"Writing n + {d}", f"Using the first term as the constant ({d}n + {a})"], cw="Write down"))
    return out
U["Q01_U01"] = dict(type="algebra (linear sequences)", method="Common difference times n, then adjust with the zero term.", profile={"answer": "dn + c"}, gen=q01, orig="3n − 2")

# ---------------- Q02 show mixed number product ----------------
def q02():
    out = []
    for a, b in [(F(5, 3), F(9, 4)), (F(7, 4), F(12, 5)), (F(10, 3), F(17, 8))]:
        p = a * b; raw = f"{a.numerator*b.numerator}/{a.denominator*b.denominator}"; assert p.denominator > 1 and p != F(35, 4)
        out.append(sh("new mixed numbers", f"Show that {mixed(a)} × {mixed(b)} = {mixed(p)}" + tot(2, 3), f"{fs(a)} × {fs(b)} = {raw} = {fs(p)} = {mixed(p)}",
          ms(("M1", f"for conversion to improper fractions eg {fs(a)} or {fs(b)}", "Need not be shown with operators"), ("M1", f"(dep) for method to multiply fractions, eg {fs(a)} × {fs(b)} (= {raw}) oe"), ("C1", f"for complete working showing each stage as far as {fs(p)} or {mixed(p)}")),
          [f"{mixed(a)} = {fs(a)}, {mixed(b)} = {fs(b)}", f"Multiply: {raw}", f"Simplify: {fs(p)} = {mixed(p)}"], ["Multiplying whole numbers and fractions separately", "Missing the simplifying step"], cw="Show that"))
    return out
U["Q02_U01"] = dict(type="maths calculation show-that (fractions)", method="Convert to improper fractions, multiply, simplify and convert back.", profile={"answer": "mixed number"}, gen=q02, orig="Shown: 8 3/4")

# ---------------- Q03 match equations to graphs ----------------
SHAPES = {"y = x³": "cubic rising from bottom left to top right through O", "y = −x³": "cubic falling from top left to bottom right through O", "y = x²": "U-shaped parabola with its vertex at O",
          "y = −x²": "∩-shaped parabola with its vertex at O", "y = 1/x": "two-branch curve in the first and third quadrants", "y = −1/x": "two-branch curve in the second and fourth quadrants",
          "y = 2^x": "exponential growth curve crossing the y-axis at (0, 1)", "y = x": "straight line through O with positive gradient"}
Q03 = [(["y = −x²", "y = x³", "y = 1/x", "y = 2^x"], "DABC"), (["y = x²", "y = −1/x", "y = −x³", "y = x"], "CDAB"), (["y = 1/x", "y = −x²", "y = −x³", "y = x³"], "CADB")]
def q03():
    out = []
    for eqs, letters in Q03:
        graphs = {L: SHAPES[e] for L, e in zip(letters, eqs)}; ans = ", ".join(letters); assert ans != "B, C, D, A"
        out.append(sh("new equations and order", "The diagram shows four graphs, A, B, C and D.\nEach of the equations in the table is the equation of one of the graphs.\n\nComplete the table.\n\n| Equation | Letter of graph |\n" + "\n".join(f"| {e} | |" for e in eqs) + tot(3, 2), ans,
          ms(("B2", "cao"), ("B1", "for two or three correct")), ["Recognise each standard graph shape", "Check the sign: a minus sign reflects the graph"], ["Mixing up the reciprocal and cubic shapes", "Ignoring the minus sign"],
          figures=[{"type": "graph_sketches", "graphs": dict(sorted(graphs.items()))}], cw="Complete"))
    return out
U["Q03_U01"] = dict(type="algebra (recognising graphs)", method="Match standard graph shapes to their equations.", profile={"answer": "four letters"}, gen=q03, orig="B, C, D, A")

# ---------------- Q04 congruent triangles ----------------
Q04 = [({"A": "sides 7 cm and 9 cm with the angle between them 60°", "B": "sides 7 cm and 9 cm with the angle between them 50°", "C": "sides 7 cm and 9 cm with an angle of 50° opposite the 7 cm side", "D": "sides 9 cm and 7 cm with the angle between them 50°"}, "B and D", "SAS"),
       ({"A": "angles 40° and 70° with a side of 6 cm between them", "B": "angles 40° and 80° with a side of 6 cm between them", "C": "angles 80° and 40° with a side of 6 cm between them", "D": "angles 40° and 70° with a side of 6 cm opposite the 70° angle"}, "B and C", "ASA"),
       ({"A": "right angle, hypotenuse 13 cm, one other side 5 cm", "B": "right angle, two shorter sides 13 cm and 5 cm", "C": "right angle, hypotenuse 13 cm, one other side 5 cm (drawn in a different orientation)", "D": "right angle, hypotenuse 13 cm, one other side 12.5 cm"}, "A and C", "RHS")]
def q04():
    out = []
    for tri, ans, rule in Q04:
        assert ans != "A and D"
        out.append(sh(f"new triangles ({rule})", "The diagram shows four triangles, A, B, C and D.\n\n" + "\n".join(f"Triangle {k}: {v}" for k, v in tri.items()) + "\n\nTwo of these triangles are congruent.\nWrite down the letters of these two triangles.\n\n____ and ____" + tot(4, 1), ans,
          ms(("B1", "cao")), [f"Look for the same sides and angles in the same positions ({rule})"], ["Choosing triangles with the same angle in a different position", "Choosing two triangles that are only similar"],
          figures=[{"type": "triangles", "triangles": tri, "caption": "Diagrams NOT accurately drawn"}], cw="Write down"))
    return out
U["Q04_U01"] = dict(type="geometry (congruent triangles)", method="Match equal sides and angles in the same positions (SSS, SAS, ASA, RHS).", profile={"answer": "two letters"}, gen=q04, orig="A and D")

# ---------------- Q05 percentage profit ----------------
def q05():
    out = []
    for nm, cost, k, sp_ in [("Ava", 24, 60, 50), ("Kofi", 8, 20, 60), ("Iris", 15, 30, 65)]:
        sell = F(k * sp_, 100); prof = (sell - cost) / cost * 100; assert prof.denominator == 1 and prof != 20
        out.append(sh("new prices and numbers", f"{nm} pays £{cost} for {k} chocolate bars.\n{nm} sells all {k} chocolate bars for {sp_}p each.\n\nWork out {nm}'s percentage profit.\n\n____%" + tot(5, 3), str(prof),
          ms(("P1", f"for process to find SP of {k} chocolate bars, eg {dec(F(sp_,100))} × {k} (= {dec(sell)}) oe", f"or for process to find the overall profit eg ({k} × {dec(F(sp_,100))}) − {cost} (= {dec(sell-cost)})"),
             ("P1", f"(dep) for start to a process to find percentage profit, eg (\"{dec(sell)}\" − {cost})/{cost}", "with consistent units"), ("A1", "cao")),
          [f"Selling price = {k} × {sp_}p = £{dec(sell)}", f"Profit = £{dec(sell - cost)}", f"Percentage profit = {dec(sell - cost)} ÷ {cost} × 100 = {prof}%"], ["Dividing by the selling price instead of the cost", "Mixing pounds and pence"], cw="Work out"))
    return out
U["Q05_U01"] = dict(type="maths calculation (percentage profit)", method="Profit ÷ cost × 100.", profile={"answer": "whole-number percentage"}, gen=q05, orig="20")

# ---------------- Q06 parallel lines angle chase ----------------
def q06():
    out = []
    for ebc, adc in [(141, 72), (152, 58), (130, 71)]:
        eab = 180 - adc - (180 - ebc); assert eab != 85 and eab > 0
        out.append(sh("new angles", f"ADC is a triangle.\nAED and ABC are straight lines.\nEB is parallel to DC.\n\nAngle EBC = {ebc}°\nAngle ADC = {adc}°\n\nWork out the size of angle EAB.\nYou must give a reason for each stage of your working." + tot(6, 5), f"{eab}°",
          ms(("M1", f"for correct use of corresponding angles eg AEB = {adc} or co-interior angles eg BCD = 180 − {ebc} (= {180-ebc})", "Angles must be clearly labelled"), ("M1", f"(dep) for a complete method to find angle EAB eg 180 − \"{adc}\" − (180 − {ebc}) or {ebc} − \"{adc}\""), ("A1", f"for EAB = {eab} (identified)"),
             ("C2", "(dep on M2) all working correct with all appropriate reasons stated", "Corresponding angles are equal; Co-interior angles add up to 180; Angles on a straight line add up to 180; Angles in a triangle add up to 180; The exterior angle of a triangle is equal to the sum of the interior opposite angles"),
             ("C1", "for one reason relating to parallel lines clearly used and stated, or for any two reasons clearly stated for their fully correct method")),
          [f"AEB = {adc}° (corresponding angles are equal)", f"ABE = 180 − {ebc} = {180-ebc}° (angles on a straight line add up to 180°)", f"EAB = 180 − {adc} − {180-ebc} = {eab}° (angles in a triangle add up to 180°)"],
          ["Calling corresponding angles 'alternate'", "Missing reasons", f"Using {ebc} as an interior angle of the triangle"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": "triangle ADC; E on AD, B on AC; EB parallel to DC", "angle_labels": {"EBC": f"{ebc}°", "ADC": f"{adc}°"}}], cw="Work out"))
    return out
U["Q06_U01"] = dict(type="geometry with a diagram (angles and parallel lines)", method="Corresponding angles, angles on a line, then angles in a triangle, with reasons.", profile={"answer": "whole-number angle"}, gen=q06, orig="85°")

# ---------------- Q07 compare distributions ----------------
Q07 = [(("Year 10 girls", 148, 160, 174), ("Year 10 boys", [152, 155, 157, 158, 160, 161, 163, 164, 165, 167, 168, 170, 171, 173, 175])),
       (("Year 8 boys", 139, 156, 171), ("Year 8 girls", [141, 143, 146, 148, 149, 150, 151, 152, 154, 155, 158, 159, 162, 163, 164])),
       (("Year 11 girls", 152, 163, 168), ("Year 11 boys", [156, 159, 162, 164, 165, 167, 167, 169, 171, 172, 174, 176, 178, 180, 183]))]
def stem_leaf(d):
    rows = {}
    for v in d: rows.setdefault(v // 10, []).append(v % 10)
    return "\n".join(f"{s} | {' '.join(map(str, l))}" for s, l in rows.items())
def q07():
    out = []
    for (g, lo, med, hi), (b, d) in Q07:
        assert len(d) == 15 and d == sorted(d)
        bm, br, gr = d[7], d[-1] - d[0], hi - lo
        cm = "less than" if med < bm else "greater than"; cr = "less than" if gr < br else "greater than"; assert med != bm and gr != br and (bm, br) != (168, 24)
        ans = f"The median height for {g} ({med} cm) is {cm} for {b} ({bm} cm); the range for {g} ({gr} cm) is {cr} for {b} ({br} cm)"
        out.append(sh("new groups and data", f"The table shows information about the heights, in cm, of a group of {g}.\n| least height | {lo} cm |\n| median | {med} cm |\n| greatest height | {hi} cm |\n\nThis stem and leaf diagram shows information about the heights, in cm, of a group of 15 {b}.\n\n{stem_leaf(d)}\nKey: {d[0]//10} | {d[0]%10} represents {d[0]} cm\n\nCompare the distribution of the heights of the {g} with the distribution of the heights of the {b}." + tot(7, 3), ans,
          ms(("B1", f"for identification of the range of the {g} ({gr}) or the range ({br}) or the median ({bm}) of the {b}"), ("C2", "for a correct comparison of medians and a correct comparison of ranges supported by correct figures", "At least one comparison must be in context referring to height or quoting cm"),
             ("C1", "for a correct comparison of medians or a correct comparison of ranges")),
          [f"{b}: median = 8th value = {bm} cm, range = {d[-1]} − {d[0]} = {br} cm", f"{g}: range = {hi} − {lo} = {gr} cm", "Compare an average and a spread, in context"], ["Quoting values without comparing them", "Comparing the greatest heights only"], cw="Compare"))
    return out
U["Q07_U01"] = dict(type="statistics (comparing distributions)", method="Find median and range from the stem and leaf, then compare both with the summary.", profile={"answer": "two comparisons"}, gen=q07, orig="median 165 < 168, range 20 < 24")

# ---------------- Q08 pressure ----------------
def q08():
    out = []
    for V, h, pr in [(24, 4, 80), (20, 4, 120), (28, 2, 25)]:
        A = F(V, h); Fo = pr * A; assert A.denominator == 1 and Fo != 450
        out.append(sh("new prism", f"The diagram shows a prism placed on a horizontal floor.\n\npressure = force/area\n\nThe prism has height {h} m\nThe volume of the prism is {V} m³\nThe pressure on the floor due to the prism is {pr} newtons/m²\n\nWork out the force exerted by the prism on the floor.\n\n____ newtons" + tot(8, 3), str(Fo),
          ms(("M1", f"for {V} ÷ {h} (= {A})"), ("M1", f"for substitution eg {pr} = F/\"{A}\" or {pr} × \"{A}\""), ("A1", "cao")),
          [f"Area of base = volume ÷ height = {V} ÷ {h} = {A} m²", f"Force = pressure × area = {pr} × {A} = {Fo} N"], [f"Using the volume as the area ({pr} × {V})", "Dividing pressure by area"], cw="Work out"))
    return out
U["Q08_U01"] = dict(type="maths calculation (pressure, compound measures)", method="Base area = volume ÷ height, then force = pressure × area.", profile={"answer": "whole number"}, gen=q08, orig="450")

# ---------------- Q09 order standard form ----------------
def q09():
    out = []
    for nums in [[("4.83", 3), ("48.3", -2), ("0.00483", 0), ("483", 2)], [("2.05", -3), ("20.5", 4), ("0.0205", 0), ("205", -1)], [("9.1", 2), ("91", -3), ("0.91", 0), ("910", -5)]]:
        vals = [(F(a) * F(10) ** e, a, e) for a, e in nums]; assert len({v for v, *_ in vals}) == 4
        disp = lambda a, e: a if e == 0 else f"{a} × 10^{str(e).replace('-', '−')}"
        order = ", ".join(disp(a, e) for v, a, e in sorted(vals))
        out.append(sh("new numbers", "Write these numbers in order of size.\nStart with the smallest number.\n\n" + "     ".join(disp(a, e) for a, e in nums) + tot(9, 2), order,
          ms(("B2", "cao", "Accept correct numbers in any form"), ("B1", "for correct conversions to same format, condoning one error, or for 3 numbers in the correct order (ignoring one), or for all 4 numbers listed in reverse order")),
          ["Write every number as an ordinary number (or in standard form)", "Compare and order"], ["Ordering by the first digits only", "Ignoring the sign of the power"], cw="Write"))
    return out
U["Q09_U01"] = dict(type="maths calculation (standard form)", method="Convert to the same form, then compare.", profile={"answer": "ordered list"}, gen=q09, orig="0.000672, 67.2 × 10^−4, 6.72 × 10^5, 672 × 10^4")

# ---------------- Q10 combine ratios ----------------
def q10():
    out = []
    for (p, q), (r, s) in [((3, 4), (2, 5)), ((4, 7), (5, 3)), ((5, 6), (4, 9))]:
        L = math.lcm(q, r); a, b, c = p * L // q, L, s * L // r; g = math.gcd(a, math.gcd(b, c)); a, b, c = a // g, b // g, c // g; assert (a, b, c) != (6, 15, 20)
        out.append(sh("new fractions", f"Given that a/b = {p}/{q} and b/c = {r}/{s}\n\nfind a : b : c" + tot(10, 3), f"{a} : {b} : {c}",
          ms(("P1", f"chooses a multiplier to equate the two fractions in terms of b", f"or (a : b =) {p} : {q} and (b : c =) {r} : {s}"), ("P1", f"puts into related terms ready for ratio eg (a : b =) {a} : {b} and (b : c =) {b} : {c}"), ("A1", f"for {a} : {b} : {c} oe")),
          [f"a : b = {p} : {q}, b : c = {r} : {s}", f"Make b the same: b = {b}", f"a : b : c = {a} : {b} : {c}"], ["Writing p : q : s without matching b", "Using b/c the wrong way round"], cw="Find"))
    return out
U["Q10_U01"] = dict(type="maths calculation (combining ratios)", method="Write both ratios with the same value of b.", profile={"answer": "three-part integer ratio"}, gen=q10, orig="6 : 15 : 20")

# ---------------- Q11 indices ----------------
def q11a():
    out = []
    for b, p, r in [(8, 6, 3), (16, 12, 4), (625, 4, 4)]:
        v = sp.root(b * 10 ** p, r); assert v.is_integer and v != 300
        out.append(sh("new root and power", f"(a) Find the value of {'∜' if r == 4 else '∛'}({b} × 10^{p})\n\n(2)", str(v),
          ms(("M1", f"for working out {'∜' if r == 4 else '∛'}{b} as {sp.root(b, r)} or {'∜' if r == 4 else '∛'}10^{p} as 10^{p//r}"), ("A1", f"for {v} or {sp.root(b, r)} × 10^{p//r}")),
          [f"{'∜' if r == 4 else '∛'}{b} = {sp.root(b, r)}", f"{'∜' if r == 4 else '∛'}10^{p} = 10^{p//r}", f"= {v}"], [f"Dividing the power by {r} wrongly", f"Dividing {b} by {r}"], cw="Find"))
    return out
def q11b():
    out = []
    for b, r in [(81, 2), (125, 3), (36, 2)]:
        v = F(1, int(sp.root(b, r))); assert v != F(1, 8)
        out.append(sh("new base and index", f"(b) Find the value of {b}^(−1/{r})\n\n(2)", fs(v),
          ms(("M1", f"for showing a {'square' if r == 2 else 'cube'} root of {b} as {int(sp.root(b, r))} or recognition of the reciprocal"), ("A1", "oe")),
          [f"{b}^(1/{r}) = {int(sp.root(b, r))}", f"Negative power: reciprocal = {fs(v)}"], [f"Giving −{int(sp.root(b, r))}", f"Dividing {b} by −{r}"], cw="Find"))
    return out
def q11c():
    out = []
    for b, k, top, sh_ in [(2, 3, 1, -1), (5, 2, 1, 1), (3, 3, 2, -1)]:
        e = top * n - k * (n + sh_); ans = f"{b}^({es(e)})"; assert sp.simplify(sp.Integer(b) ** (top*n) / sp.Integer(b**k) ** (n + sh_) - sp.Integer(b) ** e) == 0 and ans != "3^(2 − n)"
        out.append(sh("new base and powers", f"(c) Write {b}^{'' if top == 1 else top}n / {b**k}^(n {'+' if sh_ > 0 else '−'} 1) as a power of {b}\n\n(2)".replace("^n", "^n").replace(f"{b}^n", f"{b}^n"), ans,
          ms(("M1", f"for {b**k}^(n {'+' if sh_ > 0 else '−'} 1) = {b}^({k}(n {'+' if sh_ > 0 else '−'} 1)) or {b}^({es(k*(n+sh_))})"), ("A1", f"for {ans} oe")),
          [f"{b**k} = {b}^{k}", f"{b**k}^(n {'+' if sh_ > 0 else '−'} 1) = {b}^({es(k*(n+sh_))})", f"Subtract the powers: {es(e)}"], ["Not multiplying the bracket by the power", "Sign error subtracting the powers"], cw="Write"))
    return out
U["Q11_U01"] = dict(type="maths calculation (roots of powers of 10)", method="Root the number and divide the power of 10.", profile={"answer": "whole number"}, gen=q11a, orig="300")
U["Q11_U02"] = dict(type="maths calculation (negative fractional indices)", method="Root, then reciprocal.", profile={"answer": "unit fraction"}, gen=q11b, orig="1/8")
U["Q11_U03"] = dict(type="algebra (index laws)", method="Write both as powers of the same base and subtract the powers.", profile={"answer": "power with an expression in n"}, gen=q11c, orig="3^(2 − n)")

# ---------------- Q12 cumulative frequency and claim ----------------
Q12 = [(80, [4, 12, 18, 26, 12, 8], 55, 380), (40, [2, 6, 10, 12, 6, 4], 25, 330), (120, [10, 20, 30, 35, 15, 10], 60, 380)]
def q12_d(i):
    N, fr, pc, V = Q12[i]; assert sum(fr) == N
    cf = [sum(fr[:j + 1]) for j in range(6)]; ub = [250 + 50 * j for j in range(6)]
    j = (V - 200) // 50; rd = (cf[j - 1] if j else 0) + F(V - (200 + 50 * j), 50) * fr[j]
    rows = "\n".join(f"| {200+50*j} < w ≤ {250+50*j} | {f} |" for j, f in enumerate(fr))
    return N, fr, pc, V, cf, ub, rd, f"The table gives information about the weekly wages of {N} people.\n\n| Wage (£w) | Frequency |\n{rows}\n\n"
def q12a():
    out = []
    for i in range(3):
        N, fr, pc, V, cf, ub, rd, s = q12_d(i)
        out.append(sh("new table", s + "(a) Complete the cumulative frequency table.\n\n(1)", ", ".join(map(str, cf)), ms(("B1", "cao")), ["Running totals of the frequencies"], ["Repeating the frequencies"], cw="Complete"))
    return out
def q12b():
    out = []
    for i in range(3):
        N, fr, pc, V, cf, ub, rd, s = q12_d(i)
        out.append(sh("new table", s + "Cumulative frequencies: " + ", ".join(f"w ≤ {u}: {c}" for u, c in zip(ub, cf)) + "\n\n(b) Draw a cumulative frequency graph for your completed table.\n\n(2)", "Points " + ", ".join(f"({u}, {c})" for u, c in zip(ub, cf)) + " (and (200, 0)) joined by a curve or line segments",
          ms(("M1", "for 5 or 6 of their points plotted correctly from a cf table"), ("A1", "for a fully correct graph", "Accept a smooth curve or line segments"), ("SC B1", "if 5 or 6 of their points plotted not at end but consistent within each interval and joined")),
          ["Plot at the upper class bounds", "Join with a curve or line segments"], ["Plotting at midpoints", "Plotting frequencies"], cw="Draw"))
    return out
def q12c():
    out = []
    for i in range(3):
        N, fr, pc, V, cf, ub, rd, s = q12_d(i); need = F(pc, 100) * N; assert rd - need >= 2
        out.append(sh("new table and claim (this time the claim is correct)", s + "Cumulative frequency graph through " + ", ".join(f"({u}, {c})" for u, c in zip(ub, cf)) + " (line segments)\n\n" + f"Juan says\n\"More than {pc}% of this group of people have a weekly wage of £{V} or less.\"\n\n(c) Is Juan correct?\nYou must show how you get your answer.\n\n(3)",
          f"Yes: about {dec(rd)} people earn £{V} or less, more than {pc}% of {N} (= {dec(need)})",
          ms(("M1", f"for {pc} ÷ 100 × {N} (= {dec(need)}) oe or reading value from graph at wage = {V} (= {dec(rd)})", "ft from a cum freq graph"), ("M1", f"for \"{dec(rd)}\" ÷ {N} × 100 (= {dec(rd/N*100)}%) or for {pc} ÷ 100 × {N} (= {dec(need)}) and the reading"),
             ("C1", f"ft for correct decision and correct figures, eg Yes with {dec(rd)} and {dec(need)} or with {dec(rd/N*100)}%")),
          [f"Read the graph at £{V}: about {dec(rd)} people", f"{pc}% of {N} = {dec(need)}", f"{dec(rd)} > {dec(need)}, so yes"], ["Reading the wrong axis", "Comparing the wage with the percentage directly"], cw="Is ... correct"))
    return out
U["Q12_U01"] = dict(type="statistics (cumulative frequency)", method="Running totals.", profile={"answer": "whole numbers"}, gen=q12a, orig="5, 15, 35, 55, 70, 80")
U["Q12_U02"] = dict(type="statistics (cumulative frequency)", method="Plot at upper bounds and join.", profile={"answer": "graph"}, gen=q12b, orig="cf graph")
U["Q12_U03"] = dict(type="statistics (cumulative frequency, testing a claim)", method="Read the graph at the value and compare with the percentage of the total.", profile={"answer": "Yes/No with figures (flipped)"}, gen=q12c, orig="No")

# ---------------- Q13 density of a mixture ----------------
def q13():
    out = []
    for dA, mA, dB, vB in [(60, 1200, 240, 30), (80, 2400, 350, 20), (50, 1500, 270, 10)]:
        vA = F(mA, dA); mB = dB * vB; dC = (mA + mB) / (vA + vB); assert vA.denominator == 1 and dC.denominator == 1 and dC != 196
        out.append(sh("new densities, mass and volume", f"Liquid A and liquid B are mixed to make liquid C.\n\nLiquid A has a density of {dA} kg/m³\nLiquid A has a mass of {mA} kg\n\nLiquid B has a density of {dB} kg/m³\nLiquid B has a volume of {vB} m³\n\nWork out the density of liquid C.\n\n____ kg/m³" + tot(13, 3), str(dC),
          ms(("P1", f"for vol A = {mA} ÷ {dA} (= {vA}) or for mass B = {dB} × {vB} (= {mB})"), ("P1", f"for density C = ({mA} + \"{mB}\") ÷ (\"{vA}\" + {vB})"), ("A1", "cao", f"An answer of {(dA+dB)//2 if (dA+dB)%2==0 else dec(F(dA+dB,2))} or {dA+dB} from adding or averaging the densities gets no marks")),
          [f"Volume of A = {mA} ÷ {dA} = {vA} m³", f"Mass of B = {dB} × {vB} = {mB} kg", f"Density of C = {mA + mB} ÷ {vA + vB} = {dC} kg/m³"], ["Averaging the two densities", "Multiplying instead of dividing for the volume of A"], cw="Work out"))
    return out
U["Q13_U01"] = dict(type="maths calculation (density of a mixture)", method="Total mass ÷ total volume.", profile={"answer": "whole number"}, gen=q13, orig="196")

# ---------------- Q14 probability exactly one win ----------------
def q14():
    out = []
    for nm, o, w, d in [("Ravi", "Ellen", F(4, 10), F(2, 10)), ("Zoe", "Liam", F(2, 10), F(3, 10)), ("Tara", "Ben", F(35, 100), F(15, 100))]:
        v = 2 * w * (1 - w); assert v != F(42, 100)
        out.append(sh("new probabilities", f"{nm} plays two games against {o}.\nIn each game, {nm} could win, draw or lose.\n\nIn each game they play,\nthe probability that {nm} will win against {o} is {dec(w)}\nthe probability that {nm} will draw against {o} is {dec(d)}\n\nWork out the probability that {nm} will win exactly one of the two games against {o}.\n\n____" + tot(14, 3), dec(v),
          ms(("P1", f"for appropriate multiplication eg {dec(w)} × {dec(1-w)} (= {dec(w*(1-w))}) or {dec(w)} × {dec(d)} or {dec(w)} × {dec(1-w-d)}"), ("P1", f"(dep) for complete process eg {dec(w)} × {dec(1-w)} + {dec(1-w)} × {dec(w)}"), ("A1", "oe", f"Acceptable equivalents are {dec(v*100)}%")),
          [f"P(not win) = 1 − {dec(w)} = {dec(1-w)} (draw or lose)", f"Win then not win, or not win then win: 2 × {dec(w)} × {dec(1-w)}", f"= {dec(v)}"], [f"Using the lose probability only ({dec(1-w-d)}) for 'not win'", "Only counting one order"], cw="Work out"))
    return out
U["Q14_U01"] = dict(type="statistics (combined probability)", method="P(win)×P(not win) for each order, added.", profile={"answer": "decimal probability"}, gen=q14, orig="0.42")

# ---------------- Q15 perpendicular line ----------------
def q15():
    out = []
    for mm, c, (px, py) in [(2, 1, (6, 1)), (4, -3, (8, -1)), (5, 2, (10, 3))]:
        mp = F(-1, mm); k = py - mp * px; ans = f"y = −(1/{mm})x {'+' if k > 0 else '−'} {fs(abs(k))}"; assert k.denominator == 1 and ans != "y = −(1/3)x + 8"
        out.append(sh("new line and point", f"The straight line L1 has equation y = {mm}x {'+' if c > 0 else '−'} {abs(c)}\nThe straight line L2 is perpendicular to L1 and passes through the point ({px}, {py})\n\nFind an equation of line L2\n\n____" + tot(15, 3), ans,
          ms(("M1", f"for a method for finding the gradient of L2 eg use of −1/m or −1/{mm}"), ("M1", f"(dep) for substitution of ({px}, {py}) into y = \"−1/{mm}\"x + c"), ("A1", f"for {ans} oe", f"y − {py} = −(1/{mm})(x − {px}) gets M2A1")),
          [f"Gradient of L1 = {mm}, so gradient of L2 = −1/{mm}", f"{py} = −(1/{mm}) × {px} + c, so c = {k}", ans], [f"Using gradient {mm} or −{mm}", "Substituting x and y the wrong way round"], cw="Find"))
    return out
U["Q15_U01"] = dict(type="algebra (perpendicular lines)", method="Negative reciprocal gradient, then substitute the point.", profile={"answer": "y = −(1/m)x + c, c integer"}, gen=q15, orig="y = −(1/3)x + 8")

# ---------------- Q16 capture recapture ----------------
def q16():
    out = []
    for nm, an, m1, c2, mk in [("Owen", "fish in a pond", 60, 80, 12), ("Grace", "ladybirds in a garden", 45, 100, 15), ("Nadia", "newts in a lake", 75, 120, 18)]:
        est = F(m1 * c2, mk); assert est.denominator == 1 and est != 540
        out.append(sh("new animals and numbers", f"{nm} wants to find an estimate for the number of {an}.\nOn Monday {nm} catches {m1} of them.\n{nm} puts a mark on each one and returns them.\nOn Tuesday {nm} catches {c2} of them.\n{mk} of these have been marked.\n\n(a) Work out an estimate for the total number of {an}.\n\n(3)", str(est),
          ms(("P1", f"for {c2}/{mk} (= {dec(F(c2,mk)) if F(c2,mk).denominator in (1,2,4,5) else fs(F(c2,mk))}) or {mk}/{c2} or {m1}/{mk} or {mk}/{m1}"), ("P1", f"for {mk}/{c2} = {m1}/N or {m1} × {c2} ÷ {mk} oe"), ("A1", "cao")),
          [f"Fraction marked on Tuesday = {mk}/{c2}", f"So {m1} is {mk}/{c2} of the total", f"N = {m1} × {c2} ÷ {mk} = {est}"], [f"Adding {m1} + {c2}", "Dividing the wrong way"], cw="Work out"))
    return out
U["Q16_U01"] = dict(type="statistics (capture-recapture)", method="N = first sample × second sample ÷ number marked in second sample.", profile={"answer": "whole number"}, gen=q16, orig="540")

# ---------------- Q17 change the subject ----------------
def q17():
    out = []
    f, d = sp.symbols('f d')
    for k, a, s1, b in [(2, 3, -1, 5), (4, 1, 1, -2), (5, 2, -1, -3)]:   # d = k(a + s1 f)/(f + b)
        sol = sp.solve(sp.Eq(d, k * (a + s1 * f) / (f + b)), f)[0]; nu, de = sp.fraction(sp.together(sol))
        if sp.Poly(de, d).LC() < 0: nu, de = -nu, -de
        ans = f"f = ({es(nu)})/({es(de)})"; assert ans != "f = (4d + 3)/(d + 3)"
        out.append(sh("new formula", f"Make f the subject of the formula d = {k}({a} {'+' if s1 > 0 else '−'} f)/(f {'+' if b > 0 else '−'} {abs(b)})" + tot(17, 4), ans,
          ms(("M1", f"for clearing the fraction eg d(f {'+' if b > 0 else '−'} {abs(b)}) = {k}({a} {'+' if s1 > 0 else '−'} f)", "Condone error in expansion of RHS for this mark"), ("M1", "(dep M1) for isolating f terms in a correct equation"), ("M1", "(dep on two terms in f) for factorising"), ("A1", "oe")),
          [f"d(f {'+' if b > 0 else '−'} {abs(b)}) = {k}({a} {'+' if s1 > 0 else '−'} f)", "Expand and collect the f terms on one side", "Factorise out f and divide"], ["Not expanding both sides", "Sign errors moving terms", "Not factorising f"], cw="Make"))
    return out
U["Q17_U01"] = dict(type="algebra (rearranging formulae, subject twice)", method="Clear the fraction, collect f terms, factorise and divide.", profile={"answer": "algebraic fraction"}, gen=q17, orig="f = (4d + 3)/(d + 3)")

# ---------------- Q18 proportion percentage ----------------
def q18():
    out = []
    for rel, pc, fn in [("x is proportional to √y", 21, lambda m: sp.sqrt(m)), ("x is proportional to √y", 96, lambda m: sp.sqrt(m)), ("x is proportional to y²", 30, lambda m: m ** 2)]:
        mult = sp.nsimplify(fn(sp.Rational(100 + pc, 100))); inc = (mult - 1) * 100; assert inc.is_rational and inc != 20
        out.append(sh("new percentage" + (" and power" if "²" in rel else ""), f"{rel} where y > 0\ny is increased by {pc}%\n\nWork out the percentage increase in x.\n\n____%" + tot(18, 3), dec(F(str(inc))),
          ms(("P1", f"for a statement of proportionality eg x = k{'√y' if '√' in rel else 'y²'} or {dec(F(100+pc,100))} oe"), ("P1", f"for using {dec(F(100+pc,100))} as multiplier eg {'√' if '√' in rel else ''}{dec(F(100+pc,100))}{'²' if '²' in rel else ''} or {dec(F(str(mult)))} oe"), ("A1", "cao")),
          [f"New y = {dec(F(100+pc,100))}y", f"New x = k{'√' if '√' in rel else '('}{dec(F(100+pc,100))}y{'' if '√' in rel else ')²'} = {dec(F(str(mult)))} × old x", f"Increase = {dec(F(str(inc)))}%"], [f"Giving {pc}%", "Halving the percentage instead of square rooting the multiplier"], cw="Work out"))
    return out
U["Q18_U01"] = dict(type="algebra (proportion with multipliers)", method="Apply the multiplier to y inside the proportion and read off the new multiplier for x.", profile={"answer": "whole-number percentage"}, gen=q18, orig="20")

# ---------------- Q19 functions ----------------
Q19 = [(20, (2, 3, -1), 4, 16, 3), (18, (4, 1, 3), 2, 36, 15), (30, (5, 2, -3), 6, 100, 10)]
def q19_stem(i):
    k, (m, a, c), ga, gfx, gi = Q19[i]
    return k, m, a, c, ga, gfx, gi, f"f and g are functions such that\n\nf(x) = {k}/√x and g(x) = {m}({'' if a == 1 else a}x {'+' if c > 0 else '−'} {abs(c)})\n\n"
def g_(m, a, c, v): return m * (a * v + c)
def q19a():
    out = []
    for i in range(3):
        k, m, a, c, ga, gfx, gi, s = q19_stem(i); v = g_(m, a, c, ga); assert v != 33
        out.append(sh("new functions", s + f"(a) Find g({ga})\n\n(1)", str(v), ms(("B1", "cao")), [f"g({ga}) = {m}({a} × {ga} {'+' if c > 0 else '−'} {abs(c)}) = {v}"], ["Multiplying only the first term by " + str(m)], cw="Find"))
    return out
def q19b():
    out = []
    for i in range(3):
        k, m, a, c, ga, gfx, gi, s = q19_stem(i); fv = F(k) / int(math.isqrt(gfx)); assert fv.denominator == 1; v = g_(m, a, c, fv); assert v != 27
        out.append(sh("new functions", s + f"(b) Find gf({gfx})\n\n(2)", str(v), ms(("M1", f"for f({gfx}) = {k} ÷ √{gfx} (= {fv}) and a clear intention to find g(\"{fv}\")"), ("A1", "cao")),
          [f"f({gfx}) = {k} ÷ {math.isqrt(gfx)} = {fv}", f"g({fv}) = {v}"], ["Working out fg instead of gf", f"Using {gfx} instead of √{gfx}"], cw="Find"))
    return out
def q19c():
    out = []
    for i in range(3):
        k, m, a, c, ga, gfx, gi, s = q19_stem(i); v = (F(gi, m) - c) / a; assert v.denominator > 1 and v > 0 and v != F(1, 2)
        out.append(sh("new functions", s + f"(c) Find g⁻¹({gi})\n\n(2)", fs(v), ms(("M1", f"for g⁻¹ as (x/{m} {'−' if c > 0 else '+'} {abs(c)})/{a} oe or for starting to solve {m}({a}x {'+' if c > 0 else '−'} {abs(c)}) = {gi}"), ("A1", f"for {fs(v)} oe")),
          [f"Solve {m}({'' if a == 1 else a}x {'+' if c > 0 else '−'} {abs(c)}) = {gi}", f"{'' if a == 1 else a}x {'+' if c > 0 else '−'} {abs(c)} = {fs(F(gi, m))}", f"x = {fs(v)}"], ["Working out g(" + str(gi) + ") instead", "Giving 1/g(" + str(gi) + ")"], cw="Find"))
    return out
U["Q19_U01"] = dict(type="algebra (functions)", method="Substitute into g.", profile={"answer": "whole number"}, gen=q19a, orig="33")
U["Q19_U02"] = dict(type="algebra (composite functions)", method="Work out f first, then g of the result.", profile={"answer": "whole number"}, gen=q19b, orig="27")
U["Q19_U03"] = dict(type="algebra (inverse functions)", method="Solve g(x) = value.", profile={"answer": "proper fraction"}, gen=q19c, orig="1/2")

# ---------------- Q20 surds show-that ----------------
def q20():
    out = []
    for s, k, m, p, q in [(3, 2, 1, 4, 6), (2, 8, 1, 4, 2), (3, 12, 1, 6, 3)]:
        rs = sp.sqrt(s); e = sp.expand(sp.radsimp((sp.sqrt(s * k * k) - m * rs) / (p * rs - q))); c1 = e.coeff(rs); c0 = sp.expand(e - c1 * rs)
        assert c0.is_integer and sp.numer(c1) == 1 and (c0, s, sp.denom(c1)) != (1, 5, 5)
        num_expand = sp.expand((sp.sqrt(s*k*k) - m*rs) * (p*rs + q)); den = p*p*s - q*q
        out.append(sh("new surds", f"Show that (√{s*k*k} − {'' if m == 1 else m}√{s})/({p}√{s} − {q}) can be written in the form a + √{s}/b where a and b are integers." + tot(20, 4), f"{c0} + √{s}/{sp.denom(c1)}",
          ms(("P1", f"for writing √{s*k*k} as {k}√{s}", "may be seen later in the process"), ("P1", f"for process to rationalise the denominator eg × ({p}√{s} + {q})/({p}√{s} + {q})"), ("P1", f"(dep on previous P1) for expanding terms eg ({str(num_expand).replace('sqrt(', '√(')})/{den}"), ("A1", f"for {c0} + √{s}/{sp.denom(c1)}", f"Accept written as a = {c0}, b = {sp.denom(c1)}")),
          [f"√{s*k*k} = {k}√{s}, so the numerator is {k - m}√{s}", f"Multiply top and bottom by {p}√{s} + {q}", f"Denominator: {p*p*s} − {q*q} = {den}", f"Simplify to {c0} + √{s}/{sp.denom(c1)}"], ["Multiplying by the same bracket instead of the conjugate", "Not simplifying the surd first", "Errors expanding the brackets"], cw="Show that"))
    return out
U["Q20_U01"] = dict(type="maths calculation show-that (surds, rationalising)", method="Simplify the surd, multiply by the conjugate, expand and simplify.", profile={"answer": "a + √s/b"}, gen=q20, orig="1 + √5/5")

# ---------------- Q21 vector proof ----------------
def q21():
    out = []
    for (p1, p2), (q1, q2), tri in [((1, 2), (2, 1), ("DEF", "F", "D", "E")), ((1, 3), (3, 1), ("DEF", "F", "D", "E")), ((2, 3), (3, 2), ("OAB", "O", "A", "B"))]:
        T, Fv, Dv, Ev = tri; k = F(p1, p1 + p2); kq = F(q1, q1 + q2)
        # F origin, D = a, E = b. P on F->D with FP:PD = p1:p2 ; Q on D->E with DQ:QE = q1:q2
        Pa = k; Qa, Qb = 1 - kq, kq; PQa, PQb = Qa - Pa, Qb; assert PQa == 0 and PQb != F(1, 2)
        out.append(sh("new ratios" if T == "DEF" else "new triangle and ratios", f"{T} is a triangle.\nP is the point on {Fv}{Dv} such that {Fv}P : P{Dv} = {p1} : {p2}\nQ is the point on {Dv}{Ev} such that {Dv}Q : Q{Ev} = {q1} : {q2}\n\n{Fv}{Dv} = a and {Fv}{Ev} = b (vectors)\n\nUse a vector method to prove that PQ is parallel to {Fv}{Ev}." + tot(21, 4), f"PQ = {co(PQb)}b, a multiple of b = {Fv}{Ev}, so PQ is parallel to {Fv}{Ev}",
          ms(("M1", f"for {Dv}Q = {fs(kq)}(b − a) oe or {Ev}Q = {fs(1-kq)}(a − b) oe"), ("M1", f"for PQ = {co(1-k)}a + {Dv}Q or {co(1-k)}a + {fs(kq)}(b − a) oe"), ("B1", f"for PQ = {co(PQb)}b"), ("C1", f"for complete proof with statement, eg {Fv}{Ev} is a multiple of PQ or b = {fs(1/PQb)}({co(PQb)}b)")),
          [f"{Dv}{Ev} = b − a, so {Dv}Q = {fs(kq)}(b − a)", f"P{Dv} = {co(1-k)}a", f"PQ = {co(1-k)}a + {fs(kq)}(b − a) = {co(PQb)}b", f"PQ is a multiple of b, so PQ is parallel to {Fv}{Ev}"], ["Using a − b for DE", "Not concluding with the multiple statement", "Using the wrong fraction of the side"], cw="Prove"))
    return out
U["Q21_U01"] = dict(type="geometry (vector proof)", method="Write PQ in terms of a and b and show it is a multiple of FE.", profile={"answer": "proof"}, gen=q21, orig="PQ = ½b")

# ---------------- Q22 sector areas ----------------
def q22():
    out = []
    for th, a, b, c, d, e in [(45, 5, 1, 2, 3, 3), (60, 6, 4, -1, 2, 2), (90, 5, 1, 2, 4, 2)]:
        eq = sp.Rational(th, 360) * ((a*x + c)**2 - (b*x + c)**2) - sp.Rational(1, 4) * (d - e*x)**2
        sols = sp.solve(eq, x); ok = [v for v in sols if v > 0 and b*v + c > 0 and d - e*v > 0]; assert len(ok) == 1 and ok[0] != sp.Rational(1, 2)
        v = ok[0]; quad = sp.Poly(sp.expand(eq * 1440), x); co_ = [int(t) for t in quad.all_coeffs()]; g = math.gcd(*co_); co_ = [t // g for t in co_]
        if co_[0] < 0: co_ = [-t for t in co_]
        qs = f"{co_[0]}x² {'+' if co_[1] >= 0 else '−'} {abs(co_[1])}x {'+' if co_[2] >= 0 else '−'} {abs(co_[2])} = 0"
        R = f"({a}x {'+' if c > 0 else '−'} {abs(c)})"; r_ = f"({'' if b == 1 else b}x {'+' if c > 0 else '−'} {abs(c)})"; D = f"({d} − {'' if e == 1 else e}x)"
        out.append(sh("new radii, angle and circle", f"The diagram shows two shaded shapes, A and B.\n\nShape A is formed by removing a sector of a circle with radius {r_} cm from a sector of the circle with radius {R} cm. Both sectors have angle {th}° and the same centre.\nShape B is a circle of diameter {D} cm.\n\nThe area of shape A is equal to the area of shape B.\n\nFind the value of x.\nYou must show all your working." + tot(22, 5), fs(F(str(v))),
          ms(("P1", f"derive an algebraic expression for the area of A eg {th}/360 × π[{R}² − {r_}²]"), ("P1", "expand and simplify for either area A or area B"), ("P1", f"(dep P2) equate and rearrange into a quadratic eqn eg {qs}"), ("P1", "(dep P3) factorise or use the formula"),
             ("A1", f"oe", f"Accept only the single value of {fs(F(str(v)))}; award 0 marks for a correct answer with no supportive working")),
          [f"Area A = {th}/360 × π({R}² − {r_}²)", f"Area B = π × ({D}/2)²", f"Equate, cancel π and rearrange: {qs}", f"Solve and reject the value that gives a negative length: x = {fs(F(str(v)))}"], ["Using the diameter as the radius for B", "Forgetting the sector fraction", "Keeping the negative root"],
          figures=[{"type": "geometry_diagram", "caption": "Diagram NOT accurately drawn", "description": f"shape A: part of a ring between radii {r_} and {R} with angle {th}°; shape B: circle of diameter {D}"}], cw="Find"))
    return out
U["Q22_U01"] = dict(type="algebra (forming and solving a quadratic from areas)", method="Write both areas, equate, form a quadratic, solve and reject the invalid root.", profile={"answer": "positive fraction"}, gen=q22, orig="0.5")

# ---------------- Q23 ratios to fraction ----------------
def q23():
    out = []
    for (b, w), (c, t) in [((4, 5), (3, 5)), ((5, 7), (1, 3)), ((2, 7), (3, 5))]:
        v = F(b, b + w) / F(t, c + t); assert v != F(27, 56) and v < 1
        out.append(sh("new ratios", f"There are four types of cards in a game.\nEach card has a black circle or a white circle or a black triangle or a white triangle.\n\nnumber of cards with a black shape : number of cards with a white shape = {b} : {w}\nnumber of cards with a circle : number of cards with a triangle = {c} : {t}\n\nExpress the total number of cards with a black shape as a fraction of the total number of cards with a triangle." + tot(23, 3), fs(v),
          ms(("P1", f"for {b}/{b+w} and {t}/{c+t}", f"or uses a total of {math.lcm(b+w, c+t)} cards"), ("P1", f"for process shown to divide fractions {b}/{b+w} ÷ {t}/{c+t}"), ("A1", f"for {fs(v)} or any other equivalent fraction", f"Answer of {fs(v).replace('/', ' : ')} gets P2A0")),
          [f"Black = {b}/{b+w} of all cards", f"Triangle = {t}/{c+t} of all cards", f"{b}/{b+w} ÷ {t}/{c+t} = {fs(v)}"], ["Multiplying the fractions", "Giving a ratio instead of a fraction", "Using white instead of black"], cw="Express"))
    return out
U["Q23_U01"] = dict(type="maths reasoning (ratio and fractions)", method="Write each as a fraction of the total and divide.", profile={"answer": "proper fraction"}, gen=q23, orig="27/56")
