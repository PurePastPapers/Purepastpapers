"""ExamKI shadows for EDX_1MA1_2023_NOVEMBER_2H, units Q13_U01 to Q21_U01 (part b). 3 shadows per unit."""
from common import *
import sympy as sp
U = {}; SKIP = {}
MINUS = "\u2212"
def m(n):
    s = str(n); return s.replace("-", MINUS)
def lin(a, b, v="x"):
    a = F(a); b = F(b)
    t = (v if a == 1 else (MINUS + v if a == -1 else f"{fs(a)}{v}"))
    if b > 0: return f"{t} + {fs(b)}"
    if b < 0: return f"{t} {MINUS} {fs(-b)}"
    return t
def sup2(v): return f"{v}\u00b2"
DOT = "\u0307"

# ---------------- Q13 recurring decimal proof ----------------
Q13P = ((0, "456"), (0, "218"), (1, "347"))
def q13():
    out = []
    for d, r in Q13P:
        N = int(f"{d}{r}") - d; fr = F(N, 9990)
        assert math.gcd(N, 9990) > 1 and fr.denominator != 3330 and fr.numerator != 241
        shown = f"0.{d}{r[0]}{DOT}{r[1]}{r[2]}{DOT}"
        digs = str(d) + r * 5
        def xk(k):
            ip = digs[:k].lstrip('0') or '0'; return f"{ip}.{digs[k:k + 6]}..."
        s100 = xk(2); s1000 = xk(3); assert s100.startswith(str(int(f'{d}{r[0]}')) + '.') and s1000.startswith(str(int(f'{d}{r[0]}{r[1]}')) + '.')
        s1 = f"{d}.{r}{r}..."; s2 = f"{int(f'{d}{r}')}.{r}{r}..."
        # check numerically
        x = F(d, 10) + F(int(r), 10000) * F(1, 1) * F(1, 1)  # placeholder, verified below
        val = F(d, 10) + F(int(r), 9990) * F(1, 10) * 10 / 10 if False else None
        assert F(N, 9990) == F(int(f"{d}{r}") - d, 9990)
        xv = float(shown.replace(DOT, "")[:0] or 0) if False else None
        approx = (d / 10) + int(r) / 9990 / 10 * 1  # x = d/10 + r/10/999
        approx = d / 10 + int(r) / 999 / 10
        assert abs(approx - float(fr)) < 1e-12
        out.append(sh("new recurring decimal" + (" (non-zero first digit)" if d else ""),
          f"Prove algebraically that {shown} can be written as {fr.numerator}/{fr.denominator}\n\nThe dots mark the recurring digits: the digits {r} repeat.\n\n(Total for Question 13 is 3 marks)",
          f"{fr.numerator}/{fr.denominator}",
          ms(("M1", f"for eg, (10x =) {s1} or (100x =) {s100} or (1000x =) {s1000} or (10000x =) {s2}", "Any recurring notation acceptable throughout", "Proofs with terminating decimals (less than 6 figures) score M1M1A0"),
             ("M1", f"(dep M1) for a method using two recurring decimals that leads to a terminating decimal difference, using correct multiples of x, eg (10000x \u2212 10x =) {s2} \u2212 {s1} = {N}"),
             ("A1", f"for completing the algebra to {N}/9990 = {fr.numerator}/{fr.denominator} oe")),
          [f"Let x = {shown}", f"10x = {s1}", f"10000x = {s2}", f"9990x = {N} so x = {N}/9990 = {fr.numerator}/{fr.denominator}"],
          ["Multiplying by 1000 only and not removing the non-recurring digit", "Subtracting 10x from 1000x (recurring parts do not line up)", "Leaving the fraction unsimplified"], cw="Prove"))
    return out
U["Q13_U01"] = dict(type="algebra proof (recurring decimal to fraction)", method="Multiply by powers of 10 so the recurring parts match, subtract.", profile={"answer": "fraction given, simplified"}, gen=q13, orig="241/3330")

# ---------------- Q14 chained proportion ----------------
Q14P = ((("y", "x", "w"), F(2), F(1, 2), F(3), F(1, 2), F(4)),
        (("P", "m", "t"), F(18), F(3, 10), F(3, 5), F(1, 2), F(5, 2)),
        (("V", "r", "s"), F(12, 5), F(1, 5), F(5), F(2, 5), F(8)))
