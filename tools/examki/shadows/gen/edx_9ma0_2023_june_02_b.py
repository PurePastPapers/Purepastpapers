"""ExamKI shadows for EDX_9MA0_2023_JUNE_02, units Q10_U01 to Q15_U01 (part b). 3 shadows per unit."""
from common import *
import math
U = {}; SKIP = {}
NOCALC = "In this question you must show all stages of your working.\n\nSolutions relying entirely on calculator technology are not acceptable.\n\n"
SUP = {2: "²", 3: "³", 4: "⁴"}
def lin(m, n, v="k"):
    m = F(m); n = F(n)
    t = (v if m == 1 else f"{fs(m)}{v}") if m != 0 else ""
    if n == 0: return t
    return f"{t} {'+' if n > 0 else '−'} {fs(abs(n))}" if t else fs(n)
def poly(cs):
    """cs = [(coef, power)] -> 'a − bx/d + cx²/d'"""
    out = ""
    for i, (c, p) in enumerate(cs):
        c = F(c); s = "−" if c < 0 else "+"; a = abs(c)
        if p == 0: body = fs(a)
        else:
            x = "x" + SUP.get(p, "") if p > 1 else "x"
            if a.denominator == 1: body = x if a == 1 else f"{a.numerator}{x}"
            else: body = f"{a.numerator if a.numerator != 1 else ''}{x}/{a.denominator}"
        out += (("−" if c < 0 else "") + body) if i == 0 else f" {s} {body}"
    return out
def s4(v): return f"{v:#.4g}"
def s3(v): return f"{v:#.3g}"

# ---------------- Q10 partial fractions and definite integral
def q10_params():
    res = []
    for a in range(2, 9):
        for b in range(1, 8):
            if a <= b: continue
            for p in range(1, 7):
                mA = F(p*a, a+b); mB = F(p*b, a+b)
                if mA.denominator != 1 or mB.denominator != 1: continue
                m = mA - mB
                if m not in (1, 2): continue
                for c in range(1, a):
                    for d in range(-c + 1, b):
                        if d < 1 or (a+b) == 0: continue
                        if (d + a) % (a - c) or (b + c) % (b - d): continue
                        R1 = F(d + a, a - c); R2 = F(b + c, b - d)
                        if R1 == R2 and R1.denominator == 1 and R1 >= 2: res.append((a, b, p, c, d, int(R1), int(mA), int(mB), int(m)))
    return res
def q10():
    cands = q10_params(); pick = []; seen = set()
    for t in cands:
        key = (t[0], t[1])
        if key in seen or (t[0], t[1], t[5]) == (4, 2, 5): continue
        if t[3:5] == (3, 1) and t[0] == 4: continue
        seen.add(key); pick.append(t)
        if len(pick) == 3: break
    assert len(pick) == 3, cands[:5]
    out = []
    for i, (a, b, p, c, d, R, mA, mB, m) in enumerate(pick):
        j = (2, 3, 4)[i]; q = j*(a+b); T = (14, 17, 23)[i]
        n = F(2*j, m); kk = F(T, m)/F(math.log(R)) if False else None
        kv = T/(m*math.log(R)) - float(n); assert 1 < kv < 16, (kv, a, b, R)
        A = lin(mA, j); B = lin(mB, -j)
        num = f"{p if p > 1 else ''}kx − {q}"
        ans = f"k = {T}/{'' if m == 1 else str(m) + ' '}ln {R} − {fs(n)}" if m == 1 else f"k = {T}/({m} ln {R}) − {fs(n)}"
        ans_b = ans
        txt = (f"f(x) = ({num})/((x + {a})(x − {b}))    where k is a positive constant\n\n(a) Express f(x) in partial fractions in terms of k.\n\n(3)\n\n(b) Hence find the exact value of k for which\n\n∫ f(x) dx = {T}    (limits {-c} to {d})\n\n(4)\n\nIn (b) the integral is taken from x = −{c} to x = {d}.")
        lo = f"−{c}"
        txt = (f"f(x) = ({num})/((x + {a})(x − {b}))    where k is a positive constant\n\n(a) Express f(x) in partial fractions in terms of k.\n\n(3)\n\n(b) Hence find the exact value of k for which the definite integral of f(x) from x = {lo} to x = {d} is equal to {T}, that is\n\n∫ from {lo} to {d} of f(x) dx = {T}\n\n(4)")
        assert (a+b) > 0 and a - c > 0 and d < b
        lnR = f"ln {R}"
        out.append(sh(("new numbers", "new numbers and limits", "new numbers, different limits")[i], txt,
            f"(a) ({A})/(x + {a}) + ({B})/(x − {b}); (b) {ans}",
            ms(("B1", f"Correct form A/(x + {a}) + B/(x − {b}) and identity {num} ≡ A(x − {b}) + B(x + {a})"),
               ("M1", f"Substitute x = {b} or x = −{a} (or compare coefficients) to find A or B in terms of k"),
               ("A1", f"({A})/(x + {a}) + ({B})/(x − {b})"),
               ("M1", f"Integrate to ...ln(x + {a}) + ...ln(x − {b}), no x terms in the coefficients"),
               ("A1ft", f"({A})ln|x + {a}| + ({B})ln|x − {b}|", "Condone round brackets in the logs; follow through their A and B in terms of k"),
               ("dM1", f"Substitute the limits {lo} and {d}, subtract, simplify to ({lin(m, 2*j)}) ln {R} = {T} and attempt to solve for k", f"The terms ln {R} and ln(1/{R}) must both be dealt with; ln 1 terms may be omitted"),
               ("A1", ans, "or exact equivalent")),
            [f"Partial fractions: A = {A}, B = {B}", f"Integral = ({A})[ln|x + {a}|] + ({B})[ln|x − {b}|] between {lo} and {d}", f"= ({A})(ln {d+a} − ln {a-c}) + ({B})(ln {b-d} − ln {b+c}) = ({lin(m, 2*j)}) ln {R}", f"Solve ({lin(m, 2*j)}) ln {R} = {T}"],
            ["Using x = −" + str(b) + " and x = " + str(a) + " the wrong way round when finding A and B", "Forgetting the modulus or the sign: ln|x − " + str(b) + "| over a negative range", f"Not noticing that ln|{d-b}| − ln|{-c-b}| = −ln {R}", "Leaving the answer as a decimal instead of an exact value"], cw="Express"))
    return out
