# -*- coding: utf-8 -*-
"""
Q12-P2.1-FULL-PROOF-CLOSURE research prototype: exact TORSO lateral-surface reduction.

Key result (task work package E):
  For a FIXED query point p=(px,py,pz), the Lagrange stationarity system on a torso
  lateral segment reduces to ONE univariate polynomial.
  * Polynomial segments 1/3/4 (smoothstep, cubic R): univariate in t in [0,1].
  * Fractional-power segments 2/5 (R = a + c * S(t)^(q/p)): substitute uniformizer
    u = S(t)^(1/p) in [0,1], so R is a polynomial in u and y is linear in t with
    constraint S(t) = u^p.  Eliminating t by resultant gives a univariate polynomial
    in u whose degree is bounded by 242 (segment 2) / 466 (segment 5), instead of the
    naive general resultant bounds 2066 / 7978 (which eliminate y from symbolic x,y,z).
    The substitution u>=0 also removes the spurious +/- w branches of even-power
    elimination: w = u^q >= 0 is unique.

Research prototype only; never imports/modifies Jarvis production modules.
"""
from fractions import Fraction
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import exact_math as em

D = Fraction(31, 50)
D2 = D * D
ZERO = Fraction(0)
ONE = Fraction(1)


# ---------------------------------------------------------------- univariate helpers
def p_add(a, b):
    return em.poly_add(a, b)


def p_sub(a, b):
    return em.poly_sub(a, b)


def p_mul(a, b):
    return em.poly_mul(a, b)


def p_scale(a, s):
    return em.poly_scale(a, s)


def p_pow(a, k):
    return em.poly_pow(a, k)


def p_const(c):
    return [Fraction(c)]


def p_var():
    return [Fraction(0), Fraction(1)]


def p_eval(p, x):
    return em.poly_eval(p, x)


# ---------------------------------------------------------------- bivariate (t,u) helpers
# representation: list over t-degree of univariate u-polynomials (ascending u)
def b_trim(A):
    A = [em.trim(c) for c in A]
    while len(A) > 1 and em.is_zero(A[-1]):
        A.pop()
    return A if A else [[ZERO]]


def b_zero():
    return [[ZERO]]


def b_const(c):
    return [[Fraction(c)]]


def b_u():
    # u as element: t-degree 0, u-poly [0,1]
    return [[ZERO, ONE]]


def b_t():
    return [[ZERO], [ONE]]


def b_add(A, B):
    n = max(len(A), len(B))
    out = []
    for i in range(n):
        a = A[i] if i < len(A) else [ZERO]
        b = B[i] if i < len(B) else [ZERO]
        out.append(em.poly_add(a, b))
    return b_trim(out)


def b_sub(A, B):
    n = max(len(A), len(B))
    out = []
    for i in range(n):
        a = A[i] if i < len(A) else [ZERO]
        b = B[i] if i < len(B) else [ZERO]
        out.append(em.poly_sub(a, b))
    return b_trim(out)


def b_mul(A, B):
    if len(A) == 1 and em.is_zero(A[0]):
        return b_zero()
    if len(B) == 1 and em.is_zero(B[0]):
        return b_zero()
    out = [[ZERO] for _ in range(len(A) + len(B) - 1)]
    for i, a in enumerate(A):
        if em.is_zero(a):
            continue
        for j, b in enumerate(B):
            if em.is_zero(b):
                continue
            out[i + j] = em.poly_add(out[i + j], em.poly_mul(a, b))
    return b_trim(out)


def b_scale(A, s):
    s = Fraction(s)
    return b_trim([em.poly_scale(c, s) for c in A])


def b_deg_t(A):
    A = b_trim(A)
    return -1 if (len(A) == 1 and em.is_zero(A[0])) else len(A) - 1


def b_coeff_u_poly(A):
    """Return univariate u-polynomial if A is independent of t, else None."""
    A = b_trim(A)
    if len(A) == 1:
        return A[0]
    return None


# ---------------------------------------------------------------- polynomial Bareiss resultant
def up_div_exact(a, b):
    a = em.trim(a)
    b = em.trim(b)
    if em.is_zero(b):
        raise ZeroDivisionError("poly division by zero")
    if em.deg(a) < em.deg(b):
        if em.is_zero(a):
            return [ZERO]
        raise ValueError("non-exact polynomial division (deg)")
    q = [ZERO] * (em.deg(a) - em.deg(b) + 1)
    r = a[:]
    db = em.deg(b)
    lb = b[db]
    while not em.is_zero(r) and em.deg(r) >= db:
        dr = em.deg(r)
        c = r[dr] / lb
        sh = dr - db
        q[sh] = c
        for i in range(db + 1):
            r[sh + i] -= c * b[i]
        r = em.trim(r)
    if not em.is_zero(r):
        raise ValueError("non-exact polynomial division (remainder)")
    return em.trim(q)


def up_det_bareiss(M):
    """Exact determinant of a square matrix over Q[u] (entries are u-polynomials)."""
    n = len(M)
    A = [[em.trim(M[i][j]) for j in range(n)] for i in range(n)]
    sign = 1
    prev = [ONE]
    for k in range(n - 1):
        piv = None
        for i in range(k, n):
            if not em.is_zero(A[i][k]):
                piv = i
                break
        if piv is None:
            return [ZERO]
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        p = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = em.poly_sub(em.poly_mul(A[i][j], p), em.poly_mul(A[i][k], A[k][j]))
                if k > 0:
                    num = up_div_exact(num, prev)
                A[i][j] = num
            A[i][k] = [ZERO]
        prev = p
    det = A[n - 1][n - 1]
    if sign < 0:
        det = em.poly_scale(det, -1)
    return em.trim(det)


def resultant_t(F, G):
    """Resultant in t of bivariate F, G (coeffs u-polys). Any nonzero multiple ok for root set."""
    F = b_trim(F)
    G = b_trim(G)
    m = b_deg_t(F)
    n = b_deg_t(G)
    if m < 0 or n < 0:
        return [ZERO]
    if m == 0:
        return em.poly_pow(F[0], n)
    if n == 0:
        return em.poly_pow(G[0], m)
    N = m + n
    M = [[[ZERO] for _ in range(N)] for _ in range(N)]
    # Sylvester: n rows of F (descending powers), m rows of G
    for row in range(n):
        for j in range(m + 1):
            # F[m-j] goes to column row + j
            M[row][row + j] = F[m - j]
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = G[n - j]
    return up_det_bareiss(M)


# ---------------------------------------------------------------- torso segments
# Each segment: y(t) = y0 + yt*t ; S(t)=t^2(3-2t); R(t,u) either polynomial in t or in u
# Fractional segments use S(t) = u^p, R = r0 + rc*u^q.
SEGMENTS = [
    dict(seg=1, kind="poly", y0=Fraction(17, 50), yt=Fraction(4, 25), r0=Fraction(28, 125), rc=Fraction(-7, 250)),
    dict(seg=2, kind="frac", y0=Fraction(9, 50), yt=Fraction(4, 25), r0=Fraction(17, 100), rc=Fraction(27, 500), p=10, q=9),
    dict(seg=3, kind="poly", y0=Fraction(1, 50), yt=Fraction(4, 25), r0=Fraction(7, 50), rc=Fraction(3, 100)),
    dict(seg=4, kind="poly", y0=Fraction(1, 50), yt=Fraction(-7, 50), r0=Fraction(7, 50), rc=Fraction(9, 500)),
    dict(seg=5, kind="frac", y0=Fraction(-3, 10), yt=Fraction(9, 50), r0=Fraction(17, 200), rc=Fraction(73, 1000), p=20, q=17),
]


