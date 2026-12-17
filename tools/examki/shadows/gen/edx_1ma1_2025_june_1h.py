"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2025 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2025_JUNE_1H"
U = {}

# ---------------- Q01 HCF ----------------
def q01():
    out = []
    for (a, b, ctx) in [(60, 84, "new numbers"), (90, 126, "new numbers"), (56, 140, "new numbers")]:
        h = math.gcd(a, b); assert h != 6
        pf = lambda n: " × ".join(str(p) for p in sp.factorint(n) for _ in range(sp.factorint(n)[p]))
        out.append(sh(ctx, f"Find the highest common factor (HCF) of {a} and {b}\n\n(Total for Question 1 is 2 marks)", str(h),
          ms(("M1", f"for a complete factor tree for {a} or {b} with no more than one arithmetic error, or for listing at least 4 correct factors (with no more than 1 incorrect) of {a} or {b}, could be in factor pairs, or for the prime factors of {a} ({pf(a)}) or {b} ({pf(b)})", "Condone the inclusion of 1 for this mark", "Prime factors may be seen in a diagram eg a Venn diagram"),
             ("A1", f"cao ({h})", f"SCB1 for an answer that is a common factor but not the highest, eg 2 if M0 scored")),
          [f"{a} = {pf(a)}", f"{b} = {pf(b)}", f"Common prime factors multiply to {h}"],
          ["Giving the LCM instead of the HCF", "Giving a common factor that is not the highest", "Arithmetic errors in the factor tree"]))
    return out
U["Q01_U01"] = dict(type="maths calculation (HCF)", method="Write both numbers as products of primes (or list factors) and multiply the common prime factors.",
    profile={"givens": "two 2-3 digit whole numbers", "answer": "whole number"}, gen=q01, orig="6")

# ---------------- Q02 probability table (a) and total from count (b) ----------------
Q02P = [  # (colours, pa, pb, rel, k, ask, givencol, givencount)
    (("yellow", "black", "pink", "orange"), F(1,10), F(3,10), "There are five times as many pink counters as there are orange counters in the bag.", 5, "pink", "yellow", 12),
    (("green", "red", "purple", "white"), F(2,10), F(1,10), "There are six times as many white counters as there are purple counters in the bag.", 6, "purple", "red", 36),
    (("blue", "silver", "gold", "brown"), F(4,10), F(3,10), "There are twice as many gold counters as there are brown counters in the bag.", 2, "gold", "blue", 56),
]
def q02_parts(i):
    cols, pa, pb, rel, k, ask, gc, cnt = Q02P[i]
    rest = 1 - pa - pb
    small = rest / (k + 1); big = small * k
    pask = big if cols.index(ask) == 2 and k > 1 and ("times as many " + ask) in rel or ("twice as many " + ask) in rel else small
    pgiven = pa if gc == cols[0] else pb
    total = F(cnt) / pgiven
    assert total.denominator == 1 and (pask * 10).denominator == 1 and pask != F(2,5) and total != 150
    stem = (f"There are only {cols[0]} counters, {cols[1]} counters, {cols[2]} counters and {cols[3]} counters in a bag.\n\n"
            f"Sam is going to take at random a counter from the bag.\n\nThe table shows the probability that she will take a {cols[0]} counter and the probability that she will take a {cols[1]} counter.\n\n"
            f"| Colour | {cols[0]} | {cols[1]} | {cols[2]} | {cols[3]} |\n| Probability | {dec(pa)} | {dec(pb)} | | |\n\n{rel}\n\n")
    return cols, pa, pb, k, ask, gc, cnt, rest, small, big, pask, pgiven, int(total), stem
def q02a():
    out = []
    for i in range(3):
        cols, pa, pb, k, ask, gc, cnt, rest, small, big, pask, pg, tot, stem = q02_parts(i)
        out.append(sh(["new probabilities and colours", "new probabilities; the colour asked for is the smaller share", "new probabilities and colours"][i],
          stem + f"(a) Work out the probability that Sam will take a {ask} counter.\n\n(3)", dec(pask),
          ms(("P1", f"for 1 − {dec(pa)} − {dec(pb)} (= {dec(rest)}) or {dec(pa)} + {dec(pb)} + {k}x + x = 1", f"Award this mark for any two probabilities that sum to {dec(rest)}"),
             ("P1", f"for \"{dec(rest)}\" ÷ {k+1} (= {dec(small)}) or {k+1}x = \"{dec(rest)}\"" + (f", or for \"{dec(rest)}\" ÷ {k+1} × {k}" if pask == big else "")),
             ("A1", f"for {dec(pask)} oe", f"Award P1P1A0 for {dec(big if pask==small else small)} (the other colour)")),
          [f"Missing probability = 1 − {dec(pa)} − {dec(pb)} = {dec(rest)}", f"Split {dec(rest)} in the ratio {k} : 1 → {dec(big)} and {dec(small)}", f"P({ask}) = {dec(pask)}"],
          ["Splitting the missing probability equally", "Giving the probability of the other colour", "Dividing by k instead of k + 1"]))
    return out
def q02b():
    out = []
    for i in range(3):
        cols, pa, pb, k, ask, gc, cnt, rest, small, big, pask, pg, tot, stem = q02_parts(i)
        out.append(sh("same bag as (a) with a new count", stem + f"There are {cnt} {gc} counters in the bag.\n\n(b) Work out the total number of counters in the bag.\n\n(2)", str(tot),
          ms(("M1", f"for complete method to find the total number of counters, eg {cnt} ÷ {dec(pg)} oe", "ft their table"), ("A1", "cao")),
          [f"P({gc}) = {dec(pg)}", f"Total = {cnt} ÷ {dec(pg)} = {tot}"],
          [f"Multiplying {cnt} by {dec(pg)}", "Using the wrong colour's probability"]))
    return out
U["Q02_U01"] = dict(type="statistics (probability)", method="Probabilities sum to 1; split the remaining probability in the given ratio.", profile={"givens": "probabilities to 1 d.p.", "answer": "probability to 1 d.p."}, gen=q02a, orig="0.4")
U["Q02_U02"] = dict(type="statistics (probability)", method="Total = count ÷ probability of that colour.", profile={"givens": "whole-number count, probability to 1 d.p.", "answer": "whole number"}, gen=q02b, orig="150")

# ---------------- Q03 quadratic table, graph, turning point ----------------
Q03P = [(-1, -3, -2), (3, 0, -4), (-3, 1, -1)]   # y = x^2 + b x + c, table starts at x0 (6 values)
def q03_data(i):
    b, c, x0 = Q03P[i]
    xs = list(range(x0, x0 + 6)); ys = [x*x + b*x + c for x in xs]
    tp = (F(-b, 2), F(-b, 2)**2 + b*F(-b, 2) + c)
    assert tp[0].denominator == 2 and tp != (F(-1,2), F(-17,4))
    eq = f"y = x² {'+' if b>0 else '−'} {'' if abs(b)==1 else abs(b)}x" + ("" if c == 0 else f" {'+' if c>0 else '−'} {abs(c)}")
    return b, c, xs, ys, tp, eq