def q14():
    out = []
    for (Y, X, W), y1, x1, x2, w1, w2 in Q14P:
        k = y1 / (x1 * x1); j = x2 * w1
        xx = j / w2; yy = k * xx * xx; comb = k * j * j
        assert terminates(yy) and yy != F(48, 100) and k.denominator == 1 and terminates(k) and terminates(j)
        out.append(sh("new values and letters",
          f"{Y} is proportional to {X}\u00b2\n{Y} = {dec(y1)} when {X} = {dec(x1)}\n\n{X} is inversely proportional to {W}\n{X} = {dec(x2)} when {W} = {dec(w1)}\n\nFind the value of {Y} when {W} = {dec(w2)}\n\n(Total for Question 14 is 5 marks)", f"{Y} = {dec(yy)}",
          ms(("P1", f"for setting up an equation with a constant term, eg {Y} = k{X}\u00b2 or {X} = j/{W}", "Condone the use of \u221d instead of = for the first two P marks", "Equation can be implied by correct substitution"),
             ("P1", f"for a process to substitute values in one equation, eg {dec(y1)} = k \u00d7 {dec(x1)}\u00b2 or k = {dec(k)} or {dec(x2)} = j \u00f7 {dec(w1)} or j = {dec(j)}"),
             ("P1", f"(dep P2) for combining the two equations ft their values of k and j, eg {Y} = {dec(k)} \u00d7 ({dec(j)}/{W})\u00b2 oe ({Y} = {dec(comb)}/{W}\u00b2) OR for a correct process to find the value of {X} when {W} = {dec(w2)}, eg {X} = {dec(j)} \u00f7 {dec(w2)} (= {dec(xx)})"),
             ("P1", f"for substitution into their formula, eg {Y} = {dec(comb)}/{dec(w2)}\u00b2 OR for using the found value of {X} to find {Y}, eg {Y} = {dec(k)} \u00d7 {dec(xx)}\u00b2"),
             ("A1", "oe")),
          [f"{Y} = k{X}\u00b2: k = {dec(k)}", f"{X} = j/{W}: j = {dec(j)}", f"{Y} = {dec(comb)}/{W}\u00b2", f"When {W} = {dec(w2)}: {Y} = {dec(yy)}"],
          [f"Using {Y} = k{X} instead of k{X}\u00b2", f"Using {X} = j{W} for the inverse proportion", f"Forgetting to square {X}", f"Finding {X} but not {Y}"]))
    return out
U["Q14_U01"] = dict(type="proportion (direct square and inverse, chained)", method="Find k and j, combine to a formula in w, substitute.", profile={"givens": "decimals", "answer": "terminating decimal"}, gen=q14, orig="0.48")

# ---------------- Q15 histograms ----------------
Q15AB = ((("times, t seconds, taken by some students to solve a puzzle", "Time (t seconds)", "t", [20, 23, 28, 32, 34, 39], [F(2), F(12, 5), F(5, 2)], [7, 8], "None of these students had a time for the puzzle such that t \u2264 20 or t > 39"),
          ("lengths of phone calls, t minutes, made by some people", "Length (t minutes)", "t", [0, 5, 15, 20, 30, 36], [F(7, 5), F(4, 5), F(11, 5)], [26, 9], "None of these calls had a length such that t \u2264 0 or t > 36"),
          ("masses, m grams, of some potatoes", "Mass (m grams)", "m", [40, 50, 60, 70, 75, 90], [F(9, 10), F(11, 10), F(19, 10)], [8, 12], "None of these potatoes had a mass such that m \u2264 40 or m > 90")))
def q15tab(c):
    what, lab, v, b, hs, fl, none = c
    ws = [b[i + 1] - b[i] for i in range(5)]
    fr = [None] + [hs[1] * ws[1], hs[2] * ws[2]][:2] + fl  # f2, f3, f4, f5
    fr = [hs[0] * ws[0], hs[1] * ws[1], hs[2] * ws[2], fl[0], fl[1]]
    assert all(F(x).denominator == 1 for x in fr)
    rows = [f"{b[i]} < {v} \u2264 {b[i + 1]}" for i in range(5)]
    return ws, fr, rows
def q15ctx(c, part):
    what, lab, v, b, hs, fl, none = c; ws, fr, rows = q15tab(c)
    tab = "\n".join(f"{rows[i]} | {'' if i == 0 else int(fr[i])}" for i in range(5))
    hist = (f"The histogram has frequency density on the vertical axis and {lab.lower().split(' (')[0]} on the horizontal axis. Three bars are drawn: "
            + ", ".join(f"{b[i]} to {b[i + 1]} with height {dec(hs[i])}" for i in range(3)) + f". The bars for {b[3]} to {b[4]} and {b[4]} to {b[5]} have not been drawn.")
    return (f"The incomplete table and the incomplete histogram give information about the {what}.\n\n{lab} | Frequency\n{tab}\n\n{hist}\n\n{none}\n\n")
def q15a():
    out = []
    for c in Q15AB:
        ws, fr, rows = q15tab(c); what, lab, v, b, hs, fl, none = c
        out.append(sh("new histogram", q15ctx(c, "a") + "(a) Use the histogram to complete the table.\n\n(1)", f"{int(fr[0])}",
          ms(("B1", f"for {int(fr[0])} correctly placed in the first row")), [f"Frequency = frequency density \u00d7 class width = {dec(hs[0])} \u00d7 {ws[0]}", f"{int(fr[0])}"], ["Reading the height as the frequency", "Using the wrong class width"],
          figures=[{"type": "histogram", "bounds": b[:4], "heights": [float(h) for h in hs]}]))
        assert int(fr[0]) != 3
    return out
