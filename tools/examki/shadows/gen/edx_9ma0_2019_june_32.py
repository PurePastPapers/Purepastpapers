"""ExamKI shadows for Edexcel A-level Maths 9MA0 June 2019 Paper 32 (Mechanics). 3 shadows per unit."""
from common1821 import *
P = "EDX_9MA0_2019_JUNE_32"
U = {}
SKIP = {"Q03_U03": "Generic model refinements (rough pulley, string weight, size of blocks): any shadow's answer would be identical",
        "Q04_U01": "1-mark recall: a smooth contact gives a reaction perpendicular to the surface; identical in any setting",
        "Q05_U03": "Generic limitation (spin/size of the balls): identical answer in any setting"}
g = 9.8
def vec(a, b, u=""):
    s = f"{fs(a).replace('-', '−')}i {'+' if b >= 0 else '−'} {fs(abs(b))}j"
    return s

# Q01 v = p t i − q t^(3/2) j
Q01P = ((8, 10, 4, (5, 30)), (2, 10, 9, (-60, 400)), (10, 15, 4, (-50, 100)))
def q01_info(o):
    p, q, T, r0 = o; rt = F(int(math.isqrt(T)))
    a = (F(p), -F(3, 2) * q * rt)
    r = (r0[0] + F(p, 2) * T * T, r0[1] - F(2, 5) * q * rt**5)
    assert all(v.denominator == 1 for v in a + r)
    return a, r
def q01_stem(o):
    p, q, T, r0 = o
    return f"[In this question position vectors are given relative to a fixed origin O]\n\nAt time t seconds, where t ⩾ 0, a particle, P, moves so that its velocity v m s⁻¹ is given by\n\nv = {p}ti − {q}t^(3/2)j\n\nWhen t = 0, the position vector of P is ({vec(*r0)}) m.\n\n"
def q01a():
    out = []
    for o in Q01P:
        p, q, T, r0 = o; a, r = q01_info(o); assert a != (6, -15)
        out.append(sh("new numbers", q01_stem(o) + f"(a) Find the acceleration of P when t = {T}\n\n(3)", f"({vec(*a)}) m s⁻²",
          ms(("M1", "Differentiates v"), ("A1", f"a = {p}i − {fs(F(3,2)*q)}t^(1/2)j"), ("A1", f"({vec(*a)}) m s⁻²")),
          ["a = dv/dt", f"d/dt(t^(3/2)) = (3/2)t^(1/2)", f"Substitute t = {T}"], ["Integrating instead of differentiating", "Power of t wrong"], cw="Find"))
    return out
