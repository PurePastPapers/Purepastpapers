"""ExamKI shadows for EDX_9MA0_2024_JUNE_32 (part a: Q01_U01 to Q04_U01). 3 shadows per unit. g = 9.8."""
from common import *
import sympy as sp
U = {}; SKIP = {}
g = F(98, 10)
def sf(v, n=3):
    s = f"{v:#.{n}g}"; return s.rstrip('.')
def nt(x): return not terminates(x)
def fr(x):
    x = F(x); return str(x.numerator) if x.denominator == 1 else f"({x.numerator}/{x.denominator})"

# ---------- Q01: normal reaction, limiting friction ----------
Q01P = ((F(7, 10), F(3, 7), "block", "rough horizontal table"), (F(12, 10), F(5, 12), "crate", "rough horizontal floor"), (F(4, 10), F(3, 8), "particle", "rough horizontal plane"))
def q01():
    out = []
    for m, mu, obj, surf in Q01P:
        R = m*g; X = mu*R
        assert R == F(98, 10)*m and terminates(R) and terminates(X) and X != F(14, 10) and R != F(49, 10) and m != F(1, 2)
        txt = (f"[Figure 1: a {obj} P of mass {dec(m)} kg at rest on a {surf}, shown as a point on a horizontal line.]\n\nA {obj} P of mass {dec(m)} kg is at rest on a {surf}.\n\n"
               f"(a) Find the magnitude of the normal reaction of the surface on P.\n\n(1)\n\n"
               f"The coefficient of friction between P and the surface is {fs(mu)}\n\nA horizontal force of magnitude X newtons is applied to P.\n\nGiven that P is now in limiting equilibrium,\n\n(b) find the value of X.\n\n(2)")
        out.append(sh("new mass, coefficient and context", txt, f"(a) R = {dec(R)} N; (b) X = {dec(X)}",
          ms(("B1", f"(a) R = {dec(m)}g = {dec(R)} (N)", "Must be positive; B0 for a fraction"),
             ("M1", f"(b) Use F = μR with their R: X = {fs(mu)} × {dec(R)}", "Must use a numerical R; a correct restart is allowed"),
             ("A1", f"X = {dec(X)}", "Decimal answer required; A0 for a fraction")),
          [f"R = {dec(m)} × 9.8 = {dec(R)}", "Limiting equilibrium: F = μR and X = F", f"X = {fs(mu)} × {dec(R)} = {dec(X)}"],
          ["Leaving g out of the weight, giving R = " + dec(m), "Using μ = R/F or X = R/μ", "Using g = 9.81 (penalised once)"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (equilibrium with friction)", method="R = mg; limiting friction F = μR equals the applied force.", profile={"givens": "1 d.p. mass, fractional coefficient", "answer": "2 d.p. R and X"}, gen=q01, orig="4.9; 1.4")

# ---------- Q02_U01: acceleration from speed-time graph ----------
Q02AP = ((8, 5, "A sprinter", "sprinter"), (9, 5, "A cyclist", "cyclist"), (12, 8, "A skier", "skier"))
def q02a():
    out = []
    for V, t1, who, n in Q02AP:
        a = F(V, t1); assert terminates(a) and a != F(5, 2) and nt(a) is False
        txt = (f"[Figure 2: a speed-time graph for the first part of the motion. The line starts at the origin and rises in a straight line to a speed of {V} m s⁻¹ at t = {t1}.]\n\n"
               f"{who} is modelled as starting from rest at time t = 0 and accelerating at a constant rate, reaching a speed of {V} m s⁻¹ at t = {t1} (time in seconds).\n\n"
               f"Using the model, find the acceleration of the {n} during the first {t1} s, stating the units of your answer.\n\n(2)")
        out.append(sh("new speed, time and context", txt, f"{dec(a)} m s⁻²",
          ms(("M1", f"Any complete method to find a, eg a = {V}/{t1} or {V} = a × {t1}", "Ignore units at this stage"), ("A1", f"{dec(a)} (or equivalent) with units m s⁻², m/s², m/s/s", "Units are needed")),
          [f"Gradient of the graph = change in speed ÷ time", f"a = {V} ÷ {t1} = {dec(a)} m s⁻²"], ["Missing or wrong units (m s⁻¹)", f"Dividing {t1} by {V}"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="mechanics (speed-time graph: gradient)", method="Acceleration = change in speed / time, with units.", profile={"givens": "integers", "answer": "terminating decimal with units"}, gen=q02a, orig="2.5 m s⁻²")

# ---------- Q02_U02: area under graph, find final speed ----------
Q02BP = ((8, 5, 17, 26, 175, "A sprinter", "sprinter"), (9, 6, 19, 25, 190, "A skier", "skier"), (12, 4, 15, 21, 200, "A cyclist", "cyclist"))
def q02b():
    out = []
    for V, t1, t2, T, d, who, n in Q02BP:
        d1 = F(V*t1, 2) + V*(t2 - t1); rem = d - d1; U_ = F(2*rem, T - t2) - V
        assert is_int(d1) and 0 < U_ < V and nt(U_) and U_ != F(10, 3) and d1 < d and F(V + U_, 2)*(T - t2) == rem
        lo = sf(float(U_), 3)
        txt = (f"[Figure 2: a speed-time graph. The line rises straight from the origin to speed {V} m s⁻¹ at t = {t1}, stays level at {V} m s⁻¹ until t = {t2}, then falls straight to speed U m s⁻¹ at t = {T}.]\n\n"
               f"The graph models the motion of {who.lower()} in a {d} m race that takes {T} s.\n\nThe {n}\n\n"
               f"• starts from rest at time t = 0 and accelerates at a constant rate, reaching a speed of {V} m s⁻¹ at t = {t1}\n"
               f"• then moves at a constant speed of {V} m s⁻¹ from t = {t1} to t = {t2}\n"
               f"• then decelerates at a constant rate from t = {t2} to t = {T}, crossing the finishing line with speed U m s⁻¹\n\n"
               f"Using the model,\n\n(b) find the distance covered by the {n} during the first {t2} s of the race,\n\n(3)\n\n(c) find the value of U.\n\n(3)")
        out.append(sh("new race data and context", txt, f"(b) {d1} m; (c) U = {fs(U_)} (awrt {lo})",
          ms(("M1", f"(b) Find the total area from t = 0 to t = {t2}, with correct structure", f"eg triangle + rectangle, trapezium, or ({t2} × {V}) − triangle"),
             ("A1", f"Correct unsimplified expression, eg ½ × {t1} × {V} + {t2 - t1} × {V}"), ("A1", f"{d1} (m)", "Ignore units; correct answer only scores 3/3"),
             ("M1", f"(c) Area from t = {t2} to t = {T} = {d} − their {d1} = {rem}, with correct structure", "M0 if (V − U) is used in place of (V + U) in a trapezium"),
             ("A1ft", f"Correct equation in U only, eg ½ × {T - t2} × ({V} + U) = {rem}", f"ft their {d1}"), ("A1", f"U = {fs(U_)}, accept {lo} or better", "Ignore units")),
          [f"First {t1} s: ½ × {t1} × {V} = {F(V*t1, 2)}", f"From t = {t1} to t = {t2}: {t2 - t1} × {V} = {V*(t2 - t1)}", f"Distance in first {t2} s = {d1} m", f"Remaining distance = {d} − {d1} = {rem}",
           f"½ × {T - t2} × ({V} + U) = {rem}, so {V} + U = {fs(F(2*rem, T - t2))}", f"U = {fs(U_)} = {lo} (3 s.f.)"],
          [f"Using {V} instead of ({V} + U) for the last section, or ({V} − U)", "Using one suvat equation for the whole motion", "Forgetting the triangle for the acceleration phase"], cw="Find"))
    return out
U["Q02_U02"] = dict(type="mechanics (speed-time graph: areas)", method="Area to t2 by triangle + rectangle; remaining area as a trapezium gives U.", profile={"givens": "integers", "answer": "integer distance; non-terminating fraction U (3 s.f.)"}, gen=q02b, orig="160; 3 1/3")

# ---------- Q03_U01: incline, show acceleration ----------
Q03P = ((8, 15, 17), (3, 4, 5), (20, 21, 29))
def q03a():
    out = []
    for p, q, h in Q03P:
        assert p*p + q*q == h*h and (p, q) != (5, 12)
        mu_max = F(p, q)
        txt = (f"[Figure 3: a particle P of mass m on a rough plane inclined at angle α to the horizontal.]\n\nA particle P of mass m is held at rest at a point on a rough inclined plane, as shown in Figure 3.\n\nIt is given that\n\n"
               f"• the plane is inclined to the horizontal at an angle α, where tan α = {p}/{q}\n• the coefficient of friction between P and the plane is μ, where μ < {p}/{q}\n\n"
               f"The particle P is released from rest and slides down the plane.\nAir resistance is modelled as being negligible.\n\nUsing the model,\n\n"
               f"(a) find, in terms of m and g, the magnitude of the normal reaction of the plane on P,\n\n(2)\n\n(b) show that, as P slides down the plane, the acceleration of P down the plane is\n\n(1/{h})g({p} − {q}μ)\n\n(4)")
        out.append(sh("new plane angle", txt, f"(a) R = {q}mg/{h}; (b) a = g({p} − {q}μ)/{h}",
          ms(("M1", "(a) Resolve perpendicular to the plane: R = mg cos α", "Correct number of terms, condone sin/cos confusion"), ("A1", f"R = {q}mg/{h}", "Accept decimal equivalent to 3 s.f. or better; must be positive"),
             ("M1", "(b) Equation of motion down the plane", "Correct number of terms, condone sin/cos confusion and sign errors; M0 if g is used for a"), ("A1", "mg sin α − F = ma, or equivalent"),
             ("M1", "Use F = μR with their R", "M0 if F = μ alone"), ("A1*", f"a = g({p} − {q}μ)/{h}", f"Given answer; needs one further line with sin α = {p}/{h} and cos α = {q}/{h} substituted")),
          [f"tan α = {p}/{q} gives sin α = {p}/{h}, cos α = {q}/{h}", f"R = mg cos α = {q}mg/{h}", f"ma = mg sin α − F = mg × {p}/{h} − μ × {q}mg/{h}", f"a = g({p} − {q}μ)/{h}"],
          ["Using mg sin α for R", "Using F = μmg instead of μR", "Sign error in the equation of motion"], cw="Show that"))
    return out
U["Q03_U01"] = dict(type="mechanics (inclined plane with friction)", method="R = mg cos α; N2L down the plane with F = μR; substitute exact trig ratios.", profile={"givens": "Pythagorean triple tan α", "answer": "fraction times mg; expression in μ"}, gen=q03a, orig="12mg/13; (1/13)g(5 − 12μ)")

# ---------- Q03_U02: interpret friction threshold ----------
def q03b():
    out = []
    p, q, h = 8, 15, 17; mu = F(8, 15); u0 = 3
    assert mu == F(p, q)
    out.append(sh("projected down the plane with μ = tan α (flipped outcome)",
      f"A particle P of mass m is on a rough plane inclined to the horizontal at an angle α, where tan α = {p}/{q}\n\nThe coefficient of friction between P and the plane is μ, where μ = {p}/{q}\n\nThe particle P is projected down the plane with speed {u0} m s⁻¹. Air resistance is modelled as being negligible.\n\nUsing the model, state what happens to P as it moves down the plane.\n\n(1)",
      f"P moves down the plane at constant speed ({u0} m s⁻¹)",
      ms(("B1", f"P continues to move with constant speed {u0} m s⁻¹ (zero acceleration, so no change in speed)", "Accept 'constant velocity'; B0 for 'it stays at rest' or 'it accelerates'")),
      ["Component of weight down the plane = mg sin α = (8/17)mg", "Maximum friction = μR = (8/15) × (15/17)mg = (8/17)mg", "Forces balance down the plane, so a = 0"], ["Saying it stays at rest", "Saying it slows down because friction acts"], cw="State"))
    p, q = 3, 4; mu = F(4, 5); u0 = 2
    assert mu > F(p, q)
    out.append(sh("projected down the plane with μ > tan α",
      f"A particle P of mass m is on a rough plane inclined to the horizontal at an angle α, where tan α = {p}/{q}\n\nThe coefficient of friction between P and the plane is μ, where μ = {fs(mu)}\n\nThe particle P is projected down the plane with speed {u0} m s⁻¹. Air resistance is modelled as being negligible.\n\nUsing the model, state what happens to P.\n\n(1)",
      "P slows down (decelerates) and comes to rest, then stays at rest",
      ms(("B1", "P decelerates and stops (and then remains at rest)", "Ignore reasons but not contradictions")),
      ["mg sin α = (3/5)mg", "Maximum friction = μR = (4/5) × (4/5)mg = (16/25)mg, which is greater than (15/25)mg", "Friction exceeds the weight component, so P decelerates until it stops"], ["Saying it moves at constant speed", "Saying it accelerates down the plane"], cw="State"))
    p, q = 7, 24; mu = F(1, 4)
    assert mu < F(p, q)
    out.append(sh("released from rest with μ < tan α",
      f"A particle P of mass m is held at rest on a rough plane inclined to the horizontal at an angle α, where tan α = {p}/{q}\n\nThe coefficient of friction between P and the plane is μ, where μ = {fs(mu)}\n\nThe particle P is released from rest. Air resistance is modelled as being negligible.\n\nUsing the model, state what happens to P.\n\n(1)",
      "P slides down the plane with a constant acceleration (it accelerates down the slope)",
      ms(("B1", "P moves (slides) down the plane, accelerating", "B0 for 'stays at rest'")),
      ["mg sin α = (7/25)mg", "Maximum friction = μR = (1/4) × (24/25)mg = (6/25)mg, which is less than (7/25)mg", "Weight component exceeds maximum friction, so P accelerates down the plane"], ["Saying it stays at rest because there is friction", "Comparing μ with sin α instead of tan α"], cw="State"))
    return out
U["Q03_U02"] = dict(type="mechanics (friction threshold interpretation)", method="Compare μ with tan α to decide whether P moves, slows or accelerates.", profile={"givens": "tan α and μ as fractions", "answer": "qualitative statement"}, gen=q03b, orig="P stays at rest")

# ---------- Q04: position vector r = c t^a i - k t^b j ----------
def pw(t, e):
    v = sp.Integer(t)**sp.Rational(e.numerator, e.denominator); assert v.is_Rational; return F(int(v.p), int(v.q))
def tp(e):
    e = F(e)
    if e == 0: return ""
    if e == 1: return "t"
    if e == 2: return "t²"
    if e.denominator == 1: return f"t^{e.numerator}".replace("-", "−")
    return f"t^({e.numerator}/{e.denominator})".replace("-", "−")
def term(co, e, var):
    co = F(co); neg = co < 0; c = abs(co)
    s = (fs(c) if c.denominator == 1 else f"({fs(c)})") if c != 1 or F(e) == 0 else ""
    if c.denominator == 1 and c != 1: s = str(c)
    return neg, f"{s}{tp(e)}{var}"
def vecstr(cx, ex, cy, ey):
    """cx t^ex i + cy t^ey j, as text."""
    nx, sx = term(cx, ex, "i"); ny, sy = term(cy, ey, "j")
    return f"{'−' if nx else ''}{sx} {'−' if ny else '+'} {sy}"
def surdform(s2):
    S = sp.sqrt(sp.Rational(s2.numerator, s2.denominator)); co, rad = S.as_coeff_Mul()
    assert S.is_Mul and not S.is_Rational
    r = str(rad.args[0]); n, d = int(co.p), int(co.q)
    top = (f"{n}" if n != 1 else "") + f"√{r}"
    return top + (f"/{d}" if d != 1 else ""), float(S)
Q04P = ((F(1, 2), F(2), 9, 7, 36, "bearing"), (F(1, 2), F(3, 2), 9, 5, 144, "bearing"), (F(1, 2), F(3, 2), 4, 9, 16, "bearing"))
def q04():
    out = []
    for a, b, t0, c, T, _ in Q04P:
        k = c*pw(t0, a)/pw(t0, b)
        assert c != 3 and t0 != 4 or (a, b) != (F(1, 2), F(2)) and T != 9 and T >= 1 and t0 >= 1
        X, Y = c*pw(t0, a), k*pw(t0, b); assert X == Y and X > 0
        vx, vy = c*a*pw(t0, a - 1), k*b*pw(t0, b - 1); s2 = vx**2 + vy**2; sd, sv = surdform(s2)
        ax, ay = c*a*(a - 1)*pw(T, a - 2), k*b*(b - 1)*pw(T, b - 2); n = ay/(-ax); assert ax < 0 and ay > 0 and n.denominator == 1 and n != 27 and T != 9
        # general acceleration direction equation in T
        cxa, cya = c*a*(a - 1), k*b*(b - 1); ea, eb = a - 2, b - 2
        kk = fr(k)
        txt = ("In this question you must show all stages of your working.\nSolutions relying entirely on calculator technology are not acceptable.\n\n"
               "[In this question, i is a unit vector due east and j is a unit vector due north. Position vectors are given relative to a fixed origin O.]\n\n"
               f"At time t seconds, t ≥ 1, the position vector of a particle P is r metres, where\n\nr = c {tp(a)} i − {kk}{tp(b)} j\n\nand c is a constant.\n\n"
               f"When t = {t0}, the bearing of P from O is 135°\n\n(a) Show that c = {c}\n\n(3)\n\n(b) Find the speed of P when t = {t0}\n\n(4)\n\n"
               f"When t = T, P is accelerating in the direction of (−i − {n}j).\n\n(c) Find the value of T.\n\n(4)")
        vxs = vecstr(c*a, a - 1, -k*b, b - 1); axs = vecstr(cxa, ea, -cya, eb)
        ans = f"(a) c = {c} (shown); (b) {sd} (≈ {sf(sv)}) m s⁻¹; (c) T = {T}"
        out.append(sh("new exponents, time and constant", txt, ans,
          ms(("B1", f"(a) {fs(X)}i − {fs(Y)}j seen or implied, when t = {t0}"),
             ("M1", "Uses the bearing to form a right-angled triangle with a 45° angle (or tan 135° or an isosceles triangle), and equates the components with justification"),
             ("A1*", f"c = {c}, correct answer correctly obtained"),
             ("M1", "(b) Differentiates r with respect to t: both powers of t decrease by 1"), ("A1", f"v = {vxs}, or two correct components"),
             ("M1", f"Substitutes t = {t0} into their v and uses Pythagoras: √(({fs(vx)})² + ({fs(-vy)})²)"), ("A1", f"{sd} or awrt {sf(sv)}", "Accept 3.1-style rounding to 3 s.f. or better"),
             ("M1", "(c) Differentiates their v to obtain a: both powers of t decrease by 1"), ("A1", f"a = {axs}"),
             ("M1", f"Uses a ratio of components: ({fs(cya)}{tp(eb)}) / ({fs(-cxa)}{tp(ea)}) = {n}, forming an equation in T only", "Condone sign error or the reciprocal"), ("A1", f"T = {T}")),
          [f"t = {t0}: r = {fs(X)}i − {fs(Y)}j; bearing 135° means the components have equal size, so {c}√{t0} = {fs(Y)} gives c = {c}",
           f"v = dr/dt = {vxs}", f"At t = {t0}: v = {fs(vx)}i − {fs(vy)}j, speed = {sd} = {sf(sv)} m s⁻¹",
           f"a = dv/dt = {axs}", f"a is parallel to (−i − {n}j): {fs(cya)}{tp(eb)} = {n} × {fs(-cxa)}{tp(ea)}", f"T = {T}"],
          ["Using the wrong bearing (a 45° angle measured from the wrong axis)", "Differentiating r only once for the acceleration", "Not using Pythagoras for the speed", "Reciprocal ratio in (c), giving a different T"], cw="Find"))
        # exact checks of the T equation
        assert cya*pw(T, eb) == n*(-cxa)*pw(T, ea)
    return out
U["Q04_U01"] = dict(type="mechanics (variable acceleration with vectors)", method="Bearing gives equal components; differentiate for v and a; ratio of components in direction (−i − nj).", profile={"givens": "fractional powers, perfect square times", "answer": "integer c, surd speed, integer T"}, gen=q04, orig="c = 3; 3√17/4; T = 9")
