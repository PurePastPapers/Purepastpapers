"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2025 Paper 2 (Pure 2). 3 shadows per unit."""
from common import *
import sympy as sp, re as _re
P = "EDX_9MA0_2025_JUNE_02"
U = {}; SKIP = {}
x = sp.symbols("x")
NC = "In this question you must show all stages of your working.\nSolutions relying on calculator technology are not acceptable.\n\n"
def pm(e): return _re.sub(r'√\((\d+)\)', r'√\1', str(e).replace('sqrt', '√').replace('pi', 'π').replace('**3', '³').replace('**2', '²').replace('*', '').replace(' - ', ' − ').replace('-', '−'))
def sig(v, n=3): return float(f"{v:.{n}g}")

# Q01 factorise cubic
def q01():
    out = []
    for e in (3*x**3 - 21*x**2 + 30*x, 2*x**3 + 6*x**2 - 56*x, 4*x**3 - 4*x**2 - 48*x):
        f = sp.factor(e); g = sp.Poly(e, x).all_coeffs()[0]; quad = sp.expand(e / (g * x))
        out.append(sh("new cubic", NC + f"Factorise completely\n\n{pm(e)}\n\n(Total for Question 1 is 3 marks)", pm(f),
          ms(("B1", f"Takes a factor of {g}x or x out correctly, eg {g}x({pm(quad)})"), ("M1", f"Attempts to factorise their quadratic, eg {pm(quad)} = {pm(sp.factor(quad))}"), ("A1", f"{pm(f)} o.e.", "Do not accept a partly factorised answer; solving = 0 with no prior working scores nothing")),
          [f"Take out {g}x", f"Factorise {pm(quad)}"], ["Taking out x but not the number (examiner report: not fully factorised)", "Sign errors in the quadratic factors", "Solving = 0 instead of factorising"]))
    return out
U["Q01_U01"] = dict(type="algebra (factorising cubics)", method="Common factor then factorise the quadratic.", profile={"answer": "product of three linear factors"}, gen=q01, orig="2x(x − 2)(x − 10)")

# Q02 integrate fractional powers
def q02():
    out = []
    for e in (x**3 + 10*x**sp.Rational(3, 2) - 5, x**5 - 9*x**sp.Rational(1, 2) + 2, 3*x**2 - 4*x**sp.Rational(-1, 2) + 7):
        I = sp.integrate(e, x)
        def s(v):
            ts = sorted(sp.Add.make_args(v), key=lambda t: -t.as_coeff_exponent(x)[1])
            def one(t):
                c, p_ = t.as_coeff_exponent(x); c = sp.Rational(c)
                pw = "" if p_ == 0 else ("x" if p_ == 1 else (f"x^{p_}" if p_.q == 1 else f"x^({p_})"))
                cs = ("" if abs(c) == 1 and p_ != 0 else (f"{abs(c)}" if c.q == 1 else f"({abs(c)})"))
                return ("−" if c < 0 else "+"), cs + pw
            parts = [one(t) for t in ts]
            out = ("−" if parts[0][0] == "−" else "") + parts[0][1]
            for sg, body in parts[1:]: out += f" {sg} {body}"
            return out.replace("(1/4)x^4", "x^4/4").replace("(1/6)x^6", "x^6/6")
        out.append(sh("new integrand", f"Find\n\n∫({s(e)}) dx\n\ngiving the answer in simplest form.\n\n(Total for Question 2 is 4 marks)", s(I) + " + c",
          ms(("M1", "Increases any power by one in any term (not for + c)"), ("A1", "Any one correct term, may be unsimplified"), ("A1", "Any two correct terms, indices processed"), ("A1", f"{s(I)} + c cao, all simplified with + c")),
          ["Add one to each power, divide by the new power", "Simplify coefficients", "+ c"], ["Dividing by the old power", "Leaving fractions within fractions", "Missing + c"]))
    return out
U["Q02_U01"] = dict(type="calculus (integrating powers)", method="Integrate term by term including fractional powers.", profile={"answer": "simplified expression + c"}, gen=q02, orig="x⁵/5 − 4x^(3/2) − 3x + c")

# Q03 exponential equation ratio
def q03():
    out = []
    for a, b in ((5, 2), (4, 11), (9, 2)):
        out.append(sh("new bases", f"Given that\n\n{a}^x = {b}^y\n\nfind the exact value of x/y\n\n(Total for Question 3 is 2 marks)", f"log {b} / log {a} (eg ln {b}/ln {a} or log_{a} {b})",
          ms(("M1", f"Takes logs (same base) of both sides and applies the power law, eg x log {a} = y log {b}"), ("A1", f"x/y = log {b}/log {a} o.e., eg ln {b}/ln {a} or log_{a} {b}", f"Not log({b}/{a}) or log {b} − log {a}; a decimal with no log work scores nothing")),
          [f"x log {a} = y log {b}", f"x/y = log {b}/log {a}"], ["Writing log b/log a as log(b/a) (examiner report)", "Different log bases on each side", "Giving only a decimal"]))
    return out
U["Q03_U01"] = dict(type="algebra (logarithms)", method="Take logs, power law, rearrange.", profile={"answer": "exact ratio of logs"}, gen=q03, orig="log 7 / log 3")