def q03a():
    out = []
    for i in range(3):
        b, c, xs, ys, tp, eq = q03_data(i)
        shown = [ys[0] if j == 0 else (ys[2] if j == 2 else "") for j in range(6)]
        miss = [ys[j] for j in (1, 3, 4, 5)]
        out.append(sh("new quadratic and x-range", f"(a) Complete the table of values for {eq}\n\n| x | " + " | ".join(str(x) for x in xs) + " |\n| y | " + " | ".join(str(s) for s in shown) + " |\n\n(2)",
          ", ".join(str(m) for m in miss), ms(("B2", "for all 4 values correct", f"({', '.join(str(m) for m in miss)})"), ("B1", "for 2 or 3 correct values")),
          [f"Substitute each x into {eq}", "Square negative x values as positive"], ["Squaring a negative x as negative", "Sign errors with the bx term"]))
    return out
def q03b():
    out = []
    for i in range(3):
        b, c, xs, ys, tp, eq = q03_data(i)
        out.append(sh("new quadratic and x-range", f"(b) On the grid, draw the graph of {eq} for values of x from {xs[0]} to {xs[-1]}\n\n(2)",
          "Smooth U-shaped curve through " + ", ".join(f"({x}, {y})" for x, y in zip(xs, ys)),
          ms(("B2", "for a fully correct graph", "Accept a freehand curve that is not made of line segments", f"Curve must not have a horizontal segment between the two lowest plotted points"), ("B1", "ft (dep on B1 in (a)) for plotting at least 5 of the points from their table correctly")),
          ["Plot the six points from the table", "Join with a smooth curve (lowest point between plotted points)"], ["Joining points with straight lines", "Flat bottom between the two lowest points"],
          figures=[{"type": "blank_grid", "x_axis": {"min": xs[0], "max": xs[-1], "major_step": 1, "minor_step": 0.1}, "y_axis": {"min": min(ys) - 1, "max": max(ys) + 1, "major_step": 1, "minor_step": 0.1}}]))
    return out
def q03c():
    out = []
    for i in range(3):
        b, c, xs, ys, tp, eq = q03_data(i)
        out.append(sh("new quadratic", f"(c) Write down the coordinates of the turning point of the graph of {eq}\n\n(1)", f"({dec(tp[0])}, {dec(tp[1])})",
          ms(("B1", f"ft their graph with a single turning point, or for x coordinate = {dec(tp[0])} and y coordinate = {dec(tp[1])} oe")),
          [f"Line of symmetry halfway between equal y values: x = {dec(tp[0])}", f"y = {dec(tp[1])}"], ["Giving the lowest value from the table instead of the true turning point"]))
    return out
U["Q03_U01"] = dict(type="algebra (graphs)", method="Substitute x values into the quadratic.", profile={"givens": "integers incl. negatives", "answer": "integers incl. negatives"}, gen=q03a, orig="-2,-4,-2,2")
U["Q03_U02"] = dict(type="algebra (graphs)", method="Plot points and draw a smooth curve.", profile={"answer": "graph"}, gen=q03b, orig="graph")
U["Q03_U03"] = dict(type="algebra (graphs)", method="Turning point from the symmetry of the curve.", profile={"answer": "coordinates ending .5 and .25"}, gen=q03c, orig="(-0.5, -4.25)")

# ---------------- Q04 fractions and ratio; (b) reasoning ----------------
Q04P = [  # T, frac k, names (A = fraction group, M = first ratio item, W = second ratio item), a:b, who is eaten in (b)
    (320, 5, ("strawberry sweets", "lemon sweets", "orange sweets"), "jar", 3, 5, "lemon sweets", 10),
    (180, 5, ("poetry books", "fiction books", "non-fiction books"), "on a shelf", 1, 7, "poetry books", 6),
    (230, 5, ("red beads", "green beads", "white beads"), "in a bag", 5, 3, "white beads", 8),
]
def q04_data(i):
    T, k, (A, M, W), where, a, b, eaten, ne = Q04P[i]
    nA = F(T, k); part = (T - nA) / (a + b); nW = part * b; n = nW / nA
    assert all(v.denominator == 1 for v in (nA, part, nW)) and n.denominator == 2 and n != F(9, 2)
    place = f"There are {T} {A.split()[1]} {where}." if A.split()[1] == M.split()[1] else f"There are {T} items {where}."
    stem = (f"There are {T} {A.split()[1]} {('in a ' + where) if where == 'jar' else where}.\nThere are only {A}, {M} and {W}.\n\n$\\frac{{1}}{{{k}}}$ of the {T} {A.split()[1]} are {A}.\n\n"
            f"The number of {M} : the number of {W} = {a} : {b}\n\nThe number of {W} : the number of {A} = $n$ : 1\n\n")
    return T, k, A, M, W, a, b, nA, part, nW, n, eaten, ne, stem
def q04a():
    out = []
    for i in range(3):
        T, k, A, M, W, a, b, nA, part, nW, n, eaten, ne, stem = q04_data(i)
        out.append(sh(["new context and numbers (pilot)", "new context, fraction and ratio", "new context; the wanted group is the first-named share of the ratio's second item"][i],
          stem + "(a) Work out the value of $n$.\nYou must show all your working.\n\n$n$ = ......\n(5)", dec(n),
          ms(("P1", f"for a process to find the number of {A}, eg {T} × 1/{k} oe (= {nA})"),
             ("P1", f"for a process to find one part of the ratio for {M} to {W}, eg ({T} − \"{nA}\") ÷ ({a} + {b}) (= {part})"),
             ("P1", f"for a process to find the number of {W}, eg \"{part}\" × {b} (= {nW}) or {T} − \"{nA}\" − \"{part}\" × {a} (= {nW})", f"Condone {M.split()[0]}, {W.split()[0]} incorrectly labelled"),
             ("P1", f"for a ratio of {W} : {A} eg \"{nW}\" : \"{nA}\" oe, or for a process to find the value of n eg \"{nW}\" ÷ \"{nA}\"", "Must be a 2-part ratio"),
             ("A1", f"(dep P3) for {dec(n)} oe", "A correct answer with no supportive working gets 0 marks", f"Condone answer of {dec(n)} : 1")),
          [f"{A}: {T} ÷ {k} = {nA}", f"Rest: {T - nA}; one part = {T - nA} ÷ {a + b} = {part}", f"{W}: {b} × {part} = {nW}", f"n = {nW} ÷ {nA} = {dec(n)}"],
          [f"Using {nA} with the ratio directly (examiner report)", "Arithmetic errors in the final division (examiner report)", "Stopping at the ratio without finding n"]))
    return out
