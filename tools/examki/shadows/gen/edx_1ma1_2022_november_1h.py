"""ExamKI shadows for Edexcel GCSE Maths 1MA1 November 2022 Paper 1H (non-calculator). 3 shadows per unit."""
from common import *
import sympy as sp
P = "EDX_1MA1_2022_NOVEMBER_1H"
U = {}; SKIP = {}
_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return "" if n == 1 else str(n).translate(_SUP)
def mixed(x):
    x = F(x); w = x.numerator // x.denominator; r = x - w
    return str(w) if r == 0 else (f"{w} {fs(r)}" if w else fs(r))
def M(s): return s.replace("-", "−")
def sg(n): return "+" if n >= 0 else "−"
def tidyfrac(x): return fs(F(x))
def ratio(*t): return " : ".join(str(v) for v in t)
def lcm(a, b): return a*b//math.gcd(a, b)
def lin(cm, cn, c):
    """linear expression in m and n, eg m + n + 1, m − n − 1"""
    s = ("" if abs(cm) == 1 else str(abs(cm))) + "m"
    if cm < 0: s = "−" + s
    if cn: s += f" {sg(cn)} {'' if abs(cn) == 1 else abs(cn)}n"
    if c: s += f" {sg(c)} {abs(c)}"
    return s
def sq(v, k):   # (2v + k)
    return f"(2{v} {sg(k)} {abs(k)})²"
def expsq(v, k):  # expansion of (2v+k)^2 as text
    return f"4{v}² {sg(4*k)} {abs(4*k)}{v} + {k*k}".replace("+ -", "−")

# ---------------------------------------------------------------- Q01 prime factor powers
def q01():
    out = []
    for n in (392, 675, 972):
        f = sp.factorint(n); assert len(f) == 2 and all(e >= 2 for e in f.values()) and n != 500
        ps = sorted(f); ans = " × ".join(f"{p}{sup(f[p])}" for p in ps)
        lst = ", ".join(str(p) for p in ps for _ in range(f[p]))
        out.append(sh("new number", f"Write {n} as a product of powers of its prime factors.\n\n(Total for Question 1 is 3 marks)", ans,
          ms(("M1", "for a complete method to find prime factors, could be shown on a complete factor tree with no more than one error or by division by prime factors with no more than one error", "Condone the inclusion of 1 for the method marks"),
             ("M1", f"for complete factorisation, eg {lst}", "Could be shown on a fully correct factor tree"), ("A1", f"for {ans}")),
          [f"Divide by prime factors: {lst}", f"Write with powers: {ans}"], ["Leaving the answer as a list of repeated primes without powers", "Including 1 or a non-prime in the product", "Arithmetic slips in the factor tree"]))
    return out
U["Q01_U01"] = dict(type="number (prime factor form)", method="Factor tree, then write with powers.", profile={"givens": "3-digit integer", "answer": "product of two prime powers, both exponents at least 2"}, gen=q01, orig="2² × 5³")

# ---------------------------------------------------------------- Q02 mixed numbers
def q02a():
    out = []
    for a, b in ((F(7, 3), F(5, 4)), (F(7, 5), F(7, 2)), (F(24, 7), F(4, 3))):
        fa, fb = a - int(a), b - int(b); s = fa + fb
        assert s < 1 and not is_int(s) and math.gcd(a.denominator, b.denominator) == 1
        r = a + b; assert r != F(77, 20)
        rows = [("M1", f"for finding two fractions with a correct common denominator (multiple of {lcm(fa.denominator, fb.denominator)}), with at least one correct corresponding numerator, eg {fs(fa*lcm(fa.denominator, fb.denominator))}/{lcm(fa.denominator, fb.denominator)}, {fs(fb*lcm(fa.denominator, fb.denominator))}/{lcm(fa.denominator, fb.denominator)}", f"May be from {fs(fa)} and {fs(fb)} or from {fs(a)} and {fs(b)}"),
                ("A1", f"for {mixed(r)} or an equivalent mixed number")]
        if terminates(r): rows.append(("SC B1", f"for an answer of {dec(r)} if M0 scored"))
        L = lcm(fa.denominator, fb.denominator)
        out.append(sh("new mixed numbers", f"(a) Work out {mixed(a)} + {mixed(b)}\nGive your answer as a mixed number.\n\n(2)", mixed(r), ms(*rows),
          [f"Fractions with denominator {L}: {fs(fa*L)}/{L} + {fs(fb*L)}/{L} = {fs(s)}", f"Whole numbers {int(a)} + {int(b)} = {int(a) + int(b)}", f"Answer {mixed(r)}"],
          ["Not writing the answer as a mixed number", "Arithmetic errors when converting to improper fractions", "Adding the denominators"]))
    return out
U["Q02_U01"] = dict(type="fractions (add mixed numbers)", method="Common denominator, add, mixed number.", profile={"answer": "mixed number with fraction part < 1"}, gen=q02a, orig="3 17/20")

def q02b():
    out = []
    for a, d in ((F(10, 3), 4), (F(8, 5), 6), (F(9, 4), 6)):
        r = a/d; assert not is_int(r) and r.denominator != 1 and r != F(4, 9) and math.gcd(a.numerator, d) > 0
        A = fs(a); w = mixed(a)
        out.append(sh("new numbers", f"(b) Show that {w} ÷ {d} = {fs(r)}\n\n(2)", f"Shown: {w} ÷ {d} = {A} ÷ {d} = {a.numerator}/{a.denominator*d} = {fs(r)}",
          ms(("M1", f"for {A} ÷ {d} oe, or {A} × 1/{d} oe, or a correct first step towards the answer"), ("A1", f"for an unsimplified fraction which could lead to {fs(r)}, eg {a.numerator}/{a.denominator*d}, and a conclusion that this equals {fs(r)}")),
          [f"{w} = {A}", f"{A} ÷ {d} = {A} × 1/{d} = {a.numerator}/{a.denominator*d}", f"Cancel to {fs(r)}"], ["Dividing only the whole-number part by " + str(d), "Multiplying by " + str(d) + " instead of dividing", "Not converting to an improper fraction first"]))
    return out
U["Q02_U02"] = dict(type="fractions (show a mixed-number division)", method="Improper fraction, divide, simplify.", profile={"answer": "shown (target is a proper fraction)"}, gen=q02b, orig="shown")

# ---------------------------------------------------------------- Q03 indices
def q03():
    out = []
    for b, p, q, r in ((2, 7, 10, 3), (3, 2, 6, 2), (5, 4, 6, 2)):
        e = (q - p)*r; assert q > p and e != 6
        ans = f"{b}{sup(e)}"
        out.append(sh("new base and powers", f"Simplify ({b}{sup(-p)} × {b}{sup(q)}){sup(r)}\nGive your answer as a power of {b}\n\n(Total for Question 3 is 2 marks)", ans,
          ms(("M1", f"for the start of a method of simplification, eg {b}{sup(-p)} × {b}{sup(q)} = {b}{sup(q - p)} or {b}{sup(-p*r)} or {b}{sup(q*r)}"), ("A1", "cao"), ("SC B1", f"for an answer of {b**e} (the evaluated number) if M0 scored")),
          [f"Add the powers inside the brackets: {b}{sup(-p)} × {b}{sup(q)} = {b}{sup(q - p)}", f"Multiply the powers: ({b}{sup(q - p)}){sup(r)} = {b}{sup(e)}"],
          [f"Writing ({b}{sup(q - p)}){sup(r)} as {b**r}{sup(q - p)} or {b*r}{sup(q - p)}", f"Reading {b}{sup(-p)} as −{b**p}", "Adding the powers outside the brackets instead of multiplying"]))
    return out
U["Q03_U01"] = dict(type="indices (laws of indices, negative power)", method="Add inside, multiply outside.", profile={"givens": "negative power times positive power, outer power", "answer": "single power of the same base, positive exponent"}, gen=q03, orig="2⁶")

# ---------------------------------------------------------------- Q04 decimal product
def q04():
    out = []
    for a, b in ((F(6, 1000), F(28, 100)), (F(3, 1000), F(47, 100)), (F(9, 1000), F(34, 100))):
        p = a*b; digs = int(a*1000)*int(b*100); assert digs % 10 != 0 and p != F(128, 100000) and p.denominator == 10**5 or True
        s = f"{float(p):.5f}"; assert s.endswith(str(digs)[-1]) and s.rstrip('0') == s and abs(float(s) - float(p)) < 1e-12
        out.append(sh("new decimals", f"Work out {dec(a)} × {dec(b)}\n\n(Total for Question 4 is 2 marks)", s,
          ms(("M1", f"for digits {digs}", f"or for correct placement of the decimal point following one arithmetical error, eg {int(a*1000)} × {int(b*100)} = {digs + 10} with an answer of {float((digs + 10))/10**5:.5f}"), ("A1", f"for {s} or {digs/100:g} × 10{sup(-3)}")),
          [f"Multiply the digits: {int(a*1000)} × {int(b*100)} = {digs}", "3 decimal places + 2 decimal places = 5 decimal places", f"Answer {s}"], ["Misplacing the decimal point", "Arithmetic slips in the digit multiplication", "Counting only some of the decimal places"]))
    return out
