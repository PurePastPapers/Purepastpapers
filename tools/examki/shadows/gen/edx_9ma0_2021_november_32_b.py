"""ExamKI shadows for Edexcel 9MA0 Nov 2021 Paper 32 (Mechanics), part b: Q04_U01 to Q05_U03. 3 shadows per unit."""
from ek9 import *
import sympy as sp
U = {}; SKIP = {}
tt = sp.symbols('t')
def surd(n):
    s = sp.sqrt(sp.Integer(n)); return str(s).replace('sqrt(', '√').replace(')', '').replace('*', '')
def art(w): return "an" if w[0].lower() in "aeiou" else "a"

# ---------------- Q04: projectile from the top of a cliff (g = 10) ----------------
# (object, place, V, ux, uy, T, h, limitation answer, accepted others)
Q04P = (
    ("golf ball", "cliff", 30, 24, 18, 5, 35, "The spin of the golf ball (or its dimples) would affect its motion"),
    ("small stone", "tower", 50, 48, 14, 5, 55, "The size and shape of the stone mean it is not a particle, which would affect its motion"),
    ("tennis ball", "cliff", 55, 33, 44, 10, 60, "Wind would affect the motion of the ball"),
)
Q04_OTHER = "spin; wind; size or shape of the object (not a particle); g is not exactly 10 or not constant"
def q04_vals(V, ux, uy, T, h):
    assert ux*ux + uy*uy == V*V and F(uy, ux) not in (F(5, 12),) and V != 65 and uy > 0 and ux > 0
    # -h = uy t - 5 t^2  ->  5t^2 - uy t - h = 0
    roots = sp.solve(5*tt**2 - uy*tt - h, tt); pos = [r for r in roots if r > 0]; neg = [r for r in roots if r < 0]
    assert pos == [T] and len(neg) == 1 and T != 7
    vy = uy - 10*T; vy2 = -(uy*uy + 2*10*h) ** F(1, 2) if False else None
    assert uy*uy + 20*h == vy*vy and vy < 0
    sp2 = ux*ux + vy*vy; s = math.isqrt(sp2); assert s*s == sp2 and s != 75
    return F(neg[0].p, neg[0].q), vy, s
def q04_stem(obj, place, V, ux, uy, h):
    tn = F(uy, ux); n = obj
    return (f"[Figure 3: a vertical {place} with the point N on horizontal ground at its foot and the point O at the top, {h} m directly above N. The {n} leaves O with speed {V} m s⁻¹ at an angle α above the horizontal, follows a curved path and lands on the ground at the point A, further from N than the foot of the {place}.]\n\n"
            f"{art(n).capitalize()} {n} is projected with speed {V} m s⁻¹ from a point O at the top of a vertical {place}.\n\nPoint O is {h} m vertically above the point N.\n\nPoint N is on horizontal ground.\n\n"
            f"The {n} is projected at an angle α above the horizontal, where tan α = {fs(tn)}\n\nThe {n} hits the ground at the point A, as shown in Figure 3.\n\nThe {n} is modelled as a particle moving freely under gravity.\n\n"
            f"The acceleration due to gravity is modelled as having magnitude 10 m s⁻²\n\n")
def q04a():
    out = []
    for obj, place, V, ux, uy, T, h, lim in Q04P:
        other, vy, s = q04_vals(V, ux, uy, T, h)
        assert F(-h, 1) == uy*T - 5*T*T and vy*vy == uy*uy + 2*10*h
        txt = q04_stem(obj, place, V, ux, uy, h) + f"Using the model,\n\n(a) find the time taken for the {obj} to travel from O to A,\n\n(4)\n\n(b) find the speed of the {obj} at the instant just before it hits the ground at A.\n\n(5)"
        out.append(sh("new object, speed, angle and height", txt, f"(a) t = {T} s; (b) {s} m s⁻¹",
          ms(("M1", "(a) Complete method to give an equation in t only, eg use s = ut + ½at² vertically", "Correct number of terms, condone sign errors and sin/cos confusion"),
             ("A1", f"−{h} = {V} sin α × t − ½ × 10 × t² with at most one error"), ("A1", f"Correct equation in t only: −{h} = {uy}t − 5t²"),
             ("A1", f"t = {T} (s)", f"Reject the negative root t = {fs(other)}; accept a decimal if g = 9.8 is used (penalise once)"),
             ("B1", f"(b) Horizontal component of velocity at A = {V} cos α = {ux}", "Seen, including on a diagram"),
             ("M1", "Complete method to find the vertical component at A", f"eg {V} sin α − 10 × {T} or v² = {uy}² + 2 × 10 × {h}"),
             ("A1ft", f"Vertical component = {vy} (= −{-vy}); accept the negative of this; follow their t"),
             ("M1", f"Substitute for the trig, then use Pythagoras: √({ux}² + ({vy})²)"), ("A1", f"{s} (m s⁻¹)", "Accept the equivalent for g = 9.8 only if used throughout (penalise once)")),
          [f"sin α = {fs(F(uy, V))}, cos α = {fs(F(ux, V))}, so the initial velocity components are {ux} (horizontal) and {uy} (vertical)", f"−{h} = {uy}t − 5t², so 5t² − {uy}t − {h} = 0", f"(t − {T})(5t + {-5*other.numerator if False else int(-other*5)}) = 0 gives t = {T} (reject t = {fs(other)})".replace("(5t + ", "(5t + "),
           f"Vertical velocity at A = {uy} − 10 × {T} = {vy}", f"Speed = √({ux}² + ({vy})²) = √{sp2_(ux, vy)} = {s}"],
          ["Using g = 9.8 instead of 10 (the question says 10)", f"Taking the height as +{h} instead of −{h}, giving no positive solution or the wrong time", f"Leaving the answer to (b) as the vertical component {-vy} only", "Adding the components instead of using Pythagoras", "Not rejecting the negative root"], cw="Find"))
    return out