# Q04 cosine rule angle, shaded area triangle − sector
def q04():
    out = []
    for r, BD, AD in ((6, 10, 5.2), (9, 15, 7.5), (7, 12, 6.1)):
        c = (r*r + BD*BD - AD*AD) / (2*r*BD); th = math.acos(c); ths = float(f'{th:#.3g}'); tstr = f'{th:#.3g}'
        tri = 0.5 * r * BD * math.sin(th); sec = 0.5 * r * r * th; R = tri - sec; Rr = 0.5*r*BD*math.sin(ths) - 0.5*r*r*ths; assert r < BD and R > 0 and ths != 0.394
        out.append(sh("new lengths", f"[Figure 1: triangle ABD containing sector ABC of a circle centre B; C lies on BD; region R between CD, DA and arc AC shaded. Not to scale]\n\nThe shape ABCD consists of a triangle ABD containing a sector ABC of a circle with centre B.\n\nGiven that\n• AD = {AD} cm\n• BD = {BD} cm\n• BA = BC = {r} cm\n\n(a) show that angle ABC = {tstr} radians to 3 significant figures.\n\n(2)\n\nThe region R is bounded by the line CD, the line DA and the arc AC.\n\n(b) Find the area of R, giving the answer in cm² to 3 significant figures. You must make your method clear.\n\n(3)", f"(a) shown ({th:.4f}); (b) {sig(R):g} cm²",
          ms(("M1", f"(a) Uses the cosine rule, eg {AD}² = {r}² + {BD}² − 2({r})({BD})cos ABC"), ("A1*", f"(a) ABC = cos⁻¹(({r}² + {BD}² − {AD}²)/(2 × {r} × {BD})) = {tstr} with an intermediate line"),
             ("M1", f"(b) Sector ½({r})²({tstr}) (= {sec:.2f}) or triangle ½({r})({BD})sin {tstr} (= {tri:.2f})"), ("dM1", "(b) Triangle ABD − sector ABC"), ("A1", f"(b) awrt {sig(R):g}", f"Accept {min(R, Rr)-0.01:.2f} to {max(R, Rr)+0.01:.2f} (using the rounded angle gives {Rr:.3f})")),
          [f"cos ABC = {c:.4f}", f"Triangle ABD = {tri:.3f}", f"Sector = {sec:.3f}", f"R = {R:.3f}"], ["Calculator in degrees for the sector formula", "Using triangle ABC instead of ABD", "Verifying with the given angle (max M1A0)"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="trigonometry (cosine rule, sectors)", method="Cosine rule for the angle; triangle area − sector area.", profile={"givens": "1 d.p. and integer lengths", "answer": "radians to 3 s.f.; area to 3 s.f."}, gen=q04, orig="0.394; 7.35")

# Q05 parametric to Cartesian
Q05P = ((1, 3, 2, -4, 3, -1), (-3, 2, 3, 1, 4, -4), (2, 4, 4, -1, 3, -1))   # x = (t + a)/b ; y = k(t + c)^n ; P has x = xp
def q05_info(a, b, k, c, n, xp):
    t = sp.symbols("t"); tp = b*xp - a; yp = k*(tp + c)**n
    inner = sp.expand(b*x - a + c); cart = k*inner**n; grad = sp.diff(cart, x).subs(x, xp)
    xs = f"x = (t {'+' if a > 0 else '−'} {abs(a)})/{b}"; ys = f"y = {k}(t {'+' if c > 0 else '−'} {abs(c)}){'³' if n == 3 else '⁴'}"
    return tp, yp, inner, cart, grad, xs, ys
def q05_stem(a, b, k, c, n, xp):
    tp, yp, inner, cart, grad, xs, ys = q05_info(a, b, k, c, n, xp)
    return f"The curve C has parametric equations\n\n{xs}     {ys}     t ∈ ℝ\n\nThe point P with x coordinate {xp} lies on C.\n\n"
def q05a():
    out = []
    for prm in Q05P:
        tp, yp, inner, cart, grad, xs, ys = q05_info(*prm); assert yp != 405
        out.append(sh("new parametric equations", q05_stem(*prm) + "(a) Find the y coordinate of P.\n\n(2)", str(yp),
          ms(("M1", f"Substitutes x = {prm[5]} to find t (= {tp}) and substitutes into y"), ("A1", f"{yp} cao")), [f"t = {tp}", f"y = {yp}"], ["Substituting x into y directly", "Sign slip finding t"]))
    return out
def q05bc():
    out = []
    for prm in Q05P:
        tp, yp, inner, cart, grad, xs, ys = q05_info(*prm); a, b, k, c, n, xp = prm
        cs = f"y = {k}({pm(inner)}){'³' if n == 3 else '⁴'}"; assert grad != -1080
        out.append(sh("new parametric equations", q05_stem(*prm) + f"(b) Find a Cartesian equation for C, giving the answer in the form y = f(x)\n\n(2)\n\n(c) Hence, or otherwise, find the gradient of C at the point P.\n\n(3)", f"(b) {cs}; (c) {grad}",
          ms(("M1", f"(b) Makes t the subject, t = {b}x {'−' if a > 0 else '+'} {abs(a)}, and substitutes into y"), ("A1", f"(b) {cs} cao", "Do not accept f(x) = ..."),
             ("M1", f"(c) Reduces the power by one: Q({pm(inner)})^{n-1}, or parametric differentiation dividing the correct way round"), ("dM1", f"(c) Substitutes x = {xp}, eg {k*n*b}({pm(inner.subs(x, sp.Symbol('('+str(xp)+')')))}){'²' if n == 3 else '³'}"), ("A1", f"(c) {grad}")),
          [f"t = {b}x {'−' if a > 0 else '+'} {abs(a)}", cs, f"dy/dx = {k*n*b}({pm(inner)})^{n-1}", f"At x = {xp}: {grad}"], ["Dividing dx/dt by dy/dt", "Forgetting the chain-rule factor", "Wrong order of operations making t the subject"]))
    return out
U["Q05_U01"] = dict(type="algebra (parametric equations)", method="Find t from x, substitute into y.", profile={"answer": "integer"}, gen=q05a, orig="405")
U["Q05_U02"] = dict(type="calculus (parametric to Cartesian, chain rule)", method="Eliminate t; differentiate with the chain rule; substitute.", profile={"answer": "equation; integer gradient"}, gen=q05bc, orig="y = 5(2x + 3)⁴; −1080")

# Q06 small angle approximations
def q06():
    out = []
    for m, p1, p2 in ((3, 2, 3), (1, 4, 2), (4, F(1, 2), 4)):
        # 1 − cos²(mx) ≈ m²x² − m⁴x⁴/4 ; divide by sin(x/p1)tan(x/p2) ≈ x²/(p1 p2)
        a2, a4 = F(m*m), F(m**4, 4); d = F(p1) * F(p2); A, B = a2 * d, -a4 * d
        arg = lambda p: f"{'' if m == 1 else m}x" if p is None else (f"x/{fs(p)}" if F(p).denominator == 1 else f"{fs(1/F(p))}x")
        cm = f"{'' if m == 1 else m}x"; s1 = arg(p1); s2 = arg(p2)
        assert (A, B) != (24, -24)
        out.append(sh("new angles", f"In this question you must show detailed reasoning.\n\n(a) Given that x is small and in radians, use the small angle approximation for cos θ to show that\n\n1 − cos²({cm}) ≈ {fs(a2)}x² − {fs(a4)}x⁴\n\n(2)\n\n(b) Given that x is small and in radians, use the answer to part (a) and the small angle approximations for sin θ and tan θ to show that\n\n(1 − cos²({cm}))/(sin({s1}) tan({s2})) ≈ a + bx²\n\nwhere a and b are constants to be found.\n\n(2)\n\n(c) Hence, given that x is very small, deduce an approximate value for\n\n(1 − cos²({cm}))/(sin({s1}) tan({s2}))\n\ngiving a reason for your answer.\n\n(2)", f"(a) shown; (b) a = {fs(A)}, b = {fs(B)}; (c) {fs(A)} because the x² term becomes negligible",
          ms(("M1", f"(a) Attempts cos({cm}) ≈ 1 − ({cm})²/2 and squares"), ("A1*", f"(a) 1 − (1 − {fs(a2)}x² + {fs(a4)}x⁴) = {fs(a2)}x² − {fs(a4)}x⁴ with an intermediate line"),
             ("M1", f"(b) Uses the given answer with sin({s1}) ≈ {s1}, tan({s2}) ≈ {s2}"), ("A1", f"(b) {fs(A)} − {fs(-B)}x²"),
             ("B1ft", f"(c) {fs(A)}"), ("dB1ft", "(c) Reason referring to the x² term, eg as x → 0, bx² → 0", "Not just substituting 0 or 'it rounds to'")),
          [f"cos({cm}) ≈ 1 − {fs(F(m*m, 2))}x²", f"Square and subtract from 1", f"sin·tan ≈ x²/{fs(d) if False else fs(1/d) if False else fs(F(1)/d) if False else fs(1/F(d)) if False else fs(F(1, 1) / (1 / d))}" if False else f"sin({s1})tan({s2}) ≈ x² × {fs(1/d)}", f"Divide: {fs(A)} − {fs(-B)}x²", "Very small x: x² term negligible"],
          ["Using cos θ ≈ 1 − θ²/2 with θ instead of the multiple angle", "Squaring incorrectly", "Using Maclaurin expansions (no marks in (b))", "Giving 0 or substituting a value without a reason"], cw="Show that; Deduce"))
    return out
U["Q06_U01"] = dict(type="trigonometry (small angle approximations)", method="cos ≈ 1 − θ²/2, sin ≈ θ, tan ≈ θ; simplify; limit.", profile={"answer": "constants (may be fractions)"}, gen=q06, orig="a = 24, b = −24; 24")

# Q07 improper partial fractions
def q07():
    out = []
    for A, B, C, D, p, q in ((2, 3, -3, 4, 2, 1), (4, -1, 5, -2, 1, 4), (2, -5, -1, 6, 3, 2)):
        den = sp.expand((x + p)*(x - q)); num = sp.expand((A*x + B)*den + C*(x - q) + D*(x + p))
        assert (A, B, C, D) != (3, -2, 4, -5) and all(v != 0 for v in (A, B, C, D))
        chk = sp.simplify(num/((x + p)*(x - q)) - (A*x + B + C/(x + p) + D/(x - q))); assert chk == 0
        out.append(sh("new expression", f"({pm(num)})/((x + {p})(x − {q})) ≡ Ax + B + C/(x + {p}) + D/(x − {q})\n\nFind the values of the constants A, B, C and D.\n\n(Total for Question 7 is 4 marks)", f"A = {A}, B = {B}, C = {C}, D = {D}",
          ms(("B1", f"Any one of A = {A}, B = {B}, C = {C}, D = {D}"), ("M1", "Valid method to find B, C or D, eg division by " + pm(den) + ", substitution of x = " + f"{-p} or {q}, or comparing coefficients"),
             ("M1", "Complete valid method to find all four constants"), ("A1", f"A = {A}, B = {B}, C = {C}, D = {D}")),
          [f"Multiply through: {pm(num)} ≡ (Ax + B)(x + {p})(x − {q}) + C(x − {q}) + D(x + {p})", f"x = {q}: D = {D}", f"x = {-p}: C = {C}", f"Compare x³ and x²: A = {A}, B = {B}"],
          ["Sign slip in the x² coefficient when finding B", "Long division remainder errors", "Forgetting the Ax + B term when multiplying through"]))
    return out
U["Q07_U01"] = dict(type="algebra (improper partial fractions)", method="Multiply through; substitute roots; compare coefficients or divide.", profile={"answer": "integers"}, gen=q07, orig="A = 3, B = −2, C = 4, D = −5")

# Q08 quartic: show a, max y, set of k for 4 distinct roots of f(x) = k
def q08():
    out = []
    for m, r, d in ((-1, 2, F(5, 3)), (3, 2, F(7, 4)), (-3, 2, F(10, 3))):
        b3 = F(m, 3); c2 = 2*r*r; a = -m*r*r; xm = F(-m, 4)
        f = lambda t: F(t)**4 + b3*F(t)**3 - c2*F(t)**2 + a*F(t) + d
        fp = lambda t: 4*F(t)**3 + m*F(t)**2 - 2*c2*F(t) + a
        assert fp(xm) == 0 and fp(r) == 0 and fp(-r) == 0 and -r < xm < r
        ymax = f(xm); lo = max(f(r), f(-r)); assert lo < ymax and (a, ymax) != (-4, F(4735, 768))
        bs = (f"+ {fs(b3)}" if b3 > 0 else f"− {fs(-b3)}").replace("+ 1 ", "+ ").replace("− 1 ", "− ")
        b3t = "x³" if abs(b3) == 1 else f"{'(' + fs(abs(b3)) + ')' if b3.denominator > 1 else fs(abs(b3))}x³"
        fx = f"x⁴ {'+' if b3 > 0 else '−'} {b3t} − {c2}x² + ax + {fs(d)}"
        fac = f"(4x {'+' if m > 0 else '−'} {abs(m)})(x² − {r*r})"
        out.append(sh("new quartic", f"f(x) = {fx}\n\nwhere a is a constant.\n\nGiven that the curve with equation y = f(x) has a local maximum at x = {fs(xm)}\n\n(a) show that a = {a}\n\n(4)\n\n(b) Hence find the y coordinate of the local maximum.\n\n(1)\n\n(c) Using algebraic differentiation, find the set of values of k for which the equation f(x) = k has four distinct real solutions. Write your answer in set notation.\n\n(4)", f"(a) a = {a} shown; (b) {fs(ymax)}; (c) {{k : {fs(lo)} < k < {fs(ymax)}}}",
          ms(("M1", "(a) Differentiates with at least two powers reduced by one"), ("A1", f"(a) f′(x) = 4x³ {'+' if m > 0 else '−'} {abs(m) if abs(m) != 1 else ''}x² − {2*c2}x + a"), ("dM1", f"(a) Sets f′({fs(xm)}) = 0 and solves for a"), ("A1*", f"(a) a = {a} with no errors"),
             ("B1", f"(b) {fs(ymax)}", f"Accept awrt {float(ymax):.3f}"),
             ("M1", f"(c) Uses ({'4x ' + ('+ ' if m > 0 else '− ') + str(abs(m))}) as a factor of f′(x)"), ("A1", f"(c) f′(x) = {fac}"), ("M1", f"(c) Substitutes x = ±{r} into f to find the minima ({fs(f(-r))} and {fs(f(r))}) and chooses the inside region"),
             ("A1ft", f"(c) {{k : {fs(lo)} < k < {fs(ymax)}}}", "Must be set notation with strict inequalities")),
          [f"f′(x) = 4x³ {'+' if m > 0 else '−'} {abs(m)}x² − {2*c2}x + a", f"f′({fs(xm)}) = 0 gives a = {a}", f"f({fs(xm)}) = {fs(ymax)}", f"f′(x) = {fac}: minima at x = ±{r}", f"f({-r}) = {fs(f(-r))}, f({r}) = {fs(f(r))}", f"Four roots between the higher minimum and the maximum"],
          ["Integrating instead of differentiating", "Using the lower minimum", "Inclusive inequalities or no set notation"], cw="Show that; Find"))
    return out
U["Q08_U01"] = dict(type="calculus (stationary points, roots of f(x) = k)", method="Differentiate, substitute the stationary x, factorise f′, find minima, read off k between.", profile={"givens": "fraction coefficients", "answer": "fraction values, set notation"}, gen=q08, orig="a = −4; 4735/768; {k : −5 < k < 4735/768}")

# Q09 exponential model N = L − L e^(−kt)
Q09P = ((4000, 0.06, 4, 2500, 5200), (8000, 0.12, 2, 5000, 9600), (6000, 0.045, 5, 4000, 7500))
def q09_stem(L, k, ta, Nb, L2):
    return NC.replace("relying on", "relying entirely on") + f"A new type of electric bike is released for sale.\n\nThe total number of these bikes sold, N, in a particular region, t months after the bikes were released for sale, is modelled by the equation\n\nN = {L} − {L}e^(−{k}t)     t ≥ 0\n\nUse the equation of the model to answer parts (a), (b), (c) and (d).\n\n"
def q09_vals(L, k, ta, Nb, L2):
    Na = L - L*math.exp(-k*ta); T = math.log(L/(L - Nb))/k; rate = L*k*math.exp(-k*ta)
    return Na, T, rate
def q09a():
    out = []
    for prm in Q09P:
        L, k, ta, Nb, L2 = prm; Na, T, rate = q09_vals(*prm); assert round(Na) != 1007
        out.append(sh("new model", q09_stem(*prm) + f"(a) Find the total number of bikes sold in the first {ta} months.\n\n(2)", f"{round(Na)}",
          ms(("M1", f"Substitutes t = {ta}: {L} − {L}e^(−{k}×{ta}) = ..."), ("A1", f"{round(Na)}", "Must be a whole number")),
          [f"N = {L} − {L}e^(−{k*ta:g})", f"= {Na:.2f}", f"{round(Na)} bikes"], ["Not giving a whole number", "Summing N for t = 1 to " + str(ta)]))
    return out
def q09b():
    out = []
    for prm in Q09P:
        L, k, ta, Nb, L2 = prm; Na, T, rate = q09_vals(*prm); assert f"{T:.2f}" != "12.22"
        fr = F(L - Nb, L)
        out.append(sh("new model", q09_stem(*prm) + f"Given that N = {Nb} when t = T\n\n(b) find the value of T giving the answer to 2 decimal places.\n\n(3)", f"{T:.2f}",
          ms(("M1", f"Sets {L} − {L}e^(−{k}T) = {Nb} and proceeds to {L}e^(−{k}T) = {L - Nb}"), ("dM1", f"Correct log work: T = (1/−{k}) ln({L - Nb}/{L})"), ("A1", f"{T:.2f} cao with a correct log equation seen")),
          [f"{L}e^(−{k}T) = {L - Nb}", f"−{k}T = ln({fs(fr)})", f"T = {T:.4f}"], ["Rearranging to a negative inside the log", "Wrong order of operations with the logs"]))
    return out
def q09c():
    out = []
    for prm in Q09P:
        L, k, ta, Nb, L2 = prm; Na, T, rate = q09_vals(*prm); assert sig(rate) != 299
        out.append(sh("new model", q09_stem(*prm) + f"(c) Find the rate of increase in the total number of bikes sold when t = {ta}, giving the answer to 3 significant figures.\n\n(2)", f"{sig(rate):g} bikes per month",
          ms(("M1", f"Differentiates to the form λe^(−{k}t) and substitutes t = {ta}"), ("A1", f"awrt {sig(rate):g} (bikes per month)", f"Requires a correct derivative, eg {L*k:g}e^(−{k}t)")),
          [f"dN/dt = {L*k:g}e^(−{k}t)", f"At t = {ta}: {rate:.2f}"], ["Giving N instead of dN/dt", "Wrong time frame in units"]))
    return out
def q09d():
    out = []
    for prm in Q09P:
        L, k, ta, Nb, L2 = prm
        out.append(sh("new model", q09_stem(*prm) + f"After a marketing campaign, the total number of bikes sold is expected to rise and have an upper limit of {L2}\n\n(d) Using this information, suggest one refinement to the model.\n\n(1)", f"Change the constant {L} to {L2}, eg N = {L2} − {L2}e^(−{k}t)",
          ms(("B1", f"Acceptable refinement, eg change the first (or both) {L} to {L2}, add {L2 - L}, or multiply by {fs(F(L2, L))}", f"Not 'change {L}' without saying to {L2}; not changing only the second {L}")),
          [f"Upper limit of the model is {L}", f"Replace with {L2}"], ["Changing only the second constant", "Not saying what to change it to"]))
    return out
U["Q09_U01"] = dict(type="exponentials (model evaluation)", method="Substitute into the model.", profile={"answer": "integer"}, gen=q09a, orig="1007")
U["Q09_U02"] = dict(type="exponentials (solving with logs)", method="Isolate the exponential; take ln.", profile={"answer": "2 d.p."}, gen=q09b, orig="12.22")
U["Q09_U03"] = dict(type="exponentials (rate of change)", method="Differentiate the exponential; substitute.", profile={"answer": "3 s.f."}, gen=q09c, orig="299")
U["Q09_U04"] = dict(type="modelling (refinement)", method="Link the upper limit to the constant.", profile={"answer": "statement"}, gen=q09d, orig="change 5000 to 6500")

# Q10 differential equation: inflow − outflow, separate, capacity question (two-way answer flipped)
Q10P = (("0.35", "0.2", 20, "0.25", 2), ("0.8", "0.25", 20, "0.5", 3), ("0.24", "0.15", 100, "0.4", F(3, 2)))
def q10_info(a, b, m, v0, cap):
    a, b, v0 = F(a), F(b), F(v0); p, q = a*m, b*m; assert p.denominator == 1 and q.denominator == 1
    P = p/q; A = p - q*v0; Q = A/q; k = q/m; full = cap < P
    return p, q, P, Q, k, full
def q10_stem(a, b, m, v0, cap):
    return f"Water flows at a constant rate into a large tank.\n\nThere is a tap at the bottom of the tank.\n\nAt time t hours after the tap was opened\n• the volume of water in the tank is V m³\n• water is flowing into the tank at a constant rate of {a} m³ per hour\n• water is leaving the tank through the tap at a rate of {b}V m³ per hour\n\n"
def q10a():
    out = []
    for prm in Q10P:
        a, b, m, v0, cap = prm; p, q, P, Q, k, full = q10_info(*prm)
        out.append(sh("new rates", q10_stem(*prm) + f"(a) Show that\n\n{m} dV/dt = {p} − {q}V\n\n(2)", f"{m} dV/dt = {p} − {q}V (shown)",
          ms(("M1", f"dV/dt = {a} or dV/dt = ±{b}V seen"), ("A1*", f"{m} dV/dt = {p} − {q}V with no errors, following dV/dt = {a} − {b}V", "Change in volume = inflow − outflow without dV/dt scores M1A0")),
          [f"dV/dt = {a} − {b}V", f"Multiply by {m}"], ["Writing 'change in volume' instead of dV/dt", "Adding the outflow"], cw="Show that"))
    return out
def q10bc():
    out = []
    for prm in Q10P:
        a, b, m, v0, cap = prm; p, q, P, Q, k, full = q10_info(*prm)
        assert (P, Q, k) != (F(3, 2), F(5, 4), F(3, 10))
        kt = (f"{k.numerator}t" if k.numerator != 1 else "t") + (f"/{k.denominator}" if k.denominator != 1 else "")
        if full:
            tf = math.log(Q/(P - F(cap)))/float(k)
            ctext = f"Yes. The limiting volume is {fs(P)} m³ > {fs(cap)} m³, so the tank becomes full (after about {tf:.1f} hours)"
            cms = ("A1ft", f"Concludes yes, eg the volume tends to {fs(P)} which is more than {fs(cap)}, or V = {fs(cap)} gives t = {tf:.2f}")
        else:
            ctext = f"No. As t → ∞, V → {fs(P)} m³ which is less than {fs(cap)} m³, so the tank never becomes full"
            cms = ("A1ft", f"Concludes no, eg the upper limit of V is {fs(P)} < {fs(cap)}, or V = {fs(cap)} gives ln of a negative")
        out.append(sh("new rates; " + ("tank does fill (flipped)" if full else "tank does not fill"), q10_stem(*prm) + f"It is given that\n\n{m} dV/dt = {p} − {q}V\n\nGiven that when the tap was opened, there was {v0} m³ of water in the tank,\n\n(b) solve the differential equation to show that\n\nV = P − Qe^(−kt)\n\nwhere P, Q and k are positive constants to be found.\n\n(5)\n\nGiven that\n• the capacity of the tank is {fs(cap)} m³\n• the tap remains open\n• the water continues to flow into the tank at the same rate\n\n(c) determine whether the tank will ever become full, giving a reason for your answer.\n\n(2)", f"(b) V = {fs(P)} − ({fs(Q)})e^(−{kt}); (c) {ctext}",
          ms(("B1", f"(b) Separates the variables correctly, eg ∫ 1/({p} − {q}V) dV = ∫ 1/{m} dt"), ("M1", f"(b) Integrates to ... ln|{p} − {q}V|"), ("A1", f"(b) −(1/{q}) ln|{p} − {q}V| = t/{m} (+c)"),
             ("dM1", f"(b) Uses t = 0, V = {v0} to find the constant"), ("A1", f"(b) V = {fs(P)} − ({fs(Q)})e^(−{kt}) with no errors", "Verification only scores max B0M1A1dM1A0"),
             ("M1", f"(c) Valid method, eg V → {fs(P)} as t → ∞, or sets V = {fs(cap)}"), cms),
          [f"∫ {m}/({p} − {q}V) dV = ∫ 1 dt", f"−({m}/{q})ln|{p} − {q}V| = t + c", f"t = 0, V = {v0}: {p} − {q}V = {fs(p - q*F(v0))}e^(−{kt})", f"V = {fs(P)} − ({fs(Q)})e^(−{kt})", ctext],
          ["Integrating 1/(p − qV) to +ln (sign of the coefficient)", "Not finding the constant from the initial condition", "Saying yes/no without comparing with the limit"]))
    return out
U["Q10_U01"] = dict(type="differential equations (forming)", method="Rate in − rate out; scale.", profile={"givens": "decimals", "answer": "given equation"}, gen=q10a, orig="20 dV/dt = 9 − 6V shown")
U["Q10_U02"] = dict(type="differential equations (separating variables, limiting value)", method="Separate, integrate to ln, use the initial condition, compare the limit with capacity.", profile={"answer": "fraction constants; yes/no conclusion"}, gen=q10bc, orig="V = 3/2 − 5/4 e^(−3t/10); no")

# Q11 linear demand model -> quadratic profit; range, max, evaluate (two-way verdict flipped once)
Q11P = (("phone case", 25, 2000, 45, 1200, 15, 6000, 40, 28400), ("board game", 20, 2400, 30, 1600, 12, 10000, 28, 11500), ("lamp", 40, 1500, 60, 500, 24, 10000, 50, 15700))
def q11_info(item, x1, y1, x2, y2, u, Fc, xs, actual):
    m = F(y2 - y1, x2 - x1); c = y1 - m*x1
    a2, a1, a0 = m/1000, (c - m*u)/1000, (-c*u - Fc)/F(1000)   # P = a2 x² + a1 x + a0 with a2 < 0
    disc = a1*a1 - 4*a2*a0; r1 = (-a1 + math.sqrt(disc))/(2*a2); r2 = (-a1 - math.sqrt(disc))/(2*a2)
    lo, hi = sorted((r1, r2)); xmax = -a1/(2*a2); Ps = a2*xs*xs + a1*xs + a0
    return m, c, a2, a1, a0, lo, hi, xmax, Ps
def dd(v): return f"{float(v):g}".replace("-", "−")
def q11_P(a2, a1, a0): return f"P = {dd(a2)}x² + {dd(a1)}x − {dd(-a0)}"
def q11_stem(item, x1, y1, x2, y2, u, Fc, xs, actual):
    return f"A company is trying to determine the most profitable selling price for a new {item}.\n\nGiven that\n• if the selling price of each {item} is £{x1}, the company expects to sell {y1} in one year\n• if the selling price of each {item} is £{x2}, the company expects to sell {y2} in one year\n\nUsing a linear model, with y being the expected number sold in one year and x pounds being the selling price,\n\n"
def q11ab():
    out = []
    for prm in Q11P:
        item, x1, y1, x2, y2, u, Fc, xs, actual = prm; m, c, a2, a1, a0, lo, hi, xmax, Ps = q11_info(*prm)
        assert m < 0 and (m, c) != (-60, 3300)
        out.append(sh("new prices and costs", q11_stem(*prm) + f"(a) find an equation for y in terms of x.\n\n(3)\n\nGiven that\n• the cost of making each {item} is £{u}\n• the company has additional costs of £{Fc:,} per year\n\n(b) show that, according to the model, the yearly profit, P, in thousands of pounds, is given by\n\n{q11_P(a2, a1, a0)}\n\n(3)", f"(a) y = {fs(c)} − {fs(-m)}x; (b) shown",
          ms(("M1", f"(a) Gradient ({y2} − {y1})/({x2} − {x1}) = {fs(m)} either way round"), ("dM1", f"(a) Uses a point correctly, eg y − {y1} = {fs(m)}(x − {x1})"), ("A1", f"(a) y = {fs(c)} − {fs(-m)}x cao"),
             ("M1", f"(b) Attempts x({fs(c)} − {fs(-m)}x) or {u}({fs(c)} − {fs(-m)}x)"), ("dM1", f"(b) P = [x({fs(c)} − {fs(-m)}x) − {u}({fs(c)} − {fs(-m)}x) − {Fc}]/1000"), ("A1*", f"(b) Expands and simplifies to {q11_P(a2, a1, a0)}", "Verification with one x value scores nothing")),
          [f"Gradient = {fs(m)}", f"y = {fs(c)} − {fs(-m)}x", f"Revenue − costs = (x − {u})({fs(c)} − {fs(-m)}x) − {Fc}", "Divide by 1000"], ["Using the points the wrong way round in the line equation", "Forgetting to divide by 1000", "Omitting the additional costs"], cw="Find; Show that"))
    return out
def q11ce():
    out = []
    for prm in Q11P:
        item, x1, y1, x2, y2, u, Fc, xs, actual = prm; m, c, a2, a1, a0, lo, hi, xmax, Ps = q11_info(*prm)
        pred = float(Ps)*1000; ok = abs(pred - actual)/pred < 0.05
        lo_s, hi_s = f"{math.ceil(lo*100)/100:.2f}", f"{math.floor(hi*100)/100:.2f}"
        verdict = (f"Model predicts £{pred:,.0f}, close to £{actual:,} so the model is suitable" if ok else f"Model predicts £{pred:,.0f}, a long way from £{actual:,} (about {abs(pred-actual)/pred*100:.0f}% too high) so the model is not suitable")
        out.append(sh("new model; " + ("model suitable" if ok else "model NOT suitable (flipped)"), f"A company models the yearly profit, P, in thousands of pounds, from selling a {item} at x pounds each by\n\n{q11_P(a2, a1, a0)}\n\nUse this model to answer parts (c), (d) and (e).\n\nGiven that the company wishes to make a profit on sales of the {item},\n\n(c) find the range of possible selling prices of the {item}.\n\n(2)\n\n(d) Hence, or otherwise, deduce the selling price of the {item} that maximises the profit.\n\n(1)\n\nIn one particular year, the company sold the {item} for £{xs} and made £{actual:,} profit.\n\n(e) Use this information to evaluate the suitability of the model.\n\n(2)", f"(c) {lo_s} < x < {hi_s}; (d) £{float(xmax):.2f}; (e) {verdict}",
          ms(("M1", "(c) Attempts to find either end point, eg the quadratic formula on P = 0", f"Accept awrt {lo:.1f} or {hi:.1f}"), ("A1", f"(c) {lo_s} < x < {hi_s}", "2 d.p. required; must be in terms of x, not P"),
             ("B1ft", f"(d) £{float(xmax):.2f}", "Units and 2 d.p. required"), ("M1", f"(e) Substitutes x = {xs} into P (= {float(Ps):g})"), ("A1", f"(e) £{pred:,.0f} compared with £{actual:,} and a correct conclusion: {'suitable' if ok else 'not suitable'}")),
          [f"Solve {q11_P(a2, a1, a0)[4:]} = 0: x = {lo:.3f} or {hi:.3f}", f"Max at x = −b/2a = {float(xmax):g}", f"P({xs}) = {float(Ps):g} thousand", verdict],
          ["Giving the range for P instead of x", "Missing 2 d.p. or £ in (d)", "No comparison or no conclusion in (e)"], cw="Find; Deduce; Evaluate"))
    return out
U["Q11_U01"] = dict(type="modelling (linear model, forming a quadratic)", method="Straight line through two points; profit = (price − cost) × quantity − fixed costs.", profile={"givens": "integers", "answer": "linear equation; given quadratic with decimal coefficients"}, gen=q11ab, orig="y = 3300 − 60x")
U["Q11_U02"] = dict(type="modelling (quadratic profit model)", method="Roots for the profit range; vertex for the max; substitute and compare.", profile={"answer": "2 d.p. range; £ to 2 d.p.; evaluation"}, gen=q11ce, orig="13.18 < x < 51.82; £32.50; suitable")

# Q12 modulus graph: f(±1), range of gf, k for no solutions of f(x) = kx
Q12P = ((3, 2, 4, 3, 10), (5, 4, 6, 2, 20), (2, 5, 3, 4, 1))   # keep g increasing so the range sign matches the original (≥); f = p|x − q| − r ; g = s x + t
def q12_stem(p, q, r, s, t):
    return f"[Figure 3: sketch of y = f(x), a V shape with vertex below the x-axis at x = {q} (> 0), crossing the positive y-axis and the positive x-axis twice]\n\nFigure 3 shows a sketch of the graph with equation y = f(x) where\n\nf(x) = {p}|x − {q}| − {r}     x ∈ ℝ\n\n"
def q12_fig(p, q, r):
    return [{"type": "graph", "equation": f"y = {p}|x − {q}| − {r}", "vertex": [q, -r], "y_intercept": p*q - r, "x_intercepts": [str(F(q) - F(r, p)), str(F(q) + F(r, p))], "note": "not to scale"}]
def q12a():
    out = []
    for p, q, r, s, t in Q12P:
        v1, v2 = p*abs(1 - q) - r, p*abs(-1 - q) - r; assert {v1, v2} != {3, 11}
        out.append(sh("new modulus function", q12_stem(p, q, r, s, t) + "Given that a is a constant and |a| = 1\n\n(a) find the possible values of f(a)\n\n(2)", f"{v1} and {v2}".replace("-", "−"),
          ms(("M1", f"Attempts {p}|1 − {q}| − {r} or {p}|−1 − {q}| − {r}"), ("A1", f"Both {v1} and {v2} and no other values".replace("-", "−"), "Not (" + f"{v1}, {v2}" + ") as a coordinate")),
          [f"a = 1 or a = −1", f"f(1) = {v1}".replace("-", "−"), f"f(−1) = {v2}"], ["Only using a = 1", "Writing the answer as a coordinate"], figures=q12_fig(p, q, r)))
    return out
def q12b():
    out = []
    for p, q, r, s, t in Q12P:
        e = s*(-r) + t; rng = f"gf(x) {'≥' if s > 0 else '≤'} {e}".replace("-", "−"); assert e != 7
        gs = f"g(x) = {s}x + {t}".replace("-", "−")
        out.append(sh("new g" + ("; negative gradient flips the inequality" if s < 0 else ""), q12_stem(p, q, r, s, t) + f"The function g is defined by\n\n{gs}     x ∈ ℝ\n\n(b) Find the range of gf(x)\n\n(2)", rng,
          ms(("M1", f"Attempts {s}(−{r}) + {t}".replace("-", "−").replace("−−", "−"), "Or uses the minimum of f in gf"), ("A1", rng, "Must use gf(x) or y; not x, f(x) or fg(x)")),
          [f"Range of f: f(x) ≥ −{r}", f"g at −{r}: {e}".replace("-", "−"), rng], ["Strict inequality", "Using x or f(x) in the answer", "Not reversing the inequality when g has a negative gradient" if s < 0 else "Finding fg instead of gf"], figures=q12_fig(p, q, r)))
    return out
def q12c():
    out = []
    for p, q, r, s, t in Q12P:
        up = -F(r, q); assert -p < up and (-p, up) != (-4, F(-5, 3))
        ans = f"−{p} ≤ k < {fs(up)}".replace("-", "−")
        out.append(sh("new modulus function", q12_stem(p, q, r, s, t) + "The function h is defined by\n\nh(x) = kx     x ∈ ℝ\n\nwhere k is a constant.\n\nGiven that the equation f(x) = h(x) has no solutions,\n\n(c) find the range of values of k.\n\n(4)", ans,
          ms(("B1", f"Deduces k ... −{p} (gradient of the left branch)"), ("M1", f"Uses the vertex ({q}, −{r}) to find the upper limit, k ... −{r}/{q}"), ("A1ft", f"k < {fs(up)}".replace("-", "−")), ("A1", ans, "Not k < " + fs(up).replace("-", "−") + ", k ≥ −" + str(p) + " written as an 'or'")),
          [f"Line through O parallel to the left branch: k = −{p} (no intersection)", f"Line through O and vertex ({q}, −{r}): k = {fs(up)}".replace("-", "−"), ans],
          ["Discriminant of a linear equation", "Strict inequality at −" + str(p), "Using the y-intercept instead of the vertex"], figures=q12_fig(p, q, r)))
    return out
U["Q12_U01"] = dict(type="functions (modulus evaluation)", method="Substitute both values of a.", profile={"answer": "two integers"}, gen=q12a, orig="3 and 11")
U["Q12_U02"] = dict(type="functions (range of a composite)", method="Range of f; apply g to the minimum.", profile={"answer": "inequality"}, gen=q12b, orig="gf(x) ≥ 7")
U["Q12_U03"] = dict(type="functions (modulus graph and a line through O)", method="Parallel to the branch; through the vertex.", profile={"answer": "fraction inequality"}, gen=q12c, orig="−4 ≤ k < −5/3")

# Q13 counting solutions of trig equations
def q13():
    out = []
    for fn, n, M in (("sin", 4, 3), ("cos", 5, 4), ("sin", 7, 3)):
        S = 2*n; tot = 2*n*M; per = 2*n
        # brute-force check of the count with k = ±0.37
        import numpy as _np
        f = _np.sin if fn == "sin" else _np.cos
        xs = _np.linspace(0, M*math.pi, 400001)[:-1]; g = f(n*xs)**2 - 0.37**2; cnt = int((_np.sign(g[1:]) != _np.sign(g[:-1])).sum())
        assert cnt == tot and tot != 30, (cnt, tot)
        Ms = f"{M}π"
        out.append(sh(f"new count ({fn})", f"Given that for all values of k, where 0 < |k| < 1, the equation\n\n{fn}(nx) = k     n ∈ ℕ\n\nhas exactly {S} solutions in the interval 0 ≤ x < 2π\n\n(i) deduce the value of n\n\n(1)\n\n(ii) deduce the number of solutions of the equation\n\n{fn}²(nx) = k²\n\nin the interval 0 ≤ x < {Ms}, justifying your answer.\n\n(Total for Question 13 is 3 marks)", f"(i) n = {n}; (ii) {tot}",
          ms(("B1", f"(i) n = {n} cao"), ("B1", f"(ii) {tot} solutions, or eg each interval of length π has {per} solutions"), ("dB1", f"(ii) {tot} with justification, eg each interval of length π has {per} solutions ({fn}(nx) = k and {fn}(nx) = −k) and there are {M} such intervals, so {M} × {per} = {tot}", "Just stating a product with no reasoning is not enough")),
          [f"{fn}(x) = k has 2 solutions per 2π, so {fn}(nx) = k has 2n = {S}", f"{fn}²(nx) = k² means {fn}(nx) = ±k", f"{per} solutions per interval of length π", f"{M} × {per} = {tot}"],
          ["Forgetting the −k branch", "Counting only {fn}(nx) = k in the new interval".format(fn=fn), "Scaling the interval wrongly"], cw="Deduce"))
    return out
U["Q13_U01"] = dict(type="trigonometry (number of solutions)", method="2n solutions per 2π; squaring adds the −k branch; scale to the interval.", profile={"answer": "integers"}, gen=q13, orig="n = 3; 30")

# Q14 vectors in a trapezium: find k by parallel vectors, ratio BX : XD
def vs(c1, c2):
    def t(c, s, first):
        c = F(c)
        if c == 0: return ""
        sign = ("" if c > 0 else "−") if first else (" + " if c > 0 else " − ")
        mag = "" if abs(c) == 1 else fs(abs(c))
        return f"{sign}{mag}{s}"
    a = t(c1, "a", True); b = t(c2, "b", a == "")
    return (a + b) or "0"
def q14():
    out = []
    for p, q, u, v, tt, m in ((5, 2, 12, -8, F(3, 4), 3), (1, 4, 12, 6, F(1, 2), 2), (4, 1, 6, -6, F(5, 6), 2)):
        r = p - tt*u; k = q - tt*v; assert r.denominator == 1 and k.denominator == 1 and r != 0 and k != 5
        A = (-F(p), -F(q)); D = (A[0] + tt*u, A[1] + tt*v); N = (F(u, 1 + m), F(v, 1 + m))
        lam, mu = sp.symbols("lam mu")
        sol = sp.solve([lam*D[0] - (A[0] + mu*(N[0] - A[0])), lam*D[1] - (A[1] + mu*(N[1] - A[1]))], [lam, mu]); L = F(str(sol[lam])); Mu = F(str(sol[mu]))
        ratio = L/(1 - L); rr = f"{ratio.numerator} : {ratio.denominator}"; assert rr != "1 : 2" and 0 < L < 1
        BN = (N[0], N[1]); AN = (N[0] - A[0], N[1] - A[1]); BD = D
        out.append(sh("new vectors", f"[Figure 4: trapezium ABCD with AD parallel to BC, AD shorter than BC; diagonal BD drawn. Not to scale]\n\nIn this question you must show detailed reasoning.\n\nFigure 4 shows a trapezium ABCD where AD is parallel to BC\n\nGiven that\n• AB→ = {vs(p, q)}\n• BC→ = {vs(u, v)}\n• DB→ = {vs(r, 0)} + kb where k is an integer\n\n(a) show that k = {k}\n\n(3)\n\nGiven also that\n• the point N lies on BC such that BN : NC = 1 : {m}\n• AN intersects BD at X\n\n(b) find BX : XD\n\n(5)", f"(a) k = {k} shown; (b) BX : XD = {rr}",
          ms(("M1", f"(a) AD→ = AB→ − DB→ = {vs(p - r, 0)} + ({q} − k)b".replace("+ (", "+ (")), ("dM1", f"(a) Uses AD parallel to BC with a scale factor, eg {fs(p - r)}/{u} = ({q} − k)/{v}"), ("A1*", f"(a) k = {k} via a correct method with the scale factor {fs(tt)} seen or implied"),
             ("B1", f"(b) BN→ = {vs(*BN)} (= 1/{1 + m} BC→)"), ("M1", f"(b) BX→ = λBD→ = λ({vs(*BD)})"), ("dM1", f"(b) Second route, eg BX→ = BA→ + μAN→ = {vs(-p, -q)} + μ({vs(*AN)})"), ("ddM1", "(b) Compares coefficients of a and b and solves for λ or μ", f"λ = {fs(L)}, μ = {fs(Mu)}"), ("A1", f"(b) {rr}", "Must be the right way round; detailed reasoning required")),
          [f"AD→ = {vs(p - r, q - k)} = {fs(tt)} BC→", f"k = {k}", f"BN→ = {vs(*BN)}", f"BD→ = {vs(*BD)}, AN→ = {vs(*AN)}", f"λ = {fs(L)}", f"BX : XD = {rr}"],
          ["Sign error in AD = AB − DB", "Ratio the wrong way round", "Using the same parameter for both routes", "Reading BN : NC = 1 : " + str(m) + " as BN = BC/" + str(m)], figures=[{"type": "diagram", "shape": "trapezium ABCD", "parallel": ["AD", "BC"], "lines": ["BD", "AN"], "not_to_scale": True}], cw="Show that; Find"))
    return out
U["Q14_U01"] = dict(type="vectors (parallel vectors, intersection ratio)", method="AD = AB − DB parallel to BC gives k; two routes to X, compare coefficients.", profile={"givens": "integer vectors", "answer": "integer k; ratio"}, gen=q14, orig="k = 5; 1 : 2")

# Q15 quotient rule minima; tan substitution to cos 2θ; area
Q15P = ((2, 1, "P"), (3, 6, "Q"), (1, 5, "P"))   # f = k(c² − x²)/(c² + x²)²
def q15_info(c, k, pt):
    f = k*(c**2 - x**2)/(c**2 + x**2)**2; fp = sp.factor(sp.diff(f, x)); xs = (-1 if pt == "P" else 1)*c*sp.sqrt(3)
    assert sp.simplify(fp.subs(x, xs)) == 0 and sp.diff(f, x, 2).subs(x, xs) > 0
    ys = sp.nsimplify(f.subs(x, xs)); lam = F(k, c); area = sp.integrate(f, (x, -c, c)); assert area == lam
    return f, fp, xs, ys, lam
def q15_fs(c, k):
    num = f"{c*c} − x²"; return (f"{k}({num})" if k != 1 else f"({num})") + f"/({c*c} + x²)²"
def q15_stem(c, k, pt):
    return NC.replace("relying on", "relying on") + f"[Figure 5: sketch of y = f(x): a single peak on the y-axis, crossing the x-axis at −{c} and {c}; minimum points P (x < 0) and Q (x > 0); the curve tends to the x-axis from below as |x| increases; region R between the curve and the x-axis from −{c} to {c} shaded]\n\nFigure 5 shows a sketch of part of the curve with equation y = f(x), where\n\nf(x) = {q15_fs(c, k)}\n\nThe curve\n• intersects the x-axis at −{c} and {c}\n• has minimum turning points at P and Q\nas shown in Figure 5.\n\n"
def q15_fig(c, k):
    return [{"type": "graph", "equation": f"y = {q15_fs(c, k)}", "x_intercepts": [-c, c], "minima": ["P (x < 0)", "Q (x > 0)"], "shaded": "R between curve and x-axis for −%d ≤ x ≤ %d" % (c, c)}]
def q15a():
    out = []
    for c, k, pt in Q15P:
        f, fp, xs, ys, lam = q15_info(c, k, pt); assert (xs, ys) != (-sp.sqrt(3), sp.Rational(-1, 8))
        co = f"({pm(xs)}, {pm(ys)})"
        out.append(sh("new curve" + ("; asks for Q (x > 0)" if pt == "Q" else ""), q15_stem(c, k, pt) + f"(a) Use calculus to find the exact coordinates of {pt}.\n\n(5)", co,
          ms(("M1", "Attempts the quotient (or product) rule to reach the form [±λx(c² + x²)² ± μ(c² − x²)(c² + x²)x]/(c² + x²)⁴".replace("c²", str(c*c))), ("A1", f"Correct derivative, eg f′(x) = {pm(sp.simplify(fp))} o.e."),
             ("dM1", f"Sets f′(x) = 0 and cancels a factor of ({c*c} + x²) to reach a quadratic in x² (or x(Ax² + B) = 0)"), ("ddM1", f"Solves non-calculator, eg x² = {3*c*c}, x = {pm(xs)}, and substitutes to find y"), ("A1", f"{co}", "Exact; one point only, clearly selected")),
          [f"f′(x) = {pm(sp.factor(fp))}", f"f′(x) = 0 ⇒ x² = {3*c*c}", f"x = {pm(xs)} for {pt}", f"y = {pm(ys)}"], ["Quotient rule the wrong way round", "Expanding (c² + x²)² before cancelling", "Giving both points or the wrong one", "Decimal coordinates"]))
    return out
def q15bc():
    out = []
    for c, k, pt in Q15P:
        f, fp, xs, ys, lam = q15_info(c, k, pt); assert lam != 1
        sub = f"x = {c if c != 1 else ''}tan θ"
        out.append(sh("new curve", q15_stem(c, k, pt) + f"(b) Using the substitution {sub} show that\n\n∫ from −{c} to {c} of f(x) dx = λ∫ from α to β of cos 2θ dθ\n\nwhere λ, α and β are constants to be found.\n\n(5)\n\nThe finite region R, shown shaded in Figure 5, is bounded by the x-axis and the curve.\n\n(c) Use algebraic integration to find the area of R.\n\n(3)", f"(b) λ = {fs(lam)}, α = −π/4, β = π/4; (c) {fs(lam)}",
          ms(("B1", "(b) α = −π/4, β = π/4"), ("B1", f"(b) dx/dθ = {c if c != 1 else ''}sec²θ"), ("M1", f"(b) Full substitution replacing x and dx: ∫ {k}({c*c} − {c*c}tan²θ)/({c*c} + {c*c}tan²θ)² × {c}sec²θ dθ"),
             ("dM1", "(b) Uses 1 + tan²θ = sec²θ and cos²θ − sin²θ = cos 2θ to reach the form λ∫cos 2θ dθ"), ("A1*", f"(b) λ = {fs(lam)}: {fs(lam)}∫ cos 2θ dθ with correct limits and no errors"),
             ("M1", "(c) ∫cos 2θ dθ = ½ sin 2θ"), ("dM1", "(c) Substitutes the limits π/4 and −π/4 and subtracts"), ("A1", f"(c) {fs(lam)}")),
          [f"x = ±{c} ⇒ θ = ±π/4", f"dx = {c}sec²θ dθ", f"Integrand → ({fs(lam)})(1 − tan²θ)cos²θ = ({fs(lam)})cos 2θ", f"[½ sin 2θ] from −π/4 to π/4 = 1", f"Area = {fs(lam)}"],
          ["Not replacing dx", "Limits left in x or in degrees", "Integrating cos 2θ to 2 sin 2θ", "Forgetting the scale factor λ"], cw="Show that; Find"))
    return out
U["Q15_U01"] = dict(type="calculus (quotient rule, stationary points)", method="Quotient rule, cancel the common factor, solve the quadratic in x², substitute.", profile={"answer": "exact surd/fraction coordinates"}, gen=q15a, orig="(−√3, −1/8)")
U["Q15_U02"] = dict(type="integration (trig substitution, area)", method="x = c tan θ; sec² identity; double angle; integrate.", profile={"answer": "exact constants; rational area"}, gen=q15bc, orig="α = −π/4, β = π/4; area 1")

# Examiner-report traps (9MA0 02 June 2025 report)
ER = {
 "Q01_U01": ["Not taking out the full common factor first, or dividing it out and losing it (examiner report)", "Solving = 0 and giving roots instead of factorising (examiner report)", "Calculator roots leading to x(x − p)(x − q) without the number factor (examiner report)"],
 "Q02_U01": ["Omitting + c (examiner report)", "Arithmetic slips dividing by a fractional power (examiner report)", "Differentiating instead of integrating (examiner report)"],
 "Q03_U01": ["Dividing the wrong way and getting the reciprocal (examiner report)", "Invalid log work such as ln a / ln b written as ln(a − b) (examiner report)", "Not giving an exact value (examiner report)"],
 "Q04_U01": ["Not substituting values into the cosine rule or missing the intermediate line in a show that (examiner report)", "Using the given angle in degrees for the sector (examiner report)", "Assuming triangle ABD is right-angled (examiner report)"],
 "Q05_U01": ["Arithmetic slips evaluating the power with a negative base (examiner report)"],
 "Q05_U02": ["Errors making t the subject (examiner report)", "Dividing the derivatives the wrong way round (examiner report)", "Using the quotient rule unnecessarily (examiner report)"],
 "Q06_U01": ["Missing brackets around the multiple angle, eg (3x)² (examiner report)", "Omitting brackets when subtracting from 1, giving sign errors (examiner report)", "Using identities before the approximations (examiner report)", "Not explaining why the x² term disappears (examiner report)"],
 "Q07_U01": ["Not multiplying Ax + B by the full denominator (examiner report)", "Errors with the remainder in algebraic division (examiner report)", "Answers with no supporting working (examiner report)"],
 "Q08_U01": ["Not using algebraic differentiation as instructed (examiner report)", "Not finding the quadratic factor of f′ (examiner report)", "Errors with set notation, eg 'or' or inclusive inequalities (examiner report)"],
 "Q09_U01": ["Summing N over each month instead of substituting once (examiner report)", "Not giving a whole number"],
 "Q09_U02": ["Logarithms of negative numbers after a rearranging error (examiner report)", "Wrong order of operations with the logs"],
 "Q09_U03": ["Substituting t first and then differentiating (examiner report)", "Using the gradient of a straight line instead of differentiating (examiner report)", "Wrong time period in the units (examiner report)"],
 "Q09_U04": ["Changing only the second constant (examiner report)", "Saying 'change the constant' without the new value"],
 "Q10_U01": ["Writing V = (in)t − (out)Vt and differentiating (examiner report)"],
 "Q10_U02": ["Placing the scale factor incorrectly when separating (examiner report)", "Omitting the negative coefficient in the ln integral (examiner report)", "Log errors rearranging to the given form (examiner report)", "No comparison of the limit with the capacity (examiner report)"],
 "Q11_U01": ["Omitting the fixed cost (examiner report)", "Wrong revenue or cost expressions (examiner report)", "Not dividing by 1000 (examiner report)", "Verifying with one value instead of deriving (examiner report)"],
 "Q11_U02": ["Rounding to 1 d.p. or using the wrong inequality direction (examiner report)", "Omitting £ or 2 d.p. for the price (examiner report)", "No comparison or no conclusion when evaluating (examiner report)"],
 "Q12_U01": ["Writing a = ... or x = ... instead of values of f(a) (examiner report)", "Extra solutions from treating the modulus as ± (examiner report)", "Giving a range instead of two values (examiner report)"],
 "Q12_U02": ["Answering x ≥ ... or f(x) ≥ ... instead of gf(x) (examiner report)", "Finding fg instead of gf"],
 "Q12_U03": ["Discriminant of a linear equation (examiner report)", "Strict inequality at the branch gradient (examiner report)", "Long algebraic routes with processing errors instead of using the vertex (examiner report)"],
 "Q13_U01": ["n not a natural number (examiner report)", "Assuming squaring squares the number of solutions (examiner report)", "Ignoring the −k branch, eg multiplying by the interval scale only (examiner report)"],
 "Q14_U01": ["Incorrect use of AD in terms of the given vectors (examiner report)", "Writing down the given k without valid work (examiner report)", "Misinterpreting the ratio BN : NC (examiner report)", "Using one route only, or the same vector twice (examiner report)"],
 "Q15_U01": ["Not squaring the denominator in the quotient rule (examiner report)", "Expanding brackets instead of cancelling a factor (examiner report)", "Solving the hidden quadratic by calculator (examiner report)"],
 "Q15_U02": ["Incomplete substitution (dx not replaced) (examiner report)", "Wrong coefficient when integrating cos 2θ (examiner report)", "Not showing the substituted limits (examiner report)"],
}
def _wrap(g, errs):
    def w():
        out = g()
        for s in out: s["common_errors"] = errs
        return out
    w.__name__ = g.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)