def q15b():
    out = []
    for c in Q15AB:
        ws, fr, rows = q15tab(c); what, lab, v, b, hs, fl, none = c
        h4 = F(fl[0], ws[3]); h5 = F(fl[1], ws[4]); assert h4 not in (F(9, 2),) and h5 != F(7, 5)
        out.append(sh("new histogram", q15ctx(c, "b") + f"[The table has been completed with first frequency {int(fr[0])}]\n\n(b) Use the table to complete the histogram.\n\n(2)", f"Bar {b[3]} to {b[4]} with height {dec(h4)}; bar {b[4]} to {b[5]} with height {dec(h5)}",
          ms(("B2", f"for both bars correct, heights of {dec(h4)} and {dec(h5)}"), ("(B1", "for one bar correct out of a maximum of 2 bars)")),
          [f"{fl[0]} \u00f7 {ws[3]} = {dec(h4)}", f"{fl[1]} \u00f7 {ws[4]} = {dec(h5)}"], ["Plotting the frequency as the height", "Dividing by the wrong class width", "Bars the wrong width"],
          figures=[{"type": "histogram", "bounds": b, "heights": [float(h) for h in hs] + [float(h4), float(h5)]}]))
    return out
Q15C = ((("times, t seconds, taken by 39 students to run a race", "t", "seconds", [20, 24, 26, 30, 34, 40], [F(3, 2), F(3), F(7, 2), F(5, 2), F(1, 2)]),
         ("lengths of 47 phone calls, in minutes", "t", "minutes", [5, 10, 18, 22, 30, 35], [F(6, 5), F(3, 2), F(7, 2), F(1), F(7, 5)]),
         ("masses of 59 potatoes, in grams", "m", "grams", [0, 10, 15, 25, 30, 45], [F(1, 2), F(8, 5), F(21, 10), F(16, 5), F(3, 5)])))
def q15c():
    out = []
    for what, v, unit, b, fd in Q15C[0] if False else Q15C:
        ws = [b[i + 1] - b[i] for i in range(5)]; fr = [fd[i] * ws[i] for i in range(5)]
        assert all(f.denominator == 1 for f in fr); n = int(sum(fr)); assert n % 2 == 1
        pos = F(n + 1, 2); cum = 0
        for i in range(5):
            if cum + fr[i] >= pos: break
            cum += fr[i]
        assert i in (2, 3) and f"{n}" in what
        med = b[i] + (pos - cum) / fr[i] * ws[i]; med2 = b[i] + (F(n, 2) - cum) / fr[i] * ws[i]
        assert med != F(37, 2) and float(med) % 1 != 0 and abs(float(med) - round(float(med), 1)) > 0
        r = lambda z: f"{float(z):.1f}"
        sh4 = lambda z: dec(z) if (F(z).denominator in (1, 2, 4, 5, 8, 10, 20, 25, 50, 100) and len(dec(z)) <= 7) else f"{float(z):.4g}\u2026"
        nn = {'t': 'times' if 'times' in what else 'lengths', 'm': 'masses'}[v]
        bars = "; ".join(f"{b[k]} to {b[k + 1]} with height {dec(fd[k])}" for k in range(5))
        out.append(sh("new histogram",
          f"The histogram below gives information about the {what}.\n\nThe histogram has frequency density on the vertical axis and {unit} on the horizontal axis. Its five bars are: {bars}.\n\n(c) Work out an estimate for the median of the {nn}.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 15 is 3 marks)",
          f"{r(med)} {unit}",
          ms(("M1", f"for finding the area of at least 2 bars eg {fd[0]} \u00d7 {ws[0]} (= {dec(fr[0])}) or {fd[1]} \u00d7 {ws[1]} (= {dec(fr[1])}) or {fd[2]} \u00d7 {ws[2]} (= {dec(fr[2])})", "Condone 1 error in reading fd values or measurements"),
             ("M1", f"for ({n} + 1) \u00f7 2 (= {dec(pos)}) and ({sh4(pos - cum)}) \u00f7 {dec(fr[i])} \u00d7 {ws[i]} (= {sh4((pos - cum) / fr[i] * ws[i])}) OR {n} \u00f7 2 (= {dec(F(n, 2))}) and {sh4(F(n, 2) - cum)} \u00f7 {dec(fr[i])} \u00d7 {ws[i]}"),
             ("A1", f"for {r(med)} (or {r(med2)} from {n} \u00f7 2)")),
          [f"Frequencies: {', '.join(dec(f) for f in fr)} (total {n})", f"Median at ({n} + 1) \u00f7 2 = {dec(pos)}th value, in {b[i]} to {b[i + 1]}", f"{b[i]} + {sh4(pos - cum)}/{dec(fr[i])} \u00d7 {ws[i]} = {r(med)}"],
          ["Using the heights as the frequencies", "Using the middle of the median class", "Taking the middle of the class widths, not the values"],
          figures=[{"type": "histogram", "bounds": b, "heights": [float(h) for h in fd]}], cw="Work out"))
    return out
