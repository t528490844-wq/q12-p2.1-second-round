# -*- coding: utf-8 -*-
"""Ordered field K = Q(cos(21/100), sin(21/100)) with exact sign oracle.

Research prototype only (not production code).

Theory (see 06-HAND-L proof):
  alpha = 21/100 is a nonzero algebraic number, so z = exp(i*alpha) is transcendental
  over Q(i) by Lindemann-Weierstrass.  Hence the evaluation map
      Q[x,y]/(x^2+y^2-1) -> R,  f |-> f(cos alpha, sin alpha)
  is injective, and K is isomorphic to the fraction field of Q[x,y]/(x^2+y^2-1).
  Every element is represented canonically as (A(y) + x*B(y)) / D(y) with A,B,D in Q[y].

Exact sign:
  * zero is decided structurally (A == 0 and B == 0);
  * a nonzero element is nonzero at (cos alpha, sin alpha) because the evaluation map
    is injective; rational Taylor bounds (alternating series, terms strictly decreasing)
    enclose cos alpha and sin alpha, and interval evaluation refines until the enclosure
    of the element excludes 0.  Termination is guaranteed for every nonzero element
    (the value is a nonzero real number and the Taylor enclosures converge to it).
"""
from fractions import Fraction as F

# ---------------------------------------------------------------- polynomial in y over Q
def _trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


def p_add(a, b):
    n = max(len(a), len(b))
    return _trim([(a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0)) for i in range(n)])


def p_sub(a, b):
    n = max(len(a), len(b))
    return _trim([(a[i] if i < len(a) else F(0)) - (b[i] if i < len(b) else F(0)) for i in range(n)])


def p_mul(a, b):
    if not a or not b:
        return ()
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] += ai * bj
    return _trim(out)


def p_scale(a, c):
    c = F(c)
    return _trim([v * c for v in a])


def p_neg(a):
    return tuple(-v for v in a)


def p_divmod(a, b):
    a = list(_trim(a))
    b = _trim(b)
    if not b:
        raise ZeroDivisionError
    db = len(b) - 1
    lb = b[-1]
    q = [F(0)] * max(0, len(a) - db)
    while len(a) - 1 >= db and a:
        shift = len(a) - 1 - db
        coeff = a[-1] / lb
        q[shift] = coeff
        for i in range(db + 1):
            a[shift + i] -= coeff * b[i]
        a = list(_trim(a))
    return _trim(q), _trim(a)


def p_gcd(a, b):
    a, b = _trim(a), _trim(b)
    while b:
        _, r = p_divmod(a, b)
        a, b = b, r
    if not a:
        return ()
    lc = a[-1]
    return tuple(v / lc for v in a)


def p_monic(a):
    a = _trim(a)
    if not a:
        return ()
    lc = a[-1]
    return tuple(v / lc for v in a)


def p_eval(a, x):
    acc = F(0)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def p_deg(a):
    return len(_trim(a)) - 1


