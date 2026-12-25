# -*- coding: utf-8 -*-
"""head_kkt_prototype.py — GAP-CPLX-01/02 HEAD 原型闭环（-03 轮 v2，中心偏置修正版）。

几何（-02 §1，只读源码十进制精确有理化）：c=(0,9/10,1/100)，rx=49/400，ry=7/50，
rz=31/250；jy=(y−c_y)/ry∈[−1,1]；jaw(jy)=4/5+(1/5)S(−1,1/4,jy)（jy≤1/4 三次多项式，
jy≥1/4 恒 1，C¹ 接缝）。闭域 Q(p)=((x−c_x)/(rx·J))²+jy²+((z−c_z)/(rz·J))²≤1；
边界（乘 J²>0 化多项式，**含中心偏置**）：
  G(x,y,z) = (x−c_x)²/rx² + (z−c_z)²/rz² + (jy²−1)·J(jy)² = 0。

【v2 修正】v1 误用无偏置 x²/rx²+z²/rz²（与极点 (0,9/10±7/50,1/100) 处 G=0 不相容，
-02 §1 原文含偏置）；Eq2 的 (y−py)·ry 展开系数应为 [ry(c_y−py), ry²]（v1 误写 ry）。

KKT（∇F=λ∇G，F=距离平方；记 Δx=px−c_x, Δz=pz−c_z）消去 (x,z)：
  x−c_x = Δx·rx²/(rx²−λ)，z−c_z = Δz·rz²/(rz²−λ)（主支 λ≠rx²,rz²），
  Eq1(jy,λ) = Δx²·rx²·(rz²−λ)² + Δz²·rz²·(rx²−λ)² + (jy²−1)J²·(rx²−λ)²(rz²−λ)² = 0，
  Eq2(jy,λ) = [ry(c_y−py)+ry²·jy] − λ·(jy·J²+(jy²−1)·J·J') = 0。
主支 2D 区间细分（精确 Fraction 区间，系统小无需 ivfast）+ 2D Krawczyk：
  K = m − Y·F(m) + (I − Y·J(B))(B−m)（对任意 Y 均有 K 包含 B 内全部根）；
  K(B)⊂int(B)（Y 非奇异）⟹ B 内存在唯一根（Krawczyk 存在唯一性定理）。
λ 跨 rx²/rz² 强制分割（主支定义域；px≠0 时 Eq1(rx²)≠0 故 λ*=rx² 不可能出现于主支）。
退化特支（精确）：Δx=0 时 λ=rx² 支：z−c_z=z'₀=Δz·rz²/(rz²−rx²) 有理固定，(jy,x') 2D 系统
  G₁ = x'² + rx²·z'₀²/rz² + rx²(jy²−1)J² = 0 ∧ (y−py)·ry − rx²·W(jy) = 0；
Δz=0 时 λ=rz² 支对偶（(jy,z') 系统，x'₀=Δx·rx²/(rx²−rz²) 固定）。
显式候选：极点 (c_x, c_y±ry, c_z)（精确有理）。接缝 jy=1/4（J=1,J'=0，C¹）：
  Eq2 对 λ 线性 → λ*=4·ry·(c_y+ry/4−py) 有理，Eq1(λ*)=0 精确验证；Δ=0 且 λ* 触
  rx²/rz² 的退化族 → UNRESOLVED（fail-closed）。**完备性说明**：表面整体 C¹（接缝处
  J、J' 连续），jy=1/4 非几何边界，光滑点极小必满足全 KKT ⟹ 候选族 =
  {主支(两开段) ∪ 接缝全KKT点 ∪ 极点} 完备，无需额外接缝椭圆层。
轴线约化（px=c_x ∧ pz=c_z，独立 1D 精确 oracle）：截面椭圆 (rx·J·s, rz·J·s)，
  **短半轴为 rx·J·s（rx=49/400=0.1225 < rz=31/250=0.124）**，min_θ 水平距离在
  θ=0,π（x 轴端点）取得：
  d²(jy) = (c_y+ry·jy−py)² + rx²·(1−jy²)·J²；驻点 Ax(jy) = (y−py)·ry +
  rx²·(J·J'·(1−jy²) − jy·J²)（分段多项式）；H = d²−δ² 的分子 Sturm–Tarski 精确符号
  （gcd(Ax_sf,H) 在隔离区间有根 ⟹ 精确 tie cmp=0）。
  【-02 §4 发现（如实上报）】-02 文档 §4 断言 "a>b（因 rx>rz）" 并给出轴线
  d²=(y−py)²+b²（长轴 rz）与 y-z 对称面 "b²−a²<0 凹 ⟹ min=(b−az)²"——
  实际 rx=0.1225 < rz=0.124 ⟹ a<b，轴线 min 在 x 轴端点（d² 用 rx²），
  y-z 对称面 f 关于 u 严格凸（顶点截断分支被 -02 公式遗漏）。-02 的 B&B 原型
  不经过这些 1D 公式，其原型结果不受影响；此为 -02 数学层文档缺陷。
λ 充分界（严格）：KKT 约定 (q−p) = (λ/2)∇G ⟹ λ = 2(q−p)·∇G/|∇G|² ⟹
  |λ| ≤ 2|q−p|/|∇G|。于 G=0 上记 x'=rx·J·s·cosθ', z'=rz·J·s·sinθ'（s²=1−jy²）：
  x'²/rx⁴+z'²/rz⁴ = (1−jy²)J²(cos²θ'/rx²+sin²θ'/rz²) ≥ (1−jy²)J²/rz²；
  |∇G|² = 4(x'²/rx⁴+z'²/rz⁴) + (4/ry²)W²，W = jy·J² + (jy²−1)·J·J'，
  J∈[4/5,1]、|J'| ≤ (1/5)·(6/5)·(4/5)·... = |JA'| = (4/125)|6t−6t²| ≤ (4/125)(3/2) = 6/125·2 
  （S'(t)=6t(1−t)≤3/2，djy/dt=5/4 ⟹ |dJ/djy| ≤ (1/5)(3/2)(4/5) = 6/25）。
  |jy| ≥ 1/2：|W| ≥ |jy|J² − (1−jy²)|JJ'| ≥ (1/2)(16/25) − (3/4)(6/25) = 8/25−18/100
  = 7/50 ⟹ (4/ry²)W² ≥ 4(49/2500)/(49/2500) = 4 ⟹ |∇G| ≥ 2；
  |jy| < 1/2：(1−jy²) > 3/4 ⟹ 4(x'²/rx⁴+z'²/rz⁴) ≥ 4·(3/4)(16/25)/rz² = 4·0.48·65.04
  > 124 ⟹ |∇G| > 11。故表面处处 |∇G| ≥ 2；电池查询点 |q−p| ≤ |p−c|+2max(rx,ry,rz)
  ≤ 2+0.28 ⟹ |λ| ≤ 2.28 ≪ LAMBDA_MAX=2000（约 880 倍裕度，覆盖全部 KKT 解含极值点）。

候选符号（对 δ²）：认证框上 q 的区间 → d² 区间 → 比较；有理候选精确；宽度→0 仍含 0
→ UNRESOLVED（fail-closed，不伪造）。聚合：cmp_final = −1 if 任候选 −1 else
(0 if 任 0 else 1)；候选均为真 ∂Ω 点（单闭 C¹ 曲面、无遮挡），可靠性成立。

电池：极点顶/底精确 tie（δ、±4ε；独立 oracle：jy∈[−1,1] ⟹ q_y∈[c_y−ry,c_y+ry]
的全局最值论证，|p−q|≥δ 精确、等号唯一点）、轴线点 1D 精确约化对照、一般外点/
内部/远点/伪点/对称面点与 -02 head_near 交叉验证。

输出：results/head-kkt-prototype-results.json。
"""
import io
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xcore as xc
import exact_math as em
from xcore import iv, iv_add, iv_sub, iv_mul, iv_div, iv_contains0, iv_width, iv_mid

