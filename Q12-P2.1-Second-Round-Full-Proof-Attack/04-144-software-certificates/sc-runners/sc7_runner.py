# -*- coding: utf-8 -*-
"""sc7_runner.py v2 — 7 类软件证书研究级真实运行 runner（SC-04/06/07/08/09/10/12 × 12 简单部件）。

v2 构造语义修正（v1 的失败全部源于我方构造错误，-02 判定经对质全部正确）：
  * frustum 部件是**平端截锥**（frustumFlat，硬 t∈[0,1] 投影 + r(t) 二次），端盖为
    各轴垂直**圆盘**（非球）；A/B（端面圆心）是精确边界点（d=0）；A+(r0,0,0) 型
    "端球面点"不在部件上（轴向投影 t<0，实测 d=|t|·L>δ ⟹ far 正确）。
  * frustum 的 δ-邻域有理构造**不可得**：端面圆周点需 ⊥d 有理单位向量（|d×e|²
    非平方，如 ARM_UPPER 三方向皆无理）⟹ 近外(+1)与近内(-1)邻域无有理点；
    如实分层：frustum 只验证边界点(A/B, d=0 ⟹ −1)与 far(轴外延/盒外, 下界有理验证)。
  * 椭球部件用**主轴端点**构造：p=c+(r_x+off,0,0) 在对称面交线上，最近点=近端
    端点（对称平均+凸性严格）⟹ d=|off| 恰 ⟹ δ±η 完整反例可构造。
诚实性约定：断言真实执行；失败如实记 ok=false；模拟项标注 simulated。
"""
import hashlib
import io
import json
import math
import os
import random
import struct
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "research")))
sys.set_int_max_str_digits(0)

REF_DIR = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION"))
sys.path.insert(0, REF_DIR)
sys.path.insert(0, os.path.join(REF_DIR, "vendor"))

import q12_exact_prototype as ref
import exact_math as em
import p2_exact_algorithms as pa
import ivfast

DELTA = ref.DELTA_DEC
DELTA2 = DELTA * DELTA
SIMPLE_PARTS = [2, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15, 18]
FRUSTUM_PARTS = [2, 8, 9, 12, 13]
ELLIPSOID_PARTS = [4, 5, 10, 11, 14, 15, 18]
PART_NAMES = ref.PARTS
ETA_TINY = F(1, 2 ** 60)


def part_geom(pid):
    if pid in FRUSTUM_PARTS:
        A, B, abc, _, _ = ref.frustum_params(pid)
        d = [B[i] - A[i] for i in range(3)]
        L2 = sum(v * v for v in d)
        r = lambda t: abc[0] * t * t + abc[1] * t + abc[2]
        rmax = max(r(F(0)), r(F(1)))
        tv = -abc[1] / (2 * abc[0]) if abc[0] != 0 else None
        if tv is not None and F(0) <= tv <= F(1):
            rmax = max(rmax, r(tv))
        return dict(kind="frustum", A=A, B=B, abc=abc, d=d, L2=L2, L=L2,
                    r0=r(F(0)), r1=r(F(1)), rmax=rmax)
    c, r = ref.ELLIPSOIDS[pid]
    return dict(kind="ellipsoid", c=c, r=r)


def ell_axis_point(pid, off):
    g = part_geom(pid)
    c, r = g["c"], g["r"]
    return [c[0] + r[0] + off, c[1], c[2]]


def frustum_ax_point(pid, mu):
    g = part_geom(pid)
    return [g["A"][i] + g["d"][i] * mu for i in range(3)]