def q04b():
    out = []
    for i in range(3):
        T, k, A, M, W, a, b, nA, part, nW, n, eaten, ne, stem = q04_data(i)
        affects = eaten != M
        ans = ("Yes" if affects else "No")
        reason = (f"the number of {eaten} changes, and {eaten} are in the ratio {W} : {A}" if affects else f"the numbers of {W} and {A} have not changed")
        verb = "eaten" if "sweets" in eaten else "removed"
        out.append(sh("same set-up as (a); flips Yes/No across shadows", stem + f"{ne} {eaten} are {verb}.\n\n(b) Does this affect your answer to part (a)?\nGive a reason for your answer.\n\n(1)", f"{ans}: {reason}",
          ms(("C1", f"for {ans} with reason", f"Acceptable: {ans}, {reason}", f"Reason must refer to or imply both {W} and {A}" if not affects else f"Reason must refer to the {eaten} being part of the n : 1 ratio")),
          [f"n compares {W} with {A}", f"{eaten} {'are' if affects else 'are not'} one of these, so n {'changes' if affects else 'does not change'}"],
          ["Saying yes because the total changes", "Giving a reason that mentions only one of the two groups"]))
    return out
U["Q04_U01"] = dict(type="maths calculation (fractions and ratio)", method="Fraction of total, share the rest in a ratio, form n : 1.", profile={"givens": "whole numbers, unit fraction", "working": "whole numbers", "answer": "terminating decimal ending .5"}, gen=q04a, orig="4.5")
U["Q04_U02"] = dict(type="maths reasoning (ratio)", method="Decide whether removing items changes the two quantities in the ratio.", profile={"answer": "Yes/No with reason"}, gen=q04b, orig="No")

# ---------------- Q05 standard form addition ----------------
def q05():
    out = []
    for (a, p, b, q) in [(F("6.4"), 2, F("9.7"), 3), (F("7.5"), 3, F("9.6"), 4), (F("3.8"), 4, F("9.9"), 5)]:
        s = a * 10**p + b * 10**q; e = len(str(int(s))) - 1; m = s / 10**e
        assert 10**e <= s < 10**(e + 1) and e == q + 1 and s != 10370
        out.append(sh("new numbers", f"Work out   {dec(a)} × 10^{p} + {dec(b)} × 10^{q}\nGive your answer in standard form.\n\n(Total for Question 5 is 3 marks)", f"{dec(m)} × 10^{e}",
          ms(("M1", f"for {int(a*10**p)} or {int(b*10**q)} or {dec(a/10)} × 10^{p+1} or {int(b*10)} × 10^{p}"), ("A1", f"for {int(s)} oe eg {dec(s/10**q)} × 10^{q}"), ("A1", f"for {dec(m)} × 10^{e}")),
          [f"{dec(a)} × 10^{p} = {int(a*10**p)}", f"{dec(b)} × 10^{q} = {int(b*10**q)}", f"Sum = {int(s)} = {dec(m)} × 10^{e}"],
          [f"Adding the numbers and powers separately", f"Leaving {dec(s/10**q)} × 10^{q} (not standard form)"]))
    return out
U["Q05_U01"] = dict(type="maths calculation (standard form)", method="Convert to ordinary numbers or a common power, add, rewrite in standard form.", profile={"givens": "1 d.p. mantissas, consecutive powers", "answer": "standard form with 4 s.f., power one higher than the larger given"}, gen=q05, orig="1.037 × 10^4")

# ---------------- Q06 regular polygon from two shapes ----------------
def q06():
    shapes = [("an equilateral triangle", 60, "a regular pentagon", 108, "BCX", "CDYZX"),
              ("an equilateral triangle", 60, "an equilateral triangle", 60, "BCX", "CDX"),
              ("a square", 90, "a right-angled isosceles triangle with the right angle at X", 45, "BCXW", "CDX")]
    out = []
    for (s1, a1, s2, a2, n1, n2) in shapes:
        interior = a1 + a2; ext = 180 - interior; n = F(360, ext)
        assert n.denominator == 1 and n != 12 and interior < 180
        out.append(sh("new pair of shapes meeting at C", f"AB, BC, CD and DE are four sides of a regular polygon with n sides.\n\n[Figure: B, C, D are consecutive vertices of the polygon. Shape {n1} is {s1} and shape {n2} is {s2}; they share side CX and fill the interior angle BCD.]\n\n{n1} is {s1}.\n{n2} is {s2}.\n\nWork out the value of n.\nYou must show all your working.\n\nn = ......\n(Total for Question 6 is 4 marks)", str(n),
          ms(("P1", f"for (interior angle =) {a1} + {a2} (= {interior})", f"{interior} may be seen on diagram"),
             ("P1", f"for (exterior angle =) 180 − \"{interior}\" (= {ext}) or for \"{interior}\" = (n − 2) × 180 ÷ n oe", f"Exterior angle of {ext} implies P1P1"),
             ("P1", f"for 360 ÷ \"{ext}\" or for a correct process to solve the equation as far as \"{ext}\"n = 360"),
             ("A1", "cao", "A correct answer with no supportive working gets 0 marks")),
          [f"Interior angle BCD = {a1} + {a2} = {interior}°", f"Exterior angle = 180 − {interior} = {ext}°", f"n = 360 ÷ {ext} = {n}"],
          ["Using the interior angle in 360 ÷ angle", "Wrong interior angle of the regular shape"],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "description": f"Polygon edges AB, BC, CD, DE; {s1} on BC; {s2} on CD; both share CX"}]))
    return out
U["Q06_U01"] = dict(type="geometry with a diagram (polygons)", method="Interior angle = sum of the two shape angles; exterior = 180 − interior; n = 360 ÷ exterior.", profile={"givens": "known angles of regular shapes", "answer": "whole number"}, gen=q06, orig="12")

# ---------------- Q07 algebra ----------------
def q07a():
    out = []
    for (k, a, v) in [(5, 3, "p"), (2, 5, "t"), (7, 1, "n")]:
        expr = sp.expand(k * (a - sp.Symbol(v)))
        out.append(sh("new numbers and letter", f"(a) Simplify   {k}({a} − {v})² / ({a} − {v})\n\n(1)", f"{k*a} − {k}{v}",
          ms(("B1", f"for {k*a} − {k}{v} oe", f"Accept {k}({a} − {v})")), [f"Cancel one factor of ({a} − {v})", f"= {k}({a} − {v}) = {k*a} − {k}{v}"],
          [f"Simplifying {k*a} − {k}{v} wrongly to {a} − {v} (examiner report)", "Expanding the numerator first"]))
    return out
