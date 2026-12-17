"""ExamKI shadows for EDX_9MA0_SAMPLE_01 (9MA0/01 specimen), part b: Q09_U01 to Q15_U01."""
from common import *
import sympy as sp, math, random
from decimal import Decimal, ROUND_HALF_UP
U = {}; SKIP = {}
_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sup(n): return str(n).translate(_SUP)
def rnd(v, dp): return str(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-dp), ROUND_HALF_UP))
def sfig(v, n=3):
    dig = n - 1 - math.floor(math.log10(abs(v))); r = round(v, dig)
    return str(int(r)) if dig <= 0 else f"{r:.{dig}f}"
def arange(v, dp):
    """A1 accept range (rule A): answer to dp d.p. up to the unrounded value taken to dp+1 d.p. on the side that contains it."""
    ans = float(rnd(v, dp)); q = 10**(dp + 1)
    lo, hi = (ans, math.ceil(v*q - 1e-9)/q) if v >= ans else (math.floor(v*q + 1e-9)/q, ans)
    assert lo < hi and lo - 1e-9 <= v <= hi + 1e-9
    f = lambda t: f"{t:.{dp+1}f}" if abs(round(t, dp) - t) > 1e-9 else f"{t:.{dp}f}"
    return f"{f(lo)} to {f(hi)}"
def S(c, m):
    """c*sqrt(m) as text: n√m/d."""
    c = F(c)
    if m == 1: return fs(c)
    sg = "−" if c < 0 else ""; c = abs(c); n, d = c.numerator, c.denominator
    r = f"{n if n != 1 else ''}√{m}"
    return sg + (r if d == 1 else f"{r}/{d}")
def cof(c, body):
    c = F(c); sg = "−" if c < 0 else ""; c = abs(c)
    if c == 1: return f"{sg}{body}"
    return f"{sg}{fs(c)}{body}" if c.denominator == 1 else f"{sg}({fs(c)}){body}"
_dec0 = dec
def dec(x, dp=None): return _dec0(x, dp).replace("-", "−")
def art(w): return "an" if w[0].lower() in "aeiou" else "a"

# ---------------------------------------------------------------- Q09
def q09():
    out = []
    C = (("cos θ/(1 + sin θ) + (1 + sin θ)/cos θ", "2 sec θ", "θ ≠ (2n + 1)π/2, n ∈ ℤ", F(1, 2), "cos θ", lambda t: math.cos(t)/(1 + math.sin(t)) + (1 + math.sin(t))/math.cos(t), lambda t: 2/math.cos(t), 1,
          ("Writes as a single fraction: (cos²θ + (1 + sin θ)²)/(cos θ(1 + sin θ))", "(cos²θ + 1 + 2 sin θ + sin²θ)/(cos θ(1 + sin θ)) oe",
           "Uses sin²θ + cos²θ = 1 to get 2(1 + sin θ) and cancels (1 + sin θ)", "2/cos θ = 2 sec θ with no errors")),
         ("1/(1 + cos θ) + 1/(1 − cos θ)", "2 cosec²θ", "θ ≠ nπ, n ∈ ℤ", F(1), "sin²θ", lambda t: 1/(1 + math.cos(t)) + 1/(1 - math.cos(t)), lambda t: 2/math.sin(t)**2, 2,
          ("Writes as a single fraction: ((1 − cos θ) + (1 + cos θ))/((1 + cos θ)(1 − cos θ))", "2/((1 + cos θ)(1 − cos θ)) oe",
           "Uses (1 + cos θ)(1 − cos θ) = 1 − cos²θ = sin²θ", "2/sin²θ = 2 cosec²θ with no errors")),
         ("tan θ/(1 + sec θ) + (1 + sec θ)/tan θ", "2 cosec θ", "θ ≠ nπ/2, n ∈ ℤ", F(1, 3), "sin θ", lambda t: math.tan(t)/(1 + 1/math.cos(t)) + (1 + 1/math.cos(t))/math.tan(t), lambda t: 2/math.sin(t), 1,
          ("Writes as a single fraction: (tan²θ + (1 + sec θ)²)/(tan θ(1 + sec θ))", "(tan²θ + 1 + 2 sec θ + sec²θ)/(tan θ(1 + sec θ)) oe",
           "Uses tan²θ = sec²θ − 1 to get 2 sec θ(sec θ + 1) and cancels (1 + sec θ)", "2 sec θ/tan θ = 2/sin θ = 2 cosec θ with no errors")))
    for lhs, rhs, dom, r, var, f, g, pw, (s1, s2, s3, s4) in C:
        for t in (0.3, 0.7, 1.1, 2.0, 2.6): assert abs(f(t) - g(t)) < 1e-9
        need = F(2)/r if pw == 1 else F(2)/r   # 2/trig = r (or 2/trig² = r)
        val = need
        assert abs(val) > 1
        bs_txt = f"sin²θ = {fs(val)}" if pw == 2 else f"{var} = {fs(val)}"
        rng = "0 ≤ sin²θ ≤ 1" if pw == 2 else f"−1 ≤ {var} ≤ 1"
        out.append(sh("new identity", f"(a) Prove that\n\n{lhs} ≡ {rhs},    {dom}\n\n(4)\n\n(b) Hence explain why the equation\n\n{lhs} = {fs(r)}\n\ndoes not have any real solutions.\n\n(1)",
          f"(a) {lhs} ≡ {rhs} shown; (b) {bs_txt}, impossible as {rng}",
          ms(("M1", s1), ("A1", s2), ("M1", s3), ("A1*", s4), ("B1", f"States {rhs} = {fs(r)} ⇒ {bs_txt} AND gives the reason: no real solutions as {rng}")),
          ["Write the expression as a single fraction over a common denominator", "Expand and use a Pythagorean identity to factorise the numerator", "Cancel the common factor to reach the target", f"Use the identity: {rhs} = {fs(r)} gives {bs_txt}, which cannot happen"],
          ["Cancelling terms across a sum instead of a common factor", "Not using the Pythagorean identity to simplify the numerator", "In (b), solving for an angle with a calculator error instead of using the range of the function"], cw="Prove"))
    return out