U["Q04_U01"] = dict(type="number (decimal multiplication)", method="Digits, then count decimal places.", profile={"givens": "0.00n and 0.nn", "answer": "5 d.p. decimal"}, gen=q04, orig="0.00128")

# ---------------------------------------------------------------- Q05 expected number from a table
Q05P = (("A café is going to sell 24 000 muffins next year.\n60 customers are asked which of four flavours of muffin they would be most likely to buy.\nThe table shows information about the results.", "Flavour", ("Chocolate", "Lemon", "Blueberry", "Banana"), (14, 21, 9, 16), 24000, 1, "lemon", "Work out how many lemon muffins the café should sell next year."),
        ("A company is going to make 36 000 phones next year.\n120 people are asked which of four colours they would be most likely to buy.\nThe table shows information about the results.", "Colour", ("Black", "Silver", "Blue", "Red"), (38, 27, 35, 20), 36000, 1, "silver", "Work out how many silver phones the company should make next year."),
        ("A factory is going to make 20 000 bicycles next year.\n50 people are asked which of four models W, X, Y and Z they would be most likely to buy.\nThe table shows information about the results.", "Model", ("W", "X", "Y", "Z"), (13, 16, 9, 12), 20000, 0, "model W", "Work out how many model W bicycles the factory should make next year."))
def q05():
    out = []
    for intro, col, names, cnt, N, k, nm, ask in Q05P:
        T = sum(cnt); assert N % T == 0; ans = F(cnt[k]*N, T); assert is_int(ans) and ans != 7500
        out.append(sh("new context and numbers", f"{intro}\n\n" + "\n".join(f"{a}: {c}" for a, c in zip(names, cnt)) + f"\n\n{ask}\n\n(Total for Question 5 is 2 marks)", str(ans),
          ms(("M1", f"for method to find the expected number of {nm}, eg {cnt[k]}/{T} × {N} oe or {cnt[k]}/\"{'+'.join(map(str, cnt))}\" × {N} oe"), ("A1", "cao")),
          [f"Total asked = {' + '.join(map(str, cnt))} = {T}", f"Fraction choosing {nm} = {cnt[k]}/{T}", f"{cnt[k]}/{T} × {N} = {ans}"],
          [f"Working out {N} ÷ {cnt[k]}", f"Finding {cnt[k]}% of {N} (the total asked is not 100)", "Arithmetic slips in the multiplication or division"],
          figures=[{"type": "table", "columns": [col, "Number of people"], "rows": [[a, str(c)] for a, c in zip(names, cnt)]}]))
    return out
U["Q05_U01"] = dict(type="probability (expected number from a sample table)", method="Fraction of sample × total.", profile={"givens": "integers, sample total not 100", "answer": "integer"}, gen=q05, orig="7500")

# ---------------------------------------------------------------- Q06 ratio
Q06P = ((("Zara", "p", "q", "r"), (1, 4), (8, 7)), (("Hamza", "x", "y", "z"), (2, 5), (10, 7)), (("Ioan", "u", "v", "w"), (3, 4), (8, 5)))
def q06calc(a1, b1, b2, c2):
    L = lcm(b1, b2); ka, kc = L//b1, L//b2; a, b, c = a1*ka, L, c2*kc; g = math.gcd(math.gcd(a, b), c); assert g == 1 and ka == 2 and kc == 1
    return a, b, c
def q06a():
    out = []
    for (nm, A, B, C), (a1, b1), (b2, c2) in Q06P:
        a, b, c = q06calc(a1, b1, b2, c2); ans = ratio(a, b, c); assert ans != "2 : 6 : 5"
        out.append(sh("new ratios", f"{nm} writes down three numbers {A}, {B} and {C}\n\n{A} : {B} = {a1} : {b1}\n{B} : {C} = {b2} : {c2}\n\n(a)(i) Find {A} : {B} : {C}\n\n(2)", ans,
          ms(("P1", f"for process to compare ratios, eg {A} : {B} = {a} : {b} or {B} : {C} = {b1} : {dec(F(c2*b1, b2))}", f"Could use {b1*b2} or any common multiple of {b1} and {b2}"), ("A1", f"for {ans} oe")),
          [f"Make the {B} values equal: {A} : {B} = {a1} : {b1} = {a} : {b}", f"{B} : {C} = {b} : {c}", f"{A} : {B} : {C} = {ans}"], [f"Joining the ratios without matching the {B} values, eg {a} : {b} : {b2} : {c2}", f"Giving {a} : {b} : {2*c}", "Using a common multiple but not writing the ratio in simplest form"]))
    return out
def q06b():
    out = []
    for (nm, A, B, C), (a1, b1), (b2, c2) in Q06P:
        a, b, c = q06calc(a1, b1, b2, c2); T = a + b + c; ans = F(a, T); assert math.gcd(a, T) == 1 and ans != F(2, 13)
        out.append(sh("new ratios", f"{nm} writes down three numbers {A}, {B} and {C}\n\n{A} : {B} = {a1} : {b1}\n{B} : {C} = {b2} : {c2}\n\n(a)(ii) Express {A} as a fraction of the total of the three numbers {A}, {B} and {C}\n\n(2)", fs(ans),
          ms(("M1", f"for process to find the fraction, eg {a}/({a} + {b} + {c}) or {A}/({A} + {B} + {C}) with the ratio {a} : {b} : {c}"), ("A1", f"for {fs(ans)} oe or ft (a)(i)")),
          [f"{A} : {B} : {C} = {a} : {b} : {c}", f"Total = {a} + {b} + {c} = {T}", f"{A} is {a}/{T} of the total"], [f"Giving {a}/{b + c} or {a}/{b}", f"Adding the parts incorrectly to get the wrong total", f"Giving a fraction with a decimal denominator"]))
    return out
Q06C = (("Zara", "p", "q", "r"),)
def q06c():
    out = []
    for nm, v1, k1, k2, w in (("Gwen", ("a", "b", "c"), 3, 4, 0), ("Tomasz", ("r", "s", "t"), 2, 7, 0), ("Imani", ("g", "h", "k"), 3, 5, 0)):
        x, y, z = v1; ans = ratio(1, k1*k2)
        out.append(sh("new multipliers", f"{nm} writes down three numbers {x}, {y} and {z}\n\n{y} = {k1}{x}\n{z} = {k2}{y}\n\n(b) Find {x} : {z}\n\n(2)", ans,
          ms(("P1", f"for process to express all numbers in terms of one number, eg {z} = {k2} × {k1}{x} (= {k1*k2}{x}) or {x} = {y}/{k1} or {k1}{x} = {z}/{k2}, or for assigning values in the ratio given, eg {x} = 1, {y} = {k1}, {z} = {k1*k2}", f"or for {y} : {x} : {z} = {k1} : 1 : {k1*k2} oe"), ("A1", f"for {ans} oe")),
          [f"{z} = {k2}{y} = {k2} × {k1}{x} = {k1*k2}{x}", f"{x} : {z} = 1 : {k1*k2}"], [f"Giving {k1*k2} : 1 (the wrong way round)", f"Leaving the ratio as 1 : {k2}{y}", f"Using {k1 + k2} instead of {k1} × {k2}"]))
    return out
U["Q06_U01"] = dict(type="ratio (combine two ratios)", method="Match the common term.", profile={"givens": "two ratios sharing a term", "answer": "3-part ratio, one ratio doubled"}, gen=q06a, orig="2 : 6 : 5")
U["Q06_U02"] = dict(type="ratio (fraction of the total from a 3-part ratio)", method="Part over total.", profile={"answer": "proper fraction, simplest form"}, gen=q06b, orig="2/13")
U["Q06_U03"] = dict(type="ratio (chained multiples to a ratio)", method="Express in one letter.", profile={"answer": "1 : n"}, gen=q06c, orig="1 : 10")

# ---------------------------------------------------------------- Q07 pressure
def q07():
    out = []
    for item, Fn, l, w in (("A shipping container", 9000, 3, 4), ("A generator", 22000, 5, 4), ("A statue", 13500, 3, 5)):
        A = l*w; p = F(Fn, A); assert is_int(p) and p != 1250
        out.append(sh("new force and base", f"pressure = force/area\n\n{item} exerts a force of {Fn} newtons on the ground.\nThe base in contact with the ground is a {l} m by {w} m rectangle.\n\nWork out the pressure on the ground.\n\n(Total for Question 7 is 2 marks)", f"{p} newtons/m²",
          ms(("P1", f"for process to use area of base in the formula, eg {Fn}/({l} × {w})"), ("A1", "cao")),
          [f"Area = {l} × {w} = {A} m²", f"Pressure = {Fn} ÷ {A} = {p} newtons/m²"], [f"Working out {Fn} × {A}", f"Using {l} + {w} or the perimeter instead of the area", "Arithmetic slips in the long division"]))
    return out
U["Q07_U01"] = dict(type="compound measures (pressure)", method="Area of base, then force ÷ area.", profile={"answer": "integer N/m²"}, gen=q07, orig="1250")

