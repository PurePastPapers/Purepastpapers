"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2022 Paper 2 (Pure 2, calculator). 3 shadows per unit."""
from ek9 import *
import sympy as sp, re
P = "EDX_9MA0_2022_JUNE_02"
U = {}; SKIP = {}
x, t, n = sp.symbols('x t n')
def S(e): return re.sub(r'√\((\d+)\)', r'√\1', str(e).replace('sqrt(', '√(').replace('**', '^').replace('*', '').replace('pi', 'π'))
def lin(m):
    m = sp.Rational(m); return ('−' if m < 0 else '') + ('' if abs(m) == 1 else (str(abs(m)) if abs(m).q == 1 else f'({abs(m)})')) + 'x'
def tm(c, i, first=False):
    c = sp.Rational(c); body = ('' if (abs(c) == 1 and i) else (S(abs(c)) if (abs(c).q == 1 or i == 0) else f'({S(abs(c))})')) + ('' if i == 0 else ('x' if i == 1 else f'x{"²³"[i-2]}'))
    return (('−' if c < 0 else '') + body) if first else ((' − ' if c < 0 else ' + ') + body)
def sgn(v, var=""): return (f"+ {S(v)}{var}" if v >= 0 else f"− {S(-v)}{var}")

# Q01 |a − bx| = c + x
def q01():
    out = []
    for a, b, c in ((5, 4, 8), (1, 3, 6), (4, 3, 2)):
        x1 = sp.Rational(c - a, -b - 1); x2 = sp.Rational(a + c, b - 1); assert all(c + v >= 0 for v in (x1, x2)) and not x1.is_integer
        out.append(sh("new equation", f"In this question you must show all stages of your working.\nSolutions relying entirely on calculator technology are not acceptable.\n\n[Figure 1: a sketch of the graph with equation y = |{a} − {b}x|]\n\nFigure 1 shows a sketch of the graph with equation y = |{a} − {b}x|\n\nSolve\n\n|{a} − {b}x| = {c} + x\n\n(4)",
          f"x = {S(x1)}, x = {S(x2)}", ms(("M1", f"Attempts {a} − {b}x = {c} + x ⇒ x = ..."), ("A1", f"Either x = {S(x1)} or x = {S(x2)}"), ("dM1", f"Attempts −({a} − {b}x) = {c} + x ⇒ x = ..."), ("A1", f"Both x = {S(x1)} and x = {S(x2)} with no extra solutions", "Squaring both sides is an alternative: M1 3TQ, A1, dM1 solve, A1")),
          [f"{a} − {b}x = {c} + x ⇒ x = {S(x1)}", f"{b}x − {a} = {c} + x ⇒ x = {S(x2)}", "Both make the right side positive, so both are valid"], ["Sign errors rearranging (examiner report)", f"Using {b}x + {a} = {c} + x for the second case (examiner report)"], cw="Solve"))
    return out
U["Q01_U01"] = dict(type="algebra (modulus equation)", method="Two cases, check validity.", profile={"answer": "one negative fraction, one positive"}, gen=q01, orig="x = −4/3, 10")

# Q02 exponential sketch and equation
def q02a():
    out = []
    for eq, yi, desc in (("y = 3 × 2ˣ", 3, "increasing"), ("y = (1/2)ˣ", 1, "decreasing"), ("y = 4 × 3ˣ", 4, "increasing")):
        out.append(sh("new exponential", f"(a) Sketch the curve with equation\n\n{eq}\n\nstating any points of intersection with the coordinate axes.\n\n(2)", f"{desc.capitalize()} exponential curve, above the x-axis, asymptote y = 0, crossing the y-axis at (0, {yi}); no x intercept",
          ms(("B1", f"Intercept (0, {yi})"), ("B1", f"Fully correct shape: {desc} curve in quadrants 1 and 2, approaching y = 0 {'as x → −∞' if desc == 'increasing' else 'as x → ∞'}, not crossing it")), ["Value at x = 0", "Asymptote y = 0"], [f"Intercept (0, {'1' if yi != 1 else '0'}) (examiner report: (0, 4) for 4ˣ)", "Curve crossing the x-axis"], cw="Sketch"))
    return out
def q02b():
    out = []
    for b, v in ((3, 50), (6, 200), (5, 80)):
        r = math.log(v)/math.log(b); assert f"{r:.2f}" != "3.32"
        out.append(sh("new equation", f"(b) Solve\n\n{b}ˣ = {v}\n\ngiving your answer to 2 decimal places.\n\n(2)", f"x = {r:.2f}", ms(("M1", f"x = log_{b} {v} or x ln {b} = ln {v}"), ("A1", f"awrt {r:.2f}")), [f"x = ln {v}/ln {b} = {r:.4f}"], ["Dividing the numbers instead of taking logs"], cw="Solve"))
    return out
U["Q02_U01"] = dict(type="graphs (exponential sketch)", method="Intercept at x = 0; asymptote y = 0.", profile={"answer": "sketch with intercept"}, gen=q02a, orig="(0, 1)")
U["Q02_U02"] = dict(type="logarithms (solve aˣ = b)", method="Take logs.", profile={"answer": "2 d.p."}, gen=q02b, orig="3.32")

# Q03 periodic sequence
def q03():
    out = []
    for a1, rule, f_, N in ((4, "aₙ₊₁ = 10 − aₙ", lambda a: 10 - a, 71), (2, "aₙ₊₁ = 1/(1 − aₙ)", lambda a: 1/(1 - a), 50), (7, "aₙ₊₁ = 11 − aₙ", lambda a: 11 - a, 63)):
        seq = [sp.Rational(a1)]
        for _ in range(N): seq.append(sp.nsimplify(f_(seq[-1])))
        order = next(k for k in range(1, 6) if seq[k] == seq[0]); tot = sum(seq[:N]); assert tot != 339
        out.append(sh(f"new recurrence (order {order})", f"A sequence of terms a₁, a₂, a₃, … is defined by\n\na₁ = {a1}\n{rule}\n\n(a) (i) Show that this sequence is periodic.\n\n(ii) State the order of this periodic sequence.\n\n(2)\n\n(b) Find the value of\n\nΣ from n = 1 to {N} of aₙ\n\n(2)",
          f"(a)(i) {', '.join(S(v) for v in seq[:order + 1])}, … repeats; (ii) order {order}; (b) {S(tot)}", ms(("B1", f"(a)(i) a₁ = {a1}, " + ", ".join(f"a{i+2} = {S(v)}" for i, v in enumerate(seq[1:order + 1])) + " ... and states periodic"), ("B1", f"(a)(ii) {order}"), ("M1", f"(b) Uses the repeating block: {N // order} × ({S(sum(seq[:order]))}) + remaining terms"), ("A1", f"(b) {S(tot)}")),
          [f"Terms: {', '.join(S(v) for v in seq[:order + 1])}", f"Block sum {S(sum(seq[:order]))}", f"{N} = {N // order} × {order} + {N % order}", f"Sum = {S(tot)}"], ["Miscounting the leftover terms", "Using the order as the period sum"], cw="Show; State; Find"))
    return out