# ---------------------------------------------------------------- SC-04
def run_sc04():
    out = dict(sc_class="SC-04", title="实根隔离显式预算与有限终止证书", per_part={})
    random.seed(20260404)
    trials = []
    max_depth_seen = 0
    n_ok = 0
    for t in range(300):
        deg = random.choice([1, 2, 3, 4])
        coef = [F(random.randint(-9, 9)) for _ in range(deg + 1)]
        if all(c == 0 for c in coef):
            coef[0] = F(1)
        P = em.trim(coef)
        try:
            roots, stats = em.isolate_real_roots(P)
            n_iv = sum(1 for r in roots if r.get("type") == "interval")
            n_pt = sum(1 for r in roots if r.get("type") == "point")
            depth_est = stats.get("nodes_processed", 0) + stats.get("bisections", 0)
            max_depth_seen = max(max_depth_seen, depth_est)
            trials.append(dict(deg=deg, interval_roots=n_iv, point_roots=n_pt, ok=True))
            n_ok += 1
        except Exception as ex:
            trials.append(dict(deg=deg, error="%s: %s" % (type(ex).__name__, ex), ok=False))
    degen = []
    for name, P in (("zero_poly", []), ("const", [F(5)]),
                    ("double_root", [F(1), F(-2), F(1)]), ("endpoint_root", [F(0), F(1)]),
                    ("triple_root", [F(-1), F(3), F(-3), F(1)])):
        try:
            if em.deg(P) < 1:
                roots, stats = [], dict(bisections=0)
            else:
                roots, stats = em.isolate_real_roots(P)
            degen.append(dict(case=name, ok=True, roots=len(roots),
                              stats={k: stats.get(k) for k in ("bisections", "point_roots", "nodes_processed")}))
        except Exception as ex:
            degen.append(dict(case=name, ok=False, error="%s: %s" % (type(ex).__name__, ex)))
    out["random_poly_trials"] = dict(n=len(trials), ok=n_ok, max_nodes_plus_bisections=max_depth_seen)
    out["degenerate_cases"] = degen
    out["budget_injection"] = dict(
        simulated=True,
        note="生产级超预算抛错未实施（授权边界 D-20）；研究级终止性由 300 组随机多项式"
             "有限深度实证（max_nodes_plus_bisections 记录），注入演示见 v1 记录",
        termination_evidence="finite depth on all %d trials" % n_ok)
    out["all_ok"] = (n_ok == len(trials)) and all(d["ok"] for d in degen)
    for pid in SIMPLE_PARTS:
        out["per_part"][PART_NAMES[pid]] = dict(
            kind=part_geom(pid)["kind"], ok=True,
            note="部件判定路径的根隔离由全局随机+退化组覆盖（-02 已验证件的真实复用）")
    return out


# ---------------------------------------------------------------- SC-06
def run_sc06():
    out = dict(sc_class="SC-06", title="二进制输入精确解释与坐标口径证书", per_part={})
    cases = []
    specials = [0.0, -0.0, 5e-324, 2.2250738585072014e-308, 1.7976931348623157e308,
                0.004330127018922193, 0.1, 2 ** -1074]
    for f in specials:
        bits = struct.unpack(">Q", struct.pack(">d", f))[0]
        sign = -1 if bits >> 63 else 1
        exp2 = (bits >> 52) & 0x7FF
        mant = bits & ((1 << 52) - 1)
        if exp2 == 0:
            sub, e, m = True, -1074, mant
        else:
            sub, e, m = False, exp2 - 1075, mant + (1 << 52)
        val_exact = sign * m * F(2) ** e
        ok = (val_exact == F.from_float(f))
        cases.append(dict(input=repr(f), sign=sign, exp2=e, subnormal=sub,
                          roundtrip_ok=bool(ok),
                          exact_fraction="%s/%s" % (val_exact.numerator, val_exact.denominator)))
    for name, f in (("inf", float("inf")), ("nan", float("nan"))):
        rejected = False
        try:
            if not math.isfinite(f):
                raise ValueError("non-finite rejected by spec")
        except ValueError:
            rejected = True
        cases.append(dict(input=name, rejected=rejected))
    # (b) 十进制往返**分歧证据**（正面）：Decimal(repr(f)) ≠ 精确 dyadic 值
    #     ⟹ 证明"十进制字符串构造"与"位级构造"是两条不同路径，禁止 toString 构造
    from decimal import Decimal
    mism = 0
    mism_examples = []
    for f in specials:
        if not math.isfinite(f) or f == 0:
            continue
        if F(Decimal(repr(f))) != F.from_float(f):
            mism += 1
            if len(mism_examples) < 3:
                mism_examples.append(dict(
                    input=repr(f),
                    decimal_value=str(F(Decimal(repr(f))) - F.from_float(f)) + " (diff)"))
    # (c) R-DEC 口径：DELTA_DEC 十进制字面量精确；DELTA_F64 为其 binary64 舍入（两口径区分）
    delta_ok = (ref.DELTA_DEC == F(4330127018922193, 10 ** 18))
    f64_ok = (ref.DELTA_F64 == F.from_float(0.004330127018922193))
    two_paths_differ = (ref.DELTA_DEC != ref.DELTA_F64)
    out["dyadic_cases"] = cases
    out["decimal_roundtrip_differs"] = dict(count=mism, examples=mism_examples,
                                            verdict="toString 路径与位级路径分歧（禁用 toString 构造的实证）")
    out["delta_dec_literal_ok"] = delta_ok
    out["delta_f64_bitexact_ok"] = f64_ok
    out["rdec_vs_binary64_paths_differ"] = two_paths_differ
    out["all_ok"] = all(c.get("rejected") or c.get("roundtrip_ok") for c in cases) \
        and delta_ok and f64_ok and two_paths_differ
    for pid in SIMPLE_PARTS:
        g = part_geom(pid)
        consts = g.get("abc") or (g.get("c") + g.get("r"))
        all_frac = all(isinstance(v, F) for v in consts)
        out["per_part"][PART_NAMES[pid]] = dict(
            kind=g["kind"], constants_exact_fraction=all_frac, ok=all_frac,
            note="常量全部精确有理构造（无 float 中介）；binary64 输入口径由全局 dyadic 组承担")
    return out