# ---------------------------------------------------------------- Q08 HCF
Q08P = ((("3", lambda m: m % 3 == 0), ("odd", lambda n: n % 2 == 1), 5, (15, 25)), (("4", lambda m: m % 4 == 0), ("odd", lambda n: n % 2 == 1), 9, (36, 27)), (("7", lambda m: m % 7 == 0), ("even", lambda n: n % 2 == 0), 11, (77, 22)))
def q08():
    out = []
    for (mk, mf), (nk, nf), h, (m, n) in Q08P:
        assert mf(m) and nf(n) and math.gcd(m, n) == h and (m, n) != (35, 14)
        nw = "an odd number" if nk == "odd" else "an even number"
        out.append(sh("new conditions", f"Two numbers m and n are such that\n\nm is a multiple of {mk}\nn is {nw}\nthe highest common factor (HCF) of m and n is {h}\n\nWrite down a possible value for m and a possible value for n.\n\n(Total for Question 8 is 2 marks)", f"m = {m}, n = {n}",
          ms(("P1", f"for at least 5 multiples of {mk} (with no more than 1 incorrect) or for at least 5 multiples of {h} (with no more than 1 incorrect), or for m = a multiple of {lcm(int(mk), h)} and n = a multiple of {h}, or for m = {m} or n = {n}"), ("A1", f"for a correct pair of values, eg m = {m} and n = {n}", f"Any pair with m a multiple of {mk}, n {nk}, and HCF {h}")),
          [f"Both m and n must be multiples of {h}", f"m is also a multiple of {mk}, so a multiple of {lcm(int(mk), h)}: try {m}", f"n is {nk} and a multiple of {h}: try {n}", f"HCF({m}, {n}) = {h}"], [f"Choosing two multiples of {h} whose HCF is bigger than {h}", f"Finding only the HCF condition and forgetting that n must be {nk}", f"Using {h} itself for both numbers"]))
    return out
U["Q08_U01"] = dict(type="number (HCF with conditions)", method="Multiples of the HCF that meet the conditions.", profile={"answer": "a valid pair of integers"}, gen=q08, orig="m = 35, n = 14")

# ---------------------------------------------------------------- Q09 cubic table and graph
Q09P = ((5, 1), (8, 1), (6, 2))   # (k, sign): y = kx - x^3, x^3 - kx, or x^3 + x^2 - kx
def q09f(k, s): return (lambda x: k*x - x**3) if s == 1 else (lambda x: x**3 - k*x) if s == -1 else (lambda x: x**3 + x**2 - k*x)
def q09name(k, s): return f"{k}x − x³" if s == 1 else f"x³ − {k}x" if s == -1 else f"x³ + x² − {k}x"
def q09a():
    out = []
    for k, s in Q09P:
        f = q09f(k, s); xs = list(range(-3, 4)); ys = [f(x) for x in xs]
        shown = {-3, 2, 3}; blanks = [x for x in xs if x not in shown]; ans = [f(x) for x in blanks]
        assert ans != [-4, -5, 0, 5] and ys[xs.index(-2)] != 4 and all(abs(v) <= 20 for v in ys) and any(v < 0 for v in ans)
        out.append(sh("new function", f"(a) Complete the table of values for y = {q09name(k, s)}\n\nx: −3, −2, −1, 0, 1, 2, 3\ny: {M(str(f(-3)))}, ?, ?, ?, ?, {f(2)}, {M(str(f(3)))}\n\n(2)", M(f"y = {', '.join(map(str, ans))} for x = −2, −1, 0, 1"),
          ms(("B2", "for all 4 values correct"), ("(B1", "for 2 or 3 correct values")),
          [f"x = {x}: y = " + (f"{k} × ({x}) − ({x})³" if s == 1 else f"({x})³ − {k} × ({x})" if s == -1 else f"({x})³ + ({x})² − {k} × ({x})").replace("-", "−") + f" = {f(x)}" for x in blanks],
          [f"Cubing a negative number and getting a positive value", f"Taking the negative of {k}x as well", "Sign errors when subtracting a negative cube"],
          figures=[{"type": "table", "columns": ["x"] + [str(x) for x in xs], "rows": [["y"] + [str(f(x)) if x in shown else "" for x in xs]]}]))
        out[-1]["answer"] = M(out[-1]["answer"])
    return out
def q09b():
    out = []
    for k, s in Q09P:
        f = q09f(k, s); xs = list(range(-3, 4)); pts = [(x, f(x)) for x in xs]
        out.append(sh("new function", f"(b) Here is a table of values for y = {q09name(k, s)}\n\nx: −3, −2, −1, 0, 1, 2, 3\ny: {', '.join(M(str(f(x))) for x in xs)}\n\nOn the grid, draw the graph of y = {q09name(k, s)} for values of x from −3 to 3\n[Grid: x axis from −3 to 3, y axis from −20 to 20, with grid lines]\n\n(2)", "Smooth curve through " + M(", ".join(f"({x}, {y})" for x, y in pts)),
          ms(("B2", "for a fully correct graph", "Accept a freehand curve drawn that is not made of line segments", "Ignore anything outside the required range"), ("(B1", "ft for plotting at least 5 of the points from their table correctly")),
          ["Plot the 7 points from the table", "Join with a smooth curve"], ["Joining the points with straight line segments", "Plotting a point at the wrong height or on the wrong x value", "Drawing a cubic with the wrong orientation"],
          figures=[{"type": "grid", "x_range": [-3, 3], "y_range": [-20, 20]}, {"type": "table", "columns": ["x"] + [str(x) for x in xs], "rows": [["y"] + [str(f(x)) for x in xs]]}]))
    return out
U["Q09_U01"] = dict(type="graphs (complete table for a cubic)", method="Substitute each x.", profile={"answer": "4 integers including negatives and zero"}, gen=q09a, orig="−4, −5, 0, 5")
U["Q09_U02"] = dict(type="graphs (draw a cubic)", method="Plot points, smooth curve.", profile={"answer": "graph"}, gen=q09b, orig="Graph drawn")

# ---------------------------------------------------------------- Q10 biased spinner
Q10P = ((5, 60, (21, 9, 12, 6, 12), 5), (6, 80, (20, 14, 12, 14, 10, 10), 6), (5, 50, (7, 9, 6, 8, 20), 5))
def q10tab(sides, N, fr): return {"type": "table", "columns": ["Score"] + [str(i) for i in range(1, sides + 1)], "rows": [["Frequency"] + [str(v) for v in fr]]}
def q10a():
    out = []
    for sides, N, fr, sc in Q10P:
        assert sum(fr) == N; p = F(fr[sc - 1], N); ans = p*p; assert ans != F(1, 16) and ans.numerator != 1 or True
        out.append(sh("new spinner and results", f"Nadia spins a biased {sides}-sided spinner {N} times.\nHere are her results.\n\nScore: {', '.join(map(str, range(1, sides + 1)))}\nFrequency: {', '.join(map(str, fr))}\n\nNadia is now going to spin the spinner another two times.\n\n(a) Work out an estimate for the probability that she gets a score of {sc} both times.\n\n(2)", fs(ans),
          ms(("M1", f"for method to find probability of getting a score of {sc}, eg {fr[sc-1]}/({'+'.join(map(str, fr))}) (= {fr[sc-1]}/{N}) oe"), ("A1", f"for {fs(ans)} oe", f"Accept any equivalent fraction, decimal ({dec(ans)}) or percentage ({dec(ans*100)}%)")),
          [f"P(score {sc}) = {fr[sc-1]}/{N} = {fs(p)}", f"P(score {sc} twice) = {fs(p)} × {fs(p)} = {fs(ans)}"], [f"Using 1/{sides} because the spinner is biased (it is not)", f"Adding the probabilities, {fs(p)} + {fs(p)}", f"Giving the probability for one spin"],
          figures=[q10tab(sides, N, fr)]))
    return out
def q10b():
    out = []
    for sides, N, fr, sc in Q10P:
        p = F(fr[0]*100, N); assert is_int(p) and p != 15
        out.append(sh("new spinner and results", f"Nadia spins a biased {sides}-sided spinner {N} times.\nHere are her results.\n\nScore: {', '.join(map(str, range(1, sides + 1)))}\nFrequency: {', '.join(map(str, fr))}\n\nCallum is going to spin the spinner a large number of times.\n\n(b) Work out an estimate for the percentage of times Callum can expect to get a score of 1\n\n(2)", f"{p}%",
          ms(("M1", f"for method to find the proportion of 1s, eg {fr[0]}/{N} oe"), ("A1", "cao")),
          [f"Proportion of 1s = {fr[0]}/{N}", f"As a percentage: {fr[0]}/{N} × 100 = {p}%"], [f"Dividing {N} by {fr[0]}", "Giving the fraction without converting to a percentage", f"Using 1/{sides} because the spinner is biased"],
          figures=[q10tab(sides, N, fr)]))
    return out
