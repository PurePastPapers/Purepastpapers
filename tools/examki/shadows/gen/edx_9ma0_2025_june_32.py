"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2025 Paper 32 (Mechanics). 3 shadows per unit. S1 reuses the approved pilot shadow where one exists. g = 9.8"""
import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
from common import *
import sympy as sp
P = "EDX_9MA0_2025_JUNE_32"
U = {}; SKIP = {}
g = F(98, 10)
_PIL = {o["original_question_id"]: o for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "approved-examples", "pilot-edexcel-shadows.json")))}
def pilot(uid):
    o = _PIL[f"{P}_{uid}"]; s = dict(o["shadows"][0]); s["variation"] = s.get("variation", "") + " (approved pilot shadow)"
    return {k: s[k] for k in ("variation", "command_word", "question_text", "figures", "answer", "mark_scheme", "method_steps", "common_errors") if k in s}
def d(v): return dec(v).replace("-", "−")
def vec(a, b):
    a, b = F(a), F(b)
    s = ("" if a == 0 else f"{d(a)}i") + ("" if b == 0 else (f" + {d(b)}j" if b > 0 and a != 0 else (f" − {d(-b)}j" if a != 0 else f"{d(b)}j")))
    return s.replace("1i", "i") if s.startswith("1i") else s
def sroot(e): import re as _r; return _r.sub(r'√\((\d+)\)', r'√\1', str(e).replace('sqrt', '√').replace('*', ''))
def s3(v): return f"{float(v):#.3g}"

# Q01 suvat and F = ma
Q01P = ((F(3, 2), 12, 6, 1200, 650, 1), (F(4, 5), 20, 5, 1500, 900, 1), (F(5, 2), 30, 4, 950, 300, -1))
def q01a():
    out = []
    for a, u, t, m, R, sgn in Q01P:
        v = u + sgn*a*t; assert v > 0 and v != 23
        dirn = "in the direction of the acceleration" if sgn > 0 else "and is slowing down"
        out.append(sh("new values" + ("; deceleration" if sgn < 0 else ""), f"A car moves in a straight line along a horizontal road with constant {'acceleration' if sgn > 0 else 'deceleration'} {d(a)} m s⁻²\n\nThe car is moving with speed {u} m s⁻¹ {dirn} when it passes a signpost on the road.\n\nThe car is modelled as a particle.\n\n(a) Use the model to find the speed of the car {t} s after passing the signpost.\n\n(2)", f"{d(v)} m s⁻¹",
          ms(("M1", f"v = u + at: v = {u} {'+' if sgn > 0 else '−'} ({d(a)} × {t})", "Condone sign errors; M0 if u = 0"), ("A1", f"{d(v)} (m s⁻¹) cao")), [f"v = {u} {'+' if sgn > 0 else '−'} {d(a)} × {t}", f"v = {d(v)}"], ["Using u = 0", "Wrong sign for a deceleration"]))
    return out
def q01b():
    out = []
    for a, u, t, m, R, sgn in Q01P:
        a2 = a if sgn > 0 else F(1, 2); D = R + m*a2; assert D != 2000
        out.append(sh("new values", f"A car of mass {m} kg moves along a straight horizontal road. The car is modelled as a particle.\n\nGiven that\n• the driving force of the engine has magnitude D newtons\n• the resistance to the motion of the car has magnitude {R} N\n• the acceleration of the car is {d(a2)} m s⁻² in the direction of the driving force\n\n(b) use the model to find the value of D.\n\n(2)", f"{d(D)}",
          ms(("M1", f"F = ma: D − {R} = {m} × {d(a2)}", "Correct number of terms; condone sign errors and g in the ma term"), ("A1", f"D = {d(D)} cao")), [f"D − {R} = {m} × {d(a2)}", f"D = {d(D)}"], ["Missing the resistance", "Including g in the ma term"]))
    return out
U["Q01_U01"] = dict(type="kinematics (suvat)", method="v = u + at.", profile={"givens": "decimals and integers", "answer": "integer or decimal"}, gen=q01a, orig="23")
U["Q01_U02"] = dict(type="dynamics (F = ma)", method="Resultant force = ma.", profile={"answer": "integer"}, gen=q01b, orig="2000")