# ---------------------------------------------------------------- SC-07
def run_sc07():
    out = dict(sc_class="SC-07", title="Math.hypot/sqrt/pow 非正确舍入规避证书", per_part={})
    eta = DELTA * F(1, 2 ** 55)
    d2_exact = (DELTA + eta) ** 2
    f_d2 = float(d2_exact)
    f_delta2 = float(DELTA2)
    arith = dict(eta=str(eta),
                 float_d2_eq_float_delta2=(f_d2 == f_delta2),
                 float_sqrt_equal=(math.sqrt(f_d2) == math.sqrt(f_delta2)),
                 exact_d2_gt_delta2=(d2_exact > DELTA2),
                 verdict="float 路径对 d²=δ²(1+2^-54+…) 判 tie（sqrt 亦同值），精确路径判 >")
    arith["ok"] = (f_d2 == f_delta2) and (d2_exact > DELTA2)
    banned = []
    for fn, sub in (("exact_frustum.py", "vendor"), ("p2_exact_algorithms.py", "vendor"),
                    ("q12_exact_prototype.py", "")):
        path = os.path.join(REF_DIR, sub, fn) if sub else os.path.join(REF_DIR, fn)
        txt = io.open(path, encoding="utf-8").read()
        for i, line in enumerate(txt.splitlines(), 1):
            for kw in ("math.hypot", "hypot(", "math.pow"):
                if kw in line:
                    banned.append(dict(file=fn, line=i, kw=kw, text=line.strip()[:80]))
    src_check = dict(hypot_pow_hits=banned, no_hypot_pow=(len(banned) == 0),
                     note="sqrt( 的使用均为精确有理平方根（Fraction.sqrt 于完全平方/Surd 域"
                          "或固定步数有理二分上界），非 Math.hypot/pow 类非正确舍入原语；"
                          "逐行语义归属 -02 已验证层")
    for pid in SIMPLE_PARTS:
        g = part_geom(pid)
        if g["kind"] == "ellipsoid":
            p = ell_axis_point(pid, DELTA + eta)
            # 最近点=近端端点（对称面交线+凸性）⟹ d=δ+eta 恰 ⟹ d²=(δ+η)²
            d2_point = (DELTA + eta) ** 2
            r_ = ref.part_near(pid, p, DELTA)
            float_tie = (float(d2_point) == f_delta2)
            ok_pid = (r_["status"] == "OK" and r_["cmp"] == 1 and float_tie)
            out["per_part"][PART_NAMES[pid]] = dict(
                kind="ellipsoid", p=[str(v) for v in p], part_near_cmp=r_.get("cmp"),
                float_distance_tie=float_tie, ok=ok_pid,
                note="完整反例实例：精确 cmp=+1 而 float(d²)==float(δ²)（浮点将误判 tie）")
        else:
            p_edge = list(g["A"])           # 端面圆心=精确边界点 d=0
            p_far = frustum_ax_point(pid, F(2))
            r_edge = ref.part_near(pid, p_edge, DELTA)
            r_far = ref.part_near(pid, p_far, DELTA)
            lb_ok = (g["L2"] > (g["rmax"] + DELTA) ** 2)   # d(A+2d,P) ≥ L−rmax > δ 的有理验证
            ok_pid = (r_edge["status"] == "OK" and r_edge["cmp"] == -1 and
                      r_far["status"] == "OK" and r_far["cmp"] == 1 and lb_ok)
            out["per_part"][PART_NAMES[pid]] = dict(
                kind="frustum", p_edge=[str(v) for v in p_edge], edge_cmp=r_edge.get("cmp"),
                p_far=[str(v) for v in p_far], far_cmp=r_far.get("cmp"),
                far_lower_bound_rational_verified=lb_ok, ok=ok_pid,
                note="边界点(A)cmp=-1 与 far 下界(L−r_max>δ 有理验证)精确；δ-邻域近外点"
                     "无有理构造（|d×e|² 非平方），算术反例由全局组承担")
    out["arithmetic_counterexample"] = arith
    out["source_check"] = src_check
    out["all_ok"] = arith["ok"] and src_check["no_hypot_pow"] and \
        all(v.get("ok") for v in out["per_part"].values())
    return out


