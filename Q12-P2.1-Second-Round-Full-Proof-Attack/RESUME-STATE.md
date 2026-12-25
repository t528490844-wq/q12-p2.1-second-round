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
