---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/host-neutral-onboarding/spec.md
source_sha256: 2c7a9e63a8977b8a8c8fcf2ec815feaf6d2834e142254340c309ba2a8d865c10
problem_id:
sources:
  - ledger/specs/host-neutral-onboarding/spec.md
---

# host-neutral-onboarding 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/host-neutral-onboarding/spec.md](../../../../../ledger/specs/host-neutral-onboarding/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：只有一句需求、没有仓库与源码时，通用初始化入口产出基础资料，索引与实际地图为 N/A，handoff 为 READY_FOR_PLANNING，`initialization` 可为 COMPLETE。方案讨论在 `flow-02` 的方案讨论环节进行；讨论结论写出而未批准时交接为 NEEDS_DESIGN_APPROVAL，但 `initialization` 仍可为 COMPLETE。无源码工程的 `goal` 与 `non_goals` 可以记为未核对且无证据，设计类字段记为不适用并写明原因。旧 `new` 命令的明确审批检查保留。
- 验证或批准依据：来源规格已同步，变更 `move-design-discussion-out-of-bootstrap` 的实现与测试已完成。置信度为 EXTRACTED。
- 限制：本页是规格摘要。ledger 主规格仍是当前需求。本变更没有 `verified-problem.json`，因此没有问题页。
- 触发条件：跨宿主接入时，空工程与新需求路线的完成判定；或需要知道设计批准在整条链上的位置。
- 不适用条件：真实宿主的端到端验收与换宿主恢复仍按各自证据判定，不由本页推断。
- 被排除的解释：本页不把初始化完成说成业务实现获批，也不把已有源码工程的接入路径改写。
- 来源哈希：`2c7a9e63a8977b8a8c8fcf2ec815feaf6d2834e142254340c309ba2a8d865c10`