# ---------------------------------------------------------------- rational intervals
class QIv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo if hi is None else hi)
        if self.lo > self.hi:
            raise ValueError("bad interval")

    def __add__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        return QIv(self.lo + o.lo, self.hi + o.hi)

    def __neg__(self):
        return QIv(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        return QIv(self.lo - o.hi, self.hi - o.lo)

    def __mul__(self, o):
        o = o if isinstance(o, QIv) else QIv(o)
        vals = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return QIv(min(vals), max(vals))

    def sign(self):
        if self.hi < 0:
            return -1
        if self.lo > 0:
            return 1
        if self.lo == 0 and self.hi == 0:
            return 0
        return None

    def __repr__(self):
        return "QIv(%s,%s)" % (self.lo, self.hi)


def poly_eval_iv(p, x_iv):
    acc = QIv(0)
    for c in reversed(p):
        acc = acc * x_iv + QIv(c)
    return acc


# ---------------------------------------------------------------- Taylor bounds for cos/sin(21/100)
_ANGLE = F(21, 100)
_COS_CACHE = {}
_SIN_CACHE = {}


def _alt_series_bounds(x, kind, n):
    """Bounds for cos(x) or sin(x) with n terms; alternating decreasing series.
    True value lies between last two partial sums."""
    x2 = x * x
    terms = []
    if kind == "cos":
        term = F(1)
        for k in range(n):
            if k > 0:
                term = -term * x2 / F((2 * k - 1) * (2 * k))
            terms.append(term)
    else:
        term = x
        for k in range(n):
            if k > 0:
                term = -term * x2 / F((2 * k) * (2 * k + 1))
            terms.append(term)
    # verify magnitudes strictly decreasing (holds for 0<x<1)
    mags = [abs(t) for t in terms]
    for i in range(1, len(mags)):
        if not (mags[i] <= mags[i - 1]):
            raise AssertionError("Taylor terms not decreasing")
    s_prev = sum(terms[:-1])
    s_last = sum(terms)
    return QIv(min(s_prev, s_last), max(s_prev, s_last))


def cos_iv(n):
    if n not in _COS_CACHE:
        _COS_CACHE[n] = _alt_series_bounds(_ANGLE, "cos", n)
    return _COS_CACHE[n]


def sin_iv(n):
    if n not in _SIN_CACHE:
        _SIN_CACHE[n] = _alt_series_bounds(_ANGLE, "sin", n)
    return _SIN_CACHE[n]


# ---------------------------------------------------------------- field K
class K:
    """Element (A(y) + x*B(y)) / D(y), x=cos(alpha), y=sin(alpha), x^2 = 1 - y^2."""
    __slots__ = ("A", "B", "D")

    def __init__(self, A=(), B=(), D=(F(1),)):
        A = _trim(A)
        B = _trim(B)
        D = _trim(D)
        if not D:
            raise ZeroDivisionError("K denominator zero")
        if not A and not B:
            self.A, self.B, self.D = (), (), (F(1),)
            return
        g = p_gcd(p_gcd(A, B), D)
        if len(g) > 1:
            A, _ = p_divmod(A, g)
            B, _ = p_divmod(B, g)
            D, _ = p_divmod(D, g)
        lc = D[-1]
        A = p_scale(A, 1 / lc)
        B = p_scale(B, 1 / lc)
        D = p_scale(D, 1 / lc)
        self.A, self.B, self.D = A, B, D

    # constructors
    @staticmethod
    def rat(q):
        q = F(q)
        if q == 0:
            return K()
        return K((q,), (), (F(1),))

    @staticmethod
    def cos():
        return K((), (F(1),), (F(1),))

    @staticmethod
    def sin():
        return K((F(0), F(1)), (), (F(1),))

    def is_zero(self):
        return (not self.A) and (not self.B)

    def __eq__(self, o):
        o = o if isinstance(o, K) else K.rat(o)
        return (not p_sub(p_mul(self.A, o.D), p_mul(o.A, self.D))) and \
               (not p_sub(p_mul(self.B, o.D), p_mul(o.B, self.D)))

    def __ne__(self, o):
        return not self.__eq__(o)

    def __add__(self, o):
        o = o if isinstance(o, K) else K.rat(o)
        return K(p_add(p_mul(self.A, o.D), p_mul(o.A, self.D)),
                 p_add(p_mul(self.B, o.D), p_mul(o.B, self.D)),
                 p_mul(self.D, o.D))

    __radd__ = __add__

    def __neg__(self):
        return K(p_neg(self.A), p_neg(self.B), self.D)

    def __sub__(self, o):
        o = o if isinstance(o, K) else K.rat(o)
        return self + (-o)

    def __rsub__(self, o):
        return K.rat(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, K) else K.rat(o)
        # (A+xB)(C+xD) = AC + (1-y^2)BD + x(AD+BC)
        one_minus_y2 = (F(1), F(0), F(-1))
        A = p_add(p_mul(self.A, o.A), p_mul(one_minus_y2, p_mul(self.B, o.B)))
        B = p_add(p_mul(self.A, o.B), p_mul(self.B, o.A))
        return K(A, B, p_mul(self.D, o.D))

    __rmul__ = __mul__

    def inv(self):
        if self.is_zero():
            raise ZeroDivisionError("inverse of zero in K")
        one_minus_y2 = (F(1), F(0), F(-1))
        N = p_sub(p_mul(self.A, self.A), p_mul(one_minus_y2, p_mul(self.B, self.B)))
        return K(p_mul(self.D, self.A), p_neg(p_mul(self.D, self.B)), N)

    def __truediv__(self, o):
        o = o if isinstance(o, K) else K.rat(o)
        return self * o.inv()

    def __rtruediv__(self, o):
        return K.rat(o) / self

    def __pow__(self, n):
        if n < 0:
            return (self.inv()) ** (-n)
        r = K.rat(1)
        b = self
        while n:
            if n & 1:
                r = r * b
            b = b * b
            n >>= 1
        return r

    def interval(self, n=24):
        y = sin_iv(n)
        x = cos_iv(n)
        a = poly_eval_iv(self.A, y)
        b = poly_eval_iv(self.B, y)
        d = poly_eval_iv(self.D, y)
        return a + x * b, d

    def sign(self, n_start=12, n_step=6, n_max=160):
        if self.is_zero():
            return 0
        n = n_start
        while n <= n_max:
            num, den = self.interval(n)
            sn = num.sign()
            sd = den.sign()
            if sn is not None and sd is not None and sn != 0:
                return sn * sd
            n += n_step
        raise RuntimeError("K.sign did not decide within n_max=%d (nonzero element?)" % n_max)

    def value_iv(self, n):
        """Rational interval enclosing the real value; None if undecided at precision n."""
        num, den = self.interval(n)
        sn = num.sign()
        sd = den.sign()
        if sn is None or sd is None or sd == 0:
            return None
        # interval division num/den (den excludes 0)
        inv_vals = [F(1) / den.lo, F(1) / den.hi]
        inv = QIv(min(inv_vals), max(inv_vals))
        return num * inv

    def value_iv_decided(self, n_start=16, n_step=8, n_max=400):
        n = n_start
        while n <= n_max:
            iv = self.value_iv(n)
            if iv is not None:
                return iv
            n += n_step
        raise RuntimeError("cannot enclose K value")

    def __repr__(self):
        return "K(A=%s,B=%s,D=%s)" % (self.A, self.B, self.D)


K0 = K.rat(0)
K1 = K.rat(1)


# ---------------------------------------------------------------- polynomials over K
def k_trim(p):
    p = list(p)
    while p and p[-1].is_zero():
        p.pop()
    return p


def k_const(c):
    return [c if isinstance(c, K) else K.rat(c)]


def k_add(a, b):
    n = max(len(a), len(b))
    return k_trim([(a[i] if i < len(a) else K0) + (b[i] if i < len(b) else K0) for i in range(n)])


def k_sub(a, b):
    n = max(len(a), len(b))
    return k_trim([(a[i] if i < len(a) else K0) - (b[i] if i < len(b) else K0) for i in range(n)])


def k_mul(a, b):
    if not a or not b:
        return []
    out = [K0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai.is_zero():
            continue
        for j, bj in enumerate(b):
            if not bj.is_zero():
                out[i + j] = out[i + j] + ai * bj
    return k_trim(out)


def k_scale(a, c):
    c = c if isinstance(c, K) else K.rat(c)
    return k_trim([v * c for v in a])


def k_deriv(a):
    if len(a) <= 1:
        return []
    return k_trim([a[i] * K.rat(i) for i in range(1, len(a))])


def k_eval(a, x):
    x = x if isinstance(x, K) else K.rat(x)
    acc = K0
    for c in reversed(a):
        acc = acc * x + c
    return acc


def k_divmod(a, b):
    a = k_trim(a)
    b = k_trim(b)
    if not b:
        raise ZeroDivisionError
    db = len(b) - 1
    inv_lb = b[-1].inv()
    q = [K0] * max(0, len(a) - db)
    while len(a) - 1 >= db and a:
        shift = len(a) - 1 - db
        coeff = a[-1] * inv_lb
        q[shift] = coeff
        for i in range(db + 1):
            a[shift + i] = a[shift + i] - coeff * b[i]
        a = k_trim(a)
    return k_trim(q), a


def k_monic(a):
    a = k_trim(a)
    if not a:
        return []
    inv = a[-1].inv()
    return [c * inv for c in a]


def k_gcd(a, b):
    a, b = k_trim(a), k_trim(b)
    while b:
        _, r = k_divmod(a, b)
        a, b = b, r
    return k_monic(a)


def k_deg(a):
    return len(k_trim(a)) - 1


def k_squarefree(a):
    a = k_monic(a)
    if len(a) <= 1:
        return a
    g = k_gcd(a, k_deriv(a))
    if len(g) <= 1:
        return a
    q, r = k_divmod(a, g)
    assert not r
    return k_monic(q)


def k_sturm_chain(p):
    p = k_monic(p)
    chain = [p]
    if len(p) <= 1:
        return chain
    d = k_monic(k_deriv(p))
    chain.append(d)
    while len(chain[-1]) > 1:
        _, r = k_divmod(chain[-2], chain[-1])
        if not r:
            break
        chain.append(k_monic([-c for c in r]))
    return chain


def k_sign_variations(chain, x):
    signs = []
    for poly in chain:
        v = k_eval(poly, x)
        s = v.sign()
        if s != 0:
            signs.append(s)
    var = 0
    for i in range(1, len(signs)):
        if signs[i] != signs[i - 1]:
            var += 1
    return var


def k_root_count_open(P_sf, a, b):
    """Number of distinct real roots of squarefree P_sf in (a,b); a,b rational, not roots."""
    if len(P_sf) <= 1:
        return 0
    if k_eval(P_sf, K.rat(a)).is_zero() or k_eval(P_sf, K.rat(b)).is_zero():
        raise ValueError("endpoint is a root")
    ch = k_sturm_chain(P_sf)
    return k_sign_variations(ch, K.rat(a)) - k_sign_variations(ch, K.rat(b))


def k_cauchy_bound(P):
    """Rational upper bound > max |real root| using interval bounds on coefficients."""
    lead_iv = P[-1].value_iv_decided()
    lo_abs = min(abs(lead_iv.lo), abs(lead_iv.hi))
    if lo_abs == 0:
        raise RuntimeError("lead interval contains zero")
    worst = F(0)
    for c in P[:-1]:
        if c.is_zero():
            continue
        iv = c.value_iv_decided()
        worst = max(worst, max(abs(iv.lo), abs(iv.hi)))
    # round up
    return F(1) + worst / lo_abs + F(1, 1000)


def k_isolate_real_roots(P_sf):
    """Isolate all real roots of squarefree P_sf. Returns list of (l,u) rational with
    exactly one root in (l,u), endpoints not roots."""
    P_sf = k_monic(P_sf)
    if len(P_sf) <= 1:
        return []
    B = k_cauchy_bound(P_sf)
    lo = -B - 1
    hi = B + 1
    # ensure endpoints not roots
    while k_eval(P_sf, K.rat(lo)).is_zero():
        lo -= 1
    while k_eval(P_sf, K.rat(hi)).is_zero():
        hi += 1
    total = k_root_count_open(P_sf, lo, hi)
    if total == 0:
        return []
    intervals = []
    stack = [(lo, hi, total)]
    guard = 0
    while stack:
        a, b, cnt = stack.pop()
        guard += 1
        if guard > 10000:
            raise RuntimeError("root isolation guard")
        if cnt == 0:
            continue
        if cnt == 1:
            intervals.append((a, b))
            continue
        # choose split not a root
        den = 2
        while True:
            m = (a * (den - 1) + b) / den
            if m == a or m == b:
                raise RuntimeError("cannot split interval")
            if not k_eval(P_sf, K.rat(m)).is_zero():
                break
            den += 1
            if den > 64:
                # all candidates roots? fall back to exact midpoint not possible; use tiny offset
                m = a + (b - a) / F(1024)
                if k_eval(P_sf, K.rat(m)).is_zero():
                    raise RuntimeError("cannot find non-root split")
                break
        nleft = k_root_count_open(P_sf, a, m)
        nright = cnt - nleft
        stack.append((m, b, nright))
        stack.append((a, m, nleft))
    intervals.sort()
    return intervals


def k_sign_at_root(P_sf, H, l, u, max_iter=200):
    """Exact sign of H at the unique root r of squarefree P_sf in (l,u).
    Returns -1/0/+1. l,u rational not roots of P_sf."""
    P_sf = k_monic(P_sf)
    # 1) exact zero test: gcd(P_sf,H) has a root in (l,u) iff H(r)=0
    g = k_gcd(P_sf, H)
    if len(g) > 1:
        if k_root_count_open(g, l, u) > 0:
            return 0
    # 2) H(r) != 0: refine isolating interval of r until H sign at endpoints is
    #    nonzero and equal, or hit exact rational root of P_sf.
    a, b = l, u
    for _ in range(max_iter):
        # evaluate H at a and b
        ha = k_eval(H, K.rat(a))
        hb = k_eval(H, K.rat(b))
        sa = ha.sign()
        sb = hb.sign()
        if sa is not None and sb is not None and sa == sb and sa != 0:
            return sa
        m = (a + b) / 2
        pm = k_eval(P_sf, K.rat(m))
        if pm.is_zero():
            hm = k_eval(H, K.rat(m))
            return hm.sign()
        cnt_left = k_root_count_open(P_sf, a, m)
        if cnt_left == 1:
            b = m
        else:
            a = m
    raise RuntimeError("k_sign_at_root did not decide")


def k_abs_sign(x):
    return x.sign()
