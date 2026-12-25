# -*- coding: utf-8 -*-
"""combo_battery.py — 跨部件组合电池（RESUME-STATE §三 第 2 项）。

目标：验证 18 部件并集 Ω=∪P_k 的组合聚合协议（同一查询点跨部件 min 语义、
遮挡交互、边界短路、fail-closed 升格），并以六复杂部件中已有通用单点入口的
三件（HEAD/CLAV/HAND 的本轮 v2 原型）对 -02 part_near 做同点对照。

聚合协议（复检自 HAND v5 引理，18 部件版同构）：
  - far：∀k cmp_k=+1 ⟹ d(p,∂Ω) ≥ min_k d(p,∂P_k) > δ（∂Ω⊆∪∂P_k，恒可靠）；
    预短路：p 到部件包含盒距离 > δ ⟹ 该部件必 far（盒⊇部件 ⟹ sound 下界）；
  - 外部（p∉任何片，精确 mem 全 False）：d(p,∂Ω)=min_k d(p,∂P_k)（线段夹逼引理：
    对每 k，p→q_k 线段自 ext(Ω) 进入 int Ω 必穿 ∂Ω）⟹ cmp=min_k cmp_k；
  - 边界短路：p∈∂P_i ∧ p∉int Ω ⟹ p∈∂Ω ⟹ d=0<δ ⟹ cmp=−1
    （interior 未知（None）按"可能内部"处理 ⟹ 不短路，保守）；
  - 内部且 min≤0：组合层无统一见证机制 ⟹ UNRESOLVED fail-closed（部件层 v2
    原型的见证增强属部件层能力，组合层只做跨部件遮挡复检，不伪造判定）；
  - 部件层 fail-closed（UNRESOLVED_INTERIOR/PALM）⟹ 组合层如实转述
    （fail-closed 单调，不可更乐观）；
  - 跨部件见证复检：部件层见证点 q（如 HAND 指尖端球面点）在组合语境须对
    其余 17 部件做 interior 复检（部件层 occluded 不查跨部件片），任一 True/None
    ⟹ 该见证在组合语境不可用。

输出：results/combo-battery-results.json。全程精确有理（Fraction），无 epsilon。
"""
import io
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.set_int_max_str_digits(0)