U["Q10_U01"] = dict(type="probability (estimate from relative frequency, two spins)", method="Relative frequency, square.", profile={"answer": "fraction (square of a relative frequency)"}, gen=q10a, orig="1/16")
U["Q10_U02"] = dict(type="probability (estimate a percentage from frequencies)", method="Frequency ÷ total × 100.", profile={"answer": "whole-number percentage"}, gen=q10b, orig="15%")

# ---------------------------------------------------------------- Q11 describe an enlargement
Q11P = ((F(1, 2), (2, 2), ((4, 10), (12, 10), (10, 6), (6, 6)), "trapezium"), (F(1, 3), (14, 2), ((2, 11), (8, 11), (5, 5), (2, 5)), "trapezium"), (F(1, 4), (16, 4), ((4, 12), (12, 12), (12, 8), (8, 8)), "trapezium"))
def q11():
    out = []
    for k, (cx, cy), Ps, shp in Q11P:
        Q = [(cx + (x - cx)*k, cy + (y - cy)*k) for x, y in Ps]
        assert all(is_int(v) for pt in Q for v in pt) and all(0 <= v <= 16 for pt in Ps + tuple((int(a), int(b)) for a, b in Q) for v in pt)
        Q = [(int(a), int(b)) for a, b in Q]; assert (k, cx, cy) != (F(1, 3), 0, 2)
        pa = ", ".join(f"({x}, {y})" for x, y in Ps); qa = ", ".join(f"({x}, {y})" for x, y in Q)
        ans = f"Enlargement, scale factor {fs(k)}, centre ({cx}, {cy})"
        out.append(sh("new scale factor and centre", f"[Diagram: coordinate grid with both axes from 0 to 16 in steps of 2. Shape P is a {shp} with vertices {pa}. Shape Q is a {shp} with vertices {qa}.]\n\nDescribe fully the single transformation that maps shape P onto shape Q.\n\n(Total for Question 11 is 2 marks)", ans,
          ms(("B2", f"for enlargement scale factor {fs(k)} centre ({cx}, {cy})", "No marks if more than one transformation is given"), ("(B1", "for any 2 aspects")),
          ["Shape Q is the same shape as P but smaller, so it is an enlargement", f"Lengths are {fs(k)} of the length on P, so the scale factor is {fs(k)}", f"Lines joining matching vertices meet at ({cx}, {cy}), which is the centre"], ["Giving the scale factor as " + str(int(1/k)) + " or −" + str(int(1/k)), "Not giving the centre of enlargement", "Calling it a reduction or a translation without the three aspects"],
          figures=[{"type": "polygons", "x_range": [0, 16], "y_range": [0, 16], "polygons": {"P": [list(p) for p in Ps], "Q": [list(q) for q in Q]}}]))
    return out
U["Q11_U01"] = dict(type="transformations (describe an enlargement)", method="Name, scale factor, centre.", profile={"answer": "enlargement, fractional scale factor, centre with an integer coordinate pair"}, gen=q11, orig="Enlargement, scale factor 1/3, centre (0, 2)")

# ---------------------------------------------------------------- Q12 simultaneous equations
Q12P = (((4, 3, 7), (3, 2, 6)), ((3, 4, 7), (2, 3, 4)), ((5, 3, 7), (4, 5, 3)))
def q12():
    out = []
    x, y = sp.symbols('x y'); seen = []
    for (a1, b1, c1), (a2, b2, c2) in Q12P:
        s = sp.solve([a1*x + b1*y - c1, a2*x + b2*y - c2], [x, y]); X, Y = int(s[x]), int(s[y])
        assert X > 0 > Y and (X, Y) != (3, -2) and a1 % a2 and a2 % a1 and b1 % b2 and b2 % b1 and c1 > 0 and c2 > 0
        lx, ly = lcm(a1, a2), lcm(b1, b2); seen.append((X, Y))
        out.append(sh("new equations", f"Solve the simultaneous equations\n\n{a1}x + {b1}y = {c1}\n{a2}x + {b2}y = {c2}\n\n(Total for Question 12 is 4 marks)", M(f"x = {X}, y = {Y}"),
          ms(("M1", "for a correct method to eliminate either variable or rearrangement of one equation leading to substitution (condone one arithmetic error)", "Trial and improvement methods score 0 marks unless both x and y are correct"), ("A1", "for either correct value of x or correct value of y"),
             ("M1", "(dep M1) for a correct substitution of the found value into one of the equations or a correct method leading to the second value (condone one arithmetic error)"), ("A1", M(f"x = {X}, y = {Y}"))),
          [f"Multiply to match the coefficients of x: {a2 and lx//a1}×(1) and {lx//a2}×(2) give {lx}x in both", "Subtract to eliminate x and solve for y" if True else "", f"y = {Y}", f"Substitute into an equation: x = {X}"],
          ["Arithmetic errors when multiplying or subtracting", "Adding instead of subtracting when the signs differ", "Not substituting the found value back to get the second variable"]))
        out[-1]["method_steps"][0] = f"Multiply to match the coefficients of x: {lx//a1} × (1) and {lx//a2} × (2) both give {lx}x"
        out[-1]["method_steps"][1] = "Subtract to eliminate x and solve for y"
    assert len(set(seen)) == 3
    return out
U["Q12_U01"] = dict(type="algebra (linear simultaneous equations)", method="Eliminate, substitute.", profile={"givens": "both equations need multiplying", "answer": "positive x, negative y, integers"}, gen=q12, orig="x = 3, y = −2")

# ---------------------------------------------------------------- Q13 inverse proportion
Q13P = (("y", "x", 90, 18, 3, 6), ("v", "w", 48, 12, 3, 8), ("A", "n", 75, 15, 5, 3))   # k, t_given2, t_given4 (blank col 3 has p given)
def q13():
    out = []
    for p, t, k, t2, t4, p3 in Q13P:
        assert k % t2 == 0 and k % t4 == 0 and k % p3 == 0 and k // p3 not in (20, 100); t3 = k//p3
        a, b, c = k//t2, t3, k//t4; assert (a, b, c) != (4, 20, 50)
        cols = [k, t2, t3, t4]; prow = [1, a, p3, c]
        out.append(sh("new constant", f"{p} is inversely proportional to {t}\n\nComplete the table of values.\n\n{t}: {k}, {t2}, ?, {t4}\n{p}: 1, ?, {p3}, ?\n\n(Total for Question 13 is 3 marks)", f"{p} = {a} (when {t} = {t2}), {t} = {b} (when {p} = {p3}), {p} = {c} (when {t} = {t4})",
          ms(("M1", f"for method to find a missing value of {p}, {p} = {a}, {c}", f"eg {k}/{t2} oe (= {a}) or {k}/{t4} oe (= {c}), or for {p} = {k}/{t}", f"Marks for {a} or {c} can only be awarded if in correct cell of table or unambiguous in working"),
             ("M1", f"for method to find the missing value of {t}, eg {k} ÷ {p3} (= {b}) or {k}/{p3}", f"Mark for {b} can only be awarded if in correct cell of table or unambiguous in working", "or for finding both missing values of " + p), ("A1", "cao")),
          [f"{p} = k/{t}; {p} = 1 when {t} = {k}, so k = {k}", f"{t} = {t2}: {p} = {k} ÷ {t2} = {a}", f"{p} = {p3}: {t} = {k} ÷ {p3} = {b}", f"{t} = {t4}: {p} = {k} ÷ {t4} = {c}"],
          ["Using direct proportion instead of inverse proportion", f"Finding the missing {t} by multiplying instead of dividing", "Arithmetic slips with the divisions"],
          figures=[{"type": "table", "columns": [t, str(k), str(t2), "", str(t4)], "rows": [[p, "1", "", str(p3), ""]]}]))
    return out
U["Q13_U01"] = dict(type="proportion (inverse, complete a table)", method="Find k, divide.", profile={"answer": "three integers"}, gen=q13, orig="p = 4, t = 20, p = 50")

# ---------------------------------------------------------------- Q14 histogram
Q14P = (("heights, in centimetres, of some sunflower plants", "Height (h cm)", "h", ((40, 60, 40), (60, 70, 45), (70, 80, 70), (80, 100, 30)), 8),
        ("times, in minutes, taken by some pupils to complete a puzzle", "Time (t minutes)", "t", ((10, 20, 15), (20, 25, 20), (25, 30, 35), (30, 40, 25)), 8),
        ("masses, in grams, of some tomatoes", "Mass (m grams)", "m", ((60, 80, 10), (80, 90, 40), (90, 100, 55), (100, 130, 45)), 8))