def q07b():
    out = []
    x = sp.Symbol('x', real=True)
    for (c, k, d, var) in [(9, 7, 6, "new numbers (pilot)"), (5, 3, 2, "new numbers"), (3, 5, 9, "new numbers")]:
        sol = sp.solve_univariate_inequality(c + x <= sp.Rational(k, 2)*x - d, x, relational=False)
        crit = sol.start; assert sol.end == sp.oo and crit.is_integer and crit != 10
        out.append(sh(var, f"(b) Solve   {c} + x ≤ {k}x/2 − {d}\n\n(3)", f"x ≥ {crit}",
          ms(("M1", f"for a correct first step working with an inequality or an equation, eg {c+d} + x ≤ {k}x/2 or {c} ≤ {k-2}x/2 − {d} or {2*c} + 2x ≤ {k}x − {2*d}", "Can work with an equation or incorrect inequality symbol for both M marks", "For M marks step must be carried out not just intention shown"),
             ("M1", f"(dep M1) for a correct second step, or gives the critical value of {crit}", f"The first 2 marks can be awarded for critical value of {crit}"),
             ("A1", f"for x ≥ {crit} as final answer", f"Accept {crit} ≤ x")),
          [f"Add {d}: {c+d} + x ≤ {k}x/2", f"Subtract x: {c+d} ≤ {k-2}x/2", f"Multiply by 2: {2*(c+d)} ≤ {k-2}x", f"x ≥ {crit}"],
          [f"Final answer x = {crit} (examiner report)", "Not multiplying every term by 2 (examiner report)", "Reversing the sign wrongly"]))
    return out
def q07c():
    out = []
    y = sp.Symbol('y', real=True)
    for (lo, m, c, hi) in [(5, 2, 2, 14), (11, 2, 5, 16), (4, 2, -3, 10)]:
        a, b = F(lo - c, m), F(hi - c, m)
        assert (a.denominator == 2 or b.denominator == 2) and (a, b) != (F(5,2), 4)
        cs = f"+ {c}" if c > 0 else f"− {-c}"
        out.append(sh("new numbers", f"(c) Solve   {lo} < {m}y {cs} < {hi}\n\n(2)", f"{dec(a)} < y < {dec(b)}",
          ms(("M1", f"for a correct first step, eg {lo-c} < {m}y < {hi-c}, or showing {dec(a)} and {dec(b)} as the critical values", "For M mark condone use of = and incorrect inequality signs"),
             ("A1", f"for {dec(a)} < y < {dec(b)} oe as final answer", f"Accept y > {dec(a)} and y < {dec(b)} oe")),
          [f"{'Subtract' if c>0 else 'Add'} {abs(c)} throughout: {lo-c} < {m}y < {hi-c}", f"Divide by {m}: {dec(a)} < y < {dec(b)}"],
          ["Doing an operation to only the middle term", "Writing two separate inequalities with wrong signs"]))
    return out
U["Q07_U01"] = dict(type="algebra (simplify)", method="Cancel the common bracket factor.", profile={"answer": "linear expression"}, gen=q07a, orig="6 − 3m")
U["Q07_U02"] = dict(type="algebra (linear inequality)", method="Clear the fraction, collect x terms, solve, keep the sign.", profile={"givens": "integers, coefficient over 2", "answer": "x ≥ integer"}, gen=q07b, orig="x ≥ 10")
U["Q07_U03"] = dict(type="algebra (double inequality)", method="Apply the same operation to all three parts.", profile={"answer": "a < y < b with at least one .5 value"}, gen=q07c, orig="2.5 < y < 4")

# ---------------- Q08 similar triangles ----------------
Q08P = [(12, 16, 20, "PQR", "P", "S", "T", "Q", "R"), (15, 25, 30, "KLM", "K", "N", "J", "L", "M"), (14, 35, 25, "FGH", "F", "U", "V", "G", "H")]
def q08_stem(i):
    ed, cb, ac, tri, A, E, D, B, C = Q08P[i]
    return (f"{tri} is a right-angled triangle with the right angle at {C}.\n\n[Figure: {A} at the top of the vertical side {A}{C}; {E} on {A}{C}; {D} on {A}{B}; {E}{D} parallel to {C}{B}]\n\n{A}{E}{C} and {A}{D}{B} are straight lines.\n{E}{D} is parallel to {C}{B}.\n\n"), Q08P[i]
def q08a():
    out = []
    for i in range(3):
        stem, (ed, cb, ac, tri, A, E, D, B, C) = q08_stem(i)
        out.append(sh("new letters and lengths", stem + f"(a) Prove that triangle {A}{B}{C} is similar to triangle {A}{D}{E}.\n\n(2)",
          f"Angle {A} is common; angle {A}{E}{D} = angle {A}{C}{B} (corresponding angles, {E}{D} parallel to {C}{B}); so all three angles are equal and the triangles are similar",
          ms(("M1", f"for identifying angle {A} as common, or for angle {A}{E}{D} = angle {A}{C}{B} or angle {A}{D}{E} = angle {A}{B}{C} with appropriate reason(s), eg corresponding angles are equal"),
             ("C1", "for completing the proof by identifying a second pair of equal angles with appropriate reason(s) and a statement that the angles in each triangle are the same", "Statement can be implied by identifying a third pair of equal angles (no reason needed)")),
          [f"Angle {A} is in both triangles", f"{E}{D} ∥ {C}{B}: corresponding angles {A}{E}{D} = {A}{C}{B}", "Third angles equal, so similar"],
          ["Giving equal angles with no reason", "Using side lengths instead of angles"],
          figures=[{"type": "geometry_diagram", "caption": "Not drawn accurately", "points": {A: [0, ac], C: [0, 0], B: [cb, 0], E: [0, ac - ac*ed/cb], D: [ed, ac - ac*ed/cb]}, "segments": [[A, C], [C, B], [A, B], [E, D]], "right_angle_at": C, "parallel_marks": [[E, D], [C, B]], "length_labels": {f"{E}{D}": f"{ed} cm", f"{C}{B}": f"{cb} cm", f"{A}{C}": f"{ac} cm"}}]))
    return out
def q08b():
    out = []
    for i in range(3):
        stem, (ed, cb, ac, tri, A, E, D, B, C) = q08_stem(i)
        ae = F(ac * ed, cb); ec = ac - ae; sf = F(cb, ed)
        assert ae.denominator == 1 and ec.denominator == 1 and ec != 6
        out.append(sh("new lengths and scale factor", stem + f"{E}{D} = {ed} cm   {C}{B} = {cb} cm   {A}{C} = {ac} cm\n\n(b) Work out the length of {E}{C}.\n\n...... cm\n(3)", f"{ec} cm",
          ms(("P1", f"for a scale factor of {dec(sf)} or {fs(1/sf)} oe or for {A}{E}/{ed} = {ac}/{cb} oe"),
             ("P1", f"for a process to find the length of {A}{E}, eg {ac} ÷ {dec(sf)} (= {ae}) oe or ({A}{E} =) {ed} × {ac} / {cb} oe, or for a complete process to find {E}{C}, eg {ac} × (1 − {fs(1/sf)}) oe"),
             ("A1", "cao")),
          [f"Scale factor {C}{B} ÷ {E}{D} = {dec(sf)}", f"{A}{E} = {ac} ÷ {dec(sf)} = {ae}", f"{E}{C} = {ac} − {ae} = {ec} cm"],
          [f"Giving {A}{E} ({ae}) as the answer", "Using the scale factor the wrong way round", "Subtracting lengths instead of scaling"]))
    return out
