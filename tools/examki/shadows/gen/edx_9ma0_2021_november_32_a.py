"""ExamKI shadows for EDX_9MA0_2021_NOVEMBER_32 part a (Q01_U01 to Q03_U02). 3 shadows per unit."""
from ek9 import *
import sympy as sp
U = {}; SKIP = {}

def vec(a, b):
    a, b = F(a), F(b)
    ai = "i" if a == 1 else ("−i" if a == -1 else f"{dec(a)}i".replace("-", "−"))
    bj = ("j" if abs(b) == 1 else f"{dec(abs(b))}j")
    if a == 0: return f"{'−' if b < 0 else ''}{bj}"
    if b == 0: return ai
    return f"{ai} {'−' if b < 0 else '+'} {bj}"
def vp(a, b): return f"({vec(a, b)})"

# ---------- Q01 ----------
# (a, u, r0, t1, T)
Q01P = (((4, -5), (3, 0), (2, 3), 2, 3),
        ((2, -7), (5, 0), (3, 2), 4, 3),
        ((4, -1), (2, 0), (1, 4), 3, 5))
def q01_vals(a, u, r0, t1, T):
    v = (u[0] + a[0]*t1, u[1] + a[1]*t1)
    r = (r0[0] + u[0]*T + F(a[0]*T*T, 2), r0[1] + u[1]*T + F(a[1]*T*T, 2))
    return v, r
def q01_stem(a, u):
    return f"A particle P moves with constant acceleration {vp(*a)} m s⁻²\n\nAt time t = 0, P is moving with velocity {vec(*u)} m s⁻¹\n\n"
def q01a():
    out = []
    for a, u, r0, t1, T in Q01P:
        v, r = q01_vals(a, u, r0, t1, T); assert v != (8, -6) and a[1] < 0 and v[1] < 0 and all(is_int(x) for x in v)
        out.append(sh("new acceleration, velocity and time", q01_stem(a, u) + f"(a) Find the velocity of P at time t = {t1} seconds.\n\n(2)", f"{vec(*v)} m s⁻¹",
          ms(("M1", f"Use v = u + at with the given values, eg {vec(*u)} + {t1}{vp(*a)}", "Condone one arithmetic slip"), ("A1", f"{vec(*v)}")),
          [f"v = u + at = {vec(*u)} + {t1}{vp(*a)}", f"v = {vec(*v)}"], ["Using t as the time but forgetting to multiply the acceleration by t", "Adding the components together to give a speed"], cw="Find"))
    return out
