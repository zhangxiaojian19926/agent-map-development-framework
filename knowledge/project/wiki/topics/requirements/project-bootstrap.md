---
type: requirement
artifact_kind: requirement
created: 2026-12-06
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/project-bootstrap/spec.md
source_sha256: 077f5ad54caafd5f61a3884351ea6465bd2289624782f2da5ce06ac4e6fda1c8
problem_id:
sources:
  - ledger/specs/project-bootstrap/spec.md
---

# project-bootstrap 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/project-bootstrap/spec.md](../../../../../ledger/specs/project-bootstrap/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：初始化只把工程搞好。无源码的全新需求不写设计草案，也不等设计批准；资料、覆盖、地图、handoff 与 doctor 满足时 `initialization=COMPLETE`。`NEEDS_DESIGN_APPROVAL` 只由方案讨论产生：讨论结论写入 `docs/project/design-input.md`，必须含「已确认决策」与「未决项」两节，未决项为空或「无」才允许 `--approve design=SHA256` 记录批准，文件内容变化后旧批准失效。`new` 命令的三份批准门禁与旧 CLI 退出码保持不变。
- 验证或批准依据：来源规格已同步，变更 `move-design-discussion-out-of-bootstrap` 的实现与测试已完成。置信度为 EXTRACTED。
- 限制：本页是规格摘要。ledger 主规格仍是当前需求。本变更没有 `verified-problem.json`，因此没有问题页。
- 触发条件：无源码的全新需求要接入工程壳；或要在方案讨论后记录设计批准。
- 不适用条件：已有源码工程的接入、地图、覆盖、资料与 handoff 判定不变；逆向交接与公开研究交接自身的状态字段不变。
- 被排除的解释：本页不把「初始化完成」写成「方案已定」，也不把设计批准写成初始化完成的前置。
- 来源哈希：`077f5ad54caafd5f61a3884351ea6465bd2289624782f2da5ce06ac4e6fda1c8`
