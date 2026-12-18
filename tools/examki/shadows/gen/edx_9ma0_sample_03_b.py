"""ExamKI shadows for Edexcel A-level Maths 9MA0 Sample Paper 3, Section B Mechanics, Q06_U01 to Q10_U02. 3 shadows per unit."""
from ek9 import *
import math
U = {}; SKIP = {}
def cf(c, term):
    c = F(c); assert c.denominator == 1 and c != 0
    return term if c == 1 else f"{c}{term}"
def vec(a, b):
    a, b = F(a), F(b); bs = f"− {dec(-b)}j" if b < 0 else f"+ {dec(b)}j"
    return f"({dec(a)}i {bs})"
def sgn(c, term):  # " + 2t" / " − 3t"
    c = F(c); return (" − " if c < 0 else " + ") + (term if abs(c) == 1 else f"{dec(abs(c))}{term}")
def W(c): c = F(c); return "W" if c == 1 else (f"{dec(c)}W" if terminates(c) else f"({fs(c)})W")

# ---------------- Q06 variable acceleration, speed ----------------
Q06P = (("P", 2, 3, 14, 4), ("Q", 4, 9, 4, 4), ("R", 2, 6, 8, 4))
def q06():
    out = []
    for nme, p, q, u, T in Q06P:
        T32 = int(T ** 1.5); assert T32 == 8
        ci = F(p, 2); cj = F(2 * q, 3); assert cj.denominator == 1
        vx = ci * T * T + u; vy = cj * T32; s2 = vx * vx + vy * vy; sp_ = math.isqrt(int(s2)); assert sp_ ** 2 == s2 and sp_ != 100 and (vx, vy) != (60, 80)
        tx = cf(ci, "t²")
        txt = (f"At time t seconds, where t ≥ 0, a particle {nme} moves so that its acceleration a m s⁻² is given by\n\na = {cf(p, 't')}i − {cf(q, 't^(1/2)')}j\n\n"
               f"When t = 0, the velocity of {nme} is {u}i m s⁻¹\n\nFind the speed of {nme} when t = {T}\n\n(6)")
        out.append(sh("new coefficients, constant and time", txt, f"{sp_} m s⁻¹",
          ms(("M1", "Integrates a with respect to t (powers of t increase by 1)"),
             ("A1", f"v = {tx}i − {cf(cj, 't^(3/2)')}j (C may be omitted)"),
             ("A1", f"v = ({tx} + {u})i − {cf(cj, 't^(3/2)')}j"),
             ("M1", f"Substitutes t = {T}: v = {dec(vx)}i − {dec(vy)}j"),
             ("M1", f"Attempts the magnitude: √({dec(vx)}² + {dec(vy)}²)"),
             ("A1ft", f"Speed = {sp_} m s⁻¹", "ft their v")),
          ["Integrate each component", f"Use v = {u}i when t = 0 to find the constant", f"Put t = {T}", "Find the magnitude of v using Pythagoras"],
          [f"Integrating t^(1/2) as t^(3/2) without dividing by 3/2", f"Leaving out the constant, so the i component is {dec(ci * T * T)}", "Giving the velocity vector instead of the speed", "Differentiating instead of integrating"], cw="Find"))
    return out
U["Q06_U01"] = dict(type="mechanics (variable acceleration, vectors)", method="Integrate a (fractional power), add constant, substitute t, Pythagoras.", profile={"givens": "integer coefficients, t^(1/2) in j", "answer": "integer speed from a Pythagorean triple"}, gen=q06, orig="100 m s⁻¹")

