---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/agent-workflow-routers/spec.md
source_sha256: 918c37d73beafb1f914a0bd4f1eccf4162fe617a3b77d65a20a6bb68ada5618b
problem_id:
sources:
  - ledger/specs/agent-workflow-routers/spec.md
---

# agent-workflow-routers 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/agent-workflow-routers/spec.md](../../../../../ledger/specs/agent-workflow-routers/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：十五条路由不变。机器路由改为按每条路由自己的进入条件判定：未接入的工程按定义是业务工程，空工程的新行为请求指向工作流 1；明确要求逆向时指向工作流 6，下一项按取证、证据归并、设计交接排序；模块结构变了、公共壳出新版要跟进、规格已批准且实现之后、需要市场或竞品事实、公共壳有未发布内容这五种事实各自成立时各自入选；设备发布按工作流 13 登记产物、11 检查候选、12 适配渠道的先后走。同一时刻只有一条主路由，其余留在条件桶并写明由哪一条承接；请求没有明确要求逆向时逆向三条判为不适用，公共工程壳仓库里的改动由工作流 14 承接。
- 验证或批准依据：来源规格已同步，change `align-fifteen-workflows-with-reality` 的实现与测试已完成：`tests/test_workflow_entry_conditions.py` 16 例与 `tests/test_workflow_routes.py` 17 例全绿，13 个代表性场景实跑留证。
- 限制：本页是规格摘要，ledger 主规格仍是当前需求。15 条路由正文的文字本次逐字节未改，改的是机器判定与文档的对应关系。触发词与名称不互相包含是规格有意设计，不在本次范围。
- 触发条件：给一次请求要判断该走哪条工作流；判定结果与教程「15 条一览」、引导卡或路由正文对不上时。
- 不适用条件：判定结果与三处文档一致、每条路由在自己的条件下单独入选时。日常开发四类路径仍由工作流 2 内部承接。
- 被排除的解释：本页不新增第十六条路由，也不把机器判定写成路由正文的一部分。
- 来源哈希：`918c37d73beafb1f914a0bd4f1eccf4162fe617a3b77d65a20a6bb68ada5618b`
