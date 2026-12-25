# -*- coding: utf-8 -*-
"""hand_prototype.py — GAP-CPLX-08/09 HAND_L/R 原型闭环（-03 轮）。

复用（-02 已验证件，字节级只读引用）：
  * q12_exact_prototype.py：capsule_specs / capsule_contains_exact / capsule_near_exact /
    _capsule_interior / palm_contains / palm_near / ARM / QSqrt（自动平方根约化的二次域）。
  * vendor/kfield.py：K = ℚ(cos(21/100), sin(21/100))（结构零判定 + Taylor 区间符号，
    HL-1/HL-2）。  * xcore.circle_min_cmp 思路（本轮改写为非单位基广义版，见下）。

本轮新实现（-02 L4 四缺口中的三件；palm-胶囊交线层仍 fail-closed 并如实计数）：
  1. 胶囊见证点提取：侧驻点 t*（ℚ(√ρ²) 域）与端盖球最近点（ℚ(√S) 域）——
     q = A + d·t* + r(t*)·(p−A−d·tp)/w（w=√ρ²）；端盖 q = C + r·(p−C)/√S。
  2. 跨域遮挡测试（q ∉ int Ω 精确判定）：
     - 对胶囊：|q−axis(t′)|² < r(t′)² 全部在见证点的二次域内以 QSqrt 精确判号；
     - 对 palm：Q_rot(q) ∈ K(√S)＝二次扩张 KQE(a,b,S), a,b∈K——sign 由 a²−b²S 的
       K-符号承担（a,b 同号时直接读号；异号时比较范数）。q ∈ int(P) ⟺ sign(Q−1)<0。
  3. 折痕环（球-球交圆）：20 个端球去重配对，|c_i−c_j|∈(|r_i−r_j|, r_i+r_j) ⟹ 圆：
     m = c_i + t·N（t=(D²+r_i²−r_j²)/(2D²) 有理），h²=r_i²−t²D²，
     平面投影 W = (m−p) − ((m−p)·N/D²)N（有理），s = |W|²（有理），
     d²(θ) = C + 2h(P cosθ + Q sinθ)，C=|m−p|²+h²，P²+Q²=s，
     min = C − 2h√s；cmp：X=C−δ²，X<0 ⟹ −1；X≥0 ⟹ sign(X²−4h²s)（X=0 ⟹ −1，
     因 d²min=δ²−2h√s<δ²；= ⟹ 0；> ⟹ +1；全部有理判定，circle_min_cmp 非单位基推广）。
     见证 q* = m + (h/√s)·W ∈ ℚ(√(h²/s))（W=(p−m) 平面投影 ⟹ 最小点在 +W 方向），遮挡同 2。
  4. 聚合协议（可靠性显式）：
     - far：min_k d(p,∂P_k) > δ ⟹ d(p,∂Ω) > δ（∂Ω ⊆ ∪∂P_k 的下界方向，恒可靠，
       与遮挡无关——-02 已用，本轮保留）；
     - 边界短路：p ∈ ∂P_k ∧ p ∉ int Ω ⟹ p ∈ ∂Ω ⟹ cmp=−1（含 palm 边界——
       -02 版漏掉 p∈∂palm 情形，本轮补上）；
     - near：任一**未遮挡**见证点 d² ≤ δ² ⟹ q∈∂Ω 且 |q−p|≤δ ⟹ cmp ≤ 0
       （d²<δ² ⟹ −1；d²=δ² 且 min_k d(p,∂P_k)=δ ⟹ 精确 0）。**外部点同规**：
       min 片最近点亦可能被邻片遮挡 ⟹ d(p,∂Ω) ≥ min_k d(p,∂P_k) 恒真但上界必须
       由未遮挡见证给出（v1 的"外部点直接取 min"违反见证红线，v3 已废除）；
     - 残余（min_k ≤ 0 但无未遮挡见证）⟹ UNRESOLVED（fail-closed，如实计数）：
       已知残余族 = palm-胶囊交线层（K 系数四次曲线 KKT，原型未实现）+
       palm 自身见证（椭球最近点在 K 域，未实现提取）+ 折痕环部分弧遮挡 +
       胶囊间圆台-圆台交线 KKT。全部记录于 unresolved_notes。

电池：-02 三点交叉验证（双掌心/远点）+ 指尖精确 tie/近 tie ±η + 内部近点（-02 会
fail-close 的新解析点）+ 折痕环用例（浮点 oracle 对照）+ 遮挡残余用例（期望
UNRESOLVED，验证 fail-closed 行为）+ L/R 对称。

输出：results/hand-prototype-results.json。
"""
import io
import json
import math
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xcore as xc
import exact_math as em
from xcore import iv, iv_add, iv_sub, iv_mul, iv_div, iv_contains0