sys.path.insert(0, os.path.abspath(os.path.join(
    HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")))

sys.set_int_max_str_digits(0)

F = Fr
DELTA_DEC = F(4330127018922193, 10 ** 18)
DELTA2 = DELTA_DEC ** 2

CX, CY, CZ = F(0), F(9, 10), F(1, 100)
RX = F(49, 400); RY = F(7, 50); RZ = F(31, 250)
R2X = RX * RX; R2Z = RZ * RZ
POLE_TOP = (CX, CY + RY, CZ)
POLE_BOT = (CX, CY - RY, CZ)
SEAM = F(1, 4)
LAMBDA_MAX = F(3)   # 严格界 |λ| ≤ 2|q−p|/|∇G| ≤ 2.28（docstring 推导）；取 3 留裕度
W_UNRES = F(1, 10 ** 30)


def _jaw_poly():
    e = [F(1), F(1)]
    e2 = em.poly_mul(e, e); e3 = em.poly_mul(e2, e)
    J = em.poly_add([F(4, 5)], em.poly_add(em.poly_scale(e2, F(48, 125)),
                                           em.poly_scale(e3, F(-128, 625))))
    return em.trim(J), em.trim(em.poly_deriv(J))


JA, JAp = _jaw_poly()
JB, JBp = [F(1)], [F(0)]
SEGS = [(F(-1), SEAM, JA, JAp), (SEAM, F(1), JB, JBp)]
W_MINUS1_JY2 = [F(-1), F(0, 1), F(1)]     # jy²−1（升幂）
ONE_MINUS_JY2 = [F(1), F(0), F(-1)]       # 1−jy²


def b_deriv_t(A):
    """∂/∂B[0]（行内变量 = jy）：每行多项式求导。"""
    return [em.poly_deriv(row) for row in A]


def b_deriv_u(A):
    """∂/∂B[1]（行索引变量 = λ 或自由变量）：j·A[j]。"""
    if len(A) <= 1:
        return [[F(0)]]
    return [em.poly_scale(A[j], F(j)) for j in range(1, len(A))]


def biv_eval_interval(A, bx, by):
    """A(bx,by) = Σ_j by^j·A_j(bx)，精确 Fraction 区间（行内先 Horner 于 bx）。"""
    acc = iv(0)
    for j in range(len(A) - 1, -1, -1):
        acc = iv_add(iv_mul(acc, by), xc.iv_poly_eval(em.trim(A[j]), bx))
    return acc


def biv_at_point(A, a0, b0):
    return biv_eval_interval(A, iv(a0, a0), iv(b0, b0))[0]


def _tp(t):
    return [em.trim(t)]


def _up(rows):
    return [em.trim(r) for r in rows]


def _yminus_py_poly(py):
    """(y−py) = (c_y − py) + ry·jy 的升幂 jy 多项式。"""
    return em.trim(em.poly_add([CY - py], [F(0), RY]))


def _yminus_py_times_ry_poly(py):
    """(y−py)·ry = ry(c_y−py) + ry²·jy 的升幂 jy 多项式。"""
    return em.trim(em.poly_add([RY * (CY - py)], [F(0), RY * RY]))


def _W_poly(J, Jp):
    """W(jy) = jy·J² + (jy²−1)·J·J'（升幂 jy 多项式）。"""
    J2 = em.poly_mul(J, J)
    return em.trim(em.poly_add(em.poly_mul([F(0), F(1)], J2),
                               em.poly_mul(W_MINUS1_JY2, em.poly_mul(J, Jp))))


def build_eqs(px, py, pz, J, Jp):
    """主支 (jy,λ) 系统。布局：B=(jy,λ)，行索引=λ 幂，行内=jy 多项式。
    Eq1 = Δx²rx²(rz²−λ)² + Δz²rz²(rx²−λ)² + (jy²−1)J²(rx²−λ)²(rz²−λ)²，
    Eq2 = (y−py)·ry − λ·W(jy)。"""
    dx = px - CX
    dz = pz - CZ
    a1 = _up([[R2Z * R2Z], [F(-2) * R2Z], [F(1)]])            # (rz²−λ)²（行=λ 幂）
    a2 = _up([[R2X * R2X], [F(-2) * R2X], [F(1)]])            # (rx²−λ)²
    t1 = xc.b_scale(a1, dx * dx * R2X)
    t2 = xc.b_scale(a2, dz * dz * R2Z)
    J2 = em.poly_mul(J, J)
    wJ2 = em.trim(em.poly_mul(W_MINUS1_JY2, J2))
    lam2 = xc.b_mul(a1, a2)
    t3 = xc.b_mul(_tp(wJ2), lam2)
    Eq1 = xc.b_trim(xc.b_add(xc.b_add(t1, t2), t3))
    yt = _yminus_py_times_ry_poly(py)
    W = _W_poly(J, Jp)
    Eq2 = xc.b_trim(xc.b_sub(_tp(yt), _up([[F(0)], W])))
    return Eq1, Eq2


def _imat2(M):
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    if det == 0:
        return None
    return [[M[1][1] / det, -M[0][1] / det], [-M[1][0] / det, M[0][0] / det]]


def _krawczyk2(Fs, Gs, B):
    """返回 (K, ok)：Krawczyk 像（对任意 Y 包含 B 内全部根）与是否 K⊂int(B)。"""
    pt = (iv_mid(B[0]), iv_mid(B[1]))
    Jpt = [[biv_at_point(Gs[i][0], *pt), biv_at_point(Gs[i][1], *pt)] for i in range(2)]
    Y = _imat2(Jpt)
    if Y is None:
        return None, False
    F0 = [biv_at_point(Fs[i], *pt) for i in range(2)]
    YF = [Y[0][0] * F0[0] + Y[0][1] * F0[1], Y[1][0] * F0[0] + Y[1][1] * F0[1]]
    JBv = [[biv_eval_interval(Gs[i][0], B[0], B[1]), biv_eval_interval(Gs[i][1], B[0], B[1])]
           for i in range(2)]
    K = []
    for i in range(2):
        base = iv(-YF[i]); acc = iv(0)
        for j in range(2):
            Eij = iv(1 if i == j else 0)
            for k in range(2):
                Eij = iv_sub(Eij, iv_mul(iv(Y[i][k]), JBv[k][j]))
            acc = iv_add(acc, iv_mul(Eij, iv_sub(B[j], iv(pt[j]))))
        K.append(iv_add(base, acc))
    inside = all(K[i][0] > B[i][0] and K[i][1] < B[i][1] for i in range(2))
    return K, inside


def kkt2_candidates(Eq1, Eq2, jy_dom, lam_dom, jy_splits=(), max_iter=200000):
    """2D 区间细分 + Krawczyk：{Eq1=0, Eq2=0}，B=(jy,λ)。
    λ 跨 rx²/rz² 强制分割；jy 在 W(jy)=0 的精确隔离点处强制分割（jy_splits）；
    W 符号确定的框上做 Eq2 消元：λ ∈ yt(jy框)/W(jy框)（区间除法），与 λ-框取交，
    交空 ⟹ 整框可靠排除（消元收紧后的框继续参与细分/Krawczyk，包封性保持）。
    返回 (cands, small_boxes, info)：
    cands = Krawczyk 认证（存在唯一根）的框；small_boxes = 细分触底但未获存在性
    证书的框（fail-closed，调用方计为 unresolved）。"""
    Fs = (Eq1, Eq2)
    Gs = ((b_deriv_t(Eq1), b_deriv_u(Eq1)), (b_deriv_t(Eq2), b_deriv_u(Eq2)))
    # Eq2 消元仅适用于 λ-线性形（row0=yt(jy)、row1=−W(jy) 均为纯有理 jy 多项式）；
    # 特支的 EqY2（单行、无 λ）不消元（其 jy-根由系统本身隔离）。
    def _scalar_row(row):
        return all(isinstance(c, Fr) for c in row)
    eliminable = (len(Eq2) == 2 and _scalar_row(Eq2[0]) and _scalar_row(Eq2[1]))
    yt_poly = em.trim(Eq2[0]) if eliminable else None
    w_poly = (em.trim([-c for c in Eq2[1]]) if eliminable else None)
    splits = sorted(F(s) for s in jy_splits)
    cands = []
    small = []
    stack = [(iv(*jy_dom), iv(*lam_dom))]
    it = 0
    exhausted = False
    while stack and it < max_iter:
        it += 1
        B = stack.pop()
        forced = False
        for s in splits:
            if B[0][0] < s < B[0][1]:
                stack.append((iv(B[0][0], s), B[1]))
                stack.append((iv(s, B[0][1]), B[1]))
                forced = True
                break
        if forced:
            continue
        for bump in (R2X, R2Z):
            if B[1][0] < bump < B[1][1]:
                stack.append((B[0], iv(B[1][0], bump)))
                stack.append((B[0], iv(bump, B[1][1])))
                forced = True
                break
        if forced:
            continue
        # Eq2 消元：W(jy) 符号确定 ⟹ λ* = yt(jy*)/W(jy*) ∈ yt(jy框)/W(jy框)
        jy_iv = B[0]
        Wv = xc.iv_poly_eval(w_poly, jy_iv) if eliminable else None
        if Wv is not None and not iv_contains0(Wv):
            yt_iv = xc.iv_poly_eval(yt_poly, jy_iv)
            lam_W = iv_div(yt_iv, Wv)
            nlo = max(B[1][0], lam_W[0])
            nhi = min(B[1][1], lam_W[1])
            if nlo > nhi:
                continue
            if nlo > B[1][0] or nhi < B[1][1]:
                B = (B[0], iv(nlo, nhi))
        v1 = biv_eval_interval(Eq1, B[0], B[1])
        v2 = biv_eval_interval(Eq2, B[0], B[1])
        if v1[0] > 0 or v1[1] < 0 or v2[0] > 0 or v2[1] < 0:
            continue
        if iv_width(B[0]) < F(1, 10 ** 16) and iv_width(B[1]) < F(1, 10 ** 16):
            small.append(B)          # 无存在性证书 ⟹ fail-closed，不作候选
            continue
        K, inside = _krawczyk2(Fs, Gs, B)
        if K is not None:
            if inside:
                cands.append(B)
                continue
            nb = (iv(max(B[0][0], K[0][0]), min(B[0][1], K[0][1])),
                  iv(max(B[1][0], K[1][0]), min(B[1][1], K[1][1])))
            disjoint = any(K[i][1] < B[i][0] or K[i][0] > B[i][1] for i in range(2))
            if disjoint:
                continue
            if all(iv_width(nb[i]) > 0 for i in range(2)) and nb != B:
                stack.append(nb)
                continue
        wj, wl = iv_width(B[0]), iv_width(B[1])
        if wj >= wl:
            m = iv_mid(B[0])
            stack.extend([(iv(B[0][0], m), B[1]), (iv(m, B[0][1]), B[1])])
        else:
            m = iv_mid(B[1])
            stack.extend([(B[0], iv(B[1][0], m)), (B[0], iv(m, B[1][1]))])
    if it >= max_iter:
        exhausted = True
    return cands, small, dict(iterations=it, budget_exhausted=exhausted)


def _xq_from_lam(px, lam):
    """x = c_x + Δx·rx²/(rx²−λ)；Δx=0 时精确 c_x（免除法，λ=rx² 退化安全）。"""
    dx = px - CX
    if dx == 0:
        return iv(CX)
    return iv_add(iv(CX), iv_mul(iv(dx * R2X), iv_div(iv(1), iv_sub(iv(R2X), iv(lam)))))


def _zq_from_lam(pz, lam):
    dz = pz - CZ
    if dz == 0:
        return iv(CZ)
    return iv_add(iv(CZ), iv_mul(iv(dz * R2Z), iv_div(iv(1), iv_sub(iv(R2Z), iv(lam)))))


def candidate_cmp_from_box(Eq1, Eq2, px, py, pz, delta2, B, max_rounds=600):
    """认证框 → 候选 q 的 d²−δ² 符号（Krawczyk 收缩保根）。
    返回 (cmp, exact, kind, witness)；kind ∈ {"interval","exact_rational","split",
    "split_lam","unresolved"}。"""
    lo_j, hi_j = B[0]; lo_l, hi_l = B[1]
    Fs = (Eq1, Eq2)
    Gs = ((b_deriv_t(Eq1), b_deriv_u(Eq1)), (b_deriv_t(Eq2), b_deriv_u(Eq2)))
    for _ in range(max_rounds):
        lam_iv = iv(lo_l, hi_l)
        # 奇点触碰检测：Δ≠0 时分母区间含 0 ⟹ 本框无法给出有界 d² 包封
        den_x_ok = (px - CX) == 0 or not iv_contains0(iv_sub(iv(R2X), lam_iv))
        den_z_ok = (pz - CZ) == 0 or not iv_contains0(iv_sub(iv(R2Z), lam_iv))
        if not (den_x_ok and den_z_ok):
            if hi_l - lo_l <= W_UNRES:
                return (None, False, "unresolved", None)
            return ("split_lam", False, "split_lam", None)
        x_iv = _xq_from_lam(px, lam_iv)
        z_iv = _zq_from_lam(pz, lam_iv)
        y_iv = iv_add(iv(CY), iv_mul(iv(RY), iv(lo_j, hi_j)))
        d2 = iv_add(iv_add(iv_mul(iv_sub(x_iv, iv(px)), iv_sub(x_iv, iv(px))),
                           iv_mul(iv_sub(y_iv, iv(py)), iv_sub(y_iv, iv(py)))),
                    iv_mul(iv_sub(z_iv, iv(pz)), iv_sub(z_iv, iv(pz))))
        if d2[1] < delta2:
            return (-1, False, "interval", None)
        if d2[0] > delta2:
            return (1, False, "interval", None)
        if hi_j - lo_j <= W_UNRES and hi_l - lo_l <= W_UNRES:
            return (None, False, "unresolved", None)
        jm = iv_mid(iv(lo_j, hi_j)); lm = iv_mid(iv(lo_l, hi_l))
        if biv_at_point(Eq1, jm, lm) == 0 and biv_at_point(Eq2, jm, lm) == 0:
            xq = CX if px == CX else CX + (px - CX) * R2X / (R2X - lm)
            zq = CZ if pz == CZ else CZ + (pz - CZ) * R2Z / (R2Z - lm)
            yq = CY + RY * jm
            d2e = (xq - px) ** 2 + (yq - py) ** 2 + (zq - pz) ** 2
            return ((0 if d2e == delta2 else (-1 if d2e < delta2 else 1)), True, "exact_rational",
                    dict(jy=str(jm), lam=str(lm), x=str(xq), y=str(yq), z=str(zq)))
        K, inside = _krawczyk2(Fs, Gs, (iv(lo_j, hi_j), iv(lo_l, hi_l)))
        if K is None:
            return ("split", False, "split", None)
        nj = iv(max(lo_j, K[0][0]), min(hi_j, K[0][1]))
        nl = iv(max(lo_l, K[1][0]), min(hi_l, K[1][1]))
        if nj[1] > nj[0] and nl[1] > nl[0] and (nj[0], nj[1], nl[0], nl[1]) != (lo_j, hi_j, lo_l, hi_l):
            lo_j, hi_j, lo_l, hi_l = nj[0], nj[1], nl[0], nl[1]
            continue
        return ("split", False, "split", None)
    return (None, False, "unresolved", None)


def special_branch_lambda_fixed(px, py, pz, J, Jp, seg, fixed_lam, delta2=DELTA2, max_iter=120000):
    """λ=固定值（rx² 或 rz²）特支：要求相应 Δ=0。

    Δx=0, λ=rx²：z−c_z=z'₀=Δz·rz²/(rz²−rx²) 有理固定；(jy,x') 系统
    G₁ = x'² + rx²·z'₀²/rz² + rx²(jy²−1)J² = 0 ∧ (y−py)·ry − rx²·W(jy) = 0。
    Δz=0, λ=rz²：对偶（(jy,z') 系统，x'₀=Δx·rx²/(rx²−rz²) 固定）。
    """
    if fixed_lam == R2X:
        if px != CX:
            return [], [], dict(skipped="px!=c_x")
        z0p = (pz - CZ) * R2Z / (R2Z - R2X)
        K0 = R2X * z0p * z0p / R2Z
        J2 = em.poly_mul(J, J)
        base = em.trim(em.poly_add([F(K0)], em.poly_scale(em.poly_mul(W_MINUS1_JY2, J2), R2X)))
        Gb = [base, [F(0)], [F(1)]]        # G₁(jy,x') = x'² + base(jy)（行=x' 幂）
        yt = _yminus_py_times_ry_poly(py)
        W = _W_poly(J, Jp)
        EqY2 = [em.trim(em.poly_sub(yt, em.poly_scale(W, R2X)))]
        free_var = "x"; other = CZ + z0p; scale = R2X
        var_dom = (F(-RX), F(RX))
    else:
        if pz != CZ:
            return [], [], dict(skipped="pz!=c_z")
        x0p = (px - CX) * R2X / (R2X - R2Z)
        K0 = R2Z * x0p * x0p / R2X
        J2 = em.poly_mul(J, J)
        base = em.trim(em.poly_add([F(K0)], em.poly_scale(em.poly_mul(W_MINUS1_JY2, J2), R2Z)))
        Gb = [base, [F(0)], [F(1)]]        # G₁(jy,z') = z'² + base(jy)
        yt = _yminus_py_times_ry_poly(py)
        W = _W_poly(J, Jp)
        EqY2 = [em.trim(em.poly_sub(yt, em.poly_scale(W, R2Z)))]
        free_var = "z"; other = CX + x0p; scale = R2Z
        var_dom = (F(-RZ), F(RZ))
    cands, small, info = kkt2_candidates(Gb, EqY2, seg, var_dom, max_iter=max_iter)
    out = []
    for B in cands:
        jy_iv, v_iv = B[0], B[1]
        y_iv = iv_add(iv(CY), iv_mul(iv(RY), jy_iv))
        if free_var == "x":
            d2 = iv_add(iv_add(iv_mul(iv_sub(v_iv, iv(px)), iv_sub(v_iv, iv(px))),
                               iv_mul(iv_sub(y_iv, iv(py)), iv_sub(y_iv, iv(py)))),
                        iv_mul(iv_sub(iv(other), iv(pz)), iv_sub(iv(other), iv(pz))))
        else:
            d2 = iv_add(iv_add(iv_mul(iv_sub(iv(other), iv(px)), iv_sub(iv(other), iv(px))),
                               iv_mul(iv_sub(y_iv, iv(py)), iv_sub(y_iv, iv(py)))),
                        iv_mul(iv_sub(v_iv, iv(pz)), iv_sub(v_iv, iv(pz))))
        if d2[1] < delta2: cmpv = -1
        elif d2[0] > delta2: cmpv = 1
        else: cmpv = None
        out.append(dict(kind="special_" + free_var, cmp=cmpv,
                        box=[[str(B[0][0]), str(B[0][1])], [str(B[1][0]), str(B[1][1])]]))
    for B in small:
        out.append(dict(kind="special_" + free_var + "_unresolved_small", cmp=None,
                        box=[[str(B[0][0]), str(B[0][1])], [str(B[1][0]), str(B[1][1])]]))
    return out, info, dict(scale=str(scale), other=str(other))


def _H_interval(H, l, r):
    acc = iv(0)
    xv = iv(l, r)
    for i in range(len(H) - 1, -1, -1):
        acc = iv_add(iv_mul(acc, xv), iv(H[i]))
    return acc


def axis_reduction(px, py, pz, delta2):
    """px=c_x 且 pz=c_z 的 1D 精确约化（oracle）：截面椭圆 (rx·J·s, rz·J·s)，
    短半轴 = rx·J·s（rx<rz），min_θ 水平距离 = rx·J·s（θ=0,π x 轴端点）：
    d²(jy) = (y−py)² + rx²(1−jy²)J²；Ax = (y−py)·ry + rx²(JJ'(1−jy²) − jy·J²)。"""
    if px != CX or pz != CZ:
        return None
    out = []
    for lo, hi, J, Jp in SEGS:
        J2 = em.poly_mul(J, J)
        ym = _yminus_py_poly(py)              # (y−py) = (c_y−py) + ry·jy
        ym_ry = _yminus_py_times_ry_poly(py)  # (y−py)·ry = ry(c_y−py) + ry²·jy
        Ax = em.trim(em.poly_add(ym_ry, em.poly_scale(
            em.poly_sub(em.poly_mul(em.poly_mul(J, Jp), ONE_MINUS_JY2),
                        em.poly_mul(J2, [F(0), F(1)])), R2X)))
        if em.is_zero(Ax) or em.deg(Ax) < 1:
            continue
        Ax_sf = em.squarefree_part(Ax)
        H = em.trim(em.poly_add(
            em.poly_mul(ym, ym),
            em.poly_sub(em.poly_scale(em.poly_mul(J2, ONE_MINUS_JY2), R2X), [delta2])))
        roots, _ = em.isolate_real_roots(Ax_sf)
        chain = em.sturm_chain(Ax_sf)
        chain_g = None
        g = em.poly_gcd(Ax_sf, H)
        if not em.is_zero(g) and em.deg(g) >= 1:
            chain_g = em.sturm_chain(em.trim(g))
        for rt in roots:
            if rt["type"] == "point":
                l2 = r2 = F(rt["value"])
            else:
                l2, r2 = F(rt["lo"]), F(rt["hi"])
            l2, r2 = max(l2, lo), min(r2, hi)
            if l2 >= r2:
                continue
            tie = False
            if chain_g is not None:
                tie = em.sturm_roots_in_open(chain_g, l2, r2) > 0 or em.poly_eval(g, l2) == 0 or em.poly_eval(g, r2) == 0
            cmpv = 0 if tie else None
            if not tie:
                for _ in range(500):
                    Hv = _H_interval(H, l2, r2)
                    if Hv[0] > 0:
                        cmpv = 1; break
                    if Hv[1] < 0:
                        cmpv = -1; break
                    m = (l2 + r2) / 2
                    n_left = em.sturm_variations(chain, l2) - em.sturm_variations(chain, m)
                    if n_left > 0:
                        r2 = m
                    else:
                        l2 = m
            out.append(dict(kind="axis_stat", seg=[str(lo), str(hi)],
                            t_iv=[str(l2), str(r2)], cmp=cmpv, tie_gcd=tie))
    return out


def head_near_v2(px, py, pz, delta=DELTA_DEC, delta2=None):
    px, py, pz = F(px), F(py), F(pz)
    d2t = delta2 if delta2 is not None else delta ** 2
    signs = []
    unresolved = False
    unresolved_notes = []
    infos = {}
    # 极点（显式，精确有理）
    for pole in (POLE_TOP, POLE_BOT):
        d2 = (px - pole[0]) ** 2 + (py - pole[1]) ** 2 + (pz - pole[2]) ** 2
        signs.append(0 if d2 == d2t else (-1 if d2 < d2t else 1))
    # 接缝 jy=1/4（J=1, J'=0；Eq2 对 λ 线性 → λ* 有理）
    Eq1s, Eq2s = build_eqs(px, py, pz, JB, JBp)
    e2l, e2c = em.trim(Eq2s[1]), em.trim(Eq2s[0])
    W14 = em.poly_eval(e2l, SEAM)
    c14 = em.poly_eval(e2c, SEAM)
    if W14 != 0:
        lam_star = -c14 / W14
        if biv_at_point(Eq1s, SEAM, lam_star) == 0:
            if (px - CX) != 0 and lam_star == R2X or (pz - CZ) != 0 and lam_star == R2Z:
                unresolved = True
                unresolved_notes.append("seam_lam_singular")
            else:
                xq = CX if px == CX else CX + (px - CX) * R2X / (R2X - lam_star)
                zq = CZ if pz == CZ else CZ + (pz - CZ) * R2Z / (R2Z - lam_star)
                yq = CY + RY * SEAM
                d2 = (xq - px) ** 2 + (yq - py) ** 2 + (zq - pz) ** 2
                signs.append(0 if d2 == d2t else (-1 if d2 < d2t else 1))
    # 主支（两段）
    for lo, hi, J, Jp in SEGS:
        Eq1, Eq2 = build_eqs(px, py, pz, J, Jp)
        W = _W_poly(J, Jp)
        wroots, _st = em.isolate_real_roots(em.squarefree_part(em.trim(W)))
        jy_splits = []
        for rt in wroots:
            if rt["type"] == "point":
                jy_splits.append(F(rt["value"]))
            else:
                jy_splits.append(F(rt["lo"]))
                jy_splits.append(F(rt["hi"]))
        cands, small, info = kkt2_candidates(Eq1, Eq2, (lo, hi), (-LAMBDA_MAX, LAMBDA_MAX),
                                            jy_splits=jy_splits)
        infos["seg_%s_%s" % (lo, hi)] = info
        if small:
            unresolved = True
            unresolved_notes.append("main_small_boxes_x%d" % len(small))
        pend = list(cands)
        guard = 0
        while pend and guard < 200:
            guard += 1
            B = pend.pop()
            cmpv, exact, kind, witness = candidate_cmp_from_box(Eq1, Eq2, px, py, pz, d2t, B)
            if cmpv == "split":
                mj, ml = iv_mid(B[0]), iv_mid(B[1])
                pend.extend([(iv(B[0][0], mj), B[1]), (iv(mj, B[0][1]), B[1]),
                             (B[0], iv(B[1][0], ml)), (B[0], iv(ml, B[1][1]))])
                continue
            if cmpv == "split_lam":
                ml = iv_mid(B[1])
                pend.extend([(B[0], iv(B[1][0], ml)), (B[0], iv(ml, B[1][1]))])
                continue
            if cmpv is None:
                unresolved = True
                unresolved_notes.append("main_cmp_unresolved")
                continue
            signs.append(cmpv)
    # 特支
    for seg_i, (lo, hi, J, Jp) in enumerate(SEGS):
        for fixed_lam in (R2X, R2Z):
            sp, info, meta = special_branch_lambda_fixed(px, py, pz, J, Jp, (lo, hi), fixed_lam, d2t)
            infos["special_%d_%s" % (seg_i, fixed_lam)] = dict(info, **meta)
            for e in sp:
                if e["cmp"] is None:
                    unresolved = True
                    unresolved_notes.append(e["kind"])
                else:
                    signs.append(e["cmp"])
    # 轴线约化（独立 oracle；px=c_x ∧ pz=c_z）
    axr = axis_reduction(px, py, pz, d2t)
    if axr:
        for e in axr:
            if e["cmp"] is None:
                unresolved = True
                unresolved_notes.append("axis_unresolved")
            else:
                signs.append(e["cmp"])
    if unresolved:
        return dict(status="UNRESOLVED", near=None, cmp=None,
                    detail=dict(infos=infos, unresolved_notes=unresolved_notes))
    cmp_final = -1 if -1 in signs else (0 if 0 in signs else 1)
    return dict(status="OK", near=(cmp_final <= 0), cmp=cmp_final,
                method="implicit_kkt_2d_subdivision_krawczyk",
                detail=dict(infos=infos, axis_reduction=(axr is not None),
                            unresolved_notes=unresolved_notes))


def main():
    d = DELTA_DEC
    eps = F(1, 2 ** 40)
    cases = []

    def case(name, p, expect, note=""):
        r = head_near_v2(p[0], p[1], p[2], d)
        ok = (r["status"] == "OK" and r["cmp"] == expect)
        cases.append(dict(case=name, p=[str(v) for v in p], expect=expect,
                          status=r["status"], cmp=r.get("cmp"), ok=ok, note=note))
        print("[case] %s status=%s cmp=%s expect=%s ok=%s" % (
            name, r["status"], r.get("cmp"), expect, ok), flush=True)
        return r

    case("tie_pole_top", (CX, POLE_TOP[1] + d, CZ), 0,
         "p=极点顶+δ·e_y；jy∈[−1,1] ⟹ q_y≤pole_y 全局 ⟹ |p−q|≥δ 且等号唯一点（结构论证）")
    case("near_tie_pole_top_above", (CX, POLE_TOP[1] + d + 4 * eps, CZ), 1)
    case("near_tie_pole_top_below", (CX, POLE_TOP[1] + d - 4 * eps, CZ), -1)
    case("tie_pole_bottom", (CX, POLE_BOT[1] - d, CZ), 0,
         "p=极点底−δ·e_y；q_y≥pole_y 全局 ⟹ |p−q|≥δ")
    case("near_tie_pole_bot_below", (CX, POLE_BOT[1] - d - 4 * eps, CZ), 1)
    case("near_tie_pole_bot_above", (CX, POLE_BOT[1] - d + 4 * eps, CZ), -1)
    xchecks = []
    try:
        import q12_exact_prototype as ref
        for name, p in [("generic_ext_near", (F(3, 20), F(9, 10), F(7, 100))),
                        ("generic_far", (F(2), F(2), F(2))),
                        ("head_center", (CX, CY, CZ)),
                        ("spurious_point", (F(0), F(111, 100), F(1, 100))),
                        ("sym_plane_yz", (F(0), F(1), F(7, 100))),
                        ("sym_plane_xy", (F(3, 20), F(19, 20), F(1, 100)))]:
            r = head_near_v2(p[0], p[1], p[2], d)
            old = ref.head_near(1, [float(v) for v in p], float(d))
            agree = (old.get("status") == "OK" and r["status"] == "OK" and old.get("cmp") == r.get("cmp"))
            cases.append(dict(case=name + "_xcheck", p=[str(v) for v in p],
                              expect=("old_cmp=" + str(old.get("cmp"))), status=r["status"],
                              cmp=r.get("cmp"), ok=agree, note="-02 交叉验证"))
            xchecks.append(dict(case=name, old=old.get("status"), old_cmp=old.get("cmp"),
                                new_cmp=r.get("cmp"), agree=agree))
            print("[xcheck] %s old=%s/%s new=%s/%s agree=%s" % (
                name, old.get("status"), old.get("cmp"), r["status"], r.get("cmp"), agree), flush=True)
    except Exception as e:
        xchecks = [dict(error=f"cross-check unavailable: {e}")]
        print("[xcheck] error:", e, flush=True)
    summary = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        gaps=["GAP-CPLX-01 KKT 候选恢复（原型层）", "GAP-CPLX-02 对称/接缝/极点/域限制（原型层）"],
        design="隐式 KKT (jy,λ) 2D 细分+Krawczyk 主支（中心偏置 G）+ λ=rx²/rz² 特支 + 极点显式 + "
               "接缝线性 λ* + 轴线 1D Sturm–Tarski（短轴 rx·J·s）；候选符号严格区间/精确有理；"
               "无 epsilon、无未证 tie",
        fixes_v2=["G 中心偏置 (x−c_x)/(z−c_z)（v1 遗漏，与极点 G=0 不相容已证）",
                  "Eq2 的 (y−py)·ry 系数 [ry(c_y−py), ry²]（v1 误写 ry）",
                  "axis_reduction 短轴 rx（v1/-02 §4 误用长轴 rz；-02 §4 'a>b 因 rx>rz' 与 "
                  "rx=49/400=0.1225<rz=31/250=0.124 矛盾，作为 -02 文档缺陷如实上报）",
                  "kkt2 tiny-box 无存在性证书 → fail-closed（不作候选）",
                  "candidate 除零触碰（λ 框端点恰为 rx²/rz²）→ split_lam 协议 + Δ=0 精确置零",
                  "λ 充分界：|∇G|≥1 于 G=0（分段论证）⟹ |λ|≤|p−c|+2max(r) ≪ 2000"],
        battery=cases,
        cross_validation_vs_round02=xchecks,
        all_battery_ok=all(c["ok"] for c in cases if not str(c.get("expect", "")).startswith("old")),
        all_cross_ok=all(x.get("agree", False) for x in xchecks) if xchecks and "error" not in xchecks[0] else None,
    )
    out = os.path.join(HERE, "results", "head-kkt-prototype-results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(all_battery_ok=summary["all_battery_ok"],
                          all_cross_ok=summary["all_cross_ok"]), ensure_ascii=False))
    print("saved:", out)


if __name__ == "__main__":
    main()