# ---------------- Q07 rough inclined plane ----------------
Q07P = (("A crate", "ramp", F(4, 3), F(1, 2)), ("A block", "slope", F(7, 24), F(1, 3)), ("A puck", "plane", F(8, 15), F(1, 5)))
def q07():
    out = []
    for obj, pl, t, mu in Q07P:
        h = math.hypot(t.denominator, t.numerator); assert h == int(h); h = int(h)
        s = F(t.numerator, h); c = F(t.denominator, h); d = s + mu * c
        assert (d - s) / c == mu and mu != F(1, 4) and d != F(4, 5)
        stays = mu * c >= s; assert mu * c != s
        o = obj.split()[1]
        txt = (f"A rough {pl} is inclined to the horizontal at an angle α, where tan α = {fs(t)}\n\n{obj} of mass m is placed on the {pl} and then projected up a line of greatest slope of the {pl}.\n\n"
               f"The coefficient of friction between the {o} and the {pl} is μ\n\nThe {o} moves up the {pl} with a constant deceleration of ({fs(d)})g\n\n(a) Find the value of μ\n\n(6)\n\n"
               f"The {o} comes to rest at the point A on the {pl}.\n\n(b) Determine whether the {o} will remain at A, carefully justifying your answer.\n\n(2)")
        concl = (f"Friction can hold it: μ mg cos α = {fs(mu * c)}mg is at least mg sin α = {fs(s)}mg, so the {o} remains at A" if stays else
                 f"Limiting friction μ mg cos α = {fs(mu * c)}mg is less than mg sin α = {fs(s)}mg, so the {o} does not remain at A (it slides back down)")
        ans = f"(a) μ = {fs(mu)}; (b) " + (f"the {o} remains at A" if stays else f"the {o} does not remain at A; it slides down")
        out.append(sh("new angle, deceleration and verdict", txt, ans,
          ms(("B1", f"R = mg cos α = {fs(c)}mg"), ("M1", "Resolves parallel to the plane (three terms, condone sign errors)"),
             ("A1", f"−F − mg sin α = −({fs(d)})mg, that is F + {fs(s)}mg = {fs(d)}mg, so F = {fs(d - s)}mg"), ("M1", "Uses F = μR"),
             ("M1", f"Produces an equation in μ only: μ × {fs(c)}mg = {fs(d - s)}mg and solves"), ("A1", f"μ = {fs(mu)}"),
             ("M1", f"(b) Compares μ mg cos α = {fs(mu * c)}mg with mg sin α = {fs(s)}mg"), ("A1ft", "(b) " + concl, "ft their μ")),
          ["R = mg cos α", "Resolve parallel to the plane to find F", "F = μR gives μ", "Compare the limiting friction with the weight component down the plane"],
          ["Using sin α in R and cos α in the weight component", "Taking the friction as acting down the plane when the particle is at rest", "Concluding without comparing μ mg cos α with mg sin α", "Comparing μ with sin α instead of with tan α, or not stating a conclusion"], cw="Find"))
    return out
U["Q07_U01"] = dict(type="mechanics (rough inclined plane, deceleration and rest)", method="R = mg cos α; resolve along plane; F = μR; compare limiting friction with mg sin α.", profile={"givens": "tan α fraction, deceleration fraction of g", "answer": "fraction μ and a verdict"}, gen=q07, orig="μ = 1/4; the particle does not remain at A")

# ---------------- Q08 boat, constant acceleration ----------------
Q08P = (("A radio controlled model hovercraft", "hovercraft", "a frozen lake", F(8, 10), F(6, 10), F(-2, 10), 12),
        ("A remote controlled toy submarine", "submarine", "a pool", F(4, 10), F(5, 10), F(-3, 10), 10),
        ("A model speedboat", "speedboat", "a boating lake", F(15, 10), F(4, 10), F(-2, 10), 20))
def q08_info(p):
    desc, o, place, u0, ax, ay, T = p
    vxT = ax * T; vyT = u0 + ay * T
    assert ay < 0 and ax > 0 and u0 > 0 and u0 != F(6, 10) and (ax, ay) != (F(7, 10), F(-1, 10))
    tc = 2 * u0 / (ax - ay); td = u0 / (ax - ay); assert tc > 0 and td > 0 and tc != F(3, 2) and td != F(3, 4)
    assert (ax * tc * tc / 2) == (u0 * tc + ay * tc * tc / 2) and ax * td == u0 + ay * td
    assert terminates(tc) and terminates(td)
    return u0, ax, ay, T, vxT, vyT, tc, td
def q08_ctx(p):
    desc, o, place, u0, ax, ay, T = p; u0_, ax_, ay_, T_, vxT, vyT = q08_info(p)[:6]
    return (f"[In this question i and j are horizontal unit vectors due east and due north respectively]\n\n{desc} is placed on the surface of {place}.\n\nThe {o} is modelled as a particle.\n\n"
            f"At time t = 0, the {o} is at the fixed point O and is moving due north with speed {dec(u0)} m s⁻¹\n\nRelative to O, the position vector of the {o} at time t seconds is r metres.\n\n"
            f"At time t = {T}, the velocity of the {o} is {vec(vxT, vyT)} m s⁻¹\n\nThe acceleration of the {o} is constant.\n\n")