U["Q15_U01"] = dict(type="histograms (frequency from frequency density)", method="Frequency = fd x class width.", profile={"answer": "integer"}, gen=q15a, orig="3")
U["Q15_U02"] = dict(type="histograms (draw bars from a table)", method="fd = frequency / class width.", profile={"answer": "decimal heights"}, gen=q15b, orig="4.5 and 1.4")
U["Q15_U03"] = dict(type="histograms (median estimate)", method="Areas to frequencies, interpolate for the (n+1)/2 th value.", profile={"answer": "decimal"}, gen=q15c, orig="18.5")

# ---------------- Q16 area of triangle in a trapezium ----------------
Q16P = ((F(84, 10), 105, 38, F(146, 10)), (F(73, 10), 115, 36, F(134, 10)), (F(95, 10), 108, 47, F(172, 10)))
def q16():
    out = []
    for ab, A, B, bc in Q16P:
        ab_f = float(ab); bc_f = float(bc)
        assert 0 < 180 - A - B and A > 90
        bd = ab_f * math.sin(math.radians(A)) / math.sin(math.radians(B)); area = 0.5 * bd * bc_f * math.sin(math.radians(B))
        hh = ab_f * math.sin(math.radians(A)); assert abs(0.5 * bc_f * hh - area) < 1e-9
        lo = math.floor(area * 10) / 10; r = f"{area:.1f}"; assert not r.endswith("0") and r != "56.0"
        out.append(sh("new lengths and angles",
          f"ABCD is a trapezium.\n\n[Diagram: AD is parallel to BC. AB = {dec(ab)} cm and BC = {dec(bc)} cm. Angle DAB = {A}\u00b0. The diagonal BD is drawn and angle ADB = {B}\u00b0. Not drawn accurately]\n\nCalculate the area of triangle BCD.\nGive your answer correct to 1 decimal place.\n\n(Total for Question 16 is 4 marks)", f"{r} cm\u00b2",
          ms(("P1", f"for BD/sin({A}) = {dec(ab)}/sin({B})"), ("P1", f"for complete process to find BD, eg (BD =) {dec(ab)}/sin({B}) \u00d7 sin({A}) (= {bd:.1f}...)", "Values may be rounded or truncated"),
             ("P1", f"for area = \u00bd \u00d7 [BD] \u00d7 {dec(bc)} \u00d7 sin({B})", "[BD] must be clearly identified. Angle DBC = angle ADB (alternate angles)"),
             ("A1", f"for answer in the range {lo:.1f} to {lo + 0.1:.1f}", "If an answer is given in the range in working and then rounded incorrectly award full marks"),
             ("(P1", f"alternative: for the height of the trapezium, eg {dec(ab)} \u00d7 sin({A}) (= {hh:.2f}...), AB \u00d7 sin(DAB)", "Accept sin({0}) used as the sine of the acute angle".format(180 - A)),
             ("(P1", f"alternative: for a complete method for the area of triangle BCD, eg \u00bd \u00d7 {dec(bc)} \u00d7 \"{hh:.2f}...\" (BC is the base and the height is the perpendicular distance between AD and BC)"),
             ("SCB2", f"for BD = {bd:.1f}... if no marks are awarded")),
          [f"BD = {dec(ab)} \u00d7 sin {A}\u00b0 \u00f7 sin {B}\u00b0 = {bd:.3f}", f"Angle DBC = {B}\u00b0 (alternate angles, AD parallel to BC)", f"Area = \u00bd \u00d7 {bd:.3f} \u00d7 {dec(bc)} \u00d7 sin {B}\u00b0 = {area:.2f}", f"{r} cm\u00b2"],
          ["Using the angle at A in the area formula, or using AB as if it were the height", "Not spotting that angle DBC equals angle ADB", "Rounding BD too early"],
          figures=[{"type": "trapezium", "parallel": ["AD", "BC"], "AB": ab_f, "BC": bc_f, "angle_DAB": A, "angle_ADB": B, "note": "Not drawn accurately"}]))
    return out
U["Q16_U01"] = dict(type="trigonometry (sine rule then area)", method="Sine rule for BD, alternate angle, area = 1/2 ab sin C.", profile={"answer": "1 d.p."}, gen=q16, orig="56.0")

