# Q12-P2.1 · P3-B 正式测试新 runner 执行记录（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`（2026-12-26 执行）。

## 执行概要

- **Runner**：`formal-runner-v2.mjs`（本轮**新建**；冻结 runner `tests/q12/run_phase1_tests.mjs` 未做任何改动）。
- **期望值来源**：`baseline-q12-test-vectors-v2.json`（由 r1.2 冻结基线派生；**期望全部从基线 JSON 读取，runner 无硬编码期望**）。
- **冻结基线原字节**：`q12-engineering-readiness-r1.2-evaluated-integrity/q12-test-vectors.json`，SHA256 `b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf`（读取时校验通过，未改动）。
- **基线 v2 修订**：仅 TV-NEAR-01 `near_boundary: true→false`。授权依据：Owner 基线#5。数学依据（binary64 口径精确算术）：`d = 1 − float64(0.9956698729810778) = 19501158428885/2^52`，`δ_F64 = float64(0.004330127018922193) = 624037069724317/2^57`，精确差 `d − δ_F64 = +3/144115188075855872 ≈ +2.08e-17 > 0` ⟹ `|sdf(p)| = d > bandU` ⟹ `nearBoundaryDiagnostic=false`（`|sdf|≤bandU` 语义，**非 tie 规则**）。生产实测与基线 v2 一致（TV-NEAR-01/02 均 PASS）。
- **生产模块**：`q12/{ruleVersion,regions,denseGrid,hash}.js` 原样 import（各文件 SHA256 记录于 execution-record.json）。
- **环境**：Node v24.24.0；执行耗时 ~9s（含 PELVIS-04 全格 7,200,000 格 N-1 互斥扫描）。

## 结果统计

| 状态 | 数量 | 说明 |
| --- | --- | --- |
| PASS | 30 | 生产输出与基线（v2）逐字段一致 |
| FAIL | **0** | — |
| SKIP | 12 | 逐条如实记录原因（见下） |

- 总计 42 向量（与冻结基线一致）。
- 明细见 `execution-record.json`（逐向量 actual/mismatch/audit）。

## PASS 亮点

- **TV-NEAR-01/02**：基线 v2 期望（near_boundary=false/false）与生产 `nearBoundaryDiagnostic` 的 binary64 实际行为精确一致。
- **TV-PELVIS-04**：N-1 互斥全格断言（7,200,000 格 `mask & 0x60 != 0x60`）零违例。
- **TV-BOUND-03/04/05**：float32 存储语义的半开域边界映射（99/98/99）与基线精确吻合（`fround(−0.005) = −0.004999999888241291` 的行为差异被精确复现）。
- **TV-GRID-07/08**：EVALUATED 缓存生命周期与 E_CORRUPT_VOXEL_MASK 位型守护全部按基线通过。
- **TV-PELVIS-05**：PELVIS 闭集边界（q=1 inside=true）、内部/外部、rx=0 退化抛 E_INVALID_GEOMETRY 全过。

## SKIP 明细（12 条，全部如实）

1. TV-DEG-02：空集归批语义需 attributeDense 全链路（未授权运行）。
2. TV-DEG-04：makeZeroThicknessDisk 的关系语义需 disk API 验证面（本轮未验证）。
3. TV-DEG-05：两相同 disk 关系无生产函数映射。
4. TV-DEG-06：阈值 tie 语义的 >= PASS 已由 headNeckEvaluateIntervals 路径覆盖；本向量输入为描述性。
5. TV-SUB-01：输入为设计描述，未指定 s/fingerIndex，无唯一可执行实例化。
6. TV-SUB-02：全格 HAND 并集定义式断言存在量词弱化风险，SKIP 如实记录。
7-8. TV-THRESH-02/03：approval_status 语义无生产函数映射。
9-10. TV-THRESH-01/04：input 显式区间与 options.head_y 的映射未经授权确认，保守 SKIP。
11. TV-THRESH-05：单侧 synthetic_region_intervals 与双侧参数映射不明确。
12. TV-THRESH-06：无效几何组合的期望结构需逐项授权确认。

## G_REAL_BODY_AUDIT

- 状态：**NOT-RUN**（阻断记录写入 execution-record.json 的 `g_real_body_audit` 字段）。
- 原因：D-20 未授权（生产实现/正式生产测试无授权）；G-P2F-PROOF 硬门前不得运行。

## 诚实声明

- 本执行记录是**正式测试 runner 的真实运行记录**（RUN-PASSED 层），不构成：
  - L2 数学证明（PROVEN）；
  - 生产软件证书（production_certificate 144/144 PENDING 不变）；
  - G-P2F-PROOF 准入（G_REAL_BODY_AUDIT 未运行）。
- 12 条 SKIP 的共同主题：输入为设计描述/量词断言/映射需 Owner 授权确认——**不伪造 PASS**。
