# -*- coding: utf-8 -*-
"""ivfast.py — 有界精度 dyadic 区间算术（可靠包封；-03 轮 torso/head/HAND 结构化求值专用）。

动机：纯 Fraction 区间算术在深框（u-iv 精度 k→40）下中间量分母达 10^2000+ 级，
每次乘法/gcd 均为千位大整数运算，细分速度塌缩到 <30 框/秒。

方法：所有区间端点为分母恰为 2^BITS 的 dyadic 有理数；每步运算后**向外舍入**
（下端点 floor、上端点 ceil）。因此每个区间严格包含真值——这是标准的
有界精度认证区间算术（directed outward rounding），不是 epsilon/fround 启发式：
  * 加/减：同分母 2^BITS 精确合并（无舍入）；
  * 乘/除：精确有理积/商后向外舍入到 2^BITS；
  * 构造：精确有理端点向外舍入到 2^BITS。
单次舍入相对误差 ≤ 2^-(BITS-1)；40 次链式运算后相对宽度增长 ~2^-118 ≪ 任何
本层判号间隙（≥1e-9 相对），符号判定（区间排除 0）保持严格可靠。

表示与 xcore.iv 兼容：区间 = (lo, hi) 二元组，元素为 Fraction。
BITS=128；除法遇含 0 除数抛出（调用方须先排除）。
"""
import math
from fractions import Fraction as F

BITS = 128
_ONE = 1 << BITS


def _lo_snap(x):
    """floor(x*2^BITS)/2^BITS ≤ x（向外/向下）。"""
    n, d = x.numerator, x.denominator
    q, r = divmod(n * _ONE, d)
    return F(q, _ONE)


def _hi_snap(x):
    """ceil(x*2^BITS)/2^BITS ≥ x（向外/向上）。"""
    n, d = x.numerator, x.denominator
    q, r = divmod(n * _ONE, d)
    if r:
        q += 1
    return F(q, _ONE)


def iv(lo, hi=None):
    """构造区间：精确有理端点向外舍入到 dyadic 2^BITS。hi=None 表示点区间。"""
    if hi is None:
        hi = lo
    lo = F(lo)
    hi = F(hi)
    if hi < lo:
        raise ValueError("iv: lo > hi")
    return (_lo_snap(lo), _hi_snap(hi))


def iv_add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def iv_sub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def iv_neg(a):
    return (-a[1], -a[0])


def iv_mul(a, b):
    """区间乘：四端点积取并后向外舍入。"""
    p1 = a[0] * b[0]
    p2 = a[0] * b[1]
    p3 = a[1] * b[0]
    p4 = a[1] * b[1]
    lo = min(p1, p2, p3, p4)
    hi = max(p1, p2, p3, p4)
    return (_lo_snap(lo), _hi_snap(hi))


def iv_div(a, b):
    """区间除：b 含 0 抛出（调用方先排除）。"""
    if b[0] <= 0 <= b[1]:
        raise ZeroDivisionError("iv_div: divisor interval contains 0")
    q1 = a[0] / b[0]
    q2 = a[0] / b[1]
    q3 = a[1] / b[0]
    q4 = a[1] / b[1]
    lo = min(q1, q2, q3, q4)
    hi = max(q1, q2, q3, q4)
    return (_lo_snap(lo), _hi_snap(hi))


def iv_scale(a, s):
    """精确有理标量乘：积为精确有理，向外舍入。"""
    s = F(s)
    p1 = s * a[0]
    p2 = s * a[1]
    if p1 <= p2:
        return (_lo_snap(p1), _hi_snap(p2))
    return (_lo_snap(p2), _hi_snap(p1))


def iv_contains0(a):
    return a[0] <= 0 <= a[1]


def iv_width(a):
    return a[1] - a[0]


def iv_mid(a):
    return (a[0] + a[1]) / 2


def iv_sq(a):
    lo = a[0] if a[0] > 0 else (a[1] if a[1] < 0 else F(0))
    hi = max(abs(a[0]), abs(a[1]))
    return iv_mul((lo, hi), (lo, hi))