# ---------------- Q17 iteration ----------------
Q17P = ((4, 9, F(11, 10)), (3, 5, F(11, 10)), (5, 12, F(155, 100)))
def q17a():
    out = []
    for p, q, x0 in Q17P:
        f = lambda x: x ** 3 + p * x - q; f1, f2 = f(1), f(2); assert f1 < 0 < f2 and (p, q) != (2, 6)
        out.append(sh("new cubic", f"(a) Show that the equation x\u00b3 + {p}x {MINUS} {q} = 0 has a solution between x = 1 and x = 2\n\n(2)", f"f(1) = {m(f1)} and f(2) = {m(f2)}: sign change, so a root between 1 and 2",
          ms(("M1", f"for a start to establish at least one root in [1, 2], eg substitutes x = 1 or x = 2 into LHS, eg 1\u00b3 + {p} \u00d7 1 {MINUS} {q}, or 2\u00b3 + {p} \u00d7 2 {MINUS} {q}"),
             ("C1", f"for a complete argument, eg evaluates for both values of x and states since there is a sign change there must be at least one root in 1 < x < 2 (as f is continuous)", f"f(x) = x\u00b3 + {p}x {MINUS} {q}; f(1) = {m(f1)}; f(2) = {m(f2)}")),
          [f"f(1) = {m(f1)}", f"f(2) = {m(f2)}", "Sign change, so a root between 1 and 2"], ["Only evaluating one end", "No statement about the sign change", "Solving the cubic instead of testing values"], cw="Show that"))
    return out
def q17b():
    out = []
    for p, q, x0 in Q17P:
        out.append(sh("new cubic", f"(b) Show that the equation x\u00b3 + {p}x {MINUS} {q} = 0 can be rearranged to give x = {q}/(x\u00b2 + {p})\n\n(1)", f"x(x\u00b2 + {p}) = {q}, so x = {q}/(x\u00b2 + {p})",
          ms(("C1", f"for showing re-arrangement; must see x\u00b3 + {p}x {MINUS} {q} = 0 leading to x(x\u00b2 + {p}) {MINUS} {q} = 0 or x(x\u00b2 + {p}) = {q}", f"or x = {q}/(x\u00b2 + {p}) leading to x\u00b3 + {p}x = {q}")),
          [f"Add {q} and factorise: x(x\u00b2 + {p}) = {q}", f"Divide by (x\u00b2 + {p})"], ["Dividing only the x\u00b3 term", "Missing the factorising step"], cw="Show that"))
    return out
def q17c():
    out = []
    for p, q, x0 in Q17P:
        g = lambda x: q / (x * x + p); x0f = float(x0); x1 = g(x0f); x2 = g(x1)
        lo = math.floor(x2 * 1e4) / 1e4; assert abs(x2 * 1e4 - round(x2 * 1e4)) > 0.02 and f"{x2:.4f}" != "1.4496" and x2 ** 2 < p
        out.append(sh("new cubic and start value", f"(c) Starting with x\u2080 = {dec(x0)}\nuse the iteration formula x\u2099\u208a\u2081 = {q}/(x\u2099\u00b2 + {p}) twice to find an estimate for the solution of x\u00b3 + {p}x {MINUS} {q} = 0\nGive your answer correct to 4 decimal places.\n\n(3)", f"{x2:.4f}",
          ms(("M1", f"for x\u2081 = {q}/({dec(x0)}\u00b2 + {p}) (= {x1:.5f}...)"), ("M1", f"for x\u2082 = {q}/(\"{x1:.4f}...\"\u00b2 + {p}) (= {x2:.5f}...)"), ("A1", f"for answer in the range {lo:.4f} to {lo + 0.0001:.4f}", "If a correct value is given and then rounded or rounded incorrectly award full marks")),
          [f"x\u2081 = {q}/({dec(x0)}\u00b2 + {p}) = {x1:.5f}...", f"x\u2082 = {q}/({x1:.5f}...\u00b2 + {p}) = {x2:.5f}...", f"{x2:.4f}"], ["Rounding x\u2081 to 1 or 2 decimal places before using it", "Doing one iteration only", "Doing three iterations"]))
    return out
U["Q17_U01"] = dict(type="numerical methods (change of sign)", method="Evaluate f(1), f(2); sign change.", profile={"answer": "show that"}, gen=q17a, orig="Shown")
U["Q17_U02"] = dict(type="algebra (rearrange to iteration form)", method="Factorise x out, divide.", profile={"answer": "show that"}, gen=q17b, orig="Shown")
U["Q17_U03"] = dict(type="numerical methods (iteration)", method="Two iterations from x0, 4 d.p.", profile={"answer": "4 d.p. decimal"}, gen=q17c, orig="1.4496")

# ---------------- Q18 vector proof ----------------
BV = {"a": "\U0001d41a", "b": "\U0001d41b", "c": "\U0001d41c", "p": "\U0001d429", "q": "\U0001d42a", "r": "\U0001d42b", "u": "\U0001d42e", "v": "\U0001d42f", "w": "\U0001d430"}
def vsum(d, order):
    parts = []
    for k in order:
        co = d.get(k, 0)
        if co == 0: continue
        t = BV[k] if abs(co) == 1 else f"{abs(co)}{BV[k]}"
        parts.append((MINUS if co < 0 else "+", t))
    s = ""
    for i, (sg, t) in enumerate(parts):
        s += (MINUS + t if sg == MINUS else t) if i == 0 else f" {sg} {t}"
    return s
