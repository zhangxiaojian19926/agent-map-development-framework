---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/skill-routing/spec.md
source_sha256: 22164f55b8f3629c62534431cd42ab00483c9171cb5cd2adfcc5df973df0e7d7
problem_id:
sources:
  - ledger/specs/skill-routing/spec.md
---

# skill-routing 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/skill-routing/spec.md](../../../../../ledger/specs/skill-routing/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：每条工作流在阶段路由表和对外指南中各有一个可指名的路由落点，同一条工作流没有第二个可自动选中的入口；工作流 2 的四条内部路径留在 `flow-02` 正文里。每条路由在自己的进入条件成立时被机器路由单独选中为唯一主路由，同一时刻不得有两条路由同时成为主路由，不成立的路由仍留在条件桶里。
- 验证或批准依据：来源规格已同步；`tests/test_workflow_entry_conditions.py` 用例锁住「主路由恰好一条」与「每条路由在自己的条件下单独入选」。
- 限制：本页是规格摘要。机器判定落在哪个桶属于 `agent-workflow-routers` 的规格，不在本页重复定义。
- 触发条件：要查某条工作流的落点是否唯一，或要判断一次请求为什么只选中一条路由时。
- 不适用条件：要查工作流 2 内部四条路径各自点名哪些技能时——那属于路由正文，不属于落点唯一性。
- 被排除的解释：本页不为任何工作流新建第二个自动入口，也不把工作流 2 的路径拆成独立技能。
- 来源哈希：`22164f55b8f3629c62534431cd42ab00483c9171cb5cd2adfcc5df973df0e7d7`
