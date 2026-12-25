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