Q18P = ((["P", "Q", "R", "S"], ["K", "L", "M", "N"], 0, ("a", "b", "c"), "p q r"),
        (["A", "B", "C", "D"], ["E", "F", "G", "H"], 2, ("p", "q", "r"), ""),
        (["W", "X", "Y", "Z"], ["J", "K", "L", "M"], 1, ("v", "u", "w"), ""))
def q18():
    out = []
    for vs, ms_, s, (l1, l2, l3), _ in Q18P:
        V = lambda i: vs[(s + i) % 4]
        Mid = lambda i: ms_[(s + i) % 4]      # midpoint of V(i)V(i+1)
        order = [l1, l2, l3]
        # coordinates in terms of vectors: V1 = 0, V4 = 2l1, V2 = 2l2, V3 = 2l1 + 2l3
        pos = {1: {}, 4: {l1: 2}, 2: {l2: 2}, 3: {l1: 2, l3: 2}}
        sub = lambda A, B: {k: A.get(k, 0) - B.get(k, 0) for k in order}
        half = lambda A: {k: F(A.get(k, 0), 2) for k in order}
        mid = lambda A, B: half({k: A.get(k, 0) + B.get(k, 0) for k in order})
        m12 = mid(pos[1], pos[2]); m23 = mid(pos[2], pos[3]); m34 = mid(pos[3], pos[4]); m41 = mid(pos[4], pos[1])
        i_ = lambda d: {k: int(v) for k, v in d.items()}
        assert all(F(v).denominator == 1 for d in (m12, m23, m34, m41) for v in d.values())
        s_m12_m41 = sub(m41, m12); s_m23_m34 = sub(m34, m23); s_m12_m23 = sub(m23, m12); s_m41_m34 = sub(m34, m41)
        assert s_m12_m41 == s_m23_m34 and s_m12_m23 == s_m41_m34 and s_m12_m41 != s_m12_m23
        side = sub(pos[3], pos[2])
        E, Fm, G, H = Mid(0), Mid(1), Mid(2), Mid(3)   # midpoints of V1V2, V2V3, V3V4, V4V1
        n1, n2, n3, n4 = V(0), V(1), V(2), V(3)
        t = lambda d: vsum(i_(d), order)
        given = f"{n1}{H} = {BV[l1]}     {n1}{E} = {BV[l2]}     {n4}{G} = {BV[l3]}"
        fig = [{"type": "quadrilateral", "vertices": [vs[0], vs[1], vs[2], vs[3]], "midpoints": {f"{vs[i]}{vs[(i + 1) % 4]}": ms_[i] for i in range(4)}}]
        out.append(sh("new labels and vectors",
          f"[Diagram: {''.join(vs)} is a quadrilateral. {ms_[0]}, {ms_[1]}, {ms_[2]} and {ms_[3]} are marked on the sides {vs[0]}{vs[1]}, {vs[1]}{vs[2]}, {vs[2]}{vs[3]} and {vs[3]}{vs[0]}]\n\n{''.join(vs)} is a quadrilateral.\n{ms_[0]}, {ms_[1]}, {ms_[2]} and {ms_[3]} are the midpoints of {vs[0]}{vs[1]}, {vs[1]}{vs[2]}, {vs[2]}{vs[3]} and {vs[3]}{vs[0]}.\n\n{given}\n\nProve, using vectors, that {''.join(ms_)} is a parallelogram.\n\n(Total for Question 18 is 4 marks)",
          f"Proof: the vector from {E} to {H} equals the vector from {Fm} to {G} ({t(s_m12_m41)}), so {''.join(ms_)} is a parallelogram",
          ms(("B1", f"for {E}{H} = {t(s_m12_m41)} or {H}{E} = {t(sub(m12, m41))} or {Fm}{G} = {t(s_m23_m34)} or {G}{Fm} = {t(sub(m23, m34))}"),
             ("B1", f"for {n2}{n3} = {t(side)} or {n3}{n2} = {t(sub(pos[2], pos[3]))}"),
             ("B1", f"for {E}{Fm} = {t(s_m12_m23)} (using {n2}{n3}/2) or {Fm}{G} = {t(s_m23_m34)} or {H}{G} = {t(s_m41_m34)}"),
             ("A1", f"for completing proof, {E}{H} = {Fm}{G} or {H}{G} = {E}{Fm} (so {''.join(ms_)} is a parallelogram)")),
          [f"{E}{H} = {t(s_m12_m41)}", f"{n2}{n3} = {t(side)}", f"{E}{Fm} = {t(s_m12_m23)} and {Fm}{G} = {t(s_m23_m34)}", f"{E}{H} = {Fm}{G}: one pair of sides equal and parallel"],
          ["Assuming the quadrilateral is a parallelogram", "Using a diagram check instead of vectors", f"Forgetting the full side {n2}{n3} is twice the half-vector path", "Concluding without stating the vectors are equal"], figures=fig, cw="Prove"))
    return out
U["Q18_U01"] = dict(type="vectors (proof, midpoints)", method="Express sides via the given vectors; show a pair of equal vectors.", profile={"answer": "proof"}, gen=q18, orig="Proof")