# Q02 box on a rough plane: normal reaction, motion after force removed, friction deceleration distance, limitation
Q02A = ((3, 10, F(4, 5), "pulled", "above"), (F(3, 2), F(13, 2), F(5, 13), "pushed", "below"), (4, F(25, 2), F(7, 25), "pulled", "above"))
def q02a():
    out = []
    for m, Pf, s, how, side in Q02A:
        R = m*g + (-1 if side == "above" else 1)*Pf*s; assert R != F(166, 10)
        sgn = "+" if side == "below" else "−"
        out.append(sh(f"new values; force {how} at an angle {side} the horizontal", f"[Figure 2: box B ({d(m)} kg) on a horizontal plane; a force of {d(Pf)} N acts on it at angle α {side} the horizontal]\n\nA small box B of mass {d(m)} kg is {how} in a straight line, along a rough horizontal plane, at a constant speed by a force of magnitude {d(Pf)} N.\n\nThe line of action of the force makes an angle α with the plane, {'pointing upwards' if side == 'above' else 'pointing downwards into the plane'}, where sin α = {fs(s)}, as shown in Figure 2.\n\n(a) Show that the magnitude of the normal reaction of the plane on the box is {d(R)} N.\n\n(3)", f"{d(R)} N (shown)",
          ms(("M1", "Resolve vertically: equation in R and α with the correct number of terms"), ("A1", f"R = {d(m)}g {sgn} {d(Pf)} sin α o.e."), ("A1*", f"R = {d(m*g)} {sgn} {d(Pf*s)} = {d(R)} (N) with at least one line of working", "Penalise g = 9.81 once")),
          [f"(↑) R {'+' if side == 'above' else '−'} {d(Pf)} sin α = {d(m)}g", f"R = {d(m*g)} {sgn} {d(Pf*s)} = {d(R)}"], ["Not resolving the force (using P instead of P sin α)", "Wrong sign for the vertical component", "Using cos α"], figures=[{"type": "diagram", "mass_kg": float(m), "force_N": float(Pf), "angle": f"α {side} horizontal, sin α = {fs(s)}"}], cw="Show that"))
    return out
def q02b():
    rows = [("smooth horizontal plane", "A small box is pushed along a smooth horizontal plane by a horizontal force, so that it is speeding up. At the instant when the box is at the point O, the force is removed.", "It moves with constant speed (constant velocity) in the same direction, because there is no resultant force", "Constant speed / constant velocity / continues at the same speed", "Not 'stops' or 'slows down'"),
            ("rough plane inclined at 30°", "A small box is pulled up a line of greatest slope of a rough plane inclined at 30° to the horizontal, at a constant speed, by a force acting up the slope. The coefficient of friction is 0.2. At the instant when the box is at the point O, the force is removed.", "It decelerates up the slope, comes to instantaneous rest, then slides back down the slope speeding up (since μ < tan 30°)", "Slows down, stops momentarily, then moves back down the slope accelerating", "Both stages needed; not 'stays at rest'"),
            ("smooth plane inclined at 20°", "A small box is pulled up a line of greatest slope of a smooth plane inclined at 20° to the horizontal, at a constant speed, by a force acting up the slope. At the instant when the box is at the point O, the force is removed.", "It decelerates (with constant deceleration g sin 20°) until it momentarily stops, then accelerates back down the slope", "Slows down to instantaneous rest then speeds up down the slope", "Not 'comes to rest' on its own")]
    out = []
    for ctx, stem, ans, crit, acc in rows:
        assert "decelerates and comes to rest" not in ans
        out.append(sh(f"new surface: {ctx}", stem + "\n\n(b) Describe the motion of the box after the force is removed.\n\n(1)", ans, ms(("B1", crit, acc)), ["Find the resultant force after removal", "Describe the motion it causes"], ["Saying it stops immediately", "Ignoring the weight component on a slope"], cw="Describe"))
    return out
