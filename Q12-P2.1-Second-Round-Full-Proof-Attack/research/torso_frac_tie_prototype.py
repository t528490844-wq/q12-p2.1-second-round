# -*- coding: utf-8 -*-
"""torso_frac_tie_prototype.py — GAP-CPLX-05/06 分式段原型闭环（-03 轮，结构化重写版 v2）。

路线（-03 实测决策 + v2 闭式语义修正）：
  * -02/初版的 Res_t(E1,C) 巨型 ℚ-结式（deg 242/466，系数爆炸）1800s 不可行；
  * 展开多项式的区间 Horner 在 u-分母 10^40 下位数爆炸——本版结构化区间求值：
    按表达式树（R, A, N, An, DAn 等小系数中间量）做精确区间运算，每框 ~40 次小区间乘法。
  * 【v2 修正】驻点条件 = -02 AN-形 E1（与 vendor/torso_exact.py build_E1_frac 逐项一致）：
      E1 = px^2 A^2 (D2A-N)^2 + pz^2 D2 A^2 (A-N)^2 - R^2 (A-N)^2 (D2A-N)^2，
      (A,N) = (R*S', (py-y)*yt*(p/q)/rc*u^(p-q))，kappa=N/A 为基椭圆乘子。
    闭式 d^2 = px^2 N^2/An^2 + pz^2 N^2/DAn^2 + (y-py)^2 只在 E1(t)=0 的驻点 t 处等于
    真实距离——任意 t 处 kappa=N/A 不是 theta-极小化乘子（后者满足四次方程，无有理闭式）。
    初版"闭式 vs theta-扫描@任意t"自检与 "E1_curve = Nd/Dd 沿曲线导数" 路线均因此前提
    错误而废弃（本轮发现并修正，见 results JSON 的 correction_v2 记录）。
  * 内壳缩放（-02 约定，本轮独立推导证明等价）：c 属于 {1, 93/100}，r0->c*r0, rc->c*rc 后
    复用 c=1 公式；统一式 E1_c = c^2 px^2 A^2 (c^2 D2 A - N)^2 + c^2 D2 pz^2 A^2 (c^2 A - N)^2
    - R^2 (c^2 A - N)^2 (c^2 D2 A - N)^2 与缩放式零集相同（仅差正常数因子），
    闭式足点 x=px/(1-kappa~), z=pz*D2/(D2-kappa~) 逐项相等。
  * 候选生成：t 上 1D 区间细分（排除法可靠）+ 区间牛顿（N 包含于框内部 推出 唯一根）。
  * 候选符号（对 delta^2）：G = Nd - delta^2*Dd（仅在 E1 根处有效）：
      精确有理路径 / 区间路径 / 宽度->0 仍含 0 -> UNRESOLVED（fail-closed，如实计数）/
      Dd 框含 0（kappa 属于 {1, D2} 退化）-> degenerate_dd。
  * 度数证书（模素数）：Res_t(E1, C) mod p 求值-插值精确计算，剥离 u^k*R^m 后次数对照
    -02 记录（deg 242/466；剥离后 180/340；伪因子 u^8/u^24 与 R(u)^6）；3 素数一致。
  * 自检（v2）：(S1) E1 浮点根处 闭式 == 直接三维重构足点距离（theta=atan2(z/D,x) 代回），
    椭圆方程残差 x^2/R^2 + z^2/(D^2 R^2) - 1 约为 0；(S2) 全局极小：
    min(E1 根闭式, 端点环 theta-细化) == 2D 暴力扫描 + 交替黄金分割细化。
  * 电池（全有理查询点，接缝锚定 Pythagorean theta=(3/5,4/5)）：
      - w-族（patch 侧）：w 属于 {delta/4, 43/1000, 1/10}，认证符号必须等于细化数值
        oracle 符号（不硬编码期望）；
      - 精确 tie：w=delta 远侧（正上方）⟹ min=delta^2 精确，cmp=0
        （接缝层精确 0 + 内点全严格远 + 两接缝环全层）；
      - 近 tie：w=delta∓eta, eta=10^-30 远侧 ⟹ 精确有理接缝层判 ±1（浮点 oracle 无法
        分辨，结论由精确算术承担——此即比较器精度证明点）；
      - 一般点 (2/5,1/2,1/25) 双壳全管线。
    分式段内点代数精确 tie 不可有理构造（S(t)=完全 p 次幂为超椭圆条件，亏格>0），
    内点代数 tie 一律 UNRESOLVED fail-closed 如实计数。
  * 接缝层精确比较器：-02 q12_exact_prototype._ellipse_circle_cmp 程序化原样提取复用
    （tau=tan(theta/2) 有理参数化 + em.isolate_real_roots 精确根隔离 + Sturm 符号）。

全部精确有理运算，无 epsilon、无 fround、无未证 tie。
输出：results/torso-frac-tie-results.json。
"""
import io, json, os, sys, math
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xcore as xc
import exact_math as em
import torso_exact as te
# 区间算术：ivfast（有界精度 dyadic、逐运算向外舍入、可靠包封；见 ivfast.py 头注）
from ivfast import iv, iv_add, iv_sub, iv_mul, iv_div, iv_contains0, iv_width, iv_mid

sys.set_int_max_str_digits(0)

F = Fr
DELTA_DEC = F(4330127018922193, 10 ** 18)
DELTA2 = DELTA_DEC ** 2
D2 = F(961, 2500)
D = F(31, 50)  # z 半轴比（曲面 z = D*R*sin(theta)）

SEG2 = dict(seg=2, y0=F(9, 50), yt=F(4, 25), r0=F(17, 100), rc=F(27, 500), p=10, q=9)
SEG5 = dict(seg=5, y0=F(-3, 10), yt=F(9, 50), r0=F(17, 200), rc=F(73, 1000), p=20, q=17)

BT = F(1, 10 ** 12)
WMIN = F(1, 10 ** 13)


# ---------------------------------------------------------------- b-多项式（证书/互证用）
def build_frac_system(seg, px, py, pz):
    t = xc.b_v(); u = xc.b_u()
    S = te.b_mul(te.b_mul(t, t), te.b_sub(te.b_const(3), te.b_scale(t, 2)))
    y = xc.b_add(xc.b_const(seg["y0"]), xc.b_scale(t, seg["yt"]))
    p_, q_ = seg["p"], seg["q"]
    R = xc.b_add(xc.b_const(seg["r0"]), xc.b_scale(xc.b_pow_u(u, q_), seg["rc"]))
    dS = xc.b_sub(xc.b_scale(t, 6), xc.b_scale(xc.b_mul(t, t), 6))
    A = xc.b_mul(R, dS)
    coeff = seg["yt"] * F(p_, q_) / seg["rc"]
    N = xc.b_mul(xc.b_scale(xc.b_sub(xc.b_const(py), y), coeff), xc.b_pow_u(u, p_ - q_))
    D2A = xc.b_scale(A, D2)
    T1 = xc.b_scale(xc.b_mul(xc.b_mul(A, A), xc.b_mul(xc.b_sub(D2A, N), xc.b_sub(D2A, N))), px * px)
    T2 = xc.b_scale(xc.b_mul(xc.b_mul(A, A), xc.b_mul(xc.b_sub(A, N), xc.b_sub(A, N))), pz * pz * D2)
    T3 = xc.b_mul(xc.b_mul(R, R), xc.b_mul(xc.b_mul(xc.b_sub(A, N), xc.b_sub(A, N)),
                                            xc.b_mul(xc.b_sub(D2A, N), xc.b_sub(D2A, N))))
    E1 = xc.b_trim(xc.b_sub(xc.b_add(T1, T2), T3))
    C = xc.b_trim(xc.b_sub(S, xc.b_pow_u(u, p_)))
    An = xc.b_sub(A, N); DAn = xc.b_sub(D2A, N)
    den = xc.b_mul(xc.b_mul(An, An), xc.b_mul(DAn, DAn))
    n1 = xc.b_scale(xc.b_mul(xc.b_mul(N, N), xc.b_mul(DAn, DAn)), px * px)
    ymy = xc.b_sub(y, xc.b_const(py))
    n2 = xc.b_mul(xc.b_mul(ymy, ymy), xc.b_mul(xc.b_mul(An, An), xc.b_mul(DAn, DAn)))
    n3 = xc.b_scale(xc.b_mul(xc.b_mul(N, N), xc.b_mul(An, An)), pz * pz)
    Nd = xc.b_trim(xc.b_add(xc.b_add(n1, n2), n3))
    return E1, C, Nd, den


