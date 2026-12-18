"""ExamKI shadows for EDX_9MA0_SAMPLE_01 (9MA0 specimen Paper 1), part a: Q01_U01 to Q08_U03. 3 shadows per unit."""
from common import *
import random
P = "EDX_9MA0_SAMPLE_01"
U = {}; SKIP = {}
SUP = {2: "²", 3: "³", 4: "⁴"}

def sf(v, n=3):
    s = f"{v:#.{n}g}"
    return s.rstrip('.') if 'e' not in s else s
def tm(c, v):
    """Coefficient times a variable text, never printing a coefficient 1."""
    return v if c == 1 else ("−" + v if c == -1 else f"{c}{v}")
def pl(terms):
    """terms: list of (coef, text); text '' for a constant. Returns 'ax⁴ − bx³ + c'."""
    out = ""
    for c, t in terms:
        if c == 0: continue
        body = (str(abs(c)) if t == "" else tm(abs(c), t))
        if not out: out = ("−" if c < 0 else "") + body
        else: out += (" − " if c < 0 else " + ") + body
    return out
def xp(p): return "x" + SUP.get(p, "") if p > 1 else "x"
def sgn(v, var="x"): return f"{var} − {v}" if v > 0 else f"{var} + {-v}"
def rngA(v, dp):
    """Pearson style accuracy range: unrounded value truncated to one more d.p. up to the rounded answer."""
    r = round(v, dp); t = (math.floor(v * 10**(dp + 1)) if r >= v else math.ceil(v * 10**(dp + 1))) / 10**(dp + 1)
    lo, hi = sorted([r, t]); assert lo < hi and lo - 1e-12 <= v <= hi + 1e-12
    fl = lambda z: f"{z:.{dp}f}" if abs(z - round(z, dp)) < 1e-9 else f"{z:.{dp + 1}f}"
    return f"{fl(lo)} to {fl(hi)}"
def rngS(v, n=3):
    """Same, to n s.f. (v > 0)."""
    e = math.floor(math.log10(abs(v))); dp = n - 1 - e
    return rngA(v, dp) if dp >= 0 else _rngbig(v, n, e)
def _rngbig(v, n, e):
    q = 10**(e - n + 1); r = round(v / q) * q; t = (math.floor(v / (q / 10)) if r >= v else math.ceil(v / (q / 10))) * (q / 10)
    lo, hi = sorted([r, t]); assert lo < hi and lo <= v <= hi
    return f"{int(round(lo))} to {int(round(hi))}"