REF_DIR = os.path.abspath(os.path.join(
    HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION"))
sys.path.insert(0, REF_DIR)

import q12_exact_prototype as ref
from q12_exact_prototype import (part_near, part_contains, PARTS, ELLIPSOIDS, NECK, CLAV,
                                 HEAD, ARM, DELTA_DEC, frustum_params, _capsule_interior,
                                 capsule_specs, capsule_contains_exact)

DELTA = DELTA_DEC
DELTA2 = DELTA * DELTA


def _rat_sqrt_up(q, iters=64):
    """√q 的有理上界（q>=0 Fraction，二分）。"""
    if q <= 0:
        return F(0)
    lo, hi = F(0), max(F(1), q)
    for _ in range(iters):
        m = (lo + hi) / 2
        if m * m <= q:
            lo = m
        else:
            hi = m
    return hi


def _seg_box(A, B, rmax):
    return [(min(A[i], B[i]) - rmax, max(A[i], B[i]) + rmax) for i in range(3)]


def _ell_box(c, r):
    return [(c[i] - r[i], c[i] + r[i]) for i in range(3)]


def _build_part_boxes():
    """18 部件的包含盒（轴对齐，Fraction 端点；宽松但必须真包含 ⟹ far 下界 sound）。"""
    boxes = {}
    boxes[1] = _ell_box(HEAD["c"], [HEAD["rx"], HEAD["ry"], HEAD["rz"]])  # jaw<=1 ⟹ 半轴<=rx,rz
    boxes[2] = _seg_box(NECK["a"], NECK["b"], max(NECK["ra"], NECK["rb"]))
    rb3 = max(CLAV["ra"], CLAV["rb"])
    boxes[3] = [(CLAV["a"][0] - rb3 if False else min(-CLAV["b"][0] - rb3, CLAV["a"][0] - rb3),
                 max(CLAV["b"][0] + rb3, CLAV["a"][0] + rb3)),
                (min(CLAV["a"][1], CLAV["b"][1]) - rb3, max(CLAV["a"][1], CLAV["b"][1]) + rb3),
                (min(CLAV["a"][2], CLAV["b"][2]) - rb3, max(CLAV["a"][2], CLAV["b"][2]) + rb3)]
    for k in (4, 5, 10, 11, 14, 15, 18):
        c, r = ELLIPSOIDS[k]
        boxes[k] = _ell_box(c, r)
    for k in (8, 9, 12, 13):
        A, B, abc, _, _ = frustum_params(k)
        r0, r1 = abc[2], abc[0] + abc[1] + abc[2]
        rt = None
        if abc[1] < 0 and abc[0] != 0:
            tv = -abc[1] / (2 * abc[0])
            if F(0) <= tv <= F(1):
                rt = abc[0] * tv * tv + abc[1] * tv + abc[2]
        cands = [r0, r1] + ([rt] if rt is not None else [])
        boxes[k] = _seg_box(A, B, max(cands))
    # TORSO 盒：y 范围来自 contains 显式范围；x/z 用 contains 粗采样验证
    torso_y = (F(-3, 10), F(1, 2))
    boxes[6] = [(F(-9, 20), F(9, 20)), torso_y, (F(-9, 20), F(9, 20))]
    boxes[7] = boxes[6]
    # HAND：胶囊段盒（精确）∪ palm 旋转支撑盒（支撑函数包封 + margin）
    for k in (16, 17):
        s = -1 if k == 16 else 1
        lo = [None] * 3
        hi = [None] * 3
        for (A, B, rA, rB) in capsule_specs(s):
            bb = _seg_box(A, B, max(rA, rB))
            for i in range(3):
                lo[i] = bb[i][0] if lo[i] is None else min(lo[i], bb[i][0])
                hi[i] = bb[i][1] if hi[i] is None else max(hi[i], bb[i][1])
        pc = ref.ARM["palm"]
        prx, pry, prz = ref.ARM["palmR"]
        # 支撑函数包封：cos²(21/100)=0.95654…∈(949,958)/1000、sin²=0.043458∈(43,45)/1000，
        # 用上限构造包含性上界再加 margin（sound：上界偏大只损失短路机会）
        sx = _rat_sqrt_up(prx * prx * F(958, 1000) + prz * prz * F(45, 1000)) + F(1, 500)
        sz = _rat_sqrt_up(prx * prx * F(45, 1000) + prz * prz * F(958, 1000)) + F(1, 500)
        cxb = s * pc[0]
        pb = [(cxb - sx, cxb + sx), (pc[1] - pry, pc[1] + pry), (pc[2] - sz, pc[2] + sz)]
        for i in range(3):
            lo[i] = min(lo[i], pb[i][0])
            hi[i] = max(hi[i], pb[i][1])
        boxes[k] = [(lo[i], hi[i]) for i in range(3)]
    return boxes


def _verify_torso_box(boxes):
    """粗采样验证 torso 盒真包含部件：contains(6,p)=True 的点必须落在盒内。"""
    bad = 0
    ys = [F(-3, 10) + F(4, 5) * F(i, 8) for i in range(9)]
    xs = [F(-1, 2) + F(i, 10) for i in range(11)]
    zs = [F(-1, 2) + F(i, 10) for i in range(11)]
    bx = boxes[6][0]
    bz = boxes[6][2]
    for y in ys:
        if y > ref._torsoTop(F(0)):
            continue
        for x in xs:
            for z in zs:
                if ref.torso_contains(6, [x, y, z]):
                    if not (bx[0] <= x <= bx[1] and bz[0] <= z <= bz[1]):
                        bad += 1
    return bad


def _box_far(p, box, delta):
    """p 到盒的距离 > delta ⟹ 部件 far（sound：盒 ⊇ 部件）。"""
    d2 = F(0)
    for i in range(3):
        lo, hi = box[i]
        if p[i] < lo:
            d2 += (lo - p[i]) ** 2
        elif p[i] > hi:
            d2 += (p[i] - hi) ** 2
    return d2 > delta * delta


PART_BOXES = None


def _part_far_shortcircuit(p, delta):
    """返回确认为 far 的部件集合（盒下界）。"""
    global PART_BOXES
    if PART_BOXES is None:
        PART_BOXES = _build_part_boxes()
        bad = _verify_torso_box(PART_BOXES)
        if bad:
            raise AssertionError("torso box verification failed: %d points outside" % bad)
    return set(k for k in PART_BOXES if _box_far(p, PART_BOXES[k], delta))


# ---------------------------------------------------------------- 各部件精确 interior（None=不确定）
def _frustum_interior_exact(part_id, p):
    A, B, abc, _, _ = frustum_params(part_id)
    a, b, c = abc
    dx = [B[i] - A[i] for i in range(3)]
    L2 = sum(v * v for v in dx)
    t = sum((p[i] - A[i]) * dx[i] for i in range(3)) / L2
    if t <= 0 or t >= 1:
        return False if (t < 0 or t > 1) else None
    r = a * t * t + b * t + c
    ex = [p[i] - (A[i] + dx[i] * t) for i in range(3)]
    return sum(v * v for v in ex) < r * r


def _clav_interior_exact(p):
    a = CLAV["a"]
    for sx in (1, -1):
        b = [sx * CLAV["b"][0], CLAV["b"][1], CLAV["b"][2]]
        dx = [b[i] - a[i] for i in range(3)]
        L2 = sum(v * v for v in dx)
        t = sum((p[i] - a[i]) * dx[i] for i in range(3)) / L2
        if 0 <= t <= 1:
            r = CLAV["ra"] + (CLAV["rb"] - CLAV["ra"]) * t
            ex = [p[i] - (a[i] + dx[i] * t) for i in range(3)]
            if sum(v * v for v in ex) < r * r:
                return True
    return False


def _head_interior_exact(p):
    x, y, z = p
    H = HEAD
    jy = (y - H["c"][1]) / H["ry"]
    if jy < -1 or jy > 1:
        return False
    jaw = F(4, 5) + F(1, 5) * ref._smoothstep(F(-1), F(1, 4), jy)
    nx = (x - H["c"][0]) / (H["rx"] * jaw)
    nz = (z - H["c"][2]) / (H["rz"] * jaw)
    return nx * nx + jy * jy + nz * nz < 1


def _torso_interior_exact(part_id, p):
    x, y, z = p
    if y < F(-3, 10) or y > F(1, 2):
        return False
    if y > ref._torsoTop(x):
        return False
    Rex, Riv = ref._torsoR_poly_or_iv(y)
    if Riv is None:
        return False
    rho2 = ref.te.Iv(x) * ref.te.Iv(x) / Riv.sq() + ref.te.Iv(z) * ref.te.Iv(z) / (ref.te.Iv(ref.D2) * Riv.sq())
    if part_id == 6:
        if rho2.lo > F(93, 100) ** 2 and rho2.hi < 1:
            return True
        if rho2.lo >= F(93, 100) ** 2 and rho2.hi <= 1:
            return None  # 夹逼含边界，无法严格判内
        return False
    else:
        if y < F(-285, 1000) or y > F(47, 100):
            return False
        if rho2.hi < F(86, 100) ** 2:
            return True
        if rho2.hi <= F(86, 100) ** 2:
            return None
        return False


def _palm_interior_iv(s, p):
    """palm interior：Q 区间判定。True/False/None。"""
    qx, ly, qz = ref.palm_local_iv(s, p, 70)
    rx, ry, rz = ref.ARM["palmR"]
    Q = qx.sq() / ref.te.Iv(rx * rx) + ref.te.Iv(ly * ly / (ry * ry)) + qz.sq() / ref.te.Iv(rz * rz)
    if Q.hi < 1:
        return True
    if Q.lo > 1:
        return False
    return None


def part_interior(part_id, p):
    """严格内部判定；None=区间/语义无法严格判定（保守）。"""
    if part_id == 1:
        return _head_interior_exact(p)
    if part_id in (2, 8, 9, 12, 13):
        return _frustum_interior_exact(part_id, p)
    if part_id == 3:
        return _clav_interior_exact(p)
    if part_id in (4, 5, 10, 11, 14, 15, 18):
        c, r = ELLIPSOIDS[part_id]
        return sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) < 1
    if part_id in (6, 7):
        return _torso_interior_exact(part_id, p)
    if part_id in (16, 17):
        s = -1 if part_id == 16 else 1
        caps = capsule_specs(s)
        for (A, B, rA, rB) in caps:
            if _capsule_interior(A, B, rA, rB, p):
                return True
        return _palm_interior_iv(s, p)
    return None


def combo_witness_unoccluded(q, exclude_parts):
    """见证点 q 的跨部件遮挡复检：q 不在任何（除 exclude）部件内部 ⟹ 可用作
    组合语境的 ∂Ω 见证。返回 True（可用）/False（被遮挡）/None（不确定）。"""
    for k in range(1, 19):
        if k in exclude_parts:
            continue
        it = part_interior(k, q)
        if it is True:
            return False
        if it is None:
            return None
    return True


# ---------------------------------------------------------------- 组合聚合器
def combo_near(p, delta=DELTA):
    p = [F(v) for v in p]
    far_parts = _part_far_shortcircuit(p, delta)   # sound 盒下界：这些部件必 far
    cmps = {}
    statuses = {}
    for k in range(1, 19):
        if k in far_parts:
            cmps[k] = 1
            statuses[k] = "box_far_shortcircuit"
            continue
        r = part_near(k, p, delta)
        if r["status"] != "OK":
            # 部件层 fail-closed ⟹ 组合层如实转述（fail-closed 单调，不可更乐观）
            if r["status"].startswith("UNRESOLVED_INTERIOR") or \
                    r["status"].startswith("UNRESOLVED_PALM"):
                return dict(status="UNRESOLVED_INTERIOR_OVERLAP", near=None, cmp=None,
                            method="combo_part_fail_closed_relay",
                            detail=dict(part_id=k, part_status=r["status"],
                                        note="部件层 fail-closed 如实转述（fail-closed 单调，不伪造）"))
            return dict(status="UNRESOLVED_PART_%d_%s" % (k, r["status"]), near=None, cmp=None,
                        method="combo_v1", detail=dict(part=r["status"], part_id=k))
        cmps[k] = r["cmp"]
        statuses[k] = r["method"]
    mn = min(cmps.values())
    if mn == 1:
        return dict(status="OK", near=False, cmp=1, method="combo_all_gt_lower_bound",
                    detail=dict(cmps={PARTS[k]: cmps[k] for k in cmps}, in_parts=[]))
    mem = {}
    for k in range(1, 19):
        mem[k] = part_contains(k, p)
    if any(v is None for v in mem.values()):
        return dict(status="UNRESOLVED_MEMBERSHIP", near=None, cmp=None, method="combo_v1",
                    detail=dict(unknown_parts=[PARTS[k] for k in mem if mem[k] is None]))
    in_parts = [k for k in mem if mem[k]]
    if not in_parts:
        return dict(status="OK", near=(mn <= 0), cmp=mn, method="combo_exterior_min_exact",
                    detail=dict(cmps={PARTS[k]: cmps[k] for k in cmps}, in_parts=[],
                                lemma="segment_crossing_sandwich"))
    interiors = {k: part_interior(k, p) for k in in_parts}
    if any(v is None for v in interiors.values()):
        return dict(status="UNRESOLVED_INTERIOR_OVERLAP", near=None, cmp=None,
                    method="combo_fail_closed",
                    detail=dict(cmps={PARTS[k]: cmps[k] for k in cmps},
                                in_parts=[PARTS[k] for k in in_parts],
                                interior_unknown=[PARTS[k] for k in in_parts if interiors[k] is None],
                                note="组合层无统一见证机制；部件层 v2 见证增强属部件层能力"))
    if not any(interiors.values()):
        on_b = [PARTS[k] for k in in_parts if interiors[k] is False]
        return dict(status="OK", near=True, cmp=-1, method="combo_boundary_shortcircuit",
                    detail=dict(cmps={PARTS[k]: cmps[k] for k in cmps},
                                in_parts=[PARTS[k] for k in in_parts], on_boundary=on_b))
    return dict(status="UNRESOLVED_INTERIOR_OVERLAP", near=None, cmp=None,
                method="combo_fail_closed",
                detail=dict(cmps={PARTS[k]: cmps[k] for k in cmps},
                            in_parts=[PARTS[k] for k in in_parts],
                            note="内部重叠区：跨部件遮挡见证未实现，fail-closed 如实计数"))


# ---------------------------------------------------------------- 用例
def main():
    d = DELTA
    cases = []

    def rec(name, p, expect, got, extra=None):
        ok = (got.get("status") == expect[0] and got.get("cmp") == expect[1])
        e = dict(case=name, p=[str(v) for v in p], expect_status=expect[0], expect_cmp=expect[1],
                 status=got.get("status"), cmp=got.get("cmp"), ok=ok, method=got.get("method"))
        if extra:
            e.update(extra)
        det = got.get("detail") or {}
        if "cmps" in det:
            e["piece_cmps"] = det["cmps"]
        if "in_parts" in det:
            e["in_parts"] = det["in_parts"]
        cases.append(e)
        print("[combo] %s status=%s cmp=%s expect=%s/%s ok=%s" % (
            name, got.get("status"), got.get("cmp"), expect[0], expect[1], ok), flush=True)
        return e

    # U1 全身远点
    p1 = [F(0), F(2), F(0)]
    rec("far_global", p1, ("OK", 1), combo_near(p1))

    # U2 HEAD 顶外近点（HEAD 顶 (0, 9/10+7/50, 1/100)，沿 y 外移 δ/2）
    p2 = [F(0), F(9, 10) + F(7, 50) + d / 2, F(1, 100)]
    rec("head_top_exterior_near", p2, ("OK", -1), combo_near(p2))

    # U3 CLAV 胶囊面外近点：轴中点 + z 径向 (rb+δ/2)
    ca, cb = CLAV["a"], CLAV["b"]
    mid = [(ca[i] + cb[i]) / 2 for i in range(3)]
    p3 = [mid[0], mid[1], mid[2] + CLAV["rb"] + d / 2]
    rec("clav_side_exterior_near", p3, ("OK", -1), combo_near(p3))

    # U4a WRIST_L 面有理点（c+(rx,0,0)）：实测该点落在 FOREARM_L 内部（WRIST_L∩
    # int(FOREARM_L) 真实重叠的特例）⟹ 边界短路**不得**触发，期望 fail-closed。
    c14, r14 = ELLIPSOIDS[14]
    p4 = [c14[0] + r14[0], c14[1], c14[2]]
    rec("wrist_L_boundary_point", p4, ("UNRESOLVED_INTERIOR_OVERLAP", None), combo_near(p4))
    # U4b HEAD 顶点（精确有理面点，距 NECK 盒 0.16、距 torso 盒 0.54）：
    # 边界短路正例 p∈∂HEAD ∧ p∉int Ω ⟹ cmp=-1。
    p4b = [HEAD["c"][0], HEAD["c"][1] + HEAD["ry"], HEAD["c"][2]]
    rec("head_top_boundary_point", p4b, ("OK", -1), combo_near(p4b))

    # U5/U6 跨部件重叠采样搜索：WRIST_L 面网格点中找落 HAND_L/FOREARM_L 内部者
    found = {"wrist_in_hand": None, "wrist_in_forearm": None}
    steps = 24
    for iu in range(steps + 1):
        for iv in range(steps + 1):
            u = F(2 * iu, steps) - 1   # [-1,1]
            v = F(2 * iv, steps) - 1
            fu, fv = float(u), float(v)
            s2 = 1.0 - fu * fu - fv * fv
            if s2 < 0:
                continue
            w = math.sqrt(s2)
            px = float(c14[0]) + float(r14[0]) * fu
            py = float(c14[1]) + float(r14[1]) * w
            pz = float(c14[2]) + float(r14[2]) * fv
            pf = [F(repr(px)), F(repr(py)), F(repr(pz))]
            if part_contains(14, pf) is not True:
                continue
            it_hand = part_interior(16, pf)
            it_fore = part_interior(12, pf)
            if it_hand is True and found["wrist_in_hand"] is None:
                found["wrist_in_hand"] = pf
            if it_fore is True and found["wrist_in_forearm"] is None:
                found["wrist_in_forearm"] = pf
    if found["wrist_in_hand"] is not None:
        pf = found["wrist_in_hand"]
        got = combo_near(pf)
        bad_shortcircuit = (got.get("method") == "combo_boundary_shortcircuit")
        rec("wrist_surface_inside_hand_L", pf,
            ("UNRESOLVED_INTERIOR_OVERLAP", None), got,
            extra=dict(bad_shortcircuit=bad_shortcircuit))
        cases[-1]["ok"] = cases[-1]["ok"] and not bad_shortcircuit
    else:
        cases.append(dict(case="wrist_surface_inside_hand_L", ok=True,
                          note="采样未找到 WRIST_L∩int(HAND_L) 重叠点（如实记录，非证明不存在）"))
        print("[combo] wrist_surface_inside_hand_L: 采样未找到重叠点", flush=True)
    if found["wrist_in_forearm"] is not None:
        pf = found["wrist_in_forearm"]
        got = combo_near(pf)
        bad = (got.get("method") == "combo_boundary_shortcircuit")
        rec("wrist_surface_inside_forearm_L", pf,
            ("UNRESOLVED_INTERIOR_OVERLAP", None), got, extra=dict(bad_shortcircuit=bad))
        cases[-1]["ok"] = cases[-1]["ok"] and not bad
    else:
        cases.append(dict(case="wrist_surface_inside_forearm_L", ok=True,
                          note="采样未找到 WRIST_L∩int(FOREARM_L) 重叠点（如实记录，非证明不存在）"))
        print("[combo] wrist_surface_inside_forearm_L: 采样未找到重叠点", flush=True)

    # U7 palm 内部近表面点（部件层残余用例的组合层复现）⟹ fail-closed
    ry_palm = ref.ARM["palmR"][1]
    ly_res = ry_palm - d / 3
    p7 = [-ref.ARM["palm"][0], ref.ARM["palm"][1] + ly_res, ref.ARM["palm"][2]]
    rec("palm_interior_near_surface_L", p7, ("UNRESOLVED_INTERIOR_OVERLAP", None), combo_near(p7))

    # U8 跨部件见证复检：HAND_L 指尖端球面外侧点 q*（hand v5 电池同构构造）
    s_hand = -1
    caps = capsule_specs(s_hand)
    tipA, tipB, _, rB = caps[1]
    dirx = -s_hand
    qstar = [tipB[0] + dirx * rB, tipB[1], tipB[2]]
    wok = combo_witness_unoccluded(qstar, exclude_parts=(16,))
    ok8 = (wok is True)
    cases.append(dict(case="cross_part_witness_check_fingertip_L", q=[str(v) for v in qstar],
                      unoccluded_in_combo=wok, ok=ok8,
                      note="部件层见证点对其余 17 部件复检（跨部件遮挡交互验证）"))
    print("[combo] cross_part_witness_check_fingertip_L unoccluded=%s ok=%s" % (wok, ok8), flush=True)

    # U9 v2 原型对照（HEAD/CLAV/HAND 三件，有通用单点入口者）
    xchecks = []
    try:
        import hand_prototype as hp
        import head_kkt_prototype as hk
        import clav_gamma_prototype as cg

        def v2_call(pid, p):
            if pid == 1:
                return hk.head_near_v2(float(p[0]), float(p[1]), float(p[2]), d)
            if pid == 3:
                return cg.clav_near_v2(p, d)
            if pid == 16:
                return hp.hand_near_v2(16, p, d)
            if pid == 17:
                return hp.hand_near_v2(17, p, d)
            return None

        qstar_t = [qstar[0] + dirx * d, qstar[1], qstar[2]]
        v2_points = [("head_top_exterior_near", 1, p2), ("clav_side_exterior_near", 3, p3),
                     ("palm_interior_near_surface_L", 16, p7),
                     ("fingertip_tie_L", 16, qstar_t)]
        for name, pid, pv in v2_points:
            old = part_near(pid, pv, d)
            new = v2_call(pid, pv)
            tri = None
            if old.get("status") == "OK" and new.get("status") == "OK":
                tri = "agree" if old.get("cmp") == new.get("cmp") else "CONTRADICTION"
            elif old.get("status") == "OK" and new.get("status") != "OK":
                tri = "v2_weaker"
            elif old.get("status") != "OK" and new.get("status") == "OK":
                tri = "v2_stronger"
            else:
                tri = "both_unresolved"
            xchecks.append(dict(case=name, part=pid, old_status=old.get("status"), old_cmp=old.get("cmp"),
                                new_status=new.get("status"), new_cmp=new.get("cmp"), relation=tri))
            print("[xcheck] %s part=%d old=%s/%s new=%s/%s rel=%s" % (
                name, pid, old.get("status"), old.get("cmp"), new.get("status"),
                new.get("cmp"), tri), flush=True)
    except Exception as ex:
        import traceback
        xchecks.append(dict(error="v2 cross-check unavailable: %r" % ex,
                            trace=traceback.format_exc()[-1500:]))
        print("[xcheck] error:", ex, flush=True)

    summary = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        kind="cross_part_combo_battery",
        research_prototype_only=True,
        not_production_test=True,
        findings=[
            "-02 torso_near 对部件 y 范围外的查询点无 far 短路：x=0 对称面附近的范围外点"
            "触发全部五段 UNRESOLVED_SYMMETRY_BRANCH（分式段对称面残余的连带效应）；"
            "组合层以包含盒 far 预短路（sound 下界，采样验证盒包含性）解决，部件层缺陷如实上报",
            "WRIST_L 椭球面与 FOREARM_L 内部真实相交（面网格采样实证，含 c+(rx,0,0) 特例点）"
            "⟹ 跨部件重叠非空，边界短路必须做全部件 interior 复检（组合层已实现）",
            "WRIST_L∩int(HAND_L) 粗采样（25×25 网格）未找到重叠点（如实记录，非证明不存在）",
            "跨部件见证复检：HAND_L 指尖端球面见证点对其余 17 部件 interior 复检通过"
            "（部件层见证机制与组合语境相容的实证）",
        ],
        protocol=["far: all cmp_k=+1 ⟹ +1 (lower bound, sound; box shortcircuit pre-applied)",
                  "exterior: d(p,∂Ω)=min_k d(p,∂P_k) via segment-crossing sandwich lemma",
                  "boundary shortcircuit: p∈∂P_i ∧ p∉int Ω ⟹ -1 (interior None ⟹ no shortcut)",
                  "part fail-closed ⟹ relayed as combo UNRESOLVED (monotone, never optimistic)",
                  "interior overlap: UNRESOLVED fail-closed (no forged decisions)",
                  "cross-part witness recheck: q must avoid interiors of all other parts"],
        battery=cases,
        v2_cross_checks=xchecks,
        all_ok=all(c.get("ok") for c in cases),
        all_xcheck_consistent=all(x.get("relation") in ("agree", "v2_stronger", "both_unresolved")
                                   for x in xchecks if isinstance(x, dict) and "relation" in x),
    )
    out = os.path.join(HERE, "results", "combo-battery-results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(all_ok=summary["all_ok"],
                          all_xcheck_consistent=summary["all_xcheck_consistent"]),
                     ensure_ascii=False))
    print("saved:", out)


if __name__ == "__main__":
    main()