def S_of(t):
    return F(3) * t * t - F(2) * t * t * t


def _an_point_exact(seg, px, py, pz, t0, u0):
    """候选点 (t0,u0) 的精确有理 (R, y, A, N, An, DAn)。"""
    R = seg["r0"] + seg["rc"] * (F(u0) ** seg["q"])
    y = seg["y0"] + seg["yt"] * F(t0)
    Sd = 6 * F(t0) - 6 * F(t0) ** 2
    A = R * Sd
    N = (F(py) - y) * seg["yt"] * F(seg["p"], seg["q"]) / seg["rc"] \
        * (F(u0) ** (seg["p"] - seg["q"]))
    An = A - N
    DAn = F(D2) * A - N
    return R, y, A, N, An, DAn


def _E1_point_exact_u(seg, px, py, pz, t0, u0):
    R, y, A, N, An, DAn = _an_point_exact(seg, px, py, pz, t0, u0)
    return (F(px) ** 2 * A * A * DAn * DAn + F(pz) ** 2 * D2 * A * A * An * An
            - R * R * An * An * DAn * DAn)


def _E1_point_exact(seg, px, py, pz, t_end):
    return _E1_point_exact_u(seg, px, py, pz, t_end, F(0) if t_end == 0 else F(1))


def _G_point_exact_frac(seg, px, py, pz, t0, u0, delta2):
    """候选点精确有理 G=Nd-delta^2*Dd 的符号；An/DAn 为 0 返回 None（退化，上层处理）。"""
    R, y, A, N, An, DAn = _an_point_exact(seg, px, py, pz, t0, u0)
    if An == 0 or DAn == 0:
        return None
    Nd = (F(px) ** 2 * N * N * DAn * DAn + (y - F(py)) ** 2 * An * An * DAn * DAn
          + F(pz) ** 2 * N * N * An * An)
    G = Nd - F(delta2) * An * An * DAn * DAn
    return 0 if G == 0 else (1 if G > 0 else -1)



# b-布局（torso_exact 约定）：A[j] = t^j 的 u-多项式系数（升幂）
def b_deriv_t(A):
    if len(A) <= 1:
        return [[F(0)]]
    return [em.poly_scale(A[j], F(j)) for j in range(1, len(A))]


def b_deriv_u(A):
    return [em.poly_deriv(row) for row in A]


def biv_eval_interval(A, u_iv, t_iv):
    """A(u,t)=Σ_j t^j·A_j(u) 的区间值：Horner 于 t，行（u-多项式）于 u。"""
    acc = iv(0)
    for j in range(len(A) - 1, -1, -1):
        acc = iv_add(iv_mul(acc, t_iv), xc.iv_poly_eval(em.trim(A[j]), u_iv))
    return acc


def biv_at_point(A, u0, t0):
    return biv_eval_interval(A, iv(u0, u0), iv(t0, t0))[0]


def b_is_zero(A):
    return all(em.is_zero(em.trim(r)) for r in A)


def _int_pth_root_floor(num, p_, hi_lim):
    """最大整数 A ≤ hi_lim 使 A^p ≤ num（精确整数 p 次根下取整，二分实现）。"""
    lo, hi = 0, hi_lim
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** p_ <= num:
            lo = mid
        else:
            hi = mid - 1
    return lo