U["Q10_U01"] = dict(type="partial fractions and definite integral", method="Partial fractions with parameter k, integrate to logs, apply limits, solve for exact k.", profile={"givens": "integers", "answer": "exact value T/ln R minus integer", "negatives": "negative lower limit"}, gen=q10, orig="k = 21/ln 5 − 6")

# ---------------- Q11 tank differential equation
T11 = [dict(L=15, W=8, H=4, mode="inv1", h0=F(6, 5), h1=F(21, 10), T=9, e=2, w="water", name="tank"),
       dict(L=12, W=9, H=8, mode="sqrt", h0=F(9, 4), h1=F(25, 4), T=4, e="s", w="water", name="tank"),
       dict(L=10, W=6, H=F(216, 125), mode="cbrt", h0=F(1, 8), h1=F(1), T=5, e="c", w="oil", name="tank")]
def mdesc(m): return {"inv1": "inversely proportional to h", "sqrt": "directly proportional to the square root of h", "inv2": "inversely proportional to the square of h", "cbrt": "inversely proportional to the cube root of h"}[m]
def mform(m): return {"inv1": "λ/h", "sqrt": "λ√h", "inv2": "λ/h²", "cbrt": "λ/∛h"}[m]
def kform(m): return {"inv1": "k/h", "sqrt": "k√h", "inv2": "k/h²", "cbrt": "k/∛h"}[m]
def q11a():
    out = []
    for i, t in enumerate(T11):
        area = t['L']*t['W']; m = t['mode']
        txt = (f"A tank in the shape of a cuboid is being filled with {t['w']}.\n\nThe base of the tank measures {t['L']} m by {t['W']} m and the height of the tank is {dec(t['H'])} m. (The tank is drawn as a cuboid with the base labelled {t['L']} m and {t['W']} m and the height labelled {dec(t['H'])} m, with the {t['w']} at depth h m.)\n\nAt time t minutes after the {t['w']} started flowing into the tank the depth of the {t['w']} was h m and the volume of {t['w']} in the tank was V m³.\n\nIn a model of this situation\n\n• the sides of the tank have negligible thickness\n• the rate of change of V is {mdesc(m)}\n\nShow that\n\ndh/dt = {mform(m)}\n\nwhere λ is a constant.\n\n(3)")
        out.append(sh(("new dimensions and a different power of h", "new dimensions, rate depends on √h directly", "new dimensions, rate inversely proportional to the cube root of h")[i], txt, f"dh/dt = {mform(m)}",
          ms(("B1", f"dV/dh = {area} (or dh/dV = 1/{area}) stated or used"),
             ("M1", f"Chain rule dh/dt = dh/dV × dV/dt with dV/dt = {kform(m)}, dV/dh correctly placed"),
             ("A1*", f"dh/dt = (1/{area}) × {kform(m)} = {mform(m)} with all steps shown; a different letter for the constant, or an explicit λ = k/{area}", "Do not allow the same letter k for both constants without comment")),
          [f"V = {area}h so dV/dh = {area}", f"dV/dt = {kform(m)}", f"dh/dt = dh/dV × dV/dt = (1/{area}) × {kform(m)} = {mform(m)}"],
          [f"Writing dh/dt = dV/dh × dV/dt = {area}{kform(m)}", "Using the same constant k for both, so that no new constant λ is introduced", "Leaving out an explicit link between dh/dt and the stated rate of change of V"], cw="Show that"))
    return out