def S_poly_t():
    return p_mul(p_pow(p_var(), 2), p_sub(p_const(3), p_scale(p_var(), 2)))  # 3t^2 - 2t^3


def dS_poly_t():
    return p_sub(p_scale(p_var(), 6), p_scale(p_pow(p_var(), 2), 6))  # 6t - 6t^2


def build_E1_poly(seg, px, py, pz):
    """Return (E1(t), A(t), N(t), R(t), y(t), R_t(t)) for polynomial segments (1/3/4)."""
    t = p_var()
    S = S_poly_t()
    y = p_add(p_const(seg["y0"]), p_scale(t, seg["yt"]))
    R = p_add(p_const(seg["r0"]), p_scale(S, seg["rc"]))
    Rt = em.poly_deriv(R)
    # R_y = Rt / yt ; kappa = (py-y)/(R*R_y) = (py-y)*yt/(R*Rt) = N/A
    A = p_mul(R, Rt)
    N = p_scale(p_sub(p_const(py), y), seg["yt"])
    return E1_from_AN(px, pz, A, N, R), A, N, R, y, Rt


def E1_from_AN(px, pz, A, N, R):
    """E1 = px^2 A^2 (D2 A - N)^2 + pz^2 D2 A^2 (A-N)^2 - R^2 (A-N)^2 (D2A-N)^2."""
    D2A = p_scale(A, D2)
    T1 = p_scale(p_mul(p_pow(A, 2), p_pow(p_sub(D2A, N), 2)), px * px)
    T2 = p_scale(p_mul(p_pow(A, 2), p_pow(p_sub(A, N), 2)), pz * pz * D2)
    T3 = p_mul(p_pow(R, 2), p_mul(p_pow(p_sub(A, N), 2), p_pow(p_sub(D2A, N), 2)))
    return p_sub(p_add(T1, T2), T3)


def build_E1_frac(seg, px, py, pz):
    """Return (E1(t,u), C(t,u)=S(t)-u^p, A(t,u), N(t,u), R(u), y(t)) for fractional segments."""
    t = b_t()
    u = b_u()
    S = b_mul(b_mul(t, t), b_sub(b_const(3), b_scale(t, 2)))
    y = b_add(b_const(seg["y0"]), b_scale(t, seg["yt"]))
    p = seg["p"]
    q = seg["q"]
    R = b_add(b_const(seg["r0"]), b_scale(b_pow_u(u, q), seg["rc"]))
    dS = b_sub(b_scale(t, 6), b_scale(b_mul(t, t), 6))
    A = b_mul(R, dS)
    # N = (py-y) * yt * p/(q*rc) * u^(p-q)
    coeff = seg["yt"] * Fraction(p, q) / seg["rc"]
    N = b_mul(b_scale(b_sub(b_const(py), y), coeff), b_pow_u(u, p - q))
    D2A = b_scale(A, D2)
    T1 = b_scale(b_mul(b_mul(A, A), b_mul(b_sub(D2A, N), b_sub(D2A, N))), px * px)
    T2 = b_scale(b_mul(b_mul(A, A), b_mul(b_sub(A, N), b_sub(A, N))), pz * pz * D2)
    T3 = b_mul(b_mul(R, R), b_mul(b_mul(b_sub(A, N), b_sub(A, N)), b_mul(b_sub(D2A, N), b_sub(D2A, N))))
    E1 = b_sub(b_add(T1, T2), T3)
    C = b_sub(S, b_pow_u(u, p))
    return E1, C, A, N, R, y


def b_pow_u(u, k):
    out = b_const(1)
    for _ in range(k):
        out = b_mul(out, u)
    return out


def E1_degrees(seg, px, py, pz):
    """Exact degree data (deg_t, deg_u) of E1 and resultant bound for a fixed query point."""
    if seg["kind"] == "poly":
        E1, A, N, R, y, Rt = build_E1_poly(seg, px, py, pz)
        return {"seg": seg["seg"], "kind": "poly", "deg_t_E1": em.deg(E1), "deg_u_E1": 0,
                "resultant_degree_bound": None, "resultant_degree_actual": None}
    E1, C, A, N, R, y = build_E1_frac(seg, px, py, pz)
    dt = b_deg_t(E1)
    du = max((em.deg(c) for c in E1), default=0)
    dc_t = b_deg_t(C)
    dc_u = max((em.deg(c) for c in C), default=0)
    res = resultant_t(E1, C)
    return {"seg": seg["seg"], "kind": "frac", "deg_t_E1": dt, "deg_u_E1": du,
            "deg_t_C": dc_t, "deg_u_C": dc_u,
            "resultant_degree_bound": du * dc_t + dt * dc_u,
            "resultant_degree_actual": em.deg(res)}


def _isolate_in_open_unit(P, max_refine=60):
    """Isolate all distinct real roots of univariate P in open interval (0,1).
    Returns list of (lo, hi) rational brackets (lo<root<hi) plus point roots."""
    P = em.trim(P)
    if em.deg(P) < 1:
        return [], []
    sf = em.squarefree_part(P)
    ch = em.sturm_chain(sf)
    total = em.sturm_roots_in_open(ch, ZERO, ONE)
    # roots exactly at 0 or 1 are boundary points, not interior
    point_roots = []
    if em.poly_eval(sf, ZERO) == 0:
        point_roots.append(ZERO)
    if em.poly_eval(sf, ONE) == 0:
        point_roots.append(ONE)
    # count roots in open (0,1): sturm_roots_in_open assumes endpoints not roots; if endpoints are roots,
    # work with sf / (t) / (t-1)
    sf2 = sf
    if em.poly_eval(sf2, ZERO) == 0:
        sf2 = em.poly_div_exact(sf2, [ZERO, ONE])
    if em.poly_eval(sf2, ONE) == 0:
        sf2 = em.poly_div_exact(sf2, [Fraction(-1), ONE])
    if em.deg(sf2) < 1:
        return [], point_roots
    sf2 = em.squarefree_part(sf2)
    ch2 = em.sturm_chain(sf2)
    n_open = em.sturm_roots_in_open(ch2, ZERO, ONE)
    intervals = []
    stack = [(ZERO, ONE)]
    while stack:
        a, b = stack.pop()
        if em.poly_eval(sf2, a) == 0 or em.poly_eval(sf2, b) == 0:
            raise AssertionError("endpoint is root of squarefree polynomial")
        cnt = em.sturm_roots_in_open(ch2, a, b)
        if cnt == 0:
            continue
        if cnt == 1:
            # refine to small width
            for _ in range(max_refine):
                if b - a <= Fraction(1, 1 << 40):
                    break
                m = (a + b) / 2
                if em.poly_eval(sf2, m) == 0:
                    intervals.append((m, m))
                    cnt = 0
                    break
                cl = em.sturm_roots_in_open(ch2, a, m)
                if cl == 1:
                    b = m
                else:
                    a = m
            if cnt != 0:
                intervals.append((a, b))
        else:
            m = (a + b) / 2
            if em.poly_eval(sf2, m) == 0:
                intervals.append((m, m))
                # still need other roots: perturb around m? count excluding point root
                # fallback: refine with tiny offsets
                eps = (b - a) / 1024
                # recursively isolate on [a, m-eps] and [m+eps, b] if any roots
                for (aa, bb) in ((a, m), (m, b)):
                    # skip intervals that only contain the point root at endpoint; handled by recursion
                    pass
                # Conservative: raise to avoid silent miss
                raise AssertionError("rational midpoint root during isolation not supported in this prototype path")
            stack.append((a, m))
            stack.append((m, b))
    assert len(intervals) == n_open, (len(intervals), n_open)
    return intervals, point_roots