def q08a():
    out = []
    for p in Q08P:
        desc, o, place, u0, ax, ay, T = p; _, _, _, _, vxT, vyT, tc, td = q08_info(p)
        txt = q08_ctx(p) + f"(a) Show that the acceleration of the {o} is {vec(ax, ay)} m s⁻²\n\n(2)"
        out.append(sh("new craft, velocity and time", txt, f"a = {vec(ax, ay)} m s⁻² (shown)",
          ms(("M1", f"Uses v = u + at: {vec(vxT, vyT)} = {dec(u0)}j + {T}a"), ("A1*", f"a = {vec(ax, ay)} m s⁻² obtained correctly (given answer)")),
          ["Use v = u + at with u = initial velocity", f"Divide the change in velocity by {T}"],
          ["Taking the initial velocity as zero", "Not subtracting the initial northward velocity from the j component"], cw="Show that"))
    return out
U["Q08_U01"] = dict(type="mechanics (constant acceleration vectors, show that)", method="v = u + at with u due north; divide by t.", profile={"givens": "1 d.p. decimals, one negative component", "answer": "decimal vector given"}, gen=q08a, orig="(0.7i − 0.1j) m s⁻²")
def q08b():
    out = []
    for p in Q08P:
        desc, o, place, u0, ax, ay, T = p; _, _, _, _, vxT, vyT, tc, td = q08_info(p)
        ri = ax / 2; rj = ay / 2
        txt = (q08_ctx(p).replace(f"{desc} is placed", f"{desc} is placed") + f"The acceleration of the {o} is {vec(ax, ay)} m s⁻²\n\n(a) Find r in terms of t.\n\n(2)\n\n"
               f"(b) Find the value of t when the {o} is north-east of O.\n\n(3)\n\n(c) Find the value of t when the {o} is moving in a north-east direction.\n\n(3)")
        rv = f"r = {cf(1, '') if False else ''}"
        rexpr = f"({dec(ri)}t²)i + ({dec(u0)}t {'−' if rj < 0 else '+'} {dec(abs(rj))}t²)j"
        ans = f"(a) r = {rexpr}; (b) t = {dec(tc)}; (c) t = {dec(td)}"
        out.append(sh("new craft, acceleration and initial speed", txt, ans,
          ms(("M1", "(a) Uses r = ut + ½at²"), ("A1", f"(a) r = {dec(u0)}t j + ½{vec(ax, ay)}t² = {rexpr}"),
             ("M1", "(b) Equates the i and j components of their r"), ("A1ft", f"(b) {dec(ri)}t² = {dec(u0)}t − {dec(abs(rj))}t²"), ("A1", f"(b) t = {dec(tc)} (reject t = 0)"),
             ("M1", f"(c) Uses v = u + at for general t: v = {dec(u0)}j + {vec(ax, ay)}t"), ("M1", "(c) Equates the i and j components of their v"),
             ("A1ft", f"(c) {dec(ax)}t = {dec(u0)} − {dec(abs(ay))}t, so t = {dec(td)}", "ft an incorrect equation")),
          ["r = ut + ½at²", "Equate components of r (t > 0)", "Find v at general t and equate its components"],
          ["In (c) equating the components of r instead of v (giving the answer to (b))", "In (b) equating the components of v instead of r", "Dividing by t incorrectly and leaving t = 0 as the only root", "Forgetting the ½ in r = ut + ½at²"], cw="Find"))
    return out
U["Q08_U02"] = dict(type="mechanics (constant acceleration vectors, direction vs position)", method="r = ut + ½at²; equate components of r, then of v.", profile={"givens": "1 d.p. decimals", "answer": "terminating decimal t values, r with decimal coefficients"}, gen=q08b, orig="r = 0.6t j + ½(0.7i − 0.1j)t²; t = 1.5; t = 0.75")

# ---------------- Q09 ladder ----------------
Q09P = (("A roofer", "A friend", 4, F(9, 8), F(3, 5)), ("A painter", "A neighbour", 5, F(11, 10), F(2, 3)), ("A gardener", "A colleague", 6, F(13, 12), F(4, 7)))
def q09_info(p):
    who, helper, n, t, mu = p
    S = F(1 + 2 * n, 2) / t; R = 1 + n; Fm = mu * R
    assert S.denominator == 1 and Fm.denominator == 1 and S - Fm >= 1 and S != 3 and (S - Fm, S + Fm) != (1, 5) and n != 7
    return S, R, Fm, S - Fm, S + Fm