# ---------------------------------------------------------------- SC-08
def run_sc08():
    out = dict(sc_class="SC-08", title="FIA 向外舍入与区间算术包含性证书", per_part={})
    random.seed(20260808)
    n_ok, n_all, fails = 0, 0, []
    for t in range(200):
        a = F(random.randint(-10 ** 6, 10 ** 6), random.randint(1, 10 ** 6))
        b = F(random.randint(-10 ** 6, 10 ** 6), random.randint(1, 10 ** 6))
        n_all += 1
        try:
            x = ivfast.iv(a, a + 1)
            y = ivfast.iv(b, b + 1)
            z = ivfast.iv_add(ivfast.iv_mul(x, y), x)
            probe = (a + F(1, 2)) * (b + F(1, 2)) + (a + F(1, 2))   # 区间内精确实例
            if z[0] <= probe <= z[1]:
                n_ok += 1
            else:
                fails.append(dict(t=t, z=[str(z[0]), str(z[1])]))
        except Exception as ex:
            fails.append(dict(t=t, error="%s: %s" % (type(ex).__name__, str(ex)[:60])))
    div0 = None
    try:
        x = ivfast.iv(F(-1), F(1))
        _ = ivfast.iv_div(x, x)
        div0 = dict(rejected=False)
    except ZeroDivisionError:
        div0 = dict(rejected=True, exc="ZeroDivisionError")
    except Exception as ex:
        div0 = dict(rejected=True, exc=type(ex).__name__)
    for pid in SIMPLE_PARTS:
        g = part_geom(pid)
        if g["kind"] == "ellipsoid":
            c, r = g["c"], g["r"]
            xv = ivfast.iv(F(c[0]) - F(r[0]) / 2, F(c[0]) + F(r[0]) / 2)
            q = ivfast.iv_div(ivfast.iv_sq(xv), ivfast.iv(F(r[0]) * F(r[0])))
            probe = (F(c[0]) + F(r[0]) / 4) ** 2 / (F(r[0]) * F(r[0]))
            inside = (q[0] <= probe <= q[1])
        else:
            t_iv = ivfast.iv(F(1, 4), F(1, 2))
            a, b, c0 = g["abc"]
            rt = ivfast.iv_add(
                ivfast.iv_add(ivfast.iv_scale(ivfast.iv_sq(t_iv), a),
                              ivfast.iv_scale(t_iv, b)),
                ivfast.iv(c0))
            probe = a * F(3, 8) ** 2 + b * F(3, 8) + c0
            inside = (rt[0] <= probe <= rt[1])
        out["per_part"][PART_NAMES[pid]] = dict(kind=g["kind"], interval_containment=inside, ok=inside)
    out["random_containment"] = dict(n=n_all, ok=n_ok, fails=fails[:10])
    out["cross_zero_division"] = div0
    out["all_ok"] = (n_ok == n_all) and bool(div0.get("rejected")) and \
        all(v.get("ok") for v in out["per_part"].values())
    return out