U["Q08_U01"] = dict(type="geometry proof (similar triangles)", method="Common angle plus corresponding angles from parallel lines.", profile={"answer": "proof"}, gen=q08a, orig="proof")
U["Q08_U02"] = dict(type="geometry with a diagram (similar triangles)", method="Scale factor from parallel sides, find the small triangle's side, subtract.", profile={"givens": "whole cm", "working": "whole numbers", "answer": "whole cm"}, gen=q08b, orig="6")

# ---------------- Q09 transformations ----------------
def rot(p, c, deg):
    x, y = p[0] - c[0], p[1] - c[1]
    for _ in range((deg // 90) % 4): x, y = -y, x
    return (x + c[0], y + c[1])
def q09a():
    out = []
    specs = [([(2, 1), (5, 1), (6, 4), (3, 3)], (1, -1), 270, "90° clockwise", "270° anticlockwise"),
             ([(1, 2), (4, 2), (4, 5)], (0, 2), 180, "180°", "180°"),
             ([(3, -5), (6, -5), (6, -3), (4, -2)], (1, 1), 90, "90° anticlockwise", "270° clockwise")]
    for (A, c, deg, name, alt) in specs:
        B = [rot(p, c, deg) for p in A]
        assert all(-7 <= v <= 7 for p in A + B for v in p) and (c, deg) != ((-1, 0), 90)
        out.append(sh("new shape, centre and angle", "[Figure: coordinate grid from −7 to 7 on both axes with shapes A and B]\n\n(a) Describe fully the single transformation that maps shape A onto shape B.\n\n(2)",
          f"Rotation {name} about ({c[0]}, {c[1]})",
          ms(("B2", f"for rotation {name} about ({c[0]}, {c[1]})", f"Accept {alt}" if alt != name else "Direction not needed for 180°", "Award no marks if more than one transformation is given"), ("B1", "for any 2 of the 3 aspects")),
          ["Shape is turned, so rotation", "Find the angle from a pair of matching sides", "Find the centre by trial with tracing or perpendicular bisectors"],
          ["Missing one of the three aspects (rotation, angle and direction, centre)", "Giving two transformations"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -7, "max": 7}, "y_axis": {"min": -7, "max": 7}, "shapes": [{"label": "A", "vertices": A}, {"label": "B", "vertices": B}]}]))
    return out
def q09b():
    out = []
    specs = [([(5, 4), (5, 8), (9, 4)], F(1, 2), (1, -2)), ([(4, 5), (4, 8), (7, 5)], F(1, 3), (-2, -1)), ([(-6, -3), (-2, -3), (-6, 3)], F(1, 2), (2, 5))]
    for (T, k, c) in specs:
        img = [(c[0] + k*(x - c[0]), c[1] + k*(y - c[1])) for x, y in T]
        assert all(F(v).denominator == 1 for p in img for v in p)
        imgs = ", ".join(f"({int(a)}, {int(b)})" for a, b in img)
        out.append(sh("new triangle, centre and fractional scale factor", f"[Figure: coordinate grid from −6 to 8 with a triangle at {', '.join(str(p) for p in T)}]\n\n(b) Enlarge the triangle by scale factor {fs(k)} centre ({c[0]}, {c[1]})\n\n(2)", f"Triangle with vertices at {imgs}",
          ms(("B2", f"for correct enlargement with vertices at {imgs}", "Award for clear intention, shading not needed"), ("B1", "for correct size and orientation but incorrect position or 2 out of 3 vertices correctly placed")),
          ["Draw lines from the centre to each vertex", f"Take {fs(k)} of each distance from the centre", "Join the new points"],
          ["Enlarging from the origin", "Making the shape bigger", "Measuring from the wrong centre"],
          figures=[{"type": "coordinate_grid", "x_axis": {"min": -6, "max": 9}, "y_axis": {"min": -6, "max": 8}, "shapes": [{"label": "triangle", "vertices": T}]}]))
    return out
U["Q09_U01"] = dict(type="geometry with a diagram (transformations)", method="Identify rotation, angle/direction and centre.", profile={"answer": "description"}, gen=q09a, orig="Rotation 90° anticlockwise about (−1, 0)")
U["Q09_U02"] = dict(type="geometry with a diagram (transformations)", method="Enlarge by a fractional scale factor from a centre.", profile={"answer": "integer vertices"}, gen=q09b, orig="(1,0),(3,0),(1,2)")

# ---------------- Q10 proof ----------------
def q10():
    n = sp.Symbol('n', integer=True); out = []
    for (desc, e1, e2, mult, wording) in [("two consecutive odd numbers", 2*n+1, 2*n+3, 8, "odd"), ("two consecutive multiples of 3", 3*n, 3*n+3, 9, "multiple3"), ("two consecutive multiples of 4", 4*n, 4*n+4, 16, "multiple4")]:
        d = sp.expand(e2**2 - e1**2); f = sp.factor(d)
        assert sp.simplify(d / mult).is_polynomial(n) and all(((e2**2 - e1**2).subs(n, k)) % mult == 0 for k in range(-20, 20))
        out.append(sh("new kind of consecutive numbers and new multiple" if mult != 8 else "odd numbers, multiple of 8 (pilot)", f"Prove that the difference in the squares of {desc} is always a multiple of {mult}\n\n(Total for Question 10 is 3 marks)",
          f"({e2})² − ({e1})² = {d} = {f}, a multiple of {mult}",
          ms(("M1", f"for writing expressions for {desc}, eg {e1} and {e2} oe (assuming n is any integer)"),
             ("M1", f"(dep M1) for correctly expanding the squares of both expressions, eg ({e2})² = {sp.expand(e2**2)} and ({e1})² = {sp.expand(e1**2)}, or for a correct expression using the difference of two squares", "Expressions need not be simplified for this mark"),
             ("C1", f"for a complete proof without any errors leading to eg {f} or to a statement that each term of {d} is a multiple of {mult}", "Accept any valid starting pair of expressions with a correct conclusion")),
          [f"Write the numbers as {e1} and {e2}", f"Expand: {sp.expand(e2**2)} − ({sp.expand(e1**2)})", f"= {d} = {f}"],
          ["Missing brackets when subtracting (examiner report)", "Squaring a bracket as the sum of squares (examiner report)", "Using numerical examples only"]))
    return out
U["Q10_U01"] = dict(type="algebra proof", method="Algebraic forms, expand, subtract, factorise.", profile={"answer": "factorised multiple"}, gen=q10, orig="4(2n+1)")

