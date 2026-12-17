"""ExamKI shadows for Edexcel A-level Maths 9MA0 October 2020 Paper 32 (Mechanics), part A: Q01_U01 to Q03_U02. 3 shadows per unit. g = 9.8."""
from ek9 import *
import sympy as sp
P = "EDX_9MA0_2020_OCTOBER_32"
U = {}; SKIP = {}

def co(n, v=""):
    n = F(n)
    if v == "": return fs(abs(n))
    return v if abs(n) == 1 else f"{fs(abs(n))}{v}"
def lin(terms):
    """terms: list of (coef, var) -> 'a + bt − ct²' string, first term keeps its sign."""
    s = ""
    for k, (c, v) in enumerate(terms):
        c = F(c)
        if c == 0: continue
        body = co(c, v)
        if k == 0 or not s: s += ("−" if c < 0 else "") + body
        else: s += (" − " if c < 0 else " + ") + body
    return s
def vec(a, b):
    return f"({co(a,'i') if a>0 else '−'+co(a,'i')} {'−' if b<0 else '+'} {co(b,'j')})".replace(" + −", " − ")
def vs(a, b):
    a, b = F(a), F(b)
    return (("−" if a < 0 else "") + co(a, "i")) + (" − " if b < 0 else " + ") + co(b, "j")

# Q01 inclined plane, brick on the point of sliding: tan a = n/d, mu = tan a
Q01P = ((5, 12, 13, "crate", "box"), (8, 15, 17, "block", "wooden block"), (7, 24, 25, "box", "parcel"))
def q01_stem(n, d, h, a, b, Pl="P"):
    return (f"A rough plane is inclined to the horizontal at an angle α, where tan α = {n}/{d}\n\nA {a} P of mass m is placed on the plane.\n\nThe coefficient of friction between P and the plane is μ\n\n"
            f"{a[0].upper()+a[1:]} P is in equilibrium and on the point of sliding down the plane.\n\n{a[0].upper()+a[1:]} P is modelled as a particle.\n\nUsing the model,\n\n")
def q01a():
    out = []
    for n, d, h, a, b in Q01P:
        assert n*n + d*d == h*h and F(n, d) != F(3, 4) and F(d, h) != F(4, 5)
        R = F(d, h); Fr = F(n, h); mu = Fr/R; assert mu == F(n, d)
        txt = q01_stem(n, d, h, a, b) + f"(a) find, in terms of m and g, the magnitude of the normal reaction of the plane on {a} P\n\n(2)\n\n(b) show that μ = {n}/{d}\n\n(4)"
        out.append(sh("new gradient and object", txt, f"(a) R = ({fs(R)})mg; (b) μ = {n}/{d}",
          ms(("M1", "(a) Resolve perpendicular to the plane", "Correct number of terms, condone sin/cos confusion"), ("A1", f"R = mg cos α = ({fs(R)})mg", f"cao with no wrong working seen; mg cos {math.degrees(math.acos(float(R))):.2f}° is A0"),
             ("M1", "(b) Resolve parallel to the plane (or horizontally or vertically)", "Correct number of terms, condone sin/cos confusion"), ("A1", f"F = mg sin α  or  R sin α = F cos α"),
             ("M1", "Use F = μR and solve for μ", "Must use F = μR to obtain a numerical value; independent M mark"), ("A1*", f"μ = {n}/{d}", "Given answer correctly obtained")),
          [f"cos α = {d}/{h}, sin α = {n}/{h} (from the right-angled triangle with sides {n}, {d}, {h})", f"R = mg cos α = ({fs(R)})mg", f"F = mg sin α = ({fs(Fr)})mg", f"F = μR so μ = ({fs(Fr)})mg ÷ ({fs(R)})mg = {n}/{d}"],
          ["Using R = mg", "Writing mg cos α with a rounded angle, losing the exact value", "Resolving with sin and cos swapped"], cw="Find"))
    return out
U["Q01_U01"] = dict(type="mechanics (limiting friction on a slope, show that)", method="R = mg cos α; F = mg sin α; F = μR so μ = tan α.", profile={"givens": "tan α a fraction from a Pythagorean triple", "answer": "fraction R coefficient; fraction μ"}, gen=q01a, orig="R = 4mg/5; mu = 3/4")