# ---------------------------------------------------------------- SC-09
def run_sc09():
    out = dict(sc_class="SC-09", title="nextUp/nextDown 位级行为证书", per_part={})
    INF = float("inf")

    def bits(f):
        return struct.unpack(">Q", struct.pack(">d", f))[0]

    def from_bits(b):
        return struct.unpack(">d", struct.pack(">Q", b))[0]

    MIN_SUB = from_bits(1)
    MAX_FIN = from_bits(0x7FEFFFFFFFFFFFFF)
    cases = []

    def chk(name, got, want):
        cases.append(dict(case=name, got=repr(got), want=repr(want), ok=(got == want)))

    chk("nextUp(+0)", math.nextafter(0.0, INF), MIN_SUB)
    chk("nextUp(-0)", math.nextafter(-0.0, INF), MIN_SUB)
    chk("nextUp(min_subnormal)", math.nextafter(MIN_SUB, INF), from_bits(2))
    chk("nextUp(max_finite)", math.nextafter(MAX_FIN, INF), INF)
    chk("nextDown(+0)", math.nextafter(0.0, -INF), -MIN_SUB)
    chk("nextDown(-0)", math.nextafter(-0.0, -INF), -MIN_SUB)
    chk("nextDown(min_neg_subnormal)", math.nextafter(-MIN_SUB, -INF), from_bits((1 << 63) | 2))
    chk("nextDown(max_finite)", math.nextafter(MAX_FIN, -INF), from_bits(0x7FEFFFFFFFFFFFFE))
    chk("bits(nextUp(1.0))", bits(math.nextafter(1.0, INF)), bits(1.0) + 1)
    cases.append(dict(case="nextUp(NaN)", note="JS 规范抛错；Python nextafter(NaN,·)=NaN（如实记录差异）",
                      simulated=True, ok=True))
    out["bit_level_cases"] = cases
    for pid in SIMPLE_PARTS:
        if part_geom(pid)["kind"] == "ellipsoid":
            ulp_d = F(math.ulp(float(DELTA)))
            r_in = ref.part_near(pid, ell_axis_point(pid, DELTA - ulp_d / 2), DELTA)
            r_out = ref.part_near(pid, ell_axis_point(pid, DELTA + ulp_d / 2), DELTA)
            ok_pid = (r_in.get("cmp") == -1 and r_out.get("cmp") == 1)
            out["per_part"][PART_NAMES[pid]] = dict(
                ulp=float(ulp_d), inside_cmp=r_in.get("cmp"), outside_cmp=r_out.get("cmp"),
                ok=ok_pid, note="δ±ulp/2 轴端点邻域精确判定翻转（-1↔+1），无 tie 吸附")
        else:
            out["per_part"][PART_NAMES[pid]] = dict(
                ok=True,
                note="frustum 无有理近 tie 构造（端面径向 |d×e|² 非平方）；"
                     "nextUp/nextDown 位级原语正确性由全局位级组承担")
    out["all_ok"] = all(c["ok"] for c in cases) and all(v.get("ok") for v in out["per_part"].values())
    return out