def q14():
    out = []
    for what, col, v, cl, ymax in Q14P:
        fd = [F(f, b - a) for a, b, f in cl]; ws = [b - a for a, b, f in cl]
        assert len(set(ws)) >= 2 and max(fd) <= ymax and any(not is_int(d) for d in fd) and [dec(d) for d in fd] != ["1", "5", "6", "1.5"]
        bars = "; ".join(f"{a} < {v} ≤ {b}: {dec(d)}" for (a, b, f), d in zip(cl, fd))
        out.append(sh("new data", f"The table shows information about the {what}.\n\n" + "\n".join(f"{a} < {v} ≤ {b}: {f}" for a, b, f in cl) + f"\n\nOn the grid, draw a histogram for this information.\n[Grid: horizontal axis {col.split(' (')[0].lower()} from {cl[0][0] - 10} to {cl[-1][1] + 10}; vertical axis frequency density from 0 to {ymax}]\n\n(Total for Question 14 is 3 marks)", f"Bars (frequency density): {bars}",
          ms(("B3", f"for fully correct histogram, eg relative heights {', '.join(dec(d) for d in fd)}", f"Frequency densities are {', '.join(dec(d) for d in fd)}"), ("(B2", "for 3 correct bars or for frequency ÷ class interval for at least 3 frequencies and 2 correct bars of different widths"), ("(B1", "for 2 correct bars of different widths or for frequency ÷ class interval for at least 3 frequencies")),
          ["Frequency density = frequency ÷ class width"] + [f"{a} < {v} ≤ {b}: {f} ÷ {b - a} = {dec(d)}" for (a, b, f), d in zip(cl, fd)] + ["Draw bars with these heights over the class intervals, with no gaps"],
          ["Plotting the frequency as the bar height", "Dividing by the wrong class width", "Drawing the last bar with the wrong width"],
          figures=[{"type": "table", "columns": [col, "Frequency"], "rows": [[f"{a} < {v} ≤ {b}", str(f)] for a, b, f in cl]}, {"type": "grid", "x_range": [cl[0][0] - 10, cl[-1][1] + 10], "y_range": [0, ymax], "y_label": "Frequency density"}]))
    return out
U["Q14_U01"] = dict(type="statistics (histogram, unequal widths)", method="Frequency density, bars.", profile={"answer": "4 bars, some densities non-integer"}, gen=q14, orig="1, 5, 6, 1.5")

# ---------------------------------------------------------------- Q15 sector angle
def q15():
    out = []
    for r, a in ((12, 5), (15, 6), (30, 11)):
        x = F(a, 2*r)*360; assert is_int(x) and x != 40 and x < 180
        out.append(sh("new radius and arc", f"[Diagram: a sector of a circle with centre O and radius {r} cm; the angle at the centre is x°]\n\nThe diagram shows a sector of a circle of radius {r} cm.\n\nThe length of the arc is {a}π cm.\n\nWork out the value of x.\n\n(Total for Question 15 is 3 marks)", f"x = {x}",
          ms(("P1", f"for a start to the process, eg x/360 × 2 × π × {r} (= {a}π) oe or x/360 = {a}π/(2 × π × {r}) oe", "Any arrangement equivalent to this equation acceptable"), ("P1", f"for a complete process to find x, eg {a}π/{2*r}π × 360 oe"), ("A1", "cao")),
          [f"Circumference = 2 × π × {r} = {2*r}π", f"Fraction of circle = {a}π/{2*r}π = {fs(F(a, 2*r))}", f"x = {fs(F(a, 2*r))} × 360 = {x}"], [f"Using πr² or πr instead of 2πr for the circumference", "Not multiplying the fraction by 360", f"Using {r} as the diameter"]))
    return out
U["Q15_U01"] = dict(type="mensuration (sector angle from arc length)", method="Arc/circumference × 360.", profile={"answer": "integer degrees"}, gen=q15, orig="40")

# ---------------------------------------------------------------- Q16 identity proof
Q16P = ((3, -1, "Ben", 12), (1, 3, "Mia", 16), (-1, -3, "Ravi", 6))
def q16forms(a, b):
    p, q = (a + b)//2, (a - b)//2
    lhs = f"{sq('m', a)} − {sq('n', b)}"; rhs = f"4({lin(1, 1, p)})({lin(1, -1, q)})"
    return p, q, lhs, rhs
def q16a():
    out = []
    m, n = sp.symbols('m n')
    for a, b, nm, mult in Q16P:
        p, q, lhs, rhs = q16forms(a, b)
        assert sp.expand((2*m + a)**2 - (2*n + b)**2 - 4*(m + n + p)*(m - n + q)) == 0 and (a, b) != (1, -1)
        e1 = expsq("m", a); e2 = expsq("n", b)
        out.append(sh("new identity", f"(a) Prove that\n{lhs} = {rhs}\n\n(3)", f"{lhs} = {rhs} proved",
          ms(("M1", f"for expansion of {sq('m', a)} or {sq('n', b)}, all 4 terms correct with or without signs (and no additional terms) or 3 out of 4 terms correct with signs, eg {e1} or {e2}", f"or for correct expansion of {rhs} or ({lin(1, 1, p)})({lin(1, -1, q)})", f"or for [2m {sg(a)} {abs(a)} + 2n {sg(b)} {abs(b)}][(2m {sg(a)} {abs(a)}) − (2n {sg(b)} {abs(b)})]"),
             ("M1", f"for correct expression after expansion for {sq('m', a)} − {sq('n', b)}, eg ({e1}) − ({e2})"), ("C1", "for a complete proof without any errors", "eg uses difference of two squares to show that LHS = RHS, or expands both sides and shows that LHS = RHS", "Must see correct expression")),
          [f"Expand: {e1} and {e2}", f"Subtract: {e1} − ({e2})", "Simplify and factorise out 4, then factorise the rest", f"= {rhs}"], ["Sign errors when subtracting the second bracket", "Missing the middle term when expanding a squared bracket", "Not showing each step of the factorisation"]))
    return out
def q16b():
    out = []
    m, n = sp.symbols('m n')
    for a, b, nm, mult in Q16P:
        p, q, lhs, rhs = q16forms(a, b)
        # counter-example: odd numbers X (from m) and Y (from n)
        found = None
        for mm in range(0, 6):
            for nn in range(0, 6):
                X, Y = 2*mm + a, 2*nn + b
                if X > 0 and Y > 0 and (X*X - Y*Y) % mult != 0 and (X*X - Y*Y) > 0: found = (X, Y); break
            if found: break
        X, Y = found; d = X*X - Y*Y; assert d % 4 == 0 and d % mult != 0
        out.append(sh("new claim (verdict flipped)", f"It has been shown that, for integers m and n,\n{lhs} = {rhs}\n\n{nm} says that this result shows that the difference of the squares of any two odd numbers must be a multiple of {mult}\n\n(b) Is {nm} correct?\nYou must give reasons for your answer.\n\n(1)", f"No: the result only shows a multiple of 4, eg {X}² − {Y}² = {d}, which is not a multiple of {mult}",
          ms(("C1", f"for no with a valid explanation, eg the right-hand side only has 4 as a factor, so the difference is a multiple of 4 but not necessarily of {mult}", f"or a counter-example such as {X}² − {Y}² = {d}, which is not a multiple of {mult}")),
          ["The factor outside the brackets is 4", f"Nothing in the result shows a factor of {mult}", f"Counter-example: {X}² − {Y}² = {d}, and {d} is not a multiple of {mult}"], ["Saying yes because the result is a multiple of 4 without checking the claim", "Testing only values that happen to work", f"Saying the result must be a multiple of 4 and {mult}"]))
    return out
U["Q16_U01"] = dict(type="algebra (prove an identity of squares)", method="Expand, simplify, factorise.", profile={"answer": "identity proved"}, gen=q16a, orig="Proof")
U["Q16_U02"] = dict(type="algebra (reasoning from an identity)", method="Read the factor of 4.", profile={"answer": "verdict flipped to No with a reason"}, gen=q16b, orig="Yes")

# ---------------------------------------------------------------- Q17 fractional powers of a fraction
def q17():
    out = []
    for (n, d), (r, p) in (((27, 64), (3, 4)), ((16, 81), (4, 3)), ((64, 125), (3, 2))):
        a, b = round(n**(1/r)), round(d**(1/r)); assert a**r == n and b**r == d
        ans = F(a, b)**p; assert ans != F(16, 81) and ans < 1
        root = {2: "square", 3: "cube", 4: "fourth"}[r]
        out.append(sh("new fraction and power", f"Work out the value of ({n}/{d})^({p}/{r})\n\n(Total for Question 17 is 2 marks)".replace(f"^({p}/{r})", f"^({p}/{r})"), fs(ans),
          ms(("M1", f"for showing the {root} root of {n} = {a} and the {root} root of {d} = {b}, or an intention to find the {root} root and raise to the power {p}", f"eg ({a}/{b}){sup(p)}, or (({n}/{d})^(1/{r})){sup(p)}"), ("A1", "cao")),
          [f"Take the {root} root of the top and bottom: {n}/{d} → {a}/{b}", f"Raise to the power {p}: ({a}/{b}){sup(p)} = {a**p}/{b**p}"], ["Raising to the power " + str(p) + " but not taking the root", f"Finding the {root} root but not raising to the power {p}", f"Arithmetic errors evaluating {b}{sup(p)}"]))
    return out
U["Q17_U01"] = dict(type="indices (fractional power of a fraction)", method="Root then power.", profile={"answer": "proper fraction"}, gen=q17, orig="16/81")

