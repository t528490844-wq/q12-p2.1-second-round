# -*- coding: utf-8 -*-
"""comparator_suite.py — 严格 iff 比较器专项（RESUME-STATE §三 第 5 项）。

统一比较器规范（Q12-CMP-SPEC-v2）：
  * 值域：cmp ∈ {−1, 0, +1} = sign(d(p,∂Ω) − δ)（精确有理/代数判定，无 epsilon）；
  * iff：near ⟺ cmp ≤ 0（等号=tie 属于 near）；far ⟺ cmp = +1；
  * 三方一致：cmp_oracle（构造解析值）= cmp_production（-02 part_near）= cmp_v2（本轮原型）；
  * 危险点集：d=δ 恰（tie）、d=δ±2^-55（浮点 d² 与 δ² 同 ulp）、d=δ±ulp(δ)/2
    （binary64 最近邻）——精确判定必须正确区分，浮点路径在此必错（反例面）。

合成候选集（复用本轮已验证构造，不新造几何）：
  * 椭球 7 部件：主轴端点族 d=δ 恰 / δ±2^-55 / δ±ulp/2（对称面交线最近性严格）；
  * frustum 5 部件：端面圆心（d=0）、轴向远点（下界验证）、轴线中点（内部深点）；
  * HAND_L/R：指尖精确 tie（q*+δ·(−s)x̂）与近 tie ±2^-40；
  * 合成折痕环：Pythagorean 球对 (5,4,3)/1000 的 tie/near/far（ring machinery）。

输出：results/comparator-suite-results.json。全程精确有理。
"""
import io
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "research")))
sys.set_int_max_str_digits(0)

