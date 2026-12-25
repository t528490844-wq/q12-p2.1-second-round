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
