"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2023 Paper 32 (Mechanics). 3 shadows per unit. g = 9.8."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2023_JUNE_32"
U = {}; SKIP = {}
g = F(98, 10)
def vec(a, b):
    a, b = F(a), F(b); bs = f"− {dec(-b)}j" if b < 0 else f"+ {dec(b)}j"
    return f"({dec(a)}i {bs})".replace("(1i", "(i").replace("(−1i", "(−i").replace(" 1j)", " j)")
def surd(n):
    s = sp.sqrt(sp.Integer(n)); return str(s).replace('sqrt(', '√').replace(')', '').replace('*', '')
def nm(x):
    x = F(x); return dec(x) if terminates(x) and len(dec(x).replace(".", "").lstrip("0")) <= 3 else sf(float(x))

# Q01 constant acceleration from rest
Q01P = (("A car", "road", F(25, 10), 6), ("A motorbike", "road", F(12, 10), 15), ("A train", "track", F(8, 10), 25))
def q01_stem(who, path, a, t):
    return f"{who} is initially at rest on a straight horizontal {path}.\n\nThe {who.split()[-1]} then accelerates along the {path} with a constant acceleration of {dec(a)} m s⁻²\n\nFind\n\n"
def q01a():
    out = []
    for p in Q01P:
        who, path, a, t = p; v = a*t; assert is_int(v) and v != 16
        out.append(sh("new vehicle, acceleration and time", q01_stem(*p) + f"(a) the speed of the {who.split()[-1]} after {t} s.\n\n(1)", f"{v} m s⁻¹",
          ms(("B1", f"{v} (m s⁻¹)", "Must be positive; ignore working")), [f"v = u + at = 0 + {dec(a)} × {t} = {v}"], ["Using s instead of v", "Forgetting the vehicle starts from rest"], cw="Find"))
    return out
