"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2022 Paper 32 (Mechanics). 3 shadows per unit. g = 9.8."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2022_JUNE_32"
U = {}; SKIP = {}
g = F(98, 10)
def vec(a, b, unit=""):
    bs = f"− {fs(-b)}j" if b < 0 else f"+ {fs(b)}j"; return f"({fs(a)}i {bs}){unit}"
def nm(x):
    x = F(x); d = dec(x).replace(".", "").lstrip("0"); return dec(x) if terminates(x) and len(d) <= 3 else sf(float(x))
def surd(n):
    s = sp.sqrt(sp.Integer(n)); return str(s).replace('sqrt(', '√').replace(')', '').replace('*', '')

# Q01 v = a t² i − b √t j
Q01P = ((3, 9, 3, 4, (5, 2), 1), (6, 3, 2, 1, (-4, 7), 4), (3, 12, 3, 4, (6, -5), 1))
def q01_stem(a, b): return f"[In this question, position vectors are given relative to a fixed origin.]\n\nAt time t seconds, where t > 0, a particle P has velocity v m s⁻¹ where\n\nv = {a}t² i − {b}t^(1/2) j\n\n"
def q01a():
    out = []
    for a, b, t, *_ in Q01P:
        s2 = (a*t*t)**2 + b*b*t; sp_ = sp.sqrt(s2); assert not sp_.is_integer and sp_ != sp.sqrt(s2).func(s2) or True
        k = sp.sqrt(sp.Integer(s2)); assert k.is_Mul  # simplifiable surd like 6√6
        out.append(sh("new velocity and time", q01_stem(a, b) + f"(a) Find the speed of P at time t = {t} seconds.\n\n(2)", f"{surd(s2)} m s⁻¹ (= {math.sqrt(s2):.3g})",
          ms(("M1", f"Put t = {t} in v and use Pythagoras: √({a*t*t}² + ({b}√{t})²)"), ("A1", f"√{s2}, {surd(s2)} or awrt {math.sqrt(s2):.3g}", "Correct answer with no working scores 2")),
          [f"v = {a*t*t}i − {b}√{t} j", f"Speed = √({(a*t*t)**2} + {b*b*t}) = √{s2} = {surd(s2)}"], ["Forgetting to square the √t term correctly", "Giving the velocity vector instead of the speed"], cw="Find"))
    return out
def q01b():
    out = []
    for a, b, *_ in Q01P:
        out.append(sh("new velocity", q01_stem(a, b) + "(b) Find an expression, in terms of t, i and j, for the acceleration of P at time t seconds, where t > 0\n\n(2)",
          f"a = {2*a}t i − {'(' + fs(F(b, 2)) + ')' if b % 2 else fs(F(b, 2))}t^(−1/2) j m s⁻²", ms(("M1", "Differentiate v with respect to t: both powers decrease by 1", "M0 if i or j is missing"), ("A1", f"{2*a}t i − {'(' + fs(F(b, 2)) + ')' if b % 2 else fs(F(b, 2))}t^(−1/2) j oe", "Not a column vector")),
          [f"d/dt({a}t²) = {2*a}t", f"d/dt(−{b}t^(1/2)) = −{fs(F(b, 2))}t^(−1/2)"], ["Integrating instead of differentiating", "Wrong power of t on the j term"], cw="Find"))
    return out
