# -*- coding: utf-8 -*-
"""xcore.py — Q12-P2.1 第三轮（-03）共享精确核心库。

只读复用 -02 包 vendor 引擎（本包 research/vendor/ 为字节级副本，SHA 与 -02 一致）：
  exact_math.py     一元多项式（Fraction）、结式、Sturm、根隔离、Sturm–Tarski
  torso_exact.py    双变量 (t,u) 多项式、Bareiss 结式 resultant_t
本模块新增：
  * 三变量多项式层（z 外层 / (x,y) 双变量系数）+ 三变量 Sylvester 结式
  * 精确 Fraction 区间算术 + Krawczyk 存在唯一性算子（3×3 系统）
  * 特征二次方程候选值的精确符号判定（HEAD/TORSO 通用）
  * 圆（球-球交折痕环）上约束驻点值的精确符号判定
所有运算为精确有理数/整数运算；无 epsilon、无 fround、无近似舍入、无未证 tie。
"""
import sys, os, math
from fractions import Fraction as Fr

_HERE = os.path.dirname(os.path.abspath(__file__))
_VDIR = os.path.join(_HERE, "vendor")
if _VDIR not in sys.path:
    sys.path.insert(0, _VDIR)

import exact_math as em           # noqa: E402
import torso_exact as te          # noqa: E402

ZERO = Fr(0)
ONE = Fr(1)

trim = em.trim
poly_add, poly_sub, poly_mul = em.poly_add, em.poly_sub, em.poly_mul
poly_scale, poly_pow, poly_deriv = em.poly_scale, em.poly_pow, em.poly_deriv
poly_eval, poly_gcd, squarefree_part = em.poly_eval, em.poly_gcd, em.squarefree_part
sturm_chain, sturm_variations = em.sturm_chain, em.sturm_variations
sturm_roots_in_open = em.sturm_roots_in_open
isolate_real_roots = em.isolate_real_roots
sign_at_isolated_root = em.sign_at_isolated_root
taq_sturm_tarski = em.taq_sturm_tarski
poly_resultant = em.poly_resultant
is_zero, deg = em.is_zero, em.deg


# ================================================================ 双变量层（透传 torso_exact）
def b_add(A, B): return te.b_add(A, B)
def b_sub(A, B): return te.b_sub(A, B)
def b_mul(A, B): return te.b_mul(A, B)
def b_scale(A, s): return te.b_scale(A, s)
def b_trim(A): return te.b_trim(A)
def b_zero(): return te.b_zero()
def b_const(c): return te.b_const(c)
def b_v(): return te.b_t()
def b_u(): return te.b_u()
def b_deg_v(A): return te.b_deg_t(A)
def b_pow_u(u, k): return te.b_pow_u(u, k)
def b_is_zero(A):
    A = b_trim(A)
    return len(A) == 1 and em.is_zero(A[0])
def b_pow_poly(B, k):
    out = b_const(1)
    for _ in range(k):
        out = b_mul(out, B)
    return b_trim(out)


def _b_lm(A):
    """首单项 (dv, du)（v 最高、其次 u 最高）；零多项式 → None。"""
    A = b_trim(A)
    for dv in range(len(A) - 1, -1, -1):
        c = em.trim(A[dv])
        if not em.is_zero(c):
            return (dv, em.deg(c))
    return None


def b_div_exact(A, B):
    """已知 B | A（ℚ[u,v]，序 v>u）的精确除法。"""
    A = b_trim(A); B = b_trim(B)
    if b_is_zero(B):
        raise ZeroDivisionError("bivariate division by zero")
    Q = b_zero(); R = A
    dvB, duB = _b_lm(B)
    lb = em.trim(B[dvB])[duB]
    while True:
        lmR = _b_lm(R)
        if lmR is None:
            return b_trim(Q)
        dvR, duR = lmR
        if (dvR, duR) < (dvB, duB):
            raise ValueError("non-exact bivariate division")
        cR = em.trim(R[dvR])[duR]
        cq = cR / lb
        ex, ey = duR - duB, dvR - dvB
        inner = [ZERO] * (ex + 1); inner[ex] = cq
        Qterm = [[ZERO]] * ey + [inner]
        Q = b_add(Q, Qterm)
        R = b_sub(R, b_mul(Qterm, B))