# ---------------------------------------------------------------- Q01
Q01P = ((2, 3, 5), (3, 5, -4), (3, 4, 7))   # y = a x^4 + b x^3 + c with stationary point at x = p, b = -4ap/3
def q01():
    out = []
    for (a, p, c), cn in zip(Q01P, "CDE"):
        b = F(-4 * a * p, 3); assert b.denominator == 1 and b < 0 and (a, p) != (3, 2); b = int(b)
        d1 = (4 * a, 3 * b); d2 = (12 * a, 6 * b)
        assert 4 * a * p**3 + 3 * b * p**2 == 0 and all(abs(t) != 1 for t in d1 + d2)
        v2 = 12 * a * p**2 + 6 * b * p; assert v2 > 0
        y = pl([(a, "x⁴"), (b, "x³"), (c, "")]); dy = pl([(d1[0], "x³"), (d1[1], "x²")]); ddy = pl([(d2[0], "x²"), (d2[1], "x")])
        sub1 = f"{d1[0]} × {p}³ − {-d1[1]} × {p}²"; v1a, v1b = d1[0] * p**3, -d1[1] * p**2
        assert v1a - v1b == 0
        sub2 = f"{d2[0]} × {p}² − {-d2[1]} × {p}"
        out.append(sh("new polynomial", f"The curve {cn} has equation\n\ny = {y}\n\n(a) Find\n\n(i) dy/dx\n\n(ii) d²y/dx²\n\n(3)\n\n(b) Verify that {cn} has a stationary point when x = {p}\n\n(2)\n\n(c) Determine the nature of this stationary point, giving a reason for your answer.\n\n(2)",
            f"(a) dy/dx = {dy}; d²y/dx² = {ddy}; (b) dy/dx = 0 when x = {p}; (c) d²y/dx² = {v2} > 0, so a minimum",
            ms(("M1", "Differentiates to a cubic form"), ("A1", f"dy/dx = {dy}"), ("A1ft", f"d²y/dx² = {ddy} (correct second derivative for their dy/dx)"),
               ("M1", f"Substitutes x = {p} into their dy/dx: {sub1}"), ("A1", f"Shows dy/dx = {v1a} − {v1b} = 0 and states \"hence there is a stationary point\""),
               ("M1", f"Substitutes x = {p} into their d²y/dx²: {sub2}"), ("A1ft", f"d²y/dx² = {v2} > 0 and states \"hence the stationary point is a minimum\"", "Or a correct gradient test either side of the point")),
            [f"dy/dx = {dy}", f"d²y/dx² = {ddy}", f"x = {p}: dy/dx = {v1a} − {v1b} = 0, so stationary", f"x = {p}: d²y/dx² = {v2} > 0, so a minimum"],
            ["Not stating the conclusion \"hence there is a stationary point\" in (b)", "Not giving a reason (the sign of the second derivative) in (c)", "Differentiating the constant incorrectly or lowering powers wrongly"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="differentiation (stationary point and nature)", method="Differentiate twice; verify dy/dx = 0; use d²y/dx² > 0 for a minimum.", profile={"givens": "integer coefficients, quartic with negative cubic coefficient", "answer": "polynomial derivatives, minimum"}, gen=q01, orig="dy/dx = 12x³ − 24x²; d²y/dx² = 36x² − 48x; d²y/dx² = 48 > 0, minimum")

# ---------------------------------------------------------------- Q02
Q02P = ((F(27, 10), F(3, 5), F(10)), (F(21, 5), F(4, 5), F(23, 2)), (F(18, 5), F(1, 2), F(9)))
def q02():
    out = []
    for s, th, L in Q02P:
        OD = s / th; OA = L - OD; assert OA > 0 and OD.denominator in (1, 2, 4, 5, 10, 20) and OD != F(15, 2)
        ang = math.pi - float(th); area = 0.5 * float(OA)**2 * ang; assert 3 < area < 60
        rg = rngS(area, 3)
        out.append(sh("new lengths", f"The shape ABCDOA consists of a sector COD of a circle with centre O, joined to a sector AOB of a different circle, also with centre O.\n\nAOD is a straight line of length {dec(L)} cm, and B lies on the line OC. The arc CD has length {dec(s)} cm and ∠COD = {dec(th)} radians. The sector AOB is shaded.\n\n(a) Find the length of OD.\n\n(2)\n\n(b) Find the area of the shaded sector AOB.\n\n(3)",
            f"(a) OD = {dec(OD)} cm; (b) {sf(area)} cm²",
            ms(("M1", f"Uses s = rθ: {dec(s)} = r × {dec(th)}"), ("A1", f"OD = {dec(OD)} cm"),
               ("M1", f"Uses ∠AOB = π − {dec(th)} (= awrt {sf(ang, 4)}), or radius OA = {dec(L)} − {dec(OD)} = {dec(OA)} cm"),
               ("M1", f"Uses area of sector ½r²θ: ½ × {dec(OA)}² × (π − {dec(th)})"), ("A1ft", f"{sf(area)} cm² (awrt {sf(area)}; accept {rg})")),
            [f"OD = {dec(s)} ÷ {dec(th)} = {dec(OD)} cm", f"OA = {dec(L)} − {dec(OD)} = {dec(OA)} cm", f"∠AOB = π − {dec(th)}", f"Area = ½ × {dec(OA)}² × (π − {dec(th)}) = {sf(area)} cm²"],
            ["Using ∠AOB = π or the angle COD in the sector area", f"Using OD = {dec(L)} − the arc or the whole {dec(L)} cm as the radius of sector AOB", "Using the arc length formula s = ½r²θ or dividing the wrong way"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="radians (arc length and sector area)", method="s = rθ for OD; radius OA = total − OD; angle AOB = π − θ; area ½r²θ.", profile={"givens": "1 d.p. lengths, decimal angle", "working": "decimal radius", "answer": "decimal length; area to 3 s.f."}, gen=q02, orig="OD = 7.5 cm; 27.8 cm²")

# ---------------------------------------------------------------- Q03
Q03P = ((-6, 8), (12, -2), (-2, 14))   # x^2 + y^2 + p x + q y = k
def q03():
    out = []
    for p, q in Q03P:
        hx, hy = F(-p, 2), F(-q, 2); assert hx.denominator == 1 and hy.denominator == 1 and hx != 2
        hx, hy = int(hx), int(hy); m = hx * hx + hy * hy; assert m != 29 and hy != -5
        eq = f"x² + y² {'+' if p > 0 else '−'} {abs(p)}x {'+' if q > 0 else '−'} {abs(q)}y = k"
        out.append(sh("new circle", f"A circle C has equation\n\n{eq}\n\nwhere k is a constant.\n\n(a) Find the coordinates of the centre of C.\n\n(2)\n\n(b) State the range of possible values for k.\n\n(2)",
            f"(a) ({hx}, {hy}); (b) k > −{m}",
            ms(("M1", f"Attempts to complete the square: ({sgn(hx)})² + ({sgn(hy, 'y')})² = ..."), ("A1", f"Centre ({hx}, {hy})"),
               ("M1", f"Sets the right-hand side k + {('('+str(hx)+')') if hx<0 else hx}² + {('('+str(hy)+')') if hy<0 else hy}² > 0, ie k + {m} > 0"), ("A1ft", f"k > −{m}")),
            [f"({sgn(hx)})² + ({sgn(hy, 'y')})² = k + {hx * hx} + {hy * hy} = k + {m}", f"Centre ({hx}, {hy})", f"Radius² = k + {m} must be positive, so k > −{m}"],
            ["Giving the centre with the signs of the coefficients (not halved and sign changed)", f"Writing k > {m} or k ≥ −{m}", "Forgetting that the radius squared must be greater than zero"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="circles (complete the square, condition on constant)", method="Complete the square for centre; right-hand side positive gives range of k.", profile={"givens": "integer coefficients, one of each sign", "answer": "centre with a negative coordinate; k > negative integer"}, gen=q03, orig="(2, −5); k > −29")

# ---------------------------------------------------------------- Q04
Q04P = ((2, 15), (3, 20), (4, 44))   # integral from a to 2a of (t + c)/t dt = ln N
def q04():
    out = []
    for c, N in Q04P:
        k = F(N, 2**c); assert k.denominator > 1 and k != F(7, 2)
        ks = fs(k)
        out.append(sh("new constants", f"Given that a is a positive constant and\n\n∫ from a to 2a of (t + {c})/t dt = ln {N}\n\nshow that a = ln k, where k is a constant to be found.\n\n(4)",
            f"a = ln({ks}), so k = {ks}",
            ms(("M1", f"Writes (t + {c})/t = 1 + {c}/t and attempts to integrate"), ("M1", f"Integrates to t + {c} ln t (knowing ∫(1/t) dt = ln t)"),
               ("M1", f"Substitutes both limits, subtracts and sets equal to ln {N}: (2a + {c} ln 2a) − (a + {c} ln a) = ln {N}"),
               ("A1*", f"a + {c} ln 2 = ln {N}, so a = ln {N} − ln {2**c} = ln({ks}), with k = {ks}")),
            [f"(t + {c})/t = 1 + {c}/t", f"∫ = t + {c} ln t", f"[2a + {c} ln 2a] − [a + {c} ln a] = a + {c} ln 2", f"a = ln {N} − {c} ln 2 = ln {N} − ln {2**c} = ln({ks})"],
            ["Integrating 1/t as ln t but dropping the constant multiplier c", "Not combining ln 2a − ln a as ln 2", f"Writing {c} ln 2 as ln {2 * c} instead of ln {2**c}"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="integration (logarithmic, parameter in limits)", method="Divide through by t, integrate to t + c ln t, apply limits, use laws of logs.", profile={"givens": "integer constants", "answer": "non-integer fraction k"}, gen=q04, orig="a = ln(7/2)")

# ---------------------------------------------------------------- Q05
Q05P = ((3, 2, 9, -4, 2), (4, 3, 8, -9, 5), (5, 1, 15, -8, 2))   # x = p t - q, y = m t + n + r/t
def q05():
    out = []
    for p, q, m, n, r in Q05P:
        A = F(m, p); assert A.denominator == 1; A = int(A)
        pol = A * (q * 0 + 1)  # placeholder to keep A int
        # y = A(x+q) + n + r p/(x+q) = (A(x+q)^2 + n(x+q) + r p)/(x+q)
        a = 2 * A * q + n; b = A * q * q + n * q + r * p
        assert (a, b) != (-3, 1) and a * 0 == 0
        import sympy as sp
        x, t = sp.symbols('x t'); chk = sp.simplify((A * x**2 + a * x + b) / (x + q) - (m * ((x + q) / p) + n + r * p / (x + q))); assert chk == 0
        xs = f"x = {p}t {'−' if -q < 0 else '+'} {abs(q)}"; ys = f"y = {m}t {'+' if n > 0 else '−'} {abs(n)} + {r}/t"
        den = f"x + {q}"
        form = f"y = ({tm(A, 'x²')} + ax + b)/({den}), x ≠ −{q}"
        ans = f"a = {a}, b = {b}"
        num = f"{A}({den})² {'+' if n > 0 else '−'} {abs(n)}({den}) + {r * p}"
        out.append(sh("new parametric equations", f"A curve C has parametric equations\n\n{xs},   {ys},   t ≠ 0\n\nShow that the Cartesian equation of the curve C can be written in the form\n\n{form}\n\nwhere a and b are integers to be found.\n\n(3)",
            ans,
            ms(("M1", f"Attempts to substitute t = (x + {q})/{p} into y: y = {m}(x + {q})/{p} {'+' if n > 0 else '−'} {abs(n)} + {r * p}/(x + {q})"),
               ("M1", f"Attempts a single fraction with common denominator ({den}): y = ({num})/({den})"), ("A1", f"{ans} (correct answer only)")),
            [f"t = (x + {q})/{p}", f"y = {A}({den}) {'+' if n > 0 else '−'} {abs(n)} + {r * p}/({den})", f"y = ({num})/({den}) = ({tm(A, 'x²')} + {a}x + {b})/({den})".replace("+ -", "− ")],
            [f"Rearranging t wrongly (t = {p}x {'+' if q > 0 else '−'} {abs(q)})", f"Inverting {r}/t incorrectly instead of {r * p}/({den})", "Expanding the numerator with a sign slip"], cw="Show that"))
    return out
U["Q05_U01"] = dict(type="parametric equations (eliminate parameter)", method="Substitute t = (x + q)/p and write as a single fraction.", profile={"givens": "integers", "answer": "two integers"}, gen=q05, orig="a = −3, b = 1")

# ---------------------------------------------------------------- Q06 (shared data for U01 and U02)
Q06P = (("oil", "barrels", "oil", 20000, 11000, 4, 3, "the daily volume of oil V, measured in barrels, that the company will extract from this oil field"),
        ("gas", "cubic metres", "gas", 9000, 5400, 3, 2, "the daily volume of natural gas V, measured in cubic metres, that the company will extract from this gas field"),
        ("coal", "tonnes", "coal", 30000, 14000, 5, 3, "the daily mass of coal V, measured in tonnes, that the company will extract from this mine"))
def th(n): return f"{n:,}".replace(",", " ")
def q06_intro(i):
    nm, unit, what, V0, V1, T, tq, desc = Q06P[i]
    return (f"A company plans to extract {what} from {'an oil field' if nm == 'oil' else 'a gas field' if nm == 'gas' else 'a mine'}.\n\nThe model for {desc} depends upon the time, t years, after the start of {'drilling' if nm != 'coal' else 'mining'}.\n\n"
            f"The model includes the following assumptions:\n\n• The initial daily amount extracted will be {th(V0)} {unit}.\n\n• The daily amount that will be extracted exactly {T} years after the start will be {th(V1)} {unit}.\n\n• The daily amount extracted will decrease over time.\n\n")
def q06a():
    out = []
    for i, (nm, unit, what, V0, V1, T, tq, desc) in enumerate(Q06P):
        sl = F(V1 - V0, T); vq = V0 + sl * tq; assert vq.denominator == 1 and sl < 0
        vq = int(vq); v10 = V0 + sl * 10; assert v10 < 0 and vq != 10750; v10 = int(v10)
        t0 = F(V0) / -sl; assert t0 < 10
        out.append(sh("new context", q06_intro(i) + f"Model A is a linear model: V is a linear function of t whose graph is a straight line through (0, {V0}) and ({T}, {V1}).\n\n(a) (i) Use model A to estimate the daily amount of {what} that will be extracted exactly {tq} years after the start.\n\n(ii) Write down a limitation of using model A.\n\n(2)",
            f"(i) {vq} {unit}; (ii) V becomes negative for large t (eg V = {v10} when t = 10), which is impossible",
            ms(("B1", f"{vq} {unit}"), ("B1", f"A valid limitation, for example: V would become negative as t increases, which is impossible; or states that when t = 10, V = {v10} which is impossible; or the model only works for 0 ≤ t ≤ {sf(float(t0), 4)}")),
            [f"Gradient = ({V1} − {V0})/{T} = {fs(sl)}", f"V = {V0} − {-sl} t", f"t = {tq}: V = {V0} − {-sl} × {tq} = {vq} {unit}", f"t = 10: V = {v10} (negative)"],
            ["Reading the model's value at the wrong time", "Giving a limitation that is not about the model (eg the company may stop drilling)", "Saying the line is too steep without a reason"], cw="Use"))
    return out
def q06b():
    out = []
    for i, (nm, unit, what, V0, V1, T, tq, desc) in enumerate(Q06P):
        k = math.log(V1 / V0) / T; k3 = round(k, 3); assert k < 0 and k3 != -0.144
        vq = V0 * math.exp(k * tq); vq_r = V0 * math.exp(k3 * tq); N = float(f"{vq:.3g}")
        assert abs(vq_r - vq) / vq < 0.01
        rg0 = rngS(vq, 3); lo, hi = [float(z) for z in rg0.split(" to ")]
        lo = min(lo, math.floor(vq_r / 10) * 10); hi = max(hi, math.ceil(vq_r / 10) * 10); assert lo < hi
        rg = f"{int(lo)} to {int(hi)}"; N2 = float(f"{vq_r:.3g}")
        ks = f"{k3:.3f}".replace("-", "−")
        ratio = fs(F(V1, V0))
        out.append(sh("new context", q06_intro(i) + f"(b) (i) Using an exponential model and the information given in the question, find a possible equation for the model.\n\n(ii) Using your answer to (b)(i), estimate the daily amount of {what} that will be extracted exactly {tq} years after the start.\n\n(5)",
            f"(i) V = {V0}e^({ks}t); (ii) {int(N)} {unit} (3 s.f.)",
            ms(("M1", "Suggests a suitable exponential model, for example V = Ae^(kt) or V = Ar^t"), ("dM1", f"Uses (0, {V0}) and ({T}, {V1}): {V1} = {V0}e^({T}k)"),
               ("M1", f"Correct method to find all constants: k = (1/{T}) ln({ratio}) = awrt {ks}"), ("A1", f"V = {V0}e^({ks}t) (or equivalent, eg V = {V0}e^((1/{T})ln({ratio})t) or V = {V0} × r^t)"),
               ("B1ft", f"Uses their model with t = {tq}: V = awrt {int(N)} {unit} (accept {rg}, which covers using k to 3 d.p.)")),
            [f"V = Ae^(kt) with A = {V0}", f"{V1} = {V0}e^({T}k), so e^({T}k) = {ratio}", f"k = (1/{T}) ln({ratio}) = {ks}", f"t = {tq}: V = {V0}e^({ks} × {tq}) = {int(N)} {unit}"],
            ["Forgetting the initial value gives A", "Taking the logarithm of the wrong ratio, or giving a positive k for a decreasing model", "Using the rounded k and quoting an estimate that is not close to the exact value"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="modelling (linear model and limitation)", method="Linear interpolation from two points; limitation: negative values.", profile={"givens": "integers, 5-digit volumes", "answer": "integer estimate; negative-value limitation"}, gen=q06a, orig="10750 barrels; model gives negative volume for large t")
U["Q06_U02"] = dict(type="modelling (exponential model)", method="V = Ae^(kt); use both points to find k; estimate at a new time.", profile={"givens": "integers", "working": "ln of a ratio", "answer": "equation with k to 3 d.p.; estimate to 3 s.f."}, gen=q06b, orig="V = 16000e^(−0.144t); 10400 barrels")

# ---------------------------------------------------------------- Q07
def _q07_search():
    rnd = random.Random(11); res = []; seen = set(); sq = lambda n: math.isqrt(n)**2 == n
    cand = []
    for a1 in range(1, 5):
        for a2 in range(1, 5):
            for a3 in range(1, 4):
                for b1 in (-3, -2, -1, 1, 2, 3, 4):
                    for b2 in range(-9, -3):
                        for b3 in range(1, 5):
                            AB = (a1, a2, a3); BC = (b1, b2, b3); AC = tuple(u + v for u, v in zip(AB, BC))
                            n1, n2, n3 = (sum(z * z for z in w) for w in (AB, AC, BC))
                            if any(sq(n) for n in (n1, n2, n3)) or AB == (2, 3, 1): continue
                            dot = sum(u * v for u, v in zip(AB, AC)); ang = math.degrees(math.acos(dot / math.sqrt(n1 * n2)))
                            fr = (ang * 10) % 1
                            if 100 < ang < 125 and 0.2 < fr < 0.8 and n2 > 0: cand.append((AB, BC, ang))
    rnd.shuffle(cand)
    for AB, BC, ang in cand:
        key = round(ang, 1)
        if key in seen or abs(ang - 105.9) < 1 or any(AB == r[0] for r in res): continue
        seen.add(key); res.append((AB, BC, ang))
        if len(res) == 3: break
    assert len(res) == 3
    return res
Q07P = _q07_search()
def vec(v):
    out = ""
    for c, s in zip(v, "ijk"):
        if c == 0: continue
        body = s if abs(c) == 1 else f"{abs(c)}{s}"
        out += (("−" if c < 0 else "") + body) if not out else (" − " if c < 0 else " + ") + body
    return out
def q07():
    out = []
    for AB, BC, ang in Q07P:
        AC = tuple(u + v for u, v in zip(AB, BC)); n1, n2, n3 = (sum(z * z for z in w) for w in (AB, AC, BC)); assert n1 + n2 - n3 < 0
        cosv = (n1 + n2 - n3) / (2 * math.sqrt(n1 * n2)); assert abs(math.degrees(math.acos(cosv)) - ang) < 1e-9
        a1 = round(ang, 1); assert abs(a1 - ang) > 0.02
        out.append(sh("new vectors", f"The triangle ABC has AB→ = {vec(AB)} and BC→ = {vec(BC)}.\n\nShow that ∠BAC = {a1}° to one decimal place.\n\n(5)",
            f"∠BAC = {a1}°",
            ms(("M1", f"Attempts AC→ = AB→ + BC→ = {vec(AC)}"), ("M1", "Attempts to find any one length using 3-D Pythagoras"),
               ("A1ft", f"Finds all three lengths: AB = √{n1}, AC = √{n2}, BC = √{n3}"),
               ("M1", f"Attempts cos BAC = (AB² + AC² − BC²)/(2 × AB × AC) = ({n1} + {n2} − {n3})/(2√{n1}√{n2}), or uses the scalar product of AB→ and AC→"),
               ("A1*", f"∠BAC = {a1}° (shown from correct working)")),
            [f"AC→ = AB→ + BC→ = {vec(AC)}", f"AB² = {n1}, AC² = {n2}, BC² = {n3}", f"cos BAC = ({n1} + {n2} − {n3})/(2√{n1}√{n2}) = {sf(cosv, 4)}", f"∠BAC = {a1}° (1 d.p.)"],
            ["Using AB→ and BC→ in the scalar product, which gives the exterior angle", "Finding the angle at B instead of A", "Rounding the lengths or cosine too early so the answer is not 1 d.p. accurate"], cw="Show that"))
    return out
U["Q07_U01"] = dict(type="vectors (angle in a triangle)", method="AC = AB + BC; three lengths; cosine rule for angle BAC.", profile={"givens": "integer components, one negative j component", "working": "surd lengths", "answer": "obtuse angle to 1 d.p."}, gen=q07, orig="105.9°")

# ---------------------------------------------------------------- Q08
Q08P = ((2, 3, 1, 20, 4, 4.5, 4.5), (4, 3, 3, 40, 3.5, 3.6, 3.6), (5, 8, 2, 55, 5, 5.5, 5.5))   # f = ln(ax-b) + c x^2 - d
def f8(p, x): a, b, c, d = p[:4]; return math.log(a * x - b) + c * x * x - d
def fp8(p, x): a, b, c, d = p[:4]; return a / (a * x - b) + 2 * c * x
def fstr(p):
    a, b, c, d = p[:4]; return f"ln({a}x − {b}) + {tm(c, 'x²')} − {d}"
def dom(p): a, b = p[:2]; return dec(F(b, a))
def x1_8(p):
    x0 = p[6]; fa = float(sf(f8(p, x0), 4)); fb = float(sf(fp8(p, x0), 4)); return x0 - fa / fb, fa, fb
def q08a():
    out = []
    for p in Q08P:
        lo, hi = p[4], p[5]; flo, fhi = f8(p, lo), f8(p, hi); assert flo < 0 < fhi and lo > F(p[1], p[0])
        s1 = lambda v: f"{float(f'{v:.1g}'):g}".replace("-", "−")
        out.append(sh("new function", f"f(x) = {fstr(p)},   x > {dom(p)}\n\n(a) Show that f(x) = 0 has a root α in the interval [{dec(lo)}, {dec(hi)}]\n\n(2)", f"f({dec(lo)}) = {sf(flo, 2)}, f({dec(hi)}) = {sf(fhi, 2)}: sign change, so a root in the interval".replace("-", "−"),
            ms(("M1", f"f({dec(lo)}) = {sf(flo, 2)} and f({dec(hi)}) = {sf(fhi, 2)}, with at least one correct to 1 s.f.".replace("-", "−")), ("A1*", f"Both correct to 1 s.f. ({s1(flo)} and {s1(fhi)}) with a reason (change of sign, f continuous) and a conclusion (root in the interval)")),
            [f"f({dec(lo)}) = ln({p[0]} × {dec(lo)} − {p[1]}) + {p[2]} × {dec(lo)}² − {p[3]} = {sf(flo, 3)}".replace("-", "−"), f"f({dec(hi)}) = {sf(fhi, 3)}", "f is continuous and changes sign, so there is a root in [" + f"{dec(lo)}, {dec(hi)}]"],
            ["Checking only one end of the interval", "Not stating that f is continuous or that the sign changes", "Calculator in degrees (ln is unaffected, but squares slip) or a wrong evaluation of the ln term"], cw="Show that"))
    return out
def q08b():
    out = []
    for p in Q08P:
        x0 = p[6]; x1, fa, fb = x1_8(p); assert fa > 0 and fb > 0 and x1 < x0; x1s = sf(x1, 3)
        assert abs(x1 * 100 - round(x1 * 100)) > 0.1 or True
        assert abs((x1 * 100) % 1 - 0.5) > 0.05 and abs(float(x1s) - x1) < 0.005 + 1e-9
        out.append(sh("new function", f"f(x) = {fstr(p)},   x > {dom(p)}\n\nA student takes {dec(x0)} as the first approximation to a root α of f(x) = 0\n\nGiven f({dec(x0)}) = {sf(fa, 4)} and f′({dec(x0)}) = {sf(fb, 4)} to 4 significant figures,\n\n(b) apply the Newton-Raphson procedure once to obtain a second approximation for α, giving your answer to 3 significant figures.\n\n(2)",
            f"x₁ = {x1s}",
            ms(("M1", f"Attempts x₁ = x₀ − f(x₀)/f′(x₀) evidenced by x₁ = {dec(x0)} − {sf(fa, 4)}/{sf(fb, 4)}"), ("A1", f"x₁ = {x1s} (correct answer only)")),
            [f"x₁ = {dec(x0)} − {sf(fa, 4)}/{sf(fb, 4)}", f"= {sf(x1, 5)}...", f"x₁ = {x1s} (3 s.f.)"],
            ["Adding f/f′ instead of subtracting", "Using f(x)/f′(x) with the two values swapped", "Rounding to 3 decimal places or 2 s.f. instead of 3 s.f."], cw="Apply"))
    return out
def q08c():
    out = []
    for p in Q08P:
        a, b, c, d = p[:4]; dp = f"{a}/({a}x − {b}) + {tm(2 * c, 'x')}"
        out.append(sh("new function", f"f(x) = {fstr(p)},   x > {dom(p)}\n\nGiven that f(x) = 0 has a root α,\n\n(c) show that α is the only root of f(x) = 0\n\n(2)",
            f"f′(x) = {dp} > 0 for x > {dom(p)}, so f is increasing with no turning points, hence only one root",
            ms(("M1", f"A valid attempt to show there is only one root, eg f′(x) = {dp} and shows f′(x) > 0 for all x > {dom(p)} (no turning points); or sketches y = ln({a}x − {b}) and y = {d} − {tm(c, 'x²')} on the same axes (the first increases from −∞ for x > {dom(p)}, the second decreases for x > 0)"),
               ("A1", "Correct conclusion: f is strictly increasing (or the graphs meet in just one place), so f(x) = 0 has just one root")),
            [f"f′(x) = {dp}", f"For x > {dom(p)} both terms are positive, so f′(x) > 0", "f is strictly increasing so it crosses the x-axis only once; α is the only root"],
            ["Showing only that there is a root in an interval", "Checking the sign of f′ at one value rather than for all x in the domain", "Sketching the two graphs without stating that they meet just once"], cw="Show that"))
    return out
U["Q08_U01"] = dict(type="numerical methods (change of sign)", method="Evaluate f at both ends; sign change and continuity.", profile={"givens": "ln plus quadratic, 1 d.p. interval", "answer": "values to 1 s.f. with conclusion"}, gen=q08a, orig="f(3.5) = −4.8, f(4) = 3.1; root in [3.5, 4]")
U["Q08_U02"] = dict(type="numerical methods (Newton-Raphson)", method="x₁ = x₀ − f(x₀)/f′(x₀), 3 s.f.", profile={"givens": "4 s.f. function and derivative values", "answer": "3 s.f. decimal"}, gen=q08b, orig="3.81")
U["Q08_U03"] = dict(type="numerical methods (uniqueness of root)", method="Show f has no turning points (or sketch two graphs meeting once).", profile={"answer": "reasoned conclusion"}, gen=q08c, orig="y = ln(2x − 5) meets y = 30 − 2x² once, so only one root")