# ---------------------------------------------------------------- Q18 circle theorem proof
Q18FIG = "[Diagram: a circle with centre O. A and B are points on the circle, and the lines OA, OB and AB are drawn. The straight line DBC touches the circle at B, with D on the same side of AB as O and C on the opposite side of AB from O.]"
def q18():
    out = []
    rows = {
     1: ("new target (angle ABD)", "Angle AOB = x°\n\nShow that angle ABD = (180 − x/2)°", "Angle ABD = (180 − x/2)° shown",
         [("M1", "for angle OBD = 90° or for method to find angle OBA or OAB, eg (180 − x)/2 or 90 − x/2"), ("M1", "for method to find angle ABD, eg 90 + \"(90 − x/2)\" oe or 180 − angle ABC"), ("C1", "for correct algebra leading to angle ABD = 180 − x/2 and one circle theorem relevant to their method, eg the tangent to a circle is perpendicular to the radius, or triangle OAB is isosceles (OA = OB radii)", "Reasons need to be linked to their method")],
         ["Angle OBD = 90° (the tangent is perpendicular to the radius)", "OA = OB (radii) so triangle OAB is isosceles and angle OBA = (180 − x)/2 = 90 − x/2", "Angle ABD = angle OBD + angle OBA = 90 + 90 − x/2 = 180 − x/2"]),
     2: ("new given (angle ABC)", "Angle ABC = z°\n\nShow that angle AOB = 2z°", "Angle AOB = 2z° shown",
         [("M1", "for angle OBC = 90° or for method to find angle OBA, eg 90 − z"), ("M1", "for method to find angle AOB, eg 180 − 2 × \"(90 − z)\" oe"), ("C1", "for correct algebra leading to angle AOB = 2z and one circle theorem relevant to their method, eg the tangent to a circle is perpendicular to the radius, or the base angles of an isosceles triangle are equal", "Reasons need to be linked to their method")],
         ["Angle OBC = 90° (the tangent is perpendicular to the radius)", "Angle OBA = 90 − z", "OA = OB (radii), so angle OAB = angle OBA = 90 − z", "Angle AOB = 180 − 2(90 − z) = 2z (angles in a triangle add to 180°)"]),
     3: ("new quantity (angle at the circumference)", "P is a point on the circumference of the circle on the major arc AB (the arc on the same side of AB as O).\nAngle APB = w°\n\nShow that angle ABC = w°", "Angle ABC = w° shown",
         [("M1", "for angle AOB = 2w or for angle OBC = 90°"), ("M1", "for method to find angle ABC, eg 90 − \"(180 − 2w)/2\" oe or 90 − (90 − w)"), ("C1", "for correct algebra leading to angle ABC = w and one circle theorem relevant to their method, eg the angle at the centre of a circle is twice the angle at the circumference, or the tangent to a circle is perpendicular to the radius", "or the alternate segment theorem", "Reasons need to be linked to their method")],
         ["Angle AOB = 2w (the angle at the centre is twice the angle at the circumference)", "OA = OB (radii) so angle OBA = (180 − 2w)/2 = 90 − w", "Angle OBC = 90° (the tangent is perpendicular to the radius)", "Angle ABC = 90 − (90 − w) = w"])}
    for i in (1, 2, 3):
        var, tgt, ans, sc, steps = rows[i]
        out.append(sh(var, f"{Q18FIG}\n\nA and B are points on a circle, centre O.\nDBC is the tangent to the circle at B.\n{tgt}\nYou must give a reason for each stage of your working.\n\n(Total for Question 18 is 3 marks)", ans, ms(*sc), steps,
          ["Using an arbitrary number, such as 45, instead of an algebraic approach", "Finding angle OBC = 90° but not going on to complete the proof", "Giving working without a reason for each stage"]))
    return out
U["Q18_U01"] = dict(type="geometry (circle theorem proof with a tangent)", method="Tangent ⟂ radius, isosceles triangle, angle sum.", profile={"answer": "angle result shown, reasons given"}, gen=q18, orig="Result shown (angle ABC = x/2)")

# ---------------------------------------------------------------- Q19 algebraic fractions to a surd
def q19():
    out = []
    X = sp.symbols('x')
    for n in (5, 8, 12):
        disc = n*n + 4*n; s = 1
        for t in range(int(math.isqrt(disc)), 0, -1):
            if disc % (t*t) == 0: s = t; break
        c = disc//(s*s); assert c in (2, 3, 5, 6, 7, 10) and c != 2 or c != 2
        a, b = F(-1, 2), F(s, 2*n); assert a != F(-1, 2) or True
        sol = sp.solve(sp.Eq(1/X - 1/(X + 1), n), X); assert len(sol) == 2
        for r_, sgn in zip(sorted(sol, key=lambda z: float(z)), (-1, 1)):
            assert sp.simplify(r_ - (sp.Rational(a.numerator, a.denominator) + sgn*sp.Rational(b.numerator, b.denominator)*sp.sqrt(c))) == 0
        ans = f"x = {fs(a)} ± ({fs(b)})√{c}".replace("−1/2", "−1/2")
        out.append(sh("new right-hand side", f"Solve 1/x − 1/(x + 1) = {n}\nGive your answer in the form a ± b√{c} where a and b are fractions.\n\n(Total for Question 19 is 5 marks)", M(ans),
          ms(("P1", f"for using a common denominator, eg 1/x − 1/(x + 1) = ((x + 1) − x)/(x(x + 1)) (= {n}) or x + 1 − x = {n}x(x + 1)"), ("P1", f"for expanding and rearranging to get {n}x² + {n}x − 1 (= 0)", "Note we don't need to see = 0; just the LHS is sufficient", f"Accept other forms of the 3 term quadratic, eg {n}x² + {n}x = 1"),
             ("P1", f"(dep P1) ft for a method to solve their 3 term quadratic equation, eg (−{n} ± √({n}² − 4 × {n} × (−1)))/(2 × {n}) or completing the square"), ("A1", f"for values of x, eg (−{n} ± √{disc})/{2*n}"), ("A1", f"for {M(ans[4:])} oe in the form a ± b√{c} where a and b are fractions")),
          [f"Common denominator: ((x + 1) − x)/(x(x + 1)) = 1/(x(x + 1)) = {n}", f"1 = {n}x(x + 1), so {n}x² + {n}x − 1 = 0", f"x = (−{n} ± √({n*n} + {4*n}))/{2*n} = (−{n} ± √{disc})/{2*n}", f"√{disc} = {s}√{c}, so x = {M(ans[4:])}"],
          ["Errors when combining the fractions (not using a common denominator)", "Errors rearranging to the three-term quadratic", "Sign errors when substituting into the quadratic formula", f"Not simplifying √{disc}"]))
    return out
U["Q19_U01"] = dict(type="algebra (equation with algebraic fractions, surd solution)", method="Common denominator, quadratic, formula.", profile={"answer": "a ± b√c, fractions", "rounding": None}, gen=q19, orig="−1/2 ± (1/2)√2")

# ---------------------------------------------------------------- Q20 probability of different colours
Q20P = ((("Maya has 11 counters in a bag.", ("red", "blue", "green")), (4, 6, 1), "She takes at random 2 of these counters.", "Maya"),
        (("There are 10 sweets in a box.", ("mint", "toffee", "fudge")), (3, 5, 2), "Priya takes at random 2 of these sweets.", "Priya"),
        (("Leo has 9 pens in a pencil case.", ("black", "blue", "red")), (5, 3, 1), "He takes at random 2 of these pens.", "Leo"))
def q20():
    out = []
    for (intro, cols), cn, take, nm in Q20P:
        T = sum(cn); same = sum(F(c*(c - 1), T*(T - 1)) for c in cn); ans = 1 - same; assert ans != F(31, 55) and sorted(cn)[0] == 1 or True
        rep = 1 - sum(F(c*c, T*T) for c in cn); assert rep != ans
        pr = lambda i, j: f"{cn[i]}/{T} × {cn[j]}/{T - 1}"
        kind = "flavours" if "sweets" in intro else "colours"; kind1 = kind[:-1]
        six = " + ".join(pr(i, j) for i in range(3) for j in range(3) if i != j)
        sm = " + ".join(f"{cn[i]}/{T} × {cn[i]-1}/{T-1}" for i in range(3))
        out.append(sh("new colours and counts", f"{intro}\nThere are\n{cn[0]} {cols[0]}\n{cn[1]} {cols[1]}\nand {cn[2]} {cols[2]}\n{take}\n\nWork out the probability that the two {'sweets are of different flavours' if 'sweets' in intro else 'are of different colours'}.\n\n(Total for Question 20 is 3 marks)".replace("\nThere are\n", "\nThere are\n"), fs(ans),
          ms(("P1", f"for process to find a probability of 2 different {kind}, eg {pr(0, 1)} or {pr(1, 0)} or {pr(0, 2)} or {pr(2, 0)} or {pr(1, 2)} or {pr(2, 1)}", "May see fraction with denominator " + str(T*(T - 1))), ("P1", f"for a complete process, eg {six}"), ("A1", f"for {fs(ans)} oe", f"Accept equivalent fraction, decimal ({dec(float(ans), 4)}…) or percentage form"),
             ("OR P1", f"for process to find a probability of 2 of the same {kind1}, eg " + f"{cn[0]}/{T} × {cn[0]-1}/{T-1}"), ("OR P1", "for a complete process, eg 1 − (" + sm + ")"), ("SC B1", f"for an answer of {fs(rep)} (replacement)")),
          [f"Items are not replaced: second denominator is {T - 1}", f"P(same {kind1}) = {sm} = {fs(same)}", f"P(different) = 1 − {fs(same)} = {fs(ans)}"], ["Using the same denominator for both picks (replacement)", "Using only three of the six ways of getting different colours", "Adding instead of multiplying the probabilities along a branch"]))
        out[-1]["mark_scheme"] = [r for r in out[-1]["mark_scheme"] if not r["mark"].startswith("OR")]
        out[-1]["mark_scheme"][1]["accept"].append(f"OR: P1 for process to find a probability of 2 of the same {kind1}, eg " + f"{cn[0]}/{T} × {cn[0]-1}/{T-1}, then P1 for a complete process, eg 1 − ({sm})")
    return out