def _bareiss_bivariate(M):
    """ℚ[x,y] 上 Bareiss 行列式（元素为双变量多项式）。"""
    n = len(M)
    A = [[b_trim(M[i][j]) for j in range(n)] for i in range(n)]
    sign = 1
    prev = b_const(1)
    for k in range(n - 1):
        piv = None
        for i in range(k, n):
            if not b_is_zero(A[i][k]):
                piv = i; break
        if piv is None:
            return b_zero()
        if piv != k:
            A[k], A[piv] = A[piv], A[k]; sign = -sign
        p = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = b_sub(b_mul(A[i][j], p), b_mul(A[i][k], A[k][j]))
                if k > 0:
                    num = b_div_exact(num, prev)
                A[i][j] = num
            A[i][k] = b_zero()
        prev = p
    det = A[n - 1][n - 1]
    if sign < 0:
        det = b_scale(det, -1)
    return b_trim(det)


# ================================================================ 三变量层（z 外层 / (x,y) 双变量系数）
def t3_zero(): return [b_zero()]
def t3_const(c): return [b_const(c)]
def t3_var_z(): return [b_zero(), b_const(1)]
def t3_var_x(): return [b_u()]
def t3_var_y(): return [b_v()]


def t3_trim(T):
    T = [b_trim(c) for c in T]
    while len(T) > 1 and b_is_zero(T[-1]):
        T.pop()
    return T if T else t3_zero()


def t3_add(A, B):
    n = max(len(A), len(B)); out = []
    for i in range(n):
        a = A[i] if i < len(A) else b_zero()
        b = B[i] if i < len(B) else b_zero()
        out.append(b_add(a, b))
    return t3_trim(out)


def t3_sub(A, B): return t3_add(A, t3_scale(B, -1))


def t3_scale(A, s):
    return t3_trim([b_scale(c, Fr(s)) for c in A])


def t3_mul(A, B):
    if t3_is_zero(A) or t3_is_zero(B): return t3_zero()
    out = [b_zero() for _ in range(len(A) + len(B) - 1)]
    for i, a in enumerate(A):
        if b_is_zero(a): continue
        for j, b in enumerate(B):
            if b_is_zero(b): continue
            out[i + j] = b_add(out[i + j], b_mul(a, b))
    return t3_trim(out)


def t3_pow(A, k):
    out = t3_const(1)
    for _ in range(k):
        out = t3_mul(out, A)
    return out


def t3_is_zero(T):
    T = t3_trim(T)
    return len(T) == 1 and b_is_zero(T[0])


def t3_deg_z(T):
    T = t3_trim(T)
    if len(T) == 1 and b_is_zero(T[0]): return -1
    return len(T) - 1


def t3_from_xy(B): return [b_trim(B)]


def _t3_lm(T):
    T = t3_trim(T)
    for dz in range(len(T) - 1, -1, -1):
        if not b_is_zero(T[dz]):
            dv, du = _b_lm(T[dz])
            return (dz, dv, du)
    return None


def t3_div_exact(A, B):
    """已知 B | A（ℚ[x,y,z]，序 z>y>x）的精确除法。"""
    A = t3_trim(A); B = t3_trim(B)
    if t3_is_zero(B):
        raise ZeroDivisionError("trivariate division by zero")
    Q = t3_zero(); R = A
    dzB, dvB, duB = _t3_lm(B)
    lb = em.trim(b_trim(B[dzB])[dvB])[duB]
    while True:
        lmR = _t3_lm(R)
        if lmR is None:
            return t3_trim(Q)
        dzR, dvR, duR = lmR
        if (dzR, dvR, duR) < (dzB, dvB, duB):
            raise ValueError("non-exact trivariate division")
        cR = em.trim(b_trim(R[dzR])[dvR])[duR]
        cq = cR / lb
        ex, ey, ez = duR - duB, dvR - dvB, dzR - dzB
        inner = [ZERO] * (ex + 1); inner[ex] = cq
        Qterm = [[ZERO]] * ey + [inner]
        Q3 = [b_zero()] * ez + [b_trim(Qterm)]
        Q = t3_add(Q, Q3)
        R = t3_sub(R, t3_mul(Q3, B))


def t3_resultant_z(F, G):
    """Res_z(F,G)：Sylvester，元素为 (x,y) 双变量多项式；Bareiss over ℚ[x,y]。
    返回 (x,y) 双变量多项式（结式的任意非零倍数，根集意义下充分）。"""
    F = t3_trim(F); G = t3_trim(G)
    m = t3_deg_z(F); n = t3_deg_z(G)
    if m < 0 or n < 0: return b_zero()
    if m == 0: return b_pow_poly(F[0], n)
    if n == 0: return b_pow_poly(G[0], m)
    N = m + n
    M = [[b_zero() for _ in range(N)] for _ in range(N)]
    for row in range(n):
        for j in range(m + 1):
            M[row][row + j] = F[m - j]
    for row in range(m):
        for j in range(n + 1):
            M[n + row][row + j] = G[n - j]
    return _bareiss_bivariate(M)