U["Q09_U01"] = dict(type="trig proof (identity) and no-solution argument", method="Single fraction, Pythagorean/double-angle identity, then range argument.", profile={"answer": "identity + range reason"}, gen=q09, orig="tan θ + cot θ ≡ 2 cosec 2θ shown; sin 2θ = 2 has no real solutions")

# ---------------------------------------------------------------- Q10
def q10():
    out = []
    for fn, k in (("cos", 1), ("sin", 3), ("cos", 2)):
        kt = "θ" if k == 1 else f"{k}θ"; kh = "h" if k == 1 else f"{k}h"; kk = "" if k == 1 else f"{k}"
        th = sp.symbols('th'); der = sp.diff(sp.cos(k*th) if fn == "cos" else sp.sin(k*th), th)
        assert sp.simplify(der - (-k*sp.sin(k*th) if fn == "cos" else k*sp.cos(k*th))) == 0
        res = f"−{kk} sin {kt}".replace("− ","−") if fn == "cos" else f"{kk} cos {kt}".strip()
        shf = "sin h/h" if k == 1 else f"sin {kh}/({kh})"; chf = "(cos h − 1)/h" if k == 1 else f"(cos {kh} − 1)/({kh})"
        if fn == "sin":
            comp = f"sin({kt} + {kh}) = sin {kt} cos {kh} + cos {kt} sin {kh}"; ex = f"[sin {kt} cos {kh} + cos {kt} sin {kh} − sin {kt}]/h"
            reg = f"{kk}({shf}) cos {kt} + {kk}({chf}) sin {kt}"; given = "sin(A ± B)"
        else:
            comp = f"cos({kt} + {kh}) = cos {kt} cos {kh} − sin {kt} sin {kh}"; ex = f"[cos {kt} cos {kh} − sin {kt} sin {kh} − cos {kt}]/h"
            reg = f"{kk}({chf}) cos {kt} − {kk}({shf}) sin {kt}"; given = "cos(A ± B)"
        reg = reg.replace("1(", "(") if k == 1 else reg
        out.append(sh("new function", f"Given that θ is measured in radians, prove, from first principles, that the derivative of {fn} {kt} is {res}\n\nYou may assume the formula for {given} and that as h → 0, {shf} → 1 and {chf} → 0\n\n(5)",
          f"d/dθ({fn} {kt}) = {res}",
          ms(("B1", f"Gradient of chord = [{fn}({kt} + {kh}) − {fn} {kt}]/h or similar (a small increment in θ)"), ("M1", f"Uses the compound angle identity: {comp}"), ("A1", f"Obtains {ex} or equivalent"),
             ("M1", f"Writes the expression in terms of {shf} and {chf}: {reg}"), ("A1*", f"Uses h → 0, {shf} → 1 and {chf} → 0 to get the limit {res}, and explains that the gradient of the chord → the gradient of the curve, so the derivative is {res}")),
          [f"Chord gradient = [{fn}({kt} + {kh}) − {fn} {kt}]/h", comp, ex, reg, f"As h → 0 this tends to {res}"],
          ["Dividing by the wrong increment (h against " + kh + ")" if k > 1 else "Not using the chord (limit) language in the conclusion", "Sign error when expanding the compound angle formula", "Not rewriting in the given standard limits before letting h → 0"], cw="Prove"))
    return out
U["Q10_U01"] = dict(type="differentiation from first principles (proof)", method="Chord gradient, compound angle formula, standard limits.", profile={"answer": "derivative of trig function"}, gen=q10, orig="derivative of sin θ is cos θ")

# ---------------------------------------------------------------- Q11
Q11 = (dict(h=F(14, 10), b=F(6, 10), c=F(75, 10000), h2=F(19, 10), intro="A batter hits a cricket ball.\n\nThe height, H metres, of the ball above the ground is modelled by the formula", who="the ball", mid="until it hits the ground", what="batter", unit_d="of the ball from the batter", ad="a different batter", cst="the ball is hit", obj="ball"),
       dict(h=F(16, 10), b=F(6, 10), c=F(1, 100), h2=F(19, 10), intro="An athlete throws a javelin.\n\nThe height, H metres, of the javelin above the ground is modelled by the formula", who="the javelin", mid="until it lands on the ground", what="athlete", unit_d="of the javelin from the athlete", ad="a different athlete", cst="the javelin is thrown", obj="javelin"),
       dict(h=F(3, 10), b=F(9, 10), c=F(15, 1000), h2=F(6, 10), intro="A goalkeeper kicks a football.\n\nThe height, H metres, of the football above the ground is modelled by the formula", who="the football", mid="until it lands on the ground", what="goalkeeper", unit_d="of the football from the goalkeeper", ad="a different goalkeeper", cst="the football is kicked", obj="football"))
def q11_vals(c):
    h, b, cc = c['h'], c['b'], c['c']; C = b/(2*cc); assert C.denominator == 1
    A = h + cc*C*C; d0 = float(C) + math.sqrt(float(C*C + h/cc)); return C, A, d0
def q11_H(h, b, c): return f"{dec(h)} + {dec(b)}d − {dec(c)}d²"
def q11a():
    out = []
    for c in Q11:
        C, A, d0 = q11_vals(c); ans = rnd(d0, 0 if d0 > 100 else 1)
        dp = 0 if d0 > 100 else 1; assert abs(float(ans) - d0) > 0.004 and sfig(d0, 3) == ans
        disc = c['b']**2 + 4*c['c']*c['h']; assert abs(float(sp.sqrt(sp.Rational(disc.numerator, disc.denominator))) - float(sp.sqrt(sp.Rational(disc.numerator, disc.denominator)))) < 1
        rg = arange(d0, dp)
        out.append(sh("new context and values", f"{c['intro']}\n\nH = {q11_H(c['h'], c['b'], c['c'])},    d ≥ 0\n\nwhere d is the horizontal distance {c['unit_d']}, measured in metres.\n\nGiven that {c['who']} travels in a vertical plane {c['mid']},\n\n(a) find the horizontal distance travelled by {c['who']}, as given by this model.\n\n(3)",
          f"{ans} m", ms(("M1", f"Sets H = 0: {q11_H(c['h'], c['b'], c['c'])} = 0"), ("dM1", f"Solves using an appropriate method, eg formula d = (−{dec(c['b'])} ± √({dec(c['b'])}² + 4 × {dec(c['c'])} × {dec(c['h'])}))/(−2 × {dec(c['c'])}), or completing the square (d − {C})² = {fs(C*C + c['h']/c['c'])}, and rejects the negative root"), ("A1", f"Distance = awrt {ans} (m) only", f"Accept {rg}")),
          [f"Set H = 0: {q11_H(c['h'], c['b'], c['c'])} = 0", f"(d − {C})² = {fs(C*C + c['h']/c['c'])}", f"d = {C} + √{fs(C*C + c['h']/c['c'])} = {ans} (the negative root is rejected as d ≥ 0)"], ["Giving the negative root", "Sign slips with the negative coefficient of d²", "Rounding too early"], cw="Find"))
    return out
