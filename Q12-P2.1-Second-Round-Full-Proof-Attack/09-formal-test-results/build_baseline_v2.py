# -*- coding: utf-8 -*-
"""build_baseline_v2.py — 从 r1.2 冻结基线派生 TV-NEAR 基线 v2（Owner 基线#5 授权）。

冻结包原字节不动（SHA b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf）；
本脚本只读取并派生新文件 baseline-q12-test-vectors-v2.json：
  * TV-NEAR-01 expected.near_boundary: true → false（Owner 基线#5 裁定）；
  * 数学依据（精确算术，binary64 口径）：d = 1 − float64(0.9956698729810778)
    = 19501158428885/4503599627370496，δ_F64 = float64(0.004330127018922193)
    = 624037069724317/144115188075855872，d − δ_F64 = 3/144115188075855872 ≈ +2.08e-17 > 0
    ⟹ |sdf(p)| = d > bandU ⟹ nearBoundaryDiagnostic=false（|sdf|≤bandU 语义，非 tie 规则）；
  * 其余 41 向量期望逐字节照抄冻结基线；
  * 顶层加 baseline_v2 元数据（授权依据、冻结源 SHA、修订明细）。
"""
import copy
import hashlib
import io
import json
import os
import sys

sys.set_int_max_str_digits(0)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(
    HERE, "..", "..", "q12-engineering-readiness-r1.2-evaluated-integrity",
    "q12-test-vectors.json"))
OUT = os.path.join(HERE, "baseline-q12-test-vectors-v2.json")


def main():
    raw = io.open(SRC, "rb").read()
    src_sha = hashlib.sha256(raw).read() if False else hashlib.sha256(raw).hexdigest()
    assert src_sha == "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf", src_sha
    d = json.loads(raw.decode("utf-8"))
    v2 = copy.deepcopy(d)
    changed = []
    for v in v2["vectors"]:
        if v["id"] == "TV-NEAR-01":
            old = v["expected"]["near_boundary"]
            v["expected"]["near_boundary"] = False
            v["baseline_v2_note"] = ("Owner 基线#5 裁定 near_boundary=false；数学依据：binary64 口径下 "
                                     "d=1−p_exact 与 δ_F64 的精确差 = +3/144115188075855872 ≈ +2.08e-17 > 0，"
                                     "|sdf|=d>bandU ⟹ false（非 tie 规则）")
            changed.append(dict(id="TV-NEAR-01", field="expected.near_boundary",
                                frozen=old, v2=False))
    v2["baseline_v2"] = dict(
        derived_from="q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json",
        frozen_source_sha256=src_sha,
        authorization="Owner 基线#5：TV-NEAR-01 near_boundary=false（TV-NEAR-02 仍 false；member/mask_unchanged 不变）",
        changed_vectors=changed,
        all_other_vectors_unchanged=True,
        purpose="供本轮新建正式测试 runner（formal-runner-v2.mjs）读取期望值；冻结包原字节未改动")
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(v2, f, ensure_ascii=False, indent=1)
    # 自校验：除 TV-NEAR-01 外逐向量与冻结一致
    diff = 0
    for a, b in zip(d["vectors"], v2["vectors"]):
        if a["id"] == "TV-NEAR-01":
            assert b["expected"]["near_boundary"] is False
            continue
        if json.dumps(a["expected"], sort_keys=True) != json.dumps(b["expected"], sort_keys=True):
            diff += 1
    assert diff == 0
    print("baseline v2 saved:", OUT)
    print("frozen source SHA verified:", src_sha[:16], "…; changed vectors:", len(changed))


if __name__ == "__main__":
    main()