Q02CD = ((3, F(1, 4), 7), (F(3, 2), F(7, 20), F(21, 5)), (4, F(3, 20), F(7, 2)))
def q02cd():
    out = []
    for m, mu, u in Q02CD:
        S = m*g; a = mu*g; dist = u*u/(2*a); assert s3(dist) not in ("4.08", "4.10")
        out.append(sh("new values", f"A small box of mass {d(m)} kg moves in a straight line along a rough horizontal plane. It had been dragged by a force at an angle to the plane; at the instant when it passes the point O, this force is removed.\n\n(c) Find the magnitude of the normal reaction of the plane on the box after the force is removed.\n\n(1)\n\nGiven that after the force is removed\n• the box is modelled as a particle\n• air resistance is modelled as being negligible\n• the coefficient of friction between the box and the plane is modelled as {d(mu)}\n• the speed of the box as it passes through O is {d(u)} m s⁻¹\n• the box comes to rest at the point X on the plane\n\n(d) use the model to find the length OX.\n\n(4)", f"(c) {d(S)} N; (d) {s3(dist)} m",
          ms(("B1", f"(c) {d(S)} (N)", f"Accept {d(m)}g"), ("M1", f"(d) Equation of motion along the plane: −F = {d(m)}a"), ("B1", f"(d) F = {d(mu)} × {d(S)}"), ("M1", f"(d) 0² = {d(u)}² − 2 × {d(a)} × d o.e., or work–energy {d(mu*S)}d = ½ × {d(m)} × {d(u)}²"), ("A1", f"(d) {s3(dist)} (m)", f"Accept 2 s.f. ({float(dist):.2g}) or 3 s.f.; not left in terms of g")),
          [f"R = {d(m)}g = {d(S)}", f"F = {d(mu)} × {d(S)} = {d(mu*S)}", f"a = −{d(a)}", f"d = {d(u)}²/(2 × {d(a)}) = {float(dist):.4f}"], ["Using the old normal reaction (with the force still acting)", "Using μ as the deceleration", "Leaving the answer in terms of g"]))
    return out
def q02e():
    rows = (("apart from ignoring air resistance and modelling the box as a particle", "The coefficient of friction may not be constant (it may vary along the plane)", "Coefficient of friction may vary / is not exactly the stated value"),
            ("apart from ignoring air resistance and assuming the coefficient of friction is constant", "The box is modelled as a particle: it has size (dimensions), so it may tip or not all move together", "Box modelled as a particle / box has size or shape"),
            ("apart from modelling the box as a particle and assuming the coefficient of friction is constant", "Air resistance has been ignored; in reality it would slow the box more, so OX would be shorter", "Air resistance ignored (with effect)"))
    out = []
    for apart, ans, crit in rows:
        out.append(sh("different exclusions", f"A small box slides in a straight line along a rough horizontal plane after a pulling force is removed, and comes to rest at X. The distance OX was found using a model in which the box is a particle, air resistance is negligible and the coefficient of friction is constant.\n\n(e) State one limitation of the model, {apart}, that could affect your answer for OX.\n\n(1)", ans, ms(("B1", crit, "B0 for: ground not horizontal, inaccurate g, wind, angle inaccurate, particle having mass")), ["Look at the remaining modelling assumptions", "State one with its effect"], ["Repeating an assumption the question excludes", "Vague answers such as 'not accurate'"], cw="State"))
    return out
U["Q02_U01"] = dict(type="statics (resolving forces, normal reaction)", method="Resolve vertically with the force component.", profile={"givens": "fraction sine, decimal masses", "answer": "1 d.p. force"}, gen=q02a, orig="16.6 N")
U["Q02_U02"] = dict(type="dynamics (interpreting motion)", method="Resultant force after removal.", profile={"answer": "description"}, gen=q02b, orig="decelerates / comes to rest")
U["Q02_U03"] = dict(type="dynamics (friction, suvat)", method="R = mg; F = μR; a = μg; v² = u² + 2as.", profile={"answer": "force; distance to 2–3 s.f."}, gen=q02cd, orig="19.6 N; 4.08 m")
U["Q02_U04"] = dict(type="modelling (limitations)", method="Identify a remaining assumption.", profile={"answer": "statement"}, gen=q02e, orig="particle / μ may vary")

# Q03 vectors: F = ma; velocity and bearing (pilot S1); position
Q03P = ((F(4, 5), (F(-5, 2), F(6, 5)), (5, F(-49, 5)), 4, 6), (F(3, 2), (F(3, 2), F(5, 2)), (-7, -2), 2, 4), (F(5, 2), (F(-3, 5), F(9, 5)), (F(34, 5), F(33, 5)), 3, 5))
def q03a():
    out = []
    for m, a, u, tb, td in Q03P:
        Fv = (m*a[0], m*a[1]); assert Fv != (1, F(-6, 5))
        out.append(sh("new mass and acceleration", f"[In this question, i and j are horizontal unit vectors due east and due north respectively.]\n\nA particle P of mass {d(m)} kg moves with constant acceleration ({vec(*a)}) m s⁻² on a smooth horizontal plane under the action of a constant horizontal force F N.\n\n(a) Find F in terms of i and j.\n\n(1)", f"({vec(*Fv)}) N", ms(("B1", f"({vec(*Fv)})", f"Must be in terms of i and j; not {d(m)}({vec(*a)})")), [f"F = ma = {d(m)}({vec(*a)})", f"= {vec(*Fv)}"], ["Leaving it as m × a unsimplified", "Dividing by the mass"]))
    return out