# ---------------- Q11 proportion ----------------
def q11():
    out = []
    specs = [("P", "q", "r", "cube root", 4, 15, 2, 64, 40, 3), ("A", "B", "C", "square root", 5, 12, 3, 36, 8, 2), ("H", "m", "n", "cube root", 6, 7, 4, 512, 12, 3)]
    for (T, w, d, rootname, w1, T1, w2, d2, T3, r) in specs:
        k = F(w1 * T1); K = F(w2) / F(round(d2 ** (1 / r)))
        assert round(d2 ** (1 / r)) ** r == d2
        w3 = k / T3; root = w3 / K; ans = root ** r
        assert ans.denominator == 1 and ans != 125 and w3.denominator != 1 or ans.denominator == 1 and ans != 125
        out.append(sh("new variables, constants and root" if r == 2 else "new variables and constants", f"{T} is inversely proportional to {w}.\n\n{w} is directly proportional to the {rootname} of {d}.\n\nWhen {w} = {w1}, {T} = {T1}\nWhen {w} = {w2}, {d} = {d2}\n\nFind the value of {d} when {T} = {T3}\n\n{d} = ......\n(Total for Question 11 is 5 marks)", str(ans),
          ms(("P1", f"for setting up an equation with a constant term, eg {T} = k/{w} or {w} = K × {rootname}({d})", "Condone the use of ∝ instead of = for the first two P marks"),
             ("P1", f"for a process to substitute values in one equation, eg {T1} = k/{w1} or k = {k} or {w2} = K × {rootname}({d2}) or K = {fs(K)} oe"),
             ("P1", f"(dep P2) for combining the two equations ft their values, eg {T} = \"{k}\" ÷ (\"{fs(K)}\" × {rootname}({d})), OR for a correct process to find {w} when {T} = {T3}, eg {w} = \"{k}\" ÷ {T3} (= {dec(w3)} oe)"),
             ("P1", f"for substitution into their formula, eg {T3} = \"{k}\" ÷ (\"{fs(K)}\" × {rootname}({d})), OR \"{dec(w3)}\" = \"{fs(K)}\" × {rootname}({d})"),
             ("A1", "cao")),
          [f"k = {w1} × {T1} = {k}", f"K = {w2} ÷ {round(d2 ** (1 / r))} = {fs(K)}", f"{w} = {k} ÷ {T3} = {dec(w3)}", f"{rootname}({d}) = {dec(root)}, so {d} = {ans}"],
          ["Treating inverse proportion as direct", f"Forgetting to {'cube' if r == 3 else 'square'} at the end", "Arithmetic errors with the fractional constant (examiner report)"]))
    return out
U["Q11_U01"] = dict(type="algebra (proportion)", method="Find both constants, chain the relationships, undo the root.", profile={"givens": "whole numbers, perfect powers", "working": "a constant that is a unit fraction; intermediate value a decimal", "answer": "whole number"}, gen=q11, orig="125")

# ---------------- Q12 velocity-time curve ----------------
Q12P = [(F(12), F(1, 2), 6, 3), (F(9), F(1, 3), 9, 3), (F(15), F(1), 6, 2)]  # v = a t − b t^2 on [0, T], gradient at t0
def q12_data(i):
    a, b, T, t0 = Q12P[i]
    v = lambda t: a * t - b * t * t
    assert a - 2 * b * T > 0
    h = F(T, 3); grad = a - 2 * b * t0
    trap = h * (v(0) / 2 + v(h) + v(2 * h) + v(3 * h) / 2)
    mid = h * (v(h / 2) + v(3 * h / 2) + v(5 * h / 2))
    pts = [[float(t) / 2, float(v(F(t, 2)))] for t in range(0, 2 * T + 1)]
    fig = [{"type": "line_graph", "x_label": "Time (t seconds)", "y_label": "Velocity (v m/s)", "x_axis": {"min": 0, "max": T, "major_step": 1, "minor_step": 0.2}, "y_axis": {"min": 0, "max": int(math.ceil(float(v(T)) / 10) * 10), "major_step": 10, "minor_step": 2}, "points": pts, "curve": "smooth curve through the points"}]
    stem = "The graph shows the velocity, v m/s, of a particle t seconds after it starts to move.\n\n[Figure: velocity-time graph]\n\n"
    return a, b, T, t0, v, h, grad, trap, mid, fig, stem
def q12a():
    out = []
    for i in range(3):
        a, b, T, t0, v, h, grad, trap, mid, fig, stem = q12_data(i)
        assert grad != 10
        out.append(sh("new curve and time point", stem + f"(a) (i) Work out an estimate of the gradient of the graph at t = {t0}\nYou must show how you get your answer.\n\n(3)", f"{dec(grad)} (accept {dec(grad - F(3,2))} to {dec(grad + F(3,2))})",
          ms(("M1", f"for a tangent drawn at t = {t0}", "A tangent must be seen to award any marks"), ("M1", "for a complete method to find the gradient from the tangent (vertical change ÷ horizontal change)", f"This mark can be awarded if the tangent is drawn at t ≠ {t0}"),
             ("A1", f"for answer in the range {dec(grad - F(3,2))} to {dec(grad + F(3,2))} or ft acceptable tangent at t = {t0}", "Award 0 marks for a correct answer with no (or incorrect) supportive working")),
          [f"Draw a tangent touching the curve at t = {t0}", "Pick two far-apart points on the tangent", "Gradient = rise ÷ run"], ["Using a chord from the origin instead of a tangent", "Reading the velocity at the point instead of the gradient"], figures=fig))
    return out
def q12b():
    out = []
    for i in range(3):
        a, b, T, t0, v, h, grad, trap, mid, fig, stem = q12_data(i)
        assert trap != 220 and trap.denominator == 1
        hs = dec(h)
        out.append(sh("new curve and time interval", stem + f"(b) Work out an estimate for the distance the particle travelled in the first {T} seconds.\nUse 3 strips of equal width.\n\n...... m\n(3)", f"{dec(trap)} m (or {dec(mid)} m by the midpoint rectangle method)",
          ms(("M1", f"for a method to find an appropriate area, eg ½ × {dec(v(h))} × {hs} or ½({dec(v(h))} + {dec(v(2*h))}) × {hs} or ½({dec(v(2*h))} + {dec(v(3*h))}) × {hs}, or for the area of at least one rectangle with height at the midpoint of the strip", "Must have one correct expression"),
             ("M1", f"for a complete method, eg ½ × {dec(v(h))} × {hs} + ½({dec(v(h))} + {dec(v(2*h))}) × {hs} + ½({dec(v(2*h))} + {dec(v(3*h))}) × {hs}", "Allow 1 error in v values used"),
             ("A1", f"for {dec(trap)} or {dec(mid)}", f"Allow {dec(mid)} only if it comes from the rectangle/midpoint method")),
          [f"Strip width {hs} s", f"Read v at t = {hs}, {dec(2*h)}, {T}: {dec(v(h))}, {dec(v(2*h))}, {dec(v(3*h))}", f"Add the trapezium areas: {dec(trap)} m"],
          ["Using strips of the wrong width", "Using only rectangles under the curve's left edge", "Misreading the velocity scale"], figures=fig))
    return out
U["Q12_U01"] = dict(type="algebra (graphs: gradient)", method="Tangent at the point, gradient = rise ÷ run.", profile={"answer": "estimate in a range"}, gen=q12a, orig="10")
U["Q12_U03"] = dict(type="algebra (graphs: area under curve)", method="Split into 3 equal strips and add trapezium areas.", profile={"givens": "integer velocities at strip edges", "answer": "whole number of metres"}, gen=q12b, orig="220")