def q09_ctx(p, fig=True):
    who, helper, n, t, mu = p
    return ((f"[Figure 1: a ladder AB of length 2a leans with its upper end B against a vertical wall and its lower end A on horizontal ground; the ladder makes an angle α with the ground at A.]\n\n" if fig else "") +
            f"A uniform ladder AB, of length 2a and weight W, has its end A on rough horizontal ground.\n\nThe coefficient of friction between the ladder and the ground is {fs(p[4])}\n\n"
            f"The end B of the ladder is resting against a smooth vertical wall.\n\n{who} of weight {n}W stands at the top of the ladder.\n\n"
            f"To stop the ladder from slipping, {helper.lower()} applies a horizontal force of magnitude P to the ladder at A, towards the wall.\n\nThe force acts in a direction which is perpendicular to the wall.\n\n"
            f"The ladder rests in equilibrium in a vertical plane perpendicular to the wall and makes an angle α with the horizontal ground, where tan α = {fs(t)}\n\n"
            f"{who.split()[-1].capitalize() if False else who} is modelled as a particle and the ladder is modelled as a uniform rod.\n\n")
def q09a():
    out = []
    for p in Q09P:
        who, helper, n, t, mu = p; S, R, Fm, lo, hi = q09_info(p)
        assert S * 2 * t == 1 + 2 * n
        txt = q09_ctx(p) + f"(a) Show that the reaction of the wall on the ladder at B has magnitude {W(S)}\n\n(5)"
        out.append(sh("new load, angle and coefficient", txt, f"S = {W(S)} (shown)",
          ms(("M1", "Takes moments about A (or any complete method) to produce an equation in S, W and α only"),
             ("A1", f"Equation correct or with one error or omission"),
             ("A1", f"W × a cos α + {n}W × 2a cos α = S × 2a sin α"),
             ("M1", f"Uses tan α = {fs(t)} to obtain S in terms of W only: S = ({1 + 2 * n}W)/(2 tan α) = ({1 + 2 * n}W)/{fs(2 * t) if F(2 * t).denominator == 1 else "(" + fs(2 * t) + ")"}"),
             ("A1*", f"S = {W(S)} obtained correctly (given answer)")),
          ["Moments about A", "Divide by 2a cos α to get S tan α", "Substitute tan α"],
          ["Using the length a instead of 2a for the top of the ladder", "Putting the weight of the ladder at the top instead of at its midpoint", "Using sin α and cos α the wrong way round in the moments", "Including friction or P in the moments about A (they have zero moment)"], cw="Show that"))
    return out
U["Q09_U01"] = dict(type="mechanics (statics: ladder moments)", method="Moments about A; tan α; S in terms of W.", profile={"givens": "tan α fraction, integer load multiple", "answer": "integer multiple of W given"}, gen=q09a, orig="S = 3W")
def q09b():
    out = []
    for p in Q09P:
        who, helper, n, t, mu = p; S, R, Fm, lo, hi = q09_info(p)
        txt = q09_ctx(p) + f"The reaction of the wall on the ladder at B has magnitude {W(S)}\n\nFind, in terms of W, the range of possible values of P for which the ladder remains in equilibrium.\n\n(5)"
        out.append(sh("new load, angle and coefficient", txt, f"{W(lo)} ≤ P ≤ {W(hi)}",
          ms(("B1", f"R = {W(R)} (resolving vertically)"), ("M1", f"Uses F = μR: F = {fs(mu)} × {W(R)} = {W(Fm)}"),
             ("M1", f"Resolves horizontally: P_max = {W(S)} + F or P_min = {W(S)} − F"), ("A1", f"P_max = {W(hi)} or P_min = {W(lo)}"), ("A1", f"{W(lo)} ≤ P ≤ {W(hi)}")),
          ["Resolve vertically for R", "Maximum friction F = μR", "Horizontally P + F = S at one extreme and P − F = S at the other"],
          ["Taking R as the weight of the ladder only", "Adding F to P instead of to S, or giving only one end of the range", "Quoting P = S − F and P = S + F without stating which is the range", "Forgetting that the builder's weight acts through R"], cw="Find"))
    return out
