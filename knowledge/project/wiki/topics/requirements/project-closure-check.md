---
type: requirement
artifact_kind: requirement
created: 2026-11-08
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/project-closure-check/spec.md
source_sha256: 0a66569e4b980d38527b97dae84876f36ba0bd9fda4ae389ba4d27ed5ab48dbe
problem_id:
sources:
  - ledger/specs/project-closure-check/spec.md
---

# project-closure-check 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/project-closure-check/spec.md](../../../../../ledger/specs/project-closure-check/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：使用者项目的欠账检查随公共包送达，并与公共壳使用同一份只读判定。同一份报告同时列出活动 change 的知识回执欠账，包括回执缺失、回执指向的页面不存在，以及来源哈希不符。默认写出报告并以成功状态退出；严格模式以失败状态退出；两种模式的欠账清单一致。该检查不创建知识库、不写入知识页、不移动 change。本能力生效前已经归档且没有回执的 change，不被这份报告当成欠账。欠账类别在四类之外增加第五类：分发副本的权限漂移。清单登记为可执行的分发文件在安装副本中丢失执行位时必须报出该文件，说明重新安装公共包才能修复，检查本身不改权限。公共壳自身保留、从不随运行时包分发的门禁不算缺失副本，运行时包确实分发而副本缺失的可执行文件仍然报出。
- 验证或批准依据：来源规格已同步，变更 `add-completion-knowledge-ingest` 获得单独的初始化与写入授权。第五类由变更 `2026-12-27-preserve-distribution-file-modes` 追加，其验证记录是该 change 的 `verified-problem.json`。置信度为 EXTRACTED。
- 限制：本页是规格摘要。ledger 主规格仍是当前需求。
- 来源哈希：`0a66569e4b980d38527b97dae84876f36ba0bd9fda4ae389ba4d27ed5ab48dbe`