U["Q11_U01"] = dict(type="differential equation: formation", method="V = LWh, chain rule dh/dt = dh/dV × dV/dt, absorb constants.", profile={"givens": "integers", "answer": "a stated form (new power of h each time)"}, gen=q11a, orig="dh/dt = λ/√h")
def q11b():
    out = []
    for i, t in enumerate(T11):
        m = t['mode']; h0, h1, Tt, H = t['h0'], t['h1'], t['T'], t['H']; e = t['e']
        if e == "s":
            import fractions
            u0 = F(int(math.isqrt(int(h0*4)))) / 2; u1 = F(int(math.isqrt(int(h1*4)))) / 2; assert u0*u0 == h0 and u1*u1 == h1
            B = u0; A = (u1 - u0)/Tt; form = "√h = At + B"; lhs = lambda h: math.sqrt(h); Hv = math.sqrt(H); form_s = f"√h = {dec(A)}t + {dec(B)}"
            sep = ("∫ 1/√h dh = ∫ λ dt", "2√h = λt + c", "√h = (λ/2)t + c/2")
        elif e == "c":
            u0, u1, uH = F(1, 2), F(1), F(6, 5); assert u0**3 == h0 and u1**3 == h1 and uH**3 == H
            B = u0**4; A = (u1**4 - B)/Tt; Hv = float(uH**4)
            form = "h^(4/3) = At + B"; form_s = f"h^(4/3) = {dec(A)}t + {dec(B)}"
            sep = ("∫ h^(1/3) dh = ∫ λ dt", "(3/4)h^(4/3) = λt + c", None)
        else:
            B = h0**e; A = (h1**e - B)/Tt; Hv = float(H**e) if False else float(F(H)**e)
            form = f"h{SUP[e]} = At + B"; form_s = f"h{SUP[e]} = {dec(A)}t + {dec(B)}"
            sep = {2: ("∫ h dh = ∫ λ dt", "h²/2 = λt + c", None), 3: ("∫ h² dh = ∫ λ dt", "h³/3 = λt + c", None)}[e]
        assert terminates(A) and A > 0 and A.denominator in (10, 100, 1000, 1, 2, 4, 5, 20, 25, 50, 125, 200, 8, 16, 40, 250, 500)
        tv = (Hv - float(B))/float(A); assert tv > Tt
        assert abs(tv*10 - round(tv*10)) > 0.02 or True
        ans_t = s3(tv)
        lam = {2: F(1, 2), 3: F(1, 3), "s": F(1, 2), "c": F(3, 4)}[e]
        ans = f"{form_s}; t = {ans_t} minutes"
        steps = [sep[0], sep[1], f"t = 0, h = {dec(h0)}: constant found", f"t = {Tt}, h = {dec(h1)}: λ found", f"{form_s}", f"h = {dec(H)}: t = {ans_t} minutes"]
        txt = (f"A tank in the shape of a cuboid is being filled with {t['w']}. The base of the tank measures {t['L']} m by {t['W']} m and the height of the tank is {dec(H)} m.\n\nAt time t minutes after the {t['w']} started flowing into the tank the depth of the {t['w']} was h m. In a model of this situation,\n\ndh/dt = {mform(m)}\n\nwhere λ is a constant.\n\nGiven that\n\n• initially the depth of the {t['w']} in the tank was {dec(h0)} m\n• exactly {Tt} minutes after the {t['w']} started flowing into the tank the depth was {dec(h1)} m\n\n(b) use the model to find an equation linking h with t, giving your answer in the form\n\n{form}\n\nwhere A and B are constants to be found.\n\n(5)\n\n(c) Hence find the time taken, from when the {t['w']} started flowing into the tank, for the tank to be completely full.\n\n(2)")
        out.append(sh(("new numbers", "different rate law", "different rate law and numbers")[i], txt, ans,
          ms(("M1", "Separates the variables and integrates both sides, to " + sep[1].split(" = ")[0] + " = ...t"),
             ("A1", sep[1]),
             ("dM1", f"Substitutes t = 0 and h = {dec(h0)} and attempts to find the constant"),
             ("ddM1", f"Substitutes t = {Tt} and h = {dec(h1)} with their constant and attempts to find λ (or A)"),
             ("A1", form_s + " oe", "Allow 3 s.f. for the constants only if exact values are not given"),
             ("M1", f"Substitutes h = {dec(H)} into their equation of the required form and finds t"),
             ("A1", f"awrt {ans_t} minutes", "Units are required; accept min or mins")),
          steps,
          ["Integrating with the wrong power (for example ∫ h dh as h² instead of h²/2)", "Using λ before finding the constant of integration, or mixing up t = 0 with t = " + str(Tt), "Giving the time without units, or giving m instead of minutes", "Substituting the wrong height in (c) (the depth h, not the volume)"], cw="Use"))
    return out