def q03bc():
    out = [pilot("Q03_U02")]
    for m, a, u, tb, td in Q03P[1:]:
        v = (u[0] + tb*a[0], u[1] + tb*a[1]); brg = math.degrees(math.atan2(float(v[0]), float(v[1]))) % 360
        out.append(sh("new vectors and time", f"[In this question, i and j are horizontal unit vectors due east and due north respectively.]\n\nA particle P of mass {d(m)} kg moves with constant acceleration ({vec(*a)}) m s⁻² on a smooth horizontal plane.\n\nAt time t = 0, P is moving with velocity ({vec(*u)}) m s⁻¹\n\n(b) Find the velocity of P at time t = {tb} seconds.\n\n(2)\n\n(c) Find the direction of motion of P at time t = {tb} seconds, giving your answer as a bearing in degrees.\n\n(3)", f"(b) ({vec(*v)}) m s⁻¹; (c) {brg:.1f}°",
          ms(("M1", f"(b) v = u + at: ({vec(*u)}) + {tb}({vec(*a)})"), ("A1", f"(b) ({vec(*v)}) cao"), ("M1", "(c) Trig for a relevant angle, eg tan θ = |" + d(v[0]) + "|/|" + d(v[1]) + "|"), ("A1", f"(c) Correct equation, eg tan θ = {d(abs(v[0]))}/{d(abs(v[1]))}"), ("A1", f"(c) awrt {brg:.0f}° (bearing {brg:.1f}°)", "Must come from a correct v")),
          [f"v = ({vec(*v)})", f"Angle from north: tan θ = {d(abs(v[0]))}/{d(abs(v[1]))}", f"Bearing {brg:.1f}°"], ["Angle measured from east instead of north", "Wrong quadrant", "Using u instead of v"]))
    return out
def q03d():
    out = []
    for m, a, u, tb, td in Q03P:
        r = (u[0]*td + F(1, 2)*a[0]*td*td, u[1]*td + F(1, 2)*a[1]*td*td); assert r != (-10, 9)
        out.append(sh("new vectors and time", f"[In this question, i and j are horizontal unit vectors due east and due north respectively.]\n\nA particle P moves with constant acceleration ({vec(*a)}) m s⁻² on a smooth horizontal plane.\n\nAt time t = 0, P passes through the point O, moving with velocity ({vec(*u)}) m s⁻¹\n\nAt time t = {td} seconds, P passes through the point A.\n\n(d) Find OA→ in terms of i and j.\n\n(2)", f"({vec(*r)}) m",
          ms(("M1", f"r = ut + ½at² with t = {td}: {td}({vec(*u)}) + ½({vec(*a)}) × {td}²", "M0 if u = 0"), ("A1", f"({vec(*r)}) in terms of i and j")), [f"{td}u = {vec(u[0]*td, u[1]*td)}", f"½a × {td*td} = {vec(a[0]*td*td/2, a[1]*td*td/2)}", f"OA = {vec(*r)}"], ["Forgetting the ut term", "Squaring t wrongly"]))
    return out
U["Q03_U01"] = dict(type="dynamics (F = ma with vectors)", method="F = ma.", profile={"givens": "decimal vectors", "answer": "vector"}, gen=q03a, orig="i − 1.2j")
U["Q03_U02"] = dict(type="kinematics (vectors, bearings)", method="v = u + at; bearing from components.", profile={"answer": "vector; bearing"}, gen=q03bc, orig="−3i + 3j; 315°")
U["Q03_U03"] = dict(type="kinematics (vector displacement)", method="r = ut + ½at².", profile={"answer": "vector"}, gen=q03d, orig="−10i + 9j")

# Q04 variable acceleration with vectors
t = sp.symbols("t", positive=True)
Q04P = ((6, sp.Rational(3, 2), -2, 9, sp.Rational(1, 2)), (2, sp.Rational(3, 2), 3, 4, sp.Rational(-1, 8)), (9, sp.Rational(3, 2), -4, 4, sp.Rational(3, 4)))
def q04_r(p, k, q):
    return p*t**k, q*t**2