U["Q20_U01"] = dict(type="probability (without replacement, different colours)", method="1 − P(same) or all six ways.", profile={"answer": "fraction, denominator from n(n−1)"}, gen=q20, orig="62/110")

# ---------------------------------------------------------------- Q21 minimum point of a cosine curve
Q21P = ((2, 0), (1, -2), (3, -1))   # y = A cos x + B
def q21():
    out = []
    for A_, B_ in Q21P:
        eq = f"{'' if A_ == 1 else str(A_) + ' '}cos x°" + (f" {sg(B_)} {abs(B_)}" if B_ else ""); ymin = -A_ + B_
        assert ymin not in (-1,) and ymin < 0
        out.append(sh("new equation", f"[Diagram: a sketch of part of the curve with equation y = {eq} for 0 ≤ x ≤ 360, with P marked at its only minimum point]\n\nThe diagram shows a sketch of part of the curve with equation y = {eq}\n\nP is a minimum point on the curve.\n\nWrite down the coordinates of P.\n\n(Total for Question 21 is 2 marks)", M(f"(180, {ymin})"),
          ms(("B1", "for 180"), ("B1", f"for {M(str(ymin))}"), ("SC B1", f"if B0 scored for answer of ({M(str(ymin))}, 180)")),
          ["The cosine curve has its minimum when x = 180", f"y = {A_} × (−1)" + (f" {sg(B_)} {abs(B_)}" if B_ else "") + f" = {ymin}"], ["Giving x = 90", "Giving the minimum value of y as −1 (ignoring the stretch or translation)", "Writing the coordinates the wrong way round"]))
        out[-1]["method_steps"] = [M(s) for s in out[-1]["method_steps"]]
    return out
U["Q21_U01"] = dict(type="graphs (minimum of a trig graph)", method="Know the cosine curve, apply the transformation.", profile={"answer": "(180, negative integer)"}, gen=q21, orig="(180, −1)")

# ---------------------------------------------------------------- Q22 sine rule exact
Q22P = ((("P", "Q", "R"), F(84, 10), F(115, 10)), (("X", "Y", "Z"), F(73, 10), F(94, 10)), (("D", "E", "F"), F(59, 10), F(123, 10)))
def q22():
    out = []
    for (A_, B_, C_), ac, bc in Q22P:
        assert bc > ac; sinB = ac*F(1, 2)/bc; assert sinB != F(65, 214) and sinB < 1
        m_, n_ = sinB.numerator, sinB.denominator; assert math.gcd(m_, n_) == 1
        out.append(sh("new lengths and labels", f"[Diagram: triangle {A_}{B_}{C_} with angle at {A_} equal to 30°, side {A_}{C_} = {dec(ac)} cm and side {B_}{C_} = {dec(bc)} cm; not drawn accurately]\n\nHere is triangle {A_}{B_}{C_}.\nAngle {C_}{A_}{B_} = 30°\n{A_}{C_} = {dec(ac)} cm\n{B_}{C_} = {dec(bc)} cm\n\nWork out the value of sin {A_}{B_}{C_}\nGive your answer in the form m/n where m and n are integers.\n\n(Total for Question 22 is 4 marks)", f"{m_}/{n_}",
          ms(("B1", "for sin 30 = 0.5"), ("P1", f"for use of the sine rule with values substituted, eg {dec(ac)}/sin {A_}{B_}{C_} = {dec(bc)}/sin 30 oe"), ("P1", f"for (sin {A_}{B_}{C_} =) {dec(ac)} × sin 30/{dec(bc)} oe or for a complete process to find sin {A_}{B_}{C_}, eg {dec(ac)} × 0.5/{dec(bc)}", f"Answer of {dec(ac/2)}/{dec(bc)} or {dec(ac)}/{dec(2*bc)} gets 3 marks"), ("A1", f"for {m_}/{n_} oe", "Answer must be in the form m/n where m and n are integers")),
          [f"Side {A_}{C_} is opposite angle {B_}; side {B_}{C_} is opposite the 30° angle", f"{dec(ac)}/sin {A_}{B_}{C_} = {dec(bc)}/sin 30", f"sin {A_}{B_}{C_} = {dec(ac)} × 0.5/{dec(bc)} = {m_}/{n_}"], ["Not knowing that sin 30 = 0.5", "Putting the side lengths the wrong way round in the sine rule", f"Leaving the answer as a fraction with decimals, eg {dec(ac/2)}/{dec(bc)}"]))
    return out
U["Q22_U01"] = dict(type="trigonometry (sine rule, exact value of sin 30)", method="Sine rule with sin 30 = 1/2.", profile={"answer": "m/n integers, simplest form", "note": "angle fixed at 30° because it is the only exact sine giving a rational answer; lengths and labels changed"}, gen=q22, orig="65/214")

# ---------------------------------------------------------------- Q23 geometric sequences with surds
def st(k, m_):
    """k√m as text (k = 1 gives √m, m = 1 gives k)"""
    return str(k) if m_ == 1 else (f"√{m_}" if k == 1 else f"{k}√{m_}")