def _S_t(t):
    return t * t * (3 - 2 * t)


def _bracket_t_for_u_interval(seg, u_lo, u_hi):
    """Given u interval inside (0,1) containing a unique solution u* of S(t*)=u*^p,
    return rational t bracket [tl, th] with S(tl) <= u_lo^p <= u_hi^p <= S(th)."""
    p = seg["p"]
    slo = u_lo ** p
    shi = u_hi ** p
    if slo < 0:
        slo = Fraction(0)
    if shi > 1:
        shi = Fraction(1)
    # S is strictly increasing on [0,1]
    tl = Fraction(0)
    th = Fraction(1)
    for _ in range(80):
        if th - tl <= Fraction(1, 1 << 40):
            break
        m = (tl + th) / 2
        sm = _S_t(m)
        if sm < slo:
            tl = m
        elif sm > shi:
            th = m
        else:
            # split around m
            if m - tl > Fraction(1, 1 << 50):
                th = m
            else:
                tl = m
    # Ensure bounds by expanding outward slightly using monotonicity
    tl0, th0 = Fraction(0), Fraction(1)
    # simple verified bracket: binary search for S(t) <= slo (max tl) and S(t) >= shi (min th)
    def max_t_le(val):
        lo, hi = Fraction(0), Fraction(1)
        for _ in range(90):
            m = (lo + hi) / 2
            if _S_t(m) <= val:
                lo = m
            else:
                hi = m
        return lo
    def min_t_ge(val):
        lo, hi = Fraction(0), Fraction(1)
        for _ in range(90):
            m = (lo + hi) / 2
            if _S_t(m) >= val:
                hi = m
            else:
                lo = m
        return hi
    return max_t_le(slo), min_t_ge(shi)


# ---------------------------------------------------------------- interval arithmetic (rational)
class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = Fraction(lo)
        self.hi = Fraction(lo if hi is None else hi)
        if self.lo > self.hi:
            raise AssertionError("bad interval")

    def __add__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    def __sub__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(self.lo - o.hi, self.hi - o.lo)

    def __mul__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        vals = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(vals), max(vals))

    def __truediv__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("interval contains zero")
        inv = Iv(Fraction(1) / o.hi, Fraction(1) / o.lo)
        return self * inv

    def sq(self):
        a, b = self.lo * self.lo, self.hi * self.hi
        if self.lo <= 0 <= self.hi:
            return Iv(0, max(a, b))
        return Iv(min(a, b), max(a, b))

    def __repr__(self):
        return f"Iv({float(self.lo):.6g},{float(self.hi):.6g})"


def poly_iv(p, x):
    acc = Iv(0)
    for c in reversed(p):
        acc = acc * x + Iv(c)
    return acc


def _frac_pow_iv(x, n):
    # x interval within [0,1], n positive int
    return Iv(x.lo ** n, x.hi ** n)


def eval_candidate_distance_sq_frac(seg, px, py, pz, t_iv, u_iv):
    """Certified interval enclosure of squared distance at a stationarity candidate box."""
    R = Iv(seg["r0"]) + Iv(seg["rc"]) * _frac_pow_iv(u_iv, seg["q"])
    y = Iv(seg["y0"]) + Iv(seg["yt"]) * t_iv
    Sprime = Iv(6) * t_iv * (Iv(1) - t_iv)
    A = R * Sprime
    coeff = seg["yt"] * Fraction(seg["p"], seg["q"]) / seg["rc"]
    N = (Iv(py) - y) * coeff * _frac_pow_iv(u_iv, seg["p"] - seg["q"])
    if A.lo <= 0 <= A.hi:
        return None
    kappa = N / A
    d1 = Iv(1) - kappa
    d2v = Iv(D2) - kappa
    if d1.lo <= 0 <= d1.hi or d2v.lo <= 0 <= d2v.hi:
        return None
    x = Iv(px) / d1
    z = Iv(pz) * Iv(D2) / d2v
    dx = x - Iv(px)
    dy = y - Iv(py)
    dz = z - Iv(pz)
    return dx.sq() + dy.sq() + dz.sq()



# ---------------------------------------------------------------- fast exact root isolation
# Primitive integer polynomials + Rolle/derivative isolation (no rational Sturm chain).
from math import gcd as _gcd

def _lcm(a, b):
    return a // _gcd(a, b) * b


