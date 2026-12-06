---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/agent-workflow-routers/spec.md
source_sha256: 495b5245a18bab54e45a47b8520c07aed5ed20caac70a9e9e781a9608d819569
problem_id:
sources:
  - ledger/specs/agent-workflow-routers/spec.md
---

# agent-workflow-routers 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/agent-workflow-routers/spec.md](../../../../../ledger/specs/agent-workflow-routers/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：十五条路由不变。`flow-01` 完成初始化后交接到 `flow-02` 的方案讨论环节，不再因设计未批准而停止，失败路径仍停在根因。`flow-02` 正文里的方案讨论环节同时点名 `brainstorming`、`codebase-design`、`domain-modeling` 及其改编层，按 `discovery-questioning` 的节奏提问，产出含「已确认决策」与「未决项」两节的 `docs/project/design-input.md`；未决项清空并经用户批准后，由 Agent 计算哈希并用 `accept-docs --approve design=SHA256` 记录，之后才进入规格。该环节不写实现步骤、不创建 `tasks.md`、不创建账本 change。`framework flow --request` 的 check 仍在缺可核验批准时返回 `NEEDS_DESIGN_APPROVAL`，设计批准仍是进入开发的前置。
- 验证或批准依据：来源规格已同步，变更 `move-design-discussion-out-of-bootstrap` 的实现与测试已完成。置信度为 EXTRACTED。
- 限制：本页是规格摘要。ledger 主规格仍是当前需求。本变更没有 `verified-problem.json`，因此没有问题页。
- 触发条件：新行为要改行为、接口或验收并走 `flow-02`；初始化完成后要谈方案；逆向交接之后要继续谈方案。
- 不适用条件：只读审计、纯文档和既有规格修复不走这条新行为必经链。`flow-03` 至 `flow-15` 的入口与停点不变。
- 被排除的解释：本页不把方案讨论写成第十六条路由，也不把它写成初始化的一步。
- 来源哈希：`495b5245a18bab54e45a47b8520c07aed5ed20caac70a9e9e781a9608d819569`