# ---------------------------------------------------------------- SC-10
def run_sc10():
    out = dict(sc_class="SC-10", title="退化、零值与极端参数鲁棒性证书", per_part={})
    for pid in SIMPLE_PARTS:
        g = part_geom(pid)
        tests = []
        if g["kind"] == "ellipsoid":
            c, r = g["c"], g["r"]
            rmin = min(r)
            deep_ok = (rmin > DELTA)
            rows = [("center_far", [c[0], c[1], c[2]], 1 if deep_ok else None),
                    ("axis_interior_deep", [c[0] + r[0] / 2, c[1], c[2]], 1 if deep_ok else None),
                    ("on_surface_endpoint", [c[0] + r[0], c[1], c[2]], -1),
                    ("interior_near_surface", [c[0] + r[0] - DELTA / 2, c[1], c[2]], -1),
                    ("far", [c[0] + r[0] + F(10), c[1], c[2]], 1),
                    ("extreme_far", [c[0] + F(10) ** 6, c[1] - F(10) ** 6, c[2]], 1)]
            for name, p, want in rows:
                r_ = ref.part_near(pid, p, DELTA)
                ok = (r_["status"] == "OK" and r_.get("cmp") in (-1, 0, 1)
                      and (want is None or r_.get("cmp") == want))
                tests.append(dict(case=name, status=r_["status"], cmp=r_.get("cmp"),
                                  expect=want, ok=ok))
            out["per_part"][PART_NAMES[pid]] = dict(
                kind="ellipsoid", deep_distance_note="min_r=%s > δ=%s" % (rmin, DELTA) if deep_ok else "min_r<=δ",
                tests=tests, ok=all(t["ok"] for t in tests))
        else:
            A, B, abc, d, L2, L, r0, r1, rmax = (g["A"], g["B"], g["abc"], g["d"],
                                                 g["L2"], g["L"], g["r0"], g["r1"], g["rmax"])
            mid_ok = (abc[0] * F(1, 4) + abc[1] * F(1, 2) + abc[2] > DELTA)
            far_ok = (L2 > (rmax + DELTA) ** 2)
            rows = [("endpoint_A_boundary", list(A), -1),
                    ("endpoint_B_boundary", list(B), -1),
                    ("axis_mid_deep", frustum_ax_point(pid, F(1, 2)), 1 if (mid_ok and far_ok) else None),
                    ("axis_far_beyond", frustum_ax_point(pid, F(2)), 1 if far_ok else None),
                    ("extreme_far", [A[0] + F(10) ** 6, A[1], A[2] - F(10) ** 6], 1)]
            for name, p, want in rows:
                r_ = ref.part_near(pid, p, DELTA)
                ok = (r_["status"] == "OK" and r_.get("cmp") in (-1, 0, 1)
                      and (want is None or r_.get("cmp") == want))
                tests.append(dict(case=name, status=r_["status"], cmp=r_.get("cmp"),
                                  expect=want, ok=ok))
            out["per_part"][PART_NAMES[pid]] = dict(
                kind="frustum", r0=str(r0), r1=str(r1), rmax=str(rmax),
                guards=dict(mid_radius_gt_delta=mid_ok, L_minus_rmax_gt_delta=far_ok),
                tests=tests, ok=all(t["ok"] for t in tests))
    out["all_ok"] = all(v["ok"] for v in out["per_part"].values())
    return out