# ================================================================ 精确 Fraction 区间
def iv(a, b=None):
    if b is None: b = a
    a, b = Fr(a), Fr(b)
    return (a, b) if a <= b else (b, a)


def iv_add(a, b): return (a[0] + b[0], a[1] + b[1])
def iv_neg(a): return (-a[1], -a[0])
def iv_sub(a, b): return iv_add(a, iv_neg(b))
def iv_mul(a, b):
    xs = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return (min(xs), max(xs))
def iv_div(a, b):
    if b[0] <= 0 <= b[1]:
        raise ZeroDivisionError("interval divisor contains 0")
    xs = [a[0] / b[0], a[0] / b[1], a[1] / b[0], a[1] / b[1]]
    return (min(xs), max(xs))
def iv_contains0(a): return a[0] <= 0 <= a[1]
def iv_width(a): return a[1] - a[0]
def iv_mid(a): return (a[0] + a[1]) / 2


def iv_poly_eval(p, x):
    acc = iv(0)
    for c in reversed(p):
        acc = iv_add(iv_mul(acc, x), iv(Fr(c)))
    return acc


def iv_sqrt(x):
    """√x 的精确包含区间（x≥0）；返回 (lo,hi)：lo²≤x₀ 且 hi²≥x₁。"""
    if x[0] < 0:
        raise ValueError("sqrt of negative interval")
    lo, hi = Fr(0), Fr(1)
    while hi * hi < x[1]:
        hi = hi * 2
    for _ in range(140):
        mid = (lo + hi) / 2
        if mid * mid < x[0]:
            lo = mid
        else:
            hi = mid
        if hi - lo < Fr(1, 10 ** 30):
            break
    while lo * lo > x[0]:
        lo = lo / 2
    while hi * hi < x[1]:
        hi = hi * 2
    return (lo, hi)