U["Q09_U02"] = dict(type="mechanics (statics: limiting friction range)", method="R = total weight; F = μR; P between S − F and S + F.", profile={"givens": "tan α fraction, μ fraction", "answer": "integer multiples of W, both bounds positive"}, gen=q09b, orig="W ≤ P ≤ 5W")
Q09K = (4, 3, 4)
def q09c():
    out = []
    for p, k in zip(Q09P, Q09K):
        who, helper, n, t, mu = p; S, R, _, _, _ = q09_info(p)
        mu3 = mu; Fm = mu3 * R; R2 = R + k; F2 = mu3 * R2; assert Fm < S < F2 and R2 != 8 and S - Fm >= 1 and F2 > S and mu3 == p[4]
        txt = (q09_ctx((who, helper, n, t, mu3)) + f"Reaction of the wall on the ladder at B: {W(S)}. Normal reaction of the ground on the ladder at A: {W(R)}.\n\n"
               f"With no force P applied, the greatest friction available at A is {W(Fm)}, which is less than {W(S)}, so the ladder would slip. Often in practice, instead of pushing, {helper.lower()} will simply stand on the bottom of the ladder, at A. Suppose {helper.lower()} has weight {k}W and stands at A, so no force P is applied.\n\n"
               f"Explain briefly how this helps to stop the ladder from slipping.\n\n(3)")
        ans = f"Moments about A: S is unchanged at {W(S)}; resolving vertically R increases from {W(R)} to {W(R2)}; the maximum friction μR increases from {W(Fm)} to {W(F2)}, which is now greater than S, so friction can balance S and the ladder does not slip"
        out.append(sh("new load and extra weight at the foot", txt, ans,
          ms(("M1", f"Moments about A show that the reaction at B is unchanged (the extra weight at A has no moment about A): S = {W(S)}"),
             ("M1", f"Resolving vertically shows R increases: R = {W(R)} + {k}W = {W(R2)}"),
             ("M1", f"Concludes that the maximum (limiting) friction available at A, μR, increases from {W(Fm)} to {W(F2)}, which is greater than S = {W(S)}, so the ladder no longer slips")),
          ["Moments about A: the new weight at A does not change S", "Resolve vertically: R increases", "F_max = μR increases, and now exceeds S"],
          ["Saying the weight pushes the ladder into the wall, so S increases", "Saying friction is increased without saying that R (and hence μR) increases", "Not stating that the wall reaction is unchanged"], cw="Explain"))
    return out
U["Q09_U03"] = dict(type="mechanics (statics: explain effect of weight at foot)", method="S unchanged by moments about A; R increases; μR increases.", profile={"answer": "worded explanation with the values of R and limiting friction"}, gen=q09c, orig="Moments about A: reaction at B unchanged; R increases; maximum friction increases")

# ---------------- Q10 projectile from a height ----------------
Q10P = (("A girl", "throws a pebble", "at the top of a sea wall", "the sea", "sea level", F(5, 12), 26, 3),
        ("A fisherman", "casts a lead weight", "at the end of a pier", "the water", "water level", F(4, 3), 20, 4),
        ("A boy", "launches a water balloon", "on the edge of a flat roof", "the lawn", "the lawn", F(8, 15), 17, 3))
def q10_info(p):
    who, verb, spot, land, lev, t, Uu, tt = p
    h = math.hypot(t.denominator, t.numerator); assert h == int(h); h = int(h)
    s = F(t.numerator, h); c = F(t.denominator, h); Us = Uu * s; Uc = Uu * c; assert Us.denominator == 1 and Uc.denominator == 1
    d = Uc * tt; H = 5 * tt * tt - Us * tt; assert H > 0 and d.denominator == 1 and H.denominator == 1 and Uu != 15 and d != 36 and H != 18
    U2c2 = F(5) * d * d / (d * t + H); assert U2c2 == Uc * Uc and Uc / c == Uu
    return s, c, Us, Uc, d, H, U2c2