def ps(c, e):
    ee = {sp.Rational(3, 2): "^(3/2)", sp.Rational(1, 2): "^(1/2)", sp.Rational(-1, 2): "^(−1/2)", 2: "²", 1: "", 0: ""}[e]
    return f"{d(c) if c != 1 else ''}{'t' if e != 0 else ''}{ee}"
def vtxt(ci, ei, cj, ej):
    return f"{ps(ci, ei)}i {'+' if cj > 0 else '−'} {ps(abs(cj), ej)}j"
def q04ab():
    out = []
    for p, k, q, t0, m in Q04P:
        ri, rj = q04_r(p, k, q); a_, b_ = ri.subs(t, t0), rj.subs(t, t0); dist = sp.sqrt(a_**2 + b_**2)
        assert (a_, b_) != (32, -16)
        out.append(sh("new position vector", f"[In this question, position vectors are given relative to a fixed origin O.]\n\nAt time t seconds, where t > 0, the position vector of a particle P is r metres where\n\nr = {vtxt(p, k, q, 2)}\n\n(a) Find the position vector of P at t = {t0}\n\n(1)\n\n(b) Find the exact distance of P from O at t = {t0}\n\n(2)", f"(a) ({vec(int(a_), int(b_))}) m; (b) {sroot(dist)} m",
          ms(("B1", f"(a) ({vec(int(a_), int(b_))}) cao"), ("M1", f"(b) √({int(a_)}² + {int(b_)}²)"), ("A1", f"(b) {sroot(dist)} (m)", "Any exact surd equivalent")),
          [f"r({t0}) = {vec(int(a_), int(b_))}", f"|r| = √({int(a_**2 + b_**2)}) = {sroot(dist)}"], ["Evaluating t^(3/2) wrongly", "Decimal instead of exact"]))
    return out
def q04cd():
    out = []
    for p, k, q, t0, m in Q04P:
        ri, rj = q04_r(p, k, q); vi, vj = sp.diff(ri, t), sp.diff(rj, t); ai, aj = sp.diff(vi, t), sp.diff(vj, t)
        T = sp.solve(sp.Eq(ai + m*aj, 0), t); assert len(T) == 1; T = T[0]; assert T != sp.Rational(81, 4)
        ci_v, ei_v = sp.Rational(vi.as_coeff_exponent(t)[0]), vi.as_coeff_exponent(t)[1]; ci_a, ei_a = sp.Rational(ai.as_coeff_exponent(t)[0]), ai.as_coeff_exponent(t)[1]
        line = f"y = {'−' if m < 0 else ''}{'(' + fs(abs(F(str(m)))) + ')' if abs(m) != 1 else ''}x"
        out.append(sh("new position vector and line", f"[In this question, position vectors are given relative to a fixed origin O.]\n\nAt time t seconds, where t > 0, the position vector of a particle P is r metres where\n\nr = {vtxt(p, k, q, 2)}\n\n(c) Find an expression for the velocity of P at time t seconds, where t > 0, giving your answer in terms of t, i and j\n\n(2)\n\nAt t = T, the acceleration of P is in a direction that is perpendicular to the line with equation {line}\n\n(d) Find the value of T.\n\n(4)", f"(c) ({vtxt(F(str(ci_v)), ei_v, 2*q, 1)}) m s⁻¹; (d) T = {T}",
          ms(("M1", "(c) Differentiates: both powers of t reduced by 1"), ("A1", f"(c) {vtxt(F(str(ci_v)), ei_v, 2*q, 1)} in terms of t, i and j"), ("M1", "(d) Differentiates v: both powers reduced by 1"), ("A1", f"(d) a = {vtxt(F(str(ci_a)), ei_a, 2*q, 0)}"),
             ("M1", f"(d) Perpendicular to direction (1, {fs(F(str(m)))}): i component/j component = {fs(-F(str(m)))}", f"Eg {d(F(str(ci_a)))}T^(−1/2) + ({fs(F(str(m)))})({2*q}) = 0"), ("A1", f"(d) T = {T}", f"Accept {float(T):.3g}")),
          [f"v = {vtxt(F(str(ci_v)), ei_v, 2*q, 1)}", f"a = {vtxt(F(str(ci_a)), ei_a, 2*q, 0)}", f"a · (1, {fs(F(str(m)))}) = 0", f"T = {T}"], ["Making a parallel to the line instead of perpendicular", "Dividing by t instead of differentiating", "Inverting the ratio"], cw="Find"))
    return out
