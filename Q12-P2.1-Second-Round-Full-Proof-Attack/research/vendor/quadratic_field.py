# -*- coding: utf-8 -*-
"""
Exact arithmetic in real quadratic field K = Q(w), w^2 = q (q positive rational, non-square).
Elements are a + b*w with a,b in Q. Exact sign without sqrt; exact field division via conjugate norm.
Generic univariate polynomial arithmetic over an ordered field K (K elements support +,-,*,/, exact sign()).
Used to run Sturm and Sturm-Tarski algorithms over K with rational interval endpoints (coerced to K).
"""
from fractions import Fraction


class Surd:
    __slots__ = ("a", "b", "q")

    def __init__(self, a, b=0, q=None):
        self.a = Fraction(a)
        self.b = Fraction(b)
        if q is None:
            raise ValueError("q required")
        self.q = Fraction(q)
        assert self.q > 0

    def zero_like(self):
        return Surd(0, 0, self.q)

    def _coerce(self, o):
        if isinstance(o, Surd):
            assert o.q == self.q, "field parameter mismatch"
            return o
        return Surd(Fraction(o), 0, self.q)

    def __add__(self, o):
        o = self._coerce(o)
        return Surd(self.a + o.a, self.b + o.b, self.q)

    __radd__ = __add__

    def __neg__(self):
        return Surd(-self.a, -self.b, self.q)

    def __sub__(self, o):
        return self + (-self._coerce(o))

    def __rsub__(self, o):
        return self._coerce(o) - self

    def __mul__(self, o):
        o = self._coerce(o)
        return Surd(self.a * o.a + self.b * o.b * self.q, self.a * o.b + self.b * o.a, self.q)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._coerce(o)
        assert not o.is_zero(), "division by zero in Q(w)"
        norm = o.a * o.a - o.b * o.b * o.q
        assert norm != 0, "nonzero Surd has zero norm (would imply q is rational square)"
        inv = Surd(o.a / norm, -o.b / norm, self.q)
        return self * inv

    def __rtruediv__(self, o):
        return self._coerce(o) / self

    def __pow__(self, n):
        n = int(n)
        if n < 0:
            return Surd(1, 0, self.q) / (self ** (-n))
        out = Surd(1, 0, self.q)
        base = self
        while n:
            if n & 1:
                out = out * base
            base = base * base
            n >>= 1
        return out

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def sign(self):
        """Exact sign of a + b*w for w = +sqrt(q) > 0 without computing sqrt."""
        if self.b == 0:
            return 0 if self.a == 0 else (1 if self.a > 0 else -1)
        if self.a == 0:
            return 1 if self.b > 0 else -1
        if (self.a > 0 and self.b > 0) or (self.a < 0 and self.b < 0):
            return 1 if self.a > 0 else -1
        lhs = self.b * self.b * self.q
        rhs = self.a * self.a
        if lhs > rhs:
            return 1 if self.b > 0 else -1
        if lhs < rhs:
            return 1 if self.a > 0 else -1
        return 0

    def __eq__(self, o):
        if isinstance(o, (int, Fraction)):
            o = self._coerce(o)
        elif not isinstance(o, Surd):
            return False
        if o.q != self.q:
            return False
        return self.a == o.a and self.b == o.b

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __gt__(self, o):
        return (self - o).sign() > 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __ge__(self, o):
        return (self - o).sign() >= 0

    def __repr__(self):
        return f"Surd({self.a},{self.b},q={self.q})"


# ---------- Generic polynomial helpers over ordered field K ----------

def is_z(c):
    return c.is_zero() if isinstance(c, Surd) else (c == 0)


def k_trim(p):
    p = list(p)
    while len(p) > 1 and is_z(p[-1]):
        p.pop()
    return p


def k_is_zero(p):
    p = k_trim(p)
    return len(p) == 1 and is_z(p[0])


def k_deg(p):
    return -1 if k_is_zero(p) else len(k_trim(p)) - 1


def _z(p):
    # obtain zero element from first coefficient of p
    c = p[0]
    return Surd(0, 0, c.q) if isinstance(c, Surd) else Fraction(0)


def k_add(a, b):
    z = _z(a) if a else _z(b)
    n = max(len(a), len(b))
    za = a[0] - a[0] if a else z
    return k_trim([(a[i] if i < len(a) else za) + (b[i] if i < len(b) else za) for i in range(n)])


def k_sub(a, b):
    n = max(len(a), len(b))
    za = (a[0] - a[0]) if a else (b[0] - b[0])
    return k_trim([(a[i] if i < len(a) else za) - (b[i] if i < len(b) else za) for i in range(n)])