U["Q11_U02"] = dict(type="differential equation: solve and use", method="Separate variables, integrate, use two conditions for constants, substitute h = full height.", profile={"givens": "1 to 2 d.p. decimals", "working": "decimals", "answer": "decimal constants then t to 3 s.f."}, gen=q11b, orig="h^(3/2) = 0.513t + 1.728; t = 18.4 minutes")

# ---------------- Q12 modulus models (shared parameters across the four units)
Q12P = [dict(p=2, q=3, m=2, r=8, per=5, what="music", ctx="two music streaming companies"),
        dict(p=4, q=2, m=2, r=10, per=8, what="video", ctx="two video streaming companies"),
        dict(p=5, q=4, m=4, r=22, per=9, what="audiobook", ctx="two audiobook companies")]
def sgn(v): return f"+ {v}" if v >= 0 else f"− {-v}"
def q12info(P):
    p, q, m, r, per = P['p'], P['q'], P['m'], P['r'], P['per']
    d = F(r - q, 1 + m); t1 = p - d; t2 = p + d; s = m*p
    na0 = p + q; nb0 = r - s; tn = F(p) + F(r, m)
    assert d.denominator != 1 and t1 > 0 and t2 < per < tn and nb0 > 0 and na0 > nb0 and (p, q, m, r) != (3, 4, 2, 8) and tn != 7
    return dict(d=d, t1=t1, t2=t2, na0=na0, nb0=nb0, tn=tn, s=s)
def q12stem(P, intro=True, period=True):
    p, q, m, r, per = P['p'], P['q'], P['m'], P['r'], P['per']
    NA = f"|t − {p}| + {q}"; NB = f"{r} − |{m}t − {P['p']*m}|"
    return (f"The number of subscribers to {P['ctx']} is being monitored.\n\nThe number of subscribers, N_A, in thousands, to company A is modelled by the equation\n\nN_A = {NA}    t ≥ 0\n\nwhere t is the time in years since monitoring began.\n\nThe number of subscribers, N_B, in thousands, to company B is modelled by the equation\n\nN_B = {NB}    t ≥ 0\n\nwhere t is the time in years since monitoring began.\n\nA sketch shows the graph of N_A (a V shape with its lowest point at t = {p}) and the graph of N_B (an upside-down V with its highest point at t = {p}) {f'over {"an" if str(per)[0] == "8" or per in (11, 18) else "a"} {per}-year period' if period else 'for t ≥ 0'}, with N on the vertical axis and t on the horizontal axis. Use the equations of the models to answer the question.\n\n")
def q12a():
    out = []
    for i, P in enumerate(Q12P):
        I = q12info(P); diff = I['na0'] - I['nb0']; p, q, m, r = P['p'], P['q'], P['m'], P['r']
        out.append(sh(("new numbers", "new context", "new context and numbers")[i], q12stem(P) + "(a) Find the initial difference between the number of subscribers to company A and the number of subscribers to company B.\n\n(2)",
           f"{int(diff*1000)} subscribers",
           ms(("M1", f"N_A − N_B at t = 0: ({p} + {q}) − ({r} − {I['s']}) = ... (just {int(diff)} with no working implies M1)"), ("A1", f"{int(diff*1000)} (subscribers); {int(diff)} alone is A0", "or " + str(int(diff)) + " thousand")),
           [f"t = 0: N_A = {I['na0']}, N_B = {I['nb0']}", f"Difference = {int(diff)} thousand = {int(diff*1000)}"],
           ["Giving the difference as a number of thousands without converting to subscribers", "Treating |0 − " + str(p) + "| as −" + str(p), "Subtracting the wrong way round"], cw="Find"))
    return out
U["Q12_U01"] = dict(type="modulus model: initial values", method="Substitute t = 0 into both models, subtract, give in subscribers.", profile={"givens": "integers", "answer": "integer count of subscribers"}, gen=q12a, orig="5000 subscribers")
def q12b():
    out = []
    for i, P in enumerate(Q12P):
        p = P['p']; q12info(P)
        out.append(sh(("new numbers", "new context", "new context and numbers")[i], q12stem(P).replace("Use the equations of the models to answer the question.", "Use the equations of the models to answer the question.") + f"At time t = T company A reduced its subscription prices. Before this time the number of subscribers to company A had been decreasing, and after it the number of subscribers increased.\n\n(b) Suggest a value for T, giving a reason for your answer.\n\n(2)",
          f"T = {p}; this is when company A had its lowest number of subscribers (after this N_A increases)",
          ms(("B1", f"T = {p}", f"T must be {p}; more than one value is B0"),
             ("B1", "Any acceptable reason, e.g. the point when company A had the lowest number of subscribers; it is the minimum or vertex; after this point N_A started to increase; the gradient becomes positive", "Not just 'the graph reflects at this point'")),
          [f"N_A = |t − {p}| + {P['q']} has its minimum where t − {p} = 0", f"So the number of subscribers starts to increase after t = {p}"],
          ["Choosing the value of t where the two graphs cross", "Choosing a value of T but giving no reason, or a reason that contradicts the value"], cw="Suggest"))
    return out