def sp2_(ux, vy): return ux*ux + vy*vy
def q04c():
    out = []
    for obj, place, V, ux, uy, T, h, lim in Q04P:
        q04_vals(V, ux, uy, T, h)
        txt = q04_stem(obj, place, V, ux, uy, h) + f"One limitation of the model is that it ignores air resistance.\n\n(c) State one other limitation of the model that could affect the reliability of your answers.\n\n(1)"
        out.append(sh("new object", txt, lim, ms(("B1", f"eg {lim.lower()}; or any of: {Q04_OTHER}", "B0 if there are incorrect extras, or for mass/weight, or for the ground not being horizontal")),
          ["Think about what a particle model and constant g leave out, other than air resistance"], ["Repeating air resistance in different words", "Mentioning the mass of the object", "Giving a limitation that does not affect the answers"], cw="State"))
    return out
U["Q04_U01"] = dict(type="mechanics (projectile from a cliff: time and speed)", method="Vertical s = ut + ½at² with negative displacement; reject negative root; Pythagoras on the components at A.",
    profile={"givens": "integer speed and height, tan α a fraction", "answer": "integer time and integer speed (g = 10)"}, gen=q04a, orig="t = 7 s; 75 m s⁻¹")
U["Q04_U02"] = dict(type="mechanics (modelling limitation)", method="A limitation of the particle model other than air resistance.", profile={"answer": "a limitation"}, gen=q04c, orig="eg spin, wind")

# ---------------- Q05: variable velocity v = a t^(1/2) i - b t j ----------------
# (a, b, t_d, S): a multiple of 3, b even, a/b not an integer and not 3/2; speed S at t_d, t_d a perfect square
Q05P = ((9, 4, 9, 45), (15, 4, 4, 34), (21, 10, 4, 58))
def q05_check(a, b, td, S):
    assert a % 3 == 0 and b % 2 == 0 and F(a, b).denominator > 1 and F(a, b) != F(3, 2) and b != 2 and a != 3
    roots = sp.solve(b*b*tt**2 + a*a*tt - S*S, tt); pos = [r for r in roots if r > 0]; neg = [r for r in roots if r < 0]
    assert pos == [td] and len(neg) == 1 and math.isqrt(td)**2 == td
    return neg[0]
def vtxt(a, b): return f"{a}t^(1/2) i − {b}t j"
def q05a():
    out = []
    for a, b, td, S in Q05P:
        q05_check(a, b, td, S); c = F(a, 2); assert c.denominator == 2
        ans = f"({fs(c)})t^(−1/2) i − {b}j"
        out.append(sh("new coefficients", f"At time t seconds, a particle P has velocity v m s⁻¹, where\n\nv = {vtxt(a, b)}      t > 0\n\n(a) Find the acceleration of P at time t seconds, where t > 0\n\n(2)", f"a = {ans} m s⁻²",
          ms(("M1", "Differentiate v with respect to t, with both powers decreasing by 1", "M0 if the vectors disappear, but allow recovery"), ("A1", f"({fs(c)})t^(−1/2) i − {b}j", "isw; accept a column vector")),
          [f"d/dt of {a}t^(1/2) = {a} × (1/2) × t^(−1/2) = ({fs(c)})t^(−1/2)", f"d/dt of {b}t = {b}", f"a = {ans}"], ["Forgetting to subtract 1 from the power", "Integrating instead of differentiating", "Leaving out the vectors i and j"], cw="Find"))
    return out