U["Q03_U01"] = dict(type="sequences (periodic)", method="List terms; blocks × block sum + leftovers.", profile={"answer": "order; integer sum"}, gen=q03, orig="order 2; 339")

# Q04 first principles
def q04():
    out = []
    for a in (3, 5, 6):
        out.append(sh("new coefficient", f"Given that\n\ny = {a}x²\n\nuse differentiation from first principles to show that\n\ndy/dx = {2*a}x\n\n(3)", f"dy/dx = lim(h→0) [{a}(x + h)² − {a}x²]/h = lim(h→0) ({2*a}x + {a}h) = {2*a}x",
          ms(("M1", f"Gradient of chord: [{a}(x + h)² − {a}x²]/h"), ("A1", f"Simplifies to {2*a}x + {a}h"), ("A1*", f"Uses limit h → 0 to give {2*a}x, with correct notation")),
          [f"[{a}(x² + 2xh + h²) − {a}x²]/h", f"= {2*a}x + {a}h", f"→ {2*a}x as h → 0"], [f"Writing {a}x² + h or ({a}x + h)² for f(x + h) (examiner report)", "No limit statement"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="differentiation (first principles)", method="Chord gradient, simplify, limit.", profile={"answer": "kx"}, gen=q04, orig="4x")

# Q05 trapezium rule with log; scaling
Q05P = ((2, 3, 2, 1, 5, 4), (5, 4, 5, F(5, 2), 3, 25), (3, 5, 1, 1, 4, 9))
def q05():
    out = []
    for b, c, x0, h, k, m in Q05P:
        xs = [x0 + i*h for i in range(5)]; ys = [round(math.log(c*float(v))/math.log(b), 2) for v in xs]
        T = float(h)/2*(ys[0] + ys[-1] + 2*sum(ys[1:-1])); j = round(math.log(m)/math.log(b)); assert b**j == m; W = float(xs[-1] - xs[0])
        ii = k*T; i2 = j*W + T; assert f"{T:.3g}" != "13.3"
        xt = "   ".join(dec(v) for v in xs); yt = "   ".join(f"{v:.2f}".rstrip('0').rstrip('.') if v == int(v) else f"{v:.2f}" for v in ys)
        out.append(sh("new log function and interval", f"The table below shows corresponding values of x and y for y = log{b} {c}x\n\nThe values of y are given to 2 decimal places as appropriate.\n\nx   {xt}\ny   {yt}\n\n(a) Using the trapezium rule with all the values of y in the table, find an estimate for\n\n∫ from {dec(xs[0])} to {dec(xs[-1])} of log{b} {c}x dx\n\n(3)\n\nUsing your answer to part (a) and making your method clear, estimate\n\n(b) (i) ∫ from {dec(xs[0])} to {dec(xs[-1])} of log{b} ({c}x)^{k} dx\n\n(ii) ∫ from {dec(xs[0])} to {dec(xs[-1])} of log{b} {m*c}x dx\n\n(3)".replace("log2", "log₂ ").replace("log3", "log₃ ").replace("log5", "log₅ "),
          f"(a) {sf(T)}; (b)(i) {sf(ii)}; (ii) {sf(i2)}", ms(("B1", f"(a) h = {dec(h)}"), ("M1", f"(a) Correct trapezium structure: ({dec(h)}/2)[{ys[0]} + {ys[-1]} + 2({' + '.join(str(v) for v in ys[1:-1])})]"), ("A1", f"(a) awrt {sf(T)}"), ("B1ft", f"(b)(i) {k} × their (a) = {sf(ii)}"), ("M1", f"(b)(ii) log{b} {m*c}x = {j} + log{b} {c}x, so adds {j} × {dec(W)} = {dec(j*W)}"), ("A1ft", f"(b)(ii) awrt {sf(i2)}")),
          [f"h = {dec(h)}", f"Trapezium: {T:.4f}", f"(i) Power law: {k} × {T:.4f}", f"(ii) log{b}({m}·{c}x) = {j} + log{b} {c}x; add {j} × {dec(W)}"], ["Using h = width/5 instead of width/4 (examiner report)", f"Multiplying by {j} or {m} instead of adding {j} × width (examiner report)"], cw="Find; Estimate"))
    return out
U["Q05_U01"] = dict(type="numerical methods (trapezium rule, log laws)", method="Trapezium; power law scales; product law adds a constant × width.", profile={"givens": "2 d.p. table", "answer": "3 s.f."}, gen=q05, orig="13.3; 133; 25.3")

# Q06 trig function: max point, sign change, Newton-Raphson
Q06P = ((6, 2, 7), (7, 3, 4), (9, 2, 8))
def q06_vals(a, b, c):
    f = lambda v: a*math.sin(v/2) - b*v + c; fp = lambda v: a/2*math.cos(v/2) - b
    xm = 4*math.pi + 2*math.acos(2*b/a); r = next(k for k in range(1, 12) if f(k) > 0 and f(k + 1) < 0); x1 = (r + 1) - f(r + 1)/fp(r + 1)
    return f, fp, xm, r, x1
def q06_stem(a, b, c):
    return f"[Figure 2: part of the curve y = f(x) for x > 0, crossing the x-axis at x = α, with a local maximum point P below the x-axis to the right of α]\n\nFigure 2 shows a sketch of part of the curve with equation y = f(x) where\n\nf(x) = {a} sin(½x) − {b}x + {c}     x > 0\n\nand x is measured in radians.\n\n"
def q06ac():
    out = []
    for a, b, c in Q06P:
        f, fp, xm, r, x1 = q06_vals(a, b, c); assert f(xm) < 0 and sf(xm) != "14.0"
        out.append(sh("new function", q06_stem(a, b, c) + f"The point P, shown in Figure 2, is a local maximum point on the curve.\n\nUsing calculus and the sketch in Figure 2,\n\n(a) find the x coordinate of P, giving your answer to 3 significant figures.\n\n(4)\n\nThe curve crosses the x-axis at x = α, as shown in Figure 2.\n\n(c) Taking x₀ = {r + 1} as a first approximation to α, apply the Newton-Raphson method once to f(x) to obtain a second approximation to α.\nShow your method and give your answer to 3 significant figures.\n\n(2)",
          f"(a) x = {sf(xm)}; (c) {sf(x1)}", ms(("M1", f"(a) f′(x) = {S(sp.Rational(a, 2))} cos(½x) − {b}"), ("A1", "(a) Correct derivative"), ("dM1", f"(a) Sets = 0: cos(½x) = {S(sp.Rational(2*b, a))} and finds the x for P using the sketch (4π + 2 arccos({S(sp.Rational(2*b, a))}))"), ("A1", f"(a) x = {sf(xm)} cao"),
             ("M1", f"(c) x₁ = {r + 1} − f({r + 1})/f′({r + 1}) = {r + 1} − ({f(r + 1):.4f})/({fp(r + 1):.4f})"), ("A1", f"(c) awrt {sf(x1)}")),
          [f"f′(x) = {a/2:g} cos(½x) − {b}", f"cos(½x) = {S(sp.Rational(2*b, a))}: ½x = {math.acos(2*b/a):.4f} + 2π (second maximum)", f"x = {xm:.4f}", f"f({r + 1}) = {f(r + 1):.4f}, f′({r + 1}) = {fp(r + 1):.4f}", f"x₁ = {x1:.4f}"],
          ["Using degrees", "Giving the first maximum instead of P (use the sketch)", "Quoting the calculator root without the Newton-Raphson step (examiner report)"], cw="Find; Apply"))
    return out
def q06b():
    out = []
    for a, b, c in Q06P:
        f, fp, xm, r, x1 = q06_vals(a, b, c)
        out.append(sh("new function", q06_stem(a, b, c) + f"The curve crosses the x-axis at x = α, as shown in Figure 2.\n\nGiven that, to 3 decimal places, f({r}) = {f(r):.3f} and f({r + 1}) = {f(r + 1):.3f}\n\n(b) explain why α must lie in the interval [{r}, {r + 1}]\n\n(1)", f"f({r}) = {f(r):.3f} > 0 and f({r + 1}) = {f(r + 1):.3f} < 0, there is a change of sign and f is continuous on [{r}, {r + 1}], so the root α lies in the interval",
          ms(("B1", f"Change of sign between f({r}) and f({r + 1}) and f(x) is continuous")), ["Sign change", "Continuity"], ["Not mentioning continuity (examiner report)"], cw="Explain"))
    return out
U["Q06_U01"] = dict(type="differentiation and Newton-Raphson", method="f′ = 0 for the stated maximum; one N-R step.", profile={"answer": "3 s.f."}, gen=q06ac, orig="14.0; 4.80")
U["Q06_U02"] = dict(type="numerical methods (sign change)", method="Sign change + continuity.", profile={"answer": "explanation"}, gen=q06b, orig="[4, 5]")

# Q07 binomial expansion and over/under estimate
def q07():
    out = []
    for A, B, pw, xv in ((9, -8, sp.Rational(1, 2), sp.Rational(1, 4)), (4, -3, sp.Rational(-1, 2), sp.Rational(1, 3)), (25, -4, sp.Rational(1, 2), sp.Rational(1, 2))):
        e = sp.series((A + B*x)**pw, x, 0, 4).removeO(); cs = [e.coeff(x, i) for i in range(4)]; ex = ''.join(tm(cs[i], i, i == 0) for i in range(4))
        tgt = (A + B*xv)**pw; over = all(c <= 0 for c in [e.coeff(x, i) for i in range(1, 4)])
        word = "overestimate" if over else "underestimate"; reason = "all the terms after the first are negative (for positive x), so the omitted terms are negative" if over else "all the terms are positive (for positive x), so the omitted terms are positive"
        expr = f"√({A} − {-B}x)" if pw == sp.Rational(1, 2) else f"1/√({A} − {-B}x)"; tg = S(sp.nsimplify(tgt))
        out.append(sh(("power −1/2; " if pw < 0 else "") + word + (" (flipped)" if not over else ""), f"(a) Find the first four terms, in ascending powers of x, of the binomial expansion of\n\n{expr}\n\nwriting each term in simplest form.\n\n(3)\n\nA student uses this expansion with x = {S(xv)} to find an approximation for {tg}\n\nUsing the answer to part (a) and without doing any calculations,\n\n(b) state whether this approximation will be an overestimate or an underestimate of {tg}, giving a brief reason for your answer.\n\n(2)".replace(" 1/√(", " (").replace("\n\n(4 − 3x)\n", "\n\n1/√(4 − 3x)\n"),
          f"(a) {ex}; (b) {word}: {reason}", ms(("B1", f"Takes out {S(sp.sqrt(A))}" + (" as a factor" if pw > 0 else " (as 1/" + S(sp.sqrt(A)) + ")")), ("M1", "Correct binomial structure for the x² or x³ term"), ("A1", f"{ex}"), ("B1", f"(b) {word}"), ("B1", f"(b) Reason: {reason}")) if False else ms(("B1", f"Takes out {S(sp.sqrt(A))}" + (" as a factor" if pw > 0 else "⁻¹ as a factor")), ("M1", "Correct binomial coefficients for at least two terms"), ("A1", "Two correct simplified terms"), ("A1", f"All four: {ex}"), ("B1", f"(b) {word} with reason: {reason}")),
          [f"({A} − {-B}x)^{S(pw)} = {S(sp.Pow(A, pw))}(1 − {S(sp.Rational(-B, A))}x)^{S(pw)}", "Binomial series to x³", f"x = {S(xv)} gives {tg}", f"Signs of the omitted terms ⇒ {word}"], ["Not taking the factor out correctly (examiner report)", "Sign errors in the x² term", "Doing a calculation instead of using the signs"], cw="Find; State"))
    return out
U["Q07_U01"] = dict(type="binomial expansion (fractional power)", method="Factor out; expand; omitted-term signs decide over/under.", profile={"answer": "fraction coefficients; over/under"}, gen=q07, orig="2 − 9x/4 − 81x²/64 − 729x³/512; overestimate")

# Q08 exact area under (x − p)(x − q)/(k√x)
def q08():
    out = []
    for p_, q_, k in ((3, 4, 2), (2, 16, 3), (2, 9, 5)):
        y = (x - p_)*(x - q_)/(k*sp.sqrt(x)); I = sp.simplify(sp.integrate(sp.expand(y), (x, p_, q_))); A_ = sp.nsimplify(sp.radsimp(-I)); assert A_ > 0
        Ae = sp.expand(A_); out.append(sh("new curve", f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\n[Figure 3: part of the curve below the x-axis between its two x intercepts; region R shaded]\n\nFigure 3 shows a sketch of part of a curve with equation\n\ny = (x − {p_})(x − {q_})/({k}√x)     x > 0\n\nThe region R, shown shaded in Figure 3, is bounded by the curve and the x-axis.\n\nFind the exact area of R, writing your answer in the form a√{p_} + b, where a and b are constants to be found.\n\n(6)",
          f"Area = {S(Ae)}", ms(("M1", "Expands and divides by √x"), ("A1", f"y = (1/{k})(x^(3/2) − {p_ + q_}x^(1/2) + {p_*q_}x^(−1/2))"), ("dM1", "Integrates: power increases by 1 for at least two terms"), ("A1", "Correct integral"), ("M1", f"Uses limits {p_} and {q_} (the roots) and subtracts"), ("A1", f"Area = {S(Ae)} (positive)")),
          [f"Roots x = {p_}, {q_}", f"Integral from {p_} to {q_} = {S(sp.expand(I))}", f"Area = {S(Ae)}"], ["Leaving the answer negative", "Wrong limits", "Not simplifying √8 or √12"], cw="Find"))
    return out
U["Q08_U01"] = dict(type="integration (area, fractional powers)", method="Divide by √x; integrate; roots as limits; take positive area.", profile={"answer": "a√k + b"}, gen=q08, orig="(56√2 − 64)/15 form")

# Q09 Ferris wheel |A sin(bt + α)|
Q09P = ((60, 2, 900, "an observation wheel"), (40, F(15, 10), 600, "a Ferris wheel at a fair"), (80, F(25, 10), 1200, "a giant wheel by a river"))
def q09_stem(M, h0, Pd, w):
    return f"[Figure 4: {w}; Figure 5: the graph of H against t for one revolution: H starts just above 0, rises to the maximum, falls to 0 and starts to rise again]\n\nThe height above the ground, H m, of a passenger on {w}, t seconds after the wheel starts turning, is modelled by the equation\n\nH = |A sin(bt + α)°|\n\nwhere A, b and α are constants.\n\nFigure 5 shows a sketch of the graph of H against t, for one revolution of the wheel.\n\nGiven that\n• the maximum height of the passenger above the ground is {M} m\n• the passenger is {dec(h0)} m above the ground when the wheel starts turning\n• the wheel takes {Pd} seconds to complete one revolution\n\n"
def q09a():
    out = []
    for M, h0, Pd, w in Q09P:
        b = F(360, 2*Pd); al = math.degrees(math.asin(float(h0)/M)); assert b != F(1, 4)
        out.append(sh("new wheel", q09_stem(M, h0, Pd, w) + "(a) find a complete equation for the model, giving the exact value of A, the exact value of b and the value of α to 3 significant figures.\n\n(4)", f"H = |{M} sin(({fs(b)})t + {sf(al)})°|",
          ms(("B1", f"A = ±{M} or b = {fs(b)}"), ("B1", f"A = ±{M} and b = {fs(b)}", f"One revolution is one period of |sin|: 180/b = {Pd}"), ("M1", f"|{M} sin α| = {dec(h0)} ⇒ α = ..."), ("A1", f"H = |{M} sin(({fs(b)})t + {sf(al)})°|")),
          [f"A = {M}", f"Each arch lasts {Pd // 2} s: 180/b = {Pd // 2}? No: |sin| has period 180/b and one revolution is one arch of |sin| pair; b = {fs(b)}", f"sin α = {dec(h0)}/{M}: α = {al:.4f}"] if False else [f"A = {M}", f"Period of |sin(bt)°| is 180/b = {Pd} ⇒ b = {fs(b)}", f"sin α = {dec(h0)}/{M} ⇒ α = {al:.4f}°"],
          ["Using 360/b for the period of the modulus (examiner report)", "Taking α in radians"], cw="Find"))
    return out
def q09b():
    out = []
    for M, h0, Pd, w in Q09P:
        out.append(sh("new wheel", q09_stem(M, h0, Pd, w) + "(b) Explain why an equation of the form\n\nH = |A sin(bt + α)°| + d\n\nwhere d is a positive constant, would be a more appropriate model.\n\n(1)", f"The first model gives H = 0 at its lowest point, but on {w} the passenger's lowest point is above the ground, so the minimum height should be d > 0",
          ms(("B1", "The model's minimum height is 0 (passenger at ground level); in reality the lowest point is above the ground", f"Not just 'the passenger starts {dec(h0)} m above the ground' (already in the model)")), ["Minimum of the model"], [f"Saying d is because the passenger starts {dec(h0)} m up (examiner report)"], cw="Explain"))
    return out
U["Q09_U01"] = dict(type="trigonometry (modelling with |sin|)", method="Amplitude, period of |sin|, phase from the start height.", profile={"answer": "exact A, b; 3 s.f. α"}, gen=q09a, orig="H = |50 sin(¼t + 1.15)°|")
U["Q09_U02"] = dict(type="modelling (refinement)", method="Model minimum 0 vs real minimum above ground.", profile={"answer": "explanation"}, gen=q09b, orig="minimum height not 0")

# Q10 rational function, inverse, composite range
Q10P = (((6, 1, 3, 2), F(-1), 9), ((10, 3, 5, 4), F(1, 2), 25), ((12, 7, 4, 3), F(2), 4))
def q10_f(a, b, c, d): return lambda v: (a*v + b)/(c*v + d)
def q10_stem(a, b, c, d): return f"The function f is defined by\n\nf(x) = ({a}x + {b})/({c}x + {d})     x > −{fs(F(d, c))}\n\n"
def q10a():
    out = []
    for (a, b, c, d), v, K in Q10P:
        xv = (d*v - b)/(a - c*v); assert q10_f(a, b, c, d)(xv) == v and xv > F(-d, c) and xv < 0
        out.append(sh("new function", q10_stem(a, b, c, d) + f"(a) Find f⁻¹({fs(v)})\n\n(2)", f"{fs(xv)}", ms(("M1", f"Sets ({a}x + {b})/({c}x + {d}) = {fs(v)} and solves (or finds f⁻¹ and substitutes)"), ("A1", fs(xv))), [f"{a}x + {b} = {fs(v)}({c}x + {d})", f"x = {fs(xv)}"], ["Finding f(" + fs(v) + ") instead", "Finding 1/f"], cw="Find"))
    return out
def q10bcd():
    out = []
    for (a, b, c, d), v, K in Q10P:
        A_ = F(a, c); B_ = b - A_*d; f = q10_f(a, b, c, d); r = int(math.isqrt(K)); lo, hi = sorted([f(F(0)), f(F(r))]); assert B_ < 0
        out.append(sh("new functions", q10_stem(a, b, c, d) + f"(b) Show that\n\nf(x) = A + B/({c}x + {d})\n\nwhere A and B are constants to be found.\n\n(2)\n\nThe function g is defined by\n\ng(x) = {K} − x²     0 ≤ x ≤ {r}\n\n(c) State the range of g⁻¹\n\n(1)\n\n(d) Find the range of fg⁻¹\n\n(3)",
          f"(b) A = {fs(A_)}, B = {fs(B_)}; (c) 0 ≤ g⁻¹(x) ≤ {r}; (d) {fs(lo)} ≤ fg⁻¹(x) ≤ {fs(hi)}", ms(("M1", f"(b) Divides or writes {a}x + {b} = {fs(A_)}({c}x + {d}) + ..."), ("A1", f"(b) f(x) = {fs(A_)} − {fs(-B_)}/({c}x + {d})"), ("B1", f"(c) 0 ≤ g⁻¹(x) ≤ {r}"), ("M1", f"(d) Uses the range of g⁻¹ as the domain of f: f(0) or f({r})"), ("dM1", f"(d) Both f(0) = {fs(f(F(0)))} and f({r}) = {fs(f(F(r)))}"), ("A1", f"(d) {fs(lo)} ≤ fg⁻¹(x) ≤ {fs(hi)}")),
          [f"f(x) = {fs(A_)} + ({fs(B_)})/({c}x + {d})", f"Range of g is [0, {K}] so g⁻¹ has range [0, {r}]", f"f is increasing: f(0) = {fs(f(F(0)))}, f({r}) = {fs(f(F(r)))}"], [f"Using x = 0 and {K} in f (examiner report)", "Confusing domain and range of g⁻¹"], cw="Show that; State; Find"))
    return out
U["Q10_U01"] = dict(type="functions (inverse value)", method="Solve f(x) = value.", profile={"answer": "negative fraction"}, gen=q10a, orig="−1/10")
U["Q10_U02"] = dict(type="functions (rearrange, inverse, composite range)", method="A + B/(cx + d); range of g⁻¹ = domain of g; apply f at the ends.", profile={"answer": "fractions"}, gen=q10bcd, orig="A = 4, B = −7; [0, 4]; 5/3 ≤ fg⁻¹ ≤ 37/11")

# Q11 proof n(n² + k) even
def q11():
    out = []
    for expr, odd_step, even_step in (("n(n² + 3)", "n = 2m + 1: n² + 3 = 4m² + 4m + 4 = 2(2m² + 2m + 2), even, so the product is even", "n = 2m: n(n² + 3) = 2m(4m² + 3), even"), ("n(n² + 11)", "n = 2m + 1: n² + 11 = 4m² + 4m + 12 = 2(2m² + 2m + 6), even", "n = 2m: 2m(4m² + 11), even"), ("n(3n² + 1)", "n = 2m + 1: 3n² + 1 = 12m² + 12m + 4 = 2(6m² + 6m + 2), even", "n = 2m: 2m(12m² + 1), even")):
        out.append(sh("new expression", f"Prove, using algebra, that\n\n{expr}\n\nis even for all n ∈ ℕ\n\n(4)", f"Even case: {even_step}; odd case: {odd_step}; so {expr} is even for all n",
          ms(("M1", "Considers n even, n = 2m, and attempts the expression"), ("A1", f"{even_step} with reason"), ("dM1", "Considers n odd, n = 2m + 1, and attempts the expression"), ("A1", f"{odd_step}, and a conclusion covering all n")),
          ["Split into even and odd n", "Factor out 2 in each case", "Conclude"], ["Proof by examples instead of algebra (examiner report)", "No final conclusion"], cw="Prove"))
    return out
U["Q11_U01"] = dict(type="proof (exhaustion, parity)", method="Cases n even/odd; factor 2.", profile={"answer": "proof"}, gen=q11, orig="n(n² + 5) even")

# Q12 quotient rule and stationary points condition
def q12():
    out = []
    for p_, a in ((2, 3), (4, 2), (3, 5)):
        k = sp.symbols('k', positive=True); f = sp.exp(p_*x)/(a*x**2 + k); quad = p_*a*x**2 - 2*a*x + p_*k
        assert sp.simplify(sp.diff(f, x) - quad*sp.exp(p_*x)/(a*x**2 + k)**2) == 0; kmax = sp.Rational(a, p_**2); assert kmax != sp.Rational(4, 9)
        out.append(sh("new function", f"The function f is defined by\n\nf(x) = e^{p_}x/({a}x² + k)\n\nwhere k is a positive constant.\n\n(a) Show that\n\nf′(x) = ({p_*a}x² − {2*a}x + {p_}k)g(x)\n\nwhere g(x) is a function to be found.\n\n(3)\n\nGiven that the curve with equation y = f(x) has at least one stationary point,\n\n(b) find the range of possible values of k.\n\n(3)".replace("e^2x", "e²ˣ").replace("e^3x", "e³ˣ").replace("e^4x", "e⁴ˣ"),
          f"(a) g(x) = e^({p_}x)/({a}x² + k)²; (b) 0 < k ≤ {S(kmax)}", ms(("M1", "Quotient (or product) rule"), ("A1", f"f′(x) = [{p_}e^({p_}x)({a}x² + k) − {2*a}xe^({p_}x)]/({a}x² + k)²"), ("A1", f"g(x) = e^({p_}x)/({a}x² + k)²"), ("B1", f"Stationary ⇒ {p_*a}x² − {2*a}x + {p_}k = 0 (g(x) ≠ 0)"), ("M1", f"b² − 4ac ≥ 0: {4*a*a} − {4*p_*a*p_}k ≥ 0"), ("A1", f"0 < k ≤ {S(kmax)}")),
          ["Quotient rule", "Factor the exponential", f"Discriminant ≥ 0 ⇒ k ≤ {S(kmax)}", "k > 0 given"], ["Using > instead of ≥", "Forgetting k > 0", "Product rule sign errors"], cw="Show that; Find"))
    return out
U["Q12_U01"] = dict(type="differentiation (quotient rule, discriminant)", method="Quotient rule; quadratic factor has real roots.", profile={"answer": "0 < k ≤ fraction"}, gen=q12, orig="g = e³ˣ/(4x² + k)²; 0 < k ≤ 4/9")

# Q13 collinear points, D on OB extended with CD ∥ OA
def q13():
    out = []
    for A, B, lam, coord in (((3, -2, 4), (2, 0, 4), 4, 1), ((-2, 5, 1), (3, 3, 0), 3, 0), ((1, 4, -3), (6, 0, 2), 3, 2)):
        A_, B_ = sp.Matrix(A), sp.Matrix(B); C = A_ + lam*(B_ - A_); D = lam*B_; assert (D - C) == (lam - 1)*A_
        OD = sp.sqrt(D.dot(D)); assert not OD.is_integer and OD != 10*sp.sqrt(13)
        Cs = [str(v) for v in C]; Cs[coord] = 'p'
        v = lambda w: " ".join(f"{'' if i == 0 and c >= 0 else ('+ ' if c >= 0 else '− ')}{abs(c) if abs(c) != 1 else ''}{e}" for i, (c, e) in enumerate(zip(w, "ijk")) if c != 0)
        Ct = " ".join(f"{'' if i == 0 else '+ '}{s}{e}" if s == 'p' else (f"{'' if i == 0 and int(s) >= 0 else ('+ ' if int(s) >= 0 else '− ')}{abs(int(s)) if abs(int(s)) != 1 else ''}{e}") for i, (s, e) in enumerate(zip(Cs, "ijk")) if s == 'p' or int(s) != 0)
        out.append(sh("new points", f"Relative to a fixed origin O\n• the point A has position vector {v(A)}\n• the point B has position vector {v(B)}\n• the point C has position vector {Ct}\n\nwhere p is a constant.\n\nGiven that A, B and C lie on a straight line,\n\n(a) find the value of p.\n\n(3)\n\nThe line segment OB is extended to a point D so that CD→ is parallel to OA→\n\n(b) Find |OD→|, writing your answer as a fully simplified surd.\n\n(3)",
          f"(a) p = {C[coord]}; (b) |OD| = {S(OD)}", ms(("M1", f"Uses AB→ = {v(list(B_ - A_))} with a line through A (or ratio of components)"), ("dM1", f"Finds the multiple λ = {lam} from a known component"), ("A1", f"p = {C[coord]}"), ("M1", "Sets OD = μOB and CD = νOA (or OD = OC + νOA)"), ("dM1", f"Solves: μ = {lam}"), ("A1", f"|OD| = {lam} × {S(sp.sqrt(B_.dot(B_)))} = {S(OD)}")),
          [f"AC = λAB with λ = {lam}", f"p = {C[coord]}", f"D = μB, D − C = νA ⇒ μ = {lam}, ν = {lam - 1}", f"|OD| = {S(OD)}"], ["Working with magnitudes instead of vectors (examiner report)", "Not simplifying the surd"], cw="Find"))
    return out
U["Q13_U01"] = dict(type="vectors (collinear points, parallel lines)", method="Line through A and B; D = μB with D − C = νA.", profile={"answer": "integer p; simplified surd"}, gen=q13, orig="p = 32; 10√13")

# Q14 partial fractions + separable DE
Q14P = ((3, 1, 4), (4, 2, 14), (5, 1, F(5)))
def q14_vals(a, t0, V0):
    Cc = F(V0)*(t0 + 1)/(a*t0 - 1); return a + 1, Cc
def q14ab():
    out = []
    for a, t0, V0 in Q14P:
        k, Cc = q14_vals(a, t0, V0); Vt = f"{fs(Cc)}({a}t − 1)/(t + 1)" if Cc.denominator == 1 else f"{Cc.numerator}({a}t − 1)/({Cc.denominator}(t + 1))"
        out.append(sh("new model", f"(a) Express {k}/(({a}x − 1)(x + 1)) in partial fractions.\n\n(3)\n\nWhen chemical A and chemical B are mixed, a gas is produced.\nA scientist mixed these two chemicals and measured the total volume of gas produced over a period of time.\n\nThe total volume of gas produced, V m³, t hours after the chemicals were mixed, is modelled by the differential equation\n\ndV/dt = {k}V/(({a}t − 1)(t + 1))     V ≥ 0  t ≥ c\n\nwhere c is a constant.\n\nGiven that exactly {t0} hour{'s' if t0 > 1 else ''} after the chemicals were mixed, a total volume of {dec(V0)} m³ of gas had been produced,\n\n(b) solve the differential equation to show that\n\nV = {Vt}\n\n(5)",
          f"(a) {a}/({a}x − 1) − 1/(x + 1); (b) V = {Vt}", ms(("M1", "Correct form A/(ax − 1) + B/(x + 1) and finds A and B"), ("A1", f"Either A = {a} or B = −1"), ("A1", f"{a}/({a}x − 1) − 1/(x + 1)"), ("B1", "Separates variables: ∫ 1/V dV = ∫ ... dt"), ("M1", f"Integrates the partial fractions: ln({a}t − 1) − ln(t + 1) (+c)"), ("A1ft", f"ln V = ln({a}t − 1) − ln(t + 1) + c"), ("M1", f"Substitutes t = {t0}, V = {dec(V0)} to find c"), ("A1*", f"V = {Vt}")),
          [f"{k} = A(x + 1) + B({a}x − 1): x = −1 gives B = −1, x = 1/{a} gives A = {a}", f"ln V = ln({a}t − 1) − ln(t + 1) + c", f"V = K({a}t − 1)/(t + 1), K = {fs(Cc)}"], ["Not separating variables before using the partial fractions (examiner report)", "Losing the coefficient when integrating a/(at − 1)"], cw="Express; Show that"))
    return out
def q14c():
    out = []
    for a, t0, V0 in Q14P:
        k, Cc = q14_vals(a, t0, V0); Vt = f"{fs(Cc)}({a}t − 1)/(t + 1)" if Cc.denominator == 1 else f"{Cc.numerator}({a}t − 1)/({Cc.denominator}(t + 1))"; lim = Cc*a; mins = F(60, a); assert lim != 6 and mins != 30
        out.append(sh("new model", f"The total volume of gas produced, V m³, t hours after two chemicals were mixed, is modelled by\n\nV = {Vt}\n\nThe scientist noticed that\n• there was a time delay between the chemicals being mixed and gas being produced\n• there was a limit to the total volume of gas produced\n\nDeduce from the model\n\n(c) (i) the time delay giving your answer in minutes,\n\n(ii) the limit giving your answer in m³\n\n(2)",
          f"(i) {dec(mins)} minutes; (ii) {dec(lim)} m³", ms(("B1", f"(i) {dec(mins)} (minutes)"), ("B1", f"(ii) {dec(lim)} (m³)")), [f"V = 0 when t = 1/{a} h = {dec(mins)} min", f"As t → ∞, V → {fs(Cc)} × {a} = {dec(lim)}"], [f"Giving 1/{a} hours, not minutes (examiner report)", f"Using V at t = {t0} as the limit (examiner report)"], cw="Deduce"))
    return out
U["Q14_U01"] = dict(type="differential equations (partial fractions, separable)", method="Partial fractions; separate; integrate; constant from condition.", profile={"answer": "given V(t)"}, gen=q14ab, orig="2/(2x − 1) − 1/(x + 1); V = 3(2t − 1)/(t + 1)")
U["Q14_U02"] = dict(type="modelling (interpret a solution)", method="V = 0 gives the delay; limit as t → ∞.", profile={"answer": "minutes; m³"}, gen=q14c, orig="30 minutes; 6 m³")

# Q15 geometric series with trig terms
Q15P = ((8, 3, 2, 4), (16, 5, 6, 8), (20, 7, 6, 10))
def q15_vals(a, b, c, d):
    s = sp.symbols('s'); qd = sp.expand(c*c*s**2 + (2*b*c - a*d)*s + b*b); g = sp.gcd_terms(qd); co = sp.Poly(qd, s).all_coeffs(); gg = math.gcd(*[int(v) for v in co]); co = [int(v)//gg for v in co]
    roots = sp.solve(qd, s); assert sp.Rational(1, 2) in roots and all(r == sp.Rational(1, 2) or r > 1 for r in roots)
    th = 5*sp.pi/6; A1 = a*sp.cos(th); r = (b + c*sp.sin(th))/A1; Sinf = sp.radsimp(A1/(1 - r)); k = sp.nsimplify(sp.simplify(Sinf/(1 - sp.sqrt(3)))); assert k.is_rational
    return co, r, Sinf, k, A1
def q15_stem(a, b, c, d): return f"In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\nGiven that the first three terms of a geometric series are\n\n{a} cos θ     {b} + {c} sin θ     and     {d} tan θ\n\n"
def q15a():
    out = []
    for prm in Q15P:
        co, r, Sinf, k, A1 = q15_vals(*prm); a, b, c, d = prm; eq = f"{co[0]} sin² θ − {-co[1]} sin θ + {co[2]} = 0"; assert co != [4, -52, 25]
        out.append(sh("new terms", q15_stem(*prm) + f"(a) show that\n\n{eq}\n\n(3)", eq, ms(("M1", f"Uses the common ratio: ({b} + {c} sin θ)/({a} cos θ) = ({d} tan θ)/({b} + {c} sin θ)"), ("dM1", "Uses tan θ = sin θ/cos θ and multiplies out"), ("A1*", eq)), [f"({b} + {c} sin θ)² = {a*d} cos θ tan θ = {a*d} sin θ", "Expand and rearrange"], ["Using a common difference", "Not cancelling cos θ correctly"], cw="Show that"))
    return out
def q15bc():
    out = []
    for prm in Q15P:
        co, r, Sinf, k, A1 = q15_vals(*prm); a, b, c, d = prm; eq = f"{co[0]} sin² θ − {-co[1]} sin θ + {co[2]} = 0"; assert k != 9
        out.append(sh("new terms", q15_stem(*prm) + f"so that {eq}\n\nGiven that θ is an obtuse angle measured in radians,\n\n(b) solve the equation to find the exact value of θ\n\n(2)\n\n(c) show that the sum to infinity of the series can be expressed in the form\n\nk(1 − √3)\n\nwhere k is a constant to be found.\n\n(5)",
          f"(b) θ = 5π/6; (c) k = {k}", ms(("M1", "(b) Solves the quadratic for sin θ: ½ (other root > 1 rejected)"), ("A1", "(b) θ = 5π/6"), ("M1", f"(c) Finds a = {a} cos(5π/6) or r"), ("A1", f"(c) a = {S(A1)} and r = {S(sp.radsimp(r))}"), ("dM1", "(c) Uses S∞ = a/(1 − r)"), ("ddM1", "(c) Rationalises the denominator"), ("A1", f"(c) S∞ = {k}(1 − √3)")),
          ["sin θ = ½ (reject the root > 1)", "Obtuse: θ = 5π/6", f"a = {S(A1)}, r = {S(sp.radsimp(r))}", f"S∞ = {S(sp.radsimp(Sinf))} = {k}(1 − √3)"], ["Giving θ = π/6 (not obtuse)", "Not rationalising the denominator", "Using r > 1 root"], cw="Solve; Show that"))
    return out
U["Q15_U01"] = dict(type="sequences (geometric with trig terms)", method="Common ratio equal; tan = sin/cos; quadratic in sin θ.", profile={"answer": "integer quadratic"}, gen=q15a, orig="4 sin² θ − 52 sin θ + 25 = 0")
U["Q15_U02"] = dict(type="sequences (sum to infinity with surds)", method="Solve for θ; a, r; S∞; rationalise.", profile={"answer": "θ exact; k integer"}, gen=q15bc, orig="5π/6; k = 9")

# Q16 parametric: normal, Cartesian, line meeting the restricted curve twice
Q16P = ((3, -1, 3, 2, sp.Rational(-1)), (2, 3, 1, 4, sp.Rational(-1, 4)), (4, 2, 3, 1, sp.Rational(-1, 2)))
def q16_vals(p, q, r, s, m):
    tt = sp.symbols('tt'); X = p*sp.tan(tt) + q; Y = r*sp.sec(tt)**2 + s; t0 = sp.pi/4
    x0, y0 = X.subs(tt, t0), sp.simplify(Y.subs(tt, t0)); grad = sp.simplify((sp.diff(Y, tt)/sp.diff(X, tt)).subs(tt, t0)); mn = -1/grad; cN = y0 - mn*x0
    cart = r*(1 + ((x - q)/p)**2) + s; k = sp.symbols('k'); eqn = sp.expand(cart - (m*x + k)); disc = sp.discriminant(eqn, x); kt = sp.solve(disc, k)[0]
    xl, xr = q - p, q + p*sp.sqrt(3); kl = sp.simplify(cart.subs(x, xl) - m*xl); kr = sp.simplify(cart.subs(x, xr) - m*xr)
    vert = q - (m*p*p/(2*r)) if False else sp.solve(sp.diff(eqn, x), x)[0]
    assert xl < vert < xr; upper = min(kl, kr); return x0, y0, grad, mn, cN, cart, kt, kl, kr, upper, xl, xr
def q16_stem(p, q, r, s):
    return f"[Figure 6: the curve C, and the line l normal to C at P]\n\nFigure 6 shows a sketch of the curve C with parametric equations\n\nx = {p} tan t {sgn(q)}     y = {r if r != 1 else ''} sec² t {sgn(s)}     −π/4 ≤ t ≤ π/3\n\n"
def q16a():
    out = []
    for p, q, r, s, m in Q16P:
        x0, y0, grad, mn, cN, *_ = q16_vals(p, q, r, s, m); eq = f"y = {lin(mn)} {sgn(cN)}"; assert (mn, cN) != (sp.Rational(-1, 2), sp.Rational(17, 2))
        out.append(sh("new curve", q16_stem(p, q, r, s) + f"The line l is the normal to C at the point P where t = π/4\n\n(a) Using parametric differentiation, show that an equation for l is\n\n{eq}\n\n(5)".replace("y = −1x", "y = −x"), eq,
          ms(("M1", f"dy/dx = (dy/dt)/(dx/dt) = {2*r} sec² t tan t/({p} sec² t)"), ("A1", f"dy/dx = {S(sp.Rational(2*r, p))} tan t"), ("M1", f"At t = π/4: x = {x0}, y = {y0}, gradient {S(grad)}"), ("M1", f"Normal: y − {y0} = {S(mn)}(x − {x0})"), ("A1*", eq)),
          [f"dy/dx = {S(sp.Rational(2*r, p))} tan t", f"P = ({x0}, {y0}), gradient {S(grad)}", f"Normal gradient {S(mn)}", eq], ["Dividing the wrong way round", "Using the tangent gradient for the normal"], cw="Show that"))
    return out
def q16b():
    out = []
    for p, q, r, s, m in Q16P:
        *_, cart, kt, kl, kr, upper, xl, xr = q16_vals(p, q, r, s, m); ce = f"y = ({S(sp.Rational(r, p*p))})(x {sgn(-q)})² + {r + s}".replace("y = (1)(", "y = (")
        out.append(sh("new curve", q16_stem(p, q, r, s) + f"(b) Show that all points on C satisfy the equation\n\n{ce}\n\n(2)", ce, ms(("M1", "Uses sec² t = 1 + tan² t"), ("A1*", f"tan t = (x {sgn(-q)})/{p} substituted to give {ce}")), [f"tan t = (x {sgn(-q)})/{p}", f"y = {r if r != 1 else ''}(1 + tan² t) {sgn(s)}", ce], ["Using sec² t = 1 − tan² t"], cw="Show that"))
    return out
def q16c():
    out = []
    for p, q, r, s, m in Q16P:
        *_, cart, kt, kl, kr, upper, xl, xr = q16_vals(p, q, r, s, m); ce = f"y = ({S(sp.Rational(r, p*p))})(x {sgn(-q)})² + {r + s}".replace("y = (1)(", "y = ("); assert (kt, upper) != (sp.Rational(43, 8), sp.Rational(13, 2))
        ln = f"y = {lin(m)} + k"
        out.append(sh("new curve and line", q16_stem(p, q, r, s) + f"All points on C satisfy {ce}\n\nThe straight line with equation\n\n{ln}     where k is a constant\n\nintersects C at two distinct points.\n\n(c) Find the range of possible values for k.\n\n(5)",
          f"{S(kt)} < k ≤ {S(upper)}", ms(("M1", "Sets the curve equal to the line and uses b² − 4ac (> 0 or = 0)"), ("A1", f"k = {S(kt)}"), ("M1", f"Attempts the end point of C at t = −π/4: ({xl}, {S(cart.subs(x, xl))}) and substitutes into the line"), ("A1", f"k = {S(kl)}"), ("A1", f"{S(kt)} < k ≤ {S(upper)}")),
          [f"Tangency: k = {S(kt)}", f"End point t = −π/4: ({xl}, {S(cart.subs(x, xl))}), k = {S(kl)}", f"Other end t = π/3 gives k = {S(kr)}, which is not binding", f"{S(kt)} < k ≤ {S(upper)}"], ["Ignoring the restricted range of t", "Using < at the included end point"], cw="Find"))
    return out
U["Q16_U01"] = dict(type="parametric differentiation (normal)", method="dy/dx = (dy/dt)/(dx/dt); normal at t = π/4.", profile={"answer": "line equation"}, gen=q16a, orig="y = −½x + 17/2")
U["Q16_U02"] = dict(type="parametric to Cartesian", method="sec² = 1 + tan².", profile={"answer": "parabola"}, gen=q16b, orig="y = ½(x − 1)² + 5")
U["Q16_U03"] = dict(type="parametric curves (line meets restricted curve twice)", method="Discriminant for tangency; end point of the restricted curve.", profile={"answer": "interval with fractions"}, gen=q16c, orig="43/8 < k ≤ 13/2")