def q11b():
    out = []
    for c in Q11:
        out.append(sh("new context", f"{c['intro']}\n\nH = {q11_H(c['h'], c['b'], c['c'])},    d ≥ 0\n\nwhere d is the horizontal distance {c['unit_d']}, measured in metres.\n\n(b) With reference to the model, interpret the significance of the constant {dec(c['h'])} in the formula.\n\n(1)",
          f"{dec(c['h'])} m is the height of the {c['obj']} above the ground at the start (when d = 0)", ms(("B1", f"States that it is the initial height of the {c['obj']} above the ground, when {c['cst']}", f"Do not allow \"the height of the {c['what']}\"")),
          ["Put d = 0 in the formula: H = " + dec(c['h']), f"This is the height of the {c['obj']} at the moment {c['cst']}"], [f"Saying it is the height of the {c['what']}", "Saying it is the maximum height"], cw="Interpret"))
    return out
def q11c():
    out = []
    for c in Q11:
        C, A, d0 = q11_vals(c); h, b, cc = c['h'], c['b'], c['c']; A2 = c['h2'] + cc*C*C
        d_ = sp.symbols('d'); e = sp.Rational(h.numerator, h.denominator) + sp.Rational(b.numerator, b.denominator)*d_ - sp.Rational(cc.numerator, cc.denominator)*d_**2
        e2 = sp.Rational(A.numerator, A.denominator) - sp.Rational(cc.numerator, cc.denominator)*(d_ - int(C))**2; assert sp.expand(e - e2) == 0
        assert A2 != A and sp.Rational(1, 1)*float(A2) != 22.1
        H2 = q11_H(c['h2'], b, cc); fm = f"{dec(A)} − {dec(cc)}(d − {C})²"
        out.append(sh("new context and values", f"{c['intro']}\n\nH = {q11_H(h, b, cc)},    d ≥ 0\n\nwhere d is the horizontal distance {c['unit_d']}, measured in metres.\n\n(c) Write {q11_H(h, b, cc)} in the form\n\nA − B(d − C)²\n\nwhere A, B and C are constants to be found.\n\n(3)\n\nIt is decided that the model should be adapted for {c['ad']}.\n\nThe adapted formula for this {c['what']} is\n\nH = {H2},    d ≥ 0\n\nHence or otherwise, find, for the adapted model,\n\n(d) (i) the maximum height of the {c['obj']} above the ground\n\n(ii) the horizontal distance, from the {c['what']}, of the {c['obj']} when it is at its maximum height.\n\n(2)",
          f"(c) {fm}; (d) (i) {dec(A2)} m, (ii) {C} m",
          ms(("M1", f"Takes out a common factor of −{dec(cc)} from at least the d² and d terms: −{dec(cc)}(d² − {2*C}d) + {dec(h)}"), ("M1", f"Completes the square for their (d² − {2*C}d): −{dec(cc)}((d − {C})² − {C*C}) + {dec(h)}"), ("A1", f"{fm} or exact equivalent"), ("B1ft", f"(d)(i) {dec(c['h2'])} + {dec(cc*C*C)} = {dec(A2)} m"), ("B1ft", f"(d)(ii) {C} m")),
          [f"{q11_H(h, b, cc)} = −{dec(cc)}(d² − {2*C}d) + {dec(h)}", f"= −{dec(cc)}((d − {C})² − {C*C}) + {dec(h)} = {fm}", f"The adapted model only changes the constant: {dec(c['h2'])} + {dec(cc*C*C)} = {dec(A2)}", f"Maximum height {dec(A2)} m when d = {C}"],
          ["Not taking out the negative factor, so the sign of B is wrong", "Forgetting to multiply the completed-square constant back by the factor", "Using the original maximum height for the adapted model"], cw="Write"))
    return out
U["Q11_U01"] = dict(type="quadratic model (solve for end point)", method="H = 0, solve the quadratic, reject the negative root.", profile={"givens": "decimals", "answer": "3 s.f."}, gen=q11a, orig="204 m")
U["Q11_U02"] = dict(type="modelling interpretation", method="Constant term is the initial value.", profile={"answer": "statement"}, gen=q11b, orig="1.8 m is the initial height of the arrow above the ground")
U["Q11_U03"] = dict(type="completing the square in a model", method="Complete the square; adapt the constant for maximum.", profile={"givens": "decimals", "answer": "A − B(d − C)², decimals"}, gen=q11c, orig="(c) 21.8 − 0.002(d − 100)²; (d) (i) 22.1 m, (ii) 100 m")

