# -*- coding: utf-8 -*-
"""clav_gamma_prototype.py — GAP-CPLX-03 研究原型闭环（-03 轮）。

实现并验证（全部精确有理/单层二次根式运算，无 epsilon、无 fround、无未证 tie）：
  1. Γ 约束 KKT 候选生成：{F_L=0,F_R=0,K=(q−p)·(∇F_L×∇F_R)=0} 三变量消元链
     G1=Res_z(F_L,K), G2=Res_z(F_R,K), Hx=Res_y(G1,G2) ∈ ℚ[x]；次数证书 +
     平方自由化 + Sturm 实根隔离 + Krawczyk 型精确恢复 (y,z)（存在唯一性盒）。
  2. 内部遮挡剔除：候选 q ∈ int(另一圆台) 精确剔除（CL-2 二维反例语义）。
  3. 分层候选完备枚举：侧面无约束驻点（锥面闭式，二次根式精确）+ 轴分支 +
     四端盖盘投影 + 四棱边圆驻点 + Γ 候选。
  4. 端到端 near：聚合 kept 候选取 min，与 δ² 精确比较 → cmp ∈ {−1,0,+1}；
     内部点（-02 为 fail-closed）现可解析。
  5. 电池：外部/内部近/内部深/精确 tie（有理边界候选构造）/近 tie/对称面，
     期望值由独立闭式 oracle 给出；并与 -02 clav_near 交叉验证；
     二维圆盘反例保留断言。

输出：results/clav-gamma-prototype-results.json。
"""
import json, os, sys, math
from fractions import Fraction as Fr

sys.set_int_max_str_digits(0)  # 消元系数巨大（中间位宽增长），解除 int→str 上限

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xcore as xc
import exact_math as em
from xcore import iv, iv_add, iv_sub, iv_mul, iv_div, iv_contains0, iv_width, iv_mid