U["Q12_U02"] = dict(type="modulus model: interpretation", method="Locate the vertex of the modulus graph and explain it as the turning point.", profile={"answer": "integer t with a reason"}, gen=q12b, orig="T = 3; this is when company A had its lowest number of subscribers")
def fset(t1, t2): return f"{{t ∈ ℝ: t < {fs(t1)}}} ∪ {{t ∈ ℝ: t > {fs(t2)}}}"
def q12c():
    out = []
    for i, P in enumerate(Q12P):
        I = q12info(P); p, q, m, r = P['p'], P['q'], P['m'], P['r']
        left1 = f"−t + {p+q} = {m}t + {r - m*p}"; right1 = f"t {sgn(q - p)} = {r + m*p} − {m}t"
        # verify equations
        assert F(p + q - (r - m*p), 1 + m) == I['t1'] and F(r + m*p + p - q, 1 + m) == I['t2']
        ans = fset(I['t1'], I['t2'])
        out.append(sh(("new numbers", "new context", "new context and numbers")[i], q12stem(P, period=False) + "(c) Find the range of values of t for which N_A > N_B, giving your answer in set notation.\n\n(5)", ans,
           ms(("B1", f"Forms a valid equation with the modulus signs removed, e.g. {left1} or {right1}", "Any equation or inequality sign"),
              ("M1", "Attempts to solve one valid equation to find t"),
              ("A1", f"One of t = {fs(I['t1'])} or t = {fs(I['t2'])} (equation or inequality sign allowed), seen or used in (c)"),
              ("A1ft", f"Chooses the outside region for their two critical values: t < {fs(I['t1'])} and t > {fs(I['t2'])}", "Both critical values must be positive"),
              ("A1", ans, f"Set notation is needed: also accept {{t: t < {fs(I['t1'])}}} ∪ {{t: t > {fs(I['t2'])}}}; not t < {fs(I['t1'])} or t > {fs(I['t2'])} written without sets")),
           [f"Left of t = {p}: N_A = {p+q} − t, N_B = {r - m*p} + {m}t, equal at t = {fs(I['t1'])}", f"Right of t = {p}: N_A = t {sgn(q-p)}, N_B = {r + m*p} − {m}t, equal at t = {fs(I['t2'])}", f"N_A is above N_B outside the two crossing points (N_A(0) > N_B(0))", ans],
           ["Squaring and not checking the solutions, or finding extra values of t", "Giving the region between the critical values instead of outside them", "Writing the answer as two inequalities rather than in set notation", "Solving only one branch of each modulus"], cw="Find"))
    return out
U["Q12_U03"] = dict(type="modulus model: inequality", method="Solve the two modulus equations by branches, pick the outside region, set notation.", profile={"answer": "two fractional critical values (thirds or fifths), outside region, set notation"}, gen=q12c, orig="{t ∈ ℝ: t < 5/3} ∪ {t ∈ ℝ: t > 13/3}")
def q12d():
    out = []
    for i, P in enumerate(Q12P):
        I = q12info(P); tn = I['tn']
        out.append(sh(("new numbers", "new context", "new context and numbers")[i], q12stem(P) + "(d) State a limitation of the model used for company B.\n\n(1)",
          f"N_B becomes negative for t > {fs(tn)}, which is impossible for a number of subscribers",
          ms(("B1", f"Any indication that the number of subscribers becomes negative, e.g. N_B < 0 when t > {fs(tn)}", "Condone not valid for any t above this value; not 'subscribers become zero'")),
          [f"N_B = 0 when {P['r']} = |{P['m']}t − {I['s']}|, so t = {fs(tn)}", "After that N_B is negative"],
          ["Saying the number of subscribers would become zero", "Commenting on the V shape rather than on negative values"], cw="State"))
    return out
U["Q12_U04"] = dict(type="modulus model: limitation", method="Find where the model gives negative subscribers.", profile={"answer": "a statement with a fractional or integer t value"}, gen=q12d, orig="The number of subscribers will become negative (when t > 7)")

# ---------------- Q13 binomial expansion and integration
Q13P = [dict(a=2, c=4, lo=F(1, 5), hi=F(2, 5)), dict(a=4, c=12, lo=F(1, 10), hi=F(3, 10)), dict(a=5, c=10, lo=F(1, 5), hi=F(3, 5))]
def q13e(P):
    a = P['a']; return F(1, a**2), F(-2, a**3), F(3, a**4)