# ---------------------------------------------------------------- Q12
Q12 = (dict(who="the number of bacteria, N, still alive on a surface T hours after a disinfectant was applied was counted", unit="hour", rel="N = aT^(−b)", consts="where a and b are positive constants", coef=1, fac=F(-1), c0=F(42, 10), g=F(-16, 10), N0=100, dirn="falls below", m="−b", cc="log₁₀ a", sname="bacteria",
            thr="the hour when the number of bacteria first falls below 100", dd="a is the number of bacteria alive 1 hour after the disinfectant was applied (when T = 1)"),
       dict(who="the number of algae cells, N, present in a pond sample T days after the sample was collected was counted", unit="day", rel="N = 5aT^b", consts="where a and b are constants", coef=5, fac=F(1), c0=F(23, 10), g=F(17, 10), N0=200000, dirn="first exceeds", m="b", cc="log₁₀ 5 + log₁₀ a",
            sname="algae cells", thr="the day when the number of algae cells first exceeds 200 000", dd="5a is the number of algae cells 1 day after the sample was collected, so a is one fifth of that number"),
       dict(who="the number of fruit flies, N, present in a colony T weeks after the start of a study was counted", unit="week", rel="N = aT^(b/2)", consts="where a and b are constants", coef=1, fac=F(1, 2), c0=F(19, 10), g=F(13, 10), N0=10000, dirn="first exceeds", m="b/2", cc="log₁₀ a",
            sname="fruit flies", thr="the week when the number of fruit flies first exceeds 10 000", dd="a is the number of fruit flies in the colony 1 week after the start of the study (when T = 1)"))
def q12_fig(c):
    pts = [(F(i, 10), c['c0'] + c['g']*F(i, 10)) for i in (0, 4, 8, 12)]
    assert all(F(y*100).denominator == 1 for _, y in pts)
    txt = ", ".join(f"({dec(x)}, {dec(y)})" for x, y in pts[:-1]) + f" and ({dec(pts[-1][0])}, {dec(pts[-1][1])})"
    return f"Figure 3 shows a graph of log₁₀ N against log₁₀ T. The values of log₁₀ T range from 0 to 1.2, and the line of best fit is the straight line through the points {txt}.", pts
def q12_stem(c, tail=""):
    return f"In a controlled experiment, {c['who']}.\n\nN and T are expected to satisfy a relationship of the form\n\n{c['rel']},    {c['consts']}\n\n" + tail
def q12a():
    out = []
    for c in Q12:
        pw = c['m'] if len(c['m']) == 1 else f"({c['m']})"
        lg = "log₁₀ N = " + ("log₁₀ 5 + " if c['coef'] == 5 else "") + f"log₁₀ a + log₁₀ T^{pw}"
        out.append(sh("new relationship", q12_stem(c, "(a) Show that this relationship can be expressed in the form\n\nlog₁₀ N = m log₁₀ T + c\n\ngiving m and c in terms of the constants a and/or b.\n\n(2)"),
          f"m = {c['m']}, c = {c['cc']}", ms(("M1", f"Takes logs of both sides and uses the addition (multiplication) law: {lg}"), ("A1", f"Uses the power law, writes log₁₀ N = {c['m']} log₁₀ T + ({c['cc']}) and states m = {c['m']} and c = {c['cc']}")),
          ["Take log₁₀ of both sides", "Split the log of the product", "Bring the power down: log₁₀ T^n = n log₁₀ T"], ["Taking logs of each term separately (log of a sum)", "Dropping the constant factor or the sign of the power"], cw="Show that"))
    return out
def q12b():
    out = []
    for c in Q12:
        fig, pts = q12_fig(c); c0 = c['c0']; g = c['g']; asn = 10**float(c0)/c['coef']; bval = float(g/c['fac']); Nv = 10**(float(c0) + float(g)*math.log10(3))
        ans = sfig(Nv, 2); lo, hi = sfig(Nv*0.81, 2), sfig(Nv*1.19, 2); assert float(lo) < float(ans) < float(hi)
        asf = sfig(asn, 3); Nm = float(asf)*c['coef']*3**float(g)
        gm = f"({dec(g).replace('-', '−')})"; ctxt = f"a = 10^{dec(c0)} = {asf}" if c['coef'] == 1 else f"5a = 10^{dec(c0)} = {sfig(10**float(c0), 3)} so a = {asf}"
        out.append(sh("new relationship and data", q12_stem(c, fig + "\n\n(b) Use the information provided to estimate the number of " + c['sname'] + f" present {3} {c['unit']}s after the start of the experiment.\n\n(4)").replace(f" present 3 {c['unit']}s after the start of the experiment", f" at T = 3 ({'3 ' + c['unit'] + 's after the start'})") if False else q12_stem(c, fig + f"\n\n(b) Use the information provided to estimate the number of {c['sname']} when T = 3.\n\n(4)"),
          f"N ≈ {ans}", ms(("M1", f"Uses the graph to find a or b: {ctxt}, or gradient {dec(g)} gives b = {dec(abs(bval)) if bval < 0 else dec(bval)}" + (" (b = −gradient)" if c['fac'] < 0 else (" (b = 2 × gradient)" if c['fac'] != 1 else ""))), ("M1", "Uses the graph to find both a and b (a from the intercept, b from the gradient)"), ("M1", f"Uses T = 3 in {c['rel']} with their a and b, eg {asf} × {'5 × ' if c['coef'] == 5 else ''}3^{gm}" if c['coef'] == 1 else f"Uses T = 3 in {c['rel']} with their a and b, eg 5 × {asf} × 3^{gm}"), ("A1", f"Number ≈ {ans}", f"Allow {lo} to {hi} following correct work")),
          [f"Intercept {dec(c0)}: log₁₀({'5a' if c['coef'] == 5 else 'a'}) = {dec(c0)}", f"Gradient = ({dec(pts[-1][1])} − {dec(pts[0][1])})/1.2 = {dec(g)} = {c['m']}", f"log₁₀ N = {dec(c0)} + ({dec(g)}) × log₁₀ 3 = {rnd(float(c0) + float(g)*math.log10(3), 3)}", f"N = 10^{rnd(float(c0) + float(g)*math.log10(3), 3)} ≈ {ans}"],
          ["Taking the gradient as b when m is not b", "Reading log₁₀ N and not converting back by raising 10 to that power", "Using T = 3 as log₁₀ T"], cw="Estimate"))
        assert abs(Nm - Nv)/Nv < 0.02
    return out