def k_mul(a, b):
    a, b = k_trim(a), k_trim(b)
    if k_is_zero(a) or k_is_zero(b):
        return [a[0] - a[0] if a else b[0] - b[0]]
    z = a[0] - a[0]
    out = [z for _ in range(len(a) + len(b) - 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = out[i + j] + x * y
    return k_trim(out)


def k_scale(p, s):
    return k_trim([c * s for c in p])


def k_deriv(p):
    if len(p) <= 1:
        return [p[0] - p[0]]
    out = []
    for i in range(1, len(p)):
        c = p[i]
        if isinstance(c, Surd):
            out.append(Surd(c.a * i, c.b * i, c.q))
        else:
            out.append(c * i)
    return k_trim(out)


def k_divmod(a, b):
    a, b = k_trim(a), k_trim(b)
    assert not k_is_zero(b), "polynomial division by zero"
    z = a[0] - a[0]
    one = z + 1
    db = k_deg(b)
    inv_lead = one / b[-1]
    q = [z]
    while not k_is_zero(a) and k_deg(a) >= db:
        k = k_deg(a) - db
        coef = a[-1] * inv_lead
        term = [z for _ in range(k)] + [coef]
        a = k_sub(a, k_mul(b, term))
        q = k_add(q, term)
    return k_trim(q), k_trim(a)


def k_div_exact(a, b):
    q, r = k_divmod(a, b)
    assert k_is_zero(r), "non-exact polynomial division over K"
    return q


def k_gcd(a, b):
    a, b = k_trim(a), k_trim(b)
    while not k_is_zero(b):
        _, r = k_divmod(a, b)
        a, b = b, r
    if k_is_zero(a):
        return a
    z = a[0] - a[0]
    one = z + 1
    inv = one / a[-1]
    return k_trim([c * inv for c in a])


def k_squarefree(p):
    p = k_trim(p)
    if k_deg(p) <= 0:
        return p
    g = k_gcd(p, k_deriv(p))
    return k_div_exact(p, g)


def k_eval(p, x):
    z = p[0] - p[0]
    acc = z
    for c in reversed(p):
        acc = acc * x + c
    return acc


def k_sign(v):
    return v.sign() if isinstance(v, Surd) else (0 if v == 0 else (1 if v > 0 else -1))


def k_sturm_chain(p):
    z = p[0] - p[0]
    p = k_trim(p)
    s1 = k_deriv(p)
    chain = [p]
    if k_is_zero(s1):
        return chain
    chain.append(s1)
    while True:
        _, r = k_divmod(chain[-2], chain[-1])
        nr = k_trim([-c for c in r])
        if k_is_zero(nr):
            break
        chain.append(nr)
    return chain


def k_variations_at(chain, x):
    signs = []
    for s in chain:
        sg = k_sign(k_eval(s, x))
        if sg != 0:
            signs.append(sg)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def k_roots_in_open(chain, l, u):
    lq, uq = Fraction(l), Fraction(u)
    assert lq < uq
    # endpoints coerced to K via type of chain coefficients
    x_l = Surd(lq, 0, chain[0][0].q) if isinstance(chain[0][0], Surd) else lq
    x_u = Surd(uq, 0, chain[0][0].q) if isinstance(chain[0][0], Surd) else uq
    return k_variations_at(chain, x_l) - k_variations_at(chain, x_u)


def k_gen_sturm_chain(a, b):
    ch = [k_trim(a), k_trim(b)]
    while k_deg(ch[-1]) > 0:
        _, r = k_divmod(ch[-2], ch[-1])
        nr = k_trim([-c for c in r])
        if k_is_zero(nr):
            break
        ch.append(nr)
    return ch


def k_sign_at_isolated_root(P, S, l, u):
    """
    P square-free over K, isolating open rational interval (l,u) with P(l)!=0, P(u)!=0 and Sturm root count 1.
    Returns exact sign of S(r) for the unique root r of P in (l,u).
    """
    lq, uq = Fraction(l), Fraction(u)
    x_l = Surd(lq, 0, P[0].q) if isinstance(P[0], Surd) else lq
    x_u = Surd(uq, 0, P[0].q) if isinstance(P[0], Surd) else uq
    assert k_eval(P, x_l) != (x_l - x_l) and k_eval(P, x_u) != (x_u - x_u), "interval endpoint is root"
    ch = k_sturm_chain(P)
    cnt = k_variations_at(ch, x_l) - k_variations_at(ch, x_u)
    assert cnt == 1, f"interval must contain single root over K, got {cnt}"
    _, rem = k_divmod(k_mul(k_deriv(P), S), P)
    gch = k_gen_sturm_chain(P, rem)
    taq = k_variations_at(gch, x_l) - k_variations_at(gch, x_u)
    assert taq in (-1, 0, 1), f"TaQ out of range: {taq}"
    return taq