def q01_ctx(n, d, a):
    A = a[0].upper() + a[1:]
    return (f"A rough plane is inclined to the horizontal at an angle α, where tan α = {n}/{d}\n\nA {a} P of mass m is placed on the plane. The coefficient of friction between P and the plane is μ\n\n"
            f"{A} P is in equilibrium and on the point of sliding down the plane. It has been shown that μ = {n}/{d}\n\nFor this part, you are not required to do any further calculations.\n\n")
Q01DATA = (("heavier", "much heavier", "crate"), ("lighter", "much lighter", "block"), ("heavier", "much heavier", "box"))
def q01b():
    out = []
    for (n, d, h, a, b), (cmp_, adv, _) in zip(Q01P, Q01DATA):
        assert n*n + d*d == h*h
        txt = q01_ctx(n, d, a) + f"{a[0].upper()+a[1:]} P is now removed from the plane and a {adv} {b} Q is placed on the plane.\n\nThe coefficient of friction between Q and the plane is also {n}/{d}\n\n(c) Explain briefly why {b} Q will remain at rest on the plane.\n\n(1)"
        ans = f"The force down the plane (Mg sin α) and the maximum friction (({n}/{d}) × Mg cos α) are both proportional to the mass M, so M cancels and friction (({fs(F(n,h))})Mg) can still balance the force down the plane"
        out.append(sh("new gradient; " + cmp_ + " second object", txt, ans,
          ms(("B1", "Forces still balance as the mass M cancels, oe", "Must have the 3 ideas: friction (or the maximum friction) and the force down the plane (weight component) both change in the same proportion, so they still balance", "eg the maximum friction increases by the same factor as the weight component down the plane")),
          ["Mass appears in both the friction and the weight component", f"Maximum friction = μMg cos α = ({fs(F(n,h))})Mg = Mg sin α", "So the forces still balance"],
          ["Saying friction depends only on the roughness, not the weight", "Saying a heavier object has more friction without comparing with the weight component"], cw="Explain"))
    return out
U["Q01_U02"] = dict(type="mechanics (explain equilibrium, mass cancels)", method="Friction and weight component both scale with mass so still balance.", profile={"answer": "explanation"}, gen=q01b, orig="m cancels; the forces still balance")

def q01c():
    out = []
    data = ((F(8, 10), "down", "block"), (F(12, 10), "down", "parcel"), (F(6, 10), "up", "box"))
    for (n, d, h, a, b), (sp_, dirn, _), (_c, adv, _o) in zip(Q01P, data, Q01DATA):
        txt = q01_ctx(n, d, a) + (f"{a[0].upper()+a[1:]} P is now removed from the plane and a {adv} {b} Q is placed on the plane. The coefficient of friction between Q and the plane is also {n}/{d}\n\n"
              f"{b[0].upper()+b[1:]} Q is now projected with speed {dec(sp_)} m s⁻¹ {dirn} a line of greatest slope of the plane.\n\n{b[0].upper()+b[1:]} Q is modelled as a particle.\n\nUsing the model,\n\n(d) describe the motion of {b} Q, giving a reason for your answer.\n\n(2)")
        if dirn == "down":
            ans = f"Q slides down the plane at constant speed ({dec(sp_)} m s⁻¹) because there is no resultant force down the plane (no acceleration)"
            rows = ms(("B1", f"{b[0].upper()+b[1:]} Q slides down the plane with constant speed", "Must say constant speed (the speed stays at the projection speed)"), ("B1", "No resultant force down the plane (so no acceleration), oe", "Friction up the plane equals the weight component down the plane", "Can be scored if they do the calculation"))
            st = [f"μ = tan α, so the friction ({n}/{d}) × Mg cos α equals Mg sin α", "Sliding, so friction is limiting and acts up the plane", "Resultant force down the plane is zero, so a = 0"]
            er = ["Saying it speeds up because it is moving", "Saying it stops because of friction", "Not saying constant"]
            var = "new speed and object"
        else:
            ans = f"Q slows down (decelerates) and comes to rest, because friction and the weight component both act down the plane, so there is a resultant force down the plane. Since μ = tan α, friction can then hold Q, so it comes to rest and then remains at rest"
            rows = ms(("B1", "Q decelerates (slows down) as it moves up the plane, comes to rest and then remains at rest (as μ = tan α, friction can hold it in equilibrium)", "Must say it stays at rest; 'comes to rest' alone is B0"), ("B1", "There is a resultant force down the plane, as friction and the component of weight both act down the plane, oe", "Accept the deceleration 2g sin α found, but this is not required"))
            st = ["Moving up, so friction acts down the plane", "Weight component Mg sin α also acts down the plane", "Resultant force down the plane, so Q decelerates and comes to rest", f"At rest, friction needed is Mg sin α = μMg cos α, which is available, so Q then remains at rest"]
            er = ["Saying it moves at constant speed as in the sliding-down case", "Giving friction up the plane"]
            var = "projected up the plane (different motion)"
        out.append(sh(var, txt, ans, rows, st, er, cw="Describe"))
    return out