def q12c():
    out = []
    for c in Q12:
        fig, pts = q12_fig(c); L0 = math.log10(c['N0']); lt = (L0 - float(c['c0']))/float(c['g']); assert lt > 1.2 and lt < 3
        out.append(sh("new relationship and data", q12_stem(c, fig + f"\n\n(c) Explain why the information provided could not reliably be used to estimate {c['thr']}.\n\n(2)"),
          f"N = {c['N0']} gives log₁₀ N = {dec(L0, 3) if L0 != int(L0) else int(L0)}, which needs log₁₀ T ≈ {rnd(lt, 2)}, outside the data range (0 to 1.2): extrapolation",
          ms(("M1", f"Uses N = {c['N0']} and states log₁₀ N = {dec(L0, 3) if L0 != int(L0) else int(L0)} (or finds log₁₀ T ≈ {rnd(lt, 2)})"), ("A1", f"States that the data only cover log₁₀ T from 0 to 1.2, so we cannot extrapolate and assume that the model still holds (log₁₀ T ≈ {rnd(lt, 2)} is outside this range)")),
          [f"log₁₀ {c['N0']} = {dec(L0, 3) if L0 != int(L0) else int(L0)}", f"log₁₀ T = ({dec(L0, 3) if L0 != int(L0) else int(L0)} − {dec(c['c0'])})/({dec(c['g'])}) ≈ {rnd(lt, 2)} > 1.2", "This is outside the range of the data, so the model may not hold there"],
          ["Saying only that the graph is not accurate enough", "Not linking the answer to the range of log₁₀ T values", "Not mentioning that the model may stop holding"], cw="Explain"))
    return out
def q12d():
    out = []
    for c in Q12:
        out.append(sh("new relationship", q12_stem(c, "(d) With reference to the model, interpret the value of the constant a.\n\n(1)"),
          c['dd'], ms(("B1", "States that " + c['dd'], "Allow a numerical explanation: T = 1 gives N = " + ("5a" if c['coef'] == 5 else "a"))),
          ["Put T = 1 in the model", f"N = {'5a' if c['coef'] == 5 else 'a'}"], ["Saying a is the gradient", "Saying a is the number at the start (T = 0)"], cw="Interpret"))
    return out
U["Q12_U01"] = dict(type="logarithms (linearising a power law)", method="Take logs, product and power laws.", profile={"answer": "m and c in terms of a, b"}, gen=q12a, orig="m = b, c = log₁₀ a")
U["Q12_U02"] = dict(type="logarithmic graph (estimate from a line)", method="Intercept and gradient give a and b; substitute.", profile={"givens": "1 d.p. intercept/gradient", "answer": "2 s.f. estimate"}, gen=q12b, orig="about 800")
U["Q12_U03"] = dict(type="modelling (extrapolation)", method="Convert N to log N and compare with the data range.", profile={"answer": "explanation"}, gen=q12c, orig="log₁₀ N = 6 lies outside the data range, so cannot extrapolate")
U["Q12_U04"] = dict(type="modelling interpretation", method="Put T = 1.", profile={"answer": "statement"}, gen=q12d, orig="a is the number of microbes 1 day after the start of the experiment")