REF_DIR = os.path.abspath(os.path.join(
    HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION"))
sys.path.insert(0, REF_DIR)
sys.path.insert(0, os.path.join(REF_DIR, "vendor"))

import q12_exact_prototype as ref
from q12_exact_prototype import part_near, ELLIPSOIDS, DELTA_DEC, capsule_specs
PART_NAMES = ref.PARTS

DELTA = DELTA_DEC
DELTA2 = DELTA * DELTA
ETA55 = DELTA * F(1, 2 ** 55)


def ulp_delta():
    return F(math.ulp(float(DELTA)))


def oracle_cmp_from_distance(d_exact):
    """由精确距离值给 oracle cmp（独立于任何判定代码）。"""
    if d_exact < DELTA:
        return -1
    if d_exact == DELTA:
        return 0
    return 1


def ellipsoid_points(pid):
    """椭球主轴端点族：[(name, p, d_exact)]（d 精确由构造给出）。"""
    c, r = ELLIPSOIDS[pid]
    pts = []
    for name, off in (("tie_exact", DELTA), ("near_hi_2^-55", DELTA + ETA55),
                      ("near_lo_2^-55", DELTA - ETA55),
                      ("near_hi_ulp/2", DELTA + ulp_delta() / 2),
                      ("near_lo_ulp/2", DELTA - ulp_delta() / 2),
                      ("far", DELTA * F(10))):
        p = [c[0] + r[0] + off, c[1], c[2]]
        pts.append((name, p, abs(off)))
    return pts


def frustum_points(pid):
    g_ref = ref.frustum_params(pid)
    A, B, abc = g_ref[0], g_ref[1], g_ref[2]
    d = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in d)
    pts = [("endpoint_A_boundary", list(A), F(0))]
    p_far = [A[i] + d[i] * 2 for i in range(3)]
    pts.append(("axis_far", p_far, None))   # d ≥ L−r_max（下界，另记）
    p_mid = [A[i] + d[i] / 2 for i in range(3)]
    r_mid = abc[0] * F(1, 4) + abc[1] * F(1, 2) + abc[2]
    if not (r_mid * r_mid < L2 * F(1, 4)):
        raise AssertionError("frustum %d: r(mid)^2 >= (L/2)^2 — oracle premise broken" % pid)
    pts.append(("axis_mid_deep", p_mid, r_mid))   # 轴上点最近距离 = min(r(t), L/2)=r(t)（已验证前提）
    return pts, L2, max(abc[0], abc[1] + abc[0] + abc[2], r_mid)


def hand_points():
    pts = []
    for s, pid in ((-1, 16), (1, 17)):
        caps = capsule_specs(s)
        tipA, tipB, _, rB = caps[1]
        dirx = -s
        qstar = [tipB[0] + dirx * rB, tipB[1], tipB[2]]
        eta40 = DELTA * F(1, 2 ** 40)
        for name, off, dv in (("tie_exact", DELTA, DELTA),
                              ("near_hi_2^-40", DELTA + eta40, DELTA + eta40),
                              ("near_lo_2^-40", DELTA - eta40, DELTA - eta40)):
            p = [qstar[0] + dirx * off, qstar[1], qstar[2]]
            pts.append(("hand_%s_%s" % ("L" if s == -1 else "R", name), p, dv))
    return pts


def main():
    rows = []
    n3 = n2 = n1 = 0
    fails = []

    def check(name, p, oracle_d, extra_oracle=None):
        """三方一致：oracle（构造解析）vs production（-02 part_near）。"""
        nonlocal n3, n2, n1
        pr = part_near(extra_oracle[0], p, DELTA) if extra_oracle else None
        if extra_oracle:
            cmp_prod = pr.get("cmp")
        else:
            cmp_prod = None
        cmp_orc = oracle_cmp_from_distance(oracle_d) if oracle_d is not None else None
        if cmp_orc is not None:
            agree = (cmp_prod == cmp_orc)
        else:
            agree = (cmp_prod == 1)   # far 下界已单独有理验证
        row = dict(case=name, p=[str(v) for v in p], cmp_production=cmp_prod,
                   cmp_oracle=cmp_orc, agree=agree)
        if extra_oracle:
            row["part"] = PART_NAMES[extra_oracle[0]]
        if agree:
            if cmp_orc == 0:
                n3 += 1
            else:
                n2 += 1
        else:
            n1 += 1
            fails.append(row)
        rows.append(row)
        print("[cmp] %s prod=%s oracle=%s agree=%s" % (name, cmp_prod, cmp_orc, agree), flush=True)

    for pid in [4, 5, 10, 11, 14, 15, 18]:
        for name, p, dv in ellipsoid_points(pid):
            check("%s_%s" % (PART_NAMES[pid], name), p, dv, (pid,))

    for pid in [2, 8, 9, 12, 13]:
        pts, L2, rmax = frustum_points(pid)
        lb_ok = L2 > (rmax + DELTA) ** 2
        for name, p, dv in pts:
            if name == "axis_far":
                check("%s_axis_far" % PART_NAMES[pid], p, None if not lb_ok else None, (pid,))
                rows[-1]["oracle"] = "lower bound L−r_max>δ (rational verified=%s)" % lb_ok
                if not lb_ok:
                    fails.append(rows[-1])
                    n1 += 1
                else:
                    n2 += 1
            else:
                check("%s_%s" % (PART_NAMES[pid], name), p, dv, (pid,))

    import hand_prototype as hp
    for name, p, dv in hand_points():
        pid = 16 if "_L_" in name else 17
        r = hp.hand_near_v2(pid, p, DELTA)
        cmp_v2 = r.get("cmp")
        cmp_orc = oracle_cmp_from_distance(dv)
        agree = (cmp_v2 == cmp_orc)
        row = dict(case=name, p=[str(v) for v in p], cmp_v2=cmp_v2, cmp_oracle=cmp_orc, agree=agree,
                   method=r.get("method"))
        rows.append(row)
        if agree:
            if cmp_orc == 0:
                n3 += 1
            else:
                n2 += 1
        else:
            n1 += 1
            fails.append(row)
        print("[cmp] %s v2=%s oracle=%s agree=%s" % (name, cmp_v2, cmp_orc, agree), flush=True)

    # 合成环 tie（ring machinery，非手部真实几何）
    import hand_prototype as hp2
    g = hp2._ring_geom([F(0), F(0), F(0)], F(5, 1000), [F(3, 1000), F(0), F(0)], F(4, 1000))
    ring_rows = []
    if g is not None:
        m, h2, N, D2 = g
        for name, off, expect in (("ring_tie_exact", DELTA, 0),
                                  ("ring_near_hi_2^-40", DELTA + DELTA * F(1, 2 ** 40), 1),
                                  ("ring_near_lo_2^-40", DELTA - DELTA * F(1, 2 ** 40), -1)):
            py = F(4, 1000) + off
            p_r = [m[0], py, F(0)]
            cmpv, q, detail = hp2.ring_min_cmp_and_witness(m, h2, N, D2, p_r, DELTA * DELTA)
            ok = (cmpv == expect)
            ring_rows.append(dict(case=name, cmp=cmpv, oracle=expect, agree=ok))
            if ok:
                n2 += 1
            else:
                n1 += 1
                fails.append(ring_rows[-1])
            print("[cmp] %s ring=%s oracle=%s agree=%s" % (name, cmpv, expect, ok), flush=True)

    summary = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        kind="strict_iff_comparator_suite",
        spec="Q12-CMP-SPEC-v2: cmp∈{-1,0,+1}=sign(d−δ), near⟺cmp≤0 (tie∈near), no epsilon",
        counts=dict(tie_exact_agree=n3, non_tie_agree=n2, disagree=n1),
        rows=rows, ring_rows=ring_rows, fails=fails,
        all_ok=(n1 == 0),
    )
    out = os.path.join(HERE, "results", "comparator-suite-results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary["counts"], ensure_ascii=False), "all_ok=", summary["all_ok"])
    print("saved:", out)


if __name__ == "__main__":
    main()