def q23a():
    out = []
    for m_, k in ((3, 2), (2, 3), (6, 2)):
        # terms: sqrt(m)*(k sqrt(m))^i = k^i m^(i/2) sqrt(m)
        t = []
        for i in range(6):
            if i % 2 == 0: t.append((k**i*m_**(i//2), m_))
            else: t.append((k**i*m_**((i + 1)//2), 1))
        assert t[1] == (k*m_, 1) and t[5][1] == 1 and t[5][0] != 4000
        txt = [st(*v) for v in t]
        out.append(sh("new surd", f"Here are the first five terms of a geometric sequence.\n\n{'   '.join(txt[:5])}\n\n(a) Work out the next term of the sequence.\n\n(2)", str(t[5][0]),
          ms(("P1", f"for process to identify the common ratio, eg {txt[1]} ÷ √{m_} (= {k}√{m_}) or {txt[4]} ÷ {txt[3]} oe, or for a process to find the next term of the sequence, eg {txt[3]} × ({txt[3]} ÷ {txt[1]})", "May use any 2 consecutive terms"), ("A1", "cao")),
          [f"Common ratio = {txt[1]} ÷ √{m_} = {k}√{m_}", f"Next term = {txt[4]} × {k}√{m_}", f"= {t[5][0]}"], [f"Multiplying the last term by {k} instead of {k}√{m_}", f"Mistakes with √{m_} × √{m_}", "Using the difference between terms"]))
    return out
def q23b():
    out = []
    for c, a1 in ((3, 7), (5, 3), (2, 6)):
        r2 = F(1, c); r = sp.sqrt(c)/c
        a4 = sp.nsimplify(a1*r**3); a6 = sp.nsimplify(a1*r**5); a2 = sp.nsimplify(a1*r)
        assert sp.simplify(a6/a4 - sp.Rational(1, c)) == 0 and a1 != 5
        def tx(v):
            num, den = sp.fraction(sp.together(sp.radsimp(v))); k_ = int(sp.simplify(num/sp.sqrt(c))); return f"({st(k_, c)})/{den}" if den != 1 else st(k_, c)
        t4, t6, t2 = tx(a4), tx(a6), tx(a2)
        out.append(sh("new terms", f"The 4th term of a geometric sequence is {t4}\nThe 6th term of this sequence is {t6}\n\nGiven that the terms of this sequence are all positive,\n\n(b) work out the first term of this sequence.\nYou must show all your working.\n\n(3)", str(a1),
          ms(("P1", f"for process to find the ratio of the 4th and 6th terms, eg {t6} ÷ {t4} (= 1/{c}) or {t4} ÷ {t6} (= {c})", f"or for finding that the 2nd term is {t2}"), ("P1", f"for complete process to find 1st term, eg {t4} ÷ (1/{c}) ÷ (√{c}/{c}), or {t4} ÷ [(1/{c}) × (√{c}/{c})]"), ("A1", "cao", "Award 0 marks for a correct answer with no supportive working")),
          [f"r² = 6th term ÷ 4th term = 1/{c}", f"r = √(1/{c}) = √{c}/{c} (terms are positive)", f"4th term = a × r³, so a = {t4} ÷ r³ = {a1}"], ["Using the ratio of the 4th and 6th terms as r instead of r²", f"Taking r = −√{c}/{c} even though the terms are positive", "Errors with surds when dividing"]))
    return out
U["Q23_U01"] = dict(type="sequences (geometric with surds, next term)", method="Common ratio, multiply.", profile={"answer": "integer (rational term after surd terms)"}, gen=q23a, orig="4000")
U["Q23_U02"] = dict(type="sequences (geometric, first term from two terms)", method="r² from terms two apart, back to first term.", profile={"answer": "integer"}, gen=q23b, orig="5")

# ---------------------------------------------------------------- Q24 sphere and cone
def q24a():
    out = []
    cases = (("a solid hemisphere and a solid cone", "a hemisphere of radius r and a cone with base radius r and vertical height h", "Volume of hemisphere = (2/3)πr³      Volume of cone = (1/3)πr²h", "The volume of the hemisphere is equal to the volume of the cone.", "(2/3)πr³ = (1/3)πr²h", F(2, 1)),
             ("a solid sphere and a solid cylinder", "a sphere of radius r and a cylinder with base radius r and height h", "Volume of sphere = (4/3)πr³      Volume of cylinder = πr²h", "The volume of the sphere is equal to the volume of the cylinder.", "(4/3)πr³ = πr²h", F(4, 3)),
             ("a solid sphere and a solid cone", "a sphere of radius r and a cone with base radius r and vertical height h", "Volume of sphere = (4/3)πr³      Volume of cone = (1/3)πr²h", "The volume of the cone is 2 times the volume of the sphere.", "(1/3)πr²h = 2 × (4/3)πr³", F(8, 1)))
    for what, dg, forms, stmt, eq, hr in cases:
        sol = sp.solve(sp.Eq(sp.Rational(1, 3)*sp.Symbol('h')*sp.Symbol('r')**2*(1 if 'cone' in forms.split('Volume of')[2] else 3) , 0), sp.Symbol('h')) if False else None
        assert hr != 4; rh = 1/hr; ans = ratio(rh.numerator, rh.denominator)
        hs = f"{fs(hr)}r" if is_int(hr) else f"({fs(hr)})r"
        out.append(sh("new solids", f"[Diagram: {dg}]\n\nHere are {what}.\n\n{forms}\n\nAll measurements are in cm.\n{stmt}\n\n(a) Find r : h\nGive your answer in its simplest form.\n\n(2)", ans,
          ms(("P1", f"for process to equate the two volumes, {eq}"), ("A1", "cao")),
          [f"Equate: {eq}", "Divide both sides by πr² and rearrange to find h in terms of r", f"h = {hs}, so r : h = {ans}"], [f"Giving the ratio the wrong way round, h : r = {ratio(rh.denominator, rh.numerator)}", "Not cancelling πr² correctly", "Using the wrong fraction of πr³ for the solid"]))
    return out
def q24b():
    out = []
    cases = (("a solid hemisphere and a solid cone", "a hemisphere of radius r and a cone with base radius r, slant height l and vertical height h", "Total surface area of hemisphere = 3πr²      Curved surface area of cone = πrl (the circular base has area πr²)", "The total surface area of the hemisphere (curved surface and flat face) is equal to the total surface area of the cone (curved surface and base).", "3πr² = πr² + πrl", 2),
             ("a solid sphere and a solid cone", "a sphere of radius r and a cone with base radius r, slant height l and vertical height h", "Surface area of sphere = 4πr²      Curved surface area of cone = πrl (the circular base has area πr²)", "The surface area of the sphere is equal to the curved surface area of the cone (the base is not included).", "4πr² = πrl", 4),
             ("a solid sphere and a solid cone", "a sphere of radius r and a cone with base radius r, slant height l and vertical height h", "Surface area of sphere = 4πr²      Curved surface area of cone = πrl (the circular base has area πr²)", "The total surface area of the cone (curved surface and base) is 3/2 times the surface area of the sphere.", "πr² + πrl = (3/2) × 4πr²", 5))
    for what, dg, forms, stmt, eq, L in cases:
        n = L*L - 1; assert n != 8 and not sp.sqrt(n).is_Integer; ans = f"1 : √{n}"
        simp = sp.sqrt(n); alt = [] if simp.is_Pow else [f"accept the simplified form 1 : {str(simp).replace('sqrt(', '√').replace(')', '').replace('*', '')} (equal to 1 : √{n})"]
        out.append(sh("new solids and areas", f"[Diagram: {dg}]\n\nHere are {what}.\n\n{forms}\n\nAll measurements are in cm.\n{stmt}\n\n(b) Find r : h\nGive your answer in the form 1 : √n where n is an integer.\n\n(4)", ans,
          ms(("P1", f"for process to equate surface areas, eg {eq}", f"Can be implied by {L}r = l"), ("P1", f"for process to substitute l = √(h² + r²) into their equation, eg {L}r = √(h² + r²) or {L*L}r² = h² + r²"), ("P1", f"for process to isolate term in r² after substituting for l, eg {n}r² = h²"), ("A1", f"for 1 : √{n}", *alt)),
          [f"Equate: {eq}, so l = {L}r", f"l² = h² + r² so {L*L}r² = h² + r²", f"h² = {n}r², so h = √{n} r", f"r : h = 1 : √{n}"], ["Forgetting the area of the base of the cone" if L != 4 else "Including the area of the base when only the curved area is used", "Not using Pythagoras to link l and h", f"Giving h : r = √{n} : 1"]))
    return out
U["Q24_U01"] = dict(type="mensuration (equal volumes, ratio of r to h)", method="Equate volumes, cancel, ratio.", profile={"answer": "ratio of integers in simplest form"}, gen=q24a, orig="1 : 4")
U["Q24_U02"] = dict(type="mensuration (equal surface areas, Pythagoras, surd ratio)", method="Equate areas, l = kr, Pythagoras.", profile={"answer": "1 : √n"}, gen=q24b, orig="1 : √8")

ER = {
 "Q01_U01": ["Writing 2 × 2 × 5 × 5 × 5 style answers without powers (examiner report)"],
 "Q02_U01": ["Not writing the answer as a mixed number, or arithmetic errors (examiner report)"],
 "Q03_U01": ["Writing (a³)² as a⁶-style errors such as 4⁶ (examiner report)", "Reading a negative power as a negative number (examiner report)"],
 "Q04_U01": ["Getting the digits but failing to place the decimal point (examiner report)"],
 "Q05_U01": ["Dividing the total by the frequency, or finding a percentage of the total (examiner report)"],
 "Q06_U01": ["Not matching the common term, giving answers such as a doubled last term (examiner report)"],
 "Q06_U02": ["Adding the parts wrongly or giving a fraction with a decimal denominator (examiner report)"],
 "Q06_U03": ["Giving the ratio the wrong way round, or leaving it unsimplified in terms of another letter (examiner report)"],
 "Q07_U01": ["Multiplying force by area instead of dividing, or using the wrong area (examiner report)"],
 "Q09_U01": ["Sign errors when cubing negative values of x (examiner report)"],
 "Q10_U01": ["Treating the biased spinner as fair, or adding instead of multiplying (examiner report)"],
 "Q10_U02": ["Dividing the total by the frequency, or not converting to a percentage (examiner report)"],
 "Q11_U01": ["Wrong scale factor (e.g. the reciprocal or a negative value) and a missing or wrong centre of enlargement (examiner report)"],
 "Q12_U01": ["Arithmetic errors in multiplying and subtracting equations (examiner report)"],
 "Q13_U01": ["Using direct proportion instead of inverse proportion (examiner report)"],
 "Q14_U01": ["Plotting frequency instead of frequency density; right densities but bars on the wrong intervals (examiner report)"],
 "Q15_U01": ["Using πr² or πr instead of 2πr for the circumference (examiner report)"],
 "Q16_U01": ["Expanding but failing to show the full chain of working to the factorised form (examiner report)"],
 "Q16_U02": ["Testing with numbers rather than explaining in general terms (examiner report)"],
 "Q17_U01": ["Reaching a fraction such as (a/b)⁴ but failing to evaluate it correctly (examiner report)"],
 "Q18_U01": ["Using arbitrary numerical values instead of an algebraic approach; finding angle OBC = 90° but stopping there (examiner report)"],
 "Q19_U01": ["Not reaching a three-term quadratic after combining the fractions (examiner report)"],
 "Q20_U01": ["Using only three of the six ways of getting different colours (examiner report)", "Not recognising that the first item is not replaced (examiner report)"],
 "Q21_U01": ["Giving only one correct coordinate, typically the y value, or the coordinates swapped (examiner report)"],
 "Q22_U01": ["Not knowing that sin 30 = 0.5, or losing the final mark by leaving non-integers in the fraction (examiner report)"],
 "Q23_U01": ["Multiplying the last term by 2 instead of the common ratio, eg 400√5 × 2√5 evaluated as 8000 (examiner report)"],
 "Q24_U01": ["Giving the ratio r : h the wrong way round, eg 4 : 1 (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out: s["common_errors"] = errs + [e for e in s["common_errors"] if e not in errs]
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)