U["Q04_U01"] = dict(type="kinematics (position vectors)", method="Substitute t; Pythagoras.", profile={"answer": "vector; exact surd"}, gen=q04ab, orig="32i − 16j; 16√5")
U["Q04_U02"] = dict(type="kinematics (calculus with vectors, perpendicular direction)", method="Differentiate twice; perpendicular condition on components.", profile={"answer": "vector; fraction"}, gen=q04cd, orig="6t^(1/2)i − 2tj; 81/4")

# Q05 projectile from a cliff
def q05():
    out = []
    for U_, (o, a_, h), D in ((F(35, 2), (3, 4, 5), 42), (26, (5, 12, 13), 96), (F(49, 2), (4, 3, 5), F(147, 2))):
        sn, cs = F(o, h), F(a_, h); ux, uy = U_*cs, U_*sn; T = D/ux; H = -(uy*T - g*T*T/2); rise = uy*uy/(2*g); top = H + rise
        assert H > 0 and (s3(H), s3(top)) != ("30.0", "32.0")
        out.append(sh("new speed, angle and range", f"[Figure 3: stone projected from O at the top of a cliff, H m above N on horizontal ground, at speed {d(U_)} m s⁻¹ and angle θ above the horizontal; it lands at A with NA = {d(D)} m]\n\nA small stone is projected with speed {d(U_)} m s⁻¹ from a point O on the top of a cliff. The point O is H metres vertically above the point N.\n\nPoint N is on horizontal ground.\n\nThe stone is projected at an angle θ above the horizontal, where tan θ = {o}/{a_}\n\nThe stone strikes the horizontal ground at the point A, where NA = {d(D)} m.\n\nThe stone is modelled as a particle moving freely under gravity.\n\nUsing this model, find\n\n(a) the value of H\n\n(5)\n\n(b) the maximum height of the stone above the horizontal ground.\n\n(3)", f"(a) {s3(H)}; (b) {s3(top)} m",
          ms(("M1", "(a) Horizontal motion"), ("A1", f"(a) {d(U_)} cos θ × t = {d(D)} (t = {d(T)})"), ("M1", "(a) Vertical motion"), ("A1", f"(a) −H = {d(U_)} sin θ × t − ½gt² o.e."), ("A1", f"(a) H = {s3(H)}", "2 or 3 s.f. after g = 9.8"),
             ("M1", "(b) Vertical motion or energy to the top"), ("A1", f"(b) 0² = ({d(uy)})² − 2gh (h = {s3(rise)})"), ("A1ft", f"(b) {s3(top)} (m)", "their H + rise, to 2 or 3 s.f.")),
          [f"cos θ = {fs(cs)}, sin θ = {fs(sn)}", f"t = {d(D)}/{d(ux)} = {d(T)}", f"Vertical: {d(uy)}t − 4.9t² = {d(-H)}", f"H = {d(H)}", f"Rise = {d(uy)}²/19.6 = {float(rise):.4f}", f"Max height = {float(top):.4f}"],
          ["Sign errors with the vertical displacement", "Using sin/cos the wrong way round", "Giving the rise only, not the height above the ground"], figures=[{"type": "diagram", "cliff_height": "H", "speed": float(U_), "tan_theta": f"{o}/{a_}", "NA_m": float(D)}]))
    return out
U["Q05_U01"] = dict(type="kinematics (projectiles)", method="Horizontal time; vertical displacement; max height from v² = u² − 2gs.", profile={"givens": "exact trig ratio", "answer": "2–3 s.f."}, gen=q05, orig="30; 32")

# Q06 ladder/rod: R, S, effect of a rough wall, limiting friction
Q06P = ((3, 1, 2, F(2, 5), "greater", "F or F₁"), (1, F(3, 2), 1, F(3, 4), "smaller", "R or R₁"), (4, F(1, 2), 3, F(1, 3), "greater", "S or S₁"))
def q06_stem(m, c):
    return f"[Figure 4: uniform rod AB with A on rough horizontal ground and B against a vertical wall; a particle at C on the rod; the rod makes angle α with the wall]\n\nA uniform rod AB has mass M and length 2a.\n\nA particle of mass {m if m != 1 else ''}M is attached to the rod at the point C, where AC = {d(c)}a\n\nThe rod rests with end A on rough horizontal ground and end B against a vertical wall.\n\nThe rod lies in a vertical plane which is perpendicular to the wall.\n\nThe rod is in equilibrium at an angle α to the wall.\n\nIn an initial model\n• the vertical wall is modelled as being smooth\n• the magnitude of the normal reaction of the ground on the rod at A is R\n• the magnitude of the force exerted on the rod by the wall at B is S\n\n"
