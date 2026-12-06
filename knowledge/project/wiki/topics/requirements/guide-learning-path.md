---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/guide-learning-path/spec.md
source_sha256: b8e2318536eca96755d1949c9ad8978828359fae5a3e9437ed8697372dcc9526
problem_id:
sources:
  - ledger/specs/guide-learning-path/spec.md
---

# guide-learning-path 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/guide-learning-path/spec.md](../../../../../ledger/specs/guide-learning-path/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：对外指南既给出学习路径，也给出任务路由：教程「每条工作流详解」的每个小节与对应路由正文的路径和环节同名、同数量，不保留路由正文里不存在的路径；属于其它路由的动作以指向那条路由的方式说明。同一工作流在教程、对外指南与引导卡里只有一个名字。
- 验证或批准依据：来源规格已同步；`tests/test_workflow_entry_conditions.py` 的 `GuideNameConsistencyTest` 锁住两张表与小节标题同名，并锁住教程「工作流 2」含方案讨论、设备发布指向发布链。
- 限制：本页是规格摘要。触发词与名称不互相包含是规格有意设计：名称给人看，触发词给模型自动选路用。
- 触发条件：读者在同一份指南里看到同一条工作流出现两个名字，或教程列出的路径与路由正文对不上时。
- 不适用条件：教程与引导卡已经一致、路由正文的路径集合与教程一致时。
- 被排除的解释：本页不把教程当成另一份验收标准，也不用教程的名字改写路由正文。
- 来源哈希：`b8e2318536eca96755d1949c9ad8978828359fae5a3e9437ed8697372dcc9526`