U["Q01_U03"] = dict(type="mechanics (describe motion on a limiting slope)", method="μ = tan α so resultant force zero: constant speed.", profile={"answer": "description"}, gen=q01c, orig="constant speed; no resultant force")

# Q02 vector suvat
def q02_stem(a, u):
    return f"A particle P moves with acceleration {vec(*a)} m s⁻²\n\nAt time t = 0, P is moving with velocity {vec(*u)} m s⁻¹\n\n"
Q02A = (((3, -4), (-5, 2), 3), ((5, -2), (-3, 4), 3), ((6, -3), (-9, 2), 2))
def q02a():
    out = []
    for a, u, t in Q02A:
        v = (u[0] + a[0]*t, u[1] + a[1]*t); assert v != (6, -8) and all(x != 0 and abs(x) != 1 for x in v) and v[1] < 0
        out.append(sh("new vectors and time", q02_stem(a, u) + f"(a) Find the velocity of P at time t = {t} seconds.\n\n(2)", f"{vec(*v)} m s⁻¹",
          ms(("M1", f"Use of v = u + at, or integrate with initial velocity as the constant: v = {vec(*u)} + {t}{vec(*a)}", "Allow sign errors"), ("A1", f"{vec(*v)} (m s⁻¹)", "cao; isw if they go on to find the speed")),
          [f"v = u + at = {vec(*u)} + {t}{vec(*a)}", f"= {vec(*v)}"], ["Using v = at (leaving out u)", f"Adding {t} to each component"], cw="Find"))
    return out
U["Q02_U01"] = dict(type="mechanics (vectors: v = u + at)", method="v = u + at with vectors.", profile={"givens": "integer vectors with negatives", "answer": "integer vector"}, gen=q02a, orig="(6i − 8j)")