# ---------------- Q19 functions ----------------
Q19P = ((3, 5, 3, 2, -3), (5, 1, 5, 3, -1), (2, 7, 4, -3, -2))  # f=(ax+b)^2, g = c x + d, input
def q19a():
    out = []
    for a, b, c, d, k in Q19P:
        f = lambda x: (a * x + b) ** 2; g = lambda x: c * x + d; v = g(f(k)); assert v != 17 and f(k) > 0 and (c * f(k) + d) == v
        fx = f"({lin(a, b)})\u00b2"; gx = lin(c, d)
        out.append(sh("new functions", f"The functions f and g are such that\n\nf(x) = {fx}     and     g(x) = {gx}\n\n(a) Find gf({m(k)})\n\n(2)", str(v),
          ms(("M1", f"for gf(x) = {c}({lin(a, b)})\u00b2 {'+' if d > 0 else MINUS} {abs(d)} or {c}({a} \u00d7 ({m(k)}) + {b})\u00b2 {'+' if d > 0 else MINUS} {abs(d)}", "Substitution may be seen in 2 steps"), ("A1", "cao")),
          [f"f({m(k)}) = ({a} \u00d7 ({m(k)}) + {b})\u00b2 = {f(k)}", f"g({f(k)}) = {c} \u00d7 {f(k)} {'+' if d > 0 else MINUS} {abs(d)} = {v}"], ["Working out fg instead of gf", "Squaring after applying g", "Sign error with the negative input"], cw="Find"))
    return out
def q19b():
    out = []
    for a, b, c, d, k in Q19P:
        gx = lin(c, d); inv = f"(x {'+' if -d > 0 else MINUS} {abs(d)})/{c}"
        out.append(sh("new function", f"The functions f and g are such that\n\nf(x) = ({lin(a, b)})\u00b2     and     g(x) = {gx}\n\n(b) Find g\u207b\u00b9(x)\n\n(2)", f"g\u207b\u00b9(x) = {inv}",
          ms(("M1", f"for a suitable first step, eg {'adds' if d < 0 else 'subtracts'} {abs(d)} {'to' if d < 0 else 'from'} both sides, eg y {'+' if -d > 0 else MINUS} {abs(d)} = {c}x or x {'+' if -d > 0 else MINUS} {abs(d)} = {c}y or g(x) {'+' if -d > 0 else MINUS} {abs(d)} = {c}x or x = (y {'+' if -d > 0 else MINUS} {abs(d)})/{c}"), ("A1", "oe")),
          [f"y = {gx}", f"y {'+' if -d > 0 else MINUS} {abs(d)} = {c}x", f"x = (y {'+' if -d > 0 else MINUS} {abs(d)})/{c}"], ["Dividing before dealing with the constant", "Wrong sign on the constant", "Giving 1/g(x)"], cw="Find"))
    return out
U["Q19_U01"] = dict(type="functions (composite)", method="Substitute into f then g.", profile={"answer": "integer"}, gen=q19a, orig="17")
U["Q19_U02"] = dict(type="functions (inverse)", method="Rearrange y = g(x) for x.", profile={"answer": "linear fraction"}, gen=q19b, orig="(x + 1)/2")

