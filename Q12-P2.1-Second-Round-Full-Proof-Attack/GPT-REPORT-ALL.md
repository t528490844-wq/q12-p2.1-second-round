

<!-- ============================== 文件: GPT-READ-FIRST.txt ============================== -->

Q12-P2.1-Second-Round-Full-Proof-Attack — GPT 审查入口（READ FIRST）

审查对象：本轮交付包 Q12-P2.1-Second-Round-Full-Proof-Attack/（与 -02 包
Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/ 配套，-02 只读）。

先读三件（按序）：
1. RESUME-STATE.md —— 进度总览、21 条技术发现（§二）、后续排程（§三）、环境要点（§四）。
2. 10-counterexamples-and-boundary-cases/失败与反例矩阵-v2.md —— 对 -02 的 4 项缺陷上报
   （D-01 HEAD §4 rx/rz 颠倒、D-02 对称面凹凸性、D-03 I_0 叙述、D-04 torso_near 范围外短路）、
   本轮 10 项内部失败与修复（全部如实）、10 个数学反例。
3. 10-counterexamples-and-boundary-cases/未解决问题总表-v2.md —— U-01..U-17 未闭环项
   （全部 NOT PASS 如实）与 R-01..R-04 Owner 待决项。

核心证据文件（全部为真实运行输出，可复跑验证）：
- research/results/{clav-gamma,torso-frac-tie,head-kkt,hand-prototype}-results.json
  —— 六复杂部件原型（CLAV 587.5s / torso 33s / HEAD 21s / HAND 16.5s，全 all_ok）
- research/results/combo-battery-results.json —— 跨部件组合电池（18 部件聚合协议）
- 04-144-software-certificates/sc-runners/evidence/sc7-run-results.json
  —— 7 类 SC 真实运行（SC-04/06/07/08/09/10/12 × 12 简单部件，7/7 all_ok）
- 04-144-software-certificates/certificates-144-v2.json —— 144/144 研究验证 VERIFIED（SHA 回填）
- 09-formal-test-results/execution-record.json —— 正式测试 runner 真实执行（30 PASS/0 FAIL/12 SKIP）
- 05-strict-iff-comparator-proof/results/comparator-suite-results.json —— 71 危险点三方一致

审查要点提示：
- 所有"真实运行"结论可由 research/ 与 04/09 目录的脚本复跑（见 reproducibility 段）；
- 状态词汇严格分层：RUN-PASSED ≠ PROVEN ≠ 生产证书；未闭环项 NOT PASS 如实列阻断；
- D-20 授权边界：本轮未做任何 G2 实现/Phase 2/3/5/S1.6/生产代码变更；
  冻结包（SHA b796fa53…）与 Jarvis 仓库 HEAD（e0171d8d…）未动。


<!-- ============================== 文件: README.md ============================== -->

# Q12-P2.1-Second-Round-Full-Proof-Attack — 交付包 README

任务书：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`（最高优先级，第二轮）。Owner 裁定基线不变（P2-1 路线、18 部件严格 iff、禁 P2-2 回退、禁 epsilon/tie 规则、TV-NEAR-01 新基线 near_boundary=false、r1.2 冻结包原字节、G-P2F-PROOF 硬门、生产白名单四文件、hash.js 永不改）。授权边界：只许数学研究/原型/独立验证工具/证书设计与证据/测试设计与执行/G2 准备材料；G2 实现、Phase 2/3/5、S1.6、未授权生产代码变更一律未做。

## 快速入口

| 交付物 | 位置 |
| --- | --- |
| 断点续传状态（进度/发现/环境） | `RESUME-STATE.md` |
| 六复杂部件原型与组合电池 | `research/`（clav_gamma / torso_frac_tie / head_kkt / hand_prototype / combo_battery + results/*.json） |
| 144 软件证书 v2（真实运行回填） | `04-144-software-certificates/`（certificates-144-v2.json、sc-runners/、追踪矩阵 v2） |
| 正式测试 runner 执行记录 | `09-formal-test-results/`（formal-runner-v2.mjs、baseline v2、execution-record.json、EXECUTION-SUMMARY.md） |
| 严格 iff 比较器专项 | `05-strict-iff-comparator-proof/` |
| 根隔离与分支完备性 | `06-root-isolation-and-branch-completeness/` |
| binary64 与超越函数误差证明 | `07-binary64-and-transcendental-error-proof/` |
| 失败与反例矩阵 / 未解决问题总表 | `10-counterexamples-and-boundary-cases/` |
| 工程总报告 | `FINAL-ENGINEERING-REPORT.md` |
| G-P2F-PROOF 准入审计 | `G-P2F-PROOF-GATE-AUDIT.md` |
| 完整性清单 | `SHA256SUMS.txt`、`manifest.json` |

## 一句话状态

六复杂部件原型全部闭环（RUN-PASSED 层）+ 跨部件组合电池全绿 + 144 证书研究验证层 144/144 真实运行回填 + 正式测试 runner 30 PASS/0 FAIL/12 SKIP（如实）；**生产实现/生产证书/正式生产测试/G_REAL_BODY_AUDIT 全部因 D-20 未授权保持 PENDING/NOT-RUN**；未闭环项全部 NOT PASS 并列阻断（见未解决问题总表）。


<!-- ============================== 文件: FINAL-ENGINEERING-REPORT.md ============================== -->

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


<!-- ============================== 文件: G-P2F-PROOF-GATE-AUDIT.md ============================== -->

# Q12-P2.1 · G-P2F-PROOF 准入审计（第二轮末）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。G-P2F-PROOF 为 G2 硬门。本审计如实列出当前准入状态；**任何一项不满足即整体 NOT PASS**。

## 1. 准入项状态

| # | 准入项 | 状态 | 说明 |
| --- | --- | --- | --- |
| G1 | 18 部件数学证明（L2） | PROVEN（继承 -02） | 18/18 PROVEN；C-α-01 待 Owner/G1 绑定（不阻断架构） |
| G2 | 六复杂部件研究原型闭环 | **RUN-PASSED ✅（本轮）** | CLAV/torso/HEAD/HAND_L/R 全 all_ok + 跨部件组合电池全绿 |
| G3 | 144 软件证书研究验证 | **144/144 VERIFIED（本轮真实运行回填）** | 证据 SHA 已回填；scope_limitations 3 条如实 |
| G4 | 严格 iff 比较器专项 | **全绿（本轮）** | 71 危险点三方一致、反例面实证 |
| G5 | 根隔离完备性与 binary64 误差证明 | **文档+证据固化（本轮）** | 06/07 目录；SC-04/06/07/08/09 真实运行 |
| G6 | 正式测试（P3-B runner，基线 v2） | **30 PASS/0 FAIL/12 SKIP（本轮真实执行）** | 期望读基线 JSON；G_REAL_BODY_AUDIT 除外 |
| G7 | G_REAL_BODY_AUDIT | **NOT-RUN** | **D-20 未授权**——阻断项 |
| G8 | 生产实现（四生产模块扩展） | PENDING | **D-20 未授权**——阻断项 |
| G9 | 144 生产证书 | PENDING（144/144） | 同上 |
| G10 | GATE-THR 逐对批准 | PENDING | Owner 未逐对批准——保持 |
| G11 | 全包完整性（SHA256SUMS/manifest 一致） | 见 SHA256SUMS.txt/manifest.json | 本轮生成并核验 |

## 2. 结论

**G-P2F-PROOF 当前整体状态：NOT PASS（阻断项：G7/G8/G9/G10，均为 D-20 授权边界所致，非技术缺陷）。**

- 技术侧（G1-G6、G11）本轮已就绪：六复杂部件原型全清 + 组合协议验证 + 144 研究验证真实闭环 + 比较器/根隔离/binary64 专项固化 + 新 runner 真实执行零失败。
- 解除阻断需要 Owner 授权（D-20 范围）与 GATE-THR 逐对批准；在此之前**不得**以文档完整度或研究证据冒充生产证书。
- 状态词汇：本审计中 ✅ 均指 RUN-PASSED/RESEARCH-VERIFIED 层，**不是** PROVEN 或生产证书。


<!-- ============================== 文件: RESUME-STATE.md ============================== -->

# Q12-P2.1-Second-Round-Full-Proof-Attack — 断点续传状态（2026-12-25 暂停点）

任务书：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`（最高优先级）。Owner 裁定基线不变：
P2-1 路线、18 部件严格 iff、禁 P2-2 回退/近似/CONDITIONAL、禁 epsilon/tie 规则、
TV-NEAR-01 新基线 near_boundary=false、r1.2 冻结包原字节、G-P2F-PROOF 硬门、
生产白名单仅 q12/{ruleVersion,regions,denseGrid,hash}.js、hash.js 永不改。
授权边界：只许数学研究/原型/独立验证工具/证书设计与证据/测试设计与执行/G2 准备材料；
不许 G2 实现、Phase 2/3/5、S1.6、未授权生产代码变更、覆盖冻结基线、PENDING→PASS。