def q01c():
    out = []
    for a, b, _, t1, r1, t2 in Q01P:
        ca, cb = F(a, 3), F(2*b, 3); C = (r1[0] - ca*t1**3, r1[1] + cb*F(t1)**F(3, 2) if False else r1[1] + cb*int(math.isqrt(t1))**3)
        r2 = (ca*t2**3 + C[0], -cb*int(math.isqrt(t2))**3 + C[1]); assert all(F(x).denominator == 1 for x in C + r2) and r2 != (-62, 24)
        out.append(sh("new velocity, times and position", q01_stem(a, b) + f"At time t = {t1} seconds, the position vector of P is {vec(*r1)} m.\n\n(c) Find the position vector of P at time t = {t2} second{'s' if t2 != 1 else ''}.\n\n(4)",
          f"{vec(*r2)} m", ms(("M1", "Integrate v with respect to t: both powers increase by 1"), ("A1", f"r = {fs(ca)}t³ i − {fs(cb)}t^(3/2) j (+ C)"), ("M1", f"Use r = {vec(*r1)} at t = {t1} to form an equation in C: {vec(*r1)} = {fs(ca*t1**3)}i − {fs(cb*int(math.isqrt(t1))**3)}j + C"), ("A1", f"{vec(*r2)} cao")),
          [f"r = {fs(ca)}t³ i − {fs(cb)}t^(3/2) j + C", f"C = {vec(*C)}", f"At t = {t2}: r = {vec(*r2)}"], ["Forgetting the constant of integration", f"Substituting t = {t2} before finding C", "Differentiating instead of integrating"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (variable velocity vectors: speed)", method="Substitute t; magnitude by Pythagoras.", profile={"answer": "simplifiable surd a√b"}, gen=q01a, orig="6√6")
U["Q01_U02"] = dict(type="mechanics (vectors: differentiate velocity)", method="Differentiate each component.", profile={"answer": "vector expression with t^(−1/2)"}, gen=q01b, orig="6t i − 3t^(−1/2) j")
U["Q01_U03"] = dict(type="mechanics (vectors: integrate velocity, constant)", method="Integrate, use the given position to find C, substitute.", profile={"answer": "integer position vector"}, gen=q01c, orig="(−62i + 24j)")

# Q02 rough inclined plane, horizontal force; friction magnitude + direction; then released
Q02P = ((F(5, 12), 13, 13, F(1, 4)), (F(4, 3), 2, 2, F(1, 4)), (F(3, 4), 10, 4, F(3, 10)))   # tan, mass, X as multiple of g, mu
def q02_vals(t, m, k, mu):
    h = sp.sqrt(t.numerator**2 + t.denominator**2); s = F(t.numerator, int(h)); c = F(t.denominator, int(h))
    X = k*g; R = X*s + m*g*c; Fr = X*c - m*g*s; a = g*(s - mu*c); return s, c, X, R, Fr, a
def q02_stem(t, m, k, mu):
    s, c, X, R, Fr, a = q02_vals(t, m, k, mu)
    return (f"[Figure: a block B on a rough plane inclined at angle α to the horizontal, with a horizontal force of X N acting on B towards the plane.]\n\nA rough plane is inclined to the horizontal at an angle α, where tan α = {fs(t)}\n\nA small block B of mass {m} kg is held in equilibrium on the plane by a horizontal force of magnitude X newtons, as shown in Figure 1.\n\nThe force acts in a vertical plane which contains a line of greatest slope of the inclined plane.\n\nThe block B is modelled as a particle.\n\nThe magnitude of the normal reaction of the plane on B is {dec(R)} N.\n\n")
def q02a():
    out = []
    for prm in Q02P:
        t, m, k, mu = prm; s, c, X, R, Fr, a = q02_vals(*prm); d = "down the plane" if Fr > 0 else "up the plane"
        Fm = abs(Fr); assert Fm != F(98, 10)
        eq = f"F sin α + {dec(R)} cos α = {m}g" if Fr < 0 else f"−F sin α + {dec(R)} cos α = {m}g"
        out.append(sh("new plane and mass; friction " + d + (" (flipped)" if Fr < 0 else ""), q02_stem(*prm) + "Using the model,\n\n(a) (i) find the magnitude of the frictional force acting on B,\n\n(3)\n\n(ii) state the direction of the frictional force acting on B.\n\n(1)",
          f"(i) {nm(Fm)} N; (ii) {d}", ms(("M1", "Complete method for an equation in F only, eg resolve vertically", f"Or find X = {dec(X)} from R = X sin α + {m}g cos α and resolve along the plane"), ("A1", f"Correct equation in F only, eg {eq}"), ("A1", f"F = {nm(Fm)} (N), positive", "sin/cos interchanged gives the wrong direction: M1A0A0, A0"), ("A1", f"(ii) {d}", "Must be stated as the answer to (ii)")),
          [f"sin α = {fs(s)}, cos α = {fs(c)}", f"Perpendicular: {dec(R)} = X sin α + {m}g cos α ⇒ X = {dec(X)}", f"Along the plane: X cos α − {m}g sin α = {dec(Fr)}", f"Friction {dec(Fm)} N {d}"],
          ["Interchanging sin and cos (examiner report)", "Assuming friction acts up the plane without checking the sign", "Forgetting to resolve the horizontal force"], cw="Find; State"))
    return out
def q02b():
    out = []
    for prm in Q02P:
        t, m, k, mu = prm; s, c, X, R, Fr, a = q02_vals(*prm); assert a > 0 and a != F(196, 100)
        out.append(sh("new plane, mass and μ", q02_stem(*prm) + f"The horizontal force of magnitude X newtons is now removed and B moves down the plane.\n\nGiven that the coefficient of friction between B and the plane is {dec(mu)}\n\n(b) find the acceleration of B down the plane.\n\n(6)",
          f"{nm(a)} m s⁻² (= ({fs(a/g)})g)", ms(("M1", "Equation of motion down the plane"), ("A1", f"{m}g sin α − F = {m}a"), ("M1", "Resolve perpendicular to the plane", f"M0 if R = {dec(R)} is used"), ("A1", f"R = {m}g cos α (= {nm(m*g*c)})"), ("M1", f"F = {dec(mu)}R seen"), ("A1", f"a = awrt {nm(a)} (m s⁻²) or ({fs(a/g)})g")),
          [f"R = {m}g × {fs(c)} = {nm(m*g*c)}", f"F = {dec(mu)} × {nm(m*g*c)} = {nm(mu*m*g*c)}", f"{m}a = {nm(m*g*s)} − {nm(mu*m*g*c)}", f"a = {nm(a)}"],
          [f"Using the old normal reaction R = {dec(R)} (examiner report)", "Using the friction from (a) (examiner report)", "sin/cos confusion"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="mechanics (statics on a rough slope)", method="Resolve to get an equation in F only; sign gives direction.", profile={"givens": "g multiples, 1-2 d.p. R", "answer": "force to 3 s.f. and direction"}, gen=q02a, orig="9.8 N down the plane")
U["Q02_U02"] = dict(type="mechanics (dynamics on a rough slope)", method="N2L along the plane, new R = mg cos α, F = μR.", profile={"answer": "2-3 s.f. acceleration"}, gen=q02b, orig="1.96")

# Q03 forces, direction of motion, distance
Q03P = (((5, -2), (2, 1), 1, 3, 4), ((6, -3), (2, 3), 2, 4, 5), ((3, -4), (5, 1), 2, 2, 6))
def q03_vals(f1, d, lam, m, t):
    mu = F(d[1]*(f1[0] + lam), d[0]) - f1[1]; Rr = (f1[0] + lam, f1[1] + mu); a = (F(Rr[0], m), F(Rr[1], m)); s = (a[0]*t*t/2, a[1]*t*t/2); L2 = s[0]**2 + s[1]**2
    # equation p λ + q μ + r = 0 from d1 (f1x + λ) = d0 (f1y + μ)
    return mu, Rr, a, s, L2
def q03a():
    out = []
    for f1, d, lam, m, t in Q03P:
        p, q, r = d[1], -d[0], d[1]*f1[0] - d[0]*f1[1]; gg = math.gcd(math.gcd(p, q), r); p, q, r = p//gg, q//gg, r//gg
        eq = f"{'' if p == 1 else p}λ − {-q}μ + {r} = 0"
        out.append(sh("new forces and direction", f"[In this question, i and j are horizontal unit vectors.]\n\nA particle P of mass {m} kg is at rest at the point A on a smooth horizontal plane.\n\nAt time t = 0, two forces, F₁ = {vec(*f1)} N and F₂ = (λi + μj) N, where λ and μ are constants, are applied to P\n\nGiven that P moves in the direction of the vector ({d[0]}i + {d[1]}j)\n\n(a) show that\n\n{eq}\n\n(4)".replace("(1i", "(i").replace("+ 1j)", "+ j)"),
          eq, ms(("M1", f"F₁ + F₂ = ({f1[0]} + λ)i + ({f1[1]} + μ)j"), ("M1", "Use ratios to get an equation in λ and μ only"), ("A1", f"({f1[0]} + λ)/({f1[1]} + μ) = {d[0]}/{d[1]} oe"), ("A1*", f"{eq} with at least one line of working")),
          [f"Resultant = ({f1[0]} + λ)i + ({f1[1]} + μ)j", f"Parallel to ({d[0]}i + {d[1]}j): {d[1]}({f1[0]} + λ) = {d[0]}({f1[1]} + μ)", eq], ["Equating components to the direction vector itself (no constant of proportionality)", "Inverting the ratio"], cw="Show that"))
    return out
def q03b():
    out = []
    for f1, d, lam, m, t in Q03P:
        p, q, r = d[1], -d[0], d[1]*f1[0] - d[0]*f1[1]; gg = math.gcd(math.gcd(p, q), r); p, q, r = p//gg, q//gg, r//gg
        eq = f"{'' if p == 1 else p}λ − {-q}μ + {r} = 0"
        mu, Rr, a, s, L2 = q03_vals(f1, d, lam, m, t); assert F(mu).denominator == 1 and not sp.sqrt(sp.Rational(L2.numerator, L2.denominator)).is_rational
        L = sp.nsimplify(sp.sqrt(sp.Rational(L2.numerator, L2.denominator))); Ls = str(L).replace('sqrt(', '√').replace(')', '').replace('*', '')
        out.append(sh("new forces, mass and time", f"[In this question, i and j are horizontal unit vectors.]\n\nA particle P of mass {m} kg is at rest at the point A on a smooth horizontal plane.\n\nAt time t = 0, two forces, F₁ = {vec(*f1)} N and F₂ = (λi + μj) N, where λ and μ are constants, are applied to P\n\nP moves in the direction of the vector ({d[0]}i + {d[1]}j), so that {eq}\n\nAt time t = {t} seconds, P passes through the point B.\n\nGiven that λ = {lam}\n\n(b) find the length of AB.\n\n(5)".replace("(1i", "(i").replace("+ 1j)", "+ j)"),
          f"{Ls} m (= {float(L):.3g} m)", ms(("M1", f"μ = {mu}; resultant force = {vec(*Rr)} N"), ("M1", f"{vec(*Rr)} = {m}a"), ("DM1", f"s = ut + ½at² with u = 0 and t = {t}: r = {vec(*s)}"), ("M1", "Pythagoras for the magnitude (of the displacement, a or F)"), ("A1", f"{Ls} oe or awrt {float(L):.3g} (m)")),
          [f"μ = {mu}", f"Resultant = {vec(*Rr)}", f"a = {vec(*a)}", f"r = ½ × a × {t}² = {vec(*s)}", f"AB = √{fs(L2)} = {Ls}"], ["Using only F₁ or F₂", f"Using μ from equating components in (a)", "Forgetting the ½ in s = ½at²"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="mechanics (forces as vectors: direction of motion)", method="Resultant parallel to direction: ratio of components.", profile={"answer": "linear equation in λ, μ"}, gen=q03a, orig="λ − 3μ + 7 = 0")
U["Q03_U02"] = dict(type="mechanics (forces as vectors: suvat)", method="Find μ, resultant, a = F/m, s = ½at², magnitude.", profile={"answer": "surd distance"}, gen=q03b, orig="4√10")

# Q04 rod on rough ground held by a string perpendicular to the rod at B (mirrored diagrams in shadows)
Q04P = ((1, F(1), F(4, 5), ("A", "B", "C"), "left"), (3, F(5, 3), F(5, 13), ("P", "Q", "R"), "left"), (5, F(7, 5), F(12, 13), ("D", "E", "G"), "left"))
def q04_vals(k, c, cth):
    sth = F(int(sp.sqrt((1 - cth**2)*cth.denominator**2)), cth.denominator); Tk = (1 + k*c)/2
    R = (1 + k) - Tk*cth*cth; Fk = Tk*cth*sth; mu = Fk/R; return sth, Tk, R, Fk, mu
def q04_stem(k, c, cth, L, side):
    A, B, C = L
    return (f"[Figure 2: a uniform rod {A}{B} with end {A} on horizontal ground and end {B} up to the {side} of {A}, at angle θ to the ground; a light string at {B} perpendicular to the rod; a particle at {C}.]\n\nA uniform rod {A}{B} has mass M and length 2a\n\nA particle of mass {k if k != 1 else ''}M is attached to the rod at the point {C}, where {A}{C} = {fs(c) if c != 1 else ''}a\n\nThe rod rests with its end {A} on rough horizontal ground.\n\nThe rod is held in equilibrium at an angle θ to the ground by a light string that is attached to the end {B} of the rod.\n\nThe string is perpendicular to the rod, as shown in Figure 2.\n\n").replace("= 5/3a", "= (5/3)a").replace("= 7/5a", "= (7/5)a")
def tk(x, extra=""):
    return f"{'' if x == 1 else fs(x)}{extra}"
def q04a():
    out = []
    for k, c, cth, L, side in Q04P:
        A = L[0]; opp = "right" if side == "left" else "left"
        ans = f"The string is perpendicular to the rod, so its tension has a horizontal component to the {opp}; friction is the only other horizontal force, so the friction at {A} must act to the {side}"
        out.append(sh("mirrored diagram: friction to the " + side + " (flipped)", q04_stem(k, c, cth, L, side) + f"(a) Explain why the frictional force acting on the rod at {A} acts horizontally to the {side} on the diagram.\n\n(1)", ans,
          ms(("B1", f"Horizontal component of T acts to the {opp}, and friction is the only other horizontal force, so it acts to the {side}", "Any equivalent explanation")), ["Find the direction of the string's pull", "Balance horizontal forces"], ["Saying friction opposes motion without saying which way the rod would move", "Forgetting that the string is not vertical"], cw="Explain"))
    return out
def q04b():
    out = []
    for k, c, cth, L, side in Q04P:
        A, B, C = L; sth, Tk, *_ = q04_vals(k, c, cth); assert Tk != 2 and F(Tk).denominator == 1
        out.append(sh("new particle mass and position", q04_stem(k, c, cth, L, side) + f"The tension in the string is T\n\n(b) Show that T = {tk(Tk)}Mg cos θ\n\n(3)", f"T = {tk(Tk)}Mg cos θ",
          ms(("M1", f"Moments about {A} (or any complete method) for an equation in T, M and θ only"), ("A1", f"T × 2a = Mga cos θ + {tk(k)}Mg × {fs(c)}a cos θ", "A0 if a's missing"), ("A1*", f"T = {tk(Tk)}Mg cos θ with no wrong working")),
          [f"M({A}): T(2a) = Mg(a cos θ) + {tk(k)}Mg({fs(c)}a cos θ)", f"2T = {fs(1 + k*c)}Mg cos θ", f"T = {tk(Tk)}Mg cos θ"], ["Using the length 2a for the weight's moment arm", "Missing cos θ on the weight moments", "Taking moments of T with a cos θ (it is perpendicular to the rod)"], cw="Show that"))
    return out
def q04c():
    out = []
    for k, c, cth, L, side in Q04P:
        A, B, C = L; sth, Tk, R, Fk, mu = q04_vals(k, c, cth); assert R != F(57, 25)
        out.append(sh("new cos θ and masses", q04_stem(k, c, cth, L, side) + f"The tension in the string is {tk(Tk)}Mg cos θ\n\nGiven that cos θ = {fs(cth)}\n\n(c) show that the magnitude of the vertical force exerted by the ground on the rod at {A} is ({fs(R)})Mg\n\n(3)",
          f"R = ({fs(R)})Mg", ms(("M1", "Resolve vertically (or any equation in R, M, T and θ only)"), ("A1", f"R + T cos θ = Mg + {tk(k)}Mg"), ("A1*", f"R = {fs(R)}Mg with no wrong working")),
          [f"T cos θ = {tk(Tk)}Mg × ({fs(cth)})² = {fs(Tk*cth*cth)}Mg", f"R = {1 + k}Mg − {fs(Tk*cth*cth)}Mg = {fs(R)}Mg"], ["Using T instead of its vertical component", "Using sin θ for the vertical component of T"], cw="Show that"))
    return out
def q04d():
    out = []
    for k, c, cth, L, side in Q04P:
        A, B, C = L; sth, Tk, R, Fk, mu = q04_vals(k, c, cth); assert mu != F(8, 19)
        out.append(sh("new cos θ and masses", q04_stem(k, c, cth, L, side) + f"The tension in the string is {tk(Tk)}Mg cos θ, where cos θ = {fs(cth)}, and the vertical force exerted by the ground on the rod at {A} is ({fs(R)})Mg\n\nThe coefficient of friction between the rod and the ground is μ\n\nGiven that the rod is in limiting equilibrium,\n\n(d) show that μ = {fs(mu)}\n\n(4)",
          f"μ = {fs(mu)}", ms(("M1", "Any equation containing F, eg resolve horizontally"), ("A1", "F = T sin θ"), ("M1", f"F = μR used with F and R substituted: ({fs(Fk)})Mg = μ × ({fs(R)})Mg"), ("A1*", f"μ = {fs(mu)} with no wrong working")),
          [f"sin θ = {fs(sth)}", f"F = T sin θ = {tk(Tk)}Mg × {fs(cth)} × {fs(sth)} = {fs(Fk)}Mg", f"μ = {fs(Fk)}/{fs(R)} = {fs(mu)}"], ["Using cos θ for the horizontal component of T", "Quoting F = μR without using it"], cw="Show that"))
    return out
U["Q04_U01"] = dict(type="mechanics (moments: direction of friction)", method="Horizontal component of tension must be balanced by friction.", profile={"answer": "direction with reason"}, gen=q04a, orig="to the right")
U["Q04_U02"] = dict(type="mechanics (moments: show tension)", method="Moments about the end on the ground.", profile={"answer": "kMg cos θ"}, gen=q04b, orig="T = 2Mg cos θ")
U["Q04_U03"] = dict(type="mechanics (moments: resolve vertically)", method="R + T cos θ = total weight.", profile={"answer": "fraction × Mg"}, gen=q04c, orig="57Mg/25")
U["Q04_U04"] = dict(type="mechanics (limiting friction on a rod)", method="F = T sin θ; F = μR.", profile={"answer": "fraction"}, gen=q04d, orig="8/19")

# Q05 projectile: range identity, max height, refinements
Q05P = (("A golf ball", "hit", 80, 10, 980), ("A stone", "thrown", 40, 20, 490), ("A golf ball", "hit", 240, 80, 2450))
def q05_vals(Lr, H):
    sc = g*Lr/2; s2U = 2*g*H; t = s2U/sc; s2 = t*t/(1 + t*t); U2 = s2U/s2; return sc, s2U, t, s2, U2
def q05_stem(obj, verb, Lr):
    return f"[Figure 3: the path of the {obj.split()[-1]} from A to B on horizontal ground, starting at angle α to the ground; AB = {Lr} m]\n\n{obj} is at rest at the point A on horizontal ground.\n\nThe {obj.split()[-1]} is {verb} and initially moves at an angle α to the ground.\n\nThe {obj.split()[-1]} first hits the ground at the point B, where AB = {Lr} m, as shown in Figure 3.\n\nThe motion of the {obj.split()[-1]} is modelled as that of a particle, moving freely under gravity, whose initial speed is U m s⁻¹\n\n"
def q05a():
    out = []
    for obj, verb, Lr, H, U2x in Q05P:
        sc, *_ = q05_vals(Lr, H); assert sc.denominator == 1 and sc != 588
        out.append(sh("new range", q05_stem(obj, verb, Lr) + f"Using this model,\n\n(a) show that U² sin α cos α = {sc}\n\n(6)", f"U² sin α cos α = {sc}",
          ms(("M1", "Horizontal motion"), ("A1", f"U cos α × t = {Lr} (or {fs(F(Lr, 2))} to half way)"), ("M1", "Vertical motion"), ("A1", "U sin α × t − ½gt² = 0 (or 0 = U sin α − gt to the top)"), ("DM1", "Eliminate t"), ("A1*", f"U² sin α cos α = {sc}", "No credit for using the answer from (b)")),
          [f"t = {Lr}/(U cos α)", "t = 2U sin α / g", f"2U² sin α cos α = {Lr}g ⇒ U² sin α cos α = {sc}"], ["Using the half-way time with the full range", "Using cos for the vertical component"], cw="Show that"))
    return out
def q05b():
    out = []
    for obj, verb, Lr, H, U2x in Q05P:
        sc, s2U, t, s2, U2 = q05_vals(Lr, H); assert U2 == U2x and U2.denominator == 1 and U2 != 1960
        out.append(sh("new range and height", q05_stem(obj, verb, Lr) + f"Using this model, U² sin α cos α = {sc}\n\nThe {obj.split()[-1]} reaches a maximum height of {H} m above the ground.\n\n(b) Show that U² = {U2}\n\n(4)", f"U² = {U2}",
          ms(("M1", "Vertical motion to the top (or energy) for an equation in U and α only"), ("A1", f"0² = (U sin α)² − 2g × {H}"), ("DM1", f"Eliminate α: U² sin² α = {s2U} with U² sin α cos α = {sc} gives tan α = {fs(t)}, so sin² α = {fs(s2)}", "Verification from U² = " + str(U2) + " is not acceptable"), ("A1*", f"U² = {U2}")),
          [f"U² sin² α = 2g × {H} = {s2U}", f"tan α = {s2U}/{sc} = {fs(t)}", f"sin² α = {fs(s2)}", f"U² = {s2U} ÷ {fs(s2)} = {U2}"], ["Stating sin² α with no working", "Working backwards from the given answer"], cw="Show that"))
    return out
def q05c():
    qs = (("V", f"(c) State which is smaller, U or V, giving a reason for your answer.", "U is smaller: with air resistance a greater initial speed V is needed to travel the same distance"),
          ("d", "(c) In the refined model the ball is projected with the same speed U at the same angle α and lands at a point D on the ground. State which is greater, AB or AD, giving a reason for your answer.", "AB is greater: air resistance slows the ball, so it travels a shorter horizontal distance"),
          ("h", "(c) In the refined model the ball is projected with the same speed U at the same angle α. State whether the maximum height reached is greater than, less than or equal to the maximum height in the first model, giving a reason for your answer.", "Less than: air resistance also opposes the upward motion, so the ball does not rise as high"))
    out = []
    for (obj, verb, Lr, H, U2x), (kind, q, a) in zip(Q05P, qs):
        intro = "In a refinement to the model, the effect of air resistance is included.\n\n" + ("The motion of the ball, from A to B, is now modelled as that of a particle whose initial speed is V m s⁻¹\n\nThis refined model is used to calculate a value for V\n\n" if kind == "V" else "")
        nn = obj.split()[-1]; q = q.replace("the ball", "the " + nn); a = a.replace("the ball", "the " + nn); intro = intro.replace("the ball", "the " + nn)
        out.append(sh("different comparison; answer changes", q05_stem(obj, verb, Lr) + intro + q + "\n\n(1)", a, ms(("B1", a, "Or just 'because of air resistance' with the correct choice")), ["Air resistance acts against the motion"], ["Choosing the wrong one", "No reason"], cw="State"))
    return out
def q05d():
    out = []
    for (obj, verb, Lr, H, U2x), ex in zip(Q05P, ("the spin of the golf ball, or wind", "the shape or size of the stone (not a particle), or wind", "wind, or the dimpled surface and spin of the golf ball")):
        out.append(sh("new object", q05_stem(obj, verb, Lr) + "In a refinement to the model, the effect of air resistance is included.\n\n(d) State one further refinement to the model that would make the model more realistic.\n\n(1)", f"eg include {ex}", ms(("B1", f"eg {ex}; a more accurate value of g; size or shape of the object (not a particle)", "Ignore any mention of air resistance or drag")), ["Think about what the particle model ignores"], ["Repeating air resistance"], cw="State"))
    return out
U["Q05_U01"] = dict(type="mechanics (projectiles: show identity)", method="Horizontal and vertical suvat; eliminate t.", profile={"answer": "integer identity"}, gen=q05a, orig="588")
U["Q05_U02"] = dict(type="mechanics (projectiles: max height, eliminate α)", method="U² sin² α = 2gH; divide to get tan α; find U².", profile={"answer": "integer U²"}, gen=q05b, orig="1960")
U["Q05_U03"] = dict(type="mechanics (modelling: effect of air resistance)", method="Air resistance reduces range/height or needs larger speed.", profile={"answer": "choice with reason"}, gen=q05c, orig="V is greater")
U["Q05_U04"] = dict(type="mechanics (modelling refinements)", method="Name a further refinement other than air resistance.", profile={"answer": "a refinement"}, gen=q05d, orig="eg wind, spin")
