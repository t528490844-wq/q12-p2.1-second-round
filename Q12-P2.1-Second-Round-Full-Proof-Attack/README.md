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