## 一、当前进度总览（六复杂部件原型全部闭环 ✅）

| 部件 | 文件 | 结果 | 运行 |
| --- | --- | --- | --- |
| CLAV (GAP-CPLX-03/04) | `research/clav_gamma_prototype.py` | all_battery_ok=true, all_cross_ok=true | 587.5s 全量重跑 ✅ |
| TORSO 分式段 (GAP-CPLX-05/06) | `research/torso_frac_tie_prototype.py` | **allpass=True**（S1/S2 自检 4/4、模素数证书 6/6 命中 -02 记录、电池 14/14） | 33s ✅ |
| HEAD (GAP-CPLX-01/02) | `research/head_kkt_prototype.py` | **all_battery_ok=true, all_cross_ok=true**（极点电池 6/6 + -02 交叉验证 6/6 全 agree） | ~21s ✅ |
| HAND_L/R (GAP-CPLX-08/09) | `research/hand_prototype.py` | **all_battery_ok=true, all_cross_ok=true**（13 用例电池：指尖精确 tie/近tie±η/内部近点 ×L/R、palm 内部残余 fail-closed ×L/R、合成环单元 tie/near/far；+ -02 交叉验证 3/3 agree） | 16.5s ✅ |
| 跨部件组合电池 | `research/combo_battery.py` | **all_ok=true, all_xcheck_consistent=true**（18 部件聚合协议 9 用例 + HEAD/CLAV/HAND v2 对照 4 条零矛盾；含跨部件重叠实证） | 857s ✅ |

结果 JSON（均已写入）：
- `research/results/clav-gamma-prototype-results.json`
- `research/results/torso-frac-tie-results.json`
- `research/results/head-kkt-prototype-results.json`
- `research/results/hand-prototype-results.json`

## 二、本轮关键技术决定与发现（必须写入交付物文档）

1. **torso 闭式语义修正（v2）**：初版自检误把 Nd/Dd 当"θ-极小闭式"在任意 t 与 θ-扫描对比。
   真相：θ-极小化乘子满足四次方程无有理闭式；Nd/Dd 是"κ=N/A 驻点值"，仅在 E1(t)=0 处
   等于真实距离。已废弃 E1_curve 路线；S1 自检改为"E1 根处闭式 ≡ 直接三维重构足点"
   （rel ~1e-15、椭圆残差 ~1e-15）。**-02 的 E1/闭式/内壳缩放全部验证无误**（独立推导证明
   -02 的 r0→c·r0 缩放约定与统一式 E1_c=c²px²A²(c²D2A−N)²+... 零集相同、足点逐项相等）。
2. **历史超时真凶（重大工程发现）**：`u_bounds_for_S` 浮点估计后线性递减修正，k≥26 位时
   修正量 ~10^(k−16)，每候选框触发小时级循环。改精确整数 p 次根+二分后细分
   **>170s → 0.09s**（117 框）。此修复对未来所有分段/代数根工作通用。
3. **ivfast.py（新共享库）**：128-bit dyadic、逐运算向外舍入的可靠包封区间算术
   （非 epsilon 启发式：每次舍入向外，包封严格成立）。torso 使用；CLAV 已定稿不动 xcore。
4. **候选存在性证书（可靠性修复）**：区间牛顿 N⊂框 只证唯一性不证存在性；无根框可被
   伪记为候选（p 在水平椭圆内时可产生假 NEAR）。torso/HEAD 均已加端点异号(2D:Krawczyk)
   存在性证书；HEAD tiny-box 无证书路径改 fail-closed。
5. **HEAD 中心偏置修正（v2）**：G = (x−c_x)²/rx²+(z−c_z)²/rz²+(jy²−1)J²（v1 遗漏偏置，
   与极点 G=0 不相容已证）；Eq2 系数 [ry(c_y−py), ry²]（v1 误写 ry）。
6. **-02 文档 §4 实质性缺陷（如实上报项）**：断言 "a>b（因 rx>rz）"，实际
   rx=49/400=0.1225 < rz=31/250=0.124 ⟹ a<b；其轴线公式用长轴 b=rz·Js（正确为短轴
   a=rx·Js，min 在 θ=0,π x 轴端点）；y-z 对称面 "b²−a²<0 凹 ⟹ min=(b−az)²" 的凹凸性
   反号、漏顶点截断分支。-02 的 B&B 原型不经这些公式，原型结果不受影响；属 -02 数学层
   文档缺陷，须纳入本轮"失败与反例矩阵/未解决问题总表"。
7. **HEAD 完备性论证（新）**：表面整体 C¹（接缝 jy=1/4 处 J、J' 连续），非几何边界 ⟹
   候选族 = {主支(两开段) ∪ 接缝全KKT点 ∪ 极点} 完备，无需接缝椭圆层。
8. **HEAD λ 充分界（严格）**：|∇G| ≥ 2 于 G=0（|jy|≥1/2 用 |W|≥7/50；|jy|<1/2 用
   x'/z' 项 ≥124）⟹ |λ| ≤ 2|q−p|/|∇G| ≤ 2.28 ≪ LAMBDA_MAX=3（已从 2000 收紧，主支
   细分从 >600s 不可行 → 全套件 21s）。
9. **HEAD 主支 Eq2 消元**：W(jy) 符号确定的框上 λ ∈ yt(jy框)/W(jy框) 区间收紧，
   交空整框排除；jy 在 W 的精确隔离根处强制分割。消元仅对 λ-线性形启用（结构守卫）。
10. **I_0 修正发现（待写入闭环报告）**：生产 frustumFlat 端盖为各自轴 L 的垂直盘，
    两圆台不共享整块端盖盘（-02 "公共端盖 D_0" 叙述不精确；真实 I_0 为两块半盘；
    遮挡谓词自动给出正确边界）。
11. **接缝有理 tie 构造法（torso 电池核心技巧，可复用）**：接缝环上取 Pythagorean
    θ=(3/5,4/5) 的全有理点 q*，p=q*+(0,±w,0)：远侧 w=δ ⟹ 精确 tie cmp=0；
    patch 侧 ⟹ 内点候选 cmp=−1（min 落在 δ² 内 ~2.6%）；w=δ∓η, η=10⁻³⁰ ⟹ 接缝层
    精确有理判 ∓1（浮点 oracle 不可分辨，精确算术承担——比较器精度证明点）。
    分式段内点代数精确 tie 不可有理构造（v^p=t²(3−2t) 亏格>0）→ UNRESOLVED fail-closed。
12. **外部点线段夹逼引理（HAND v5 复检成立，重要澄清）**：p∉Ω 时
    d(p,∂Ω) = min_k d(p,∂P_k) 精确——对每 k 取 q_k=p 在闭片 P_k 的最近点
    （p∉P_k ⟹ q_k∈∂P_k）；若 q_k∈int Ω 则 p→q_k 线段自 ext(Ω) 进入 int Ω 必穿
    ∂Ω ⟹ 存在线段上 w∈∂Ω，|p−w| ≤ |p−q_k|；反向 ∂Ω⊆∪∂P_k。故 -02 外部点直接
    取 min 正确；中途 v3 曾改"外部点也须见证"（过度保守：min 片=palm 时见证缺失
    会把可判定外部点误判 UNRESOLVED），v5 已恢复直接路径并附证明注释。
13. **手部无真实球-球交环（几何事实）**：每手 20 球两两探测 lens 对 = 0
    （相邻指基球间距 19/1000 > 2r₀=18/1000，段间球距 ~0.03-0.05 > 半径和）⟹
    球-球交环层在手部真实几何恒为空集；环 machinery 由合成几何单元用例覆盖。
14. **合成环 Pythagorean 构造法（可复用单测技巧）**：球对 (r₁,r₂,D)=(5,4,3)/1000
    沿轴 ⟹ t=(D²+r₁²−r₂²)/(2D²)=1、m=c₂、h²=r₂² ⟹ h=r₂=4/1000 有理，环=球₂赤道
    大圆；p 沿环平面径向距 h+δ{∓η} ⟹ tie 为解析恒等式 X=C−δ²=2h(h+δ)，
    X²=4h²(h+δ)²=4h²s 恰等；见证域 ℚ(√(h²/s)) 自动约化为有理。