def q01b():
    out = []
    for a, u, r0, t1, T in Q01P:
        v, r = q01_vals(a, u, r0, t1, T); assert r != (22, F(-25, 2)) and not is_int(r[1]) and r[1] < 0
        ha = (F(a[0]*T*T, 2), F(a[1]*T*T, 2))
        out.append(sh("new acceleration, velocity, position and time", q01_stem(a, u) + f"At time t = 0, the position vector of P relative to a fixed origin O is {vp(*r0)} m.\n\n(b) Find the position vector of P relative to O at time t = {T} seconds.\n\n(2)",
          f"{vp(*r)} m",
          ms(("M1", f"Use r = r₀ + ut + ½at² with the initial position included, eg {vp(*r0)} + {T}({vec(*u)}) + ½ × {T}²{vp(*a)}", "M0 if the initial position is omitted"), ("A1", f"{vec(*r)}")),
          [f"r = r₀ + ut + ½at² = {vp(*r0)} + {T}({vec(*u)}) + ½ × {T*T}{vp(*a)}", f"r = {vec(*r)}"], ["Leaving out the initial position vector", "Forgetting the ½ in ½at²", "Using v = u + at to find a velocity, not a position"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (vectors: constant acceleration velocity)", method="v = u + at with vectors.", profile={"givens": "integer vector components", "answer": "integer vector with a negative j-component"}, gen=q01a, orig="8i − 6j")
U["Q01_U02"] = dict(type="mechanics (vectors: constant acceleration position)", method="r = r0 + ut + ½at².", profile={"givens": "integer vectors", "answer": "i integer, j to 1 d.p. negative"}, gen=q01b, orig="22i − 12.5j")

# ---------- Q02 ----------
# (nouns, k, (sin, cos), tan string, mu)
Q02P = (("stone", 2, (F(4, 5), F(3, 5)), "4/3", F(1, 3)),
        ("parcel", 4, (F(3, 5), F(4, 5)), "3/4", F(1, 4)),
        ("block", 3, (F(4, 5), F(3, 5)), "4/3", F(1, 2)))
def q02_vals(k, sc, mu):
    s, c = sc; num = k*s - mu*k*c - 1; assert num > 0
    return F(num, k + 1), s, c
def q02_stem(n, k, tan, mu, plane=True):
    N = n
    return (f"[Figure 1: a plane inclined at angle α to the horizontal. A {N} A of mass {k}m rests on the plane. A light string is attached to A, runs parallel to a line of greatest slope up the plane and passes over a small smooth pulley P fixed at the top of the plane. A {N} B of mass m hangs freely below P at the other end of the string.]\n\n"
            f"A small {N} A of mass {k}m is attached to one end of a string.\n\nA small {N} B of mass m is attached to the other end of the string.\n\nInitially A is held at rest on a fixed rough plane.\n\nThe plane is inclined to the horizontal at an angle α, where tan α = {tan}\n\n"
            f"The string passes over a pulley P that is fixed at the top of the plane.\n\nThe part of the string from A to P is parallel to a line of greatest slope of the plane.\n\n{N.capitalize()} B hangs freely below P, as shown in Figure 1.\n\nThe coefficient of friction between A and the plane is {fs(mu)}\n\n"
            f"{N.capitalize()} A is released from rest and begins to move down the plane.\n\nThe {N}s are modelled as particles.\n\nThe pulley is modelled as being small and smooth.\n\nThe string is modelled as being light and inextensible.\n\n")
def ag(a): return f"({fs(a)})g"
def q02a():
    out = []
    for n, k, sc, tan, mu in Q02P:
        a, s, c = q02_vals(k, sc, mu); assert a != F(1, 10) and F(sc[0], sc[1]) == F(*map(int, tan.split("/")))
        R = k*c; Fr = mu*R; ext = k*s - Fr - 1
        assert ext == (k + 1)*a
        txt = q02_stem(n, k, tan, mu) + f"Using the model for the motion of the system before B reaches the pulley,\n\n(a) write down an equation of motion for A\n\n(2)\n\n(b) show that the acceleration of A is {ag(a)}\n\n(7)"
        eqA = f"{k}mg sin α − F − T = {k}ma"
        out.append(sh("new masses, angle and friction", txt, f"(a) {eqA}; (b) a = {ag(a)}",
          ms(("M1", "(a) Equation of motion for A in T and a with the correct number of terms", "Condone sign errors and sin/cos confusion"), ("A1", f"{eqA}", "Allow −a for a in both equations"),
             ("M1", "(b) Resolve perpendicular to the plane", "Allow if seen in (a)"), ("A1", f"R = {k}mg cos α"), ("B1", f"F = {fs(mu)}R", "Seen anywhere"),
             ("M1", "Equation of motion for B in T and a, or the equation for the whole system", "Condone sign errors"), ("A1", f"T − mg = ma (or {k}mg sin α − F − mg = {k}ma + ma)"),
             ("DM1", "Complete method to solve for a", "Dependent on both previous M1 marks"), ("A1*", f"a = {ag(a)}", "Correct answer correctly obtained")),
          [f"A: {eqA}", f"R = {k}mg cos α = {fs(R)}mg, so F = {fs(mu)}R = {fs(Fr)}mg", "B: T − mg = ma", f"Add: {k}mg sin α − F − mg = {k + 1}ma, i.e. {fs(k*s)}mg − {fs(Fr)}mg − mg = {k + 1}ma", f"{fs(ext)}mg = {k + 1}ma, so a = {ag(a)}"],
          ["Taking the tension in B's equation as mg", "Using cos α for the component of weight down the plane", f"Using F = {fs(mu)} × {k}mg sin α", "Leaving out F from the equation for A"], cw="Show that"))
    return out
def q02c():
    out = []
    for n, k, sc, tan, mu in Q02P:
        a, s, c = q02_vals(k, sc, mu); assert a != F(1, 10)
        txt = q02_stem(n, k, tan, mu) + f"Using the model, the acceleration of A is {ag(a)}\n\n(c) Describe the velocity-time graph for the motion of B, from the instant when A is released from rest to the instant just before B reaches the pulley, stating its shape, where it starts and its gradient, and explaining your answer.\n\n(2)"
        out.append(sh("new masses, angle and friction", txt, f"A straight line from the origin with positive gradient {ag(a)}; the acceleration of B is constant",
          ms(("B1", f"Straight line starting at the origin, positive gradient {ag(a)}", "B0 if the line ends with a vertical line"), ("DB1", "Constant acceleration (of B), or equivalent", "Dependent on the first B1")),
          ["B starts from rest so the line starts at the origin", f"B moves upwards with the same constant acceleration {ag(a)} as A, since the string is light and inextensible", "Constant acceleration means a straight line"],
          ["Drawing a horizontal line (constant velocity)", "Drawing a curve", "Starting the line above the origin"], cw="Describe"))
    return out
U["Q02_U01"] = dict(type="mechanics (connected particles, rough inclined plane, show that)", method="N2L for A, R and F = μR, N2L for B or whole system; solve for a.", profile={"givens": "integer mass multiple, 3-4-5 angle, fraction μ", "answer": "fraction of g, not 1/10"}, gen=q02a, orig="3mg sin α − F − T = 3ma; a = g/10")
U["Q02_U02"] = dict(type="mechanics (v-t graph description for connected particles)", method="Constant acceleration gives a straight line through the origin.", profile={"answer": "straight line with stated gradient"}, gen=q02c, orig="straight line from origin, positive gradient; constant acceleration")
SKIP["Q02_U03"] = "1-mark recall of a standard modelling comment (tension differs on each side when the string has mass); changing the setting would test a different fact"

# ---------- Q03 ----------
# (c, tan theta, mu)
Q03P = ((F(3, 2), F(3, 2), F(3, 5)), (F(2, 3), F(4, 3), F(3, 10)), (F(4, 3), F(10, 3), F(2, 5)))
def q03_stem(c, ):
    arm = f"{fs(c)}a" if c.denominator == 1 else f"{c.numerator}a/{c.denominator}"
    return (f"[Figure 2: a beam AB of length 2a with end A on rough horizontal ground and end B against a smooth vertical wall. The beam makes an angle θ with the horizontal and the wall is on the same side as B.]\n\n"
            f"A beam AB has mass m and length 2a.\n\nThe centre of mass of the beam is at the point G, where AG = {arm}.\n\nThe beam rests in equilibrium with A on rough horizontal ground and with B against a smooth vertical wall.\n\n"
            f"The beam is inclined to the horizontal at an angle θ.\n\nThe coefficient of friction between the beam and the ground is μ\n\nThe beam is modelled as a rod resting in a vertical plane that is perpendicular to the wall.\n\n")
def q03_vals(c, tn, mu):
    cot = 1/tn; S = c/2*cot; k = S + mu; assert mu > S and k != F(9, 10) and c/2 != F(1, 2) and terminates(k) and terminates(S)
    return cot, S, k
def q03a():
    out = []
    for c, tn, mu in Q03P:
        cot, S, k = q03_vals(c, tn, mu); co = c/2
        txt = q03_stem(c) + f"Using the model,\n\n(a) show that μ ≥ ({fs(co)})cot θ\n\n(5)"
        arm = f"({fs(c)})a"
        out.append(sh("new centre of mass position", txt, f"μ ≥ ({fs(co)})cot θ",
          ms(("M1", "Moments equation about a suitable point with the correct terms (M1A0 for a moments inequality)", "Condone sign errors and sin/cos confusion"),
             ("A1", f"M(A): mg × {arm} cos θ = S × 2a sin θ, where S is the reaction at B"), ("B1", "Resolving: R = mg and F = S"),
             ("DM1", "Use their equations and F ≤ μR to give an inequality in μ and θ only", "Allow M1 for F = μR giving an equation in μ and θ only"), ("A1*", f"μ ≥ ({fs(co)})cot θ", "A0 if F = μR is used anywhere")),
          [f"M(A): mg × {arm} cos θ = S × 2a sin θ, so S = ({fs(co)})mg cot θ", "Resolve vertically: R = mg; horizontally: F = S", f"F ≤ μR gives ({fs(co)})mg cot θ ≤ μmg", f"μ ≥ ({fs(co)})cot θ"],
          ["Using F = μR instead of F ≤ μR", "Taking AG as a instead of the distance given", "Using sin θ in place of cos θ for the weight's moment arm"], cw="Show that"))
    return out
def q03b():
    out = []
    for c, tn, mu in Q03P:
        cot, S, k = q03_vals(c, tn, mu); co = c/2; arm = f"({fs(c)})a"
        txt = (q03_stem(c) + f"A horizontal force of magnitude kmg, where k is a constant, is now applied to the beam at A.\n\nThis force acts in a direction that is perpendicular to the wall and towards the wall.\n\n"
               f"Given that tan θ = {fs(tn)}, μ = {fs(mu)} and the beam is now in limiting equilibrium,\n\n(b) use the model to find the value of k.\n\n(5)")
        out.append(sh("new centre of mass, angle and friction", txt, f"k = {dec(k)}",
          ms(("M1", "Moments equation about a suitable point with the correct terms", "Condone sign errors"), ("A1", f"M(A): mg × {arm} cos θ = N × 2a sin θ, where N is the reaction of the wall at B"),
             ("B1", f"Horizontal: N = kmg − F, or vertical R = mg, with F = μR = {fs(mu)}mg"), ("DM1", "Use their equations with trig substituted to solve for k, which must be numerical", "Dependent on M1"), ("A1", f"k = {dec(k)}", "cao")),
          [f"M(A): N = ({fs(co)})mg cot θ = ({fs(co)}) × {fs(cot)} × mg = {dec(S)}mg", f"Vertical: R = mg, so F = {fs(mu)}mg (limiting, acting away from the wall)", f"Horizontal: kmg = N + F = {dec(S)}mg + {dec(mu)}mg", f"k = {dec(k)}"],
          ["Putting the friction in the wrong direction, so k = N − μ", "Using the old value of friction F = S", "Using tan θ where cot θ is needed", "Including the applied force in the moments about A"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="mechanics (statics: ladder, show that friction bound)", method="Moments about A, resolve, use F ≤ μR.", profile={"givens": "algebraic with fractional AG", "answer": "μ ≥ fraction × cot θ"}, gen=q03a, orig="μ ≥ (1/2)cot θ")
U["Q03_U02"] = dict(type="mechanics (statics: limiting equilibrium with extra force)", method="Moments about A for the wall reaction, N = kmg − F with F = μR, solve for k.", profile={"givens": "fractions tan θ and μ", "answer": "decimal k, 1-2 d.p."}, gen=q03b, orig="k = 0.9")
