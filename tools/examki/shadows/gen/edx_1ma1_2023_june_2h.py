"""ExamKI shadows for Edexcel GCSE Maths 1MA1 June 2023 Paper 2H (calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2023_JUNE_2H"
U = {}; SKIP = {}
def M(s): return s.replace("-", "−")
def fm(n):
    n = F(n)
    s = f"{int(n):,}".replace(",", " ") if n.denominator == 1 else f"{float(n):,.2f}".replace(",", " ")
    return s
def tot(q, m): return f"(Total for Question {q} is {m} mark{'s' if m != 1 else ''})"
def sg(b, v="x"):
    """' + 3' or ' − 3' (b nonzero int)"""
    return f" + {b}" if b > 0 else f" − {-b}"
def lin(a, b, v="x"):
    t = (f"{'' if a == 1 else ('−' if a == -1 else a)}{v}")
    return t + (sg(b) if b else "")
def quad(a, b, c, v="x"):
    t = f"{'' if a == 1 else a}{v}²"
    if b: t += (f" + {'' if b == 1 else b}{v}" if b > 0 else f" − {'' if b == -1 else -b}{v}")
    if c: t += sg(c)
    return t
def trunc(v, dp): return math.floor(v*10**dp)/10**dp
def rng(v, dp):
    """Rule A accuracy range for v given to dp d.p.: (lo, hi) as numbers, lo < hi, v inside"""
    r = round(v, dp); t = round(trunc(v, dp + 1), dp + 1) if r > v else round(math.ceil(v*10**(dp + 1) - 1e-9)/10**(dp + 1), dp + 1); lo, hi = sorted((t, r))
    if lo == hi: hi = round(lo + 10**-(dp + 1), dp + 1)
    assert lo < hi and lo - 1e-9 <= v <= hi + 1e-9, (v, lo, hi)
    return lo, hi
def tr(v, dp=4): return f"{trunc(v, dp):.{dp}f}..."

# Q01(a) calculator evaluation (a - sqrt(b)) / (c + d^2)
def q01a():
    out = []
    for a, b, c, d in ((30, 52.41, 4, 3.2), (18, 27.35, 7, 1.8), (42, 61.58, 5, 2.7)):
        num = a - math.sqrt(b); den = c + d*d; v = num/den
        assert round(v, 7) != v and math.sqrt(b) != int(math.sqrt(b)) and 1 < v < 4 and abs(v - 1.7652) > 0.1
        t4 = trunc(v, 4)
        out.append(sh("new numbers", f"(a) Work out the value of ({a} − √{b}) / ({c} + {d}²)\nWrite down all the figures on your calculator display.\n\n(2)", f"{t4:.4f}... (calculator display {v:.8f})".replace("... (calculator display", " (calculator display"),
          ms(("M1", f"for fully evaluating the numerator or denominator, eg {num:.4f} or {den:.2f}, or digits {str(round(v, 6)).replace('.', '')[:4]}...", f"or answer of {trunc(v, 2):.2f} or {round(v, 2):.2f}"), ("A1", f"for {t4:.4f}... ({v:.5f}...)", "Answer must be given to at least 3 decimal places rounded or truncated. Check first 4 significant figures only.")),
          [f"Numerator: {a} − √{b} = {num:.5f}", f"Denominator: {c} + {d}² = {den:.2f}", f"Divide: {v:.6f}"], ["Rounding too early", "Not squaring only the decimal in the denominator (squaring c + d instead)", "Working out the square root of the whole numerator"]))
    return out
U["Q01_U01"] = dict(type="number (calculator evaluation, surd and power)", method="Evaluate numerator and denominator separately on a calculator and divide.", profile={"givens": "integers and 1 d.p./2 d.p. decimals", "answer": "non-terminating decimal between 1 and 3"}, gen=q01a, orig="1.765(2...)")

def q01b():
    out = []
    for d in ("0.8", "0.32", "0.16"):
        v = 1/F(d); assert terminates(v) and v != F(8, 5)
        out.append(sh("new number", f"(b) Work out the value of the reciprocal of {d}\n\n(1)", dec(v), ms(("B1", f"for {dec(v)} oe")), [f"Reciprocal = 1 ÷ {d}", dec(v)], ["Giving the negative of the number", "Dividing the number by 1 the wrong way round", "Writing the answer as the number divided by 10"]))
    return out
U["Q01_U02"] = dict(type="number (reciprocal of a decimal)", method="1 divided by the number.", profile={"given": "3 d.p. or 2 d.p. decimal", "answer": "terminating decimal"}, gen=q01b, orig="1.6")

# Q02 prime factors
def pfs(n):
    f = sp.factorint(n); ex = {1: "", 2: "²", 3: "³"}
    return " × ".join(f"{p}{ex[e]}" for p, e in sorted(f.items()))
def q02():
    out = []
    for n in (126, 140, 220):
        f = sp.factorint(n); lst = [p for p, e in sorted(f.items()) for _ in range(e)]; assert all(sp.isprime(p) for p in lst) and sp.prod(lst) == n and n != 60 and len(f) == 3
        out.append(sh("new number", f"Write {n} as a product of its prime factors.\n\n{tot(2, 2)}", pfs(n),
          ms(("M1", "for a complete method to find prime factors, could be shown on a complete factor tree, with no more than one error, or by division by prime factors with no more than one error, or for " + ", ".join(map(str, lst)), "Condone the inclusion of 1 for the method mark"), ("A1", f"for {' × '.join(map(str, lst))} oe", f"Accept {pfs(n)}")),
          [f"Divide or use a factor tree until every branch is prime: {', '.join(map(str, lst))}", f"Write as a product: {' × '.join(map(str, lst))}"], ["Leaving a branch of the factor tree on a composite number", "Writing commas or + signs between the factors instead of ×", "Listing all the factors"]))
    return out
U["Q02_U01"] = dict(type="number (product of prime factors)", method="Factor tree or repeated division by primes, then write as a product.", profile={"given": "3-digit integer with 3 distinct primes", "answer": "product of primes"}, gen=q02, orig="2 × 2 × 3 × 5")

# Q03 explain a ratio error (S1 correct claim; S2, S3 wrong)
def q03():
    out = []
    for item, ca, cb, n, ra, rb, claim, correct, nm in (("stickers", "red", "blue", 72, 5, 3, "red", True, "Marcus"), ("beads", "black", "white", 45, 2, 3, "black", False, "Ayesha"), ("cubes", "green", "yellow", 60, 1, 5, "green", False, "Tomasz")):
        t = ra + rb; assert n % t == 0; right = n//t*ra
        if correct:
            said = right; why = f"{ra} is {ra}/{t} of the total and {ra}/{t} of {n} is {right}"
            say = f"\"There are {said} {ca} {item} in the bag.\""; asc = f"Yes: {n} ÷ {t} = {n//t}, {n//t} × {ra} = {right} so {right} {ca} {item}"
        else:
            if ra == 1: said = n//rb; why = f"{n} ÷ {rb}"; say = f"\"There are {said} {ca} {item} in the bag because 1 is a {'fifth'} of {rb} and {n} ÷ {rb} = {said}\""
            else: said = n*ra//rb; say = f"\"There are {said} {ca} {item} in the bag because {ra} is {ra}/{rb} of {rb} and {ra}/{rb} of {n} is {said}\""
            asc = f"No: the {ca} {item} are {ra}/{t} of the total, so there are {right} {ca} {item}, not {said}"
        assert (said == right) == correct and right not in (16, 24) and said not in (16, 24)
        out.append(sh("new ratio and claim" + ("; Yes verdict" if correct else "; No verdict"), f"There are {n} {item} in a bag.\nThere are only {ca} {item} and {cb} {item} in the bag.\n\nnumber of {ca} {item} : number of {cb} {item} = {ra} : {rb}\n\n{nm} is asked how many {ca} {item} are in the bag.\n{nm} says,\n\n{say}\n\nIs {nm} correct?\nYou must give a reason for your answer.\n\n{tot(3, 1)}", asc,
          ms(("C1", f"for {'Yes' if correct else 'No'} and a valid reason, eg compares with {ra}/{t}" + ("" if correct else f" or {right} ({ca} {item})"), f"Accept: {asc}", "Not acceptable: Yes/No with no reason or an invalid reason")),
          [f"Add the parts of the ratio: {ra} + {rb} = {t}", f"{ca} is {ra}/{t} of {n} = {right}", f"Compare with {nm}'s {said}"], ["Treating the ratio as a fraction of the total with the wrong denominator", "Explaining without checking by calculation", "Giving a Yes/No answer without a reason"]))
    return out
U["Q03_U01"] = dict(type="ratio (explain an error)", method="Share the total in the ratio and compare with the claim.", profile={"answer": "verdict with reason and a correct number"}, gen=q03, orig="No (16 red counters, not 24)")

# Q04 inequalities
def q04a():
    out = []
    for lo, hi in ((-3, 6), (-7, 2), (-1, 8)):
        out.append(sh("new limits", f"{lo} ≤ n < {hi}\nn is an integer.\n\n(a) Write down the greatest possible value of n.\n\n(1)".replace("-", "−"), str(hi - 1), ms(("B1", "cao")), [f"n is less than {hi} (not equal to {hi})", f"The greatest integer is {hi - 1}"], [f"Giving {hi}, as if the < sign included {hi}", f"Giving {lo}, the smallest value"]))
    return out
def q04b():
    out = []
    for lo, hi in ((-5, 2), (-3, 3), (-2, 4)):
        out.append(sh("new limits", f"(b) On the number line below, show the inequality {lo} ≤ m < {hi}\n\n[A number line from −6 to 6 with every whole number marked, and the axis labelled m]\n\n(2)".replace("-", "−"), f"A closed (solid) circle at {lo}, an open circle at {hi}, and a line joining them".replace("-", "−"),
          ms(("C2", "for a fully correct diagram", "Condone arrow heads or line ending to denote the end of the line"), ("(C1", f"for drawing a line from {lo} to {hi}", "or (indep) for an open circle at " + str(hi), "or (indep) for a closed circle at " + str(lo) + ")")), [f"{lo} ≤ m so the circle at {lo} is closed", f"m < {hi} so the circle at {hi} is open", "Join with a line"], ["Circles the wrong way round", "Shading outside the interval"]))
    return out
def q04c():
    out = []
    for p, q, k, r in ((3, 4, 5, 7), (2, 3, 3, 5), (4, 5, 6, 10)):
        crit = F(r + k)*q/p; assert crit.denominator == 1 and crit != 25
        out.append(sh("new fraction and numbers", f"(c) Solve ({p}/{q})g − {k} < {r}\n\n(3)", f"g < {crit}",
          ms(("M1", f"for a correct first step, eg adding {k} to both sides ({p}/{q})g < {r} + {k}, or multiplying throughout by {q}, or dividing throughout by {p}", "Allow use of any inequality or an equation"), ("M1", f"for a correct second step, eg {p}g < {(r + k)*q} or ({p}/{q})g < {r + k} then g < {r + k} × {q}/{p}, or showing {crit} as the critical value", "Can be written as g = " + str(crit)), ("A1", f"for g < {crit} oe")),
          [f"Add {k}: ({p}/{q})g < {r + k}", f"Multiply by {q}: {p}g < {(r + k)*q}", f"Divide by {p}: g < {crit}"], ["Subtracting instead of adding the constant", "Multiplying by the fraction instead of its reciprocal", "Changing the inequality sign to ="]))
    return out
U["Q04_U01"] = dict(type="inequalities (integer values)", method="Read the upper limit; strict inequality excludes it.", profile={"answer": "positive integer"}, gen=q04a, orig="4")
U["Q04_U02"] = dict(type="inequalities (number line)", method="Closed circle for ≤, open for <, line between.", profile={"answer": "diagram, closed left end and open right end"}, gen=q04b, orig="closed circle at −4, open circle at 1, line between")
U["Q04_U03"] = dict(type="inequalities (solve linear with a fraction)", method="Add the constant, then multiply by the reciprocal.", profile={"answer": "integer limit, sign unchanged"}, gen=q04c, orig="g < 25")

# Q05 triangle and rectangle: area difference
def q05():
    out = []
    for c, k, w, q, r, D, x in ((8, 3, 4, 2, 2, 15, F(7, 4)), (8, 4, 4, 3, 3, 21, F(9, 4)), (6, 7, 3, 3, 1, 12, F(3, 4))):
        at = F(c*k, 2)*x; ar = w*(q*x - r); assert at - ar == D and x.denominator == 4 and x != F(5, 4) and q*x - r > 0 and at > ar
        ex = lambda cf: f"{cf}x"
        out.append(sh("new lengths and area difference", f"[Diagram: a right-angled triangle whose two shorter sides, meeting at the right angle, are {k}x cm and {c} cm, and a rectangle with sides {w} cm and ({q}x − {r}) cm]\n\nThe area of the triangle is {D} cm² greater than the area of the rectangle.\n\nWork out the value of x.\n\n{tot(5, 4)}", f"x = {dec(x)}",
          ms(("P1", f"for finding an expression for the area of one shape, eg 1/2 × {c} × {k}x (= {c*k//2}x) or {w}({q}x − {r}) (= {w*q}x − {w*r}) oe", "Condone missing brackets for the area of the rectangle"), ("P1", f"for finding an expression for the area of both shapes, eg 1/2 × {c} × {k}x and {w}({q}x − {r}) oe, or [area of triangle] − {D}, or [area of rectangle] + {D}"),
             ("P1", f"for writing a correct equation, eg 1/2 × {c} × {k}x = {w}({q}x − {r}) + {D} oe (dep on 1st P1)"), ("A1", f"for {dec(x)} oe")),
          [f"Triangle area = 1/2 × {c} × {k}x = {c*k//2}x", f"Rectangle area = {w}({q}x − {r}) = {w*q}x − {w*r}", f"{c*k//2}x = {w*q}x − {w*r} + {D}", f"x = {dec(x)}"], ["Not halving for the triangle", "Adding the difference in area to the wrong shape", "Not putting brackets round the side with x − a number"],
          figures=[{"type": "composite", "shapes": [{"type": "right_triangle", "legs": [f"{k}x", c]}, {"type": "rectangle", "sides": [w, f"{q}x − {r}"]}], "units": "cm"}]))
    return out
U["Q05_U01"] = dict(type="algebra (form and solve an equation from areas)", method="Area of triangle and rectangle, equation with a +10 difference, solve.", profile={"givens": "integers with brackets", "answer": "2 d.p. decimal (quarters)"}, gen=q05, orig="1.25")

# Q06 percentage and ratio
def q06():
    out = []
    for T, p, a, b, ca, cb, what, pick in ((600, 45, 2, 3, "plastic", "metal", "A school", 1), (720, 55, 5, 4, "cardboard", "tins", "A cafe", 1), (500, 72, 7, 3, "glass", "paper", "A town hall", 1)):
        part = F(T*p, 100); assert part % (a + b) == 0
        va, vb = part/(a + b)*a, part/(a + b)*b; ans = vb; other = va
        assert ans != 168 and ans.denominator == 1 and va != vb
        out.append(sh("new totals, percentage and ratio", f"{what} recycled {T} kg of waste last year.\n{p}% of this waste was {ca} and {cb}.\n\nweight of {ca} recycled : weight of {cb} recycled = {a} : {b}\n\nCalculate the weight of {cb} recycled.\n\n{tot(6, 3)}", f"{ans} kg",
          ms(("P1", f"for a start to the process, eg {p}/100 × {T} (= {part}) or {p} ÷ ({a} + {b}) or {T} ÷ ({a} + {b}) or [amount] × {p}/100 or [amount] × {b}/({a} + {b}), where [amount] can be any figure", "or a figure calculated using a full or partial ratio incorrectly as a first step"), ("P1", f"for a complete process to find the weight of {cb}, eg {p}/100 × {T} × {b}/({a} + {b})"), ("A1", f"for {ans}"), ("SCB2", f"for an answer of {other}")),
          [f"{p}% of {T} = {part} kg", f"Total parts {a} + {b} = {a + b}; one part = {part/(a + b)} kg", f"{cb} = {b} × {part/(a + b)} = {ans} kg"], [f"Sharing {T} kg instead of {p}% of it in the ratio", f"Giving the weight of {ca} ({other} kg)", "Using the wrong part of the ratio"]))
    return out
U["Q06_U01"] = dict(type="ratio and percentage (recycling)", method="Take the percentage of the total, then share in the ratio.", profile={"givens": "integers", "answer": "integer"}, gen=q06, orig="168")

# Q07 error interval, rounded to 1 d.p.
def q07():
    out = []
    for v in ("8.3", "15.6", "0.9"):
        x = F(v); lo, hi = x - F(1, 20), x + F(1, 20); assert x != F("12.7")
        out.append(sh("new rounded value", f"A number, d, is rounded to 1 decimal place.\nThe result is {v}\n\nComplete the error interval for d.\n\n… ≤ d < …\n\n{tot(7, 2)}", f"{dec(lo)} ≤ d < {dec(hi)}",
          ms(("B1", f"for {dec(lo)} in the correct position"), ("B1", f"for {dec(hi)} in the correct position", f"Accept {dec(hi)[:-1]}49 recurring or {dec(hi)[:-1]}4999...")), [f"Rounded to 1 d.p. so the error is ± 0.05", f"{v} − 0.05 = {dec(lo)}", f"{v} + 0.05 = {dec(hi)}"], ["Using 0.1 instead of 0.05", "Writing ≤ in place of < for the upper bound", "Writing the bounds in the wrong places"]))
    return out
U["Q07_U01"] = dict(type="number (error interval, 1 d.p.)", method="Subtract and add half the rounding unit; upper bound strict.", profile={"given": "1 d.p. decimal", "answer": "2 d.p. bounds"}, gen=q07, orig="12.65 ≤ d < 12.75")

# Q08 compound growth comparison; flip who wins
def q08():
    out = []
    for n1, v1, r1, n2, v2, r2 in (("Amir", 120000, F(5), "Beth", 124800, F(5, 2)), ("Carla", 225000, F(4), "Dev", 240000, F(3, 2)), ("Elin", 105000, F(2), "Farid", 101200, F(5))):
        a = v1*(1 + r1/100)**2; b = v2*(1 + r2/100)**2; w = n1 if a > b else n2
        a1 = v1*(1 + r1/100); b1 = v2*(1 + r2/100)
        assert abs(a - b) > 400 and w != "Rachel" and a.denominator == 1 and b.denominator == 1
        win_hi_rate = (r1 > r2) == (a > b) if r1 != r2 else None
        out.append(sh("new houses and rates; " + ("higher rate wins" if win_hi_rate else "higher start wins"), f"{n1} buys a house with a value of £{fm(v1)}\nThe value of {n1}'s house increases by {dec(r1)}% each year.\n\n{n2} buys a house with a value of £{fm(v2)}\nThe value of {n2}'s house increases by {dec(r2)}% each year.\n\nAt the end of 2 years, whose house has the greater value?\nYou must show how you get your answer.\n\n{tot(8, 4)}", f"{w} (£{fm(max(a, b))} compared with £{fm(min(a, b))})",
          ms(("P1", f"for process to begin to work with percentage for year 1 for {n1} or {n2}, eg {fm(v1)} × {dec(r1/100)} (= {fm(v1*r1/100)}) oe or {fm(v1)} × {dec(1 + r1/100)} (= {fm(a1)}) oe or {fm(v2)} × {dec(1 + r2/100)} (= {fm(b1)}) oe", f"May be implied by {fm(a1)} or {fm(b1)}"), ("P1", f"for process to use compound interest for {n1} or {n2}, eg {fm(a1)} × {dec(1 + r1/100)} (= {fm(a)}) oe or {fm(v1)} × {dec(1 + r1/100)}² oe", "Values may be rounded or truncated to 3 s.f."),
             ("P1", f"for full process to find figures to compare, eg {n1} for 2 years ({fm(a)}) and {n2} for 2 years ({fm(b)})", "Other comparisons are possible"), ("C1", f"for {w} with supporting figures, eg {fm(a)} and {fm(b)}", "or other valid conclusion with supporting comparable figures")),
          [f"{n1}: {fm(v1)} × {dec(1 + r1/100)}² = {fm(a)}", f"{n2}: {fm(v2)} × {dec(1 + r2/100)}² = {fm(b)}", f"{w} has the greater value"], ["Adding the percentage once, or twice, as simple interest (no compounding)", "Comparing the increases rather than the final values", "Not giving a conclusion with the figures"]))
    return out
U["Q08_U01"] = dict(type="percentages (compound growth, compare)", method="Multiplier for each year, compare final values, conclude.", profile={"givens": "money in whole pounds, % whole or 1 d.p.", "answer": "name with two values"}, gen=q08, orig="Rachel (£162 240 and £164 836)")

# Q09 cumulative frequency graph and median (shared data; S1 with S1)
Q09D = (  # who, lab, unit, start, width, cf
    ("the ages of 90 people in a choir", "Age (a years)", "a", "years", 10, 10, (11, 37, 65, 83, 90)),
    ("the times taken by 84 students to complete a puzzle", "Time (t minutes)", "t", "minutes", 10, 5, (9, 31, 60, 78, 84)),
    ("the masses of 72 parcels", "Mass (m kg)", "m", "kg", 0, 2, (8, 20, 41, 63, 72)))
def q09tab(who, lab, v, start, w, cf):
    rows = "\n".join(f"{start} < {v} ≤ {start + w*(i + 1)} | {c}" for i, c in enumerate(cf))
    return f"The cumulative frequency table gives information about {who}.\n\n{lab} | Cumulative frequency\n{rows}\n\n"
def q09a():
    out = []
    for who, lab, v, unit, start, w, cf in Q09D:
        pts = [(start + w*(i + 1), c) for i, c in enumerate(cf)]; assert all(cf[i] < cf[i + 1] for i in range(4))
        out.append(sh("new data", q09tab(who, lab, v, start, w, cf) + f"(a) On a grid, with {lab.split(' (')[0].lower()} from {start} to {start + 6*w if w==10 else start + 6*w} and cumulative frequency from 0 to {cf[-1] + 10 - cf[-1] % 10}, draw a cumulative frequency graph for this information.\n\n(2)", "Points plotted at " + ", ".join(f"({x}, {y})" for x, y in pts) + ", joined with a smooth curve or line segments",
          ms(("M1", "for 4 or 5 points plotted correctly from the cumulative frequency table", "Ignore to the left of the first point and to the right of the last point", "If histograms are drawn, points must be identified"), ("A1", "for a fully correct graph", "Accept a smooth curve or line segments"), ("SCB1", "if 4 or 5 points plotted not at the end but consistent within each interval and joined by a curve or line segments, providing no gradient is negative")),
          ["Plot each point at the upper end of its class", "Join the points in order"], ["Plotting at the midpoints of the classes", "Plotting the frequencies instead of the cumulative frequencies", "Joining with a ruler to the origin of the axes"]))
    return out
def q09b():
    out = []
    for who, lab, v, unit, start, w, cf in Q09D:
        n = cf[-1]; h = F(n, 2); i = next(j for j, c in enumerate(cf) if c >= h)
        c0 = cf[i - 1] if i else 0; m = start + w*i + w*(h - c0)/(cf[i] - c0); u = F(w, 10); mr = round(m/u)*u
        assert abs(m - mr) <= u/2 and i in (1, 2) and abs(float(mr) - 37) > 1 and n != 100
        pts = ", ".join(f"({start + w*(j + 1)}, {c})" for j, c in enumerate(cf))
        out.append(sh("new data", q09tab(who, lab, v, start, w, cf) + f"[A cumulative frequency graph has been drawn for this information, through the points ({start}, 0), {pts}]\n\n(b) Use your graph to find an estimate for the median {lab.split(' (')[0].lower()}.\n\n(1)", f"{dec(mr)} {unit} (accept {dec(mr - u)} to {dec(mr + u)})",
          ms(("B1", f"for an answer in the range {dec(mr - u)} to {dec(mr + u)} or ft their cumulative frequency graph")), [f"Median is at cumulative frequency {n}/2 = {dec(h)}", f"Read across to the graph then down: about {dec(mr)} {unit}"], [f"Reading at 50 (half of 100) or at {n} instead of at half of {n}", "Reading the cumulative frequency instead of the value on the horizontal axis", "Using the midpoint of the class containing the median"]))
    return out
U["Q09_U01"] = dict(type="statistics (cumulative frequency graph)", method="Plot at upper class boundaries and join.", profile={"givens": "5 classes, increasing integer cf, total 72 to 90", "answer": "graph"}, gen=q09a, orig="graph through (30, 20), (40, 48), (50, 64), (60, 75), (70, 80)")
U["Q09_U02"] = dict(type="statistics (median from a cumulative frequency graph)", method="Read across from half the total cumulative frequency.", profile={"givens": "total not 100", "answer": "estimate, integer or tenth"}, gen=q09b, orig="36 to 38")

# Q10 probability from relative frequency (shared data)
Q10D = (("biased dice", "dice", "Number on dice", (10, 12, 9, 18, 13, 18), 4, "dice", "Owen", "Zainab"), ("biased spinner with five equal-looking sections", "spinner", "Number on spinner", (9, 14, 6, 12, 9), 2, "spinner", "Callum", "Mei"), ("biased dice", "dice", "Number on dice", (6, 7, 4, 9, 5, 9), 2, "dice", "Dev", "Nadia"))
def q10tab(thing, lab, fr):
    k = len(fr)
    return f"A {thing} is {'thrown' if 'dice' in thing else 'spun'} {sum(fr)} times.\nThe table shows information about the number that the {'dice lands on' if 'dice' in thing else 'spinner lands on'} each time.\n\n{lab} | " + " | ".join(str(i + 1) for i in range(k)) + "\nFrequency | " + " | ".join(map(str, fr)) + "\n\n"
def q10a():
    out = []
    for thing, short, lab, fr, tgt, kind, n1, n2 in Q10D:
        N = sum(fr); f = fr[tgt - 1]; pr = F(f, N)**2; assert pr != F(1, 16) and F(f, N) != F(1, 4)
        verb = "throws" if kind == "dice" else "spins"; land = "land" 
        out.append(sh("new data", q10tab(thing, lab, fr) + f"{n1} {verb} the {short} twice.\n\n(a) Work out an estimate for the probability that the {short} will land on {tgt} both times.\n\n(3)", f"{fs(pr)} ({float(pr):.4f})",
          ms(("P1", f"for process to use relative frequency for landing on {tgt}, eg {f}/{N} oe"), ("P1", f"for ({f}/{N}) × ({f}/{N}) oe"), ("A1", f"for {fs(pr)} oe", f"Accept any equivalent fraction, decimal or percentage form, eg {float(pr):.4f} or {float(pr)*100:.2f}%", "Decimals must be at least 2 d.p.")),
          [f"P({tgt}) = {f}/{N} = {fs(F(f, N))}", f"Both times: {fs(F(f, N))} × {fs(F(f, N))} = {fs(pr)}"], ["Adding the probabilities instead of multiplying", "Using 1/6 (or equal chances) instead of the relative frequency", "Over-complicating the calculation by working with all the outcomes"]))
    return out
def q10b():
    out = []
    for thing, short, lab, fr, tgt, kind, n1, n2 in Q10D:
        N = sum(fr); verb = "throw" if kind == "dice" else "spin"
        out.append(sh("new data", q10tab(thing, lab, fr) + f"{n2} is going to {verb} the same {short} n times and record the number it lands on each time.\n{n2} will use the results to work out a more reliable estimate for the probability that the {short} lands on {tgt} in one {verb}.\n\n(b) What can you say about the value of n?\n\n(1)", f"n must be greater than {N}",
          ms(("C1", f"for a correct explanation", f"Acceptable examples: n must be greater than {N}; she must do it more times than {N}; n must be bigger, eg {N + 50}", "Not acceptable: n must be bigger (with no comparison); n is an integer; n is a number given by the question")), [f"More trials give a more reliable estimate", f"So n must be larger than the {N} used already"], ["Saying only that n must be bigger", "Saying that n = a particular number", "Saying the estimate will be exact"]))
    return out
U["Q10_U01"] = dict(type="probability (relative frequency, two events)", method="Relative frequency of the outcome, square it.", profile={"answer": "fraction or decimal, not 1/16"}, gen=q10a, orig="225/3600 = 1/16 = 0.0625")
U["Q10_U02"] = dict(type="probability (reliability of an estimate)", method="More trials are more reliable.", profile={"answer": "n greater than the original number of trials"}, gen=q10b, orig="n must be greater than 60")

# Q11 simultaneous equations
def eqs(a, b, c): return f"{'' if a == 1 else a}x" + (f" + {'' if b == 1 else b}y" if b > 0 else f" − {'' if b == -1 else -b}y") + f" = {c}".replace("-", "−")
def q11():
    out = []
    for e1, e2, x, y in (((5, 4, -5), (2, -6, -21), -3, F(5, 2)), ((3, 6, -9), (5, -4, -22), -4, F(1, 2)), ((6, 4, 8), (5, -6, -26), -1, F(7, 2))):
        for (a, b, c) in (e1, e2): assert a*x + b*y == c
        (a1, b1, c1), (a2, b2, c2) = e1, e2
        assert a1 % a2 and a2 % a1 and b1 % b2 and b2 % b1 and x < 0 and y > 0 and y.denominator == 2 and (x, y) != (-2, F(3, 2))
        sol = sp.solve([a1*sp.Symbol('x') + b1*sp.Symbol('y') - c1, a2*sp.Symbol('x') + b2*sp.Symbol('y') - c2]); assert sol[sp.Symbol('x')] == x and sol[sp.Symbol('y')] == sp.Rational(y.numerator, y.denominator)
        L = a1*a2; ya = b1*b2
        out.append(sh("new coefficients", f"Use algebra to solve the simultaneous equations\n\n{eqs(*e1)}\n{eqs(*e2)}\n\n{tot(11, 4)}".replace("-", "−"), f"x = {x}, y = {dec(y)}".replace("-", "−"),
          ms(("M1", f"for a correct process to eliminate one variable, eg multiplying to get equal coefficients ({a2}×first equation and {a1}×second, or {abs(b2)}×first equation and {abs(b1)}×second) (condone one arithmetic error)"), ("A1", f"for either x = {x} or y = {dec(y)} oe", "Fractions do not need to be in simplest form"),
             ("M1", "(dep M1) for substituting the found value in one of the equations, or a correct process after starting again (condone one arithmetic error)"), ("A1", f"for x = {x}, y = {dec(y)} oe"), ("SCB2", "for both correct answers if no more than 1 mark awarded", "(SCB1 for one correct answer if no marks awarded)")),
          ["Make the coefficients of one letter equal and add or subtract", f"Find one letter, then substitute: x = {x}, y = {dec(y)}"], ["Arithmetic or sign slips when subtracting equations with a negative term", "Using a calculator to solve without algebra (no marks)", "Only multiplying one equation so the coefficients still differ"]))
    return out
U["Q11_U01"] = dict(type="algebra (simultaneous linear equations)", method="Multiply both equations to match a coefficient, eliminate, substitute.", profile={"givens": "integer coefficients, neither multiple of the other", "answer": "x negative integer, y positive decimal (.5)"}, gen=q11, orig="x = −2, y = 1.5")

# Q12 rectangle in a circle: circumference
def q12():
    out = []
    for lab, a, b in (("PQRS", 6, 11), ("WXYZ", 9, 14), ("KLMN", 7, 12)):
        d = math.sqrt(a*a + b*b); v = math.pi*d; assert d != int(d) and abs(round(v, 1) - 40.2) > 0.2 and f"{v:#.3g}" != "40.2"
        r3 = float(f"{v:#.3g}"); dp12 = len(f"{v:#.3g}".split(".")[1]); lo, hi = rng(v, dp12)
        A, B, C, D = lab
        out.append(sh("new rectangle", f"[Diagram: a rectangle {lab} drawn inside a circle with centre O; all four corners {A}, {B}, {C}, {D} lie on the circle; {A}{B} = {a} cm and {B}{C} = {b} cm]\n\nThe points {A}, {B}, {C} and {D} lie on a circle, centre O.\n{lab} is a rectangle.\n{A}{B} = {a} cm   {B}{C} = {b} cm\n\nWork out the circumference of the circle.\nGive your answer correct to 3 significant figures.\n\n{tot(12, 4)}", f"{r3} cm",
          ms(("P1", f"for start of process to find the diameter or the radius of the circle, eg {a}² + {b}² (= d²) oe or ({a}² + {b}²)/2² oe"), ("P1", f"for complete process to find the diameter, eg √({a}² + {b}²) (= {d:.2f}...), or the radius ({d/2:.2f}...)", f"Accept √{a*a + b*b}"), ("P1", f"for process to find the circumference, eg π × {d:.2f}... or 2 × π × {d/2:.2f}..."), ("A1", f"for an answer in the range {lo} to {hi}", "If an answer is given in the range in working and then rounded incorrectly award full marks")),
          [f"The diagonal {A}{C} is a diameter: {a}² + {b}² = {a*a + b*b}", f"d = √{a*a + b*b} = {d:.4f}", f"C = π × {d:.4f} = {v:.3f}", f"{r3} cm"], ["Using the diagonal as the radius", "Calculating the area instead of the circumference", "Using a + b or the perimeter of the rectangle as the diameter"], figures=[{"type": "circle_with_inscribed_rectangle", "rectangle": lab, "sides": [a, b], "units": "cm"}]))
    return out
U["Q12_U01"] = dict(type="circles and Pythagoras (circumference of the circumcircle)", method="Diagonal of the rectangle is the diameter; C = πd.", profile={"givens": "integers", "answer": "3 s.f. decimal"}, gen=q12, orig="40.2")

# Q13 sine rule: angle
def q13():
    out = []
    for lab, B, c, b in (("ABC", 65, 12, 17), ("PQR", 58, 14, 19), ("XYZ", 75, 9, 16)):
        A_, B_, C_ = lab
        C = math.degrees(math.asin(c*math.sin(math.radians(B))/b)); ang = 180 - B - C; assert c < b and ang != 58.5 and abs(round(ang, 1) - ang) > 0.002 and B + C < 180
        r1 = round(ang, 1); lo, hi = rng(ang, 1)
        out.append(sh("new triangle", f"[Diagram: triangle {lab} with angle {A_}{B_}{C_} = {B}°, {A_}{B_} = {c} cm and {A_}{C_} = {b} cm]\n\n{lab} is a triangle.\n\nCalculate the size of angle {B_}{A_}{C_}.\nGive your answer correct to 1 decimal place.\n\n{tot(13, 4)}", f"{r1}°",
          ms(("P1", f"for start of process to find angle {B_}{C_}{A_}, eg {b}/sin {B} = {c}/sin {B_}{C_}{A_} or sin {B_}{C_}{A_}/{c} = sin {B}/{b}", f"Angle {B_}{C_}{A_} must be correctly identified to gain marks"), ("P1", f"for rearrangement, eg sin {B_}{C_}{A_} = {c} sin {B}/{b} (= {c*math.sin(math.radians(B))/b:.3f}...) oe or {B_}{C_}{A_} = {C:.1f}..."), ("P1", f"for complete process to find angle {B_}{A_}{C_}, eg 180 − {B} − sin⁻¹({c} sin {B}/{b})"), ("A1", f"for an answer in the range {lo} to {hi}", "If an answer is given in the range in working and then rounded incorrectly award full marks")),
          [f"Sine rule: sin {C_}/{c} = sin {B}/{b}", f"Angle {B_}{C_}{A_} = {C:.2f}°", f"Angle {B_}{A_}{C_} = 180 − {B} − {C:.2f} = {ang:.2f}°", f"{r1}°"], [f"Linking {A_}{B_} with the wrong angle (the angle opposite {A_}{B_} is at {C_}, not at {A_})", "Using the cosine rule with a wrong substitution", "Finding angle at the wrong vertex, or rounding the middle angle too early"], figures=[{"type": "triangle", "vertices": list(lab), "angle": {B_: B}, "sides": {f"{A_}{B_}": c, f"{A_}{C_}": b}}]))
    return out
U["Q13_U01"] = dict(type="trigonometry (sine rule, find an angle)", method="Sine rule for the angle opposite the shorter side, then angle sum.", profile={"givens": "integers", "answer": "1 d.p., needs rounding"}, gen=q13, orig="58.5")

# Q14 algebraic fraction by factorising (shared linear factor)
def q14():
    out = []
    for s_, t, m, n in ((4, 3, 3, 2), (5, 2, 4, 3), (2, 7, 5, 3)):
        x = sp.Symbol("x"); fac = x - s_
        num = sp.expand(fac*(x + t)); den = sp.expand(fac*(m*x + n)); assert sp.cancel(num/den) == sp.cancel((x + t)/(m*x + n)) and m > 1
        nc, dc = sp.Poly(num, x).all_coeffs(), sp.Poly(den, x).all_coeffs()
        ns, ds = quad(*[int(c) for c in nc]), quad(*[int(c) for c in dc])
        f1, f2 = f"(x {'−' if s_ > 0 else '+'} {abs(s_)})", None
        out.append(sh("new quadratics", f"Show that ({ns}) / ({ds}) can be written in the form (ax + b)/(cx + d) where a, b, c and d are integers.\n\n{tot(14, 3)}", f"({lin(1, t)})/({lin(m, n)}), so a = 1, b = {t}, c = {m}, d = {n}".replace("-", "−"),
          ms(("M1", f"for correctly factorising one expression, eg {f1}(x{sg(t)}) or {f1}({lin(m, n)})"), ("M1", "for factorising both expressions"), ("A1", f"for ({lin(1, t)})/({lin(m, n)}) oe or a = 1, b = {t}, c = {m}, d = {n}", "Shown with the common factor cancelled")),
          [f"Numerator: {ns} = {f1}(x{sg(t)})", f"Denominator: {ds} = {f1}({lin(m, n)})", f"Cancel {f1}"], ["Sign errors when factorising the numerator", "Difficulty factorising when the coefficient of x² is more than 1", "Cancelling terms (such as x²) rather than factors"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="algebra (simplify an algebraic fraction by factorising)", method="Factorise numerator and denominator, cancel the common factor.", profile={"coefficients": "integers, denominator has x² coefficient above 1", "answer": "linear over linear"}, gen=q14, orig="(x + 2)/(2x + 1)")

# Q15 quadratic nth term n^2 + bn + c
def q15():
    out = []
    for b, c in ((4, -2), (5, -4), (6, -3)):
        t = [n*n + b*n + c for n in range(1, 5)]; d1 = [t[i + 1] - t[i] for i in range(3)]; d2 = d1[1] - d1[0]; assert d2 == 2 and d1[2] - d1[1] == 2 and all(v > 0 for v in t) and (b, c) != (3, -1)
        lin_ = [t[i] - (i + 1)**2 for i in range(4)]
        out.append(sh("new sequence", f"Here are the first four terms of a quadratic sequence.\n\n{'   '.join(map(str, t))}\n\nFind an expression, in terms of n, for the nth term of this sequence.\n\n{tot(15, 3)}", f"n² + {b}n − {-c}".replace("− -", "+ "),
          ms(("M1", "for a correct start to a method to find the nth term, eg constant second differences (" + str(d2) + ") and n², or states a = 1", "Need to see constant second difference found and n²"), ("M1", f"for working with n², eg subtracting n² to get the sequence {', '.join(map(str, lin_))}", f"n² + {b}n implies M2"), ("A1", f"for n² + {b}n − {-c}")),
          [f"First differences {', '.join(map(str, d1))}; second differences {d2}", f"Second difference 2 so n²; subtract n²: {', '.join(map(str, lin_))}", f"This is {b}n − {-c}", f"nth term = n² + {b}n − {-c}"], ["Using the first differences as the coefficient of n", "Halving the second difference wrongly (it is 2, so the n² coefficient is 1)", "Forgetting the constant after subtracting n²"]))
    return out
U["Q15_U01"] = dict(type="sequences (nth term of a quadratic)", method="Second difference gives the n² coefficient; subtract and find the linear part.", profile={"givens": "4 positive integer terms", "answer": "n² + bn − c with a = 1"}, gen=q15, orig="n² + 3n − 1")

# Q16 histogram: missing bar, then total (shared data). Widths 20, 10, 10, 20; 1 cm = 5 units on the horizontal axis
Q16D = (("the number of minutes that some customers waited in a queue last Saturday", "customers", "minutes", "waiting time", F(2), (F(5, 2), F(13, 2), F(11, 2)), 28, "waited for", "customer"),
        ("the distance, in km, that some workers travelled to work last week", "workers", "km", "distance travelled", F(3, 2), (F(9, 2), F(7), F(6)), 27, "travelled", "worker"),
        ("the number of hours that some volunteers worked last month", "volunteers", "hours", "time worked", F(3), (F(7, 2), F(13, 2), F(9, 2)), 30, "worked for", "volunteer"))
W16 = (20, 10, 10, 20)
def q16bars(k, hs, f4):
    fr = [k*F(w, 5)*h for w, h in zip(W16[:3], hs)]; h4 = F(f4)/(k*F(W16[3], 5))
    return fr, h4
def q16a():
    out = []
    for d in Q16D:
        what, who, unit, nm, k, hs, f4, vp, one = d; fr, h4 = q16bars(k, hs, f4)
        assert all(x.denominator == 1 for x in fr) and h4.denominator in (1, 2) and h4 != F(12, 5) and h4.denominator == 2
        bars = ", ".join(f"{a} to {b} {unit}: {dec(h)} cm" for (a, b), h in zip(((0, 20), (20, 30), (30, 40)), hs))
        out.append(sh("new data and scale", f"The histogram gives information about {what}.\nThe histogram is incomplete.\n\n[Histogram: the horizontal axis shows the {nm} in {unit}, with 1 cm representing 5 {unit}. The frequency density axis has no scale. The bars drawn have these heights: {bars}. The bar from 40 to 60 {unit} has not been drawn.]\n\n{fr[2]} {who} {vp} between 30 and 40 {unit}.\n{f4} {who} {vp} between 40 and 60 {unit}.\n\n(a) Use this information to complete the histogram. Give the height, in cm, of the bar you need to draw.\n\n(2)", f"A bar from 40 to 60 {unit} with height {dec(h4)} cm",
          ms(("M1", f"for using area to represent frequency, eg {dec(F(W16[2], 5)*hs[2])} (cm²) represents {fr[2]} ({who}), or for showing the correct scale on the frequency density axis, or correct process to find the height of the bar, eg {f4} ÷ (the scale) or frequency density {f4}/20"), ("A1", f"cao: bar of height {dec(h4)} cm drawn for the interval 40 to 60", "Can ignore the scale if the bar is correct")),
          [f"30 to 40 bar: width {W16[2]//5} cm, height {dec(hs[2])} cm, area {dec(F(W16[2], 5)*hs[2])} cm² represents {fr[2]}", f"1 cm² represents {dec(k)} {who}", f"40 to 60 bar has width 4 cm and represents {f4}: area {dec(F(f4)/k)} cm², height {dec(h4)} cm"], ["Using the frequency as the height", "Not using the class width (20 compared with 10)", "Using the wrong scale for the frequency density"],
          figures=[{"type": "histogram", "x_label": f"{nm} ({unit})", "bars": [{"from": a, "to": b, "height_cm": float(h)} for (a, b), h in zip(((0, 20), (20, 30), (30, 40)), hs)], "x_scale": f"1 cm = 5 {unit}"}]))
    return out
def q16b():
    out = []
    for d in Q16D:
        what, who, unit, nm, k, hs, f4, vp, one = d; fr, h4 = q16bars(k, hs, f4); total = sum(fr) + f4
        bars = ", ".join(f"{a} to {b} {unit}: {dec(h)} cm" for (a, b), h in zip(((0, 20), (20, 30), (30, 40), (40, 60)), list(hs) + [h4]))
        out.append(sh("new data and scale", f"The histogram gives information about {what}.\n\n[Histogram: the horizontal axis shows the {nm} in {unit}, with 1 cm representing 5 {unit}. The frequency density axis has no scale. The bar heights are: {bars}.]\n\n{fr[2]} {who} {vp} between 30 and 40 {unit}.\nNo {one} {vp} more than 60 {unit}.\n\n(b) Work out the total number of {who}.\n\n(2)", str(total),
          ms(("M1", f"ft their histogram for method to find total frequency, eg {fr[0]} + {fr[1]} + {fr[2]} + {f4} oe, or for method to find the total area under the histogram, eg (4 × {dec(hs[0])}) + (2 × {dec(hs[1])}) + (2 × {dec(hs[2])}) + (4 × {dec(h4)}) (= {dec(sum(F(w, 5)*h for w, h in zip(W16, list(hs) + [h4])))}) oe", "Condone 1 error in reading frequency density values or measurements"), ("A1", f"for {total} ft")),
          [f"1 cm² represents {dec(k)} {who} (from the 30 to 40 bar)", f"Frequencies: {fr[0]}, {fr[1]}, {fr[2]}, {f4}", f"Total = {total}"], ["Adding the bar heights", "Using the heights without the class widths", "Using a wrong scale factor for the area"],
          figures=[{"type": "histogram", "x_label": f"{nm} ({unit})", "bars": [{"from": a, "to": b, "height_cm": float(h)} for (a, b), h in zip(((0, 20), (20, 30), (30, 40), (40, 60)), list(hs) + [h4])], "x_scale": f"1 cm = 5 {unit}"}]))
    return out
U["Q16_U01"] = dict(type="statistics (histogram, find a missing bar)", method="Area represents frequency: find the scale from a known bar, height = frequency ÷ (scale × width).", profile={"givens": "bar heights 1 d.p. in cm", "answer": "height with 1 d.p."}, gen=q16a, orig="2.4 cm (fd 1.2)")
U["Q16_U02"] = dict(type="statistics (histogram, total frequency)", method="Convert each bar to a frequency using the scale and sum.", profile={"answer": "integer"}, gen=q16b, orig="120")

# Q17 iteration
Q17D = ((("x⁴ − 2x² − 7 = 0", "x⁴ = 2x² + 7", "⁴√(2x² + 7)", lambda x: (2*x*x + 7)**0.25, 1.5, "x⁴ − 2x² − 7 = 0 can be written in the form x = ⁴√(2x² + 7)")),
        (("x³ − 2x − 9 = 0", "x³ = 2x + 9", "∛(2x + 9)", lambda x: (2*x + 9)**(1/3), 2.0, "x³ − 2x − 9 = 0 can be written in the form x = ∛(2x + 9)")),
        (("x⁴ − 3x² − 5 = 0", "x⁴ = 3x² + 5", "⁴√(3x² + 5)", lambda x: (3*x*x + 5)**0.25, 1.8, "x⁴ − 3x² − 5 = 0 can be written in the form x = ⁴√(3x² + 5)")))
def q17a():
    out = []
    for eq, mid, form, f, x0, stmt in Q17D:
        out.append(sh("new equation", f"(a) Show that the equation {stmt}\n\n(1)", f"{eq} → {mid} → x = {form}",
          ms(("C1", f"for showing the rearrangement, must see {mid} leading to x = {form}", "Can work backwards")), [f"Add the term to both sides: {mid}", f"Take the root of both sides: x = {form}"], ["Not showing the intermediate line", "Taking the root of each term separately"], cw="Show that"))
    return out
def q17b():
    out = []
    for eq, mid, form, f, x0, stmt in Q17D:
        xs = [x0]
        for _ in range(3): xs.append(f(xs[-1]))
        x3 = xs[3]; assert 1 < x3 < 3 and abs(x3 - 1.669763088) > 0.1 and round(x3, 8) != x3 and abs(xs[3] - xs[2]) < abs(xs[2] - xs[1]) < abs(xs[1] - xs[0])
        lo, hi = rng(x3, 3) if False else (trunc(x3, 4), round(trunc(x3, 4) + 0.0001, 4)); assert lo <= x3 <= hi
        sub = lambda v: __import__("re").sub(r"(\d)x", r"\1 × x", form).replace("x", v if isinstance(v, str) else f"{v:.4f}")
        out.append(sh("new equation and start value", f"(b) Starting with x₀ = {dec(x0, 1)}\nuse the iteration formula xₙ₊₁ = {form.replace('x', 'xₙ')} three times to find an estimate for a solution of {eq}\n\n(3)".replace("xₙ²", "xₙ²"), f"{tr(x3, 5)}",
          ms(("M1", f"for substitution to find x₁, eg {sub(dec(x0, 1))} (= {tr(xs[1])})"), ("M1", f"for substitution to find x₂, eg {sub(trunc(xs[1], 4))} (= {tr(xs[2])})"), ("A1", f"for an answer in the range {lo:.4f} to {hi:.4f} or {round(x3, 3):.3f}", "If a correct value is given and then rounded or rounded incorrectly award full marks")),
          [f"x₁ = {tr(xs[1], 5)}", f"x₂ = {tr(xs[2], 5)}", f"x₃ = {tr(xs[3], 5)}"], ["Going beyond x₃", "Starting from x₁ instead of x₀, or stopping at x₂", "Rounding the intermediate values too early"], cw=None))
    return out
U["Q17_U01"] = dict(type="algebra (show a rearrangement)", method="Rearrange to isolate x⁴ (or x³) then take the root.", profile={"answer": "shown"}, gen=q17a, orig="x⁴ = x² + 5, x = ⁴√(x² + 5)")
U["Q17_U02"] = dict(type="algebra (iteration, three iterations)", method="Substitute x₀ into the formula three times, keeping the full calculator value.", profile={"answer": "decimal shown to 5 d.p. with dots"}, gen=q17b, orig="1.669763088")

# Q18 ratio equations: a:c and b:c, show (a + b):(b + c)
def q18():
    out = []
    for (x, y, p1, q1), (u, v, p2, q2) in (((5, 7, 2, 3), (3, 5, 2, 7)), ((2, 7, 3, 5), (2, 3, 7, 5)), ((1, 3, 4, 5), (7, 5, 2, 3))):
        r1, s1, r2, s2 = p1*x, q1*y, p2*u, q2*v
        assert math.gcd(r1, s1) == 1 and math.gcd(r2, s2) == 1
        A, B, C = x*v, u*y, y*v; g = math.gcd(math.gcd(A, B), C); A, B, C = A//g, B//g, C//g
        s_, t_ = A + B, B + C; gg = math.gcd(s_, t_); T1, T2 = s_//gg, t_//gg
        assert F(r1, s1) == F(p1*A, q1*C) and F(r2, s2) == F(p2*B, q2*C) and gg > 1 and (T1, T2) != (17, 20)
        out.append(sh("new ratios", f"{p1}a : {q1}c = {r1} : {s1}\n{p2}b : {q2}c = {r2} : {s2}\n\nShow that a + b : b + c = {T1} : {T2}\n\n{tot(18, 3)}", f"a : b : c = {A} : {B} : {C}, so a + b : b + c = {s_} : {t_} = {T1} : {T2}",
          ms(("M1", f"for start to method to find a ratio connecting 2 of a, b and c, eg a : c = {x} : {y} oe or b : c = {u} : {v} oe, or for start to method to combine ratios, eg a common c"), ("M1", f"for method to find a : b : c, eg {A} : {B} : {C} oe, or for method to write a + b : b + c in terms of one variable"), ("A1", f"for a + b : b + c = {s_} : {t_} oe leading to the result", f"{s_} : {t_} may be seen as the unsimplified form")),
          [f"From the first ratio, a : c = {x} : {y}", f"From the second ratio, b : c = {u} : {v}", f"Make c the same: a : b : c = {A} : {B} : {C}", f"a + b : b + c = {s_} : {t_} = {T1} : {T2}"], ["Combining the ratios without making the common term equal", "Adding the numbers in the given ratios", "Assigning a ratio to the wrong letters"], cw="Show that"))
    return out
U["Q18_U01"] = dict(type="ratio (combining ratios, show that)", method="Reduce each ratio to a : c and b : c, equalise c, form a : b : c.", profile={"givens": "integer ratios", "answer": "ratio in simplest form"}, gen=q18, orig="17 : 20")

# Q19 bounds in a right-angled triangle (given to the nearest mm); sin, tan, cos
def q19():
    out = []
    for lab, kind, v1, v2 in (("PQR", "sin", F("7.4"), F("11.8")), ("XYZ", "tan", F("6.8"), F("9.4")), ("DEF", "cos", F("8.9"), F("13.7"))):
        h = F(1, 20); A_, B_, C_ = lab; d1, d2 = dec(v1), dec(v2)
        if kind == "sin": num, den = v1 - h, v2 + h; ratio = num/den; ang = math.degrees(math.asin(ratio)); dsc = f"{A_}{B_} = {d1} cm and {A_}{C_} = {d2} cm, where {A_}{C_} is the longest side"; fn = f"sin x = {A_}{B_}/{A_}{C_}"; used = f"lower bound of {A_}{B_} ({dec(num)}) and upper bound of {A_}{C_} ({dec(den)})"; stat = f"{A_}{B_} = {d1} cm correct to the nearest mm.\n{A_}{C_} = {d2} cm correct to the nearest mm."; pos = f"x is the angle at {C_}; {A_}{B_} is opposite x and {A_}{C_} is the hypotenuse"
        elif kind == "tan": num, den = v1 - h, v2 + h - 0; num, den = v1 - h, v2 + h; ratio = num/den; ang = math.degrees(math.atan(ratio)); fn = f"tan x = {A_}{B_}/{B_}{C_}"; used = f"lower bound of {A_}{B_} ({dec(num)}) and upper bound of {B_}{C_} ({dec(den)})"; stat = f"{A_}{B_} = {d1} cm correct to the nearest mm.\n{B_}{C_} = {d2} cm correct to the nearest mm."; pos = f"x is the angle at {C_}; {A_}{B_} is opposite x and {B_}{C_} is adjacent to x"
        else: num, den = v1 + h, v2 - h; ratio = num/den; ang = math.degrees(math.acos(ratio)); fn = f"cos x = {B_}{C_}/{A_}{C_}"; used = f"upper bound of {B_}{C_} ({dec(num)}) and lower bound of {A_}{C_} ({dec(den)})"; stat = f"{B_}{C_} = {d1} cm correct to the nearest mm.\n{A_}{C_} = {d2} cm correct to the nearest mm."; pos = f"x is the angle at {C_}; {B_}{C_} is adjacent to x and {A_}{C_} is the hypotenuse"
        assert ratio < 1 and abs(ang - 46.989) > 1 and round(ang, 3) != ang
        lo = trunc(ang, 2); hi = max(round(ang, 1), round(lo + 0.01, 2))
        side = {"sin": f"{A_}{B_} = {d1} cm and {A_}{C_} = {d2} cm", "tan": f"{A_}{B_} = {d1} cm and {B_}{C_} = {d2} cm", "cos": f"{B_}{C_} = {d1} cm and {A_}{C_} = {d2} cm"}[kind]
        out.append(sh(f"new triangle and ratio ({kind})", f"[Diagram: {lab} is a right-angled triangle with the right angle at {B_}; angle {A_}{C_}{B_} is marked x. {pos}.]\n\n{lab} is a right-angled triangle.\n\n{stat}\n\nCalculate the lower bound for the size of the angle marked x.\nYou must show all your working.\n\n{tot(19, 3)}", f"{ang:.3f}...°",
          ms(("B1", f"for stating at least one bound, eg {dec(v1 - h)} or {dec(v1 + h)} or {dec(v2 - h)} or {dec(v2 + h)}", "Accept a bound seen in working or on the diagram"), ("P1", f"for correct use of lower and upper bounds, eg {fn.replace('x = ', 'x = (', 1) if False else fn} using the {used}"), ("A1", f"for an answer in the range {lo:.2f} to {hi:.2f} from correct working", "Answer only awards no marks")),
          [f"{fn}", f"For the lower bound of x use the {used}", f"x = {ang:.3f}...°"], ["Using the stated lengths, not the bounds", "Using both lower bounds, or the wrong bound for the side", "Rounding a bound or an intermediate value too early"], figures=[{"type": "right_triangle", "vertices": list(lab), "right_angle": B_, "angle_marked": {C_: "x"}, "sides": side}]))
    return out
U["Q19_U01"] = dict(type="bounds (lower bound of an angle)", method="Choose the bound of each length that minimises the angle, then inverse trig.", profile={"givens": "1 d.p. lengths", "answer": "decimal degrees, trailing digits"}, gen=q19, orig="46.989...")

# Q20 vectors: M on a side with ratio
def q20():
    out = []
    for lab, m, n in (("ABC", 3, 4), ("PQR", 1, 3), ("XYZ", 5, 3)):
        A_, B_, C_ = lab; t = m + n; ca, cb = F(n, t), F(m, t)
        assert (ca, cb) != (F(3, 5), F(2, 5)) and ca > 0 and cb > 0
        a, b = sp.symbols("a b"); AB = a - b; MC = -F(m, t)*AB + a
        assert sp.expand(MC - (sp.Rational(ca.numerator, ca.denominator)*a + sp.Rational(cb.numerator, cb.denominator)*b)) == 0
        ans = f"({fs(ca)})a + ({fs(cb)})b"
        out.append(sh("new letters and ratio", f"[Diagram: {lab} is a triangle with {A_}{C_} along the base and {B_} at the top. The vector from {A_} to {C_} is a, and the vector from {B_} to {C_} is b. M is a point on {A_}{B_}.]\n\n{lab} is a triangle.\n\nvector {A_}{C_} = a     vector {B_}{C_} = b\n\nM is the point on {A_}{B_} such that {A_}M : M{B_} = {m} : {n}\n\nExpress vector M{C_} in terms of a and b.\nGive your answer in its simplest form.\n\n{tot(20, 4)}", ans,
          ms(("P1", f"for process to find vector {A_}{B_} (= a − b) or {B_}{A_} (= b − a)"), ("P1", f"for process to find vector {A_}M or M{B_}, eg {A_}M = {m}/{t} (a − b) or M{B_} = {n}/{t} (a − b)"), ("P1", f"for complete process to find M{C_} in terms of a and b, eg M{A_} + {A_}{C_}, or M{B_} + {B_}{C_}, eg ({n}/{t})(a − b) + b"), ("A1", f"for ({fs(ca)})a + ({fs(cb)})b oe, eg 1/{t} ({n}a + {'' if m == 1 else m}b)", "Accept decimals instead of fractions")),
          [f"{A_}{B_} = {A_}{C_} + C{B_} = a − b", f"M{B_} = {n}/{t} of {A_}{B_} = ({fs(F(n, t))})(a − b)", f"M{C_} = M{B_} + {B_}{C_} = ({fs(F(n, t))})(a − b) + b = {ans}"], ["Adding the wrong vectors to get the route", "Using the ratio parts as the fraction of the line (e.g. m/n instead of m/(m + n))", "Sign errors with vectors pointing the opposite way"], figures=[{"type": "triangle_vectors", "vertices": list(lab), "vectors": {f"{A_}{C_}": "a", f"{B_}{C_}": "b"}, "M_on": f"{A_}{B_}", "ratio": f"{m}:{n}"}], cw="Express"))
    return out
U["Q20_U01"] = dict(type="vectors (express a vector using a ratio on a side)", method="Find the side vector, use the ratio, add vectors on a route.", profile={"answer": "fractional coefficients of a and b, both positive"}, gen=q20, orig="(3/5)a + (2/5)b")

# Q21 transformations of a piecewise-linear graph (shared f)
Q21D = (([(-5, 0), (-3, 2), (-1, 2), (0, 0)], 3), ([(-4, 1), (-3, 3), (-1, 3), (0, 1)], 5), ([(-6, 0), (-4, 1), (-2, 1), (0, 3)], 4))
def q21stem(f, nm):
    pts = ", ".join(f"({x}, {y})" for x, y in f)
    return f"[Graph of y = f(x) drawn on a grid with x from −6 to 6 and y from −5 to 5. It is made of straight line segments joining the points {pts}.]\n\n".replace("(-", "(−").replace(", -", ", −")
def q21a():
    out = []
    for f, k in Q21D:
        new = [(x, y - k) for x, y in f]; assert all(y < 0 for _, y in new) and min(y for _, y in new) >= -5 and new != [(-3, -4), (-2, -3), (-1, -3), (0, -4)]
        out.append(sh("new graph and translation", "Here is the graph of y = f(x)\n" + q21stem(f, "f") + f"(a) On the grid below, draw the graph of y = f(x) − {k}\n\n(1)", "A graph through " + ", ".join(f"({x}, {y})" for x, y in new),
          ms(("B1", "cao", "Allow a freehand sketch provided the intention is clear. " + ", ".join(f"({x}, {y})" for x, y in new))), [f"f(x) − {k} translates the graph down by {k}", "Subtract " + str(k) + " from every y-coordinate"], ["Translating sideways", "Translating up instead of down", "Reflecting the graph"], figures=[{"type": "line_graph", "points": [list(p) for p in f], "x_range": [-6, 6], "y_range": [-5, 5]}]).copy() if True else None)
    return out
def q21b():
    out = []
    for f, k in Q21D:
        new = [(-x, y) for x, y in f]; assert all(x >= 0 for x, _ in new) and new != [(0, 0), (1, 1), (2, 1), (3, 0)]
        out.append(sh("new graph", "Here is the graph of y = f(x)\n" + q21stem(f, "f") + "(b) On the grid below, draw the graph of y = f(−x)\n\n(1)", "A graph through " + ", ".join(f"({x}, {y})" for x, y in new),
          ms(("B1", "cao", "Allow a freehand sketch provided the intention is clear. " + ", ".join(f"({x}, {y})" for x, y in new))), ["f(−x) is a reflection in the y-axis", "Change the sign of every x-coordinate"], ["Reflecting in the x-axis", "Translating the graph", "Changing the sign of both coordinates"], figures=[{"type": "line_graph", "points": [list(p) for p in f], "x_range": [-6, 6], "y_range": [-5, 5]}]))
    return out
U["Q21_U01"] = dict(type="graphs (translate y = f(x) − k)", method="Subtract k from each y-coordinate.", profile={"givens": "vertices on integer grid, all x ≤ 0", "answer": "graph, all y negative"}, gen=q21a, orig="(−3, −4), (−2, −3), (−1, −3), (0, −4)")
U["Q21_U02"] = dict(type="graphs (reflect y = f(−x))", method="Reflect in the y-axis: negate every x-coordinate.", profile={"givens": "vertices on integer grid, all x ≤ 0", "answer": "graph in positive x"}, gen=q21b, orig="(0, 0), (1, 1), (2, 1), (3, 0)")

# Q22 probability: at least one of each colour in n picks with replacement
def q22():
    out = []
    for c1, c2, k, nm, it in (("black", "white", 3, "Imani", "bead"), ("green", "yellow", 2, "Joel", "button"), ("red", "blue", 5, "Lucia", "marble")):
        pa, pb = F(k, k + 1), F(1, k + 1); n = sp.Symbol("n")
        ans = f"1 − ({fs(pa)})ⁿ − ({fs(pb)})ⁿ"; assert pa + pb == 1 and (pa, pb) != (F(4, 5), F(1, 5))
        out.append(sh("new colours and ratio", f"There are only {c1} {it}s and {c2} {it}s in a bag.\n\nThe number of {c1} {it}s is {'twice' if k == 2 else ('three times' if k == 3 else 'five times')} the number of {c2} {it}s.\n\n{nm} takes at random one {it} from the bag.\n{nm} records the colour of the {it} and then puts it back in the bag.\n{nm} does this n times, where n ≥ 2\n\nWrite down an expression, in terms of n, for the probability that {nm} gets a {c1} {it} at least once and a {c2} {it} at least once.\n\n{tot(22, 2)}", ans,
          ms(("P1", f"for start to the process, eg P(at least one {c1} and at least one {c2}) = 1 − P(all {c1}) − P(all {c2}) oe, or P(all {c1}) = ({fs(pa)})ⁿ oe or P(all {c2}) = ({fs(pb)})ⁿ oe"), ("A1", f"for 1 − ({fs(pa)})ⁿ − ({fs(pb)})ⁿ oe")),
          [f"P({c1}) = {fs(pa)} and P({c2}) = {fs(pb)}", f"The only ways to fail are all {c1} or all {c2}", f"P = 1 − ({fs(pa)})ⁿ − ({fs(pb)})ⁿ"], ["Using only 1 − P(all of one colour)", "Writing P as a multiple of n instead of a power", "Using the ratio parts as the probabilities"]))
    return out
U["Q22_U01"] = dict(type="probability (at least one of each, with replacement)", method="1 − P(all one colour) − P(all the other colour).", profile={"answer": "expression in n with fractional bases"}, gen=q22, orig="1 − (4/5)ⁿ − (1/5)ⁿ")

# Q23 similar triangles: ratio of areas (a different length ratio each time)
def q23():
    out = []
    for p, q, r in ((2, 1, 3), (1, 1, 2), (1, 3, 2)):
        L1, L2, L3 = p, p + q, p + q + r; a1, a2, a3 = L1**2, L2**2 - L1**2, L3**2 - L2**2; g = math.gcd(math.gcd(a1, a2), a3); assert g == 1 and (a1, a2, a3) != (1, 8, 27)
        out.append(sh("new length ratio", f"[Diagram: three similar triangles ABG, ACF and ADE with the same vertex A. ABCD is a straight line and AGFE is a straight line. GB, FC and ED are parallel.]\n\nHere are three similar triangles, ABG, ACF and ADE.\n\nABCD and AGFE are straight lines.\n\nAB : BC : CD = {p} : {q} : {r}\n\nShow that\narea of ABG : area of BCFG : area of CDEF = {a1} : {a2} : {a3}\n\n{tot(23, 3)}", f"Lengths AB : AC : AD = {L1} : {L2} : {L3}, areas of triangles {L1**2} : {L2**2} : {L3**2}, so {a1} : {a2} : {a3}",
          ms(("M1", f"for start to process using ratio, eg {p} : {p} + {q} : {p} + {q} + {r} (= {L1} : {L2} : {L3})", "Values may not be seen in a ratio, can still award M marks. May be seen combined with algebra"), ("M1", f"for process to write down the ratio of areas of triangles, eg {L1}² : {L2}² : {L3}² (= {L1**2} : {L2**2} : {L3**2})"), ("C1", f"for correct working leading to the answer, eg {L1**2} : {L2**2} − {L1**2} : {L3**2} − {L2**2} = {a1} : {a2} : {a3}")),
          [f"Lengths AB : AC : AD = {L1} : {L2} : {L3}", f"Area scale factors are squared: {L1**2} : {L2**2} : {L3**2}", f"Subtract to get the quadrilaterals: {a1} : {L2**2} − {L1**2} : {L3**2} − {L2**2} = {a1} : {a2} : {a3}"], [f"Squaring the given ratio {p} : {q} : {r} instead of the cumulative lengths", "Cubing the length ratio", "Forgetting to subtract the smaller triangle's area from the larger"], cw="Show that"))
    return out
U["Q23_U01"] = dict(type="similarity (areas of similar triangles, show that)", method="Cumulative length ratio, square for area, subtract for the trapezia.", profile={"givens": "integer ratio of three parts", "answer": "3-part integer ratio"}, gen=q23, orig="1 : 8 : 27")

# Q24 ring of 8 regular octagons enclosing a star-shaped region; side L = k a
def q24():
    out = []
    a, r2 = sp.symbols("a"), sp.sqrt(2)
    for k, var, unit, ctx, sidetxt in ((2, "a", "", "tiles", "2a"), (3, "x", "", "paving slabs", "3x"), (5, None, "cm", "tiles", "5 cm")):
        L = k*sp.Symbol(var) if var else sp.Integer(k)
        area = sp.expand((L*(2 + r2))**2 + 4*L**2/2); assert sp.simplify(area - 4*k**2*(2 + r2)*(sp.Symbol(var)**2 if var else 1)) == 0
        p = 4*k*k; Lb = f"({sidetxt})"; hk = str(k*k//2) if k*k % 2 == 0 else (f"({k*k}/2)" if var else f"{k*k/2:g}"); vs = f"{var}²" if var else ""; Ls = sidetxt
        form = f"p(2 + √2){vs}" if not var else f"p(2 + √2){vs}"
        ans = f"{p}(2 + √2){vs}" + (f" {unit}²" if unit else "")
        assert p != 4
        out.append(sh("new side length" + (" (numerical)" if not var else ""), f"[Diagram: 8 identical regular octagonal {ctx}, each with two horizontal and two vertical sides, all sides of length {Ls}, are arranged in four pairs round a centre point. The top pair sit side by side in a row and share a whole vertical side; the bottom pair do the same. The left pair sit one above the other in a column and share a whole horizontal side; the right pair do the same. Each octagon of one pair touches the nearest octagon of the next pair at a single vertex. The inner sides of the 8 octagons enclose a shaded shape made of a square (its four corners are the four vertices where neighbouring pairs touch) with a triangular point added on each side of the square; the tip of each point is the inner end of the side shared by a pair.]\n\nThe diagram shows 8 identical regular octagons joined to enclose a shaded shape.\n\nEach octagon has sides of length {Ls}.\n\nFind an expression for the area of the shaded shape" + (" in terms of " + var if var else "") + f".\nGive your answer in the form {form}" + (f" {unit}²" if unit else "") + " where p is an integer.\nYou must show all your working.\n\n" + tot(24, 5), ans,
          ms(("P1", "for process to find area required and identifying 135° or 45° or 90° angle(s), eg splitting the shape into a square and 4 triangles and an angle relevant to the triangle clearly identified", "90° must be in a triangle to gain credit. May be seen on diagram"), ("P1", f"for process to find the area of a relevant triangle, eg 1/2 × {Ls} × {Ls} (= {hk}{vs}{' ' + unit + '²' if unit else ''}), using 45° or 90°, or the area of a square made from 2 small triangles", "May be seen as the area of 2 squares (from 4 small triangles)"),
             ("P1", f"for process to find the length of the square, eg {Ls} + {Ls} + √({Lb}² + {Lb}²) (= {2*k}{var or ''} + {k}{var or ''}√2)", f"Accept {float(k*(2 + math.sqrt(2))):.2f}{var or ''}"), ("P1", f"for process to find the total area, eg (\"{2*k}{var or ''} + {k}{var or ''}√2\")² + 4 × \"{hk}{vs}\"", f"Accept the exact form above or a decimal form, eg (\"{k*(2 + math.sqrt(2)):.4g}{var or ''}\")² + 4 × \"{hk}{vs}\""), ("A1", f"(dep on P3) for {p}(2 + √2){vs}", "Answer only awards no marks. Accept p = " + str(p) + " if supported by correct working")),
          [f"Shape = a square plus 4 right-angled isosceles triangles", f"Square side = {Ls} + {Ls} + {k}{var or ''}√2{' cm' if unit else ''} = {k}(2 + √2){var or ''}", f"Triangles: 4 × 1/2 × {Ls} × {Ls} = {2*k*k}{vs}", f"Total = ({k}(2 + √2){var or ''})² + {2*k*k}{vs} = {p}(2 + √2){vs}"], ["Using the wrong angle (135° or 45°) so the triangle is wrong", "Forgetting the square's side includes the diagonal side of the triangles", "Leaving the answer as a decimal or not factorising to the required form"]))
    return out
U["Q24_U01"] = dict(type="geometry (area of an enclosed shape from regular octagons, exact surd)", method="Split into a square and four right-angled isosceles triangles; use the octagon's side.", profile={"givens": "side as an algebraic or numerical multiple", "answer": "p(2 + √2) with integer p"}, gen=q24, orig="4(2 + √2)a²")