def q01b():
    out = []
    for p in Q01P:
        who, path, a, t = p; v = a*t; s = a*t*t/2; assert is_int(s) and s != 40
        out.append(sh("new vehicle, acceleration and time", q01_stem(*p) + f"(a) the speed of the {who.split()[-1]} after {t} s,\n\n(b) the distance travelled by the {who.split()[-1]} in the first {t} s.\n\n(2)", f"{s} m",
          ms(("M1", f"Complete method for an equation in s only, eg s = ½ × {dec(a)} × {t}² or s = ½(0 + {v}) × {t}"), ("A1", f"s = {s} (m)", "Correct answer only scores both marks")),
          [f"s = ut + ½at² = 0 + ½ × {dec(a)} × {t*t} = {s}"], ["Forgetting the ½", "Using s = vt with the final speed"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (suvat: speed)", method="v = u + at from rest.", profile={"givens": "1 d.p. acceleration, integer time", "answer": "integer"}, gen=q01a, orig="16")
U["Q01_U02"] = dict(type="mechanics (suvat: distance)", method="s = ½at² from rest.", profile={"answer": "integer"}, gen=q01b, orig="40")

# Q02 particle pulled on rough horizontal plane: R, F, mu
Q02P = ((10, 60, F(22, 10)), (15, 100, F(26, 10)), (20, 120, F(12, 10)))
def q02():
    out = []
    for m, Pf, a in Q02P:
        R = m*g; Fr = Pf - m*a; mu = Fr/R; assert is_int(R) and is_int(Fr) and sf(float(mu), 2) != "0.43"
        txt = (f"[Figure 1: a particle P ({m} kg) on a rough horizontal plane, pulled by a horizontal force of {Pf} N, with friction F N acting the other way.]\n\nA particle P has mass {m} kg.\n\nThe particle is pulled along a rough horizontal plane by a horizontal force of magnitude {Pf} N.\n\nThe only resistance to motion is a frictional force of magnitude F newtons, as shown in Figure 1.\n\n(a) Find the magnitude of the normal reaction of the plane on P\n\n(1)\n\n"
               f"The particle is accelerating along the plane at {dec(a)} m s⁻²\n\n(b) Find the value of F\n\n(2)\n\nThe coefficient of friction between P and the plane is μ\n\n(c) Find the value of μ, giving your answer to 2 significant figures.\n\n(1)")
        out.append(sh("new mass, force and acceleration", txt, f"(a) {dec(R)} N (= {m}g); (b) F = {Fr}; (c) μ = {sf(float(mu), 2)}",
          ms(("B1", f"(a) R = {m}g = {dec(R)} (N)", "Must be positive"), ("M1", f"(b) Equation of motion: {Pf} − F = {m} × {dec(a)}", "Correct terms, condone sign errors"), ("A1", f"F = {Fr}"),
             ("B1ft", f"(c) μ = {Fr}/{dec(R)} = {sf(float(mu), 2)} (2 s.f. required)", "ft their (b)/their (a)")),
          [f"R = {m} × 9.8 = {dec(R)}", f"{Pf} − F = {m} × {dec(a)} = {dec(m*a)}", f"F = {Fr}", f"μ = F/R = {Fr}/{dec(R)} = {sf(float(mu), 2)}"],
          [f"Ignoring the {Pf} N force: F = {dec(m*a)}", f"Sign error giving F = {dec(Pf + m*a)}", "Not giving μ to 2 s.f."], cw="Find"))
    return out
U["Q02_U01"] = dict(type="mechanics (N2L with friction on a horizontal plane)", method="R = mg; P − F = ma; μ = F/R.", profile={"givens": "integer mass and force, 1 d.p. acceleration", "answer": "1 d.p. R, integer F, 2 s.f. μ"}, gen=q02, orig="49, 21, 0.43")

# Q03 v = (t² − bt + c)i + (2t² − d)j
Q03P = ((5, 13, 11, 3), (7, 25, 19, 4), (1, 19, 11, 5))
def q03_stem(b, c, d):
    bt = "t" if b == 1 else f"{b}t"
    return f"At time t seconds, where t ≥ 0, a particle P has velocity v m s⁻¹ where\n\nv = (t² − {bt} + {c})i + (2t² − {d})j\n\nFind\n\n"
def q03a():
    out = []
    for b, c, d, t0 in Q03P:
        s2 = c*c + d*d; assert not sp.sqrt(s2).is_rational and sp.sqrt(s2) == sp.sqrt(sp.Integer(s2)) and s2 != 58
        out.append(sh("new velocity components", q03_stem(b, c, d) + "(a) the speed of P at time t = 0\n\n(3)", f"√{s2} (= {math.sqrt(s2):.3g}) m s⁻¹",
          ms(("B1", f"{c}i − {d}j seen or implied"), ("M1", f"Pythagoras: √({c}² + (−{d})²)"), ("A1", f"√{s2} or awrt {math.sqrt(s2):.3g}")),
          [f"v(0) = {c}i − {d}j", f"Speed = √({c*c} + {d*d}) = √{s2}"], ["Giving the velocity vector instead of the speed", "Adding the components instead of using Pythagoras"], cw="Find"))
    return out
def q03b():
    out = []
    for b, c, d, t0 in Q03P:
        tt = sp.symbols('t'); roots = sp.solve(sp.Eq(tt**2 - b*tt + c, 2*tt**2 - d), tt); pos = [r for r in roots if r >= 0]
        assert pos == [t0] and t0 != 2 and t0*t0 - b*t0 + c > 0
        bt = "t" if b == 1 else f"{b}t"
        out.append(sh("new velocity components", q03_stem(b, c, d) + "(b) the value of t when P is moving parallel to (i + j)\n\n(2)", f"t = {t0}",
          ms(("M1", f"t² − {bt} + {c} = 2t² − {d} or ratio = 1"), ("A1", f"t = {t0} only", "A0 if the negative root is not rejected")),
          [f"t² + {bt} − {c + d} = 0", f"(t − {t0})(t + {c + d}/{t0}) = 0".replace(f"{c + d}/{t0}", str((c + d)//t0)), f"t ≥ 0 so t = {t0}"], ["Not rejecting the negative root", "Setting one component equal to 1"], cw="Find"))
    return out
def q03c():
    out = []
    for b, c, d, t0 in Q03P:
        td = F(b, 2); assert td != F(3, 2)
        bt = "" if b == 1 else str(b)
        out.append(sh("new velocity components", q03_stem(b, c, d) + "(c) the acceleration of P at time t seconds\n\n(2)\n\n(d) the value of t when the direction of the acceleration of P is perpendicular to i\n\n(2)",
          f"(c) a = (2t − {b})i + 4tj m s⁻²; (d) t = {dec(td)}",
          ms(("M1", "(c) Differentiate v with respect to t to give a vector", "At least one power decreasing by 1"), ("A1", f"(2t − {b})i + 4tj"), ("M1", f"(d) 2t − {b} = 0", "M0 if both components set to zero"), ("A1", f"t = {dec(td)}")),
          [f"a = dv/dt = (2t − {b})i + 4tj", f"Perpendicular to i: i-component = 0", f"2t − {b} = 0 ⇒ t = {dec(td)}"], ["Setting both components to zero", "Setting the j-component to zero"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="mechanics (variable velocity: speed)", method="Substitute t = 0; Pythagoras.", profile={"answer": "unsimplifiable surd"}, gen=q03a, orig="√58")
U["Q03_U02"] = dict(type="mechanics (variable velocity: parallel)", method="Equate components; reject negative root.", profile={"answer": "positive integer t"}, gen=q03b, orig="t = 2")
U["Q03_U03"] = dict(type="mechanics (variable velocity: acceleration)", method="Differentiate; i-component = 0.", profile={"answer": "vector; 1 d.p. t"}, gen=q03c, orig="(2t − 3)i + 4tj; t = 1.5")

# Q04 constant vector acceleration: speed at t1, time T at C (x known), then c
Q04P = (((F(16, 10), F(4, 10)), (-14, 1), (22, -48), 5, -8, 15),
        ((F(12, 10), F(8, 10)), (-11, -9), (35, 54), 5, 5, 15),
        ((F(2), F(2)), (-12, -12), (24, 33), 4, -3, 9))
def q04_vals(a, u, r, t1, xc, T):
    vB = (u[0] + a[0]*t1, u[1] + a[1]*t1); s2 = vB[0]**2 + vB[1]**2
    tt = sp.symbols('t'); rts = sp.solve(sp.Rational(a[0].numerator, a[0].denominator)/2*tt**2 + u[0]*tt + r[0] - xc, tt)
    c = r[1] + u[1]*T + a[1]*T*T/2; return vB, s2, rts, c
def q04_stem(a, u, r, t1):
    return ("[In this question, i and j are horizontal unit vectors and position vectors are given relative to a fixed origin O]\n\nA particle P is moving on a smooth horizontal plane.\n\n"
            f"The particle has constant acceleration {vec(*a)} m s⁻²\n\nAt time t = 0, P passes through the point A.\n\nAt time t = {t1} s, P passes through the point B.\n\nThe velocity of P as it passes through A is {vec(*u)} m s⁻¹\n\n")
def q04a():
    out = []
    for a, u, r, t1, xc, T in Q04P:
        vB, s2, *_ = q04_vals(a, u, r, t1, xc, T); assert all(is_int(x) for x in vB) and is_int(s2) and s2 not in (20,) and not sp.sqrt(int(s2)).is_rational and sp.sqrt(int(s2)).is_Mul
        out.append(sh("new acceleration, velocity and time", q04_stem(a, u, r, t1) + "(a) Find the speed of P as it passes through B.\n\n(4)", f"{surd(int(s2))} (= {math.sqrt(s2):.3g}) m s⁻¹",
          ms(("M1", f"v_B = {vec(*u)} + {t1}{vec(*a)}", "M0 if u = 0"), ("A1", f"v_B = {vec(*vB)}"), ("M1", "Pythagoras on their v_B"), ("A1", f"{surd(int(s2))} or awrt {math.sqrt(s2):.3g}")),
          [f"v = u + at = {vec(*u)} + {t1}{vec(*a)} = {vec(*vB)}", f"Speed = √({vB[0]**2} + {vB[1]**2}) = {surd(int(s2))}"], ["Giving the velocity vector, not the speed", "Using u = 0"], cw="Find"))
    return out
def q04b():
    out = []
    for a, u, r, t1, xc, T in Q04P:
        vB, s2, rts, c = q04_vals(a, u, r, t1, xc, T); assert T in rts and len(rts) == 2 and min(rts) < t1 < T and is_int(c) and (T, c) != (10, 10)
        other = [x for x in rts if x != T][0]
        txt = q04_stem(a, u, r, t1) + f"The position vector of A is {vec(*r)} m.\n\nAt time t = T seconds, where T > {t1}, P passes through the point C.\n\nThe position vector of C is ({xc}i + cj) m.\n\n(b) Find the value of T.\n\n(3)\n\n(c) Find the value of c.\n\n(3)"
        out.append(sh("new vectors; other root rejected", txt.replace("(1i", "(i"), f"(b) T = {T}; (c) c = {c}",
          ms(("M1", "Use r = r_A + ut + ½at² and equate i-components for a quadratic in T only"), ("A1", f"{xc} = {r[0]} + ({u[0]})T + {dec(a[0]/2)}T²".replace("+ (−", "− ").replace(")T", "T")), ("A1", f"T = {T}", f"Reject T = {fs(other)} as T > {t1}"),
             ("M1", "(c) Equate j-components with their T"), ("M1", f"Include the initial position: c = {r[1]} + ({u[1]})({T}) + {dec(a[1]/2)}({T})²"), ("A1", f"c = {c}")),
          [f"i: {dec(a[0]/2)}T² + ({u[0]})T + {r[0] - xc} = 0", f"T = {fs(other)} or T = {T}; T > {t1} so T = {T}", f"j: c = {r[1]} + ({u[1] * T}) + {dec(a[1]*T*T/2)} = {c}"],
          ["Leaving out the initial position", f"Choosing the root T = {fs(other)}", "Forgetting the ½ in ½at²"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="mechanics (vectors: suvat speed)", method="v = u + at; Pythagoras.", profile={"givens": "1 d.p. acceleration, integer vectors", "answer": "surd speed"}, gen=q04a, orig="2√5")
U["Q04_U02"] = dict(type="mechanics (vectors: suvat position)", method="Equate i-components to get T (reject root); then j-component for c.", profile={"answer": "integers"}, gen=q04b, orig="T = 10, c = 10")

# Q05 projectile through a point: T, tan quadratic, greatest height
Q05P = (("A small stone", "thrown", 21, 15, 10, 1, 5), ("A golf ball", "hit", 42, 120, 40, 1, 2), ("A football", "kicked", 28, 16, 24, 2, 8))
def q05_vals(V, X, Y, t1, t2):
    k = g*X*X/(2*V*V); s = F(X)/k; assert s == t1 + t2 and k*(t1*t2 - 1) == Y
    s2 = F(t2*t2, 1 + t2*t2); H = V*V*s2/(2*g); xtop = V*V*F(t2, 1 + t2*t2)/g; assert xtop <= X
    return k, H
def q05_stem(obj, verb, V, X, Y):
    n = obj.split()[-1]
    return (f"[Figure 2: the path of the {n} from O on horizontal ground through the point A, which is {X} m horizontally and {Y} m vertically from O; initial speed {V} m s⁻¹ at angle α]\n\n"
            f"{obj} is {verb} with speed {V} m s⁻¹ from a point O on horizontal ground.\n\nAfter moving for T seconds, the {n} passes through the point A.\n\nThe point A is {X} m horizontally and {Y} m vertically from the point O, as shown in Figure 2.\n\n"
            f"The motion of the {n} from O to A is modelled as that of a particle moving freely under gravity.\n\nGiven that the {n} is {verb} at an angle α to the ground, use the model to\n\n")
def tform(X, V):
    q = F(X, V); return f"{q.numerator}/({q.denominator} cos α)"
def q05a():
    out = []
    for obj, verb, V, X, Y, t1, t2 in Q05P:
        q05_vals(V, X, Y, t1, t2); assert F(X, V) != F(10, 7)
        out.append(sh("new speed and point", q05_stem(obj, verb, V, X, Y) + f"(a) show that T = {tform(X, V)}\n\n(2)", f"T = {tform(X, V)}",
          ms(("M1", f"Horizontal motion: {V} cos α × T = {X}", "Condone sin/cos confusion"), ("A1*", f"T = {tform(X, V)}")), [f"{V} cos α × T = {X}", f"T = {X}/({V} cos α) = {tform(X, V)}"], ["Using sin α for horizontal motion"], cw="Show that"))
    return out
def q05b():
    out = []
    for obj, verb, V, X, Y, t1, t2 in Q05P:
        k, H = q05_vals(V, X, Y, t1, t2); p, q = t1 + t2, t1*t2; eq = f"tan² α − {p} tan α + {q} = 0"; assert (p, q) != (4, 3)
        out.append(sh("new speed and point", q05_stem(obj, verb, V, X, Y) + f"(a) show that T = {tform(X, V)}\n\n(b) show that {eq}\n\n(5)", eq,
          ms(("M1", "Vertical motion for an equation in T and α only"), ("A1", f"{Y} = ({V} sin α)T − ½gT²"), ("M1", f"Eliminate T using T = {tform(X, V)}"),
             ("M1", "Use sec² α = 1 + tan² α for an equation in tan α only", f"eg {Y} = {X} tan α − {dec(k)}(1 + tan² α)"), ("A1*", eq)),
          [f"{Y} = {V} sin α × {tform(X, V)} − 4.9 × ({tform(X, V)})²", f"{Y} = {X} tan α − {dec(k)} sec² α", f"{Y} = {X} tan α − {dec(k)} − {dec(k)} tan² α", f"{dec(k)} tan² α − {X} tan α + {dec(Y + k)} = 0 ⇒ {eq}"],
          ["Using sin² + cos² instead of sec² = 1 + tan²", "Sign error on ½gT²"], cw="Show that"))
    return out
def q05c():
    out = []
    for obj, verb, V, X, Y, t1, t2 in Q05P:
        k, H = q05_vals(V, X, Y, t1, t2); assert sf(float(H)) != "36.0"; p, q = t1 + t2, t1*t2
        out.append(sh("new speed and point", q05_stem(obj, verb, V, X, Y) + f"(a) show that T = {tform(X, V)}\n\n(b) show that tan² α − {p} tan α + {q} = 0\n\n(c) find the greatest possible height, in metres, of the {obj.split()[-1]} above the ground as the {obj.split()[-1]} moves from O to A.\n\n(3)",
          f"{sf(float(H))} m", ms(("M1", f"Solve: tan α = {t1} or {t2}; use the larger, tan α = {t2} (sin² α = {fs(F(t2*t2, 1 + t2*t2))})"), ("M1", f"0 = ({V} sin α)² − 2gH with tan α = {t2}"), ("A1", f"H = {sf(float(H))} (m)", "2 or 3 s.f. as g = 9.8")),
          [f"(tan α − {t1})(tan α − {t2}) = 0", f"Larger: tan α = {t2}, sin² α = {fs(F(t2*t2, 1 + t2*t2))}", f"H = {V}² × {fs(F(t2*t2, 1 + t2*t2))} ÷ 19.6 = {sf(float(H))}"],
          ["Using the smaller value of tan α", "Using the height of A instead of the maximum"], cw="Find"))
    return out
def q05d():
    out = []
    for (obj, verb, V, X, Y, t1, t2), ex in zip(Q05P, ("the shape and size of the stone (it is not a particle)", "the spin of the golf ball", "the wind")):
        out.append(sh("new object", q05_stem(obj, verb, V, X, Y) + "The model does not include air resistance.\n\n(d) State one other limitation of the model.\n\n(1)", f"eg {ex}",
          ms(("B1", f"eg {ex}; spin; wind; size or shape of the object; g not exact; motion in 3D", "B0 for mass/weight or for the ground not being horizontal")), ["Think about what the particle model ignores"], ["Repeating air resistance", "Mentioning mass or weight"], cw="State"))
    return out
U["Q05_U01"] = dict(type="mechanics (projectiles: time to a point)", method="Horizontal motion.", profile={"answer": "fraction over cos α"}, gen=q05a, orig="T = 10/(7 cos α)")
U["Q05_U02"] = dict(type="mechanics (projectiles: tan α quadratic)", method="Vertical motion, eliminate T, sec² = 1 + tan².", profile={"answer": "quadratic in tan α, integer roots"}, gen=q05b, orig="tan² α − 4 tan α + 3 = 0")
U["Q05_U03"] = dict(type="mechanics (projectiles: greatest height)", method="Larger root; v² = u² − 2gH.", profile={"answer": "3 s.f. height"}, gen=q05c, orig="36")
U["Q05_U04"] = dict(type="mechanics (modelling limitation)", method="A limitation other than air resistance.", profile={"answer": "a limitation"}, gen=q05d, orig="eg spin, wind")

# Q06 ladder: rod on rough ground against smooth wall (wall on the LEFT in the shadows: friction acts left), with a particle
Q06P = ((1, F(2), F(3, 2), ("C", "D", "D"), "at the end D"), (3, F(1), F(5, 4), ("P", "Q", "R"), "at the midpoint R"), (1, F(3, 2), F(5, 3), ("E", "H", "K"), "at the point K, where EK = (3/2)a"))
def cf(x): return fs(x) if is_int(x) else f"({fs(x)})"
def q06_vals(k, c, tn):
    Sk = (1 + k*c)/2/tn; R = 1 + k; mu = Sk/R; res2 = Sk*Sk + R*R; return Sk, R, mu, res2
def q06_stem(k, c, tn, L, where):
    A, B, C = L; km = "M" if k == 1 else f"{k}M"
    return (f"[Figure 3: a rod {A}{B} with end {A} on horizontal ground and end {B} against a vertical wall to the LEFT of {A}; the rod makes angle θ with the ground; a particle {where.split(',')[0]}]\n\n"
            f"A rod {A}{B} has mass M and length 2a.\n\nA particle of mass {km} is attached to the rod {where}.\n\nThe rod has its end {A} on rough horizontal ground and its end {B} against a smooth vertical wall.\n\n"
            f"The rod makes an angle θ with the ground, as shown in Figure 3.\n\nThe rod is at rest in limiting equilibrium.\n\n")
def q06a():
    out = []
    for k, c, tn, L, where in Q06P:
        A = L[0]; ans = f"Left (towards the wall): the reaction of the wall at {L[1]} acts to the right, so friction at {A} must act to the left to balance it (the rod would slip away from the wall)"
        out.append(sh("mirrored diagram: friction to the left (flipped)", q06_stem(k, c, tn, L, where) + f"(a) State the direction (left or right on Figure 3 above) of the frictional force acting on the rod at {A}. Give a reason for your answer.\n\n(1)", ans,
          ms(("B1", f"Left/towards the wall, with a reason: it balances the wall's reaction, or stops the foot slipping away from the wall", "B0 if they say the rod is moving")), ["Find the direction of the wall's reaction", "Balance horizontal forces"], ["Copying the direction from a diagram with the wall on the other side", "No reason"], cw="State"))
    return out
def q06b():
    out = []
    for k, c, tn, L, where in Q06P:
        A, B, C = L; Sk, *_ = q06_vals(k, c, tn); co = (1 + k*c)/2; km = "" if k == 1 else str(k); assert co != F(1, 2)
        out.append(sh("particle added; new coefficient", q06_stem(k, c, tn, L, where) + f"The magnitude of the normal reaction of the wall on the rod at {B} is S.\n\nThe rod is modelled as being uniform.\n\n(b) By taking moments about {A}, show that\n\nS = {cf(co)}Mg cot θ\n\n(3)",
          f"S = {cf(co)}Mg cot θ", ms(("M1", f"Take moments about {A}", "Correct number of terms, condone sin/cos confusion"), ("A1", f"S × 2a sin θ = Mga cos θ + {km}Mg × {cf(c)}a cos θ".replace("× 1a", "× a")), ("A1*", f"S = {cf(co)}Mg cot θ")),
          [f"M({A}): S(2a sin θ) = Mg(a cos θ) + {km}Mg({cf(c)}a cos θ)".replace("(1a", "(a"), f"2S sin θ = {cf(1 + k*c)}Mg cos θ", f"S = {cf(co)}Mg cot θ"], ["Leaving out the particle's moment", "Using sin θ for the weight's moment arm"], cw="Show that"))
    return out
def q06c():
    out = []
    for k, c, tn, L, where in Q06P:
        A, B, C = L; Sk, R, mu, res2 = q06_vals(k, c, tn); co = (1 + k*c)/2; assert mu != F(2, 3)
        rs = sp.nsimplify(sp.sqrt(sp.Rational(res2.numerator, res2.denominator))); rss = str(rs).replace('sqrt(', '√').replace(')', '').replace('*', '')
        out.append(sh("particle added; new tan θ", q06_stem(k, c, tn, L, where) + f"The magnitude of the normal reaction of the wall on the rod at {B} is S, where S = {cf(co)}Mg cot θ\n\nThe coefficient of friction between the rod and the ground is μ\n\nGiven that tan θ = {fs(tn)}\n\n(c) find the value of μ\n\n(5)\n\n(d) find, in terms of M and g, the magnitude of the resultant force acting on the rod at {A}.\n\n(3)",
          f"(c) μ = {fs(mu)}; (d) ({rss})Mg (= {float(rs):.3g}Mg)",
          ms(("B1", f"Resolve vertically: R = {R}Mg"), ("B1", "Resolve horizontally: F = S"), ("B1", "F = μR"), ("dM1", f"{cf(Sk)}Mg = μ × {R}Mg", "Dependent on the three B marks"), ("A1", f"μ = {fs(mu)} oe"),
             ("M1", "(d) Pythagoras: √(F² + R²)"), ("M1", f"√(({cf(Sk)}Mg)² + ({R}Mg)²)"), ("A1", f"({rss})Mg or {float(rs):.3g}Mg")),
          [f"cot θ = {fs(1/tn)}, so S = {cf(Sk)}Mg", f"R = {R}Mg, F = S = {cf(Sk)}Mg", f"μ = {cf(Sk)} ÷ {R} = {fs(mu)}", f"Resultant = Mg√({fs(Sk*Sk)} + {R*R}) = ({rss})Mg"],
          ["Forgetting the particle's weight in R", "Giving only the friction or only R in (d)", "Using tan θ instead of cot θ"], cw="Find"))
    return out
def q06e():
    E = (("In a new model, the rod is modelled as being non-uniform, with its centre of mass closer to {A} than it is to {B}.", "smaller", "the moment of the rod's weight about {A} would be smaller"),
         ("In a new model, the particle is moved so that it is attached at the end {B} instead.", "larger", "the moment of the particle's weight about {A} would be larger"),
         ("In a new model, the particle is moved so that it is attached at the midpoint of the rod instead.", "smaller", "the particle's weight would have a smaller moment about {A}"))
    out = []
    for (k, c, tn, L, where), (new, word, why) in zip(Q06P, E):
        A, B, C = L; co = (1 + k*c)/2; new = new.format(A=A, B=B); why = why.format(A=A)
        out.append(sh(("change makes S " + word) + (" (flipped)" if word != "larger" else ""), q06_stem(k, c, tn, L, where) + f"In the initial model the rod is uniform, and S = {cf(co)}Mg cot θ\n\n{new}\n\nA new value for S is calculated using this new model, with tan θ = {fs(tn)}\n\n(e) State whether this new value for S is larger, smaller or equal to the value that S would take using the initial model. Give a reason for your answer.\n\n(1)",
          f"{word.capitalize()}, as {why}", ms(("B1", f"{word.capitalize()} with a reason: {why}")), ["Compare moments about the foot of the rod"], ["Saying equal because the weight is unchanged", "No reason"], cw="State"))
    return out
U["Q06_U01"] = dict(type="mechanics (ladder: friction direction)", method="Friction balances the wall reaction.", profile={"answer": "direction with reason"}, gen=q06a, orig="right")
U["Q06_U02"] = dict(type="mechanics (ladder: moments about the foot)", method="Moments about A.", profile={"answer": "fraction × Mg cot θ"}, gen=q06b, orig="S = ½Mg cot θ")
U["Q06_U03"] = dict(type="mechanics (ladder: limiting friction, resultant)", method="Resolve, F = μR, Pythagoras.", profile={"answer": "fraction μ; surd × Mg"}, gen=q06c, orig="μ = 2/3; (√13/3)Mg")
U["Q06_U04"] = dict(type="mechanics (ladder: modelling change)", method="Compare moments about the foot.", profile={"answer": "larger/smaller with reason"}, gen=q06e, orig="larger")
