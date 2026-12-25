# Q12-P2.1 · 第二轮全量攻坚 最终工程报告

任务书：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。执行窗口：2026-12-25～26。全程简体中文。Owner 裁定基线逐项遵守，未重开任何已裁定事项。

## 一、交付总览（对应任务书五项攻坚）

1. **六复杂部件原型逐项清零 ✅**
   - CLAV（GAP-CPLX-03/04）：`research/clav_gamma_prototype.py`，587.5s，all_battery_ok+all_cross_ok。
   - TORSO 分式段（GAP-CPLX-05/06）：`torso_frac_tie_prototype.py`，33s，allpass=True（S1/S2 自检 4/4、模素数度数证书 6/6 命中、电池 14/14）。
   - HEAD（GAP-CPLX-01/02）：`head_kkt_prototype.py`，21s，all 双 true（极点电池 6/6 + 交叉验证 6/6）。
   - HAND_L/R（GAP-CPLX-08/09）：`hand_prototype.py` v5，16.5s，13 用例电池 + 交叉验证 3/3 全过（指尖精确 tie/近tie±2⁻⁴⁰/内部近点见证认证 ×L/R、palm 内部残余 fail-closed 实测、合成环单元 tie/near/far）。
2. **跨部件组合电池 ✅**：`combo_battery.py`（18 部件聚合协议，9 用例 + v2 对照 4 条零矛盾；发现 WRIST_L∩FOREARM_L 真实重叠、跨部件见证复检通过、-02 torso_near 范围外短路缺陷上报）。
3. **144 项软件证书真实闭环 ✅（研究验证层）**：7 类 SC runner 真实运行 7/7 全绿 → `certificates-144-v2.json` **144/144 RESEARCH_VALIDATION_VERIFIED**（84 份 PARTIAL 全部真实运行回填，证据 SHA 校验；scope_limitations 3 条如实；formal_test/production 字段未动）。
4. **正式测试真实运行 ✅（可跑子集）**：新建 runner（冻结 runner 未动），基线 v2（仅 TV-NEAR-01 near_boundary→false，Owner 基线#5；冻结 SHA 校验通过）→ **30 PASS / 0 FAIL / 12 SKIP**（skip 逐条如实）。TV-NEAR-01 的 false 有严格算术依据（d−δ_F64=+3/2^57>0，非 tie 规则）。G_REAL_BODY_AUDIT 保持 NOT-RUN+阻断记录。
5. **G-P2F-PROOF 准入审计 ✅（完成审计本身）**：结论 **NOT PASS**——阻断项为 D-20 授权边界所致（G_REAL_BODY_AUDIT/生产实现/生产证书/GATE-THR），技术侧已就绪（见 `G-P2F-PROOF-GATE-AUDIT.md`）。

## 二、技术发现与修复

21 条技术发现全文见 `RESUME-STATE.md` §二（1-11 条为此前会话，12-21 条为本轮 HAND/组合/证书/测试阶段新增）。核心六条：

1. **外部点线段夹逼引理**：p∉Ω 时 d(p,∂Ω)=min_k d(p,∂P_k) 精确（线段必穿 ∂Ω）——外部 near/tie 无需见证；过度保守方案（v3）会误判 UNRESOLVED，已恢复并附证明。
2. **手部无真实球-球交环**：20 球两两 lens 对=0 ⟹ 环层恒空集；环 machinery 由 Pythagorean 合成对 (5,4,3)/1000 覆盖（tie 为解析恒等式 X²=4h²s）。
3. **frustum δ-邻域有理构造数学上不可得**：⊥d 有理单位向量不存在（|d×e|² 非平方）；曾误判 -02 判定错误，对质后确认**全部为我方构造错误**（frustum=平端截锥，端盖为垂直圆盘）。
4. **torso 历史超时根因**：浮点界+线性递减修正 → 精确整数 p 次根+二分（>170s→0.09s，通用）。
5. **候选存在性证书**：区间牛顿只证唯一性，无根框可伪候选 → 端点异号证书补齐（torso/HEAD）。
6. **-02 §4 实质性缺陷（如实上报）**：HEAD 轴线 rx/rz 颠倒（a<b 而非 a>b）、对称面凹凸性反号+漏顶点截断、I_0 两块半盘、torso_near 范围外短路缺失——全部列入失败矩阵 D-01..D-04，-02 原型结果不受累。

## 三、诚实状态分层（按 -02 STATUS-LEGEND）

- **RUN-PASSED（真实运行）**：本报告全部 ✅ 项。
- **PROVEN**：以 -02 各部件最终证明文档为准（18/18 继承）；本轮未新增 PROVEN 断言。
- **生产证书/正式生产测试**：144/144 PENDING / NOT-RUN（D-20 未授权）；G-P2F-PROOF 整体 NOT PASS（阻断项为授权，非技术）。
- **fail-closed 计数**：HAND 残余族（palm-胶囊交线/palm 见证/环部分弧/圆台交线）、torso 分式段内点 tie、组合层内部重叠——UNRESOLVED 是合法判定结果，如实计数不伪造。

## 四、复现指南（摘要）

环境：Windows + Python 3.12（E:\9\Python3.12）+ Node v24.24.0。统一运行口径：`PYTHONIOENCODING=utf-8 PYTHONUNBUFFERED=1`；脚本内 `sys.set_int_max_str_digits(0)`；含中文源码一律用文件而非 heredoc。

```
cd research && python torso_frac_tie_prototype.py      # ~33s
cd research && python head_kkt_prototype.py            # ~21s
cd research && python hand_prototype.py                # ~17s
cd research && python combo_battery.py                 # ~860s
cd research && python clav_gamma_prototype.py          # ~590s
cd 04-144-software-certificates/sc-runners && python sc7_runner.py          # ~3s
cd 04-144-software-certificates && python backfill_certificates_v2.py       # 自校验
cd 09-formal-test-results && node formal-runner-v2.mjs baseline-q12-test-vectors-v2.json execution-record.json  # ~9s
cd 05-strict-iff-comparator-proof && python comparator_suite.py             # ~14s
```

依赖：-02 包（路径 `../Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/10-RESEARCH-VALIDATION`，只读）；Jarvis 仓库 HEAD 锁 `e0171d8d45b189ed1034cab2a69570ecee786b44`（只新增 untracked 交付目录，tracked 文件/冻结 runner/冻结基线/hash.js/四生产模块未动——SHA 复核见 SHA256SUMS 核验输出）。

## 五、交接

- GPT 独立审查入口：`GPT-READ-FIRST.txt`。
- Owner 签署建议顺序：失败与反例矩阵 D-01..D-04（-02 修订申请 R-01）→ 基线 v2 追认（R-02）→ P3-B SKIP 处置（R-03）→ G2 架构决策（R-04）→ G-P2F-PROOF 解除阻断的授权（D-20 范围）。
- 断点续传：`RESUME-STATE.md` §三 5-9 项（本轮已完成 5/6/7 与 9 的包内部分；文档 20 项交付物以本包现有文件+两份矩阵+审计为准）。