def to_primitive_int(poly):
    poly = em.trim(poly)
    if em.is_zero(poly):
        return [0]
    den = 1
    for c in poly:
        den = _lcm(den, c.denominator)
    ints = [int(c * den) for c in poly]
    g = 0
    for v in ints:
        g = _gcd(g, abs(v))
    if g == 0:
        return [0]
    ints = [v // g for v in ints]
    while len(ints) > 1 and ints[-1] == 0:
        ints.pop()
    if ints[-1] < 0:
        ints = [-v for v in ints]
    return ints


def ip_trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def ip_deriv(a):
    if len(a) <= 1:
        return [0]
    return ip_trim([i * a[i] for i in range(1, len(a))])


def ip_sign_at_frac(a, num, den):
    """Sign of integer polynomial a at num/den (den>0) using integer arithmetic only."""
    a = ip_trim(a)
    d = len(a) - 1
    if d < 0:
        return 0
    # v = sum c_i num^i den^(d-i)
    v = a[d]
    qpow = 1
    for i in range(d - 1, -1, -1):
        qpow *= den
        v = v * num + a[i] * qpow
    return (v > 0) - (v < 0)


def ip_gcd_mod(a, b, mod):
    a = [x % mod for x in a]
    b = [x % mod for x in b]
    def t(x):
        x = [v % mod for v in x]
        while len(x) > 1 and x[-1] == 0:
            x.pop()
        return x
    a, b = t(a), t(b)
    while not (len(b) == 1 and b[0] == 0):
        # a mod b
        inv = pow(b[-1], mod - 2, mod)
        while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
            sh = len(a) - len(b)
            c = a[-1] * inv % mod
            for i in range(len(b)):
                a[sh + i] = (a[sh + i] - c * b[i]) % mod
            a = t(a)
        a, b = b, a
    return a


def ip_squarefree_check(a, primes=(1000000007, 1000000009)):
    for pr in primes:
        if len(a) < 2:
            continue
        d = ip_deriv(a)
        g = ip_gcd_mod(a, d, pr)
        if len(g) == 1:
            return True
    return False


def _ip_div_exact(a, b):
    a = list(a)
    b = list(b)
    while len(b) > 1 and b[-1] == 0:
        b.pop()
    if len(b) == 1 and b[0] == 0:
        return None
    if len(a) < len(b):
        return [0] if all(v == 0 for v in a) else None
    q = [0] * (len(a) - len(b) + 1)
    while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
        if a[-1] % b[-1] != 0:
            return None
        c = a[-1] // b[-1]
        sh = len(a) - len(b)
        q[sh] = c
        for i in range(len(b)):
            a[sh + i] -= c * b[i]
        while len(a) > 1 and a[-1] == 0:
            a.pop()
    if len(a) == 1 and a[0] == 0:
        return ip_trim(q)
    return None


def _eval_E1_iv(E1, t_iv, u_iv):
    """Interval enclosure of bivariate E1(t,u) over t_iv x u_iv."""
    acc = Iv(Fraction(0))
    for cu in reversed(E1):
        # interval of cu(u)
        cu_iv = Iv(Fraction(0))
        for c in reversed(cu):
            cu_iv = cu_iv * u_iv + Iv(c)
        acc = acc * t_iv + cu_iv
    return acc


def torso_lateral_candidates_interval(seg, p, delta, ymin=None, ymax=None, top_cut=False, budget=4000):
    """Certified 1D interval B&B for fractional-power segments using uniformizer u in [0,1].
    No resultant construction; rigorous pruning via interval E1 and distance bounds.
    Returns status OK (near proven true/false) or UNRESOLVED_NEAR_TIE / UNRESOLVED_BUDGET.
    """
    px, py, pz = [Fraction(x) for x in p]
    delta2 = Fraction(delta) ** 2
    out = {"seg": seg["seg"], "kind": seg["kind"], "status": "OK", "near": False, "cmp": 1,
           "candidate_count": 0, "roots": [], "proof": "interval_bnb_uniformizer", "cut_unresolved": 0}
    if px == 0 or pz == 0:
        out["status"] = "UNRESOLVED_SYMMETRY_BRANCH"
        return out
    E1, C, A, N, R, y = build_E1_frac(seg, px, py, pz)
    def t_bracket(ul, uh):
        return _bracket_t_for_u_interval(seg, ul, uh)
    def check_box(ul, uh):
        tl, th = t_bracket(ul, uh)
        t_iv, u_iv = Iv(tl, th), Iv(ul, uh)
        e_iv = _eval_E1_iv(E1, t_iv, u_iv)
        if e_iv.lo > 0 or e_iv.hi < 0:
            return "prune_no_root", None
        box = _box_frac(seg, px, py, pz, t_iv, u_iv)
        if box is None:
            return "refine", None
        x_iv, y_iv, z_iv = box
        d2 = (x_iv - Iv(px)).sq() + (y_iv - Iv(py)).sq() + (z_iv - Iv(pz)).sq()
        if d2.lo > delta2:
            return "prune_far", None
        # validity check only matters if near could be true (d2.hi <= delta2 or straddle)
        v = _valid_box(x_iv, y_iv, ymin, ymax, top_cut)
        if v is False:
            return "prune_invalid", None
        return "keep", d2
    # witness search: sample surface points on segment (rational y, rational tau)
    def surface_witness():
        y0, yt = seg["y0"], seg["yt"]
        r0, rc, q = seg["r0"], seg["rc"], seg["q"]
        # grid of t in (0,1), tau in rational param domains
        for it in range(1, 24):
            t = Fraction(it, 24)
            yv = y0 + yt * t
            if ymin is not None and yv < ymin:
                continue
            if ymax is not None and yv > ymax:
                continue
            Sv = _S_t(t)
            if Sv <= 0:
                continue
            # R = r0 + rc * Sv^(q/10 or q/20)
            # infer p from seg
            pp = seg["p"]
            lo, hi = _rat_pow_frac_iv_local(Sv, q, pp)
            R_iv = Iv(r0) + Iv(rc) * Iv(lo, hi)
            if top_cut:
                # need y <= T(x); conservative: skip witness if cannot confirm after sampling
                pass
            for (rect, w) in [("A", Fraction(k, 8)) for k in range(-8, 9)] + \
                             [("B", Fraction(k, 8)) for k in range(0, 9)] + \
                             [("C", Fraction(k, 8)) for k in range(-8, 1)]:
                den = 1 + w * w
                if rect == "A":
                    cc = (1 - w * w) / den; sn = 2 * w / den
                else:
                    cc = (w * w - 1) / den; sn = 2 * w / den
                qx = R_iv * Iv(cc); qz = R_iv * Iv(Fraction(31, 50) * sn)
                x_iv = qx
                if top_cut:
                    if _valid_box(x_iv, Iv(yv), ymin, ymax, top_cut) is False:
                        continue
                d2 = (x_iv - Iv(px)).sq() + (Iv(yv) - Iv(py)).sq() + (qz - Iv(pz)).sq()
                if d2.hi <= delta2:
                    return ("near", (d2.hi < delta2))
        return None
    # B&B in u
    stack = [(Fraction(0), Fraction(1), 0)]
    processed = 0
    unresolved = 0
    roots_boxes = 0
    while stack:
        ul, uh, depth = stack.pop()
        processed += 1
        if processed > budget:
            out["status"] = "UNRESOLVED_BUDGET"
            out["detail"] = {"processed": processed, "stack": len(stack)}
            return out
        res, d2 = check_box(ul, uh)
        if res in ("prune_no_root", "prune_far", "prune_invalid"):
            continue
        if res == "refine":
            if uh - ul <= Fraction(1, 1 << 30):
                unresolved += 1
                continue
            um = (ul + uh) / 2
            stack.append((ul, um, depth + 1)); stack.append((um, uh, depth + 1))
            continue
        # keep: could contain a root with distance <= delta; refine unless tiny
        if uh - ul <= Fraction(1, 1 << 24):
            # try witness to decide near true; else unresolved
            w = surface_witness()
            if w is not None:
                out["status"] = "OK"; out["near"] = True; out["cmp"] = -1 if w[1] else 0
                out["proof"] = "interval_bnb_uniformizer_with_surface_witness"
                out["detail"] = {"processed": processed, "witness": w[1]}
                return out
            unresolved += 1
            continue
        um = (ul + uh) / 2
        stack.append((ul, um, depth + 1)); stack.append((um, uh, depth + 1))
    if unresolved:
        w = surface_witness()
        if w is not None:
            out["status"] = "OK"; out["near"] = True; out["cmp"] = -1 if w[1] else 0
            out["proof"] = "interval_bnb_uniformizer_with_surface_witness"
            out["detail"] = {"processed": processed, "unresolved_boxes": unresolved, "witness": w[1]}
            return out
        out["status"] = "UNRESOLVED_NEAR_TIE"
        out["detail"] = {"processed": processed, "unresolved_boxes": unresolved}
        return out
    out["status"] = "OK"; out["near"] = False; out["cmp"] = 1
    out["detail"] = {"processed": processed}
    return out


def _rat_pow_frac_iv_local(s, num, den, iters=50):
    if s <= 0:
        return Fraction(0), Fraction(0)
    if s >= 1:
        return Fraction(1), Fraction(1)
    target = s ** num
    lo, hi = Fraction(0), Fraction(1)
    for _ in range(iters):
        m = (lo + hi) / 2
        if m ** den <= target:
            lo = m
        else:
            hi = m
    return lo, hi


def _sign_int(v):
    return (v > 0) - (v < 0)


def isolate_unit_int(a, max_depth=90):
    """Isolate all real roots of integer polynomial a in open interval (0,1).
    Assumes a is squarefree. Returns (intervals, point_roots) with rational dyadic brackets.
    intervals: list of (lo_frac, hi_frac) each with exactly one simple root, sign change.
    """
    a = ip_trim(a)
    if len(a) <= 1:
        return [], []
    d = len(a) - 1
    if d == 1:
        r = Fraction(-a[0], a[1])
        if 0 < r < 1:
            return [], [r]
        return [], []
    # derivative roots in (0,1)
    crit_iv, crit_pts = isolate_unit_int(ip_deriv(a), max_depth=max_depth)
    # Build ordered barrier list: critical points (exact) and brackets
    # First refine each critical bracket until a has same nonzero sign at both ends
    barriers = []
    for r in crit_pts:
        barriers.append(("pt", r, r))
    for (l, u) in crit_iv:
        # refine bracket around critical root until sign(a(l)) == sign(a(u)) != 0
        for _ in range(80):
            sl = ip_sign_at_frac(a, l.numerator, l.denominator)
            su = ip_sign_at_frac(a, u.numerator, u.denominator)
            if sl != 0 and su != 0 and sl == su:
                break
            m = (l + u) / 2
            # keep side containing the unique critical root: determine via derivative sign change
            da = ip_deriv(a)
            # derivative at m
            sm = ip_sign_at_frac(da, m.numerator, m.denominator)
            # derivative has unique root in (l,u) with sign change; pick half with sign change
            sl_d = ip_sign_at_frac(da, l.numerator, l.denominator)
            su_d = ip_sign_at_frac(da, u.numerator, u.denominator)
            if sl_d != 0 and sm != 0 and sl_d * sm < 0:
                u = m
            else:
                l = m
        sl = ip_sign_at_frac(a, l.numerator, l.denominator)
        su = ip_sign_at_frac(a, u.numerator, u.denominator)
        if sl == 0:
            barriers.append(("pt", l, l))
        elif su == 0:
            barriers.append(("pt", u, u))
        else:
            assert sl == su, "critical bracket not resolved"
            # no root inside bracket (monotone pieces with same endpoint sign)
    barriers.sort(key=lambda z: (z[1], z[2]))
    # Build segments between barriers: left of each barrier, right of each barrier
    segs = []
    left = Fraction(0)
    for kind, bl, bu in barriers:
        if bl > left:
            segs.append((left, bl))
        # skip bracket (bl,bu) — contains no root of a
        left = max(left, bu)
    if left < Fraction(1):
        segs.append((left, Fraction(1)))
    intervals = []
    point_roots = []
    # roots at 0/1 are boundary; not interior
    for (l, u) in segs:
        sl = ip_sign_at_frac(a, l.numerator, l.denominator)
        su = ip_sign_at_frac(a, u.numerator, u.denominator)
        if sl == 0 and 0 < l < 1:
            point_roots.append(l)
        if su == 0 and 0 < u < 1:
            point_roots.append(u)
        if sl == 0 or su == 0:
            # zero at endpoint of segment: could still have another root inside? on monotone interval no
            continue
        if sl == su:
            continue
        # exactly one root in (l,u) (monotone)
        for _ in range(max_depth):
            if u - l <= Fraction(1, 1 << 45):
                break
            m = (l + u) / 2
            sm = ip_sign_at_frac(a, m.numerator, m.denominator)
            if sm == 0:
                point_roots.append(m)
                l = u = m
                break
            if sl * sm < 0:
                u = m
            else:
                l = m
                sl = sm
        if l < u:
            intervals.append((l, u))
    return intervals, sorted(set(point_roots))

def _T_iv(x_iv):
    """Certified interval for torsoTop(x)=0.5-0.075*smoothstep(0.035,0.26,|x|)."""
    if x_iv.lo <= 0 <= x_iv.hi:
        ax = Iv(Fraction(0), max(-x_iv.lo, x_iv.hi))
    else:
        ax = Iv(min(abs(x_iv.lo), abs(x_iv.hi)), max(abs(x_iv.lo), abs(x_iv.hi)))
    e0, e1 = Fraction(7, 200), Fraction(13, 50)
    if ax.hi <= e0:
        return Iv(Fraction(1, 2))
    if ax.lo >= e1:
        return Iv(Fraction(17, 40))
    t = (ax - Iv(e0)) / Iv(e1 - e0)
    t = Iv(max(Fraction(0), t.lo), min(Fraction(1), t.hi))
    S = t * t * (Iv(3) - Iv(2) * t)
    return Iv(Fraction(1, 2)) - Iv(Fraction(3, 40)) * S


def _valid_box(x_iv, y_iv, ymin, ymax, top_cut):
    if ymax is not None and y_iv.lo > ymax:
        return False
    if ymin is not None and y_iv.hi < ymin:
        return False
    ok_bounds = (ymax is None or y_iv.hi <= ymax) and (ymin is None or y_iv.lo >= ymin)
    if not top_cut:
        return True if ok_bounds else None
    d = y_iv - _T_iv(x_iv)
    if d.lo > 0:
        return False
    if ok_bounds and d.hi <= 0:
        return True
    return None


def _box_poly(seg, px, py, pz, A, N, y, t_iv):
    try:
        A_iv = poly_iv(A, t_iv)
        N_iv = poly_iv(N, t_iv)
        if A_iv.lo <= 0 <= A_iv.hi:
            return None
        kappa = N_iv / A_iv
        d1 = Iv(1) - kappa
        d2v = Iv(D2) - kappa
        if d1.lo <= 0 <= d1.hi or d2v.lo <= 0 <= d2v.hi:
            return None
        x = Iv(px) / d1
        z = Iv(pz) * Iv(D2) / d2v
        yv = poly_iv(y, t_iv)
        return x, yv, z
    except ZeroDivisionError:
        return None


def _box_frac(seg, px, py, pz, t_iv, u_iv):
    try:
        R = Iv(seg["r0"]) + Iv(seg["rc"]) * _frac_pow_iv(u_iv, seg["q"])
        y = Iv(seg["y0"]) + Iv(seg["yt"]) * t_iv
        Sprime = Iv(6) * t_iv * (Iv(1) - t_iv)
        A = R * Sprime
        coeff = seg["yt"] * Fraction(seg["p"], seg["q"]) / seg["rc"]
        N = (Iv(py) - y) * coeff * _frac_pow_iv(u_iv, seg["p"] - seg["q"])
        if A.lo <= 0 <= A.hi:
            return None
        kappa = N / A
        d1 = Iv(1) - kappa
        d2v = Iv(D2) - kappa
        if d1.lo <= 0 <= d1.hi or d2v.lo <= 0 <= d2v.hi:
            return None
        x = Iv(px) / d1
        z = Iv(pz) * Iv(D2) / d2v
        return x, y, z
    except ZeroDivisionError:
        return None


# ---------------------------------------------------------------- primitive integer PRS / Sturm / gcd
# All operations below use integer arithmetic with content removal after every pseudo-division,
# so coefficient bit-length grows polynomially (no rational Euclidean blow-up).
def _ip_primitive(a):
    a = ip_trim(list(a))
    if len(a) == 1 and a[0] == 0:
        return [0]
    g = 0
    for v in a:
        g = _gcd(g, abs(v))
    if g > 1:
        a = [v // g for v in a]
    return a


def _ip_prem(a, b):
    """Pseudo-remainder r = lc(b)^steps * (a mod_Q b); returns (r, steps)."""
    a = ip_trim(list(a))
    b = ip_trim(list(b))
    if len(b) == 1 and b[0] == 0:
        raise ZeroDivisionError("poly division by zero")
    db = len(b) - 1
    lcb = b[-1]
    r = list(a)
    steps = 0
    while len(r) - 1 >= db and not (len(r) == 1 and r[0] == 0):
        dr = len(r) - 1
        shift = dr - db
        c = r[-1]
        r = [v * lcb for v in r]
        for i in range(len(b)):
            r[shift + i] -= c * b[i]
        r = ip_trim(r)
        steps += 1
    return r, steps


def _ip_sturm_next(a, b):
    """Sturm successor f_{i+1} = -rem_Q(a,b), represented as a sign-preserving integer poly."""
    r, steps = _ip_prem(a, b)
    if len(r) == 1 and r[0] == 0:
        return [0]
    r = _ip_primitive(r)
    lcb = ip_trim(list(b))[-1]
    # r = lcb^steps * rem_Q(a,b); next = -rem_Q => sign factor -sign(lcb)^steps
    if (lcb > 0) or (steps % 2 == 0):
        r = [-v for v in r]
    return ip_trim(r)


def _ip_sturm_chain(p):
    p = _ip_primitive(p)
    chain = [p]
    d = ip_deriv(p)
    if len(d) == 1 and d[0] == 0:
        return chain
    chain.append(_ip_primitive(d))
    while True:
        nxt = _ip_sturm_next(chain[-2], chain[-1])
        if len(nxt) == 1 and nxt[0] == 0:
            break
        chain.append(nxt)
    return chain


def _ip_variations(chain, x):
    signs = []
    num, den = x.numerator, x.denominator
    for poly in chain:
        s = ip_sign_at_frac(poly, num, den)
        if s != 0:
            signs.append(s)
    return sum(1 for i in range(len(signs) - 1) if signs[i] * signs[i + 1] < 0)


def _ip_gcd(a, b):
    a = _ip_primitive(a)
    b = _ip_primitive(b)
    while not (len(b) == 1 and b[0] == 0):
        r, _ = _ip_prem(a, b)
        r = _ip_primitive(r)
        a, b = b, r
    a = _ip_primitive(a)
    if a[-1] < 0:
        a = [-v for v in a]
    return a


def _sign_at_root_int(p_int, s_int, l, u):
    """Exact sign of integer polynomial s_int at the unique real root r of square-free
    integer polynomial p_int in (l,u) (l,u not roots of p_int)."""
    p_int = _ip_primitive(p_int)
    s_int = _ip_primitive(s_int)
    if len(s_int) == 1 and s_int[0] == 0:
        return 0
    g = _ip_gcd(p_int, s_int)
    if len(g) - 1 >= 1:
        chg = _ip_sturm_chain(g)
        if _ip_variations(chg, l) - _ip_variations(chg, u) >= 1:
            return 0
    # s_int(r) != 0: refine until s_int has no root in the interval bracketing r
    chs = _ip_sturm_chain(s_int)
    ll, uu = l, u
    for _ in range(400):
        ll2, uu2 = ll, uu
        pll = ip_sign_at_frac(p_int, ll.numerator, ll.denominator)
        if ip_sign_at_frac(s_int, ll.numerator, ll.denominator) == 0:
            for k in range(1, 64):
                cand = ll + (uu - ll) / (1 << k)
                if (ip_sign_at_frac(p_int, cand.numerator, cand.denominator) == pll and
                        ip_sign_at_frac(s_int, cand.numerator, cand.denominator) != 0):
                    ll2 = cand
                    break
        puu = ip_sign_at_frac(p_int, uu.numerator, uu.denominator)
        if ip_sign_at_frac(s_int, uu.numerator, uu.denominator) == 0:
            for k in range(1, 64):
                cand = uu - (uu - ll) / (1 << k)
                if (ip_sign_at_frac(p_int, cand.numerator, cand.denominator) == puu and
                        ip_sign_at_frac(s_int, cand.numerator, cand.denominator) != 0):
                    uu2 = cand
                    break
        cnt = _ip_variations(chs, ll2) - _ip_variations(chs, uu2)
        if cnt == 0:
            m = (ll2 + uu2) / 2
            return ip_sign_at_frac(s_int, m.numerator, m.denominator)
        m = (ll2 + uu2) / 2
        pm = ip_sign_at_frac(p_int, m.numerator, m.denominator)
        if pm == 0:
            return ip_sign_at_frac(s_int, m.numerator, m.denominator)
        if pll * pm < 0:
            uu = m
        else:
            ll = m
    raise AssertionError("sign_at_root_int failed to resolve")


def _d2_iv_poly(A, N, y, px, py, pz, t_iv):
    """Certified rational interval enclosure of squared distance at a poly-segment candidate."""
    A_iv = poly_iv(A, t_iv)
    N_iv = poly_iv(N, t_iv)
    y_iv = poly_iv(y, t_iv)
    AN = A_iv - N_iv
    D2AN = Iv(D2) * A_iv - N_iv
    if AN.lo <= 0 <= AN.hi or D2AN.lo <= 0 <= D2AN.hi:
        return None
    AN2 = AN.sq()
    D2AN2 = D2AN.sq()
    den = AN2 * D2AN2
    num = (Iv(px * px) * (N_iv.sq() * D2AN2)
           + (y_iv - Iv(py)).sq() * (AN2 * D2AN2)
           + Iv(pz * pz) * (N_iv.sq() * AN2))
    return num / den


def _d2_exact_poly(A, N, y, px, py, pz, t):
    Av = em.poly_eval(A, t)
    Nv = em.poly_eval(N, t)
    yv = em.poly_eval(y, t)
    AN = Av - Nv
    D2AN = D2 * Av - Nv
    if AN == 0 or D2AN == 0:
        return None
    den = (AN * AN) * (D2AN * D2AN)
    num = (px * px * Nv * Nv * D2AN * D2AN
           + (yv - py) * (yv - py) * AN * AN * D2AN * D2AN
           + pz * pz * Nv * Nv * AN * AN)
    return num / den


def _sign_poly_candidate(E1_sf, H, A, N, y, px, py, pz, l, u, delta2):
    """Exact sign of d^2 - delta^2 at the unique root of E1_sf in (l,u).
    Fast path: certified interval refinement (resolves non-ties in <= 50 bisections).
    Exact fallback: primitive-integer gcd + Sturm root counting (handles exact ties)."""
    ll, uu = l, u
    for _ in range(50):
        d2_iv = _d2_iv_poly(A, N, y, px, py, pz, Iv(ll, uu))
        if d2_iv is not None:
            s = _sign_iv_vs(d2_iv, delta2)
            if s is not None:
                return s, ll, uu
        m = (ll + uu) / 2
        sm = em.poly_eval(E1_sf, m)
        if sm == 0:
            d2v = _d2_exact_poly(A, N, y, px, py, pz, m)
            if d2v is None:
                return None, m, m
            s = 0 if d2v == delta2 else (1 if d2v > delta2 else -1)
            return s, m, m
        sl = em.poly_eval(E1_sf, ll)
        if sl * sm < 0:
            uu = m
        else:
            ll = m
    p_int = to_primitive_int(E1_sf)
    h_int = to_primitive_int(H)
    s = _sign_at_root_int(p_int, h_int, ll, uu)
    return s, ll, uu


def torso_lateral_candidates(seg, p, delta, ymin=None, ymax=None, top_cut=False):
    """Enumerate lateral-surface stationarity candidates for one torso segment at fixed p.

    Returns dict with status in {"OK","UNRESOLVED_NEAR_TIE","UNRESOLVED_CUT",
    "UNRESOLVED_SYMMETRY_BRANCH"}, and near/cmp if decided. Exact for polynomial segments
    (certified interval refinement with primitive-integer gcd/Sturm exact fallback).
    For fractional segments: root isolation exact (uniformizer resultant); distance-vs-delta
    sign certified by rational interval refinement with fail-closed UNRESOLVED_NEAR_TIE.
    """
    px, py, pz = [Fraction(x) for x in p]
    delta2 = Fraction(delta) ** 2
    out = {"seg": seg["seg"], "kind": seg["kind"], "status": "OK", "near": False, "cmp": 1,
           "candidate_count": 0, "roots": [], "proof": None, "cut_unresolved": 0}
    if px == 0 and pz == 0:
        # Axis branch (exact lower bound): for a point on the torso axis the distance to the
        # lateral surface at height y equals D * R(y) >= (31/50) * min(r0, r0+rc). When this
        # lower bound exceeds delta, no lateral point (and no seam point, which lies on the
        # lateral surface) can be within delta; flat caps / curved top are decided by caller.
        rmin = min(seg["r0"], seg["r0"] + seg["rc"])
        if D * rmin > delta:
            out["candidate_count"] = 0
            out["proof"] = "axis_lateral_lower_bound_gt_delta"
            return out
        out["status"] = "UNRESOLVED_SYMMETRY_BRANCH"
        return out
    if px == 0 or pz == 0:
        # Symmetry-plane branch (one coordinate zero): 1-D reduction d^2(y) = (y-py)^2 + rho(y)^2
        # is derived in the TORSO report; prototype currently fail-closed.
        out["status"] = "UNRESOLVED_SYMMETRY_BRANCH"
        return out
    if seg["kind"] == "poly":
        E1, A, N, R, y, Rt = build_E1_poly(seg, px, py, pz)
        E1 = em.trim(E1)
        if em.deg(E1) < 1:
            out["candidate_count"] = 0
            out["proof"] = "no_stationary_candidate"
            return out
        E1_sf = em.squarefree_part(E1)
        intervals, point_roots = _isolate_in_open_unit(E1)
        # build H(t) = D^2 - delta^2 numerator (denominator positive squares)
        D2A = p_scale(A, D2)
        AN = p_sub(A, N)
        D2AN = p_sub(D2A, N)
        H = p_add(
            p_scale(p_mul(p_pow(N, 2), p_pow(D2AN, 2)), px * px),
            p_scale(p_mul(p_pow(p_sub(p_const(py), y), 2), p_mul(p_pow(AN, 2), p_pow(D2AN, 2))), 1),
        )
        H = p_add(H, p_scale(p_mul(p_pow(N, 2), p_pow(AN, 2)), pz * pz))
        H = p_sub(H, p_scale(p_mul(p_pow(AN, 2), p_pow(D2AN, 2)), delta2))
        H = em.trim(H)
        cmps = []
        for (l, u) in intervals:
            if l == u:
                # rational root: check denominators nonzero
                kv = em.poly_eval(N, l) / em.poly_eval(A, l) if em.poly_eval(A, l) != 0 else None
                if kv is None:
                    continue
                if kv == 1 or kv == D2:
                    continue
                hv = em.poly_eval(H, l)
                s = 0 if hv == 0 else (1 if hv > 0 else -1)
                if s <= 0 and (ymin is not None or ymax is not None or top_cut):
                    bx = _box_poly(seg, px, py, pz, A, N, y, Iv(l, l))
                    vv = _valid_box(bx[0], bx[1], ymin, ymax, top_cut) if bx is not None else None
                    if vv is False:
                        continue
                    if vv is None:
                        out["cut_unresolved"] += 1
                cmps.append(s)
                out["roots"].append({"type": "point", "t": str(l), "cmp": s})
            else:
                # ensure denominators do not vanish on interval; sign of d^2 - delta^2 at the
                # unique root of E1_sf in (l,u): certified interval refinement fast path,
                # primitive-integer gcd/Sturm exact fallback for ties.
                for den in (AN, D2AN):
                    if em.sturm_roots_in_open(em.sturm_chain(em.squarefree_part(den)), l, u) != 0:
                        raise AssertionError("denominator zero inside candidate interval")
                s, rl, ru = _sign_poly_candidate(E1_sf, H, A, N, y, px, py, pz, l, u, delta2)
                if s is None:
                    out["unresolved_tie"] = out.get("unresolved_tie", 0) + 1
                    continue
                l, u = rl, ru
                valid = True
                if s <= 0 and (ymin is not None or ymax is not None or top_cut):
                    ll, uu = l, u
                    valid = None
                    for _ref in range(60):
                        box = _box_poly(seg, px, py, pz, A, N, y, Iv(ll, uu))
                        if box is not None:
                            valid = _valid_box(box[0], box[1], ymin, ymax, top_cut)
                            if valid is not None:
                                break
                        mm = (ll + uu) / 2
                        sm = em.poly_eval(E1_sf, mm)
                        if sm == 0:
                            bx = _box_poly(seg, px, py, pz, A, N, y, Iv(mm, mm))
                            valid = _valid_box(bx[0], bx[1], ymin, ymax, top_cut) if bx is not None else None
                            break
                        if em.poly_eval(E1_sf, ll) * sm < 0:
                            uu = mm
                        else:
                            ll = mm
                    if valid is None:
                        out["cut_unresolved"] += 1
                        valid = True
                if valid:
                    cmps.append(s)
                    out["roots"].append({"type": "interval", "lo": str(l), "hi": str(u), "cmp": s})
        out["candidate_count"] = len(cmps)
        out["near"] = any(s <= 0 for s in cmps)
        out["cmp"] = min(cmps) if cmps else 1
        out["proof"] = "certified_interval_plus_primitive_int_sturm_exact"
        if out.get("unresolved_tie", 0) > 0:
            out["status"] = "UNRESOLVED_NEAR_TIE"
        elif out["cut_unresolved"] > 0:
            out["status"] = "UNRESOLVED_CUT"
        return out
    # fractional segment
    E1, C, A, N, R, y = build_E1_frac(seg, px, py, pz)
    res = resultant_t(E1, C)
    res = em.trim(res)
    out["resultant_degree"] = em.deg(res)
    if em.deg(res) < 1:
        out["proof"] = "degenerate_resultant"
        return out
    res_int = to_primitive_int(res)
    # strip u^k factor at 0 (boundary root, not in open (0,1))
    k_u = 0
    while len(res_int) > 1 and res_int[0] == 0:
        res_int = res_int[1:]
        k_u += 1
    out["stripped_u_factor"] = k_u
    # strip R(u)^k factor (R(u) > 0 on [0,1] for every torso segment, so no positive root lost)
    # R_int = r0_int + rc_int * u^q with positive integers
    R_int = [0] * (seg["q"] + 1)
    R_int[0] = seg["r0"].numerator * seg["rc"].denominator
    R_int[seg["q"]] = seg["rc"].numerator * seg["r0"].denominator
    gR = _gcd(R_int[0], R_int[seg["q"]])
    R_int = [v // gR for v in R_int]
    k_R = 0
    while True:
        q_div = _ip_div_exact(res_int, R_int)
        if q_div is None:
            break
        res_int = q_div
        k_R += 1
    out["stripped_R_factor"] = k_R
    out["true_stationary_degree"] = len(res_int) - 1
    out["squarefree_mod_prime"] = ip_squarefree_check(res_int)
    if not out["squarefree_mod_prime"]:
        out["status"] = "UNRESOLVED_NON_SQUAREFREE_RESULTANT"
        return out
    intervals, point_roots = isolate_unit_int(res_int)
    cmps = []
    unresolved = 0
    for (l, u) in intervals:
        if l == u:
            # rational u root; t is algebraic root of S(t)=u^p -> solve exactly via Sturm
            # distance sign: interval evaluate at small box around u and t
            u_iv = Iv(l, l)
            tl, th = _bracket_t_for_u_interval(seg, l, l)
            t_iv = Iv(tl, th)
            d2_iv = eval_candidate_distance_sq_frac(seg, px, py, pz, t_iv, u_iv)
            if d2_iv is None:
                continue
            s = _sign_iv_vs(d2_iv, delta2)
            if s is None:
                unresolved += 1
                continue
            cmps.append(s)
            out["roots"].append({"type": "point_u", "u": str(l), "cmp": s})
            continue
        # refine box (u interval, t bracket) until distance interval excludes delta^2 or budget exhausted
        ul, uh = l, u
        tl, th = _bracket_t_for_u_interval(seg, ul, uh)
        decided = None
        for it in range(80):
            d2_iv = eval_candidate_distance_sq_frac(seg, px, py, pz, Iv(tl, th), Iv(ul, uh))
            if d2_iv is None:
                decided = "skip"
                break
            s = _sign_iv_vs(d2_iv, delta2)
            if s is not None:
                decided = s
                break
            # refine both intervals by bisection keeping root isolation: split u interval, check resultant sign?
            # Since res has exactly one root in (ul,uh) and S monotone, split u at midpoint, keep half
            # that still brackets the root using Sturm count on res.
            um = (ul + uh) / 2
            # unique root in (ul,uh): choose half whose endpoint signs differ for res_int
            sl = ip_sign_at_frac(res_int, ul.numerator, ul.denominator)
            sm = ip_sign_at_frac(res_int, um.numerator, um.denominator)
            if sm == 0:
                ul = uh = um
                break
            if sl * sm < 0:
                uh = um
            else:
                ul = um
            tl, th = _bracket_t_for_u_interval(seg, ul, uh)
        if decided == "skip":
            continue
        if decided is None:
            # maybe ul==uh point root after midpoint hit
            if ul == uh:
                d2_iv = eval_candidate_distance_sq_frac(seg, px, py, pz, Iv(*_bracket_t_for_u_interval(seg, ul, uh)), Iv(ul, uh))
                if d2_iv is not None:
                    decided = _sign_iv_vs(d2_iv, delta2)
            if decided is None:
                unresolved += 1
                continue
        valid = True
        if decided <= 0 and (ymin is not None or ymax is not None or top_cut):
            valid = None
            ul2, uh2 = ul, uh
            tl2, th2 = tl, th
            for _ref in range(60):
                bx = _box_frac(seg, px, py, pz, Iv(tl2, th2), Iv(ul2, uh2))
                if bx is not None:
                    valid = _valid_box(bx[0], bx[1], ymin, ymax, top_cut)
                    if valid is not None:
                        break
                um2 = (ul2 + uh2) / 2
                sl2 = ip_sign_at_frac(res_int, ul2.numerator, ul2.denominator)
                sm2 = ip_sign_at_frac(res_int, um2.numerator, um2.denominator)
                if sm2 == 0:
                    ul2 = uh2 = um2
                elif sl2 * sm2 < 0:
                    uh2 = um2
                else:
                    ul2 = um2
                tl2, th2 = _bracket_t_for_u_interval(seg, ul2, uh2)
                if ul2 == uh2:
                    bx = _box_frac(seg, px, py, pz, Iv(tl2, th2), Iv(ul2, uh2))
                    valid = _valid_box(bx[0], bx[1], ymin, ymax, top_cut) if bx is not None else None
                    break
            if valid is None:
                out["cut_unresolved"] += 1
                valid = True
        if valid:
            cmps.append(decided)
            out["roots"].append({"type": "interval_u", "u_lo": str(ul), "u_hi": str(uh), "cmp": decided})
    if unresolved:
        out["status"] = "UNRESOLVED_NEAR_TIE"
        out["unresolved_count"] = unresolved
        out["near"] = any(s <= 0 for s in cmps)
        out["cmp"] = min(cmps) if cmps else 1
        out["proof"] = "interval_sign_fail_closed"
        return out
    out["candidate_count"] = len(cmps)
    out["near"] = any(s <= 0 for s in cmps)
    out["cmp"] = min(cmps) if cmps else 1
    out["proof"] = "resultant_uniformizer_exact_roots_interval_sign"
    if out["cut_unresolved"] > 0:
        out["status"] = "UNRESOLVED_CUT"
    return out


def _sign_iv_vs(d2_iv, delta2):
    """Return -1/0/+1 if the interval [lo,hi] proves d^2 < = > delta^2, else None (ambiguous)."""
    if d2_iv.lo > delta2:
        return 1
    if d2_iv.hi < delta2:
        return -1
    if d2_iv.lo == delta2 and d2_iv.hi == delta2:
        return 0
    return None


if __name__ == "__main__":
    p = (Fraction(3, 10), Fraction(2, 5), Fraction(1, 10))
    for seg in SEGMENTS:
        d = E1_degrees(seg, *p)
        print(d)