# ---------------- Q13 recurring decimals ----------------
def q13():
    out = []
    for (d, p, qr) in [(8, 7, 36), (5, 3, 81), (4, 1, 36)]:
        x = F(d, 9); y = F(p * 99 + qr, 990); xy = x * y
        assert xy != F(5, 33) and xy.denominator > 1
        ys = f"0.{p}{qr // 10}̇{qr % 10}̇"
        out.append(sh("new recurring decimals", f"x = 0.{d}̇   y = {ys}  (the digits {qr // 10}{qr % 10} recur)\n\nWork out the value of xy.\nGive your answer as a fraction in its simplest form.\n\n(Total for Question 13 is 5 marks)", fs(xy),
          ms(("M1", f"for 10x = {d}.{d}̇ or {d}.{d}{d}… or (10x − x =) {d} or {fs(x)} oe fraction"),
             ("M1", f"for a method using two recurring decimals that leads to a terminating decimal difference, using correct multiples of y, eg 1000y − 10y = {p}{qr}.{qr}… − {p}.{qr}… (= {p*99+qr}) or {p*99+qr}/990, or 100y − y = {dec(F(p*99+qr,10))}"),
             ("A1", f"for (x =) {fs(x)} oe and (y =) {p*99+qr}/990 oe"),
             ("M1", f"for \"{fs(x)}\" × \"{p*99+qr}/990\"", f"Award 4 marks for an answer equivalent to {fs(xy)} unless from incorrect working"),
             ("A1", "cao")),
          [f"x = {fs(x)}", f"1000y − 10y = {p*99+qr}, so y = {p*99+qr}/990 = {fs(y)}", f"xy = {fs(x)} × {fs(y)} = {fs(xy)}"],
          ["Using 100y − y when one digit does not recur", "Not simplifying fully", "Treating 0.d̈ as d/10"]))
    return out
U["Q13_U01"] = dict(type="maths calculation (recurring decimals)", method="Convert each recurring decimal to a fraction, multiply, simplify.", profile={"givens": "one pure and one mixed recurring decimal", "answer": "fraction in simplest form"}, gen=q13, orig="5/33")

# ---------------- Q14 probability claim ----------------
def q14():
    out = []
    specs = [(list(range(1, 12)), "Mia", "The probability that the sum of the numbers on the two balls will be an odd number is greater than the probability that the product of the numbers will be an odd number.", "sum_odd>prod_odd"),
             (list(range(1, 9)), "Raj", "The probability that the sum of the numbers on the two balls will be an even number is greater than the probability that the product of the numbers will be an even number.", "sum_even>prod_even"),
             (list(range(2, 11)), "Ella", "The probability that the product of the numbers on the two balls will be an odd number is greater than the probability that the sum of the numbers will be an odd number.", "prod_odd>sum_odd")]
    for (balls, name, claim, key) in specs:
        N = len(balls); o = sum(b % 2 for b in balls); e = N - o; den = N * (N - 1)
        OO, OE, EO, EE = o*(o-1), o*e, e*o, e*(e-1)
        se, so, pe, po = OO + EE, OE + EO, OE + EO + EE, OO
        lhs, rhs = {"sum_odd>prod_odd": (so, po), "sum_even>prod_even": (se, pe), "prod_odd>sum_odd": (po, so)}[key]
        correct = lhs > rhs
        out.append(sh("new balls and claim; answer flips between Yes and No", f"There are {N} balls labelled {balls[0]} to {balls[-1]} in a box.\n\n{name} will take at random two balls from the box.\n\n{name} says,\n\"{claim}\"\n\nIs {name} correct?\nYou must show how you get your answer.\n\n(Total for Question 14 is 5 marks)",
          f"{'Yes' if correct else 'No'} ({lhs}/{den} and {rhs}/{den})",
          ms(("P1", f"for one of P(OO) = {o}/{N} × {o-1}/{N-1} (= {OO}/{den}), P(OE) = {o}/{N} × {e}/{N-1} (= {OE}/{den}), P(EO) = {EO}/{den}, P(EE) = {e}/{N} × {e-1}/{N-1} (= {EE}/{den})", "Accept equivalent probabilities throughout"),
             ("P1", f"for P(OO) and P(EE), or for P(OE), P(EO) and P(EE)"),
             ("P1", f"for a process to find the probability for the sum, eg {'P(OE) + P(EO)' if 'sum_odd' in key or key=='prod_odd>sum_odd' else 'P(OO) + P(EE)'} (= {so if key!='sum_even>prod_even' else se}/{den})", "Sample space diagram or listing accepted"),
             ("P1", f"for a process to work with the probability for the product, eg {'P(OO)' if 'odd' in key else '1 − P(OO)'} (= {po if 'odd' in key else pe}/{den})"),
             ("C1", f"for {'Yes' if correct else 'No'} supported by correct probabilities, eg {lhs}/{den} and {rhs}/{den}", "SC B2 for correct with-replacement probabilities and correct decision; SC B1 for with-replacement probabilities only")),
          [f"{o} odd, {e} even; picking without replacement", f"Sum odd = one odd and one even: {so}/{den}; sum even: {se}/{den}", f"Product odd = both odd: {po}/{den}; product even: {pe}/{den}", f"Compare: {lhs}/{den} vs {rhs}/{den}, so {'Yes' if correct else 'No'}"],
          ["Treating the draw as with replacement", "Forgetting OE and EO are different orders", "Deciding with no probabilities shown"]))
    assert [x['answer'][:2] for x in out].count('No') >= 1 and [x['answer'][:3] for x in out].count('Yes') >= 1
    return out
U["Q14_U01"] = dict(type="statistics (probability, without replacement)", method="Count odd/even, find combined probabilities without replacement, compare.", profile={"answer": "Yes/No with two fractions"}, gen=q14, orig="No")