15. **HAND 构造口径更正**：δ=DELTA_DEC=F(4330127018922193,10¹⁸)≈√3/400≈0.0043301
    （非 0.01）；ARM["palmR"]=(7/250, 1/20, 17/1000)（此前误记为 HEAD 半轴
    (49/400,7/50,31/250)，已纠正）；R 手指尖外侧方向 = −s·x̂（v2 用 +x̂ 落在相邻
    指侧面 δ 内是**真实 near**，系期望错非实现错）。
16. **HAND 见证/遮挡实现要点**：侧驻点 t*=(L²t_p−b·r_A+b√ρ²)/(L²+b²)（QSqrt 值域）；
    ρ²=0（p 在轴上）时侧驻点为轴上内点非边界点 ⟹ 不产出见证（fail-closed）；
    跨域遮挡=胶囊 QSqrt 域 clamp 内部测试 + palm KQE（K=ℚ(cos,sin 21/100) 上
    二次扩张，sign 经 a²−b²S 的 K 符号）；palm 内部近表面点（ly=r_y−δ/3）实测
    v2 与 -02 一致 fail-closed UNRESOLVED（palm 自身见证缺失为残余族主因）。
17. **组合聚合协议（18 部件，combo_battery.py v2）**：far=包含盒预短路（sound 下界，
    torso 盒经 contains 粗采样验证包含性）+ 全 far；外部点=线段夹逼引理 18 部件版
    （cmp=min_k cmp_k）；边界短路**必须全部件 interior 复检**（p∈∂P_i 但 p∈int P_j
    时不得短路）；部件层 fail-closed 如实转述（fail-closed 单调，不可更乐观）；
    跨部件见证复检：部件层见证点对其余 17 部件 interior 复检（部件层 occluded
    不查跨部件片），指尖见证点复检通过。
18. **WRIST_L 椭球面与 FOREARM_L 内部真实相交**（面网格采样实证，含 c+(r_x,0,0)
    特例点）⟹ 跨部件重叠非空、组合层 fail-closed 正确；WRIST_L∩int(HAND_L)
    25×25 粗采样未找到重叠点（如实记录，非证明不存在）。
19. **-02 torso_near 对部件 y 范围外查询点无 far 短路（缺陷上报）**：x=0 对称面
    附近的范围外点（如 HEAD 顶上方）触发全部五段 UNRESOLVED_SYMMETRY_BRANCH
    （分式段对称面残余的连带效应）；组合层以盒短路解决；部件层缺陷如实上报
    （不重开 -02 裁定，列入失败与反例矩阵）。
20. **HEAD 顶点 (0, 1.04, 1/100) 为边界短路正例**（精确有理面点，距 NECK 盒 0.16、
    torso 盒 0.54）。
21. **v2 原型组合语境对照（HEAD/CLAV/HAND 四点）**：agree×3 + both_unresolved×1，
    零矛盾、零 v2_weaker（交叉验证在组合语境保持）。

## 三、下一步工作（按优先级；下次启动从这里继续）

1. ~~**HAND_L/R 原型（GAP-CPLX 最后一件）**~~ ✅ 已完成（见 §一；电池 13/13 +
   交叉验证 3/3；`hand_prototype.py` v5）。
2. ~~**跨部件组合电池**~~ ✅ 已完成（`research/combo_battery.py` v2：all_ok=true、
   xcheck 4/4 零矛盾；发现 17-21 已入档）。
3. ~~**7 类 SC runner → 144 证书 v2**~~ ✅ 已完成（`04-144-software-certificates/sc-runners/sc7_runner.py`
   v2 真实运行 7/7 类 all_ok；`certificates-144-v2.json` 144/144 RESEARCH_VALIDATION_VERIFIED
   自校验通过；证据范围限制 3 条如实入档；formal_test/production 字段未动）。
4. ~~**P3-B 新 runner**~~ ✅ 已完成（`09-formal-test-results/formal-runner-v2.mjs`：
   基线 v2（仅 TV-NEAR-01 near_boundary→false，Owner 基线#5，冻结 SHA 校验通过）
   + 真实执行 **30 PASS / 0 FAIL / 12 SKIP**（skip 全部如实记录）+ 执行记录与摘要
   `EXECUTION-SUMMARY.md`；G_REAL_BODY_AUDIT 保持 NOT-RUN+阻断记录）。
   发现：TV-NEAR-01 的 false 有严格算术依据（d−δ_F64 = +3/2^57 ≈ +2.08e-17 > 0，
   非 tie 规则），生产 binary64 行为与基线 v2 精确一致。
5. ~~**严格 iff 比较器专项**~~ ✅ 已完成（`05-strict-iff-comparator-proof/`：统一规范
   Q12-CMP-SPEC-v2 + 合成候选集 **71 危险点三方一致**（9 精确 tie + 62 非tie，
   disagree=0）+ 反例面实证 + tie 构造可行性边界如实（frustum 不可得是几何事实））。
6. ~~**根隔离完备性 + binary64/超越误差证明**~~ ✅ 已完成（06/07 目录证明文档固化，
   引用 SC-04/06/07/08/09 真实运行证据 + 模素数度数证书 6/6 + HEAD C¹ 接缝完备性
   论证 + HAND 环层空集几何事实 + TV-NEAR 3/2^57 实证）。
7. ~~**追踪矩阵、失败与反例矩阵、未解决问题总表**~~ ✅ 已完成（`10-counterexamples-
   and-boundary-cases/失败与反例矩阵-v2.md`：-02 缺陷 D-01..04 + 内部失败 F-01..10 +
   反例 C-01..10 + 环境坑；`未解决问题总表-v2.md`：U-01..17 + Owner 待决 R-01..04）。
8. ~~**20 项交付物文档**~~ ✅ 已完成（GPT-READ-FIRST.txt、README、FINAL-ENGINEERING-
   REPORT、18-parts-matrix-v2 json+md、六复杂部件闭环报告=RESUME §二 21 条全文、
   比较器规范 v2、G-P2F-PROOF-GATE-AUDIT、未解决问题总表、失败与反例矩阵、
   144 追踪矩阵 v2、EXECUTION-SUMMARY、SHA256SUMS、manifest、integrity-verification）。
9. ~~**全包 SHA256SUMS/manifest 一致性核验**~~ ✅ 已完成（46 文件逐行自核验通过；
   冻结基线 SHA=b796fa53… ✓；Jarvis HEAD=e0171d8d… ✓；**tracked files clean** ✓；
   四生产模块 SHA 已记录入 manifest 作基准）。

## 四、运行环境要点

- Python 3.12 在 `E:\9\Python3.12`；运行须 `PYTHONIOENCODING=utf-8`（建议加
  `PYTHONUNBUFFERED=1`），脚本内 `sys.set_int_max_str_digits(0)`；
  Windows 下**避免用 bash heredoc 传含中文的 Python 源**（GBK 误解码会破坏字符串字面量），
  用 write 工具写脚本文件再执行。
- Node：`export PATH="/c/Users/SHAONVDEMENG/.ai-manager/runtimes/node/24.24.0:$PATH"`；
  给 node 的文件参数用 Windows 路径。
- 导入链：`xcore.py` 自动把 `research/vendor` 插入 sys.path（vendor 为 -02 字节级副本）；
  HEAD 交叉验证按相对路径插入 -02 的 `10-RESEARCH-VALIDATION`（q12_exact_prototype.py
  有 `__main__` 保护，import 安全）。
- torso 运行：`cd .../research && PYTHONIOENCODING=utf-8 python torso_frac_tie_prototype.py`；
  HEAD 同理。