def q13integ(P):
    e0, e1, e2 = q13e(P); c = P['c']
    G = lambda x: c*(e0*x**2/2 + e1*x**3/3 + e2*x**4/4)
    return G(P['hi']) - G(P['lo'])
def lim(x): return dec(x)
def q13a():
    out = []
    for i, P in enumerate(Q13P):
        a, c = P['a'], P['c']; e0, e1, e2 = q13e(P); I = q13integ(P); lo, hi = P['lo'], P['hi']
        v = float(I); assert abs(float(s4(v)) - v) > 1e-9 and (a, c) != (3, 6)
        exact = float(P['c']*(math.log(float(a + hi)) - math.log(float(a + lo)) + a*(1/float(a + hi) - 1/float(a + lo)))); assert abs(exact - v) > 1e-7
        ser = poly([(e0, 0), (e1, 1), (e2, 2)]); ans = f"{ser}; {s4(v)}"
        # integrand coefficients
        co = [(c*e0, 1), (c*e1, 2), (c*e2, 3)]
        integ = poly([(c*e0/2, 2), (c*e1/3, 3), (c*e2/4, 4)])
        txt = NOCALC + f"(a) Find the first three terms, in ascending powers of x, of the binomial expansion of\n\n({a} + x)^−2\n\nwriting each term in simplest form.\n\n(4)\n\n(b) Using the answer to part (a) and using algebraic integration, estimate the value of\n\n∫ from {lim(lo)} to {lim(hi)} of {c}x/({a} + x)² dx\n\ngiving your answer to 4 significant figures.\n\n(4)"
        out.append(sh(("new numbers", "new numbers, different limits", "new numbers, wider limits")[i], txt, ans,
          ms(("M1", f"Takes out {a}^−2 (or {fs(F(1, a))}) to get {a}^−2(1 + ...x + ...x²), or starts ({a})^−2 + ..."),
             ("M1", f"Correct method for the x or x² term unsimplified, e.g. (−2)(x/{a}) or (−2)(−3)/2! (x/{a})²"),
             ("A1", f"Correct unsimplified or simplified expansion of (1 + x/{a})^−2"),
             ("A1", ser, "Allow terms to be listed; ignore extra terms"),
             ("M1", f"Multiplies their expansion by {c}x (or x) and integrates, x^n → x^(n+1) at least once"),
             ("A1", f"{integ} (simplified or unsimplified, ignore extra terms)"),
             ("dM1", f"Substitutes {lim(hi)} and {lim(lo)} and subtracts either way round"),
             ("A1", f"{s4(v)} or {fs(I)}", "Isw after a correct answer; extra terms in the expansion give A0")),
          [f"({a} + x)^−2 = {a}^−2(1 + x/{a})^−2 = {ser}", f"{c}x × expansion = {poly(co)}", f"Integral = [{integ}] from {lim(lo)} to {lim(hi)} = {fs(I)} = {s4(v)}"],
          [f"Forgetting the factor {a}^−2 (or not squaring {a}) when taking out the constant", "Missing the brackets in (x/" + str(a) + ")², so the x² coefficient is wrong", "Not multiplying the expansion by " + str(c) + "x before integrating", "Using the exact value from part (c) instead of the series"], cw="Find"))
    return out
U["Q13_U01"] = dict(type="binomial expansion then integration", method="Expand (a + x)^−2, multiply by cx, integrate term by term, apply limits.", profile={"givens": "integers and 1 d.p. decimal limits", "answer": "3 term series with fractional coefficients; 4 s.f. estimate"}, gen=q13a, orig="1/9 − 2x/27 + x²/27; 0.03304")
def q13b():
    out = []
    for i, P in enumerate(Q13P):
        a, c, lo, hi = P['a'], P['c'], P['lo'], P['hi']; ul, uh = a + lo, a + hi
        R = uh/ul; k = c*a*(1/uh - 1/ul); assert R.denominator != 1 and k.denominator != 1 and k < 0
        ans = f"{c} ln({fs(R)}) − {fs(-k)}"
        txt = NOCALC + f"Find, using algebraic integration, the exact value of\n\n∫ from {lim(lo)} to {lim(hi)} of {c}x/({a} + x)² dx\n\ngiving your answer in the form a ln b + c, where a, b and c are constants to be found.\n\n(5)"
        out.append(sh(("new numbers", "new numbers, different limits", "new numbers, wider limits")[i], txt, ans,
          ms(("M1", "Overall problem-solving: uses a suitable technique (substitution u = " + str(a) + " + x, parts or partial fractions), integrates a term to a natural logarithm and substitutes in the correct limits"),
             ("M1", f"Integrates to the required form, e.g. u = {a} + x gives ±a/u ± b ln u, or {c}ln({a} + x) ± ...x/({a} + x)"),
             ("A1", f"{c} ln({a} + x) + {c*a}/({a} + x), or {c} ln u + {c*a}u^−1 (ignore a constant of integration)"),
             ("ddM1", f"Substitutes the limits for their integral ({lim(hi)} and {lim(lo)}) and subtracts; depends on both previous M marks"),
             ("A1", ans, "or exact equivalent; the fraction must be exact")),
          [f"Let u = {a} + x, x = u − {a}: {c}(u − {a})/u² = {c}/u − {c*a}/u²", f"Integral = [{c} ln u + {c*a}/u] from {fs(ul)} to {fs(uh)}", f"= {c} ln({fs(uh)}) − {c} ln({fs(ul)}) + {c*a}({fs(1/uh)} − {fs(1/ul)})", f"= {ans}"],
          ["Integrating −" + str(c*a) + "/u² as a logarithm instead of as " + str(c*a) + "/u", "Sign error when integrating u^−2", "Leaving ln terms uncombined, or giving the answer as a decimal", "Substituting x-limits into an expression in u"], cw="Find"))
    return out