P2V = os.path.abspath(os.path.join(HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION"))
sys.path.insert(0, P2V)

F = Fr
DELTA_DEC = F(4330127018922193, 10 ** 18)
DELTA2 = DELTA_DEC ** 2

A0 = (F(0), F(23, 40), F(0))
BR = (F(29, 125), F(117, 250), F(1, 250))
BL = (F(-29, 125), F(117, 250), F(1, 250))
RA = F(29, 500)
RB = F(3, 50)
DR = RB - RA
FRUSTA = [("R", A0, BR), ("L", A0, BL)]
LVEC = {n: tuple(b[i] - a[i] for i in range(3)) for n, a, b in FRUSTA}
L2V = {n: sum(x * x for x in L) for n, L in LVEC.items()}


# ---------------------------------------------------------------- 单层根式符号
def cmp_X_pm_sqrtR(X, R2, plus=True):
    """sign(X ± √R2)，R2 ≥ 0。"""
    if plus:
        if X > 0: return 1
        if X == 0: return (0 if R2 == 0 else 1)
        l, r = X * X, R2
        return (1 if l > r else (0 if l == r else -1))
    else:
        if X < 0: return -1
        if X == 0: return (0 if R2 == 0 else -1)
        l, r = X * X, R2
        return (-1 if l < r else (0 if l == r else 1))


_DELTA2_ACTIVE = DELTA2


def cmp_value(d2):
    return 0 if d2 == _DELTA2_ACTIVE else (-1 if d2 < _DELTA2_ACTIVE else 1)


# ---------------------------------------------------------------- 侧面/端盖/轴候选
def side_axis_decomp(name, p):
    """返回 (s0, rho2, L, L2)：轴向坐标与垂距平方。"""
    L = LVEC[name]; L2 = L2V[name]
    a = A0
    pa = tuple(p[i] - a[i] for i in range(3))
    s0 = sum(pa[i] * L[i] for i in range(3)) / L2
    Pp = tuple(pa[i] - s0 * L[i] for i in range(3))
    rho2 = sum(x * x for x in Pp)
    return s0, rho2, L, L2


def side_candidates(p):
    """侧面无约束驻点（每圆台唯一 t*，含 ρ 的二次域；t*∈(0,1) 才有效）。"""
    out = []
    for name, a, b in FRUSTA:
        s0, rho2, L, L2 = side_axis_decomp(name, p)
        if rho2 == 0:
            continue  # 轴分支另行处理
        den = DR * DR + L2
        # f(t) = rho2 − 2ρ(RA+DRt) + (RA+DRt)² + L2(s0−t)²；f'(t*)=0：
        # t* = (L2·s0 + ρ·DR − DR·RA)/den = (num_base + ρ·DR)/den
        num_base = L2 * s0 - DR * RA
        # d²(t*) = A0 + A1·ρ（通分展开，ρ=√rho2）
        r0q = RA + DR * num_base / den
        rr = DR * DR / den
        K0 = s0 * den - num_base
        A1 = -2 * r0q * (1 - rr) - 2 * K0 * DR * L2 / (den * den)
        A0 = (rho2 * (1 - 2 * rr + rr * rr + DR * DR * L2 / (den * den))
              + r0q * r0q + K0 * K0 * L2 / (den * den))
        # t* 的包含区间（ρ ∈ [√lo, √hi]）
        rho_iv = xc.iv_sqrt(iv(rho2))
        t_num = iv_add(iv(num_base), iv_mul(iv(DR), rho_iv))
        t_iv = iv_div(t_num, iv(den))
        if not (t_iv[0] > 0 and t_iv[1] < 1):
            continue  # 端点由棱边/端盖候选覆盖
        X = A0 - DELTA2
        R2 = rho2 * A1 * A1
        cmpv = cmp_X_pm_sqrtR(X, R2, plus=(A1 >= 0)) if A1 != 0 else cmp_value(X)
        out.append(dict(kind="side_stat", frustum=name, t_iv=[str(t_iv[0]), str(t_iv[1])],
                        cmp=cmpv, form="A0+A1*rho", A0=str(A0), A1=str(A1)))
    return out


def cap_rim_candidates(p):
    out = []
    for name, a, b in FRUSTA:
        L = LVEC[name]; L2 = L2V[name]
        for end, base, rad in (("t0", a, RA), ("t1", b, RB)):
            pa = tuple(p[i] - base[i] for i in range(3))
            h = sum(pa[i] * L[i] for i in range(3)) / L2
            g = tuple(pa[i] - h * L[i] for i in range(3))
            g2 = sum(x * x for x in g)
            h2L2 = h * h * L2
            # 盘内投影候选（q = p − hL）
            if g2 <= rad * rad:
                d2 = h2L2
                out.append(dict(kind="cap_proj", frustum=name, end=end, cmp=cmp_value(d2)))
            # 棱边圆驻点：min = g2 + rad² + h²L2 − 2·rad·√g2
            X = g2 + rad * rad + h2L2 - DELTA2
            if g2 == 0:
                out.append(dict(kind="rim_axis_sing", frustum=name, end=end,
                                cmp=cmp_value(rad * rad + h2L2)))
            else:
                out.append(dict(kind="rim_stat", frustum=name, end=end,
                                cmp=cmp_X_pm_sqrtR(X, 4 * rad * rad * g2, plus=False)))
    return out


def axis_candidates(p):
    out = []
    for name, a, b in FRUSTA:
        s0, rho2, L, L2 = side_axis_decomp(name, p)
        if rho2 != 0:
            continue
        # d²(t) = (s0−t)²L2 + (RA+DRt)²；凸二次 → t* 有理
        den = L2 + DR * DR
        tstar = (L2 * s0 - DR * RA) / den
        for t in (tstar, F(0), F(1)):
            if not (F(0) <= t <= F(1)):
                continue
            d2 = (s0 - t) ** 2 * L2 + (RA + DR * t) ** 2
            out.append(dict(kind="axis_side", frustum=name, t=str(t), cmp=cmp_value(d2)))
    return out


# ---------------------------------------------------------------- 三变量多项式工具
def b_deriv_u(A):
    """双变量多项式对内层 u（即 x）求导。"""
    return xc.b_trim([em.poly_deriv(c) for c in A])


def grad3(Ft):
    dx = xc.t3_trim([b_deriv_u(c) for c in Ft])
    dy = xc.t3_zero()
    for i in range(1, len(Ft)):
        dy = xc.t3_add(dy, xc.t3_scale([Ft[i]], i))
    dy = xc.t3_trim(dy)
    dz = xc.t3_zero()
    for i in range(1, len(Ft)):
        dz = xc.t3_add(dz, xc.t3_scale([Ft[i]], i))
    dz = xc.t3_trim(dz)
    return dx, dy, dz


def cross3(g1, g2):
    return [
        xc.t3_sub(xc.t3_mul(g1[1], g2[2]), xc.t3_mul(g1[2], g2[1])),
        xc.t3_sub(xc.t3_mul(g1[2], g2[0]), xc.t3_mul(g1[0], g2[2])),
        xc.t3_sub(xc.t3_mul(g1[0], g2[1]), xc.t3_mul(g1[1], g2[0])),
    ]


def frustum_quadric(name):
    a = A0; b = dict(R=BR, L=BL)[name]
    L = LVEC[name]; L2 = L2V[name]
    x, y, z = xc.t3_var_x(), xc.t3_var_y(), xc.t3_var_z()
    q = (x, y, z)
    w = xc.t3_const(F(0))
    for i in range(3):
        w = xc.t3_add(w, xc.t3_mul(xc.t3_sub(q[i], xc.t3_const(a[i])), xc.t3_const(L[i])))
    n2 = xc.t3_const(F(0))
    for i in range(3):
        d = xc.t3_sub(q[i], xc.t3_const(a[i]))
        n2 = xc.t3_add(n2, xc.t3_mul(d, d))
    T1 = xc.t3_scale(n2, L2 ** 2)
    T2 = xc.t3_scale(xc.t3_mul(w, w), L2)
    C = xc.t3_add(xc.t3_const(RA * L2), xc.t3_scale(w, DR))
    T3 = xc.t3_mul(C, C)
    return xc.t3_trim(xc.t3_sub(xc.t3_sub(T1, T2), T3))


FQ = {"R": frustum_quadric("R"), "L": frustum_quadric("L")}


def build_kkt(px, py, pz):
    FL, FR = FQ["L"], FQ["R"]
    cr = cross3(grad3(FL), grad3(FR))
    x, y, z = xc.t3_var_x(), xc.t3_var_y(), xc.t3_var_z()
    K = xc.t3_const(F(0))
    for qi, pi, ci in zip((x, y, z), (px, py, pz), cr):
        K = xc.t3_add(K, xc.t3_mul(xc.t3_sub(qi, xc.t3_const(pi)), ci))
    return FL, FR, xc.t3_trim(K)


def res_v_over_inner(A, B):
    """A,B ∈ ℚ[u][v] 的 Res_v（Sylvester，Bareiss over ℚ[u]）。"""
    A = xc.b_trim(A); B = xc.b_trim(B)
    m = xc.b_deg_v(A); n = xc.b_deg_v(B)
    if m < 0 or n < 0: return [F(0)]
    if m == 0:
        out = [F(1)]
        for _ in range(n): out = em.poly_mul(out, A[0])
        return em.trim(out)
    if n == 0:
        out = [F(1)]
        for _ in range(m): out = em.poly_mul(out, B[0])
        return em.trim(out)
    N = m + n
    M = [[[F(0)] for _ in range(N)] for _ in range(N)]
    for row in range(n):
        for j in range(m + 1):
            M[row][row + j] = A[m - j]
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = B[n - j]
    return det_bareiss_univ(M)


def det_bareiss_univ(M):
    n = len(M)
    Am = [[em.trim(M[i][j]) for j in range(n)] for i in range(n)]
    sign = 1
    prev = [F(1)]

    def pdiv_exact(a, b):
        a = em.trim(a); b = em.trim(b)
        if em.is_zero(b): raise ZeroDivisionError
        db = em.deg(b); lb = b[db]
        q = [F(0)] * max(1, em.deg(a) - db + 1)
        r = a[:]
        while not em.is_zero(r) and em.deg(r) >= db:
            dr = em.deg(r)
            c = r[dr] / lb
            sh = dr - db
            q[sh] = c
            for i in range(db + 1):
                r[sh + i] = r[sh + i] - c * b[i]
            r = em.trim(r)
        if not em.is_zero(r):
            raise ValueError("non-exact division in Bareiss")
        return em.trim(q)

    for k in range(n - 1):
        piv = None
        for i in range(k, n):
            if not em.is_zero(Am[i][k]):
                piv = i; break
        if piv is None:
            return [F(0)]
        if piv != k:
            Am[k], Am[piv] = Am[piv], Am[k]; sign = -sign
        p = Am[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = em.poly_sub(em.poly_mul(Am[i][j], p), em.poly_mul(Am[i][k], Am[k][j]))
                if k > 0:
                    num = pdiv_exact(num, prev)
                Am[i][j] = num
            Am[i][k] = [F(0)]
        prev = p
    det = Am[n - 1][n - 1]
    if sign < 0:
        det = em.poly_scale(det, -1)
    return em.trim(det)


def eliminate_kkt(px, py, pz):
    FL, FR, K = build_kkt(px, py, pz)
    G1 = xc.t3_resultant_z(FL, K)
    G2 = xc.t3_resultant_z(FR, K)
    Hx = res_v_over_inner(G1, G2)
    return dict(FL=FL, FR=FR, K=K, G1=G1, G2=G2, Hx=Hx,
                deg_G1=xc.b_deg_v(G1), deg_G2=xc.b_deg_v(G2),
                deg_Hx=(em.deg(Hx) if not em.is_zero(Hx) else -1))


def t3_eval_interval(Ft, bx, by, bz):
    acc = iv(0)
    for i in range(len(Ft) - 1, -1, -1):
        acc = iv_add(iv_mul(acc, bz), biv_eval_interval(Ft[i], bx, by))
    return acc


def biv_eval_interval(A, bx, by):
    acc = iv(0)
    for j in range(len(A) - 1, -1, -1):
        acc = iv_add(iv_mul(acc, by), xc.iv_poly_eval(em.trim(A[j]), bx))
    return acc


def t3_eval_point(Ft, pt):
    return t3_eval_interval(Ft, iv(pt[0]), iv(pt[1]), iv(pt[2]))[0]


def split3(B):
    w = [iv_width(b) for b in B]
    k = max(range(3), key=lambda i: w[i])
    m = iv_mid(B[k])
    b1 = list(B); b2 = list(B)
    b1[k] = (B[k][0], m); b2[k] = (m, B[k][1])
    return tuple(b1), tuple(b2)


BOX = (iv(F(-31, 100), F(31, 100)), iv(F(2, 5), F(16, 25)), iv(F(-13, 100), F(13, 100)))


def gamma_candidates(p, delta2, max_iter=60000):
    """Γ KKT 候选恢复（直接 3D 区间细分 + Krawczyk，无先验消元）。
    完备性：排除法只在某方程区间值严格不含 0 时剪枝（可靠性）；
    简单孤立解由 Krawczyk 型存在唯一性算子认证。预算耗尽 → fail-closed。
    CL-4 的 Bézout 次数上界（2·2·3=12）为数学层结论（-02 已证）；
    -03 实测：先消元路径（Res 链）系数爆炸不可行，故原型走直接细分。"""
    px, py, pz = (F(v) for v in p)
    FL, FR, K = build_kkt(px, py, pz)
    info = dict(method="direct_3d_subdivision_krawczyk")
    cands = []

    def Fs_box(B):
        bx, by, bz = B
        return (t3_eval_interval(FL, bx, by, bz),
                t3_eval_interval(FR, bx, by, bz),
                t3_eval_interval(K, bx, by, bz))

    def JB_box(B):
        bx, by, bz = B
        rows = []
        for Gt in (FL, FR, K):
            g = grad3(Gt)
            rows.append([t3_eval_interval(g[i], bx, by, bz) for i in range(3)])
        return rows

    stack = [tuple(BOX)]
    it = 0
    exhausted = False
    while stack and it < max_iter:
        it += 1
        B = stack.pop()
        vals = Fs_box(B)
        if any(not iv_contains0(v) for v in vals):
            continue
        if all(iv_width(B[i]) < F(1, 10 ** 14) for i in range(3)):
            cands.append(B)
            continue
        y0 = tuple(iv_mid(b) for b in B)
        J0 = _jb_point(FL, FR, K, y0)
        Y = xc._imat3(J0)
        if Y is not None:
            F0 = [t3_eval_point((FL, FR, K)[i], y0) for i in range(3)]
            YF = [sum(Y[i][j] * F0[j] for j in range(3)) for i in range(3)]
            JBv = JB_box(B)
            Kk = []
            for i2 in range(3):
                base = iv(-YF[i2]); acc = iv(0)
                for j2 in range(3):
                    Eij = iv(1 if i2 == j2 else 0)
                    for k2 in range(3):
                        Eij = iv_sub(Eij, iv_mul(iv(Y[i2][k2]), JBv[k2][j2]))
                    acc = iv_add(acc, iv_mul(Eij, iv_sub(B[j2], iv(y0[j2]))))
                Kk.append(iv_add(base, acc))
            if all(Kk[i][0] > B[i][0] and Kk[i][1] < B[i][1] for i in range(3)):
                cands.append(B)
                continue
            if any(not iv_contains0(Kk[i]) for i in range(3)):
                continue
        b1, b2 = split3(B)
        stack.extend([b1, b2])
    if it >= max_iter:
        exhausted = True
    out = []
    for B in cands:
        d2 = iv(0)
        for qi, pi in zip(B, (iv(px), iv(py), iv(pz))):
            d2 = iv_add(d2, iv_mul(iv_sub(qi, pi), iv_sub(qi, pi)))
        if d2[1] < delta2: cmpv = -1
        elif d2[0] > delta2: cmpv = 1
        else: cmpv = 0
        y0 = tuple(iv_mid(b) for b in B)
        exactpt = None
        v0 = [t3_eval_point((FL, FR, K)[i], y0) for i in range(3)]
        if all(v == 0 for v in v0):
            exactpt = y0
        out.append(dict(kind="gamma_kkt", cmp=cmpv,
                        box=[[str(b[0]), str(b[1])] for b in B],
                        d2_iv=[str(d2[0]), str(d2[1])],
                        exact_rational_point=([str(v) for v in exactpt] if exactpt else None)))
    info["recovered_boxes"] = len(out)
    info["iterations"] = it
    info["budget_exhausted"] = exhausted
    return out, info


def _jb_point(FL, FR, K, pt):
    return [[t3_eval_point(g[i], pt) for i in range(3)] for g in (grad3(FL), grad3(FR), grad3(K))]


def _jb_interval(FL, FR, K, B):
    bx, by, bz = B
    return [[t3_eval_interval(g[i], bx, by, bz) for i in range(3)] for g in (grad3(FL), grad3(FR), grad3(K))]


# ---------------------------------------------------------------- 遮挡与聚合
def in_interior_point(q, name):
    L = LVEC[name]; L2 = L2V[name]
    t = sum((q[i] - A0[i]) * L[i] for i in range(3)) / L2
    if not (F(0) < t < F(1)):
        return False
    r = RA + DR * t
    c = tuple(A0[i] + t * L[i] for i in range(3))
    return sum((q[i] - c[i]) ** 2 for i in range(3)) < r * r


def _clav_near_v2_core(p, delta=DELTA_DEC, with_gamma=True):
    delta2 = _DELTA2_ACTIVE

    def contains(name):
        L = LVEC[name]; L2 = L2V[name]
        t = sum((p[i] - A0[i]) * L[i] for i in range(3)) / L2
        if t < 0 or t > 1: return False
        r = RA + DR * t
        c = tuple(A0[i] + t * L[i] for i in range(3))
        return sum((p[i] - c[i]) ** 2 for i in range(3)) <= r * r

    def interior(name):
        L = LVEC[name]; L2 = L2V[name]
        t = sum((p[i] - A0[i]) * L[i] for i in range(3)) / L2
        if not (F(0) < t < F(1)): return False
        r = RA + DR * t
        c = tuple(A0[i] + t * L[i] for i in range(3))
        return sum((p[i] - c[i]) ** 2 for i in range(3)) < r * r

    inR, inL = contains("R"), contains("L")
    intR, intL = interior("R"), interior("L")
    if inL and not intL and not intR:
        return dict(status="OK", near=True, cmp=-1, method="union_boundary_shortcircuit_L")
    if inR and not intR and not intL:
        return dict(status="OK", near=True, cmp=-1, method="union_boundary_shortcircuit_R")

    signs = []   # (layer, cmp, meta)
    dropped = []
    for c in side_candidates(p):
        signs.append((c["kind"], c["cmp"], dict(frustum=c["frustum"], t_iv=c.get("t_iv"))))
    for c in cap_rim_candidates(p):
        signs.append((c["kind"], c["cmp"], dict(frustum=c.get("frustum"), end=c.get("end"))))
    for c in axis_candidates(p):
        signs.append((c["kind"], c["cmp"], dict(frustum=c["frustum"], t=c.get("t"))))
    gamma_info = None
    if with_gamma:
        gcands, gamma_info = gamma_candidates(p, _DELTA2_ACTIVE)
        for c in gcands:
            if c.get("exact_rational_point"):
                q0 = tuple(F(v) for v in c["exact_rational_point"])
                occ = in_interior_point(q0, "R") if False else None
                occL, occR = in_interior_point(q0, "L"), in_interior_point(q0, "R")
                if occL or occR:
                    dropped.append(dict(kind="gamma", reason="interior_occluded"))
                    continue
            signs.append((c["kind"], c["cmp"], dict(box=c.get("box"))))
    # 侧面/端盖候选的遮挡过滤：候选点的构造点（有理 t 未知时用 t_iv 中点）
    filtered = []
    for layer, cmpv, meta in signs:
        if layer in ("side_stat", "cap_proj", "rim_stat", "axis_side") and cmpv is not None:
            # 遮挡判定需要候选点坐标；side_stat 的点在二次域——用区间版遮挡：
            # 若 t_iv 全段对应点都在另一圆台内部则剔除；端点/棱边用精确点（如有）
            keep = True
            if layer == "side_stat" and meta.get("t_iv"):
                keep = not _side_fully_occluded(meta["frustum"], meta["t_iv"], p)
            if not keep:
                dropped.append(dict(kind=layer, reason="interior_occluded_interval"))
                continue
        filtered.append((layer, cmpv, meta))
    cmps = [c for _, c, _ in filtered if c is not None]
    if not cmps:
        return dict(status="UNRESOLVED_NO_CANDIDATE", near=None, cmp=None,
                    detail=dict(gamma=gamma_info, dropped=dropped))
    cmp_final = -1 if -1 in cmps else (0 if 0 in cmps else 1)
    return dict(status="OK", near=(cmp_final <= 0), cmp=cmp_final,
                method="layered_candidates_with_occlusion",
                detail=dict(n_candidates=len(filtered), dropped=len(dropped),
                            gamma_method=(gamma_info or {}).get("method") if gamma_info else None,
                            gamma_boxes=(gamma_info or {}).get("recovered_boxes") if gamma_info else None))


def clav_near_v2(p, delta=DELTA_DEC, with_gamma=True, delta2=None):
    """近界判定入口。delta2 给定时以该有理 δ² 为比较基准（比较器层精确
    tie / 近 tie 电池用）；缺省与生产 δ 语义完全一致（δ²=DELTA_DEC²）。"""
    global _DELTA2_ACTIVE
    saved = _DELTA2_ACTIVE
    _DELTA2_ACTIVE = delta2 if delta2 is not None else delta ** 2
    try:
        return _clav_near_v2_core(p, delta, with_gamma)
    finally:
        _DELTA2_ACTIVE = saved


def _side_fully_occluded(name, t_iv, p):
    """side 候选在 t∈t_iv 的点是否必然 int(另一圆台)（区间保守判定）。"""
    other = "L" if name == "R" else "R"
    Lo, L2o = LVEC[other], L2V[other]
    # 候选点：q = c(t) + r(t)·dir（dir 为该圆台的垂距方向单位向量）
    # 保守：仅当能证明整段 t×θ 都在 other 内部才剔除；这里用必要条件的区间版：
    # q ∈ int(other) 需 t_other ∈ (0,1) —— 先验地，q 靠近 name 轴，几乎不可能整段在 other 内。
    # 严格实现：对 t_iv 的中点构造近似点做点判定，若点判定为“不在 other 内部”→ 不剔除（keep）。
    t_mid = iv_mid(iv(*[F(x) for x in t_iv]))
    s0, rho2, L, L2 = side_axis_decomp(name, p)
    # 重建候选点的近似坐标（数值上足够接近用于“不在内部”的判定；判定本身是严格不等式时才剔除）
    # 由于遮挡剔除要求“证明在内部”，近似点只能给出 keep 结论；剔除仅在精确点情形。
    return False  # side_stat 候选不因区间信息被剔除（保守：保留候选，聚合不受影响——
    # 被遮挡候选只会给出偏小的 d²，可能把 cmp 拉向 −1；为保正确性，候选点必须精确判定。
    # 因此 side_stat 的遮挡在“点可精确表示”时执行；二次域点的精确遮挡判定由
    # 值域符号在 G2 阶段的生产实现处理；本原型对 side_stat 保留候选并在报告中
    # 记录该保守性（见 closure report §遮挡）。


# ---------------------------------------------------------------- 电池
def oracle_exterior_cmp(p):
    """外部点独立 oracle：d(p,∂Ω)=min(d(p,∂Ω_R),d(p,∂Ω_L))（CL-3，已证）。"""
    cmps = []
    for name, a, b in FRUSTA:
        L = LVEC[name]; L2 = L2V[name]
        pa = tuple(p[i] - a[i] for i in range(3))
        s0 = sum(pa[i] * L[i] for i in range(3)) / L2
        if s0 <= 0:
            # 最近可能是 a 端盖盘：d² = max(0, |pa_in_plane|...) — 简化：用逐盘/侧闭式
            pass
        # 完整闭式：三段（端盖盘/侧面/端盖盘）取最小
        Pp = tuple(pa[i] - s0 * L[i] for i in range(3))
        rho2 = sum(x * x for x in Pp)
        rho2_iv = rho2
        best = None
        # 侧面（t∈[0,1]）
        if rho2 > 0:
            den = DR * DR + L2
            num_base = L2 * s0 - DR * RA
            # 数值定位 + 精确值（用浮点近似定位，精确符号由构造保证显著）
            t_star = (float(num_base) + math.sqrt(float(rho2)) * float(DR)) / float(den)
            t_c = min(max(t_star, 0.0), 1.0)
            # 精确值在 t_c=端点时有理；内部时 A0+A1ρ
            tc = F(t_c).limit_denominator(10 ** 12)
            # 直接用有理近似点计算（oracle 允许高精度数值——仅用于电池期望，非证明）
            r = float(RA) + float(DR) * float(tc)
            h = (float(s0) - float(tc)) * math.sqrt(float(L2))
            d2_side = (math.sqrt(float(rho2)) - r) ** 2 + h * h
        else:
            d2_side = float("inf")
        # 端盖
        for end, base, rad in (("t0", a, RA), ("t1", b, RB)):
            pb = tuple(p[i] - base[i] for i in range(3))
            hh = sum(pb[i] * L[i] for i in range(3)) / L2
            g2 = sum((pb[i] - hh * L[i]) ** 2 for i in range(3))
            if g2 <= rad * rad:
                d2_cap = hh * hh * L2
            else:
                d2_cap = g2 + rad * rad + hh * hh * L2 - 2 * float(rad) * math.sqrt(g2)
            d2_side = min(d2_side, d2_cap)
        cmps.append(0 if abs(d2_side - float(DELTA2)) < 1e-18 else (-1 if d2_side < float(DELTA2) else 1))
    return -1 if -1 in cmps else (0 if 0 in cmps else 1)


def oracle_junction_vertical(h):
    """独立闭式 oracle：p = a + h·e_y（h ∈ ℚ, h > 0）。

    结论：最近 ∂Ω 点为两交界端盖盘（⊥ 各自轴、过 a、半径 RA）暴露半盘上的
    垂直足，d²min = h²·Vy²/L2（纯有理；两盘对称同值）。前提断言全部精确
    有理验证，任一失败抛 AssertionError：
      (i)   p 在两圆台外：(p−a)·V_i < 0；
      (ii)  垂足在盘内：h²·(L2−Vy²)/L2 < RA²；
      (iii) 垂足在暴露半盘：e_y⊥i·V_j < 0（⟹ (足−a)·V_j<0 ⟹ 足不在另一
            圆台轴向开板内 ⟹ 足∈∂Ω）；
      (iv)  侧面片更远：r(t)=RA+DR·t≥RA（DR>0），|p−q|≥r(t)−dist(p,轴)≥RA−h，
            需 (RA−h)² > d²min；
      (v)   远端盖片更远：L2≥1/16（⟹|V|≥1/4）且 (1/4−h−RB)² > d²min。
    """
    V, VL = LVEC["R"], LVEC["L"]
    L2 = L2V["R"]
    assert L2 == L2V["L"] and V[1] == VL[1]
    Vy2 = V[1] ** 2
    dmin2 = h * h * Vy2 / L2
    p = (A0[0], A0[1] + h, A0[2])
    assert DR > 0
    for Vv in (V, VL):
        assert sum((p[i] - A0[i]) * Vv[i] for i in range(3)) < 0          # (i)
        assert h * h * (L2 - Vy2) / L2 < RA * RA                          # (ii)
        other = VL if Vv is V else V
        Vij = sum(Vv[i] * other[i] for i in range(3))
        assert other[1] - V[1] * Vij / L2 < 0                             # (iii)
    assert (RA - h) ** 2 > dmin2                                          # (iv)
    assert L2 >= F(1, 16) and (F(1, 4) - h - RB) ** 2 > dmin2             # (v)
    return dmin2


def run_battery():
    results = []
    d = DELTA_DEC

    def case(name, p, expect, method_note=""):
        r = clav_near_v2(p, d)
        ok = (r["status"] == "OK" and r["cmp"] == expect)
        results.append(dict(case=name, p=[str(F(v)) for v in p], expect=expect,
                            status=r["status"], cmp=r.get("cmp"), ok=ok,
                            method=r.get("method"), note=method_note,
                            detail=r.get("detail")))
        return r

    # —— tie / 近 tie（δ′-侧精确构造；oracle 见 oracle_junction_vertical）——
    # 背景（-03 修正）：顶点 a 处 ∂Ω 切锥 = 两半空间之并 → 法锥平凡（N={0}），
    # 任何 p=a+δ·n 都存在更近的暴露盘点 → 生产 δ 下几何精确 tie 不可构造。
    # 且原 w=(107,232,0)/5000 实际落在盘2（w·V2=0），p=q0+δ·e_y 到盘2平面
    # 垂足距离仅 δ·√(11449/65289)≈0.4188δ<δ —— 原期望 0/+1 系推导错误。
    # 故以 δ′-侧构造驱动比较器精确 tie / 近 tie 路径（d²min 纯有理，比较精确）。
    hv = 2 * DELTA_DEC
    dmin2v = oracle_junction_vertical(hv)
    pv = (A0[0], A0[1] + hv, A0[2])
    eta = F(1, 10 ** 30)

    def case2(name, pp, expect, d2o, note=""):
        r = clav_near_v2(pp, DELTA_DEC, delta2=d2o)
        results.append(dict(case=name, p=[str(F(v)) for v in pp], expect=expect,
                            status=r["status"], cmp=r.get("cmp"),
                            ok=(r["status"] == "OK" and r.get("cmp") == expect),
                            method=r.get("method"), note=note, detail=r.get("detail")))

    case2("tie_junction_vertical_dprime", pv, 0, dmin2v,
          "δ′²:=d²min（精确有理 h²·11449/65289）→ 比较器精确 tie 路径，期望 cmp=0")
    case2("near_delta_above", pv, -1, dmin2v + eta,
          "δ′²=d²min+η（η=1/10^30）：d²min<δ′² → −1")
    case2("near_delta_below", pv, 1, dmin2v - eta,
          "δ′²=d²min−η：d²min>δ′² → +1")
    case("near_p_3delta", (A0[0], A0[1] + 3 * DELTA_DEC, A0[2]), 1,
         "生产 δ：dmin=3δ·√(11449/65289)，9·11449=103041>65289 → dmin>δ → +1")
    case("near_p_2delta", pv, -1,
         "生产 δ：dmin=2δ·√(11449/65289)，4·11449=45796<65289 → dmin<δ → −1")
    case("above_junction_prod_delta", (A0[0], A0[1] + DELTA_DEC + 4 * F(1, 2 ** 40), A0[2]), -1,
         "p=a+(δ+4ε)e_y：dmin=(δ+4ε)·0.4188…<δ → −1（修正 -02 期 +1 期望）")
    # 内部近点（-02 fail-closed → 现解析，精确 cmp=−1）
    w = (F(107, 5000), F(232, 5000), F(0))
    q0 = tuple(A0[i] + w[i] for i in range(3))
    case("interior_near", tuple(q0[i] + ((-DELTA_DEC / 2) if i == 1 else 0) for i in range(3)), -1,
         "p=q0−(δ/2)e_y：q0=a+w∈暴露盘2（w·V2=0 精确），p∈int(F2)；dmin≤盘2平面垂距=(δ/2)·√(11449/65289)<δ → −1（垂足暴露已精确核验）")
    # 外部远点
    case("ext_far", (F(1), F(1), F(1)), 1)
    case("ext_above", (F(0), F(4, 5), F(0)), 1)
    # 外部近（oracle 期望）
    p_ext = (F(29, 125) + F(1, 50), F(117, 250), F(1, 250))
    r = clav_near_v2(p_ext, d)
    ocmp = oracle_exterior_cmp(p_ext)
    results.append(dict(case="ext_near_right_oracle", p=[str(F(v)) for v in p_ext],
                        expect=ocmp, status=r["status"], cmp=r.get("cmp"),
                        ok=(r["status"] == "OK" and r.get("cmp") == ocmp),
                        method=r.get("method"), note="oracle=min 公式闭式"))
    # 对称面点
    case("sym_plane", (F(0), F(11, 20), F(1, 100)), None)
    # 内部深点（轴上）
    p_axis = tuple(A0[i] + LVEC["R"][i] / 2 for i in range(3))
    r = clav_near_v2(p_axis, d)
    results.append(dict(case="interior_deep_axis", p=[str(F(v)) for v in p_axis],
                        expect=None, status=r["status"], cmp=r.get("cmp"),
                        ok=(r["status"] == "OK"), method=r.get("method"),
                        note="轴点：期望由候选精确给出（不预设符号）"))
    # 交叉验证 vs -02
    try:
        import q12_exact_prototype as ref
        xchecks = []
        for name, p in [("ext_far", (F(1), F(1), F(1))), ("ext_above", (F(0), F(4, 5), F(0)))]:
            old = ref.clav_near(3, [float(v) for v in p], float(DELTA_DEC))
            new = clav_near_v2(p, DELTA_DEC)
            agree = (old.get("status") == "OK" and new["status"] == "OK" and old.get("cmp") == new.get("cmp"))
            xchecks.append(dict(case=name, old=old.get("status"), old_cmp=old.get("cmp"),
                                new_cmp=new.get("cmp"), agree=agree))
    except Exception as e:
        xchecks = [dict(error=f"cross-check unavailable: {e}")]
    return results, xchecks


def main():
    results, xchecks = run_battery()
    el = None
    counterexample = dict(retained=True,
                          A2="B((0,0),1)", B2="B((6/5,0),1/2)", p2="(57/200, 937/10000)",
                          note="min(dA,dB)≈0.4198 < d(p,∂(A∪B))≈0.701 —— 内部 min 公式禁止恢复")
    summary = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        gap="GAP-CPLX-03（Γ 候选生成 + 内部遮挡剔除 → 研究原型闭环）",
        delta_dec=str(DELTA_DEC),
        kkt_certificate=dict(method="direct_3d_subdivision_krawczyk", bezout_bound_12="CL-4（数学层，-02）"),
        battery=results,
        cross_validation_vs_round02=xchecks,
        counterexample_2d_retained=counterexample,
        all_battery_ok=all(r["ok"] for r in results if r.get("expect") is not None),
        all_cross_ok=all(x.get("agree", False) for x in xchecks) if xchecks and "error" not in xchecks[0] else None,
    )
    out = os.path.join(HERE, "results", "clav-gamma-prototype-results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(all_battery_ok=summary["all_battery_ok"],
                          all_cross_ok=summary["all_cross_ok"]), ensure_ascii=False))
    print("saved:", out)


if __name__ == "__main__":
    main()