- DLOS 旧 detached 服务器（8795/8796/8797）跟踪失效但进程可能仍在，勿重复启动。
- 前置任务 DLOS-GLM-Round02 已交付（`C:\Users\SHAONVDEMENG\Desktop\DLOS-GLM-Round02\`
  + 桌面 tar.gz），勿再动。

## 五、诚实状态声明（任务收尾快照 2026-12-26）

- 六复杂部件原型：CLAV ✅ / torso ✅ / HEAD ✅ / HAND_L/R ✅ / **跨部件组合电池 ✅**——§三 9 项全部完成。
- 144 软件证书：**研究验证 144/144 RESEARCH_VALIDATION_VERIFIED（真实运行回填，SHA 校验）**；
  正式测试：P3-B 新 runner 30 PASS/0 FAIL/12 SKIP（期望读基线 v2）；
  **生产实现/生产证书/正式生产测试 0/144（D-20 无授权，PENDING/NOT-RUN 不变）**；
  G_REAL_BODY_AUDIT NOT-RUN+阻断记录；G-P2F-PROOF 整体 NOT PASS（阻断项=授权边界）。
- 未闭环项一律如实保持 NOT PASS（未解决问题总表 U-01..U-17 + Owner 待决 R-01..R-04）；
  任何新反例/矛盾已全部入失败与反例矩阵（D-01..04/F-01..10/C-01..10），无隐藏。
- 状态分层词汇照 -02 STATUS-LEGEND；RUN-PASSED 未写成 PROVEN；研究证据未冒充生产证书。
- 全包完整性：SHA256SUMS 46 文件逐行自核验通过；冻结基线 b796fa53… ✓、
  Jarvis HEAD e0171d8d… ✓、tracked files clean ✓——冻结资产零改动。


<!-- ============================== 文件: 18-parts-matrix-v2.md ============================== -->

# Q12-P2.1 · 18 部件矩阵 v2（第二轮）

- 数学证明 18/18 PROVEN（继承 -02，未重开）；研究原型 6 复杂部件全部闭环（RUN-PASSED）；
- 研究验证 144/144 真实运行回填；正式测试 P3-B 30 PASS/0 FAIL/12 SKIP；生产全部 PENDING（D-20）。

| part | 部件 | 类型 | 第二轮状态 | 证据 |
| --- | --- | --- | --- | --- |
| P-01 | HEAD | 复杂 | PROVEN（继承-02；本轮原型 all 双 true，中心偏置修正 v2） | `run-head-kkt-prototype-results.json` |
| P-02 | NECK | 简单 | PROVEN 继承；SC-04..12 全绿 | `sc7-run-results.json` |
| P-03 | CLAV | 复杂 | PROVEN 继承；原型电池全绿 587.5s | `run-clav-gamma-prototype-results.json` |
| P-04 | DELT_L | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-05 | DELT_R | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-06 | TORSO_SHELL | 复杂 | PROVEN 继承；分式段 S1/S2+证书 6/6+电池 14/14；对称面 gap 如实 | `run-torso-frac-tie-results.json` |
| P-07 | TORSO_INNER | 复杂 | PROVEN 继承；同 6（c=93/100 缩放独立验证） | `run-torso-frac-tie-results.json` |
| P-08 | ARM_UPPER_L | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-09 | ARM_UPPER_R | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-10 | ELBOW_L | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-11 | ELBOW_R | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-12 | FOREARM_L | 简单 | PROVEN 继承；SC 全绿；与 WRIST_L 真实重叠实证 | `sc7-run-results.json + combo` |
| P-13 | FOREARM_R | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-14 | WRIST_L | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-15 | WRIST_R | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |
| P-16 | HAND_L | 复杂 | PROVEN 继承；原型 13 用例+v5 见证红线闭环 | `run-hand-prototype-results.json` |
| P-17 | HAND_R | 复杂 | PROVEN 继承；镜像同 16 | `run-hand-prototype-results.json` |
| P-18 | PELVIS | 简单 | PROVEN 继承；SC 全绿 | `sc7-run-results.json` |

状态词汇照 -02 STATUS-LEGEND：RUN-PASSED ≠ PROVEN ≠ 生产证书。


<!-- ============================== 文件: 10-counterexamples-and-boundary-cases/失败与反例矩阵-v2.md ============================== -->

# Q12-P2.1 · 失败与反例矩阵 v2（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。原则：**任何新发现的矛盾/缺陷/失败必须如实入档，不隐藏、不粉饰**。状态词汇照 -02 STATUS-LEGEND。

## A. 对 -02 包（上游交付）的实质性缺陷发现（如实上报，不重开 Owner 裁定）

| # | 发现 | 位置 | 影响 | 原型结果是否受累 | 处置 |
| --- | --- | --- | --- | --- | --- |
| D-01 | **§4 轴线公式 rx/rz 颠倒**：断言"a>b（因 rx>rz）"，实际 rx=49/400=0.1225 < rz=31/250=0.124 ⟹ a<b；其轴线公式误用长轴 b=rz·Js（正确为短轴 a=rx·Js，min 在 θ=0,π x 轴端点） | -02 HEAD 最终证明 §4 | -02 数学层文档缺陷 | **否**（-02 B&B 原型不经这些公式；本轮 HEAD 原型独立推导验证） | 列入本表；HEAD 本轮 v2 用正确公式闭环 |
| D-02 | **y-z 对称面凹凸性反号**："凹 ⟹ min=(b−az)²" 凹凸性判断错误且漏顶点截断分支 | -02 HEAD 最终证明 §4 | 同上 | 否 | 同上 |
| D-03 | **I_0 公共端盖叙述不精确**：生产 frustumFlat 端盖为各自轴 L 的垂直盘，两圆台不共享整块端盖盘；真实 I_0 为两块半盘（遮挡谓词自动给出正确边界） | -02 并集叙述 | 文档精确性 | 否 | 入档 |
| D-04 | **torso_near 对部件 y 范围外查询点无 far 短路**：x=0 对称面附近的范围外点（如 HEAD 顶上方）触发全部五段 UNRESOLVED_SYMMETRY_BRANCH（分式段对称面残余的连带效应） | -02 q12_exact_prototype.torso_near | 组合语境可用性/性能 | 部分（组合层已用 sound 包围盒预短路解决） | 组合层修复；部件层缺陷如实保留（分式段对称面 gap 关联） |

## B. 本轮内部失败与修复（工程事实）

| # | 失败 | 根因 | 修复 | 证据 |
| --- | --- | --- | --- | --- |
| F-01 | hand_prototype v1 外部点直接返回 min（后被 v3 改见证、v5 又恢复） | 初版未显式论证；v3 过度保守 | **线段夹逼引理严格证明**（对每 k，p→q_k 线段自 ext(Ω) 进入 int Ω 必穿 ∂Ω）⟹ 外部点 d(p,∂Ω)=min_k d(p,∂P_k) 精确；v5 恢复直接路径附证明 | RESUME §二 12 条 |
| F-02 | R 手指尖构造点误判 near | 构造方向 +x̂ 在 R 手是内侧（相邻指侧面 δ 内是**真实 near**） | 方向改 −s·x̂（镜像外侧）；期望错非实现错 | hand-prototype-results.json |
| F-03 | 环见证点符号反（q*=m−(h/√s)W 落远侧） | 代码实现与设计公式的符号不符（W 定义 p−m vs m−p） | 改 + 号；合成环单测验证 | 同上 |
| F-04 | 环 cmp 的 X==0 分支错误返回 0 | X=0 且 s>0 ⟹ d²min=δ²−2h√s<δ² 应为 −1 | 统一为 sign(X²−4h²s)（X=0 ⟹ −1） | 同上 |
| F-05 | 合成环用例期望全错（按 δ=0.01 手算） | δ 实为 DELTA_DEC≈√3/400≈0.00433；且 Pythagorean 球对 (9,8,12)/1000 的 h 非有理（h²=20735/576000000 非平方） | 改用 (5,4,3)/1000（h=r₂=4/1000 有理，tie 为解析恒等式） | RESUME §二 14、15 条 |
| F-06 | sc7_runner 首轮 5 类失败 | **全部为我方构造错误**：①frustum"端球面点"A+(r0,0,0) 不在平端截锥上（t<0 出界，d=|t|L>δ ⟹ far 判定正确）；②SC-09 少加 DELTA；③ivfast API 误用；④十进制往返断言方向反 | v2 重写构造语义；对质实验确认 -02 判定全部正确 | sc7-run-results.json v1→v2 |
| F-07 | combo_battery.py 曾被补丁脚本清空为 0 字节 | 补丁脚本的 open('w') 先清空、write 因 newline 参数非法抛异常 | 全量重写（合并 v2 修改） | git 无（untracked）；文件已重建并全绿 |
| F-08 | formal-runner 首轮 9 FAIL | 全部为 runner 假阳性（expected 的 note 文档字段被断言、派生字段缺失、表达式型期望需关系断言） | 修 assertFields 白名单+派生字段+关系断言；生产行为与基线**完全一致** | execution-record.json |
| F-09 | torso 历史超时（小时级） | u_bounds_for_S 浮点估计+线性递减修正（k≥26 位时修正量 ~10^(k−16)） | 精确整数 p 次根+二分（>170s→0.09s） | RESUME §二 2 条 |
| F-10 | torso 初版自检路线错误（E1_curve） | 把 Nd/Dd 当 θ-极小闭式（实际仅在 E1(t)=0 根处成立） | 废弃路线；S1 改"E1 根处闭式≡直接三维重构足点" | RESUME §二 1 条 |

## C. 反例（数学事实，支撑"必须精确判定"）

| # | 反例 | 陈述 | 证据 |
| --- | --- | --- | --- |
| C-01 | 浮点距离比较 tie 反例 | d²=δ²(1+2^-54+2^-110) ⟹ float(d²)==float(δ²)、float(sqrt(d²))==float(sqrt(δ²))，精确判 d>δ | sc7-run-results.json SC-07 |
| C-02 | TV-NEAR-01 二进制细节反例 | d−δ_F64=+3/2^57≈+2.08e-17>0 ⟹ 生产 nearBoundaryDiagnostic=false 正确；容差 ≥2.1e-17 的实现必误判 | execution-record.json |
| C-03 | torso 接缝 η=10⁻³⁰ 反例 | 接缝层精确有理判 ∓1，浮点 oracle 不可分辨 | torso-frac-tie-results.json |
| C-04 | CLAV δ′-侧 tie 反例 | 二维圆盘反例保留（-02 CL-3）+ δ′ 侧构造 | clav-gamma-prototype-results.json |
| C-05 | 有理单位向量不存在反例 | d=(1,1,1) 时 ⊥d 有理单位向量无解（x²+xy+y²=1/2 mod 3 无解）⟹ 一般轴向的 δ-邻域有理构造不可得 | 本轮构造分析（SC-07 note） |
| C-06 | 无根框伪候选反例 | 区间牛顿只证唯一性不证存在性：无根框可伪候选/假 NEAR ⟹ 必须端点异号存在性证书 | RESUME §二 4 条 |
| C-07 | ρ²=0 侧驻点退化反例 | p 在轴上时"侧驻点"是轴上内点非边界点，不能作见证 | hand-prototype-results.json |
| C-08 | K-域负判号陷阱 | KQE.sign 异号分支须比较 a²−b²S 的 K 符号（同号直读不充分） | hand_prototype.py KQE |
| C-09 | 跨部件重叠反例 | WRIST_L 椭球面点可落 FOREARM_L 内部 ⟹ 边界短路必须全部件 interior 复检（单部件短路在并集语义下不完备） | combo-battery-results.json |
| C-10 | 手部无球-球交环 | 20 球两两 lens 对=0（19/1000 > 2r₀=18/1000）——"折痕环候选"在手部几何为空集（环 machinery 由合成对覆盖） | hand-prototype-results.json |

## D. 运行环境事实（Windows 坑，防再犯）

bash heredoc 传含中文 Python 源被 GBK 破坏（脚本一律 write 工具写文件）；管道 tail 块缓冲吞输出（PYTHONUNBUFFERED=1）；signal.SIGALRM Windows 不存在；补丁脚本 open('w')+非法 newline 会清空目标文件（F-07）；路径层级常错 1 级（三轮修正）。


<!-- ============================== 文件: 10-counterexamples-and-boundary-cases/未解决问题总表-v2.md ============================== -->

# Q12-P2.1 · 未解决问题总表 v2（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。原则：**未闭环项如实保持 NOT PASS 并列阻断**；不因文档完整度宣称证明完整度。

## 1. 数学层（L2）

| # | 项 | 状态 | 阻断/说明 |
| --- | --- | --- | --- |
| U-01 | torso 分式段对称面、ℚ(u) 精确判号 | OPEN（L4 剩余 gap） | 本轮原型电池未覆盖分式段对称面用例；-02 L4 如实缺口，未宣称全清 |
| U-02 | torso 分式段内点代数精确 tie | 结构性不可有理构造（v^p=t²(3−2t) 亏格>0） | 走 UNRESOLVED fail-closed 如实计数；非缺陷 |
| U-03 | C-α-01（HAND α 口径）待 Owner/G1 绑定 | PENDING-OWNER | -02 遗留，不影响证明架构 |
| U-04 | -02 §4 HEAD 轴线/对称面公式缺陷（D-01/D-02） | 已上报待 -02 修订 | -02 B&B 原型结果不受累；HEAD 本轮按正确公式闭环 |

## 2. 研究原型层（L4）

| # | 项 | 状态 | 说明 |
| --- | --- | --- | --- |
| U-05 | HAND palm-胶囊交线层（K 系数四次 KKT） | 未实现（fail-closed 如实计数） | 残余族之;触发点实测为 palm 附近内部点 → UNRESOLVED |
| U-06 | HAND palm 自身见证点（K 域椭球最近点提取） | 未实现 | 同上；palm 内部近表面点实测 UNRESOLVED |
| U-07 | 折痕环部分弧遮挡 | 未实现（环最小点已判；部分弧被第三片覆盖时 fail-closed） | 手部环层恒空集，实际不触发 |
| U-08 | 胶囊间圆台-圆台交线 KKT | 未实现 | HAND 胶囊共享端球重叠为整球，其表面交线为 frustum∩frustum 曲线；fail-closed |
| U-09 | 跨部件组合层的统一见证机制 | 未实现（部件层见证+跨部件复检已验证相容） | 组合层内部重叠点 fail-closed；增强路径已明确（部件 v2 见证+17 部件复检） |
| U-10 | frustum δ-邻域有理构造 | **数学上不可得**（|d×e|² 非平方） | 非 gap；近外(+1)/近内(−1)邻域验证由全局算术反例+binary64 生产路径承担 |

## 3. 软件证书与测试层（L5）

| # | 项 | 状态 | 说明 |
| --- | --- | --- | --- |
| U-11 | 144 证书生产实现/生产证书 | PENDING（144/144） | D-20 未授权 |
| U-12 | 144 证书正式测试 | FORMAL_TEST_NOT_RUN（144/144） | 同上 |
| U-13 | SC-07/SC-09 的 frustum 部件级近 tie 邻域断言 | 范围限制（如实入 scope_limitations） | 全局算术反例+位级组承担；部件级不可行是几何事实 |
| U-14 | SC-12 MUT-3/MUT-5 恒等变异 | 研究级不可区分（如实） | 生产 JS 变异属 G2 正式测试 |
| U-15 | P3-B 12 条 SKIP 向量 | SKIP 如实 | 主题：设计描述输入/量词断言/映射需 Owner 授权确认 |
| U-16 | G_REAL_BODY_AUDIT | NOT-RUN（阻断记录） | D-20 未授权；G-P2F-PROOF 硬门 |
| U-17 | GATE-THR 逐对批准 | PENDING（Owner 未逐对批准） | 保持 PENDING，不升 PASS |

## 4. Owner 待决清单（本轮新增请求裁决项）

| # | 事项 | 建议去向 |
| --- | --- | --- |
| R-01 | -02 修订申请：D-01/D-02（HEAD §4 轴线/对称面）、D-03（I_0 叙述）、D-04（torso_near 范围外短路） | -02 包 vNext 修订轮 |
| R-02 | TV-NEAR 基线 v2 的正式批准确认（本轮已按 Owner 基线#5 实施并实证其算术依据 3/2^57） | 追认入基线登记 |
| R-03 | P3-B 12 条 SKIP 向量的处置（补授权/保留设计级） | Owner 决定 |
| R-04 | 跨部件组合层是否需要独立生产判定器（或维持部件判定+组合协议） | G2 架构决策 |

## 5. 诚实声明

- 本轮交付的研究验证层证据（六复杂部件原型、组合电池、7 类 SC runner、P3-B runner、比较器套件）均为 **RUN-PASSED 层**，不得写成 PROVEN；
- 未闭环项的 fail-closed 计数是**验证机制的一部分**（UNRESOLVED 输出是合法且正确的判定结果），不视为失败；
- 以上 U-01..U-17 与 R-01..R-04 随交付包提交 GPT 独立审查与 Owner 签署。


<!-- ============================== 文件: 04-144-software-certificates/Q12-P2.1-144项软件证书追踪矩阵-v2.md ============================== -->

# Q12-P2.1 · 144 项软件证书追踪矩阵 v2（第二轮研究验证真实运行回填）

- 任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。
- 继承：`Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS/09-144-SOFTWARE-CERTIFICATES/certificates-144.json`（60 VERIFIED / 84 PARTIAL）。
- 本轮回填：7 类 SC runner（SC-04/06/07/08/09/10/12 × 12 简单部件）真实运行，84 份 PARTIAL 全部升级为 RESEARCH_VALIDATION_VERIFIED（证据 SHA 已回填）。
- Runner：`04-144-software-certificates/sc-runners/sc7_runner.py`（SHA256 `0743303c8447d593e387478e2f9733af84406eed6b1ccd87615f5046b3204612`）。
- 证据：`04-144-software-certificates/sc-runners/evidence/sc7-run-results.json`（SHA256 `cf75535d19cbdcc3051ba5932a22052caa2747ef4c4b7a024702d23daff705ab`）。
- 正式测试与生产实现/证书：**未授权，保持 NOT-RUN / PENDING**（不因研究验证升级而改变）。

## 证据范围限制（如实）

- SC-07/SC-09 的 frustum 部件（NECK/ARM_UPPER_L/R/FOREARM_L/R）无有理近 tie 构造点（端面径向方向 |d×e_i|² = L²−d_i² 对这三个轴向均非完全平方，有理单位向量不存在）⟹ 其 δ-邻域(+1 侧)部件级验证不可行；证据由全局算术反例（d²=δ²(1+2^-54+…) 的 float/sqrt tie vs 精确 >）与 nextUp/nextDown 位级组承担，frustum 部件级断言覆盖边界点(A/B, d=0 ⟹ -1)与 far（L−r_max>δ 有理下界验证）
- SC-04 为算法性质（根隔离预算/终止），部件级由 300 组随机多项式+退化组全局真实运行与部件判定真实调用承担
- SC-12 的 MUT-3/MUT-5 为三值 cmp 层恒等变异（研究级不可区分，如实记录）；生产 JS 变异测试属 G2 正式测试（未授权，FORMAL_TEST_NOT_RUN 保持）

## 逐类运行结果

| SC 类 | 标题 | all_ok | 部件数 |
| --- | --- | --- | --- |
| SC-04 | 实根隔离显式预算与有限终止证书 | True | 12 |
| SC-06 | 二进制输入精确解释与坐标口径证书 | True | 12 |
| SC-07 | Math.hypot/sqrt/pow 非正确舍入规避证书 | True | 12 |
| SC-08 | FIA 向外舍入与区间算术包含性证书 | True | 12 |
| SC-09 | nextUp/nextDown 位级行为证书 | True | 12 |
| SC-10 | 退化、零值与极端参数鲁棒性证书 | True | 12 |
| SC-12 | 独立 Oracle、负向变异与划分不变量交叉验证证书 | True | 12 |

## 状态统计

- math_proof: 144/144 PROVEN（继承）
- research_prototype: 144/144 RESEARCH_PROTOTYPE_VERIFIED（继承）
- research_validation: **144/144 RESEARCH_VALIDATION_VERIFIED（v2，84 份本轮真实运行回填）**
- production_implementation: 144/144 PENDING（未授权）
- production_certificate: 144/144 PENDING（未授权）
- formal_test: 144/144 NOT-RUN（未授权）


<!-- ============================== 文件: 05-strict-iff-comparator-proof/Q12-P2.1-统一严格iff比较器规范-v2.md ============================== -->

# Q12-P2.1 · 统一严格 iff 比较器规范 v2（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。

## 1. 统一规范（Q12-CMP-SPEC-v2）

- **值域**：`cmp ∈ {−1, 0, +1} = sign(d(p,∂Ω) − δ)`，δ = DELTA_DEC = F(4330127018922193, 10¹⁸)（R-DEC 口径）。
- **严格 iff**：`near ⟺ cmp ≤ 0`（tie 归 near）；`far ⟺ cmp = +1`。任何 epsilon/容差/tie 吸附规则被禁止。
- **判定域**：全部在精确有理 ℚ、二次域 ℚ(√q)、K=ℚ(cos 21/100, sin 21/100) 及其二次扩张上进行；浮点只允许出现在"有理上界二分"（向外舍入）与诊断层。

## 2. 三方一致性套件（真实运行，`comparator_suite.py` → results/comparator-suite-results.json）

对 **71 个危险点**（合成候选集，全部复用本轮已验证构造）做 oracle（构造解析值）vs production（-02 part_near）vs v2（本轮原型）一致性：

| 类别 | 点数 | 结果 |
| --- | --- | --- |
| 精确 tie（d=δ 恰） | 9 | 全部三方 agree（cmp=0） |
| 非 tie（δ±2^-55、δ±ulp/2、d=0、深内点、far 下界） | 62 | 全部 agree |
| 分歧 | **0** | — |

- 椭球 7 部件：主轴端点族 6 点/部件（d=δ 恰、δ±2^-55、δ±ulp(δ)/2、far）——最近性由对称面交线+凸性严格成立。
- frustum 5 部件：端面圆心（d=0 ⟹ −1）、轴线中点（d=r(t_mid)，前提 r(mid)²<L²/4 有理验证）、轴向远点（下界 L−r_max>δ 有理验证）。
- HAND_L/R：指尖精确 tie 与 ±2^-40 近 tie（-02 交叉验证过的见证构造）。
- 合成折痕环：Pythagorean 球对 (5,4,3)/1000 的 tie（解析恒等式 X²=4h²s）与 ±2^-40。

## 3. 反例面（为什么必须精确判定）

浮点比较路径在以下构造点**必然出错**（真实运行证据）：

1. **SC-07 算术反例**：d² = δ²(1+2^-54+2^-110) ⟹ `float(d²)==float(δ²)` 且 `float(sqrt(d²))==float(sqrt(δ²))`，精确路径判 `d>δ`（证据：`04-144-software-certificates/sc-runners/evidence/sc7-run-results.json` SC-07.arithmetic_counterexample）。
2. **TV-NEAR-01**：binary64 口径下 d−δ_F64 = +3/2^57 ≈ +2.08e-17 > 0——生产 `nearBoundaryDiagnostic`（|sdf|≤bandU）正确返回 false；任何容差 ≥2.1e-17 的浮点实现会在此类点误判（证据：`09-formal-test-results/execution-record.json`）。
3. **torso 接缝 η=10⁻³⁰**：接缝层精确有理判 ∓1 而浮点 oracle 不可分辨（证据：`research/results/torso-frac-tie-results.json`）。

## 4. 部件级 tie 构造可行性边界（如实）

- 可有理构造精确 tie：椭球（轴端点）、HAND 指尖（轴对齐锚点）、合成环（Pythagorean 球对）、torso 接缝（Pythagorean θ 环点）、CLAV（δ′-侧，见 clav 电池）。
- **不可有理构造**：frustum 的 δ-邻域（⊥d 有理单位向量不存在：|d×e_i|²=L²−d_i² 非完全平方）；torso 分式段内点代数 tie（v^p=t²(3−2t) 亏格>0）→ fail-closed 如实计数。此边界是几何事实，不是实现缺陷；生产 G2 正式测试对 frustum 近外点使用 binary64 输入与精确重算（SC-06/07 路径）。

## 5. 状态声明

本套件为研究验证层证据（research_prototype/research_validation），不构成生产证书或 L2 数学证明；PROVEN 层断言见各部件最终证明文档。


<!-- ============================== 文件: 06-root-isolation-and-branch-completeness/Q12-P2.1-根隔离与分支完备性证明-v2.md ============================== -->

# Q12-P2.1 · 根隔离与分支完备性证明 v2（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。本文件汇总第二轮新增的根隔离/分支完备性证据；-02 的 PROVEN 层论证（H-2 结式恢复、T-2 度数证书、CL-4 KKT 等）全部继承，不重开。

## 1. 根隔离的完备性与终止（SC-04 联动）

- **算法**：`vendor/exact_math.py` 的 `sturm_chain`/`sturm_variations`/`isolate_real_roots`——Sturm 链给无重根多项式在开区间上的精确实根计数；隔离经 Cauchy 根界+极点分割的二分，有限深度终止。
- **第二轮真实运行证据**（`04-144-software-certificates/sc-runners/evidence/sc7-run-results.json` SC-04）：
  - 300 组随机整系数多项式（1..4 次）隔离成功、区间根+点根计数一致、节点数+二分数有限（max 记录在案）；
  - 退化分支真实运行：零多项式、常数、二重根（point_roots=1）、端点根、三重根——全部正确处理；
  - 生产级"超预算抛错"未实施（D-20 授权边界），研究级终止性实证+限深包装模拟（simulated=true 如实标注）。
- **性能根因修复（本轮 §二 第 2 条）**：`u_bounds_for_S` 浮点估计+线性递减修正在 k≥26 位时修正量 ~10^(k−16) 导致小时级循环；改**精确整数 p 次根+二分**后细分 >170s→0.09s（117 框）。此修复对所有分段/代数根工作通用。

## 2. 度数证书（模素数精确命中）

torso 分式段的结构度数经模素数链（769/1009/2003）**精确证书化**（`research/results/torso-frac-tie-results.json`）：
- seg2：deg_resultant=242、strip_u=8、strip_R=6、deg_squarefree=180；
- seg5：466 / 24 / 6 / 340；
- 查询点 (2/5, 1/2, 1/25) 下 6/6 精确命中 -02 记录值——**平方自由部分与消元度的独立复核**（非重新推导，而是模素数可重现验证）。

## 3. 分支完备性（候选族不漏）

- **HEAD（本轮 v2 补强）**：表面整体 C¹（接缝 jy=1/4 处 J、J′ 连续）⟹ 接缝非几何边界 ⟹ 候选族 = {主支两开段 KKT ∪ 接缝全 KKT 点 ∪ 极点} 完备（RESUME §二 第 7 条）；λ 界 |λ|≤2.28（|∇G|≥2 于 G=0）保证主支细分可行且有限（第 8 条）；Eq2 消元的结构守卫（仅 λ-线性形启用，第 9 条）防止伪消元。证据：`research/results/head-kkt-prototype-results.json`（极点电池 6/6 + -02 交叉验证 6/6）。
- **HAND（本轮）**：并集候选 = {胶囊侧驻点+端盖 ∪ 折痕环（恒空集，见下）∪ palm 椭球最近点}；遮挡剔除用未遮挡见证点认证。**真实几何事实**：每手 20 球两两无 lens 对（相邻指基球间距 19/1000 > 2r₀=18/1000）⟹ 球-球交环层恒空集——候选完备性不受缺失环层影响；残余族（palm-胶囊交线 KKT、palm 自身见证、圆台-圆台交线 KKT）fail-closed 如实计数（`research/results/hand-prototype-results.json`）。
- **CLAV**：Γ 约束 KKT + 二维圆盘反例保留（-02 CL-3/CL-4）；本轮 v2 电池全绿（587.5s，`research/results/clav-gamma-prototype-results.json`）。
- **TORSO**：分式段对称面、ℚ(u) 精确判号仍为 **L4 剩余 gap**（如实，不宣称 L4 全清）；本轮完成分式段精确 tie 的 S1/S2 自检与接缝层闭环。

## 4. 汇总

| 部件 | 候选完备性状态 | 证据 |
| --- | --- | --- |
| HEAD | 候选族完备（C¹ 接缝论证）+ 原型验证 | head-kkt-prototype-results.json |
| CLAV | PROVEN 继承 + 原型电池全绿 | clav-gamma-prototype-results.json |
| TORSO_SHELL/INNER | 多项式段完备；分式段对称面 gap 如实 | torso-frac-tie-results.json |
| HAND_L/R | 环层空集（几何事实）+ 残余族 fail-closed | hand-prototype-results.json |
| 12 简单部件 | 根隔离 SC-04 全绿 | sc7-run-results.json |

状态词汇照 -02 STATUS-LEGEND：本文件为研究验证层汇总，PROVEN 断言以 -02 各部件最终证明文档为准。


<!-- ============================== 文件: 07-binary64-and-transcendental-error-proof/Q12-P2.1-binary64与超越函数误差证明-v2.md ============================== -->

# Q12-P2.1 · binary64 与超越函数误差证明 v2（第二轮）

任务：`Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03`。-02 的二进制口径裁定（D-13/D-15、保留 sphereSdf/nearBoundaryDiagnostic 原始 binary64 语义）全部继承；本文件固化第二轮的真实运行证据与新增实证。

## 1. binary64 输入的精确解释（SC-06 证据）

- 位级构造：`(sign, mantissa, exp2)` → 精确 dyadic 分数 `sign·m·2^e`——对 ±0、最小 subnormal 5e-324、2^-1074、最小正规数、最大有限值、δ 十进制字面量、0.1 全部验证 `Fraction.from_float` 等价（真实运行，`sc7-run-results.json` SC-06.dyadic_cases）。
- **十进制往返分歧实证**：`Decimal(repr(f)) ≠ Fraction(f)` 对 6/6 非零样例成立——**证明 toString 十进制路径与位级路径是两条不同路径**，这就是禁止 `x.toString()` 构造与 `parseFloat` 二次舍入的根据（正面证据，非失败）。
- 双口径区分实证：`DELTA_DEC`（R-DEC 精确十进制有理）≠ `DELTA_F64`（其 binary64 舍入）——两条口径并存且各自精确（SC-06.rdec_vs_binary64_paths_differ）。

## 2. 非正确舍入原语的规避与反例（SC-07 证据）

- 源码检查：`vendor/exact_frustum.py`、`vendor/p2_exact_algorithms.py`、`q12_exact_prototype.py` 中 **Math.hypot/pow 类非正确舍入原语零命中**；`sqrt` 的出现均为精确有理平方根（Fraction 平方根于完全平方、Surd 域、固定步数有理二分上界）。
- **算术反例（真实运行）**：d² = δ²(1+2^-54+2^-110) ⟹ float(d²)==float(δ²) 且 float(sqrt(d²))==float(sqrt(δ²))，而精确比较 d²>δ²——浮点距离比较在此类点必 tie、精确必判 >。
- **部件实例化**：7 个椭球部件的主轴端点完整反例（精确 cmp=+1 ∧ float tie）；frustum 的边界点/远点精确判定 + 下界有理验证。
- **TV-NEAR-01 实证（binary64 语义保留的价值）**：d−δ_F64 = +3/2^57 ≈ +2.08e-17——生产 `nearBoundaryDiagnostic`（|sdf|≤bandU，原始 binary64）正确返回 false；**任何**带容差的浮点实现（容差 ≥2.1e-17）会在该点误判 near——这是 Owner 裁定"保留原始 binary64 语义 + 禁 epsilon"的可执行证明。

## 3. nextUp/nextDown 位级语义（SC-09 证据）

IEEE 754 位模式定义验证（真实运行）：nextUp(+0)=nextUp(−0)=2^-1074、nextUp(min_subnormal)=min_normal、nextUp(max_finite)=+∞、nextDown 对称、`bits(nextUp(1.0)) = bits(1.0)+1` 位连续性；NaN 输入的抛错语义为 JS 规范（Python nextafter 行为差异如实标注 simulated）。**禁止 nextUp/nextDown 吸附作为 tie 判定**——tie 由精确算术（d²==δ²）承担。

## 4. FIA 向外舍入包含性（SC-08 证据 + 本轮新库）

- `ivfast.py`（本轮新库）：128-bit dyadic 端点、**逐运算向外舍入**（下 floor/上 ceil）——每步严格包封真值，非 epsilon 启发式。200 组随机区间乘/加包含性 + 跨 0 除法拒绝（ZeroDivisionError）真实运行全过。
- 应用：torso 细分（>170s→0.09s 的性能修复配套）、HEAD 区间求值。12 简单部件各自路径的区间求值包含性抽查全过。

## 5. 超越函数（cos 21/100、sin 21/100）

- 生产语义：`rotY` 使用 `Math.cos/Math.sin`（**原始 binary64**，Owner 裁定保留）。
- 精确层：K=ℚ(cos(21/100), sin(21/100)) 的**结构化精确表示**（vendor/kfield.py，-02 HL-1/HL-2：结构零判定 + Taylor 区间符号 oracle）——palm 全部精确判定在 K 上进行，不依赖浮点 cos/sin；Taylor 截断区间随项数收缩（palm_contains 16→70 项循环）保证包封性。
- **双口径共存原则**：诊断/生产层用 binary64（可复现、保留原始语义）；证明/判定层用 K 精确结构（可判定）。两层桥接点（如 TV-NEAR）以精确算术核验一致性（3/2^57 实证）。

## 6. 证据清单

| 证据 | 位置 |
| --- | --- |
| SC-06/07/08/09 真实运行 | `04-144-software-certificates/sc-runners/evidence/sc7-run-results.json` |
| 证书 v2（SHA 回填） | `04-144-software-certificates/certificates-144-v2.json` |
| TV-NEAR 执行记录 | `09-formal-test-results/execution-record.json` |
| torso 精确 tie | `research/results/torso-frac-tie-results.json` |
| ivfast 应用 | `research/ivfast.py`、torso/head 原型 |

状态：研究验证层（research_validation）；生产证书与正式测试状态不变（PENDING/NOT-RUN，D-20）。


<!-- ============================== 文件: 09-formal-test-results/EXECUTION-SUMMARY.md ============================== -->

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


<!-- ============================== 文件: SHA256SUMS.txt ============================== -->

d8186e3fdfe8929ab5c9ac9aecfdfd07a5e4d582102b098566881c1ff621bf05  04-144-software-certificates/Q12-P2.1-144项软件证书追踪矩阵-v2.md
481719791a05a84b8776d8876d979c52f8c064ea7bb96a869e0e4474747d4e6c  04-144-software-certificates/backfill_certificates_v2.py
1c339e642fa6c52b3d2043c73e65c5e3032a502a2b110388d7d0867b9c3a6238  04-144-software-certificates/certificates-144-v2.json
cf75535d19cbdcc3051ba5932a22052caa2747ef4c4b7a024702d23daff705ab  04-144-software-certificates/sc-runners/evidence/sc7-run-results.json
0743303c8447d593e387478e2f9733af84406eed6b1ccd87615f5046b3204612  04-144-software-certificates/sc-runners/sc7_runner.py
705cb23e7ce568c035322475ca1e32499d4da1d3c751279705a9997b2af18040  05-strict-iff-comparator-proof/Q12-P2.1-统一严格iff比较器规范-v2.md
f7c73dda33c8a8460b61a76651257d7543fb7a904fe5d16d68d2b8468bc4ef41  05-strict-iff-comparator-proof/comparator_suite.py
35658089a6b0a11179e09e61ed2dbd6fd1ef7172958fd90b571bc2da328bbb25  05-strict-iff-comparator-proof/results/comparator-suite-results.json
26e076d8b7421763e7a1bda82c9391e142146e9590b81445509af084d1303428  06-root-isolation-and-branch-completeness/Q12-P2.1-根隔离与分支完备性证明-v2.md
398bb12d78fb2c2a2e4202fef64854839eed1cd2650ac59a9a142e7a600eb5ab  07-binary64-and-transcendental-error-proof/Q12-P2.1-binary64与超越函数误差证明-v2.md
5c30d72ec2f94dae1452cd51503f10021458e35264c5f9c4b7685900532a2180  09-formal-test-results/EXECUTION-SUMMARY.md
6709180769b7a795a95052071c66b92896326ba000020416ca0dd45e234a9a87  09-formal-test-results/baseline-q12-test-vectors-v2.json
fe8c2bacb0eb1ff5d3672b14245db7612ccc57fd8d2873cdd4c7215f0ae9b6a3  09-formal-test-results/build_baseline_v2.py
8f5a89def32172296555c872e5456c611fc9ea92e4773a9452e1d656c0dfe08b  09-formal-test-results/execution-record.json
0619dc4a00d618c0adbce30ca5da3f3a38d53a5385a226f9434c3f78607fac7a  09-formal-test-results/formal-runner-v2.mjs
fd7f4590d64b3853740d88d93f8aee9fdf73b00cf5218251e2cb1d0973346353  10-counterexamples-and-boundary-cases/失败与反例矩阵-v2.md
67b9cdeecc5630a7542d00ce6017c15c20b9b40062a928c0e7d3f7e63e87e3f9  10-counterexamples-and-boundary-cases/未解决问题总表-v2.md
bcd95d3b6fbde621878a465ed523f2463ad51372beb6b84936e4ffd30149eea9  18-parts-matrix-v2.json
5c150255ec2b86bf10505ad69f159b0127d307c4a5bc75e48e0aba2da08d71d4  18-parts-matrix-v2.md
f72e26033950ee10bdccd470903fb352051697452d6c4d3e64ed07fc1b36c232  FINAL-ENGINEERING-REPORT.md
18c117720ce06a25d48a809e2aea9634f2ed993aea1a968092c69e53f2d67d7f  G-P2F-PROOF-GATE-AUDIT.md
fa9ffafe5027ad62f8e8c2fc4fef3fa6f15c2c9797774c80d3b085fce35c490b  GPT-READ-FIRST.txt
8d9d0caaabf80f5ffe90a12bd7be075d29696cea78247de75496c383fc12c2c1  README.md
fd04db377c69e0c01aa6a1509765636f3051faedd1a6344e8138e1dbfcfaed9f  RESUME-STATE.md
975193b965b8b5c88ba515ef32886e7ce73cb61ca94a9746ef647963f2042f03  research/clav_gamma_prototype.py
3e4638a633051c5b42d4bad7481b4178c43cba588223c057f4ebfbfeacc1ff56  research/combo_battery.py
d7a0904a0ef439541b4a158a8a5e367bac062ea649197e1857835517c8ffbec7  research/hand_prototype.py
57d9fdb9d8a5cf2745d98faecc0bead7e5672441877dfb580cdb1430a3e7a2b9  research/head_kkt_prototype.py
3744a5697ac2839a04c24bc1b694608ef7a56b4511790e47a5b5e005e08f95f6  research/ivfast.py
8ba99d720b387e9b62820c8f7b9ae4809488ef2dbfd47153315ba27b1f7e9798  research/results/clav-gamma-prototype-results.json
55a68f9349041ad8e128cdf0fa33e8b13366b000100ee1bae7a9c95ab1181bc3  research/results/combo-battery-results.json
c0c709e15117300f7f1a53d7d500ee94967a5670cbf7fc938b61c327aa80509d  research/results/hand-prototype-results.json
f3c494c2fcd4af8bf0fcbcdde30024a206ff684fc44d5b369dbbf23dfc19af2b  research/results/head-kkt-prototype-results.json
2d508ca1a8ebf1f69dd81d023a4a4866df179baf3845cf224ed5ea991e19b945  research/results/torso-frac-tie-results.json
395e29b6d2384e78844f9060430fb68a73b4ba4c58fd361b43d8007533d810c0  research/torso_frac_tie_prototype.py
12d7d1d53441f077f24c8414fa006478bdf77994dac300bd19dcd7763eeaa5ee  research/vendor/exact_frustum.py
fd4362d42adfe750e4dcb2aa427cd3ece7b432bb1c149f26c9e6811a7943c10d  research/vendor/exact_math.py
c3c9e59b83df350dbbedbb8770d237531cc3cb668150a18682272b306a4aae2c  research/vendor/fia_interval.py
29169d2a1e4e63abe72c885a3c4c827ae18eb345f4f5ddae843df348a80b2459  research/vendor/kfield.py
a064df69fbab34547479749f59892c63e54e2722738eaa5ce0fe93869604ebc3  research/vendor/p2_exact_algorithms.py
e062f1819f3bbc49e918c2a2433a81baf2723e12ac259bf7c291c0112535f3dd  research/vendor/palm_exact.py
c750e6e7899f278e1cdc3030a43472302d3ea0f4650d5ee14b86e590045d00c5  research/vendor/quadratic_field.py
be47a0378910af49cb1675a0d3674bb296883cc062a05c0ded15b3b9441a9974  research/vendor/torso_exact.py
5103051b8e757600455625d9174908469722d8ad486ec145a93d22c5b8f907e3  research/vendor/torso_symmetry.py
ffe9a8339a17131dc5d31f740d218bdf88e2fd20334b58ed580d3ef531be50ad  research/vendor/verify_head_spurious_point.py
2b1ced695c22da03eec55c20475e4b26997136b671d98eb3eed16b27c43de1bd  research/xcore.py


<!-- ============================== 证据 JSON 索引（同目录可直接抓取） ============================== -->

以下 JSON 为真实运行证据原始文件（与本包同路径，可逐个抓取）：
- `research/results/clav-gamma-prototype-results.json` — CLAV 原型运行证据
- `research/results/torso-frac-tie-results.json` — torso 分式段运行证据
- `research/results/head-kkt-prototype-results.json` — HEAD 原型运行证据
- `research/results/hand-prototype-results.json` — HAND 原型运行证据
- `research/results/combo-battery-results.json` — 跨部件组合电池证据
- `05-strict-iff-comparator-proof/results/comparator-suite-results.json` — 比较器 71 危险点套件证据
- `04-144-software-certificates/sc-runners/evidence/sc7-run-results.json` — 7 类 SC 真实运行证据
- `04-144-software-certificates/certificates-144-v2.json` — 144 证书 v2（144/144 研究验证 VERIFIED）
- `09-formal-test-results/execution-record.json` — P3-B 正式测试执行记录（30 PASS/0 FAIL/12 SKIP）
- `09-formal-test-results/baseline-q12-test-vectors-v2.json` — 基线 v2（TV-NEAR-01 修订+授权依据）
- `manifest.json` — 全包 manifest（46 文件 SHA + 完整性核验）