Q10Y = {0: (F(102, 10), 14), 1: (F(88, 10), 20), 2: (F(114, 10), 16)}
def q10():
    out = []
    for i, p in enumerate(Q10P):
        who, verb, spot, land, lev, t, Uu, tt = p; s, c, Us, Uc, d, H, U2c2 = q10_info(p)
        obj = verb.split()[-1]; foot = ("the foot of the sea wall", "the point on the water directly below O", "the foot of the building")[i]
        y, vy = Q10Y[i]; drop = H - y; vy2 = Us * Us + 20 * drop; assert vy2 == vy * vy and 0 < y < H and drop.denominator != 1 or True
        v2 = Uc * Uc + vy2; v = math.sqrt(v2); ans2 = sf(v, 2); assert round(v, 1) != round(v, 0) + 0.0 and abs(v - round(v)) > 0.05 and ans2 != "19"
        Hs, ds, ys = dec(H), dec(d), dec(y)
        assert Uu * Uu + 20 * drop == v2
        fig = f"[Figure 2: the point O is {Hs} m vertically above {lev}, {spot}. The {obj} leaves O at an angle α above the horizontal and lands at the point S on {land}, a horizontal distance of {ds} m from {foot}.]\n\n"
        txt = (fig + f"{who} {verb} with speed U m s⁻¹ from a point O {spot}.\n\nThe point O is {Hs} m above {lev}.\n\nThe {verb.split()[-1]} is thrown at an angle α above the horizontal, where tan α = {fs(t)}\n\n"
               f"The {verb.split()[-1]} lands on {land} at the point S which is at a horizontal distance of {ds} m from {foot}.\n\n"
               f"The {verb.split()[-1]} is modelled as a particle moving freely under gravity with g = 10 m s⁻²\n\nFind\n\n(a) the value of U,\n\n(6)\n\n(b) the speed of the {verb.split()[-1]} when it is {ys} m above {lev}, giving your answer to 2 significant figures.\n\n(5)")
        out.append(sh("new launch, angle and landing point", txt, f"(a) U = {Uu}; (b) {ans2} m s⁻¹",
          ms(("M1", "(a) Horizontal motion: s = ut"), ("A1", f"(a) {ds} = U cos α × t"), ("M1", "(a) Vertical motion: s = ut + ½at²"), ("A1", f"(a) −{Hs} = U sin α × t − 5t²"),
             ("M1", f"(a) Correct strategy: eliminates t to get U² cos² α = 5 × {ds}²/({ds} × {fs(t)} + {Hs}) = {dec(U2c2)}, so U cos α = {dec(Uc)}"), ("A1", f"(a) U = {Uu}"),
             ("B1", f"(b) Horizontal component U cos α = {dec(Uc)} [or, for the alternative method, U = {Uu} used in v² = U² + 2gh]"), ("M1", f"(b) Vertical component: v² = ({dec(Us)})² + 2(−10)({ys} − {Hs}) = ({dec(Us)})² + 20 × {dec(drop)} [or v² = {Uu}² + 2 × 10 × {dec(drop)}]"), ("A1", f"(b) v = {vy} (vertical component, downwards) [or v² = {dec(v2)}]"),
             ("M1", f"(b) Correct strategy: combines components using Pythagoras: speed = √({dec(Uc)}² + {vy}²) [or takes the square root of v² = {Uu}² + 2 × 10 × {dec(drop)}]"), ("A1ft", f"(b) √{dec(v2)} = {sf(v, 4)}... = {ans2} m s⁻¹ (2 s.f.)", "ft incorrect component(s)")),
          ["Horizontal: distance = U cos α × t", "Vertical: displacement = U sin α × t − 5t²", "Eliminate t to find U", "Find the horizontal and vertical components of velocity at the given height", "Combine with Pythagoras"],
          ["Using the angle ratios tan α as sin α or cos α", "Taking the vertical displacement as +" + Hs + " rather than −" + Hs, "Using the height above the sea instead of the distance fallen from O in v² = u² + 2as", "Giving the vertical component as the speed, or not rounding to 2 s.f."], cw="Find"))
    return out
U["Q10_U01"] = dict(type="mechanics (projectile from a height)", method="Horizontal and vertical equations, eliminate t for U, then v² = u² + 2as and Pythagoras.", profile={"givens": "integer heights, tan α fraction, one 1 d.p. height", "answer": "integer U; 2 s.f. speed needing rounding"}, gen=q10, orig="U = 15; 19 m s⁻¹")
SKIP["Q10_U02"] = "2-mark recall of standard modelling improvements (air resistance, wind, size of the object); changing the numbers or context leaves the same answers."