def q06a():
    out = []
    for m, c, k, tb, which, pair in Q06P:
        assert 1 + m != 3
        out.append(sh("new particle", q06_stem(m, c) + "Using the model,\n\n(a) find R in terms of M and g\n\n(1)", f"R = {1 + m}Mg", ms(("B1", f"R = {1 + m}Mg", "Must be in terms of M and g")), [f"Resolve vertically: R = Mg + {m if m != 1 else ''}Mg"], ["Forgetting the rod's own weight"]))
    return out
def q06b():
    out = []
    for m, c, k, tb, which, pair in Q06P:
        coef = F(1 + m*c) / 2; assert coef != 1
        cs_ = f"({fs(coef)})" if coef.denominator != 1 else fs(coef)
        out.append(sh("new particle", q06_stem(m, c) + f"(b) show that S = {cs_}Mg tan α\n\n(3)", f"S = {cs_}Mg tan α (shown)",
          ms(("M1", "Moments about A (or B/C/G with a resolution), correct number of terms, dimensionally correct"), ("A1", f"M(A): S × 2a cos α = Mg × a sin α + {m if m != 1 else ''}Mg × {d(c)}a sin α"), ("A1*", f"S = {cs_}Mg tan α with an intermediate line (collect terms, divide by cos α)")),
          [f"M(A): 2aS cos α = Mga sin α + {d(m*c)}Mga sin α", f"S = {cs_}Mg tan α"], ["Using cos/sin the wrong way round for the angle with the wall", "Wrong distance for the particle"], cw="Show that"))
    return out
def q06c():
    out = []
    for m, c, k, tb, which, pair in Q06P:
        if pair == "R or R₁":
            ans = ("R is greater: friction at the rough wall acts upwards on the rod, so the ground needs to supply less normal reaction (R = R₁ + F)" if which == "greater" else "R₁ is smaller: the friction at the rough wall acts upwards and supports part of the weight, so R₁ < R")
            q = f"(c) State which is {which}, R or R₁, giving a reason for your answer."
            ext = "• the magnitude of the normal reaction of the ground on the rod at A is R₁"
        elif pair == "F or F₁":
            ans = "F is greater: resolving horizontally the ground friction equals the wall's normal reaction; upward friction at the rough wall gives a moment about A that reduces the wall's normal reaction, so F₁ < F"
            q = "(c) State which is greater, F or F₁, giving a reason for your answer."
            ext = "• the friction force of the ground on the rod at A is F₁ (in the initial model it is F)"
        else:
            ans = "S is greater: with a rough wall, upward friction at B gives an extra moment about A opposing the weight, so less normal force is needed from the wall (S₁ < S)"
            q = "(c) State which is greater, S or S₁, giving a reason for your answer."
            ext = "• the magnitude of the normal reaction of the wall on the rod at B is S₁"
        out.append(sh(f"asks which is {which}, {pair}", q06_stem(m, c) + f"In a refined model\n• the vertical wall is modelled as being rough\n{ext}\n\n{q}\n\n(1)", ans, ms(("B1", ans, "B0 for 'there is no friction from the wall'; B0 with incorrect extras")), ["Friction at the wall acts upwards (rod tends to slip down)", "It shares the load"], ["Friction drawn downwards", "No reason"], cw="State"))
    return out