Q02B = ((3, -5, -3, 2, F(-77, 10), F(11, 5)), (5, -5, -2, 5, F(-12, 5), F(12, 5)), (4, -5, 3, 5, F(-39, 10), F(13, 5)))
def q02b():
    out = []
    for ax, ay, ux, uy, Y, T in Q02B:
        A = F(ay, 2); roots = sp.solve(sp.Rational(ay, 2)*sp.Symbol('T')**2 + uy*sp.Symbol('T') - sp.Rational(Y.numerator, Y.denominator), sp.Symbol('T')); pos = [r for r in roots if r > 0]
        assert len(roots) == 2 and len(pos) == 1 and F(int(pos[0].p), int(pos[0].q)) == T and T != F(9, 5)
        neg = [F(int(r.p), int(r.q)) for r in roots if r < 0][0]
        lam = ux*T + F(ax, 2)*T*T; assert lam > 0 and lam != F(288, 100) and terminates(lam)
        Yd = dec(Y); Ld = dec(lam); aj = dec(-A) ; q = f"{Yd} = {uy}T − {dec(-A)}T²"
        eq = f"{dec(-A)}T² − {uy}T + {dec(Y)} = 0".replace("+ −", "− ")
        txt = q02_stem((ax, ay), (ux, uy)) + f"At time t = 0, P passes through the origin O.\n\nAt time t = T seconds, where T > 0, the particle P passes through the point A.\n\nThe position vector of A is (λi − {dec(-Y)}j) m relative to O, where λ is a constant.\n\n(b) Find the value of T.\n\n(4)\n\n(c) Hence find the value of λ\n\n(2)"
        out.append(sh("new vectors and position", txt, f"(b) T = {dec(T)}; (c) λ = {Ld}",
          ms(("M1", "(b) Solve the problem using r = ut + ½at² (or integration); M0 if u = 0", "Or any complete method, eg v = u + aT and r = ½(u + v)T"), ("A1", f"j components: −{dec(-Y)} = {uy}T − {aj}T²", "Ignore the i terms; may be implied by an algebraic equation"),
             ("M1", "Equate j components to give an equation in T only (a 3-term quadratic)"), ("A1", f"T = {dec(T)}", f"Reject T = {fs(neg)} as T > 0"),
             ("M1", f"(c) Substitute their T (M0 if T < 0) into the i component to give an equation in λ only: λ = {ux}T + {dec(F(ax,2))}T²"), ("A1", f"λ = {Ld}", "oe; accept awrt to 2 s.f. or better")),
          [f"r = ut + ½at²: j components: {Yd} = {uy}T + ½({ay})T²", f"{eq}", f"T = {fs(neg)} or T = {fs(T)}; T > 0 so T = {dec(T)}", f"i components: λ = ({ux})({dec(T)}) + ½({ax})({dec(T)})² = {Ld}"],
          ["Using u = 0", "Not rejecting the negative root of the quadratic", "Mixing i and j components", "Using the speed instead of the position"], cw="Find"))
    return out
U["Q02_U02"] = dict(type="mechanics (vectors: r = ut + ½at², quadratic for T)", method="Equate j components for T (reject negative root); substitute into i component.", profile={"givens": "integer vectors; position j-component negative decimal", "working": "3-term quadratic, one negative root", "answer": "1 d.p. T; 2 d.p. lambda"}, gen=q02b, orig="T = 1.8; lambda = 2.88")

# Q03(i) integrate acceleration (i) ; (ii) differentiate position, speed given
Q03A = ((4, 3, 14, 3.5, 2, 2, 2), (8, 6, 10, 2.5, 1, 3, 4), (6, 6, 9, 3, 1, 1, 1))   # q, p, c, t0, t1, r, s ; T = 2
def q03a():
    out = []
    t = sp.Symbol('t'); T = 2
    for q, p, c, t0, t1, r, s in Q03A:
        t0 = F(t0).limit_denominator(4); t1 = F(t1).limit_denominator(4); h = F(q, 2)
        assert c + p*t0 - h*t0**2 == 0 and c - p*t1 - h*t1**2 == 0 and t0 > T and t0 != F(9, 2)
        vi = c + p*T - h*T*T; vj = r*T - F(s, 3)*T**3; assert is_int(vi) and not is_int(vj) and vj < 0 and (vi, vj) != (8, F(-28, 3))
        Vi = lin([(c, ""), (p, "t"), (-h, "t²")]); Vj = f"{co(r, 't')} − ({s}/3)t³"
        eqn = f"{lin([(c, ''), (p, 't'), (-h, 't²')])} = 0"
        vjd = f"({fs(abs(vj))})j" if not is_int(vj) else f"{abs(vj)}j"
        txt = (f"At time t seconds, where t ≥ 0, a particle P moves so that its acceleration a m s⁻² is given by\n\na = ({lin([(p, ''), (-q, 't')])})i + ({lin([(r, ''), (-s, 't²')])})j\n\nAt the instant when t = 0, the velocity of P is {c}i m s⁻¹\n\n(a) Find the velocity of P when t = {T}\n\n(3)\n\n(b) Find the value of t at the instant when P is moving in a direction perpendicular to i\n\n(3)")
        tz = dec(t0)
        out.append(sh("new acceleration and initial velocity", txt, f"(a) {vi}i − {vjd} m s⁻¹ (= {vi}i − {abs(float(vj)):.3g}j); (b) t = {tz}",
          ms(("M1", "(a) Integrate a with respect to t to obtain a velocity", "At least 3 terms with powers increasing by 1; M0 if just multiplying by t"), ("A1", f"v = ({Vi})i + ({Vj})j (+C)", "Constant of integration must be given by the initial velocity"),
             ("A1", f"{vi}i − {vjd} (m s⁻¹)", f"Accept {vi}i − {abs(float(vj)):.2f}j or better; isw if speed found"),
             ("M1", "(b) Equate the i component of v to zero", "Must have an equation in t only, from integration"), ("A1ft", f"{eqn}", "ft their v; must be a 3-term quadratic"), ("A1", f"t = {tz}", "Ignore an incorrect second solution (t = −" + dec(t1) + ")")),
          [f"v = ∫a dt = ({Vi})i + ({Vj})j, the constant in i being {c}", f"At t = {T}: v = {vi}i − {vjd}", f"i component = 0: {eqn}", f"t = {tz} (or t = −{dec(t1)}), and t ≥ 0 so t = {tz}"],
          ["Multiplying a by t instead of integrating", "Leaving out the initial velocity", "Setting the j component to zero in (b)", "Giving t = −" + dec(t1) + " as well"], cw="Find"))
    return out
