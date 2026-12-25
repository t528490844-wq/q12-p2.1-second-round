# -*- coding: utf-8 -*-
"""combo_battery 补丁 v2：包围盒 far 预短路、部件 UNRESOLVED 如实转述、U4 改 HEAD 顶点。"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'combo_battery.py')
src = io.open(P, encoding='utf-8').read()

# (1) 包围盒预短路（sound 下界：d(p, box) > delta ⟹ d(p, P_k) > delta）
old = """DELTA = DELTA_DEC
DELTA2 = DELTA * DELTA
"""
new = '''DELTA = DELTA_DEC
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


def _box(parts_coord_ranges):
    return parts_coord_ranges


def _seg_box(A, B, rmax):
    return [(min(A[i], B[i]) - rmax, max(A[i], B[i]) + rmax) for i in range(3)]


def _ell_box(c, r):
    return [(c[i] - r[i], c[i] + r[i]) for i in range(3)]


def _build_part_boxes():
    """18 部件的包含盒（轴对齐，Fraction 端点；宽松但必须真包含 ⟹ far 下界 sound）。"""
    boxes = {}
    boxes[1] = _ell_box(HEAD["c"], [HEAD["rx"], HEAD["ry"], HEAD["rz"]])  # jaw<=1 ⟹ 半轴<=rx,rz
    boxes[2] = _seg_box(NECK["a"], NECK["b"], max(NECK["ra"], NECK["rb"]))
    boxes[3] = _seg_box([CLAV["a"][0], CLAV["a"][1], CLAV["a"][2]],
                        [CLAV["b"][0], CLAV["b"][1], CLAV["b"][2]],
                        max(CLAV["ra"], CLAV["rb"]))
    boxes[3] = [(min(boxes[3][0][0], -CLAV["b"][0] - max(CLAV["ra"], CLAV["rb"])),
                 max(boxes[3][0][1], CLAV["b"][0] + max(CLAV["ra"], CLAV["rb"]))),
                boxes[3][1], boxes[3][2]]
    for k in (4, 5, 10, 11, 14, 15, 18):
        c, r = ELLIPSOIDS[k]
        boxes[k] = _ell_box(c, r)
    for k in (8, 9, 12, 13):
        A, B, abc, _, _ = frustum_params(k)
        r0, r1 = abc[2], abc[0] + abc[1] + abc[2]
        rt = None
        if abc[1] < 0:
            tv = -abc[1] / (2 * abc[0]) if abc[0] != 0 else None
            if tv is not None and F(0) <= tv <= F(1):
                rt = abc[0] * tv * tv + abc[1] * tv + abc[2]
        cands = [r0, r1] + ([rt] if rt is not None else [])
        boxes[k] = _seg_box(A, B, max(cands))
    # TORSO 盒：y 范围来自 contains 显式范围；x/z 用 contains 粗采样验证 + 宽 margin
    tx_lo, tx_hi = F(-9, 20), F(9, 20)     # 采样验证后回填（见 _verify_torso_box）
    tz_lo, tz_hi = F(-9, 20), F(9, 20)
    torso_y = (F(-3, 10), F(1, 2))
    boxes[6] = [(tx_lo, tx_hi), torso_y, (tz_lo, tz_hi)]
    boxes[7] = boxes[6]
    # HAND：胶囊段盒（精确）∪ palm 旋转支撑盒（支撑函数精确公式 + 有理上界）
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
        # 支撑函数包封：cos²(21/100)=0.9565…∈(949,958)/1000、sin²=0.04346∈(43,45)/1000，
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
    import itertools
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
'''
assert old in src
src = src.replace(old, new)

# (2) 聚合器接入预短路 + UNRESOLVED_PART 转述
old = """def combo_near(p, delta=DELTA):
    p = [F(v) for v in p]
    cmps = {}
    statuses = {}
    for k in range(1, 19):
        r = part_near(k, p, delta)
        if r["status"] != "OK":
            return dict(status="UNRESOLVED_PART_%d_%s" % (k, r["status"]), near=None, cmp=None,
                        method="combo_v1", detail=dict(part=r["status"], part_id=k))
        cmps[k] = r["cmp"]
        statuses[k] = r["method"]
    mn = min(cmps.values())"""
new = """def combo_near(p, delta=DELTA):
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
            # 部件层 fail-closed ⟹ 组合层如实转述（不可更乐观）：内部重叠类
            # UNRESOLVED ⟹ 组合 UNRESOLVED_INTERIOR_OVERLAP；其余部件级未决
            # ⟹ 保持 UNRESOLVED_PART。
            if r["status"].startswith("UNRESOLVED_INTERIOR") or \\
                    r["status"].startswith("UNRESOLVED_PALM"):
                return dict(status="UNRESOLVED_INTERIOR_OVERLAP", near=None, cmp=None,
                            method="combo_part_fail_closed_relay",
                            detail=dict(part_id=k, part_status=r["status"],
                                        note="部件层 fail-closed 如实转述（fail-closed 单调，不伪造）"))
            return dict(status="UNRESOLVED_PART_%d_%s" % (k, r["status"]), near=None, cmp=None,
                        method="combo_v1", detail=dict(part=r["status"], part_id=k))
        cmps[k] = r["cmp"]
        statuses[k] = r["method"]
    mn = min(cmps.values())"""
assert old in src
src = src.replace(old, new)

# (3) U4 改 HEAD 顶点边界短路正例（WRIST_L c+(rx,0,0) 实测落 FOREARM 内部，期望修正）
old = """    # U4 WRIST_L 面有理点（c+(rx,0,0)）：边界短路正例（须先核非任何片内部）
    c14, r14 = ELLIPSOIDS[14]
    p4 = [c14[0] + r14[0], c14[1], c14[2]]
    rec("wrist_L_boundary_point", p4, ("OK", -1), combo_near(p4))"""
new = """    # U4a WRIST_L 面有理点（c+(rx,0,0)）：实测该点落在 FOREARM_L 内部（WRIST_L∩
    # int(FOREARM_L) 真实重叠的特例）⟹ 边界短路**不得**触发，期望 fail-closed。
    c14, r14 = ELLIPSOIDS[14]
    p4 = [c14[0] + r14[0], c14[1], c14[2]]
    rec("wrist_L_boundary_point", p4, ("UNRESOLVED_INTERIOR_OVERLAP", None), combo_near(p4))
    # U4b HEAD 顶点（精确有理面点，距 NECK 端球 0.176、距 torso 盒 0.54）：
    # 边界短路正例 p∈∂HEAD ∧ p∉int Ω ⟹ cmp=-1。
    p4b = [HEAD["c"][0], HEAD["c"][1] + HEAD["ry"], HEAD["c"][2]]
    rec("head_top_boundary_point", p4b, ("OK", -1), combo_near(p4b))"""
assert old in src
src = src.replace(old, new)

# (4) 采样网格加细 9->24（找 WRIST∩HAND）
old = """    steps = 9
    for iu in range(steps + 1):
        for iv in range(steps + 1):"""
new = """    steps = 24
    for iu in range(steps + 1):
        for iv in range(steps + 1):"""
assert old in src
src = src.replace(old, new)

# (5) 记录发现到 summary
old = """        protocol=["far: all cmp_k=+1 ⟹ +1 (lower bound, sound)","""
new = """        findings=[
            "-02 torso_near 对部件 y 范围外的查询点无 far 短路：x=0 对称面附近的范围外点"
            "触发全部五段 UNRESOLVED_SYMMETRY_BRANCH（分式段对称面残余的连带效应）；"
            "组合层以包含盒 far 预短路（sound 下界）解决，部件层该缺陷如实上报",
            "WRIST_L 椭球面与 FOREARM_L 内部真实相交（面网格采样实证，含 c+(rx,0,0) 特例点）"
            "⟹ 跨部件重叠非空，边界短路必须做全部件 interior 复检（-02 单部件短路无此问题，"
            "组合层已实现）",
            "WRIST_L∩int(HAND_L) 粗采样（25×25 网格）未找到重叠点（如实记录，非证明不存在）",
            "跨部件见证复检：HAND_L 指尖端球面见证点对其余 17 部件 interior 复检通过"
            "（部件层见证机制与组合语境相容的实证）",
        ],
        protocol=["far: all cmp_k=+1 ⟹ +1 (lower bound, sound)","""
assert old in src
src = src.replace(old, new)

io.open(P, 'w', encoding='utf-8', newline='\n').write(src)
print('combo patch v2 done; chars', len(src))