def q06d():
    out = []
    for m, c, k, tb, which, pair in Q06P:
        Pw = tb*F(1 + m*c + 2*k)/2; N = 1 + m + k; mu = Pw/N; assert mu != F(1, 3)
        out.append(sh("new particles and angle", f"[Figure 5: uniform rod AB (mass M, length 2a) with A on rough horizontal ground and B against a smooth vertical wall; particle {m if m != 1 else ''}M at C, AC = {d(c)}a; particle {k if k != 1 else ''}M at B; rod at angle β to the wall]\n\nA uniform rod AB has mass M and length 2a. A particle of mass {m if m != 1 else ''}M is attached to the rod at C, where AC = {d(c)}a, and a second particle of mass {k if k != 1 else ''}M is attached to the rod at B.\n\nThe rod rests with end A on rough horizontal ground and end B against a smooth vertical wall, in a vertical plane perpendicular to the wall.\n\nThe rod is in limiting equilibrium at an angle β to the wall.\n\nThe coefficient of friction between the rod and the ground is μ\n\nGiven that tan β = {fs(tb)}\n\n(d) use the model to show that μ = {fs(mu)}\n\n(6)", f"μ = {fs(mu)} (shown)",
          ms(("M1", "Moments about A (or B/D with a resolution): correct terms, dimensionally correct"), ("A1", f"M(A): P × 2a cos β = Mga sin β + {m if m != 1 else ''}Mg × {d(c)}a sin β + {k if k != 1 else ''}Mg × 2a sin β", "One error allowed for the first A1"), ("A1", "Fully correct moments equation"), ("B1", f"Resolve vertically: N = {N}Mg; horizontally F = P"),
             ("dM1", f"Uses F = μN and tan β = {fs(tb)} to get an equation in μ only"), ("A1*", f"μ = {fs(mu)} cso")),
          [f"P = Mg tan β × {fs(F(1 + m*c + 2*k)/2)} = {fs(Pw)}Mg", f"N = {N}Mg", f"μ = {fs(Pw)}/{N} = {fs(mu)}"], ["Missing the particle at B in the moments equation", "Using the old R from part (a)", "Using F ≤ μN incorrectly"], cw="Show that"))
    return out
U["Q06_U01"] = dict(type="statics (resolving)", method="Resolve vertically.", profile={"answer": "kMg"}, gen=q06a, orig="3Mg")
U["Q06_U02"] = dict(type="statics (moments, rod against a wall)", method="Moments about A.", profile={"answer": "fraction × Mg tan α"}, gen=q06b, orig="S = Mg tan α")
U["Q06_U03"] = dict(type="statics (refining a model)", method="Direction and effect of wall friction.", profile={"answer": "comparison with reason"}, gen=q06c, orig="R greater")
U["Q06_U04"] = dict(type="statics (limiting friction, moments)", method="Moments; resolve; F = μN.", profile={"givens": "fraction tan", "answer": "fraction μ"}, gen=q06d, orig="μ = 1/3")

# Examiner-report traps (9MA0 32 June 2025 report)
ER = {
 "Q01_U01": ["Using u = 0 or an incorrect suvat formula"],
 "Q01_U02": ["Subtracting the resistance from the ma term instead of adding (examiner report)", "Including g in the ma term (examiner report)"],
 "Q02_U01": ["Not resolving the applied force (examiner report)", "Using g = 9.81"],
 "Q02_U02": ["Incorrect extras such as 'stops immediately'"],
 "Q02_U03": ["Using the old normal reaction after the force is removed (examiner report)", "Using a = μ or a = 0.4g type errors in F = ma (examiner report)", "Leaving the answer as a fraction of g (examiner report)"],
 "Q02_U04": ["Limitations not about the model, eg more accurate g or the plane not horizontal (examiner report)", "Listing an incorrect extra alongside a correct answer (examiner report)"],
 "Q03_U01": ["Leaving F as m × a unsimplified"],
 "Q03_U02": ["Wrong angle or quadrant for the bearing (examiner report)", "Arithmetic slips in v (examiner report)"],
 "Q03_U03": ["Using u = 0"],
 "Q04_U01": ["Sign error in the j term (examiner report)", "Decimal instead of exact surd (examiner report)"],
 "Q04_U02": ["Not relating the line's gradient to the i and j coefficients (examiner report)", "Setting an expression equal to the gradient while ignoring i and j (examiner report)", "Algebra errors solving for T (examiner report)"],
 "Q05_U01": ["Rounding values heavily before the end (examiner report)", "Sign errors when mixing up and down as positive (examiner report)", "Final answer not to 2 or 3 s.f. (examiner report)"],
 "Q06_U01": ["Omitting the weight of the rod (examiner report)"],
 "Q06_U02": ["Omitting the rod's weight in moments (examiner report)", "sin/cos confusion with the angle to the wall (examiner report)"],
 "Q06_U03": ["Not stating that friction at the wall acts upwards (examiner report)"],
 "Q06_U04": ["Incorrect perpendicular distances or sin/cos confusion (examiner report)", "Omitting the rod's weight (examiner report)", "Reusing the reaction from the earlier model (examiner report)"],
}
def _wrap(g_, errs):
    def w():
        out = g_()
        for s in out:
            if "approved pilot" not in s["variation"]: s["common_errors"] = errs
        return out
    w.__name__ = g_.__name__; return w
for _k, _e in ER.items(): U[_k]["gen"] = _wrap(U[_k]["gen"], _e)