def q01b():
    out = []
    for o in Q01P:
        p, q, T, r0 = o; a, r = q01_info(o); assert r != (28, -44)
        out.append(sh("new numbers", q01_stem(o) + f"(b) Find the position vector of P when t = {T}\n\n(3)", f"({vec(*r)}) m",
          ms(("M1", "Integrates v"), ("A1", f"r = r₀ + {fs(F(p,2))}t²i − {fs(F(2,5)*q)}t^(5/2)j"), ("A1", f"({vec(*r)}) m")),
          ["r = ∫v dt + r₀", f"∫t^(3/2) dt = (2/5)t^(5/2)", f"Substitute t = {T} and add ({vec(*r0)})"], ["Forgetting the initial position", "Differentiating"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (variable acceleration, vectors)", method="Differentiate v.", profile={"answer": "integer vector"}, gen=q01a, orig="6i − 15j")
U["Q01_U02"] = dict(type="mechanics (variable acceleration, vectors)", method="Integrate v and add r₀.", profile={"answer": "integer vector"}, gen=q01b, orig="28i − 44j")

# Q02 constant acceleration vectors: direction of motion, distance
Q02P = (((3, -2), (-1, 6), (5, -2), 4), ((4, -3), (-2, 5), (5, -2), 4), ((2, -1), (-4, 3), (3, -1), 2))
def q02_info(o):
    a, u, d, tb = o
    Tt = sp.symbols('T'); sol = sp.solve(sp.Eq((u[0] + a[0]*Tt) * d[1], (u[1] + a[1]*Tt) * d[0]), Tt); assert len(sol) == 1
    T = sol[0]; assert T > 0 and T.is_integer; v = (u[0] + a[0]*T, u[1] + a[1]*T); assert v[0] * d[0] > 0
    s = (u[0]*tb + F(1, 2)*a[0]*tb**2, u[1]*tb + F(1, 2)*a[1]*tb**2); D2 = s[0]**2 + s[1]**2; assert D2.denominator == 1
    return int(T), v, s, D2
def q02_stem(o):
    a, u, d, tb = o
    return f"A particle, P, moves with constant acceleration ({vec(*a)}) m s⁻²\n\nAt time t = 0, the particle is at the point A and is moving with velocity ({vec(*u)}) m s⁻¹\n\nAt time t = T seconds, P is moving in the direction of vector ({vec(*d)})\n\n"
def surd(n):
    k = 1
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % (i*i) == 0: k = i
    return (k, n // (k*k))
def q02a():
    out = []
    for o in Q02P:
        a, u, d, tb = o; T, v, s, D2 = q02_info(o); assert T != 8
        out.append(sh("new vectors", q02_stem(o) + "(a) Find the value of T.\n\n(4)", f"T = {T}",
          ms(("M1", "v = u + at used"), ("A1", f"v = ({vec(*u)}) + ({vec(*a)})T"), ("M1", f"Sets the ratio of components equal: ({u[0]} + {a[0]}T)/({u[1]} + {a[1]}T) = {d[0]}/({d[1]})".replace('+ -', '− ')), ("A1", f"T = {T}")),
          ["Velocity at time T", "Parallel to the direction vector: components in the same ratio", "Solve the linear equation"], ["Setting v equal to the direction vector", "Sign errors in the ratio"], cw="Find"))
    return out
def q02b():
    out = []
    for o in Q02P:
        a, u, d, tb = o; T, v, s, D2 = q02_info(o); k, m = surd(int(D2)); val = math.sqrt(D2)
        ex = f"{k}√{m}" if k > 1 else f"√{m}"; assert sg(val) != "14.4"
        out.append(sh("new vectors", q02_stem(o) + f"At time t = {tb} seconds, P is at the point B.\n\n(b) Find the distance AB.\n\n(4)", f"{ex} = {sg(val)} m",
          ms(("M1", "s = ut + ½at² used"), ("A1", f"AB = ({vec(*s)}) m"), ("M1", "Finds the magnitude"), ("A1", f"{ex} or awrt {sg(val)} m")),
          [f"s = {tb}({vec(*u)}) + ½({vec(*a)})({tb})²", f"s = {vec(*s)}", "Pythagoras"], [f"Using t = T instead of t = {tb}", "Forgetting the ½"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="mechanics (constant acceleration vectors, direction)", method="v = u + at; components in the ratio of the direction.", profile={"answer": "integer"}, gen=q02a, orig="T = 8")
U["Q02_U02"] = dict(type="mechanics (constant acceleration vectors, distance)", method="s = ut + ½at²; magnitude.", profile={"answer": "surd / 3 s.f."}, gen=q02b, orig="4√13 = 14.4 m")

# Q03 connected particles on a rough incline, then string slack
Q03P = ((3, 4, (3, 4, 5), F(1, 2)), (1, 2, (7, 24, 25), F(1, 2)), (2, 5, (8, 15, 17), F(3, 5)))
def q03_info(o):
    kA, kB, (o_, a_, h_), mu = o; sn, cs = F(o_, h_), F(a_, h_)
    T = F(kA * kB, kA + kB) * (1 + sn + mu * cs)   # in mg
    acc = (kB - T) / kB; assert acc > 0
    stays = mu * cs >= sn
    return sn, cs, T, acc, stays
def q03_stem(o):
    kA, kB, (o_, a_, h_), mu = o
    mA = "m" if kA == 1 else f"{kA}m"
    return (f"Two blocks, A and B, of masses {mA} and {kB}m respectively, are attached to the ends of a light string.\n\nInitially A is held at rest on a fixed rough plane. The plane is inclined at angle α to the horizontal ground, where tan α = {o_}/{a_}\n\n"
            f"The string passes over a small smooth pulley, P, fixed at the top of the plane. The part of the string from A to P is parallel to a line of greatest slope of the plane. Block B hangs freely below P.\n\n"
            f"The coefficient of friction between A and the plane is {fs(mu)}\n\nThe blocks are released from rest with the string taut and A moves up the plane. The tension in the string immediately after the blocks are released is T.\n\nThe blocks are modelled as particles and the string is modelled as being inextensible.\n\n")
def q03a():
    out = []
    for o in Q03P:
        kA, kB, tri, mu = o; sn, cs, T, acc, stays = q03_info(o); assert T != F(12, 5)
        mA = "m" if kA == 1 else f"{kA}m"
        out.append(sh("new masses and plane", q03_stem(o) + f"(a) Show that T = {T.numerator}mg/{T.denominator}\n\n(8)", f"T = {T.numerator}mg/{T.denominator} (shown)",
          ms(("B1", f"R = {mA}g cos α = {fs(kA*cs)}mg"), ("B1", f"F = {fs(mu)}R = {fs(mu*kA*cs)}mg"), ("M1", "Equation of motion for A"), ("A1", f"T − {fs(mu*kA*cs)}mg − {fs(kA*sn)}mg = {mA}a"),
             ("M1", "Equation of motion for B"), ("A1", f"{kB}mg − T = {kB}ma"), ("M1", "Complete strategy to eliminate a and find T in terms of m and g"), ("A1*", f"T = {T.numerator}mg/{T.denominator}")),
          [f"sin α = {fs(sn)}, cos α = {fs(cs)}", "Resolve perpendicular to the plane for R, then F = μR", "N2L for A up the plane and for B downwards", "Eliminate a"],
          ["Using tan α as sin α", "Friction acting up the plane", "Using the whole system equation only and not finding T"], cw="Show"))
    return out
def q03b():
    out = []
    for o in Q03P:
        kA, kB, tri, mu = o; sn, cs, T, acc, stays = q03_info(o)
        mA = "m" if kA == 1 else f"{kA}m"
        fm = mu * kA * cs; wc = kA * sn
        out.append(sh("new masses and plane" + ("" if stays else " (flipped: A slides back down)"), q03_stem(o) + "After B reaches the ground, A continues to move up the plane until it comes to rest before reaching P.\n\n(b) Determine whether A will remain at rest, carefully justifying your answer.\n\n(2)",
          (f"Fmax = {fs(fm)}mg ⩾ {fs(wc)}mg (component of weight down the plane), so A remains at rest" if stays else f"Fmax = {fs(fm)}mg < {fs(wc)}mg (component of weight down the plane), so A slides back down the plane"),
          ms(("M1", f"Compares Fmax = {fs(mu)} × {fs(kA*cs)}mg = {fs(fm)}mg with {mA}g sin α = {fs(wc)}mg (or μ with tan α)"), ("A1", f"{fs(fm)}mg {'⩾' if stays else '<'} {fs(wc)}mg so A {'will remain at rest' if stays else 'will move (down the plane)'}")),
          ["Limiting friction μR with R = " + f"{fs(kA*cs)}mg", "Compare with the weight component down the slope"], ["Using the friction value while moving with T still acting", "Not comparing two values"], cw="Determine"))
    assert sum(not q03_info(o)[-1] for o in Q03P) == 1
    return out
U["Q03_U01"] = dict(type="mechanics (connected particles, rough incline)", method="R, F = μR, N2L for each particle, eliminate a.", profile={"answer": "given fraction × mg"}, gen=q03a, orig="T = 12mg/5")
U["Q03_U02"] = dict(type="mechanics (limiting friction)", method="Compare μR with mg sin α.", profile={"answer": "conclusion"}, gen=q03b, orig="16mg/13 > 10mg/13, stays at rest")

# Q04 ramp on a smooth drum
Q04P = ((6, 15, 4, (3, 4, 5)), (10, 24, 7, (5, 12, 13)), (5, 12, 3, (8, 15, 17)))
def q04_info(o):
    L, M, d, (o_, a_, h_) = o; sn, cs = o_ / h_, a_ / h_
    N = M * g * (L / 2) * cs / d; Fr = N * sn; R = M * g - N * cs; assert R > 0
    res = math.hypot(Fr, R)
    return N, Fr, R, res
def q04_stem(o):
    L, M, d, (o_, a_, h_) = o
    return (f"A ramp, AB, of length {L} m and mass {M} kg, rests in equilibrium with the end A on rough horizontal ground. The ramp rests on a smooth solid cylindrical drum which is partly under the ground. The drum is fixed with its axis at the same horizontal level as A.\n\n"
            f"The point of contact between the ramp and the drum is C, where AC = {d} m. The ramp is resting in a vertical plane which is perpendicular to the axis of the drum, at an angle θ to the horizontal, where tan θ = {o_}/{a_}\n\n")
def s2(v): return f"{float(f'{v:.2g}'):g}"
def ans4(v): return f"{sg(v)} N" if float(s2(v)) == float(sg(v)) else f"{s2(v)} N (or {sg(v)} N)"
def q04b():
    out = []
    for o in Q04P:
        L, M, d, tri = o; N, Fr, R, res = q04_info(o); o_, a_, h_ = tri
        out.append(sh("new ramp", q04_stem(o) + "The ramp is modelled as a uniform rod.\n\n(b) Find the magnitude of the resultant force acting on the ramp at A.\n\n(9)", ans4(res),
          ms(("M1", "Takes moments about A (or another point) with N perpendicular to the ramp"), ("A1", f"{M}g × {fs(F(L,2))}cos θ = {d}N, so N = {N:.2f}"), ("M1", "Resolves horizontally"), ("A1", f"F = N sin θ = {Fr:.2f}"),
             ("M1", "Resolves vertically"), ("A1", f"R + N cos θ = {M}g, R = {R:.2f}"), ("M1", "Solves their equations for F and R"), ("M1", "√(F² + R²)"), ("A1", f"Magnitude = {ans4(res)}")),
          [f"sin θ = {o_}/{h_}, cos θ = {a_}/{h_}", "Moments about A give N", "Resolve both ways at A", "Combine F and R"],
          ["Taking N as vertical", "Using the length to C as the lever arm for the weight", "Giving only R or only F"], cw="Find"))
    return out
Q04C = (("B", "normal reaction between the ramp and the drum at C", "It increases (the weight's moment about A is larger)"),
        ("A", "friction force at A", "It decreases (N at C is smaller, and F = N sin θ)"),
        ("B", "normal reaction between the ramp and the ground at A", "It decreases (N at C is larger, so R = Mg − N cos θ is smaller)"))
def q04c():
    out = []
    for o, (end, what, ans) in zip(Q04P, Q04C):
        out.append(sh(f"new ramp; centre of mass nearer {end}; asks about the {what.split(' between')[0].split(' at')[0]}", q04_stem(o) + f"The ramp is still in equilibrium in this position but the ramp is not now modelled as being uniform.\n\nGiven that the centre of mass of the ramp is assumed to be closer to {end} than to {'B' if end == 'A' else 'A'},\n\n(c) state how this would affect the magnitude of the {what}.\n\n(1)", ans,
          ms(("B1", ans.split(' (')[0])), ["Moments about A: N × AC = Mg × (distance of G from A) cos θ", "Then resolve"], ["Saying it stays the same"], cw="State"))
    return out
U["Q04_U02"] = dict(type="mechanics (moments, rigid body in equilibrium)", method="Moments about A, resolve twice, magnitude.", profile={"answer": "2 or 3 s.f."}, gen=q04b, orig="67 or 66.5 N")
U["Q04_U03"] = dict(type="mechanics (moments, non-uniform rod)", method="Effect of moving the centre of mass.", profile={"answer": "increase/decrease"}, gen=q04c, orig="reaction at C decreases")

# Q05 two projectiles collide
Q05P = ((16, 50, 40, 2), (25, 30, 60, 2), (18, 35, 45, F(3, 2)))
def q05_info(o):
    U_, al, d, T = o; T = float(T); a = math.radians(al)
    vx = U_ * math.cos(a); vy = U_ * math.sin(a) - g * T
    sp_ = math.hypot(vx, vy); ang = math.degrees(math.atan(abs(vy) / vx))
    h = U_ * math.sin(a) * T - 4.9 * T * T; assert h > 0.5
    qx = d / T - vx; qy = U_ * math.sin(a); th = math.degrees(math.atan2(qy, qx)); u = math.hypot(qx, qy); assert qx > 0
    return vx, vy, sp_, ang, th, u
def q05_stem(o):
    U_, al, d, T = o
    return (f"The points A and B lie {d} m apart on horizontal ground. At time t = 0 two small balls, P and Q, are projected in the vertical plane containing AB.\n\nBall P is projected from A with speed {U_} m s⁻¹ at {al}° to AB.\n\nBall Q is projected from B with speed u m s⁻¹ at angle θ to BA.\n\n"
            f"At time t = {fs(T) if F(T).denominator == 1 else dec(T)} seconds, P and Q collide.\n\nUntil they collide, the balls are modelled as particles moving freely under gravity.\n\n")
def q05a():
    out = []
    for o in Q05P:
        U_, al, d, T = o; vx, vy, sp_, ang, th, u = q05_info(o)
        dirn = "below" if vy < 0 else "above"
        out.append(sh("new projection", q05_stem(o) + "(a) Find the velocity of P at the instant before it collides with Q.\n\n(6)", f"{sg(sp_)} m s⁻¹ at {ang:.1f}° {dirn} the horizontal",
          ms(("B1", f"Horizontal speed {U_}cos {al}° = {vx:.3f}"), ("M1", "Vertical velocity at the collision time"), ("A1", f"{U_}sin {al}° − {dec(T)}g = {vy:.3f}"), ("M1", "Uses tan⁻¹ for the direction"), ("M1", "Uses Pythagoras for the speed"), ("A1", f"{sg(sp_)} m s⁻¹ at {ang:.1f}° {dirn} the horizontal")),
          ["Horizontal component constant", "Vertical: v = u − gt", "Combine magnitude and direction"], ["Giving speed only", "Not saying above/below", "Using g = 10"], cw="Find"))
    return out
def q05b():
    out = []
    for o in Q05P:
        U_, al, d, T = o; vx, vy, sp_, ang, th, u = q05_info(o); assert f"{th:.1f}" != "52.5"
        out.append(sh("new projection", q05_stem(o) + "(b) Find\n\n(i) the size of angle θ,\n\n(ii) the value of u.\n\n(6)", f"(i) θ = {th:.1f}°; (ii) u = {sg(u)}",
          ms(("M1", f"Sum of horizontal distances = {d} at t = {dec(T)}"), ("A1", f"{U_}cos {al}° × {dec(T)} + u cos θ × {dec(T)} = {d}"), ("M1", "Vertical distances equal (so vertical components equal)"), ("A1", f"u sin θ = {U_}sin {al}° = {U_*math.sin(math.radians(al)):.3f}"),
             ("M1", "Solves for both θ and u"), ("A1", f"θ = awrt {th:.1f}°, u = awrt {sg(u)}")),
          [f"u cos θ = {d}/{dec(T)} − {vx:.3f} = {d/float(T) - vx:.3f}", f"u sin θ = {U_*math.sin(math.radians(al)):.3f}", "tan θ = sin/cos ratio; Pythagoras for u"],
          ["Assuming the balls are at the same height only at the top", "Using the full distance for Q"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="mechanics (projectiles, velocity)", method="Components at time t, magnitude and direction.", profile={"answer": "3 s.f. and 1 d.p. angle"}, gen=q05a, orig="19.8 m s⁻¹ at 29.0° below")
U["Q05_U02"] = dict(type="mechanics (projectiles, collision)", method="Horizontal distances add to AB; vertical components equal.", profile={"answer": "1 d.p. angle; 3 s.f."}, gen=q05b, orig="θ = 52.5°, u = 12.6")
fixall(U)