# ---------------- Q15 histogram probability ----------------
def q15():
    out = []
    specs = [("lengths, in cm, of some fish", "Length (cm)", "fish", [(0, 10, 4), (10, 25, 6), (25, 40, 8), (40, 55, 10)], 15, 35, "cm", "new data set and context (pilot)"),
             ("times, in minutes, that some runners took to finish a race", "Time (minutes)", "runner", [(20, 30, 6), (30, 40, 14), (40, 60, 8), (60, 80, 2)], 35, 50, "minutes", "new data set and context"),
             ("masses, in grams, of some apples", "Mass (grams)", "apple", [(60, 80, 3), (80, 90, 12), (90, 110, 9), (110, 130, 2)], 85, 95, "grams", "new data set and context")]
    for (what, xl, item, bars, lo, hi, unit, var) in specs:
        tot = sum((b - a) * f for a, b, f in bars); ins = sum(max(0, min(b, hi) - max(a, lo)) * f for a, b, f in bars)
        p = F(ins, tot); assert p != F(13, 40) and terminates(p)
        out.append(sh(var, f"The histogram gives information about the {what}.\n\n[Figure: histogram]\n\nOne of these {item}s is taken at random.\n\nWork out an estimate for the probability that the {item} will have a {xl.split()[0].lower()} between {lo} {unit} and {hi} {unit}.\n\n(Total for Question 15 is 4 marks)", f"{ins}/{tot} oe ({dec(p)})",
          ms(("M1", "for a method to find the frequency (or area) of one relevant interval, eg " + " or ".join(f"{f} × {b-a} (= {f*(b-a)})" for a, b, f in bars), "Evidence may be seen on the diagram"),
             ("M1", "for a method to find the total frequency (or area), eg " + " + ".join(f"\"{f*(b-a)}\"" for a, b, f in bars) + f" (= {tot})"),
             ("M1", f"for a method to find the frequency (or area) between {lo} and {hi}, eg " + " + ".join(f"\"{f*(min(b,hi)-max(a,lo))}\"" for a, b, f in bars if min(b, hi) > max(a, lo)) + f" (= {ins})"),
             ("A1", f"for {ins}/{tot} oe", f"Accept any equivalent fraction, decimal {dec(p)} or percentage")),
          ["Frequency = FD × width for each bar", f"Total = {tot}", f"Between {lo} and {hi}: {ins}", f"P = {ins}/{tot}"],
          ["Using bar heights as frequencies (examiner report)", "Adding the total wrongly (examiner report)", "Not dividing by the total (examiner report)"],
          figures=[{"type": "histogram", "x_label": xl, "y_label": "Frequency density", "bars": [{"from": a, "to": b, "frequency_density": f} for a, b, f in bars]}]))
    return out
U["Q15_U01"] = dict(type="statistics (histogram probability)", method="FD × width, total, part-bars by width, divide.", profile={"givens": "integer FDs", "answer": "fraction that terminates"}, gen=q15, orig="130/400")

# ---------------- Q16 surds ----------------
def q16a():
    out = []
    for (num, r) in [(22, 11), (39, 13), (30, 6)]:
        coef = F(num, r); assert coef.denominator == 1 and (num, r) != (35, 7)
        out.append(sh("new numbers", f"(a) Rationalise the denominator of {num}/√{r}\nGive your answer in its simplest form.\n\n(2)", f"{coef}√{r}",
          ms(("M1", f"for {num}/√{r} × √{r}/√{r} (= {num}√{r}/{r})"), ("A1", f"for {coef}√{r} or √{coef**2 * r}")),
          [f"Multiply top and bottom by √{r}", f"= {num}√{r}/{r} = {coef}√{r}"], ["Multiplying only the denominator", f"Leaving {num}√{r}/{r} unsimplified"]))
    return out
def q16b():
    out = []
    for (s, m, c, e) in [(2, 3, 2, 2), (5, 3, 1, 3), (7, 2, 2, 3)]:
        expr = sp.radsimp((sp.sqrt(m*m*s) - c) / (e - sp.sqrt(s)))
        a, bterm = sp.expand(expr).as_independent(sp.sqrt(s)); b = sp.simplify(bterm / sp.sqrt(s))
        assert a.is_integer and b.is_integer and (a, b) != (7, 5)
        out.append(sh("new surds", f"(√{m*m*s} − {c}) / ({e} − √{s}) can be written in the form a + b√{s} where a and b are integers.\n\n(b) Work out the value of a and the value of b.\n\na = ......   b = ......\n(4)", f"a = {a}, b = {b}",
          ms(("B1", f"for √{m*m*s} = {m}√{s}", "B1 can be awarded whenever this is seen"),
             ("P1", f"for process to rationalise the denominator, eg (√{m*m*s} − {c})/({e} − √{s}) × ({e} + √{s})/({e} + √{s}) oe"),
             ("P1", "(dep on previous P1) for expanding terms, condone one error in numerator or denominator"),
             ("A1", f"for a = {a}, b = {b}", f"Accept {a} + {b}√{s}")),
          [f"√{m*m*s} = {m}√{s}", f"Multiply by ({e} + √{s})/({e} + √{s}); denominator {e*e} − {s} = {e*e - s}", f"Expand and simplify: {a} + {b}√{s}"],
          ["Multiplying by the same denominator instead of the conjugate", "Sign errors expanding the numerator", f"Writing √{s} × √{s} as {2*s}"]))
    return out
U["Q16_U01"] = dict(type="maths calculation (surds)", method="Multiply by √r/√r and simplify.", profile={"answer": "k√r"}, gen=q16a, orig="5√7")
U["Q16_U02"] = dict(type="maths calculation (surds)", method="Simplify the surd, multiply by the conjugate, expand, read off a and b.", profile={"answer": "integers a, b"}, gen=q16b, orig="a = 7, b = 5")

# ---------------- Q17 composite functions, one solution ----------------
def q17():
    x = sp.Symbol('x'); out = []
    for (p, q, r, s) in [(2, 5, 3, 1), (4, 2, 3, -2), (1, 4, 1, -3)]:
        g = lambda t: p - q * t; h = lambda t: r * t**2 + s; k = q
        e = sp.expand(k * g(h(x)) + h(g(x))); sol = sp.solve(e, x)
        assert sp.degree(e, x) == 1 and len(sol) == 1 and sol[0] != sp.Rational(13, 12)
        hx = f"{r if r != 1 else ''}x² {'+' if s > 0 else '−'} {abs(s)}"
        out.append(sh("new functions", f"g(x) = {p} − {q}x     h(x) = {hx}\n\nShow that  {k}gh(x) + hg(x) = 0  has just one solution for x.\n\n(Total for Question 17 is 5 marks)", f"Reduces to {e} = 0, a linear equation, so one solution (x = {sol[0]})",
          ms(("M1", f"for method to find gh(x), eg gh(x) = {p} − {q}({hx})", f"= {sp.expand(g(h(x)))}"), ("M1", f"for method to find hg(x), eg hg(x) = {r if r!=1 else ''}({p} − {q}x)² {'+' if s>0 else '−'} {abs(s)}", f"= {sp.expand(h(g(x)))}"),
             ("M1", f"(dep M2) for method to find {k}gh(x) + hg(x)"), ("M1", "for expanding all brackets correctly (need not be fully simplified)"),
             ("C1", f"for reducing to a linear equation eg {e} = 0 and stating that this gives just one solution, or stating x = {sol[0]}")),
          [f"gh(x) = {sp.expand(g(h(x)))}", f"hg(x) = {sp.expand(h(g(x)))}", f"{k}gh(x) + hg(x) = {e}", "The x² terms cancel: linear, so one solution"],
          ["Finding gh and hg the wrong way round", "Expanding (p − qx)² without the middle term", "Not stating why there is just one solution"]))
    return out
U["Q17_U01"] = dict(type="algebra show-that (functions)", method="Form both composites, combine, show the x² terms cancel, conclude one solution.", profile={"answer": "linear equation, fractional solution"}, gen=q17, orig="x = 13/12")

SKIP = {"Q12_U02": "1-mark recall: what the gradient of a velocity-time graph represents (acceleration); a shadow would only repeat the fact."}