def u_bounds_for_S(sv, p_, k=40):
    """sv ≥ 0 的有理 p 次根区间 [a,b]：a^p ≤ sv ≤ b^p；sv∈{0,1} 或完全 p 次幂时
    退化为单点（精确有理 u）。宽度约 10^-k。
    （v3 修正：原实现在浮点估计后做线性递减修正，k≥26 时修正量 ~10^(k-16) 导致
    每次数小时级循环——历史 170s+ 超时的根因；现改为精确整数 p 次根 + 二分，
    对数复杂度，与 k 无关，且结果恰为下取整（严格可靠）。）"""
    if sv == 0:
        return iv(F(0), F(0))
    if sv == 1:
        return iv(F(1), F(1))
    n, d = sv.numerator, sv.denominator
    # A = floor((n/d)^(1/p) * 10^k) = floor((n * 10^(k p) / d)^(1/p))
    num = n * (10 ** (k * p_))
    hi_lim = 10 ** k
    # 先压缩上界：A ≤ (num)^(1/p) ≤ 10^k；用倍增找紧上界可再省，k≤40 直接二分已足够
    A = _int_pth_root_floor(num // d, p_, hi_lim)
    # num//d 的下取整可能使 A 偏小 1 以内；用精确式校正一次
    if (A + 1) ** p_ * d <= num:
        A += 1
    while A > 0 and A ** p_ * d > num:
        A -= 1
    return iv(F(A, 10 ** k), F(A + 1, 10 ** k))


def u_iv_for_t(t_iv, seg):
    """u(t)=S(t)^{1/p} 于 t∈t_iv 的包含区间；精度自适应于 t 框宽。"""
    p_ = seg["p"]
    w = t_iv[1] - t_iv[0]
    digits = 0
    ww = w
    while ww < 1 and digits < 60:
        ww *= 10
        digits += 1
    k = max(12, min(32, digits + 6))
    bl = u_bounds_for_S(S_of(t_iv[0]), p_, k=k)
    bh = u_bounds_for_S(S_of(t_iv[1]), p_, k=k)
    return iv(bl[0], bh[1])


def u_iv_at_point(t0, seg):
    return u_bounds_for_S(S_of(t0), seg["p"], k=36)


def Sprime_iv(t_iv):
    lo, hi = t_iv
    a, b = 6 * lo - 6 * lo * lo, 6 * hi - 6 * hi * hi
    flo, fhi = min(a, b), max(a, b)
    if lo <= F(1, 2) <= hi:
        fhi = max(fhi, F(3, 2))
    return iv(flo, fhi)  # iv() 将端点规范化到 dyadic 2^BITS


# ---------------------------------------------------------------- 自检（v2）
D_FL = float(D2)      # D^2（E1/闭式/椭圆方程用）
D_SQ = float(F(31, 50))  # D 本身（曲面参数化 z = D*R*sin(theta) 用）


def _scaled_seg(seg, c):
    s = dict(seg)
    s["r0"] = seg["r0"] * c
    s["rc"] = seg["rc"] * c
    return s


def _surf_pt(seg, t):
    """浮点曲面一阶量（自检/旁证专用，非证书）。"""
    S = t * t * (3.0 - 2.0 * t)
    u = S ** (1.0 / seg["p"])
    R = float(seg["r0"]) + float(seg["rc"]) * (u ** seg["q"])
    y = float(seg["y0"]) + float(seg["yt"]) * t
    return u, R, y


def _phi_numeric_roots(seg, px, py, pz, ngrid=4000, refine=90):
    """phi(t)=E1(t,u(t)) 的浮点根（自检/旁证专用，非证书；可能漏切根）。"""
    pxf, pyf, pzf = float(px), float(py), float(pz)
    r0f, rcf = float(seg["r0"]), float(seg["rc"])
    y0f, ytf = float(seg["y0"]), float(seg["yt"])
    pf, qf = seg["p"], seg["q"]
    coefff = ytf * (pf / float(qf)) / rcf

    def phi(t):
        S = t * t * (3.0 - 2.0 * t)
        u = S ** (1.0 / pf)
        R = r0f + rcf * (u ** qf)
        y = y0f + ytf * t
        A = R * (6.0 * t - 6.0 * t * t)
        N = (pyf - y) * coefff * (u ** (pf - qf))
        return (pxf * pxf * A * A * (D_FL * A - N) ** 2
                + pzf * pzf * D_FL * A * A * (A - N) ** 2
                - R * R * (A - N) ** 2 * (D_FL * A - N) ** 2)

    ts = [(k + 0.5) / ngrid for k in range(ngrid)]
    vals = [phi(t) for t in ts]
    roots = []
    for k in range(ngrid - 1):
        v1, v2 = vals[k], vals[k + 1]
        if v1 == 0.0:
            roots.append(ts[k])
            continue
        if v1 * v2 < 0.0:
            a, b, fa = ts[k], ts[k + 1], v1
            for _ in range(refine):
                m = 0.5 * (a + b)
                fm = phi(m)
                if fm == 0.0:
                    a = b = m
                    break
                if fa * fm < 0.0:
                    b = m
                else:
                    a, fa = m, fm
            roots.append(0.5 * (a + b))
    return roots


def _closed_eval(seg, t0, pxf, pyf, pzf):
    """E1 根 t0 处闭式量：(closed_d2, x, z, y, R, kappa, 椭圆残差)。"""
    u, R, y = _surf_pt(seg, t0)
    Sd = 6.0 * t0 - 6.0 * t0 * t0
    A = R * Sd
    N = (pyf - y) * float(seg["yt"]) * (float(seg["p"]) / seg["q"]) / float(seg["rc"]) \
        * (u ** (seg["p"] - seg["q"]))
    kap = N / A
    d1 = 1.0 - kap
    d2v = D_FL - kap
    x = pxf / d1
    z = pzf * D_FL / d2v
    closed = (x - pxf) ** 2 + (y - pyf) ** 2 + (z - pzf) ** 2
    ell = x * x / (R * R) + z * z / (D_FL * R * R) - 1.0
    return closed, x, z, y, R, kap, ell


def closedform_root_selfcheck(seg0, px, py, pz, c=F(1), ngrid=4000):
    """S1：每个 E1 浮点根处 闭式==直接三维重构足点 且 椭圆残差约为 0。"""
    seg = _scaled_seg(seg0, c)
    pxf, pyf, pzf = float(px), float(py), float(pz)
    roots = _phi_numeric_roots(seg, px, py, pz, ngrid=ngrid)
    rows = []
    mx_dir = mx_ell = 0.0
    for t0 in roots:
        closed, x, z, y, R, kap, ell = _closed_eval(seg, t0, pxf, pyf, pzf)
        th = math.atan2(z / D_SQ, x)
        direct = (R * math.cos(th) - pxf) ** 2 \
            + (D_SQ * R * math.sin(th) - pzf) ** 2 + (y - pyf) ** 2
        rel = abs(closed - direct) / max(1e-30, abs(closed))
        rows.append(dict(t=t0, closed=closed, direct=direct, kappa=kap,
                         ell_residual=ell, rel_direct=rel))
        mx_dir = max(mx_dir, rel)
        mx_ell = max(mx_ell, abs(ell))
    ok = mx_dir < 1e-7 and mx_ell < 1e-6
    return dict(n_roots=len(roots), roots=rows, max_rel_direct=mx_dir,
                max_abs_ell_residual=mx_ell, ok=ok, vacuous=(len(roots) == 0),
                note="闭式仅在 E1 根处有效（v2 语义修正）；n_roots=0 为该查询点无内点驻点"
                     "（vacuous 通过，全局极小归端点环，由 S2 覆盖）；初版 theta-扫描@任意t 自检已废弃")


def _f_seg(seg, pxf, pyf, pzf):
    def f(t, th):
        u, R, y = _surf_pt(seg, t)
        return (R * math.cos(th) - pxf) ** 2 \
            + (D_SQ * R * math.sin(th) - pzf) ** 2 + (y - pyf) ** 2
    return f


def _golden_1d(g, a, b, iters=34):
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    x1 = b - gr * (b - a)
    x2 = a + gr * (b - a)
    f1, f2 = g(x1), g(x2)
    for _ in range(iters):
        if f1 < f2:
            b = x2
            x2, f2 = x1, f1
            x1 = b - gr * (b - a)
            f1 = g(x1)
        else:
            a = x1
            x1, f1 = x2, f2
            x2 = a + gr * (b - a)
            f2 = g(x2)
    return 0.5 * (a + b)


def _refine_min(f, t0, th0, dt=3e-3, dth=1.2e-2, rounds=24):
    a_th, b_th = th0 - dth, th0 + dth
    a_t, b_t = max(1e-9, t0 - dt), min(1.0 - 1e-9, t0 + dt)
    for _ in range(rounds):
        th0 = _golden_1d(lambda th: f(t0, th), a_th, b_th)
        ls = 0.4 * (b_th - a_th) + 1e-15
        a_th, b_th = th0 - ls, th0 + ls
        t0 = _golden_1d(lambda t: f(t, th0), a_t, b_t)
        ls = 0.4 * (b_t - a_t) + 1e-15
        a_t, b_t = max(1e-9, t0 - ls), min(1.0 - 1e-9, t0 + ls)
    return t0, th0, f(t0, th0)


def _refine_theta(g, th0, dth=1.2e-2, rounds=3):
    a, b = th0 - dth, th0 + dth
    for _ in range(rounds):
        th0 = _golden_1d(g, a, b)
        ls = 0.4 * (b - a) + 1e-15
        a, b = th0 - ls, th0 + ls
    return th0


def global_min_selfcheck(seg0, px, py, pz, c=F(1), nt=600, ntheta=2048):
    """S2：min(E1 根闭式, 端点环 theta-细化) == 2D 暴力扫描 + 交替细化的全局极小。"""
    seg = _scaled_seg(seg0, c)
    pxf, pyf, pzf = float(px), float(py), float(pz)
    f = _f_seg(seg, pxf, pyf, pzf)
    best = None
    arg = None
    step = 2.0 * math.pi / ntheta
    for i in range(nt + 1):
        t = min(max(i / nt, 1e-9), 1.0 - 1e-9)
        u, R, y = _surf_pt(seg, t)
        cth, sth = 1.0, 0.0
        for k in range(ntheta):
            v = (R * cth - pxf) ** 2 + (D_SQ * R * sth - pzf) ** 2 + (y - pyf) ** 2
            if best is None or v < best:
                best, arg = v, (t, k)
            cth, sth = cth * math.cos(step) - sth * math.sin(step), \
                sth * math.cos(step) + cth * math.sin(step)
    t_r, k_r = arg
    th_r = step * k_r
    t_f, th_f, best_ref = _refine_min(f, t_r, th_r)
    roots = _phi_numeric_roots(seg, px, py, pz, ngrid=4000)
    cand_min = None
    cand_src = None
    for t0 in roots:
        closed, x, z, y, R, kap, ell = _closed_eval(seg, t0, pxf, pyf, pzf)
        if cand_min is None or closed < cand_min:
            cand_min, cand_src = closed, ("E1_root", t0)
    for tb, ub in ((0.0, 0.0), (1.0, 1.0)):
        R = float(seg["r0"]) + float(seg["rc"]) * (ub ** seg["q"])
        y = float(seg["y0"]) + float(seg["yt"]) * tb

        def g(th, R=R, y=y):
            return (R * math.cos(th) - pxf) ** 2 \
                + (D_SQ * R * math.sin(th) - pzf) ** 2 + (y - pyf) ** 2
        bl = None
        barg = 0
        for k in range(ntheta):
            v = g(step * k)
            if bl is None or v < bl:
                bl, barg = v, k
        th_e = _refine_theta(g, step * barg)
        v_e = min(g(th_e), bl)
        if cand_min is None or v_e < cand_min:
            cand_min, cand_src = v_e, ("endpoint", tb)
    rel = abs(cand_min - best_ref) / max(1e-30, best_ref)
    thr = 1e-4 if best_ref < 1e-3 else 1e-6
    return dict(brute_min=best, refined_min=best_ref, cand_min=cand_min,
                cand_source=str(cand_src), rel_diff=rel, threshold=thr,
                n_roots=len(roots), ok=(rel < thr))


# ---------------------------------------------------------------- 结构化区间求值（热路径）
def _iv_scale(a, s):
    return (a[0] * s, a[1] * s)


def _iv_sq(a):
    return iv_mul(a, a)


def base_ctx(seg, px, py, pz, t_iv, u_iv):
    """结构中间量在 (t_iv, u_iv) 上的精确区间。"""
    yt = seg["yt"]; p_, q_ = seg["p"], seg["q"]
    coeff = yt * F(p_, q_) / seg["rc"]
    dS = Sprime_iv(t_iv)
    y = iv(seg["y0"] + yt * t_iv[0], seg["y0"] + yt * t_iv[1])
    R = iv(seg["r0"] + seg["rc"] * u_iv[0] ** q_, seg["r0"] + seg["rc"] * u_iv[1] ** q_)
    A = iv_mul(R, dS)
    pymy = iv(py - y[1], py - y[0])
    N = _iv_scale(iv_mul(pymy, iv(u_iv[0] ** (p_ - q_), u_iv[1] ** (p_ - q_))), coeff)
    An = iv_sub(A, N)
    DAn = iv_sub(_iv_scale(A, D2), N)
    ymy = iv_sub(y, iv(py))
    return dict(dS=dS, y=y, R=R, A=A, N=N, pymy=pymy, An=An, DAn=DAn, ymy=ymy,
                px=px, py=py, pz=pz, _t_iv=t_iv, _u_iv=u_iv)


def dctx_t(ctx, seg):
    lo, hi = ctx["_t_iv"]; u_iv = ctx["_u_iv"]
    p_, q_ = seg["p"], seg["q"]
    coeff = seg["yt"] * F(p_, q_) / seg["rc"]
    dS2 = iv(6 - 12 * hi, 6 - 12 * lo)                       # (S')' = 6−12t 递减
    A_p = iv_mul(ctx["R"], dS2)
    N_p = _iv_scale(iv(u_iv[0] ** (p_ - q_), u_iv[1] ** (p_ - q_)), -coeff * seg["yt"])
    An_p = iv_sub(A_p, N_p)
    DAn_p = iv_sub(_iv_scale(A_p, D2), N_p)
    return dict(A_p=A_p, N_p=N_p, An_p=An_p, DAn_p=DAn_p)


def dctx_u(ctx, seg):
    p_, q_ = seg["p"], seg["q"]
    coeff = seg["yt"] * F(p_, q_) / seg["rc"]
    u_iv = ctx["_u_iv"]
    R_u = _iv_scale(iv(u_iv[0] ** (q_ - 1), u_iv[1] ** (q_ - 1)), seg["rc"] * q_)
    pw = p_ - q_ - 1
    base = iv(u_iv[0] ** pw, u_iv[1] ** pw) if pw >= 0 else iv(1, 1)
    N_u = _iv_scale(iv_mul(ctx["pymy"], base), coeff * (p_ - q_))
    A_u = iv_mul(ctx["dS"], R_u)
    An_u = iv_sub(A_u, N_u)
    DAn_u = iv_sub(_iv_scale(A_u, D2), N_u)
    return dict(R_u=R_u, N_u=N_u, A_u=A_u, An_u=An_u, DAn_u=DAn_u)


def ev_E1(ctx):
    A, N, An, DAn, R = ctx["A"], ctx["N"], ctx["An"], ctx["DAn"], ctx["R"]
    t1 = _iv_scale(iv_mul(_iv_sq(A), _iv_sq(DAn)), ctx["px"] ** 2)
    t2 = _iv_scale(iv_mul(_iv_sq(A), _iv_sq(An)), ctx["pz"] ** 2 * D2)
    t3 = iv_mul(_iv_sq(R), iv_mul(_iv_sq(An), _iv_sq(DAn)))
    return iv_sub(iv_add(t1, t2), t3)


def ev_E1_t(ctx, d):
    A, N, An, DAn = ctx["A"], ctx["N"], ctx["An"], ctx["DAn"]
    A_p, N_p, An_p, DAn_p = d["A_p"], d["N_p"], d["An_p"], d["DAn_p"]
    t1 = _iv_scale(iv_add(iv_mul(iv_mul(iv(2), A), iv_mul(A_p, _iv_sq(DAn))),
                          iv_mul(_iv_sq(A), iv_mul(iv(2), iv_mul(DAn, DAn_p)))), ctx["px"] ** 2)
    t2 = _iv_scale(iv_add(iv_mul(iv_mul(iv(2), A), iv_mul(A_p, _iv_sq(An))),
                          iv_mul(_iv_sq(A), iv_mul(iv(2), iv_mul(An, An_p)))), ctx["pz"] ** 2 * D2)
    t3 = iv_mul(_iv_sq(ctx["R"]),
                iv_add(iv_mul(iv_mul(iv(2), iv_mul(An, An_p)), _iv_sq(DAn)),
                       iv_mul(_iv_sq(An), iv_mul(iv(2), iv_mul(DAn, DAn_p)))))
    return iv_sub(iv_add(t1, t2), t3)


def ev_E1_u(ctx, du):
    A, N, An, DAn, R = ctx["A"], ctx["N"], ctx["An"], ctx["DAn"], ctx["R"]
    R_u, N_u, A_u, An_u, DAn_u = du["R_u"], du["N_u"], du["A_u"], du["An_u"], du["DAn_u"]
    t1 = _iv_scale(iv_add(iv_mul(iv_mul(iv(2), A), iv_mul(A_u, _iv_sq(DAn))),
                          iv_mul(_iv_sq(A), iv_mul(iv(2), iv_mul(DAn, DAn_u)))), ctx["px"] ** 2)
    t2 = _iv_scale(iv_add(iv_mul(iv_mul(iv(2), A), iv_mul(A_u, _iv_sq(An))),
                          iv_mul(_iv_sq(A), iv_mul(iv(2), iv_mul(An, An_u)))), ctx["pz"] ** 2 * D2)
    t3a = iv_mul(iv_mul(iv(2), iv_mul(R, R_u)), iv_mul(_iv_sq(An), _iv_sq(DAn)))
    t3b = iv_mul(_iv_sq(R),
                 iv_add(iv_mul(iv_mul(iv(2), iv_mul(An, An_u)), _iv_sq(DAn)),
                        iv_mul(_iv_sq(An), iv_mul(iv(2), iv_mul(DAn, DAn_u)))))
    t3 = iv_add(t3a, t3b)
    return iv_sub(iv_add(t1, t2), t3)


def ev_Nd(ctx):
    """Nd = px²N²DAn² + ymy²An²DAn² + pz²N²An²（d²=Nd/Dd, Dd=An²DAn²）。"""
    N, An, DAn, ymy = ctx["N"], ctx["An"], ctx["DAn"], ctx["ymy"]
    n1 = _iv_scale(iv_mul(_iv_sq(N), _iv_sq(DAn)), ctx["px"] ** 2)
    n2 = iv_mul(_iv_sq(ymy), iv_mul(_iv_sq(An), _iv_sq(DAn)))
    n3 = _iv_scale(iv_mul(_iv_sq(N), _iv_sq(An)), ctx["pz"] ** 2)
    return iv_add(iv_add(n1, n2), n3)


def ev_Dd(ctx):
    return iv_mul(_iv_sq(ctx["An"]), _iv_sq(ctx["DAn"]))


def ev_G(ctx, delta2):
    return iv_sub(ev_Nd(ctx), _iv_scale(ev_Dd(ctx), delta2))


def phi_deriv_interval(seg, ctx):
    """dφ/dt = E1_t + E1_u·u'，u' = S'·u/(p·S)（区间精确）。"""
    lo, hi = ctx["_t_iv"]
    S_iv = iv(S_of(lo), S_of(hi))
    u_iv = ctx["_u_iv"]
    e1t = ev_E1_t(ctx, dctx_t(ctx, seg))
    e1u = ev_E1_u(ctx, dctx_u(ctx, seg))
    upd = iv_mul(ctx["dS"], iv_div(u_iv, iv_mul(iv(seg["p"]), S_iv)))
    return iv_add(e1t, iv_mul(e1u, upd))


# ---------------------------------------------------------------- 模素数度数证书
def _bpoly_mod_p(A, mod):
    rows = []
    for row in A:
        rr = []
        for c in row:
            den = c.denominator % mod
            if den == 0:
                return None
            rr.append(c.numerator % mod * pow(den, -1, mod) % mod)
        rows.append(rr)
    return rows


def _poly_mod_mul(a, b, mod):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            for j, cb in enumerate(b):
                out[i + j] = (out[i + j] + ca * cb) % mod
    return out


def _poly_mod_trim(a):
    while a and a[-1] == 0:
        a.pop()
    return a


def _poly_mod_divexact(a, b, mod):
    a = a[:]; db = len(b) - 1
    while db >= 0 and b[db] == 0:
        db -= 1
    inv = pow(b[db], -1, mod)
    q = [0] * max(1, len(a) - db)
    for i in range(len(a) - 1, db - 1, -1):
        c = a[i] * inv % mod
        if c:
            q[i - db] = c
            for j in range(db + 1):
                if b[j]:
                    a[i - db + j] = (a[i - db + j] - c * b[j]) % mod
    if any(a):
        return None
    return _poly_mod_trim(q)


def modular_resultant_certificate(E1, C, seg, mod):
    """Res_t(E1, C) mod p（求值-插值）；布局：行=t 幂、行内 u-多项式。"""
    E1 = xc.b_trim(E1); C = xc.b_trim(C)
    m = len(E1) - 1
    n = len(C) - 1
    du1 = max((em.deg(r) for r in E1), default=0)
    du2 = max((em.deg(r) for r in C), default=0)
    D = m * du2 + n * du1
    if D + 2 >= mod:
        return None
    E1m = _bpoly_mod_p(E1, mod)
    Cm = _bpoly_mod_p(C, mod)
    if E1m is None or Cm is None:
        return None

    def peval(row, u0):
        return sum(c * pow(u0, i, mod) for i, c in enumerate(row)) % mod

    def eval_at(u0):
        fv = [peval(row, u0) for row in E1m]
        gv = [peval(row, u0) for row in Cm]
        size = m + n
        M = [[0] * size for _ in range(size)]
        for i in range(n):
            for k2 in range(m + 1):
                M[i][i + k2] = fv[k2]
        for i in range(m):
            for k2 in range(n + 1):
                M[n + i][i + k2] = gv[k2]
        det = 1
        for col in range(size):
            piv = None
            for r in range(col, size):
                if M[r][col] % mod:
                    piv = r; break
            if piv is None:
                return 0
            if piv != col:
                M[col], M[piv] = M[piv], M[col]; det = -det
            det = det * M[col][col] % mod
            inv = pow(M[col][col], -1, mod)
            for r in range(col + 1, size):
                if M[r][col]:
                    fac = M[r][col] * inv % mod
                    for k3 in range(col, size):
                        M[r][k3] = (M[r][k3] - fac * M[col][k3]) % mod
        return det % mod

    vals = [eval_at(u0) for u0 in range(D + 1)]
    coeff = [0] * (D + 1)
    for i, vi in enumerate(vals):
        if vi == 0:
            continue
        num = [1]; den = 1
        for j in range(D + 1):
            if j == i:
                continue
            num = _poly_mod_mul(num, [(mod - j) % mod, 1], mod)
            den = den * (i - j) % mod
        w = vi * pow(den, -1, mod) % mod
        for k2, cv in enumerate(num):
            coeff[k2] = (coeff[k2] + w * cv) % mod
    R = _poly_mod_trim(coeff)
    deg = len(R) - 1
    k = 0
    while k < len(R) and R[k] == 0:
        k += 1
    R2 = R[k:] if k < len(R) else [0]
    r0m = seg["r0"].numerator % mod * pow(seg["r0"].denominator % mod, -1, mod) % mod
    rcm = seg["rc"].numerator % mod * pow(seg["rc"].denominator % mod, -1, mod) % mod
    Rpoly = [r0m] + [0] * (seg["q"] - 1) + [rcm]
    m2 = 0
    while True:
        qd = _poly_mod_divexact(R2, Rpoly, mod)
        if qd is None:
            break
        R2 = qd; m2 += 1
    deg_sf = (len(R2) - 1) if any(R2) else 0
    return dict(mod=mod, deg_resultant=deg, strip_u=k, strip_R=m2, deg_squarefree=deg_sf)


# ---------------------------------------------------------------- 1D 细分 + 区间牛顿 + 符号
def phi_roots_1d(seg, px, py, pz, delta2, max_iter=120000):
    """t∈(BT,1−BT) 上 φ(t)=E1(t,u(t)) 全部实根 + 每根 G 符号（结构化区间求值）。"""
    px, py, pz = F(px), F(py), F(pz)
    E1b, Cb, Ndb, Ddb = build_frac_system(seg, px, py, pz)   # 仅证书/次数信息用
    cands = []
    boundary = []
    for tb in (F(0), F(1)):
        v = _E1_point_exact(seg, px, py, pz, tb)
        if v == 0:
            # 端点处 S'=0 故 A=0，闭式 0/0 退化；仅 py=y_end 时触发，cmp 不伪造，
            # 接缝环候选由接缝层 _ellipse_circle_cmp 精确承担。
            boundary.append(dict(t=str(tb), u=("0" if tb == 0 else "1"), cmp=None,
                                 note="A=0 退化端点；接缝环候选归接缝层"))
    stack = [(BT, 1 - BT)]
    it = 0
    exhausted = False

    def ctx_at(lo, hi):
        t_iv = iv(lo, hi)
        return base_ctx(seg, px, py, pz, t_iv, u_iv_for_t(t_iv, seg))

    def newton_image(lo, hi):
        ctx = ctx_at(lo, hi)
        dv = phi_deriv_interval(seg, ctx)
        if iv_contains0(dv):
            return None
        midv = iv_mid(iv(lo, hi))
        um = u_iv_at_point(midv, seg)
        pm = ev_E1(base_ctx(seg, px, py, pz, iv(midv, midv), um))[0]
        return iv_sub(iv(midv), iv_div(iv(pm, pm), dv))

    def resolve_G(lo, hi):
        depth = 0
        while depth < 600:
            depth += 1
            ctx = ctx_at(lo, hi)
            ddv = ev_Dd(ctx)
            if ddv[0] <= 0 <= ddv[1]:
                return ("degenerate_dd", None, False, depth)
            gv = ev_G(ctx, delta2)
            if gv[0] > 0:
                return (1, False, False, depth)
            if gv[1] < 0:
                return (-1, False, False, depth)
            if hi - lo <= WMIN:
                return (None, True, False, depth)
            midv = iv_mid(iv(lo, hi))
            um = u_iv_at_point(midv, seg)
            if um[0] == um[1]:
                if _E1_point_exact_u(seg, px, py, pz, midv, um[0]) == 0:
                    g = _G_point_exact_frac(seg, px, py, pz, midv, um[0], delta2)
                    if g is None:
                        return ("degenerate_dd", None, True, depth)
                    return (g, True, True, depth)
            dv = phi_deriv_interval(seg, ctx)
            if not iv_contains0(dv):
                pm = ev_E1(base_ctx(seg, px, py, pz, iv(midv, midv), um))[0]
                N = iv_sub(iv(midv), iv_div(iv(pm, pm), dv))
                nl, nh = max(lo, N[0]), min(hi, N[1])
                if nh > nl and (nl, nh) != (lo, hi):
                    lo, hi = nl, nh
                    continue
            return ("split", None, False, depth)
        return (None, True, False, depth)

    while stack and it < max_iter:
        it += 1
        lo, hi = stack.pop()
        ctx = ctx_at(lo, hi)
        pv = ev_E1(ctx)
        if pv[0] > 0 or pv[1] < 0:
            continue
        midv = iv_mid(iv(lo, hi))
        um = u_iv_at_point(midv, seg)
        if um[0] == um[1] and _E1_point_exact_u(seg, px, py, pz, midv, um[0]) == 0:
            N = newton_image(lo, hi)
            if N is not None and N[0] > lo and N[1] < hi:
                g = _G_point_exact_frac(seg, px, py, pz, midv, um[0], delta2)
                if g is None:
                    cands.append(dict(kind="degenerate_dd", t=str(midv), u=str(um[0]),
                                      cmp=None, exact=True))
                else:
                    cands.append(dict(kind="exact_rational", t=str(midv), u=str(um[0]),
                                      cmp=g, exact=True))
                continue
            stack.append((lo, midv)); stack.append((midv, hi))
            continue
        N = newton_image(lo, hi)
        if N is not None and N[0] > lo and N[1] < hi:
            # 存在性证书：E1 在 N 两端点的区间点值严格异号（各自排除 0）⟹ IVT 根存在。
            # （N 包含于框内部只证唯一性；无根框也可能满足，若不验存在性会把无根框
            #  伪记为候选——p 在水平椭圆内时可产生假 NEAR，v3 补此证书。）
            e_lo = ev_E1(base_ctx(seg, px, py, pz, iv(N[0], N[0]), u_iv_at_point(N[0], seg)))
            e_hi = ev_E1(base_ctx(seg, px, py, pz, iv(N[1], N[1]), u_iv_at_point(N[1], seg)))
            exists = (e_lo[0] > 0 and e_hi[1] < 0) or (e_lo[1] < 0 and e_hi[0] > 0)
            if not exists:
                if hi - lo <= WMIN:
                    cands.append(dict(kind="unresolved_width", t_lo=str(N[0]), t_hi=str(N[1]),
                                      cmp=None, exact=False, note="存在性未决(端点同号/含0)"))
                    continue
                stack.append((lo, midv)); stack.append((midv, hi))
                continue
            cmpv, is_unres, exact, depth = resolve_G(N[0], N[1])
            if cmpv == "split":
                stack.append((lo, midv)); stack.append((midv, hi))
                continue
            kind = "certified_newton"
            if cmpv is None:
                kind = "unresolved_width"
            if cmpv == "degenerate_dd":
                kind = "degenerate_dd"
            cands.append(dict(kind=kind, t_lo=str(N[0]), t_hi=str(N[1]),
                              cmp=(None if cmpv in (None, "degenerate_dd") else cmpv),
                              exact=exact, resolve_depth=depth))
            continue
        if N is not None:
            nl, nh = max(lo, N[0]), min(hi, N[1])
            if nh > nl and (nl, nh) != (lo, hi):
                stack.append((nl, nh))
                continue
        stack.append((lo, midv)); stack.append((midv, hi))
    if it >= max_iter:
        exhausted = True
    info = dict(iterations=it, budget_exhausted=exhausted)
    return cands, boundary, info, dict(deg_E1_t=len(xc.b_trim(E1b)) - 1,
                                       deg_E1_u=max((em.deg(r) for r in xc.b_trim(E1b)), default=0))


def frac_segment_analyze(seg, px, py, pz, delta2=DELTA2):
    px, py, pz = F(px), F(py), F(pz)
    cands, boundary, info, deginfo = phi_roots_1d(seg, px, py, pz, delta2)
    interior = [c for c in cands if c["kind"] in ("certified_newton", "exact_rational")]
    out = dict(method="1d_subdivision_interval_newton_structural",
               subdivision=info,
               candidates=cands,
               boundary_exact=boundary,
               n_interior=len(interior),
               n_tie=sum(1 for c in interior if c.get("cmp") == 0),
               n_neg=sum(1 for c in interior if c.get("cmp") == -1),
               n_pos=sum(1 for c in interior if c.get("cmp") == 1),
               n_unresolved=sum(1 for c in cands if c["kind"] == "unresolved_width"),
               n_degenerate=sum(1 for c in cands if c["kind"] == "degenerate_dd"))
    out.update(deginfo)
    return out


def numerical_corroborate_candidates(seg, px, py, pz, cands, tol=1e-9):
    """数值旁证：内点候选处剖面距离符号与精确 cmp 一致（仅旁证）。"""
    ok = True; checked = 0
    px, py, pz = float(px), float(py), float(pz)
    d2th = float(DELTA2)
    for c in cands:
        if c["kind"] not in ("certified_newton", "exact_rational") or c.get("cmp") is None:
            continue
        if c["kind"] == "exact_rational":
            t = float(F(c["t"]))
        else:
            t = (float(F(c["t_lo"])) + float(F(c["t_hi"]))) / 2
        Sval = 3 * t * t - 2 * t * t * t
        u_num = Sval ** (1.0 / seg["p"])
        R_num = float(seg["r0"]) + float(seg["rc"]) * (u_num ** seg["q"])
        y_num = float(seg["y0"]) + float(seg["yt"]) * t
        best = None
        N = 20000
        for k in range(N + 1):
            th = 2 * math.pi * k / N
            v = (R_num * math.cos(th) - px) ** 2 + (float(F(31, 50)) * R_num * math.sin(th) - pz) ** 2 + (y_num - py) ** 2
            if best is None or v < best:
                best = v
        snum = -1 if best < d2th else (1 if best > d2th else 0)
        if snum != c["cmp"] and abs(best - d2th) > tol * max(1.0, d2th):
            ok = False
        checked += 1
    return dict(ok=ok, checked=checked)


# ---------------------------------------------------------------- 接缝层精确比较器
# 程序化原样提取自 -02 包 q12_exact_prototype.py（字节级保真；依赖 vendor/exact_math.py）：
def _ellipse_circle_cmp(px, pz, R, D, c, dy2, delta2, restrict=None):
    """Exact sign((dist_xz to ellipse rho=c)^2 + dy2 - delta2) candidates via rational tau.
    restrict: optional function(x Fraction) -> bool for x-coordinate filter.
    Returns (cmps list, witness_count)."""
    # boundary (cR cos, D cR sin) with tau=tan(theta/2)
    Rc = R * c
    a2 = Rc * Rc
    b2 = (D * Rc) ** 2
    # ux = Rc(1-t^2) - px(1+t^2), uz = 2D Rc t - pz(1+t^2), d=1+t^2
    # polynomials in t (ascending)
    def poly(*coeffs):
        return list(coeffs)
    # use exact_math
    one = [F(1)]; t1 = [F(0), F(1)]; t2 = [F(0), F(0), F(1)]
    d = em.poly_add(one, t2)
    ux = em.poly_sub(em.poly_scale(em.poly_sub(one, t2), Rc), em.poly_scale(d, px))
    uz = em.poly_sub(em.poly_scale(t1, 2 * D * Rc), em.poly_scale(d, pz))
    U2 = em.poly_add(em.poly_mul(ux, ux), em.poly_mul(uz, uz))
    # H = U2 + (dy2 - delta2)*d^2  (sign at tau gives cmp; denominator d^2>0)
    K = dy2 - delta2
    H = em.poly_add(U2, em.poly_scale(em.poly_mul(d, d), K))
    # derivative numerator of f = U2/d^2: N = (U2)' d - U2 d'
    U2p = em.poly_deriv(U2)
    dp = em.poly_deriv(d)
    N = em.poly_sub(em.poly_mul(U2p, d), em.poly_mul(U2, dp))
    N = em.trim(N)
    cmps = []
    # limit tau -> inf (theta=pi): point (-Rc,0)
    if restrict is None or restrict(-Rc):
        val = (px + Rc) ** 2 + pz * pz + dy2 - delta2
        cmps.append(0 if val == 0 else (1 if val > 0 else -1))
    if em.deg(N) >= 1:
        roots, _stats = em.isolate_real_roots(N)
        Nsf = em.squarefree_part(N)
        for rt in roots:
            if rt["type"] == "point":
                tau = rt["value"]
                val = em.poly_eval(H, tau)
                if val == 0:
                    # check restriction
                    den = 1 + tau * tau
                    xx = Rc * (1 - tau * tau) / den
                    if restrict is not None and not restrict(xx):
                        continue
                    cmps.append(0)
                else:
                    den = 1 + tau * tau
                    xx = Rc * (1 - tau * tau) / den
                    if restrict is not None and not restrict(xx):
                        continue
                    cmps.append(1 if val > 0 else -1)
            else:
                l, u = rt["lo"], rt["hi"]
                sg = em.sign_at_isolated_root(Nsf, H, l, u)
                if restrict is not None:
                    # x(t) interval; refine if restriction ambiguous
                    ok = None
                    ll, uu = l, u
                    for _ in range(50):
                        xx_lo = Rc * (1 - uu * uu) / (1 + uu * uu) if False else None
                        # evaluate x interval directly with interval arithmetic
                        t_iv = te.Iv(ll, uu)
                        d_iv = te.Iv(1) + t_iv.sq()
                        x_iv = te.Iv(Rc) * (te.Iv(1) - t_iv.sq()) / d_iv
                        # restriction is |x|<=bound or T(|x|)>=0.47; handled via callback returning bool only;
                        # conservative: test endpoints/mid; if all same and likely stable use it
                        xs = [x_iv.lo, x_iv.hi]
                        if restrict(x_iv.lo) and restrict(x_iv.hi) and x_iv.lo * x_iv.hi >= 0:
                            ok = True; break
                        # sample midpoint
                        mm = (ll + uu) / 2
                        sm = em.poly_eval(Nsf, mm)
                        if sm == 0:
                            den = 1 + mm * mm
                            xx = Rc * (1 - mm * mm) / den
                            ok = restrict(xx); break
                        # choose half with sign change
                        if em.poly_eval(Nsf, ll) * sm < 0:
                            uu = mm
                        else:
                            ll = mm
                    if ok is False:
                        continue
                    if ok is None:
                        continue
                cmps.append(sg)
    return cmps


# ---------------------------------------------------------------- 电池
def _torsoTop_f(x):
    s = min(max((abs(x) - 0.035) / 0.225, 0.0), 1.0)
    return 0.5 - 0.075 * (s * s * (3.0 - 2.0 * s))


def _cand_xy_float(seg, t_c, pxf, pyf, pzf):
    closed, x, z, y, R, kap, ell = _closed_eval(seg, t_c, pxf, pyf, pzf)
    return x, y


def _check_top_cut(cands, seg, pxf, pyf, pzf):
    """电池用例的候选 top_cut 有效性数值核查（本电池用例应全部有效）。"""
    n_checked = n_bad = 0
    for cd in cands:
        if cd.get("cmp") is None or cd["kind"] not in ("certified_newton", "exact_rational"):
            continue
        t_c = float(F(cd["t"])) if cd["kind"] == "exact_rational" \
            else (float(F(cd["t_lo"])) + float(F(cd["t_hi"]))) / 2.0
        x, y = _cand_xy_float(seg, t_c, pxf, pyf, pzf)
        n_checked += 1
        if _torsoTop_f(abs(x)) < y - 1e-9:
            n_bad += 1
    return dict(n_checked=n_checked, n_bad=n_bad)


def _combine(analyze_rows, seam_cmps_per_shell):
    cmps = []
    n_unres = n_degen = 0
    kinds = {}
    for row in analyze_rows:
        a = row["analyze"]
        n_unres += a["n_unresolved"]
        n_degen += a["n_degenerate"]
        for cd in a["candidates"]:
            k = cd["kind"]
            kinds[k] = kinds.get(k, 0) + 1
            if cd.get("cmp") is not None:
                cmps.append(cd["cmp"])
        for b in a["boundary_exact"]:
            if b.get("cmp") is not None:
                cmps.append(b["cmp"])
    seam_all = []
    for cc in seam_cmps_per_shell:
        seam_all.extend(cc)
    seam_min = min(seam_all) if seam_all else None
    pool = list(cmps) + ([seam_min] if seam_min is not None else [])
    decision = min(pool) if pool else None
    return dict(interior_and_boundary_cmps=cmps, seam_min=seam_min,
                decision=decision, n_unresolved=n_unres, n_degenerate=n_degen,
                kinds=kinds)


def run_case(tag, seg0, p, delta2=DELTA2, shells=(F(1),), seam_specs=(),
             expect=None, oracle="brute", note=""):
    """单电池用例：逐壳 认证管线 + 接缝层 + 组合判决；oracle=brute 时与细化数值极小对符号。"""
    px, py, pz = F(p[0]), F(p[1]), F(p[2])
    rows = []
    corr_all = True
    seam_cmps_per_shell = []
    for c in shells:
        seg = _scaled_seg(seg0, c)
        r = frac_segment_analyze(seg, px, py, pz, delta2)
        corr = numerical_corroborate_candidates(seg, px, py, pz, r["candidates"])
        tc = _check_top_cut(r["candidates"], seg, float(px), float(py), float(pz))
        corr_all = corr_all and bool(corr["ok"]) and tc["n_bad"] == 0
        scc = []
        for (yseam, R_base) in seam_specs:
            cc = _ellipse_circle_cmp(px, pz, R_base, D, c, (py - yseam) ** 2, delta2)
            scc.append(dict(yseam=str(yseam), shell=str(c), cmps=[int(v) for v in cc]))
        seam_cmps_per_shell.extend([s["cmps"] for s in scc])
        rows.append(dict(shell=str(c), analyze=r, corroborate=corr,
                         top_cut_check=tc, seam_rings=scc))
    comb = _combine(rows, seam_cmps_per_shell)
    orow = None
    oracle_sign = None
    if oracle == "brute":
        o_ = global_min_selfcheck(seg0, px, py, pz, c=shells[0])
        orow = o_
        drel = (o_["refined_min"] - float(delta2)) / float(delta2)
        oracle_sign = -1 if drel < -1e-7 else (1 if drel > 1e-7 else 0)
    checks = dict(corroboration_all_ok=corr_all,
                  n_unresolved=comb["n_unresolved"], n_degenerate=comb["n_degenerate"])
    passed = corr_all and comb["n_unresolved"] == 0 and comb["n_degenerate"] == 0
    if oracle == "brute" and orow is not None:
        checks["oracle_sign"] = oracle_sign
        checks["oracle_rel"] = orow["rel_diff"]
        passed = passed and orow["ok"] and comb["decision"] == oracle_sign
    if expect is not None:
        checks["expect"] = expect
        passed = passed and comb["decision"] == expect
    return dict(tag=tag, note=note, p=[str(v) for v in p], rows=rows,
                combine=comb, oracle=orow, checks=checks, passed=passed)


SEAM_SPECS = {
    "seg2": [(F(18, 100), F(17, 100)), (F(34, 100), F(28, 125))],
    "seg5": [(F(-3, 10), F(17, 200)), (F(-12, 100), F(79, 500))],
}


def build_battery():
    delta = DELTA_DEC
    eta = F(1, 10 ** 30)
    cases = []
    # 一般点（双壳，双接缝环）
    for sname, seg0 in (("seg2", SEG2), ("seg5", SEG5)):
        cases.append(dict(tag="generic_%s" % sname, seg0=seg0,
                          p=(F(2, 5), F(1, 2), F(1, 25)),
                          shells=(F(1), F(93, 100)),
                          seam_specs=SEAM_SPECS[sname], oracle="brute",
                          note="一般点全管线双壳含双接缝环；认证符号须与细化 oracle 一致"))
    # w-族（patch 侧 = 接缝下方；两段 t=1 接缝 patch 均在其下）
    for sname, seg0, yseam, Rb in (("seg2", SEG2, F(34, 100), F(28, 125)),
                                   ("seg5", SEG5, F(-12, 100), F(79, 500))):
        qx, qz = Rb * F(3, 5), D * Rb * F(4, 5)
        for wtag, w in (("deep_near", delta / 4), ("mid_far", F(43, 1000)),
                        ("far", F(1, 10))):
            cases.append(dict(tag="w_%s_%s_patchside" % (sname, wtag), seg0=seg0,
                              p=(qx, yseam - w, qz), shells=(F(1),),
                              seam_specs=SEAM_SPECS[sname], oracle="brute",
                              note="w-族 patch 侧：内点候选主导；认证符号==细化 oracle 符号"))
        # 精确 tie：远侧（正上方）w=delta
        cases.append(dict(tag="exact_tie_%s_t1_above" % sname, seg0=seg0,
                          p=(qx, yseam + delta, qz), shells=(F(1),),
                          seam_specs=SEAM_SPECS[sname], oracle="none", expect=0,
                          note="w=delta 远侧：接缝点 q* 全有理且为严格 argmin，"
                               "d^2=delta^2 精确 ⟹ cmp=0（精确证书，浮点 oracle 不适用）"))
        # 近 tie：w=delta∓eta
        cases.append(dict(tag="near_tie_%s_minus" % sname, seg0=seg0,
                          p=(qx, yseam + delta - eta, qz), shells=(F(1),),
                          seam_specs=SEAM_SPECS[sname], oracle="none", expect=-1,
                          note="w=delta-eta: 精确有理 H(tau*)=(w^2-delta^2)d(tau*)^2<0 ⟹ cmp=-1；"
                               "eta=10^-30 浮点不可分辨，精确算术承担"))
        cases.append(dict(tag="near_tie_%s_plus" % sname, seg0=seg0,
                          p=(qx, yseam + delta + eta, qz), shells=(F(1),),
                          seam_specs=SEAM_SPECS[sname], oracle="none", expect=1,
                          note="w=delta+eta: 精确有理 H(tau*)>0 且内点严格更远 ⟹ cmp=+1"))
    return cases


def main():
    results = {"meta": dict(
        route="E1_AN 驻点消元（-02 同构）+ 结构化区间求值 + 1D 细分/区间牛顿 + 模素数度数证书",
        correction_v2="初版把 Nd/Dd 当作 theta-极小闭式并沿曲线求导（E1_curve）为错误前提："
                      "theta-极小化乘子满足四次方程、无有理闭式；Nd/Dd 仅在 E1(t)=0 驻点处"
                      "等于真实距离。已废弃 E1_curve 路线；自检改为 E1 根处闭式==直接三维重构。",
        shell_scaling="-02 约定内壳 c=93/100 以 r0->c*r0, rc->c*rc 复用 c=1 公式；本轮独立"
                      "推导统一式并证明零集相同、闭式足点逐项相等（见 docstring）。",
        delta=str(DELTA_DEC), delta2=str(DELTA2),
        tie_scope="分式段内点代数精确 tie 不可有理构造（S(t)=完全 p 次幂为超椭圆条件，"
                  "v^p=t^2(3-2t) 亏格>0）；精确 tie 由接缝有理构造承担；内点代数 tie 走 "
                  "UNRESOLVED fail-closed，如实计数不伪造。",
        segs={"seg2": {k: str(v) if not isinstance(v, int) else v for k, v in SEG2.items()},
              "seg5": {k: str(v) if not isinstance(v, int) else v for k, v in SEG5.items()}},
    ), "allpass": True}
    ap = results["allpass"]

    # ---- S1/S2 自检（两段 × 双壳；seg2/seg5 各用贴近自身的查询点，保证内点驻点存在）
    sc = {}
    sc_points = {"seg2": (F(2, 5), F(1, 2), F(1, 25)),
                 "seg5": (F(79, 500) * F(3, 5), F(-12, 100) - F(1, 20),
                          F(31, 50) * F(79, 500) * F(4, 5))}
    for tag, seg0 in (("seg2", SEG2), ("seg5", SEG5)):
        for ctag, c in (("c1", F(1)), ("cinner", F(93, 100))):
            p = sc_points[tag]
            print("[selfcheck] %s %s S1..." % (tag, ctag), flush=True)
            s1 = closedform_root_selfcheck(seg0, p[0], p[1], p[2], c=c)
            print("[selfcheck] %s %s S2..." % (tag, ctag), flush=True)
            s2 = global_min_selfcheck(seg0, p[0], p[1], p[2], c=c)
            sc["%s_%s" % (tag, ctag)] = dict(S1=s1, S2=s2)
            print("[selfcheck] %s %s S1.ok=%s (n=%d, vac=%s, maxrel=%.3g, maxell=%.3g) "
                  "S2.ok=%s (rel=%.3g)" % (tag, ctag, s1["ok"], s1["n_roots"],
                                           s1["vacuous"], s1["max_rel_direct"],
                                           s1["max_abs_ell_residual"],
                                           s2["ok"], s2["rel_diff"]), flush=True)
            ap = ap and s1["ok"] and s2["ok"]
    results["selfchecks"] = sc

    # ---- 模素数度数证书（基段 c=1；对照 -02 记录 242/466、剥离后 180/340）
    certs = {}
    expect_deg = {"seg2": dict(deg_resultant=242, strip_u=8, strip_R=6, deg_squarefree=180),
                  "seg5": dict(deg_resultant=466, strip_u=24, strip_R=6, deg_squarefree=340)}
    for tag, seg0 in (("seg2", SEG2), ("seg5", SEG5)):
        rows = []
        E1b, Cb, Ndb, Ddb = build_frac_system(seg0, F(2, 5), F(1, 2), F(1, 25))
        for mod in (769, 1009, 2003):
            cert = modular_resultant_certificate(E1b, Cb, seg0, mod)
            rows.append(cert)
            print("[cert] %s mod %d -> %s" % (tag, mod, cert), flush=True)
        ok = all(r is not None and all(r[k] == expect_deg[tag][k] for k in expect_deg[tag])
                 for r in rows)
        certs[tag] = dict(per_prime=rows, expect=expect_deg[tag], ok=ok)
        ap = ap and ok
    results["modular_degree_certificates"] = certs

    # ---- 电池
    bat = []
    for spec in build_battery():
        print("[case] %s ..." % spec["tag"], flush=True)
        r = run_case(spec["tag"], spec["seg0"], spec["p"],
                     shells=spec.get("shells", (F(1),)),
                     seam_specs=spec.get("seam_specs", ()),
                     expect=spec.get("expect"), oracle=spec.get("oracle", "brute"),
                     note=spec.get("note", ""))
        bat.append(r)
        print("[case] %s passed=%s decision=%s unres=%d degen=%d" % (
            spec["tag"], r["passed"], r["combine"]["decision"],
            r["combine"]["n_unresolved"], r["combine"]["n_degenerate"]), flush=True)
        ap = ap and r["passed"]
    results["battery"] = bat

    results["allpass"] = ap
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = os.path.join(HERE, "results", "torso-frac-tie-results.json")
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("allpass =", ap)
    print("written:", out)
    return results


if __name__ == "__main__":
    main()