def q05b():
    out = []
    for a, b, td, S in Q05P:
        q05_check(a, b, td, S); r = F(a, b); tb = r*r; assert tb.denominator > 1 and tb != F(9, 4)
        assert a*tb**F(1, 2) == b*tb if False else a*r == b*tb
        out.append(sh("new coefficients", f"At time t seconds, a particle P has velocity v m s⁻¹, where\n\nv = {vtxt(a, b)}      t > 0\n\n(b) Find the value of t at the instant when P is moving in the direction of i − j\n\n(3)", f"t = {fs(tb)}",
          ms(("M1", f"Use a ratio or equate the magnitudes of the components to get an equation in t only: {a}t^(1/2) = {b}t", "Allow a sign error"), ("dM1", "Solve for t", f"t^(1/2) = {fs(r)}"), ("A1", f"t = {fs(tb)}", "oe")),
          ["Moving in the direction of i − j means the i and j components have equal magnitude (i positive, j negative)", f"{a}t^(1/2) = {b}t", f"t^(1/2) = {fs(r)}", f"t = {fs(tb)}"], ["Setting the components equal without the sign, so −j is lost", "Dividing by t^(1/2) incorrectly", "Giving t^(1/2) instead of t"], cw="Find"))
    return out
def q05c():
    out = []
    for a, b, td, S in Q05P:
        neg = q05_check(a, b, td, S); k = F(2*a, 3); q = F(b, 2); assert is_int(k) and is_int(q) and q != 1
        sq = math.isqrt(td); x = k*(sq**3 - 1); y = -q*td*td; assert is_int(x) and is_int(y) and x != 0
        d2 = int(x*x + y*y); rs = sp.sqrt(sp.Integer(d2)); assert not rs.is_rational and rs.is_Mul and surd(d2) != f"√{d2}" and d2 != 452
        assert a*a*td + b*b*td*td == S*S
        out.append(sh("new coefficients", f"At time t seconds, a particle P has velocity v m s⁻¹, where\n\nv = {vtxt(a, b)}      t > 0\n\nAt time t seconds, where t > 0, the position vector of P, relative to a fixed origin O, is r metres.\n\nWhen t = 1, r = −{fs(q)}j\n\n(c) Find an expression for r in terms of t.\n\n(3)\n\n(d) Find the exact distance of P from O at the instant when P is moving with speed {S} m s⁻¹\n\n(6)",
          f"(c) r = ({fs(k)}t^(3/2) − {fs(k)}) i − {fs(q)}t² j; (d) {surd(d2)} m",
          ms(("M1", "(c) Integrate v with respect to t, with both powers increasing by 1", "M0 if the vectors disappear, but allow recovery"), ("A1", f"r = {fs(k)}t^(3/2) i − {fs(q)}t² j (+ C)"), ("A1", f"t = 1, r = −{fs(q)}j gives C = −{fs(k)}i, so r = ({fs(k)}t^(3/2) − {fs(k)}) i − {fs(q)}t² j"),
             ("M1", f"(d) Use Pythagoras on v and {S}: ({a}t^(1/2))² + ({b}t)² = {S}²"), ("A1", f"{a*a}t + {b*b}t² = {S*S}", "Correct three-term quadratic in t, oe"), ("A1", f"t = {td}", f"Reject t = {fs(F(neg.p, neg.q))}, as t > 0"),
             ("M1", f"Substitute their numerical t into their r: r = {fs(x)}i − {fs(-y)}j"), ("M1", f"Use Pythagoras to find the magnitude of their r: √(({fs(x)})² + ({fs(y)})²)"), ("A1", f"{surd(d2)} (m)", "cso; accept equivalent exact form such as √" + str(d2))),
          [f"∫ {a}t^(1/2) dt = {fs(k)}t^(3/2), ∫ {-b}t dt = −{fs(q)}t²", f"r = {fs(k)}t^(3/2) i − {fs(q)}t² j + C; at t = 1: {fs(k)}i − {fs(q)}j + C = −{fs(q)}j, so C = −{fs(k)}i", f"Speed² = {a*a}t + {b*b}t² = {S*S}, so t = {td}",
           f"r = {fs(x)}i − {fs(-y)}j; |r| = √({x*x} + {y*y}) = √{d2} = {surd(d2)}"], ["Leaving out the constant of integration, or putting it in the j direction", "Using speed = |v| without squaring, or forgetting the t in (b t)²", "Giving a decimal when an exact distance is asked for", "Not rejecting the negative root of the quadratic"], cw="Find"))
    return out
U["Q05_U01"] = dict(type="mechanics (variable velocity: acceleration)", method="Differentiate a vector velocity with fractional power.", profile={"answer": "vector with half-integer coefficient and power −1/2"}, gen=q05a, orig="(3/2)t^(−1/2) i − 2j")
U["Q05_U02"] = dict(type="mechanics (variable velocity: direction)", method="Equate component magnitudes, solve for t.", profile={"answer": "fraction, square of a ratio"}, gen=q05b, orig="t = 9/4")
U["Q05_U03"] = dict(type="mechanics (variable velocity: integrate, distance at given speed)", method="Integrate with initial condition; speed equation; Pythagoras for exact distance.", profile={"answer": "expression; simplified surd"}, gen=q05c, orig="r = (2t^(3/2) − 2)i − t² j; 2√113")