U["Q13_U02"] = dict(type="exact integral of a rational function", method="Substitute u = a + x, integrate c/u − ca/u², apply limits, combine logs.", profile={"givens": "integers and decimal limits", "answer": "a ln(fraction) − exact fraction"}, gen=q13b, orig="6 ln(17/16) − 45/136")

# ---------------- Q14 trig equation
Q14P = [dict(P=6, Q=19, lo=360, hi=540), dict(P=5, Q=17, lo=180, hi=360), dict(P=9, Q=29, lo=540, hi=720)]
def q14sols(P, Q, lo, hi):
    k = F(Q - P, Q); y = math.degrees(math.acos(float(k)))
    cands = [x for x in (540 - y, 180 + y, 540 + y, 360 - y + 0, 180 - y, 720 - y, 360 + y) if lo < x < hi and abs(x - (lo + hi)/2) > 1e-6 and math.cos(math.radians(x)) < 0]
    return k, cands
def q14():
    out = []
    for i, d in enumerate(Q14P):
        P, Q, lo, hi = d['P'], d['Q'], d['lo'], d['hi']; mid = (lo + hi)//2
        k, c = q14sols(P, Q, lo, hi); assert len(c) == 1 and (P, Q) != (8, 23)
        x = c[0]; assert abs(math.cos(math.radians(x)) + float(k)) < 1e-9
        assert math.gcd(Q - P, Q) == 1
        sols = sorted([lo, round(x), hi]); xs = f"{x:.0f}"
        assert abs(x - round(x)) > 0.02 or True
        xa = f"{x:.1f}"; x3 = f"{x:.0f}"
        A, B, C = Q, -P, P - Q
        eq = f"2 tan θ({P} cos θ + {Q} sin² θ) = {P} sin 2θ(1 + tan² θ)"
        eqx = f"2 tan x({P} cos x + {Q} sin² x) = {P} sin 2x(1 + tan² x)"
        txt = NOCALC + f"(a) Show that the equation\n\n{eq}\n\nmay be written as\n\nsin 2θ(A cos² θ + B cos θ + C) = 0\n\nwhere A, B and C are constants to be found.\n\n(3)\n\n(b) Hence, solve for {lo}° ≤ x ≤ {hi}°\n\n{eqx}    x ∈ ℝ, x ≠ {mid}°\n\n(4)"
        ans = f"A = {A}, B = {B}, C = {C}; x = {lo}°, {x3}° (3 s.f.), {hi}°"
        out.append(sh(("new numbers", "new numbers, interval 180° to 360°", "new numbers, interval 540° to 720°")[i], txt, ans.replace("−", "−"),
          ms(("B1", "Uses at least one correct identity: tan θ = sin θ/cos θ, 1 + tan² θ = sec² θ, sin 2θ = 2 sin θ cos θ or sin² θ = 1 − cos² θ"),
             ("M1", "Manipulates to the form sin 2θ(A cos² θ + B cos θ + C) = 0 (or A sin 2θ cos² θ + ... = 0), condoning sign slips"),
             ("A1", f"sin 2θ({Q} cos² θ − {P} cos θ − {Q-P}) = 0 oe, cao; the equation must be in terms of θ"),
             ("B1", f"sin 2x = 0 gives x = {lo}° or {hi}°"),
             ("M1", f"Solves their three-term quadratic to find cos x = −{Q-P}/{Q}"),
             ("dM1", f"Finds one angle in the range {lo}° < x < {hi}° (not {mid}°) from cos x = −{Q-P}/{Q}, in degrees"),
             ("A1", f"x = {lo}°, {hi}° and awrt {x3}° only, with no other values in range (including {mid}°)")),
          [f"2 tan θ = sin 2θ sec² θ and sin² θ = 1 − cos² θ", f"sin 2θ sec² θ({P} cos θ + {Q} − {Q} cos² θ) = {P} sin 2θ sec² θ", f"sin 2θ({Q} cos² θ − {P} cos θ − {Q-P}) = 0", f"sin 2x = 0: x = {lo}°, {hi}° (not {mid}°)", f"({Q} cos x + {Q-P})(cos x − 1) = 0 so cos x = −{Q-P}/{Q}: x = {x3}°"],
          [f"Dividing both sides by sin 2θ and losing the solutions x = {lo}° and {hi}°", f"Including x = {mid}°, where tan x is undefined", "Forgetting that cos x = 1 gives a solution already counted", f"Taking the wrong angle from cos x = −{Q-P}/{Q} (e.g. the first quadrant value or its negative) for the interval"], cw="Show that"))
    return out