# ================================================================ Krawczyk（3×3，精确 Fraction 区间）
def _imat3(M):
    def det3(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    D = det3(M)
    if D == 0:
        return None
    inv = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            minor = [[M[r][c] for c in range(3) if c != i] for r in range(3) if r != j]
            d2 = (minor[0][0] * (minor[1][1] * minor[2][2] - minor[1][2] * minor[2][1])
                  - minor[0][1] * (minor[1][0] * minor[2][2] - minor[1][2] * minor[2][0])
                  + minor[0][2] * (minor[1][0] * minor[2][1] - minor[1][1] * minor[2][0]))
            inv[i][j] = ((-1) ** (i + j)) * d2 / D
    return inv


def _bisect3(box):
    w = [iv_width(b) for b in box]
    k = max(range(3), key=lambda i: w[i])
    m = iv_mid(box[k])
    b1 = list(box); b2 = list(box)
    b1[k] = (box[k][0], m); b2[k] = (m, box[k][1])
    return tuple(b1), tuple(b2)


def krawczyk_unique(Fs, JB, box, max_iter=400):
    """对 3 方程组：Fs[i](点)→Fr（精确），JB(盒)→3×3 区间矩阵。
    若 Krawczyk 盒 K(B) ⊆ int(B) 则证明 B 内恰有一个解（存在+唯一）。
    返回 (status, data)：
      status='unique' → data=box（含唯一解）
      status='none'   → data=None（B 内无解：某方程区间值严格不含 0）
      status='split'  → 继续（返回两个子盒）
      status='unresolved' → 预算耗尽（fail-closed）"""
    stack = [tuple(iv(b) for b in box)]
    for _ in range(max_iter):
        if not stack:
            return 'none', None
        B = stack.pop()
        # 快速排除：任一方程区间值严格不含 0
        excl = False
        for f in Fs:
            v = f(B) if _takes_box(f) else None
            if v is not None:
                if not iv_contains0(v):
                    excl = True; break
        if excl:
            continue
        y0 = tuple(iv_mid(b) for b in B)
        F0 = [Fs[i]((y0,)) if _takes_point_tuple(Fs[i]) else Fs[i](y0) for i in range(3)]
        J0 = JB(y0)
        Y = _imat3(J0)
        if Y is None:
            b1, b2 = _bisect3(B)
            stack.extend([b1, b2]); continue
        YF = [sum(Y[i][j] * F0[j] for j in range(3)) for i in range(3)]
        JBv = JB(B)
        K = []
        for i in range(3):
            base = iv(-YF[i])
            acc = iv(0)
            for j in range(3):
                d = iv_sub(B[j], iv(y0[j]))
                acc = iv_add(acc, iv_mul(E_ij(Y, JBv, i, j), d))
            K.append(iv_add(base, acc))
        if all(K[i][0] > B[i][0] and K[i][1] < B[i][1] for i in range(3)):
            return 'unique', B
        if any(not iv_contains0(K[i]) for i in range(3)):
            continue
        b1, b2 = _bisect3(B)
        stack.extend([b1, b2])
    return 'unresolved', None


def E_ij(Y, JBv, i, j):
    acc = iv(1 if i == j else 0)
    for k in range(3):
        acc = iv_sub(acc, iv_mul(iv(Y[i][k]), JBv[k][j]))
    return acc


def _takes_box(f):
    return getattr(f, "_takes_box", False)


def _takes_point_tuple(f):
    return getattr(f, "_point_tuple", False)


# ================================================================ 特征二次候选值精确符号
def charquad_signs_at_root(S_poly, P_poly, root_iv, delta2):
    """候选值 t_{1,2} = (S ∓ √D)/2，D = S²−4P ≥ 0，在 P_sf 的孤立根 u*∈root_iv 处。
    全部经 Sturm–Tarski 在根处精确判号（无 epsilon）。
    返回 dict(E_sign,G_sign,D_sign,min_le,min_eq)：
      min_le：min(t1,t2) ≤ δ²（True/False/None=无法判定）
      min_eq：min(t1,t2) = δ² 精确 tie（布尔）"""
    l, r = root_iv
    D = trim(poly_sub(poly_mul(S_poly, S_poly), poly_scale(poly_mul(P_poly, P_poly), 4)))
    chainD = sturm_chain(D)
    dsign = sign_at_isolated_root(D, chainD, Fr(l), Fr(r))
    E = trim(poly_sub(S_poly, [Fr(2 * delta2)]))
    chainE = sturm_chain(E)
    e_sign = sign_at_isolated_root(E, chainE, Fr(l), Fr(r))
    G = trim(poly_sub(D, poly_mul(E, E)))
    chainG = sturm_chain(G)
    g_sign = sign_at_isolated_root(G, chainG, Fr(l), Fr(r))
    min_le, min_eq = None, False
    if dsign is not None and dsign >= 0 and e_sign is not None:
        if e_sign < 0:
            min_le = True                      # S−2δ²<0 ≤ √D
        elif e_sign == 0:
            min_le = True                      # S=2δ²，min=−√D/2≤0≤δ²
            if delta2 == 0 and dsign == 0:
                min_eq = True                  # min=0=δ²（仅 δ=0 且 D=0）
        else:                                  # e_sign>0：需比较 D 与 (S−2δ²)²
            if g_sign is None:
                min_le = None
            elif g_sign >= 0:
                min_le = True
                min_eq = (g_sign == 0)         # √D = S−2δ² ⇒ min=δ² 精确 tie
            else:
                min_le = False
    return dict(D_sign=dsign, E_sign=e_sign, G_sign=g_sign,
                min_le=min_le, min_eq=min_eq)


# ================================================================ 圆上驻点值的精确符号
def circle_min_cmp(m, uvec, vvec, h2, p, delta2):
    """折痕环（球-球交圆）上的最小距离平方 vs δ² 的精确符号。
    q(θ)=m+h(u·cosθ+v·sinθ)；d²(θ)=C+2h(α cosθ+β sinθ)，
    C=||m−p||²+h²，α=(m−p)·u，β=(m−p)·v ∈ ℚ。
    驻点值 C ± 2h√s，s=α²+β²；min=C−2h√s。
    返回 (cmp ∈ {−1,0,+1}, detail)。纯有理判定（比较 X² 与 4h²s + X 的符号）。"""
    pm = [Fr(p[i]) - Fr(m[i]) for i in range(3)]
    C = sum(x * x for x in pm) + h2
    alpha = sum(pm[i] * Fr(uvec[i]) for i in range(3))
    beta = sum(pm[i] * Fr(vvec[i]) for i in range(3))
    s = alpha * alpha + beta * beta
    X = C - Fr(delta2)
    detail = dict(C=str(C), s=str(s), X=str(X))
    if s == 0:
        c = 0 if X == 0 else (-1 if X < 0 else 1)
        return c, detail
    if X <= 0:
        # min = X − 2h√s < X ≤ 0 ≤ δ²；若 X=0 则 min<0≤δ²（δ²≥0）→ cmp=−1
        # 但 δ²=0 且 X=0：min = −2h√s < 0 = δ² → 仍 −1
        return -1, detail
    lhs = X * X
    rhs = 4 * h2 * s
    if lhs > rhs: return 1, detail
    if lhs == rhs: return 0, detail
    return -1, detail