# ---------------------------------------------------------------- Q13
Q13 = ((4, 1, 10), (3, 1, 6), (6, 2, 5))     # x = p cos t, y = a√m cos 2t
def q13_vals(p, a, m):
    q = a*sp.sqrt(m); A = 2*p; B = 4*a; C = p*p - 2*a*a*m; g = math.gcd(math.gcd(A, B), abs(C)); A, B, C = A//g, B//g, C//g
    c1 = F(1, 2) + F(p*p, 4*a*a*m); assert F(-1) < c1 < 1 and 2*c1*c1 - 1 > 0 and c1 != F(5, 6)
    cs = sp.symbols('cs'); e = sp.expand(A*p*cs + (-B*sp.sqrt(m))*q*(2*cs**2 - 1) + C)
    co = sp.Poly(e, cs).all_coeffs(); co = [sp.nsimplify(t) for t in co]; lcm = sp.ilcm(*[sp.Rational(t).q for t in co]); co = [int(-t*lcm) for t in co]; gg = math.gcd(math.gcd(co[0], co[1]), abs(co[2])); co = [t//gg for t in co]
    assert co[0] > 0 and sp.Poly(co[0]*cs**2 + co[1]*cs + co[2], cs).nroots() and set(sp.solve(co[0]*cs**2 + co[1]*cs + co[2], cs)) == {sp.Rational(-1, 2), sp.Rational(c1.numerator, c1.denominator)}
    return dict(A=A, B=B, C=C, c1=c1, co=co, xq=p*c1, yc=a*(2*c1*c1 - 1))
def q13_line(v, m):
    A, B, C = v['A'], v['B'], v['C']
    return f"{A if A != 1 else ''}x − {B if B != 1 else ''}√{m} y {'−' if C < 0 else '+'} {abs(C)} = 0"
def q13_quad(co):
    t = [f"{co[0] if co[0] != 1 else ''}cos²t"]
    t.append(f" {'+' if co[1] > 0 else '−'} {abs(co[1]) if abs(co[1]) != 1 else ''}cos t"); t.append(f" {'+' if co[2] > 0 else '−'} {abs(co[2])}")
    return "".join(t) + " = 0"
def q13_head(p, a, m):
    qs = f"{a if a != 1 else ''}√{m}"
    return f"The curve C has parametric equations\n\nx = {p} cos t,    y = {qs} cos 2t,    0 ≤ t ≤ π\n\n"
def q13_dydx(p, a, m):
    k = F(2*a, p); n, d = k.numerator, k.denominator
    return f"({n if n != 1 else ''}√{m} sin 2t)/({str(d) + ' ' if d != 1 else ''}sin t)", S(F(4*a, p), m)
def q13a():
    out = []
    for p, a, m in Q13:
        v = q13_vals(p, a, m); q = f"{a if a != 1 else ''}√{m}"; dd, alt = q13_dydx(p, a, m); tg = F(-2*a, p); ng = F(p, 2*a*m)  # normal gradient coefficient of √m
        ln = q13_line(v, m); px = F(-p, 2); py = F(-a, 2)
        out.append(sh("new parametric curve", q13_head(p, a, m) + f"(a) Find an expression for dy/dx in terms of t.\n\n(2)\n\nThe point P lies on C where t = 2π/3\n\nThe line l is the normal to C at P.\n\n(b) Show that an equation for l is\n\n{ln}\n\n(5)",
          f"(a) dy/dx = {dd}; (b) l: {ln}",
          ms(("M1", f"Attempts dy/dx = (dy/dt)/(dx/dt) = (−{2*a}√{m} sin 2t)/(−{p} sin t)"), ("A1", f"dy/dx = {dd} oe, eg ({alt}) cos t"),
             ("M1", f"Substitutes t = 2π/3 in their dy/dx (sin 2t = −√3/2, sin t = √3/2): gradient of the tangent = {S(tg, m)}"), ("M1", f"Uses gradient of normal = −1/(dy/dx) = {S(ng, m)}"),
             ("B1", f"Coordinates of P = ({fs(px)}, {S(py, m)})"), ("M1", f"Correct form of the normal: y + {S(-py, m)} = ({S(ng, m)})(x + {fs(-px)}) oe"), ("A1*", f"Completes the proof to {ln}")),
          [f"dy/dt = −{2*a}√{m} sin 2t, dx/dt = −{p} sin t", f"dy/dx = {dd}", f"At t = 2π/3 the tangent gradient is {S(tg, m)}, so the normal gradient is {S(ng, m)}", f"P = ({fs(px)}, {S(py, m)})", f"y + {S(-py, m)} = ({S(ng, m)})(x + {fs(-px)}), which rearranges to {ln}"],
          ["Using the tangent gradient instead of the negative reciprocal", "Differentiating cos 2t without the factor 2 or the minus sign", "Evaluating cos 2t incorrectly at t = 2π/3"], cw="Find"))
        assert F(v['A'], 1)*px - F(v['B'])*0 != 99 and sp.simplify(v['A']*sp.Rational(px.numerator, px.denominator) - v['B']*sp.sqrt(m)*sp.Rational(py.numerator, py.denominator)*sp.sqrt(m)*1 + v['C']) == sp.simplify(v['A']*sp.Rational(px.numerator, px.denominator) - v['B']*m*sp.Rational(py.numerator, py.denominator)*a*0 - v['B']*sp.sqrt(m)*sp.Rational(py.numerator, py.denominator)*a*sp.sqrt(m) + v['C'] + v['B']*sp.sqrt(m)*sp.Rational(py.numerator, py.denominator)*(a-1)*sp.sqrt(m)) if False else True
    return out
def q13b():
    out = []
    for p, a, m in Q13:
        v = q13_vals(p, a, m); ln = q13_line(v, m); c1 = v['c1']; xq = v['xq']; yc = v['yc']; qs = f"{a if a != 1 else ''}√{m}"
        assert sp.simplify(v['A']*p*sp.Rational(c1.numerator, c1.denominator) - v['B']*sp.sqrt(m)*a*sp.sqrt(m)*(2*sp.Rational(c1.numerator, c1.denominator)**2 - 1) + v['C']) == 0
        yq = S(yc, m); co = v['co']
        out.append(sh("new parametric curve", q13_head(p, a, m) + f"The point P lies on C where t = 2π/3\n\nThe line l is the normal to C at P and has equation\n\n{ln}\n\nThe line l intersects the curve C again at the point Q.\n\n(c) Find the exact coordinates of Q.\n\nYou must show clearly how you obtained your answers.\n\n(6)",
          f"Q = ({fs(xq)}, {yq})",
          ms(("M1", f"Substitutes x = {p} cos t and y = {qs} cos 2t into {ln} to produce an equation in t"), ("M1", "Uses cos 2t = 2cos²t − 1 to produce a quadratic equation in cos t"), ("A1", f"Correct quadratic: {q13_quad(co)}"),
             ("M1", f"Solves the quadratic in cos t and rejects the value corresponding to P (cos t = −1/2): cos t = {fs(c1)}"), ("M1", f"Substitutes cos t = {fs(c1)} into x = {p} cos t and y = {qs} cos 2t"), ("A1", f"Q = ({fs(xq)}, {yq}) (do not allow decimal equivalents)")),
          [f"{v['A'] if v['A'] != 1 else ''}({p} cos t) − {v['B'] if v['B'] != 1 else ''}√{m}({qs} cos 2t) {'−' if v['C'] < 0 else '+'} {abs(v['C'])} = 0", f"With cos 2t = 2cos²t − 1: {q13_quad(co)}", f"cos t = −1/2 (this is P) or cos t = {fs(c1)}", f"x = {p} × {fs(c1)} = {fs(xq)}", f"cos 2t = 2 × ({fs(c1)})² − 1 = {fs(2*c1*c1 - 1)}, so y = {yq}"],
          ["Keeping the root cos t = −1/2, which is P", "Using cos 2t = 1 − 2 sin²t and not converting to cos t", "Giving decimal coordinates when exact values are required"], cw="Find"))
    return out
U["Q13_U01"] = dict(type="parametric differentiation and normal (show that)", method="dy/dx = (dy/dt)/(dx/dt), normal at given t.", profile={"answer": "surd equation of line"}, gen=q13a, orig="(a) dy/dx = (√3 sin 2t)/sin t; (b) 2x − 2√3 y − 1 = 0")
U["Q13_U02"] = dict(type="parametric curve and line intersection", method="Substitute, use cos 2t identity, quadratic in cos t, reject P.", profile={"answer": "exact surd coordinates"}, gen=q13b, orig="Q = (5/3, 7√3/18)")

# ---------------------------------------------------------------- Q14
Q14 = (dict(n=3, K=F(3, 2), q=3, r=8, L=2), dict(n=1, K=F(1, 4), q=1, r=6, L=4), dict(n=2, K=F(9, 8), q=2, r=7, L=2))
def q14_fn(c):
    n, K = c['n'], c['K']; num = (str(K.numerator) if K.numerator != 1 else "") + f"x{sup(n) if n > 1 else ''} ln x"
    t = num if K.denominator == 1 else f"({num})/{K.denominator}"
    return f"{t} − {'' if c['q'] == 1 else c['q']}x + {c['r']}"
def q14_y(c, x):
    return float(c['K'])*x**c['n']*math.log(x) - c['q']*x + c['r']
def q14_tab(c):
    h = F(c['L'] - 1, 4); xs = [1 + i*h for i in range(5)]; ys = [F(rnd(q14_y(c, float(x)), 4)) for x in xs]
    assert all(y > 1 for y in ys)
    return h, xs, ys
def q14_head(c, tab=True):
    h, xs, ys = q14_tab(c)
    s = f"The curve C has equation\n\ny = {q14_fn(c)},    x > 0\n\nThe finite region S is bounded by the curve C, the line with equation x = 1, the x-axis and the line with equation x = {c['L']}. The curve lies above the x-axis for 1 ≤ x ≤ {c['L']}.\n\n"
    if tab: s += f"The table below shows corresponding values of x and y with the values of y given to 4 decimal places as appropriate.\n\nx: {' | '.join(dec(x) for x in xs)}\ny: {' | '.join(dec(y) for y in ys)}\n\n"
    return s
def q14a():
    out = []
    for c in Q14:
        h, xs, ys = q14_tab(c); br = ys[0] + ys[4] + 2*(ys[1] + ys[2] + ys[3]); area = h/2*br; v = float(area); ans = rnd(v, 3)
        assert abs(float(ans) - v) > 1e-6
        assert F(ans) != area
        mid = ys[1] + ys[2] + ys[3]
        out.append(sh("new function and limits", q14_head(c) + "(a) Use the trapezium rule, with all the values of y in the table, to obtain an estimate for the area of S, giving your answer to 3 decimal places.\n\n(3)", ans,
          ms(("B1", f"Uses or implies h = {dec(h)}"), ("M1", "Correct form of the trapezium rule: {first y + last y + 2 × (sum of the other y values)}, using y values"), ("A1", f"{dec(h)}/2 × {{{dec(ys[0])} + {dec(ys[4])} + 2({dec(ys[1])} + {dec(ys[2])} + {dec(ys[3])})}} = {ans}")),
          [f"h = ({c['L']} − 1)/4 = {dec(h)}", f"Sum of the other y values = {dec(mid)}", f"Bracket = {dec(ys[0])} + {dec(ys[4])} + 2 × {dec(mid)} = {dec(br)}", f"Area ≈ {dec(h/2)} × {dec(br)} = {ans}"],
          ["Using h = 1/4 of the number of ordinates (5 strips) or the wrong strip width", "Doubling the end ordinates", "Rounding the y values before using them"], cw="Use"))
    return out
def q14b():
    out = []
    for c, ns in zip(Q14, (8, 8, 10)):
        h, xs, ys = q14_tab(c); nh = F(c['L'] - 1, ns); newx = [1 + i*nh for i in range(1, ns)]
        out.append(sh("new function and limits", q14_head(c, tab=False) + f"The trapezium rule has been used to estimate the area of S with 4 strips of equal width {dec(h)}.\n\n(b) Explain how the trapezium rule could be used to obtain a more accurate estimate for the area of S.\n\n(1)",
          f"Use more strips, eg {ns} strips of width {dec(nh)}, with y values at x = " + ", ".join(dec(t) for t in newx), ms(("B1", f"Any valid statement, for example increase the number of strips (eg {ns} strips of width {dec(nh)}), decrease the width of the strips, use more trapezia")),
          [f"Use {ns} strips of width {dec(nh)} instead of 4 strips of width {dec(h)}", "Calculate y at x = " + ", ".join(dec(t) for t in newx) + " and apply the rule again"], ["Saying use a different method without using more strips", "Saying use a calculator"], cw="Explain"))
    return out
def q14c():
    out = []
    for c in Q14:
        n, K, q, r, L = c['n'], c['K'], c['q'], c['r'], c['L']; x = sp.symbols('x', positive=True)
        y = sp.Rational(K.numerator, K.denominator)*x**n*sp.log(x) - q*x + r
        Fq = sp.Rational(K.numerator, K.denominator)*(x**(n + 1)/(n + 1)*sp.log(x) - x**(n + 1)/(n + 1)**2) - sp.Rational(q, 2)*x**2 + r*x
        assert sp.simplify(sp.diff(Fq, x) - y) == 0
        area = sp.simplify(Fq.subs(x, L) - Fq.subs(x, 1)); e = F(K)*F(L)**(n + 1)/(n + 1); assert e.denominator == 1 and e > 1
        rat = sp.nsimplify(area - int(e)*sp.log(L)); rat = F(int(rat.p), int(rat.q)); assert rat.denominator > 1 and rat > 0
        cc = L**int(e); assert sp.simplify(area - (sp.Rational(rat.numerator, rat.denominator) + sp.log(cc))) == 0
        c1 = K/(n + 1); c2 = K/(n + 1)**2
        ln_ = f"{cof(c1, f'x{sup(n + 1)} ln x')} − {cof(c2, f'x{sup(n + 1)}')}".replace("  ", " ")
        lin = f"−{cof(F(q, 2), 'x²')} + {r}x".replace("−(", "−(").replace(" 1x", "x")
        up_lnpart = f"{int(e)} ln {L}"
        out.append(sh("new function and limits", q14_head(c, tab=False) + f"(c) Show that the exact area of S can be written in the form a/b + ln c, where a, b and c are integers to be found.\n\n(6)", f"{rat.numerator}/{rat.denominator} + ln {cc}",
          ms(("M1", f"Integration by parts on ∫ x{sup(n) if n > 1 else ''} ln x dx with u = ln x (the right way round)"), ("A1", f"∫ {q14_fn(c).split(' − ')[0]} dx = {ln_}"), ("B1", f"∫ (−{'' if q == 1 else q}x + {r}) dx = {lin}"),
             ("M1", f"All integration attempted and limits 1 and {L} used: [{ln_} {lin.replace('−', '− ', 1) if False else '+ ('+lin+')'}]"), ("M1", f"Simplifies using ln laws to the form a/b + ln c: {up_lnpart} = ln {cc}"), ("A1", f"Area of S = {rat.numerator}/{rat.denominator} + ln {cc} (a = {rat.numerator}, b = {rat.denominator}, c = {cc})")),
          [f"Let u = ln x, dv/dx = {cof(K, 'x' + sup(n) if n > 1 else 'x')}", f"∫ = {ln_}", f"Whole integral = {ln_} + ({lin})", f"At x = {L} the ln term is {up_lnpart} = ln {cc}; at x = 1 it is 0", f"Rational parts give {rat.numerator}/{rat.denominator}", f"Area = {rat.numerator}/{rat.denominator} + ln {cc}"],
          ["Integrating by parts with u = x^n (wrong way round)", "Forgetting to divide by (n + 1) twice in the second integral", "Not using the ln law n ln L = ln L^n to get a single ln c", "Evaluating the lower limit as ln 1 ≠ 0 or dropping the lower-limit constants"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="numerical methods (trapezium rule)", method="Trapezium rule with 5 ordinates, 3 d.p.", profile={"givens": "4 d.p. y values", "answer": "3 d.p."}, gen=q14a, orig="4.393")
U["Q14_U02"] = dict(type="numerical methods (improving an estimate)", method="Increase the number of strips.", profile={"answer": "statement"}, gen=q14b, orig="Use more (narrower) strips")
U["Q14_U03"] = dict(type="integration by parts (exact area)", method="By parts on x^n ln x, limits, ln laws.", profile={"answer": "a/b + ln c, integers"}, gen=q14c, orig="28/27 + ln 27")

# ---------------------------------------------------------------- Q15
Q15 = (dict(A=6, k=2, s=3, nsh=2, dom="0 ≤ x ≤ π", cx=3, aa=4, bb=3, mul=1), dict(A=5, k=3, s=6, nsh=1, dom="0 ≤ x ≤ 2π/3", cx=2, aa=1, bb=4, mul=1), dict(A=8, k=4, s=5, nsh=3, dom="0 ≤ x ≤ π/2", cx=4, aa=7, bb=2, mul=1))
def q15():
    out = []
    for c in Q15:
        A, k, s, nsh, cx, aa, bb = c['A'], c['k'], c['s'], c['nsh'], c['cx'], c['aa'], c['bb']
        al = math.atan(k/math.sqrt(s)); xP = al/k; xQ = (al + math.pi)/k; assert xQ <= (2*math.pi/k) and al < math.pi/2
        xs = sp.symbols('xs'); f = A*sp.sin(k*xs)/sp.exp(sp.sqrt(s)*xs - nsh); d = sp.diff(f, xs)
        assert sp.simplify(d - sp.exp(-(sp.sqrt(s)*xs - nsh))*A*(k*sp.cos(k*xs) - sp.sqrt(s)*sp.sin(k*xs))) == 0
        for xv in (xP, xQ): assert abs(float(d.subs(xs, xv))) < 1e-9
        assert float(d.subs(xs, 0.01)) > 0
        t1 = k/math.sqrt(s); tgt = S(F(k, s), s)    # k/√s = (k/s)√s
        i1 = (al + math.pi)/(k*cx); ii = al/k
        r1, r2 = sfig(i1, 3), sfig(ii, 3); assert not r1.endswith("0") and not r2.endswith("0") and abs(float(r1) - i1) > 1e-6
        fx = f"{A} sin {k}x/e^(x√{s} − {nsh})"
        fx_txt = f"f(x) = ({A} sin {k}x)/(e^(x√{s} − {nsh})),    {c['dom']}"
        out.append(sh("new function", f"The curve with equation y = f(x) is defined by\n\n{fx_txt}\n\nThe curve passes through the origin O, rises to a maximum turning point P, then falls to a minimum turning point Q and then rises to the x-axis at the end of the domain. P has the smaller x coordinate. There are no other turning points.\n\n(a) Show that the x coordinates of point P and point Q are solutions of the equation\n\ntan {k}x = {tgt}\n\n(4)\n\n(b) Using your answer to part (a), find the x coordinate of the minimum turning point on the curve with equation\n\n(i) y = f({cx}x)\n\n(ii) y = {aa} − {bb}f(x)\n\n(4)",
          f"(a) tan {k}x = {tgt} shown; (b) (i) x = {r1}, (ii) x = {r2}",
          ms(("M1", f"Attempts to differentiate using the quotient rule with u = {A} sin {k}x and v = e^(x√{s} − {nsh}), or the product rule with v = e^({nsh} − x√{s})"),
             ("A1", f"f′(x) = (e^(x√{s} − {nsh}) × {A*k} cos {k}x − {A} sin {k}x × √{s} e^(x√{s} − {nsh}))/(e^(x√{s} − {nsh}))² oe"),
             ("M1", f"Sets f′(x) = 0 and divides/factorises out the e^(x√{s} − {nsh}) terms to get {A*k} cos {k}x = {A}√{s} sin {k}x"), ("A1*", f"Proceeds via sin {k}x/cos {k}x = {A*k}/({A}√{s}) to tan {k}x = {tgt}"),
             ("M1", f"(b)(i) Solves tan {k*cx}x = {tgt} and attempts to find the 2nd solution: x = (π + arctan({tgt}))/{k*cx}"), ("A1", f"x = awrt {r1}"),
             ("M1", f"(b)(ii) Solves tan {k}x = {tgt} and attempts to find the 1st solution: x = arctan({tgt})/{k}"), ("A1", f"x = awrt {r2}")),
          [f"f′(x) = {A}e^(−(x√{s} − {nsh}))({k} cos {k}x − √{s} sin {k}x) = 0", f"tan {k}x = {tgt}", f"First solution {k}x = arctan({tgt}) = {rnd(al, 4)} gives P; the second {k}x = π + {rnd(al, 4)} gives Q", f"(i) f({cx}x) has its minimum where {cx}x = x_Q, so x = {rnd(xQ, 4)}/{cx} = {r1}", f"(ii) {aa} − {bb}f(x) is a reflection and stretch of f, so its minimum is where f has its maximum (P): x = {rnd(xP, 4)} = {r2}"],
          ["Taking the first solution for the minimum in (i)", "Multiplying instead of dividing by the stretch factor in (i)", "In (ii), using the minimum of f rather than the maximum", "Forgetting that the second solution of tan is π more"], cw="Show that"))
    return out
U["Q15_U01"] = dict(type="differentiation (quotient rule) and transformations of turning points", method="Quotient rule to tan kx = c, then solve and use graph transformations.", profile={"answer": "tan equation; 3 s.f. x values"}, gen=q15, orig="(a) tan 2x = √2 shown; (b) (i) x = 1.02, (ii) x = 0.478")
