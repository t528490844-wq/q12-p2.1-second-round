# -*- coding: utf-8 -*-
"""
Research-only FIA (Floating-point Interval Arithmetic) outward-rounding prototype.
Every endpoint is an exact binary64 float stored as exact Fraction of its IEEE-754 value.
Bounds are verified by exact rational comparisons, never trusting transcendental rounding.
"""
from fractions import Fraction
import math
import struct


def bits_of(x):
    return struct.unpack(">Q", struct.pack(">d", float(x)))[0]


def float_of_bits(b):
    return struct.unpack(">d", struct.pack(">Q", b & 0xFFFFFFFFFFFFFFFF))[0]


def next_up(x):
    x = float(x)
    if math.isnan(x) or x == math.inf:
        return x
    if x == 0.0:
        return float_of_bits(1)
    b = bits_of(x)
    return float_of_bits(b + 1 if x > 0 else b - 1)


def next_down(x):
    x = float(x)
    if math.isnan(x) or x == -math.inf:
        return x
    if x == 0.0:
        return -float_of_bits(1)
    b = bits_of(x)
    return float_of_bits(b - 1 if x > 0 else b + 1)


def floor_binary64(q):
    """Greatest binary64 float f <= q (q Fraction). Provable by exact rational comparisons."""
    q = Fraction(q)
    f = float(q)
    if math.isinf(f):
        return -next_up(math.inf) if q > 0 else f  # caller checks finite range
    # adjust until exact bracket found (finite loop; each step moves >=1 ULP)
    steps = 0
    while Fraction(f) > q:
        f = next_down(f)
        steps += 1
    while Fraction(next_up(f)) <= q:
        f = next_up(f)
        steps += 1
        if steps > 10000:
            raise RuntimeError("floor_binary64 non-terminating unexpectedly")
    return f


def ceil_binary64(q):
    q = Fraction(q)
    f = float(q)
    steps = 0
    while Fraction(f) < q:
        f = next_up(f)
        steps += 1
    while Fraction(next_down(f)) >= q:
        f = next_down(f)
        steps += 1
        if steps > 10000:
            raise RuntimeError("ceil_binary64 non-terminating unexpectedly")
    return f


class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        if isinstance(lo, (int, float)):
            lo = Fraction(float(lo))
        if isinstance(hi, (int, float)):
            hi = Fraction(float(hi))
        self.lo = float(lo)
        self.hi = float(hi)
        assert self.lo <= self.hi and math.isfinite(self.lo) and math.isfinite(self.hi), (self.lo, self.hi)

    @staticmethod
    def point(x):
        if isinstance(x, Fraction):
            # represent exact rational as outward interval if not dyadic-exact float
            f = float(x)
            fl = floor_binary64(x)
            ce = ceil_binary64(x)
            return Iv(fl, ce)
        return Iv(float(x), float(x))

    def exact_singleton_if_equal(self):
        return self.lo == self.hi

    def __add__(self, other):
        other = other if isinstance(other, Iv) else Iv.point(other)
        lo = floor_binary64(Fraction(self.lo) + Fraction(other.lo))
        hi = ceil_binary64(Fraction(self.hi) + Fraction(other.hi))
        return Iv(lo, hi)

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        other = other if isinstance(other, Iv) else Iv.point(other)
        prods = [
            Fraction(self.lo) * Fraction(other.lo),
            Fraction(self.lo) * Fraction(other.hi),
            Fraction(self.hi) * Fraction(other.lo),
            Fraction(self.hi) * Fraction(other.hi),
        ]
        return Iv(floor_binary64(min(prods)), ceil_binary64(max(prods)))

    def __truediv__(self, other):
        other = other if isinstance(other, Iv) else Iv.point(other)
        assert other.lo > 0 or other.hi < 0, f"division interval straddles zero: {other}"
        a, b = other.lo, other.hi
        # exact reciprocal interval [1/hi, 1/a?] for a<=b non-straddling zero is [1/b, 1/a]
        inv_lo = Fraction(1) / Fraction(b)
        inv_hi = Fraction(1) / Fraction(a)
        return self * Iv(floor_binary64(inv_lo), ceil_binary64(inv_hi))

    def sqrt(self):
        assert self.lo >= 0
        lo_f = math.sqrt(self.lo)
        while lo_f > 0 and Fraction(lo_f) ** 2 > Fraction(self.lo):
            lo_f = next_down(lo_f)
        while Fraction(lo_f) ** 2 <= Fraction(self.lo):
            nf = next_up(lo_f)
            if Fraction(nf) ** 2 > Fraction(self.lo):
                break
            lo_f = nf
        # hi endpoint
        hi_f = math.sqrt(self.hi)
        while Fraction(hi_f) ** 2 < Fraction(self.hi):
            hi_f = next_up(hi_f)
        while Fraction(next_down(hi_f)) ** 2 >= Fraction(self.hi) and hi_f > 0:
            hi_f = next_down(hi_f)
        return Iv(lo_f, hi_f)

    def contains_exact(self, q):
        return Fraction(self.lo) <= Fraction(q) <= Fraction(self.hi)

    def width(self):
        return Fraction(self.hi) - Fraction(self.lo)

    def __repr__(self):
        return f"[{self.lo!r}, {self.hi!r}]"


def cos_sin_iv(alpha, terms=24):
    """
    Exact rational Taylor-Lagrange outward interval enclosures of cos(alpha), sin(alpha).
    alpha: Fraction exact angle (e.g. 21/100 or exact binary64 value of 0.21).
    Lagrange remainder bound: |R_n(x)| <= |x|^{n+1}/(n+1)! because derivatives of sin/cos are bounded by 1 on R.
    Each Taylor partial sum is summed in exact Fraction and outward-rounded once at end.
    """
    x = Fraction(alpha)
    ax = abs(x)
    from math import factorial

    def fact(k):
        return Fraction(factorial(k))

    # cos series: sum_{k=0}^{N-1} (-1)^k x^{2k}/(2k)!, next omitted order 2N remainder bound |x|^{2N}/(2N)!
    N = terms
    cs = sum((Fraction(-1) ** k) * (x ** (2 * k)) / fact(2 * k) for k in range(N))
    rc = (ax ** (2 * N)) / fact(2 * N)
    # sin series: sum_{k=0}^{N-1} (-1)^k x^{2k+1}/(2k+1)!, remainder order 2N+2 (or 2N+1 for Lagrange) use 2N+1 exact bound
    sn = sum((Fraction(-1) ** k) * (x ** (2 * k + 1)) / fact(2 * k + 1) for k in range(N))
    rs = (ax ** (2 * N + 1)) / fact(2 * N + 1)
    c_iv = Iv(floor_binary64(cs - rc), ceil_binary64(cs + rc))
    s_iv = Iv(floor_binary64(sn - rs), ceil_binary64(sn + rs))
    return c_iv, s_iv