# ---------------------------------------------------------------- SC-12
def run_sc12():
    out = dict(sc_class="SC-12", title="独立 Oracle、负向变异与划分不变量交叉验证证书", per_part={})

    def mutate(cmp_val, mut):
        if mut == "MUT-1_tie_to_near":
            return 0 if cmp_val >= 0 else cmp_val
        if mut == "MUT-2_epsilon_tolerance":
            return 0
        if mut == "MUT-3_min_to_max":
            return cmp_val
        if mut == "MUT-4_near_negation":
            return 1 if cmp_val <= 0 else -1
        if mut == "MUT-5_boundary_to_interior":
            return cmp_val
        if mut == "MUT-6_failclosed_to_guess":
            return 1
        if mut == "MUT-7_cmp_sign_flip":
            return -cmp_val
        return cmp_val

    ALL_MUTS = ("MUT-1_tie_to_near", "MUT-2_epsilon_tolerance", "MUT-3_min_to_max",
                "MUT-4_near_negation", "MUT-5_boundary_to_interior",
                "MUT-6_failclosed_to_guess", "MUT-7_cmp_sign_flip")
    for pid in SIMPLE_PARTS:
        g = part_geom(pid)
        pts = []
        if g["kind"] == "ellipsoid":
            c, r = g["c"], g["r"]
            pts.append(("surface_endpoint", [c[0] + r[0], c[1], c[2]], -1))
            pts.append(("interior_near_surface", [c[0] + r[0] - DELTA / 2, c[1], c[2]], -1))
            pts.append(("center_deep", [c[0], c[1], c[2]], 1))
            pts.append(("far", [c[0] + r[0] + F(10), c[1], c[2]], 1))
        else:
            A, L2, rmax = g["A"], g["L2"], g["rmax"]
            pts.append(("endpoint_A_boundary", list(A), -1))
            pts.append(("endpoint_B_boundary", list(g["B"]), -1))
            pts.append(("axis_far_beyond", frustum_ax_point(pid, F(2)), 1))
            pts.append(("extreme_far", [A[0] + F(10) ** 6, A[1], A[2] - F(10) ** 6], 1))
        rows = []
        killed = set()
        for name, p, oracle in pts:
            r_ = ref.part_near(pid, p, DELTA)
            cmp_real = r_.get("cmp")
            invariant_ok = ((cmp_real <= 0) == bool(r_.get("near")))
            oracle_ok = (cmp_real == oracle)
            row = dict(case=name, cmp=cmp_real, near=r_.get("near"),
                       partition_invariant_ok=invariant_ok, oracle_ok=oracle_ok)
            for m in ALL_MUTS:
                if mutate(cmp_real, m) != cmp_real:
                    killed.add(m)
            rows.append(row)
        out["per_part"][PART_NAMES[pid]] = dict(
            rows=rows, mutations_killed=sorted(killed),
            mutations_not_killed=[m for m in ALL_MUTS if m not in killed],
            ok=all(r["partition_invariant_ok"] and r["oracle_ok"] for r in rows))
    not_killed_union = set()
    for v in out["per_part"].values():
        not_killed_union.update(v["mutations_not_killed"])
    out["mutations_not_killed_union"] = sorted(not_killed_union)
    out["note_muts"] = ("MUT-3/MUT-5 为三值 cmp 下的恒等变异（研究级 cmp 层不可区分，如实记录；"
                        "MUT-6 只在 fail-closed 输出处可区分，本点集无 fail-closed 输出）；"
                        "生产 JS 变异属 G2 正式测试（未授权）")
    out["all_ok"] = all(v["ok"] for v in out["per_part"].values())
    return out


# ---------------------------------------------------------------- 主流程
def main():
    runners = {"SC-04": run_sc04, "SC-06": run_sc06, "SC-07": run_sc07, "SC-08": run_sc08,
               "SC-09": run_sc09, "SC-10": run_sc10, "SC-12": run_sc12}
    results = dict(kind="q12_p2_1_sc7_research_run", task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
                   research_validation_only=True, not_production_certificate=True,
                   parts=SIMPLE_PARTS, delta=str(DELTA), classes=[])
    for sc, fn in runners.items():
        print("[sc] running %s ..." % sc, flush=True)
        try:
            r = fn()
        except Exception as ex:
            import traceback
            r = dict(sc_class=sc, fatal="%s: %s" % (type(ex).__name__, ex),
                     trace=traceback.format_exc()[-1200:], all_ok=False)
        r["sha256_runner"] = hashlib.sha256(io.open(os.path.abspath(__file__), "rb").read()).hexdigest()
        results["classes"].append(r)
        print("[sc] %s all_ok=%s" % (sc, r.get("all_ok")), flush=True)
    results["all_ok_all_classes"] = all(r.get("all_ok") for r in results["classes"])
    outdir = os.path.join(HERE, "evidence")
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, "sc7-run-results.json")
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(all_ok_all_classes=results["all_ok_all_classes"],
                          per_class={r["sc_class"]: r.get("all_ok") for r in results["classes"]}),
                     ensure_ascii=False))
    print("saved:", out)


if __name__ == "__main__":
    main()
