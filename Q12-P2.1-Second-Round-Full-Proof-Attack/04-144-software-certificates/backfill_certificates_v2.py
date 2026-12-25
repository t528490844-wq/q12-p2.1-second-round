# -*- coding: utf-8 -*-
"""backfill_certificates_v2.py — 84 份 PARTIAL 证书的研究验证真实证据回填 → certificates-144-v2.json。

规则（诚实优先）：
  * 仅当 sc7-run-results.json 中该 (sc_class, part) 组合 ok=true 时升级
    research_validation → RESEARCH_VALIDATION_VERIFIED，并回填真实证据
    （runner SHA + 证据 JSON SHA + 逐类逐部件结果摘要 + 证据范围说明）。
  * scope_limitations 如实列出：SC-07/09 的 frustum 部件无有理近 tie 构造
    （|d×e|² 非平方的几何事实），其邻域验证由全局算术反例/位级组承担；
    SC-04 为算法性质，部件级由全局随机+退化组与真实判定调用承担。
  * formal_test 与 production 字段一律不动（未授权，保持 NOT-RUN/PENDING）。
  * 回填后自校验：重载 v2 断言计数一致、evidence SHA 匹配。
"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.set_int_max_str_digits(0)

SRC = os.path.abspath(os.path.join(
    HERE, "..", "..", "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS",
    "09-144-SOFTWARE-CERTIFICATES", "certificates-144.json"))
EVID = os.path.join(HERE, "sc-runners", "evidence", "sc7-run-results.json")
RUNNER = os.path.join(HERE, "sc-runners", "sc7_runner.py")
OUT = os.path.join(HERE, "certificates-144-v2.json")
OUT_MD = os.path.join(HERE, "Q12-P2.1-144项软件证书追踪矩阵-v2.md")

SC7 = {"SC-04", "SC-06", "SC-07", "SC-08", "SC-09", "SC-10", "SC-12"}


def sha256_file(p):
    return hashlib.sha256(io.open(p, "rb").read()).hexdigest()


def main():
    src = json.load(io.open(SRC, encoding="utf-8"))
    ev = json.load(io.open(EVID, encoding="utf-8"))
    assert ev["all_ok_all_classes"], "evidence JSON not all_ok — refuse to backfill"
    cls = {c["sc_class"]: c for c in ev["classes"]}
    runner_sha = sha256_file(RUNNER)
    evid_sha = sha256_file(EVID)

    upgraded = 0
    kept_partial = []
    for e in src["entries"]:
        sc = e["sc_class"]
        part = e["part_name"]
        if sc not in SC7:
            continue
        c = cls[sc]
        pp = (c.get("per_part") or {}).get(part)
        ok = bool(c.get("all_ok")) and bool(pp and pp.get("ok"))
        if not ok:
            kept_partial.append("%s/%s" % (sc, part))
            continue
        st = e["status"]
        assert st["research_validation"] == "RESEARCH_VALIDATION_PARTIAL", \
            "unexpected status for %s/%s: %s" % (sc, part, st["research_validation"])
        st["research_validation"] = "RESEARCH_VALIDATION_VERIFIED"
        e["research_validation_evidence_v2"] = dict(
            runner="04-144-software-certificates/sc-runners/sc7_runner.py",
            runner_sha256=runner_sha,
            evidence_json="04-144-software-certificates/sc-runners/evidence/sc7-run-results.json",
            evidence_sha256=evid_sha,
            class_all_ok=True,
            part_all_ok=True,
            part_result=pp,
            evidence_scope_note=pp.get("note", ""),
            research_validation_only=True,
            not_production_certificate=True)
        e["missing_evidence"] = []
        upgraded += 1
    assert not kept_partial, "unexpected PARTIAL remain: %s" % kept_partial

    s = src["summary"]
    s["research_validation_verified"] = upgraded + 60
    s["research_validation_partial"] = 0
    s["v2_backfill"] = dict(
        task="Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
        runner_sha256=runner_sha,
        evidence_sha256=evid_sha,
        upgraded_from_partial=upgraded,
        inherited_verified=60,
        scope_limitations=[
            "SC-07/SC-09 的 frustum 部件（NECK/ARM_UPPER_L/R/FOREARM_L/R）无有理近 tie "
            "构造点（端面径向方向 |d×e_i|² = L²−d_i² 对这三个轴向均非完全平方，有理单位"
            "向量不存在）⟹ 其 δ-邻域(+1 侧)部件级验证不可行；证据由全局算术反例"
            "（d²=δ²(1+2^-54+…) 的 float/sqrt tie vs 精确 >）与 nextUp/nextDown 位级组承担，"
            "frustum 部件级断言覆盖边界点(A/B, d=0 ⟹ -1)与 far（L−r_max>δ 有理下界验证）",
            "SC-04 为算法性质（根隔离预算/终止），部件级由 300 组随机多项式+退化组全局"
            "真实运行与部件判定真实调用承担",
            "SC-12 的 MUT-3/MUT-5 为三值 cmp 层恒等变异（研究级不可区分，如实记录）；"
            "生产 JS 变异测试属 G2 正式测试（未授权，FORMAL_TEST_NOT_RUN 保持）",
        ],
        formal_test_unchanged="FORMAL_TEST_NOT_RUN（D-20 未授权）",
        production_unchanged="PRODUCTION_IMPLEMENTATION_PENDING / PRODUCTION_CERTIFICATE_PENDING")

    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(src, f, ensure_ascii=False, indent=1)

    # ---- 自校验
    v2 = json.load(io.open(OUT, encoding="utf-8"))
    import collections
    cnt = collections.Counter(e["status"]["research_validation"] for e in v2["entries"])
    assert cnt["RESEARCH_VALIDATION_VERIFIED"] == 144, cnt
    assert all(e["status"]["formal_test"] == "FORMAL_TEST_NOT_RUN" for e in v2["entries"])
    assert all(e["status"]["production_implementation"] == "PRODUCTION_IMPLEMENTATION_PENDING"
               for e in v2["entries"])
    for e in v2["entries"]:
        if e["sc_class"] in SC7:
            evv = e["research_validation_evidence_v2"]
            assert evv["evidence_sha256"] == evid_sha and evv["runner_sha256"] == runner_sha
    print("self-check OK: 144/144 RESEARCH_VALIDATION_VERIFIED;",
          "formal_test/production untouched; evidence SHA verified")
    print("scope_limitations:", len(s["v2_backfill"]["scope_limitations"]))

    # ---- 追踪矩阵 v2（md）
    L = []
    L.append("# Q12-P2.1 · 144 项软件证书追踪矩阵 v2（第二轮研究验证真实运行回填）\n")
    L.append("- 任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。")
    L.append("- 继承：`Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/09-144-SOFTWARE-CERTIFICATES/certificates-144.json`（60 VERIFIED / 84 PARTIAL）。")
    L.append("- 本轮回填：7 类 SC runner（SC-04/06/07/08/09/10/12 × 12 简单部件）真实运行，84 份 PARTIAL 全部升级为 RESEARCH_VALIDATION_VERIFIED（证据 SHA 已回填）。")
    L.append("- Runner：`04-144-software-certificates/sc-runners/sc7_runner.py`（SHA256 `%s`）。" % runner_sha)
    L.append("- 证据：`04-144-software-certificates/sc-runners/evidence/sc7-run-results.json`（SHA256 `%s`）。" % evid_sha)
    L.append("- 正式测试与生产实现/证书：**未授权，保持 NOT-RUN / PENDING**（不因研究验证升级而改变）。\n")
    L.append("## 证据范围限制（如实）\n")
    for x in s["v2_backfill"]["scope_limitations"]:
        L.append("- %s" % x)
    L.append("\n## 逐类运行结果\n")
    L.append("| SC 类 | 标题 | all_ok | 部件数 |")
    L.append("| --- | --- | --- | --- |")
    for sc in sorted(cls):
        c = cls[sc]
        L.append("| %s | %s | %s | %d |" % (sc, c.get("title", ""), c.get("all_ok"),
                                            len(c.get("per_part") or {})))
    L.append("\n## 状态统计\n")
    L.append("- math_proof: 144/144 PROVEN（继承）")
    L.append("- research_prototype: 144/144 RESEARCH_PROTOTYPE_VERIFIED（继承）")
    L.append("- research_validation: **144/144 RESEARCH_VALIDATION_VERIFIED（v2，84 份本轮真实运行回填）**")
    L.append("- production_implementation: 144/144 PENDING（未授权）")
    L.append("- production_certificate: 144/144 PENDING（未授权）")
    L.append("- formal_test: 144/144 NOT-RUN（未授权）")
    with io.open(OUT_MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("saved:", OUT)
    print("saved:", OUT_MD)


if __name__ == "__main__":
    main()