U["Q03_U01"] = dict(type="mechanics (variable acceleration: integrate vector, perpendicular to i)", method="Integrate a with initial velocity; i component = 0, quadratic in t.", profile={"givens": "integer coefficients", "answer": "(a) vector with a fraction in j; (b) positive half-integer t, second root negative"}, gen=q03a, orig="(a) 8i − 28/3 j; (b) t = 4.5")

Q03B = ((1, 9, 12, 15), (2, 12, 5, 13), (3, 8, 6, 10))   # b, c (j coefficient), w, speed
def q03b():
    out = []
    t = sp.Symbol('t')
    for b, c, w, S in Q03B:
        assert c*c + w*w == S*S and b < w and (b + w) % 2 == 1 and S != 5
        t0 = F(b + w, 2); t1 = F(w - b, 2)
        sol = sp.solve((2*t - b)**2 + c*c - S*S, t); assert sorted(sol) == sorted([sp.Rational(b + w, 2), sp.Rational(b - w, 2)]) and t0 != F(5, 2)
        bt = "t" if b == 1 else f"{b}t"
        v = f"(2t − {b})i + {c}j"; eqn = f"(2t − {b})² + {c}² = {S}²"
        txt = f"At time t seconds, where t ≥ 0, a particle Q moves so that its position vector r metres, relative to a fixed origin O, is given by\n\nr = (t² − {bt})i + {c}tj\n\nFind the value of t at the instant when the speed of Q is {S} m s⁻¹\n\n(6)"
        out.append(sh("new position vector and speed", txt, f"t = {dec(t0)}",
          ms(("M1", "Differentiate r with respect to t to obtain the velocity", "At least 2 terms with powers decreasing by 1; M0 if just dividing by t"), ("A1", f"v = {v}"),
             ("M1", "Use the magnitude to give an equation in t only", "Must have differentiated; M0 if they use √(x² − y²)"), ("A1", f"{eqn}", f"or √[(2t − {b})² + {c}²] = {S}"),
             ("M1", "Solve a 3-term quadratic for t which came from differentiating and using a magnitude", "Can be implied by a correct answer with no working"), ("A1", f"t = {dec(t0)}", f"Ignore or reject t = {dec(-t1)} as t ≥ 0")),
          [f"v = dr/dt = {v}", f"|v| = {S}: {eqn}", f"2t − {b} = ±{w}", f"t = {dec(t0)} or t = {dec(-t1)}; t ≥ 0 so t = {dec(t0)}"],
          ["Using the position vector instead of the velocity", f"Not rejecting t = {dec(-t1)}", "Using the speed squared without squaring the i component correctly", "Using √(x² − y²)"], cw="Find"))
    return out
U["Q03_U02"] = dict(type="mechanics (differentiate position vector, given speed)", method="v = dr/dt; |v|² = S²; solve the quadratic and reject the negative root.", profile={"givens": "integer coefficients", "answer": "positive half-integer t"}, gen=q03b, orig="t = 2.5")