# ---------------- Q20 algebraic fractions ----------------
Q20P = ((5, 3, 3, 2, 9, 2, 1), (6, 5, 2, 5, 11, 3, 4), (4, 1, 3, 4, 7, 5, 2))  # r, s, e, m, n, u, v
def q20():
    out = []
    x = sp.symbols("x")
    for r, s, e, mm, n, u, v in Q20P:
        quad = sp.expand(e * (x + s) * (x - r)); l = sp.ilcm(mm, e)
        tot = sp.together(n / (mm * (x - r)) + (x + s) / (quad / (2 * 0 + (u * x + v))))
        expr = n / (mm * (x - r)) + (x + s) * (u * x + v) / quad
        num = sp.expand(n * (l // mm) + (u * x + v) * (l // e)); den = sp.expand(l * (x - r))
        assert sp.simplify(expr - num / den) == 0
        a, b = int(num.coeff(x, 1)), int(num.coeff(x, 0)); c, d = int(den.coeff(x, 1)), int(den.coeff(x, 0))
        assert math.gcd(math.gcd(a, b), math.gcd(c, d)) == 1 and n % mm != 0 and (a, b, c, d) != (6, 37, 6, -42) and sp.simplify(sp.cancel(expr) - num / den) == 0
        qs = str(quad).replace("**2", "\u00b2").replace("*", "")
        q_txt = f"{int(quad.coeff(x, 2))}x\u00b2 {'+' if quad.coeff(x, 1) > 0 else MINUS} {abs(int(quad.coeff(x, 1)))}x {'+' if quad.coeff(x, 0) > 0 else MINUS} {abs(int(quad.coeff(x, 0)))}"
        first = f"{n}/({lin(mm, -mm * r)})"; ans = f"({lin(a, b)})/({lin(c, d)})"
        out.append(sh("new algebraic fractions",
          f"Write\n\n{first} + [({lin(1, s)}) \u00f7 ({q_txt})/({lin(u, v)})]     in the form (ax + b)/(cx + d) where a, b, c and d are integers.\n\n(Total for Question 20 is 4 marks)", ans,
          ms(("P1", f"for factorising to get the numerator, eg ({lin(1, s)})({lin(e, -e * r)}) or {e}({lin(1, s)})({lin(1, -r)})", "P marks can be awarded in any order"),
             ("P1", f"for process to work with the division by ({q_txt})/({lin(u, v)}), eg multiplies by ({lin(u, v)})/({q_txt})"),
             ("P1", f"for two correct fractions with a common denominator, eg {n * (l // mm)}/({l}({lin(1, -r)})) and {l // e}({lin(u, v)})/({l}({lin(1, -r)})) oe or ({n * (l // mm)} + {l // e}({lin(u, v)}))/({l}({lin(1, -r)})) oe"),
             ("A1", f"oe or a = {a}, b = {b}, c = {c}, d = {d}")),
          [f"{q_txt} = {e}({lin(1, s)})({lin(1, -r)})", f"Second term = ({lin(u, v)})/({e}({lin(1, -r)}))", f"First term = {n}/({mm}({lin(1, -r)}))", f"Common denominator {l}({lin(1, -r)}): {ans}"],
          ["Not flipping the second fraction when dividing", "Adding numerators and denominators separately", "Not factorising, so the (x + s) factor does not cancel", "Using a common denominator that is not the lowest, then not simplifying"], cw="Write"))
    return out
U["Q20_U01"] = dict(type="algebra (algebraic fractions)", method="Factorise, divide by multiplying by reciprocal, cancel, add with a common denominator.", profile={"answer": "(ax+b)/(cx+d), integer coefficients, d negative"}, gen=q20, orig="(6x + 37)/(6x - 42)")

# ---------------- Q21 Venn and conditional probability ----------------
Q21P = (("Dev has a collection of stamps.", "stamps", "A = {British stamps}", "B = {used stamps}", "stamp", "British", "used", (6, 5), 5, (4, 2), 21, 5),
        ("A library has a collection of books.", "books", "A = {hardback books}", "B = {fiction books}", "book", "hardback", "fiction", (5, 2), 7, (6, 4), 26, 3),
        ("Mia has a collection of badges.", "badges", "A = {round badges}", "B = {metal badges}", "badge", "round", "metal", (8, 13), 1, (4, 1), 30, 7))
def q21():
    out = []
    for ctx, noun, aset, bset, one, ae, be, (pa, qa), _, (rb, sb), outside, x in Q21P[:3]:
        gold = (rb + 1) * x - sb; frac = F(x, gold); aonly = pa * x - qa; bonly = rb * x - sb
        assert aonly > 0 and bonly > 0 and x > 0 and (frac.numerator, frac.denominator) != (2, 11)
        tot = aonly + x + bonly + outside; assert tot != 98
        assert F(x, (rb + 1) * x - sb) == frac and frac.denominator * x == frac.numerator * gold
        bt = f"{rb + 1}x {MINUS} {sb}"; num, den = frac.numerator, frac.denominator
        out.append(sh("new context and expressions",
          f"{ctx}\n\nThe Venn diagram gives information about the number of {noun} in the collection where\n\n\u2130 = {{all {noun}}}\n{aset}\n{bset}\n\n[Venn diagram: the number only in A is {lin(pa, -qa)}; the number in both A and B is x; the number only in B is {lin(rb, -sb)}; the number in neither A nor B is {outside}]\n\nA {one} is going to be taken at random from the collection.\n\nGiven that the {one} is {be}, the probability that the {one} is {ae} is {num}/{den}\n\nWork out the number of {noun} in the collection.\n\n(Total for Question 21 is 4 marks)", str(tot),
          ms(("P1", f"for (total number of {be} {noun} =) {bt}"), ("P1", f"for forming an equation, eg x/({bt}) = {num}/{den}"), ("P1", f"(dep on P2) for correct substitution of their value into all expressions, eg {pa} \u00d7 {x} {MINUS} {qa} + {x} + {rb} \u00d7 {x} {MINUS} {sb} + {outside} (= {tot})"), ("A1", f"{tot}")),
          [f"{be.capitalize()}: ({lin(rb, -sb)}) + x = {bt}", f"x/({bt}) = {num}/{den}, so {den}x = {num}({bt}), x = {x}", f"Total = {aonly} + {x} + {bonly} + {outside} = {tot}"],
          ["Using the total of all items as the denominator", f"Leaving out the overlap x from the {be} total", "Stopping at x, not the total", "Using the A circle total instead of the B circle"], cw="Work out"))
    return out
U["Q21_U01"] = dict(type="probability (Venn diagram, conditional, linear equation)", method="Total in B, equate conditional probability, solve, sum regions.", profile={"answer": "integer"}, gen=q21, orig="98")