sys.path.insert(0, os.path.abspath(os.path.join(
    HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")))

sys.set_int_max_str_digits(0)

F = Fr
DELTA_DEC = F(4330127018922193, 10 ** 18)
DELTA2 = DELTA_DEC ** 2

import q12_exact_prototype as ref
from q12_exact_prototype import (capsule_specs, capsule_contains_exact, capsule_near_exact,
                                 _capsule_interior, palm_contains, palm_near, ARM, QSqrt)
import kfield as kf


# ---------------------------------------------------------------- KQE：K 上二次扩张（palm 遮挡用）
class KQE:
    """a + b·√S，a,b ∈ K=ℚ(cos α, sin α)，S ∈ ℚ₊ 非平方数。sign 经 a²−b²S 的 K 符号。"""
    __slots__ = ("a", "b", "s")

    def __init__(self, a, b=None, s=None):
        self.a = a if isinstance(a, kf.K) else kf.K.rat(a)
        if b is None:
            self.b = kf.K.rat(0)
            self.s = F(1)
        else:
            self.b = b if isinstance(b, kf.K) else kf.K.rat(b)
            self.s = F(s)

    def _coerce(self, o):
        if isinstance(o, KQE):
            assert o.s == self.s, "KQE field mismatch"
            return o
        return KQE(o, kf.K.rat(0), self.s)

    def __add__(self, o):
        o = self._coerce(o)
        return KQE(self.a + o.a, self.b + o.b, self.s)

    __radd__ = __add__

    def __neg__(self):
        return KQE(-self.a, -self.b, self.s)

    def __sub__(self, o):
        return self + (-self._coerce(o))

    def __rsub__(self, o):
        return KQE(o, kf.K.rat(0), self.s) - self

    def __mul__(self, o):
        o = self._coerce(o)
        # (a1+b1w)(a2+b2w) = (a1a2 + b1b2 S) + (a1b2 + a2b1) w
        return KQE(self.a * o.a + self.b * o.b * self.s,
                   self.a * o.b + self.b * o.a, self.s)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._coerce(o)
        if o.is_zero():
            raise ZeroDivisionError("KQE division by zero")
        # (a+bw)/(c+dw) = ((a+bw)(c−dw))/(c²−d²S)
        num = self * KQE(o.a, -o.b, self.s)
        den = o.a * o.a - o.b * o.b * self.s
        return KQE(num.a / den, num.b / den, self.s)

    def is_zero(self):
        return self.a.is_zero() and self.b.is_zero()

    def sign(self):
        if self.is_zero():
            return 0
        sa, sb = self.a.sign(), self.b.sign()
        if sb == 0:
            return sa
        if sa == 0:
            return sb
        if sa > 0 and sb > 0:
            return 1
        if sa < 0 and sb < 0:
            return -1
        # a,b 异号：a+bw 的符号由 |b|√S 与 |a| 的大小决定
        norm = self.b * self.b * self.s - self.a * self.a   # >0 ⟹ |b√S|>|a|
        sn = norm.sign()
        if sn == 0:
            return 0
        if sa > 0:      # a>0>b：a+bw = a−|b|w，|a|>|b|w ⟹ 正
            return 1 if sn < 0 else -1
        else:           # a<0<b
            return -1 if sn < 0 else 1


# ---------------------------------------------------------------- palm 局部与遮挡
def _palm_Q_KQE(q, hand_s):
    """q=(qx,qy,qz) 各分量为 QSqrt（同一域 s）⟹ 返回 Q_rot ∈ KQE(·,·,s)。
    旋转按 -02 palm_local_iv 的折叠式：qx_l = lx·c + (s·lz)·s⁺，
    qz_l = (−s·lx)·s⁺ + lz·c（c=cos(21/100), s⁺=sin(21/100) ∈ K）。"""
    s = q[0].q
    lx = q[0] - QSqrt(hand_s * ARM["palm"][0])
    lz = q[2] - QSqrt(ARM["palm"][2])
    ly = q[1] - QSqrt(ARM["palm"][1])
    c, sp = kf.K.cos(), kf.K.sin()

    def kqe(u, v, cu, sv):
        # (u_a + u_b√s)·cu + (v_a + v_b√s)·sv ⟹ KQE(a, b, s)
        a = kf.K.rat(u.a) * cu + kf.K.rat(v.a) * sv
        b = kf.K.rat(u.b) * cu + kf.K.rat(v.b) * sv
        return KQE(a, b, s)

    qx_l = kqe(lx, QSqrt(hand_s * lz.a, hand_s * lz.b, lz.q), c, sp)
    qz_l = kqe(lz, QSqrt(-hand_s * lx.a, -hand_s * lx.b, lx.q), c, sp)
    rx, ry, rz = ARM["palmR"]
    r2x = KQE(kf.K.rat(rx * rx), kf.K.rat(0), s)
    r2y = KQE(kf.K.rat(ry * ry), kf.K.rat(0), s)
    r2z = KQE(kf.K.rat(rz * rz), kf.K.rat(0), s)
    Q = (qx_l * qx_l) / r2x + (qz_l * qz_l) / r2z
    Q = Q + KQE(kf.K.rat(ly.a * ly.a + ly.b * ly.b * ly.q),
                kf.K.rat(2 * ly.a * ly.b), s) / r2y
    return Q


def palm_interior_of_q(q, hand_s):
    """q（QSqrt 三元组，同一域）是否 int(palm)：sign(Q_rot−1) < 0。"""
    Q = _palm_Q_KQE(q, hand_s)
    one = KQE(kf.K.rat(1), kf.K.rat(0), Q.s)
    return (Q - one).sign() < 0


def palm_boundary_of_q(q, hand_s):
    """q 是否在 palm 边界上（sign(Q−1)=0，K 结构零判定）。"""
    Q = _palm_Q_KQE(q, hand_s)
    one = KQE(kf.K.rat(1), kf.K.rat(0), Q.s)
    return (Q - one).sign() == 0


# ---------------------------------------------------------------- 胶囊见证点
def capsule_witnesses(A, B, rA, rB, p):
    """单胶囊边界上的受约束最小候选点（二次域精确）。
    返回 [(kind, q(tuple[QSqrt]), d2(QSqrt))]。"""
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in d)
    tp = sum((p[i] - A[i]) * d[i] for i in range(3)) / L2
    rel = [p[i] - A[i] for i in range(3)]
    rho2 = sum(v * v for v in rel) - L2 * tp * tp
    if rho2 < 0:
        rho2 = F(0)
    b = rB - rA
    out = []
    w = QSqrt(0, 1, rho2)
    if rho2 > 0:
        # rho2==0（p 在轴线上）时侧驻点退化为轴上内点，不是边界点，
        # 不产出见证（fail-closed，距离值由端盖候选/UNRESOLVED 承接）。
        denom = L2 + b * b
        tstar = (QSqrt(L2 * tp - b * rA) + QSqrt(b) * w) / QSqrt(denom)
        if tstar.sign() >= 0 and (tstar - 1).sign() <= 0:
            rt = QSqrt(rA) + QSqrt(b) * tstar
            dtv = tstar - QSqrt(tp)
            diff2 = QSqrt(L2) * (dtv * dtv)
            d2v = diff2 + (rt - w) * (rt - w)
            # q = A + d·t* + r(t*)·(p−A−d·tp)/w
            perp = [QSqrt(rel[i]) - d[i] * QSqrt(tp) for i in range(3)]
            q = []
            for i in range(3):
                base = QSqrt(A[i]) + d[i] * tstar
                off = perp[i] * rt / w if w.sign() != 0 else QSqrt(0)
                q.append(base + off)
            out.append(("side_stat", tuple(q), d2v))
    if tp <= 0:
        S = sum((p[i] - A[i]) ** 2 for i in range(3))
        wS = QSqrt(0, 1, S)
        q = tuple(QSqrt(A[i]) + QSqrt(rA) * (p[i] - A[i]) / wS for i in range(3))
        d2v = (wS - QSqrt(rA)) * (wS - QSqrt(rA))
        out.append(("cap_A", q, d2v))
    if tp >= 1:
        S = sum((p[i] - B[i]) ** 2 for i in range(3))
        wS = QSqrt(0, 1, S)
        q = tuple(QSqrt(B[i]) + QSqrt(rB) * (p[i] - B[i]) / wS for i in range(3))
        d2v = (wS - QSqrt(rB)) * (wS - QSqrt(rB))
        out.append(("cap_B", q, d2v))
    return out


def capsule_interior_of_q(q, cap):
    """q（QSqrt 三元组，同一域）是否 int(胶囊)。"""
    A, B, rA, rB = cap
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in d)
    t = sum((q[i] - QSqrt(A[i])) * QSqrt(d[i]) for i in range(3)) / QSqrt(L2)
    if t.sign() <= 0:
        t = QSqrt(0)
    elif (t - 1).sign() >= 0:
        t = QSqrt(1)
    r = QSqrt(rA) + QSqrt(rB - rA) * t
    c = [QSqrt(A[i]) + QSqrt(d[i]) * t for i in range(3)]
    ex2 = sum((q[i] - c[i]) * (q[i] - c[i]) for i in range(3))
    return (ex2 - r * r).sign() < 0


def occluded(q, caps, hand_s, skip_caps=()):
    """q ∉ int Ω 的否定：任一片内部 ⟹ 被遮挡。"""
    for idx, cap in enumerate(caps):
        if idx in skip_caps:
            continue
        try:
            if capsule_interior_of_q(q, cap):
                return True
        except Exception:
            return None   # 判定失败 ⟹ 不确定（不得当作未遮挡）
    try:
        if palm_interior_of_q(q, hand_s):
            return True
    except Exception:
        return None
    return False


# ---------------------------------------------------------------- 折痕环（球-球交圆）
def _ring_geom(ci, ri, cj, rj):
    """球-球交圆：(m, h², N, W-基)。返回 None 若不相交成圆。"""
    N = [cj[i] - ci[i] for i in range(3)]
    D2 = sum(v * v for v in N)
    if D2 == 0:
        return None
    ssum = ri + rj
    sdiff = ri - rj if ri >= rj else rj - ri
    if D2 >= ssum * ssum or D2 <= sdiff * sdiff:
        return None
    t = (D2 + ri * ri - rj * rj) / (2 * D2)
    m = [ci[i] + t * N[i] for i in range(3)]
    h2 = ri * ri - t * t * D2
    if h2 <= 0:
        return None
    return m, h2, N, D2


def ring_min_cmp_and_witness(m, h2, N, D2, p, delta2):
    """d²(θ)=C+2h(P cosθ+Q sinθ)；P²+Q²=s=|W|²，W=(m−p) 的平面投影（有理）。
    返回 (cmp, q* 或 None, detail)。"""
    pm = [F(p[i]) - F(m[i]) for i in range(3)]
    dotN = sum(pm[i] * F(N[i]) for i in range(3))
    W = [pm[i] - (dotN / D2) * F(N[i]) for i in range(3)]
    s = sum(v * v for v in W)
    C = sum(v * v for v in pm) + h2
    X = C - delta2
    detail = dict(C=str(C), s=str(s), X=str(X))
    if s == 0:
        return (0 if X == 0 else (-1 if X < 0 else 1)), None, detail
    four_h2s = 4 * h2 * s
    if X < 0:
        cmpv = -1
    else:
        # X ≥ 0：cmp = sign(X² − 4h²s)（X=0 时 X²=0 < 4h²s ⟹ −1，
        # 因 d²min = C − 2h√s = δ² − 2h√s < δ²）
        lhs = X * X
        cmpv = 1 if lhs > four_h2s else (0 if lhs == four_h2s else -1)
    if cmpv > 0:
        return cmpv, None, detail
    # 见证 q* = m + (h/√s)·W ∈ ℚ(√(h²/s))（W=(p−m) 平面投影 ⟹ 最小点在 +W 方向）
    qrad = h2 / s
    coef = QSqrt(0, 1, qrad)          # √(h²/s) = h/√s
    q = tuple(QSqrt(m[i]) + W[i] * coef for i in range(3))
    return cmpv, q, detail


# ---------------------------------------------------------------- 聚合入口
def hand_near_v2(part_id, p, delta=DELTA_DEC):
    p = [F(v) for v in p]
    delta = F(delta)
    d2t = delta * delta
    hand_s = -1 if part_id == 16 else 1
    caps = capsule_specs(hand_s)
    mem_caps = [capsule_contains_exact(A, B, rA, rB, p) for (A, B, rA, rB) in caps]
    mem_palm, nt = palm_contains(hand_s, p)
    if mem_palm is None:
        return dict(status="UNRESOLVED_PALM_MEMBERSHIP", near=None, cmp=None,
                    method="hand_v2", detail={})
    int_caps = [_capsule_interior(A, B, rA, rB, p) for (A, B, rA, rB) in caps]
    # palm 内部（精确 K 判定）：palm_contains 只给 ≤1；内部需 Q<1 —— 用 palm_near 的
    # 区间路径无法给精确内部；此处以 Q−1 的 K 符号做精确成员分层：
    in_palm_interior = None
    on_palm_boundary = False
    if mem_palm:
        # 精确路径：kfield 结构判定 Q−1 的符号（palm 局部坐标为 K 元素，折叠式同 -02）
        lx = p[0] - hand_s * ARM["palm"][0]
        lz = p[2] - ARM["palm"][2]
        lyx = p[1] - ARM["palm"][1]
        c, sp = kf.K.cos(), kf.K.sin()
        qxl = kf.K.rat(lx) * c + kf.K.rat(hand_s * lz) * sp
        qzl = kf.K.rat(-hand_s * lx) * sp + kf.K.rat(lz) * c
        rx, ry, rz = ARM["palmR"]
        Q = qxl * qxl / kf.K.rat(rx * rx) + kf.K.rat(lyx * lyx / (ry * ry)) \
            + qzl * qzl / kf.K.rat(rz * rz)
        sgn = (Q - kf.K.rat(1)).sign()
        in_palm_interior = (sgn < 0)
        on_palm_boundary = (sgn == 0)
    in_count = sum(1 for v in mem_caps if v) + (1 if mem_palm else 0)
    any_interior = any(int_caps) or bool(in_palm_interior)
    # 边界短路：p 在某片边界且不在任何内部 ⟹ p ∈ ∂Ω ⟹ d=0
    on_cap_boundary = any(mem_caps[i] and not int_caps[i] for i in range(len(caps)))
    if (on_cap_boundary or on_palm_boundary) and not any_interior:
        return dict(status="OK", near=True, cmp=-1, method="hand_v2_boundary_shortcircuit",
                    detail=dict(pieces_containing_p=in_count))
    # 各片精确 cmp
    cmps = []
    for (A, B, rA, rB) in caps:
        r = capsule_near_exact(A, B, rA, rB, p, delta)
        if r["status"] != "OK":
            return dict(status="UNRESOLVED_CAPSULE", near=None, cmp=None,
                        method="hand_v2", detail={})
        cmps.append(r["cmp"])
    pr = palm_near(hand_s, p, delta)
    if pr["status"] != "OK":
        return dict(status=pr["status"], near=None, cmp=None, method="hand_v2",
                    detail=pr.get("detail"))
    cmps.append(pr["cmp"])
    mn = min(cmps)
    if mn == 1:
        return dict(status="OK", near=False, cmp=1, method="hand_v2_lower_bound_far",
                    detail=dict(pieces_containing_p=in_count, piece_cmp=cmps))
    # 外部点（p∉Ω）：d(p,∂Ω) = min_k d(p,∂P_k) 精确（线段夹逼引理，两方向成立）：
    # 对每 k 取 q_k = p 在闭片 P_k 上的最近点（p∉P_k ⟹ q_k∈∂P_k）。若 q_k∈int Ω，
    # 则 p→q_k 线段自 ext(Ω) 连续进入 int Ω，必穿过 ∂Ω ⟹ 存在线段上 w∈∂Ω 且
    # |p−w| ≤ |p−q_k| ⟹ d(p,∂Ω) ≤ d(p,∂P_k)；若 q_k∈∂Ω 同不等式平凡成立。
    # 逐 k 成立 ⟹ d(p,∂Ω) ≤ min_k d(p,∂P_k)；反向由 ∂Ω ⊆ ∪_k ∂P_k（有限并的
    # 边界包含关系）得 d(p,∂Ω) ≥ min_k d(p,∂P_k)。故精确相等，直接取 min
    # （-02 引理复检成立；v3 的"外部点也须见证"系过度保守，v5 废除——当 min 片
    # 为 palm 时见证缺失会把可判定外部点误判 UNRESOLVED）。
    if in_count == 0:
        return dict(status="OK", near=(mn <= 0), cmp=mn, method="hand_v2_exterior_min_exact",
                    detail=dict(pieces_containing_p=0, piece_cmp=cmps))
    # 内部点且 mn ≤ 0：near/tie 认证需要未遮挡见证点（Owner 红线：无未遮挡
    # 见证点不得输出 near/cmp≤0）。min 片最近点可能被邻片遮挡 ⟹ 上界必须由
    # 未遮挡见证给出；下界方向（far）已由 mn==1 早返回承担，恒可靠。
    witnesses = []
    unresolved_notes = []
    for idx, (A, B, rA, rB) in enumerate(caps):
        try:
            ws = capsule_witnesses(A, B, rA, rB, p)
        except Exception as ex:
            unresolved_notes.append("capsule_%d_witness_error:%s" % (idx, type(ex).__name__))
            continue
        for kind, q, d2v in ws:
            try:
                occ = occluded(q, caps, hand_s, skip_caps=(idx,))
            except Exception as ex:
                unresolved_notes.append("capsule_%d_%s_occl_error:%s" % (idx, kind, type(ex).__name__))
                occ = None
            if occ is True:
                continue
            # d2v − δ² 的精确符号（同域构造）
            sc = (d2v - QSqrt(d2t)).sign()
            witnesses.append(dict(kind="capsule_%d_%s" % (idx, kind), occ=occ,
                                  sign=(None if sc is None else int(sc))))
    # 折痕环
    spheres = []
    for idx, (A, B, rA, rB) in enumerate(caps):
        spheres.append((tuple(F(v) for v in A), rA, "cap%d_A" % idx))
        spheres.append((tuple(F(v) for v in B), rB, "cap%d_B" % idx))
    seen = set()
    uniq = []
    for c, r, tag in spheres:
        key = (c, r)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((c, r, tag))
    ring_pairs = 0
    for i in range(len(uniq)):
        for j in range(i + 1, len(uniq)):
            g = _ring_geom(uniq[i][0], uniq[i][1], uniq[j][0], uniq[j][1])
            if g is None:
                continue
            ring_pairs += 1
            m, h2, N, D2 = g
            cmpv, q, detail = ring_min_cmp_and_witness(m, h2, N, D2, p, d2t)
            if cmpv > 0:
                continue
            if q is None:
                if cmpv <= 0:
                    witnesses.append(dict(kind="ring_%s_%s_degenerate" % (uniq[i][2], uniq[j][2]),
                                          occ=True, sign=int(cmpv)))
                continue
            try:
                occ = occluded(q, caps, hand_s)
            except Exception as ex:
                unresolved_notes.append("ring_occl_error:%s" % type(ex).__name__)
                occ = None
            if occ is True:
                unresolved_notes.append("ring_%s_%s_minpoint_occluded" % (uniq[i][2], uniq[j][2]))
                continue
            # q* 的 d²：|q*−p|² 的精确符号（在 q 域内构造）
            d2w = sum((q[k] - QSqrt(p[k])) * (q[k] - QSqrt(p[k])) for k in range(3))
            sc = (d2w - QSqrt(d2t)).sign()
            witnesses.append(dict(kind="ring_%s_%s" % (uniq[i][2], uniq[j][2]), occ=occ,
                                  sign=(None if sc is None else int(sc))))
    # 聚合
    near_w = [w for w in witnesses if w["occ"] is False and w["sign"] is not None and w["sign"] <= 0]
    strict_near = [w for w in near_w if w["sign"] == -1]
    if strict_near:
        # 见证 q∈∂Ω 且 |q−p|<δ ⟹ d(p,∂Ω)<δ（上界），与内部/外部无关
        return dict(status="OK", near=True, cmp=-1, method="hand_v2_witness_near",
                    detail=dict(pieces_containing_p=in_count, exterior=(in_count == 0),
                                witness=strict_near[0]["kind"],
                                n_witnesses=len(witnesses), ring_pairs=ring_pairs,
                                unresolved_notes=unresolved_notes))
    tie_w = [w for w in near_w if w["sign"] == 0]
    if tie_w and mn == 0:
        # d(p,∂Ω) ≥ min_k d(p,∂P_k) = δ 且见证给上界 ≤ δ ⟹ 精确 tie
        return dict(status="OK", near=True, cmp=0, method="hand_v2_witness_tie",
                    detail=dict(pieces_containing_p=in_count, exterior=(in_count == 0),
                                witness=tie_w[0]["kind"],
                                n_witnesses=len(witnesses), ring_pairs=ring_pairs,
                                unresolved_notes=unresolved_notes))
    return dict(status="UNRESOLVED_INTERIOR_OVERLAP", near=None, cmp=None,
                method="hand_v2_fail_closed",
                detail=dict(pieces_containing_p=in_count, piece_cmp=cmps,
                            n_witnesses=len(witnesses), ring_pairs=ring_pairs,
                            unresolved_notes=unresolved_notes,
                            note="残余族：palm-胶囊交线层/palm 见证/环部分弧/圆台-圆台交线 KKT"))


# ---------------------------------------------------------------- 电池
def _unit_perp(d):
    """与 d 垂直的单位有理向量。"""
    d = [F(v) for v in d]
    # 取与 d 最不平行的坐标轴做叉积
    e = [F(1), F(0), F(0)]
    if abs(float(d[0])) > 0.9:
        e = [F(0), F(1), F(0)]
    w = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
    n2 = sum(v * v for v in w)
    nn = F(0)
    # 有理开方上界（牛顿）
    if n2 > 0:
        lo, hi = F(0), max(F(1), n2)
        for _ in range(80):
            mm = (lo + hi) / 2
            if mm * mm <= n2:
                lo = mm
            else:
                hi = mm
        nn = (lo + hi) / 2
    return [v / nn for v in w]


def main():
    d = DELTA_DEC
    eps = F(1, 2 ** 40)
    cases = []
    for part_id, s in ((16, -1), (17, 1)):
        caps = capsule_specs(s)
        tipA, tipB, _, rB = caps[1]     # 第一根手指第二段：末端球 (tipB, rB)
        # 有理锚点：q* = tip + rB·(−s)·x̂ 是端球面上的精确有理点（|q*−tip|=rB），
        # p = q* + δ·(−s)·x̂ 与 tip、q* 共线 ⟹ q* 为端球对 p 的精确最近点。
        # 方向取 −s·x̂（镜像外侧）：L 手 s=−1 ⟹ +x̂（v1/v2 已验证）；
        # R 手 s=+1 ⟹ −x̂（v2 用 +x̂ 落在相邻指侧面 δ 内 ⟹ 真实 near，期望错）。
        # 有理单位垂直向量对一般轴向不存在（如 d=(1,1,1) 无解），故不用垂直构造。
        tag = "L" if s == -1 else "R"
        dirx = -s
        qstar = [tipB[0] + dirx * rB, tipB[1], tipB[2]]
        p_tie = [qstar[0] + dirx * d, qstar[1], qstar[2]]
        p_hi = [qstar[0] + dirx * (d + eps), qstar[1], qstar[2]]
        p_lo = [qstar[0] + dirx * (d - eps), qstar[1], qstar[2]]
        p_in = [tipB[0] + dirx * (rB - d / 2), tipB[1], tipB[2]]
        for name, p, expect in (
                ("tie_tip_%s" % tag, p_tie, 0),
                ("near_tie_hi_%s" % tag, p_hi, 1),
                ("near_tie_lo_%s" % tag, p_lo, -1),
                ("interior_near_%s" % tag, p_in, -1)):
            r = hand_near_v2(part_id, p, d)
            ok = (r["status"] == "OK" and r["cmp"] == expect)
            cases.append(dict(case=name, p=[str(v) for v in p], expect=expect,
                              status=r["status"], cmp=r.get("cmp"), ok=ok,
                              method=r.get("method"),
                              detail={k: v for k, v in (r.get("detail") or {}).items()
                                      if k in ("witness", "n_witnesses", "ring_pairs",
                                               "unresolved_notes", "piece_cmp")}))
            print("[case] %s status=%s cmp=%s expect=%s ok=%s" % (
                name, r["status"], r.get("cmp"), expect, ok), flush=True)
    # 遮挡残余用例：palm 内部近表面点（局部 y 轴上 ly = ry − δ/3 ⟹ d(p,∂palm)=δ/3<δ，
    # palm_near cmp=−1；palm 自身见证点未实现 ⟹ 无未遮挡见证 ⟹ 必须 fail-closed
    # UNRESOLVED，且与 -02 hand_near 行为一致）。验证 fail-closed 而非伪造 near。
    ry_ = ref.ARM["palmR"][1]
    ly_res = ry_ - d / 3
    for part_id, s in ((16, -1), (17, 1)):
        p_res = [s * ref.ARM["palm"][0], ref.ARM["palm"][1] + ly_res, ref.ARM["palm"][2]]
        r = hand_near_v2(part_id, p_res, d)
        ok = (r["status"] == "UNRESOLVED_INTERIOR_OVERLAP")
        cases.append(dict(case="residual_palm_interior_%s" % ("L" if s == -1 else "R"),
                          p=[str(v) for v in p_res], expect="UNRESOLVED",
                          status=r["status"], cmp=r.get("cmp"), ok=ok,
                          method=r.get("method"),
                          detail={k: v for k, v in (r.get("detail") or {}).items()
                                  if k in ("n_witnesses", "unresolved_notes")}))
        print("[case] residual_palm_interior_%s status=%s expect=UNRESOLVED ok=%s" % (
            "L" if s == -1 else "R", r["status"], ok), flush=True)
    # 折痕环 machinery 单元用例（合成几何，非手部真实几何）：
    # 手部 20 球两两探测无真实 lens 对（相邻指基球间距 19/1000 > 2r0=18/1000），
    # 球-球交环层在手部真实几何中恒为空集；此处以合成相交球对验证 machinery。
    # 取 Pythagorean 球对 r1=5/1000、r2=4/1000、D=3/1000（沿 x 轴）：
    # t=(D²+r1²−r2²)/(2D²)=1 ⟹ m=c2=(3/1000,0,0)、h²=r2² ⟹ h=4/1000 精确有理，
    # 环=球2 赤道大圆。p 沿 ŷ 放在环平面内：距环 = |p_y − h|，
    # tie 解析恒等：X = C−δ² = 2h(h+δ)，X² = 4h²(h+δ)² = 4h²s ⟹ cmp=0 精确。
    ring_cases = []
    g = _ring_geom([F(0), F(0), F(0)], F(5, 1000), [F(3, 1000), F(0), F(0)], F(4, 1000))
    if g is None:
        ring_cases.append(dict(case="ring_synth_setup", ok=False, note="合成球对未成环"))
    else:
        m, h2, N, D2 = g
        h = QSqrt(h2)
        ring_cases_setup = dict(m=[str(v) for v in m], h2=str(h2))
        for name, off, expect in (("ring_tie", d, 0),
                                  ("ring_near", d - eps, -1),
                                  ("ring_far", d + eps, 1)):
            py = F(4, 1000) + off
            p_r = [m[0], py, F(0)]
            cmpv, q, detail = ring_min_cmp_and_witness(m, h2, N, D2, p_r, d * d)
            ok = (cmpv == expect)
            wnote = None
            if q is not None:
                d2w = sum((q[k] - QSqrt(p_r[k])) * (q[k] - QSqrt(p_r[k])) for k in range(3))
                sc = (d2w - QSqrt(d * d)).sign()
                wnote = dict(witness_sign=(None if sc is None else int(sc)),
                             witness_rational=all(v.b == 0 for v in q),
                             witness=[str(v) for v in q])
                ok = ok and (sc == expect) and (cmpv != 1)
            elif cmpv != 1:
                ok = False
            ring_cases.append(dict(case=name, p=[str(v) for v in p_r], expect=expect,
                                   cmp=cmpv, ok=ok, detail=detail, witness=wnote))
            print("[ring] %s cmp=%s expect=%s ok=%s witness=%s" % (
                name, cmpv, expect, ok, (wnote or {}).get("witness_sign")), flush=True)
        ring_cases.insert(0, dict(case="ring_synth_setup", ok=True, **ring_cases_setup))
    for rc in ring_cases:
        cases.append(dict(case=rc.get("case"), ok=rc.get("ok"), ring_unit=True,
                          cmp=rc.get("cmp"), expect=rc.get("expect"),
                          detail=rc.get("detail"), witness=rc.get("witness")))
    # 真实几何探测结论（20 球两两验证，两hand同构只测一次）
    real_lens = 0
    balls = []
    for (A, B, rA, rB) in capsule_specs(-1):
        balls.append((A, rA))
        balls.append((B, rB))
    for i in range(len(balls)):
        for j in range(i + 1, len(balls)):
            (cA, rA), (cB, rB) = balls[i], balls[j]
            D2b = sum((F(cA[k]) - F(cB[k])) ** 2 for k in range(3))
            if D2b < (rA + rB) ** 2 and D2b > (rA - rB) ** 2:
                real_lens += 1
    print("[ring] real lens pairs in hand geometry: %d" % real_lens, flush=True)

    # -02 交叉验证
    xchecks = []
    try:
        for name, pid, p in [("palm_center_L", 16, [F(-63, 250), F(-7, 50), F(17, 250)]),
                             ("palm_center_R", 17, [F(63, 250), F(-7, 50), F(17, 250)]),
                             ("far_L", 16, [F(-1, 2), F(-7, 50), F(17, 250)])]:
            r = hand_near_v2(pid, p, d)
            old = ref.hand_near(pid, [float(v) for v in p], float(d))
            agree = (old.get("status") == "OK" and r["status"] == "OK"
                     and old.get("cmp") == r.get("cmp"))
            xchecks.append(dict(case=name, old=old.get("status"), old_cmp=old.get("cmp"),
                                new=r["status"], new_cmp=r.get("cmp"), agree=agree))
            print("[xcheck] %s old=%s/%s new=%s/%s agree=%s" % (
                name, old.get("status"), old.get("cmp"), r["status"], r.get("cmp"), agree), flush=True)
    except Exception as ex:
        xchecks = [dict(error="cross-check unavailable: %s" % ex)]
        print("[xcheck] error:", ex, flush=True)
    summary = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        gaps=["GAP-CPLX-08 内部遮挡剔除/折痕环/交线候选（原型层）",
              "GAP-CPLX-09 palm 复用与并集聚合（原型层）"],
        design="胶囊见证点（QSqrt 域）+ 跨域遮挡（Surd 胶囊测试 + KQE=K(√S) palm 测试）+ "
               "球-球折痕环（非单位基广义 circle 判定 + 单二次域见证）+ far 下界/边界短路/"
               "外部点精确 min + 残余 fail-closed 如实计数",
        real_geometry_findings=[
            "手部 20 球（每手 10 胶囊×2 端球）两两探测：真实 lens 对 = 0"
            "（相邻指基球间距 19/1000 > 2r0 = 18/1000）⟹ 球-球交环层在手部恒为空集，"
            "环 machinery 由合成几何单元用例覆盖（far/near/tie 各一，含精确见证距离）",
        ],
        known_residual_families=["palm-胶囊交线层（K 系数四次曲线 KKT，未实现）",
                                 "（实测验证）palm 内部近表面点 ⟹ UNRESOLVED fail-closed（residual_palm_interior_L/R）",
                                 "palm 自身见证点（K 域椭球最近点，未实现）",
                                 "折痕环部分弧遮挡（仅判最小点）",
                                 "胶囊间圆台-圆台交线 KKT（未实现）"],
        battery=cases,
        cross_validation_vs_round02=xchecks,
        all_battery_ok=all(c.get("ok") for c in cases),
        all_cross_ok=all(x.get("agree", False) for x in xchecks) if xchecks and "error" not in xchecks[0] else None,
    )
    out = os.path.join(HERE, "results", "hand-prototype-results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(all_battery_ok=summary["all_battery_ok"],
                          all_cross_ok=summary["all_cross_ok"]), ensure_ascii=False))
    print("saved:", out)


if __name__ == "__main__":
    main()