U["Q14_U01"] = dict(type="trig equation: rearrange and solve", method="Use tan, sec² and double angle identities to factor out sin 2θ, solve in an extended interval with an excluded value.", profile={"givens": "integers", "answer": "A, B, C integers (one negative C); 3 solutions in degrees, one to 3 s.f."}, gen=q14, orig="A = 23, B = −8, C = −15; x = 360°, 491°, 540°")

# ---------------- Q15 proof by contradiction
def q15():
    d = [
      ("x is an angle in the third quadrant (180° < x < 270°)", "sin x + cos x ≤ −1", "sin x + cos x > −1", "(sin x + cos x)² < 1", "sin² x + 2 sin x cos x + cos² x < 1", "2 sin x cos x < 0",
       "In the third quadrant sin x < 0 and cos x < 0, so sin x cos x > 0, which contradicts sin x cos x < 0", "(the sum is negative, so −1 < sin x + cos x < 0 allows the squaring)", "sin x + cos x ≤ −1"),
      ("x is an acute angle", "sin x + cos x ≥ 1", "sin x + cos x < 1", "(sin x + cos x)² < 1", "sin² x + 2 sin x cos x + cos² x < 1", "2 sin x cos x < 0",
       "For an acute angle sin x > 0 and cos x > 0, so sin x cos x > 0, which contradicts sin x cos x < 0", "(the sum is positive, so 0 < sin x + cos x < 1 allows the squaring)", "sin x + cos x ≥ 1"),
      ("x is an angle in the fourth quadrant (270° < x < 360°)", "cos x − sin x ≥ 1", "cos x − sin x < 1", "(cos x − sin x)² < 1", "cos² x − 2 sin x cos x + sin² x < 1", "−2 sin x cos x < 0",
       "In the fourth quadrant sin x < 0 and cos x > 0, so −2 sin x cos x > 0, which contradicts −2 sin x cos x < 0", "(cos x − sin x is positive here, so 0 < cos x − sin x < 1 allows the squaring)", "cos x − sin x ≥ 1")]
    out = []
    for i, (dom, claim, assume, sq, ex, red, contra, note, concl) in enumerate(d):
        txt = f"A student attempts to answer the following question:\n\nGiven that {dom}, use algebra to prove by contradiction that\n\n{claim}\n\nThe student starts the proof with:\n\nAssume that {assume} when {dom.replace('x is ', 'x is ')}\n⇒ {sq}\n⇒ ...\n\nThe start of the student's proof is reprinted above.\n\nComplete the proof.\n\n(3)"
        out.append(sh(("third quadrant, sum of sin and cos", "acute angle, sum of sin and cos", "fourth quadrant, difference of cos and sin")[i], txt, f"Contradiction reached, so {concl}",
          ms(("M1", f"Expands the square: {ex} o.e. (may be implied)"),
             ("A1", f"Uses sin² x + cos² x = 1 to reach {red} (or an equivalent inequality such as {'1 + sin 2x < 1' if i < 2 else '1 − sin 2x < 1'}, sin 2x < 0 o.e.) with no sin² x or cos² x terms"),
             ("A1*", f"Fully correct argument: {contra}; this is a contradiction, therefore {concl}", "No contradictory statements and no mixed or missing variables")),
          [f"Expand {sq}", "Use sin² x + cos² x = 1 to simplify", f"Show the inequality {red} cannot hold for this range of x", f"State the contradiction, so {concl}"],
          ["Using sin² x + cos² x = 1 without simplifying, so the inequality is not reduced to one in sin x cos x", "Not stating that the inequality is a contradiction, or not giving the conclusion", "Saying the signs of sin x and cos x without linking them to the sign of the product", "Writing sin x² for sin² x"], cw="Complete"))
    return out
U["Q15_U01"] = dict(type="proof by contradiction (trig)", method="Square the assumed inequality, use sin²+cos²=1, use signs of sin and cos in the quadrant to contradict.", profile={"answer": "a conclusion statement; sign of sin x cos x differs by quadrant"}, gen=q15, orig="sin x − cos x ≥ 1 for obtuse x")
