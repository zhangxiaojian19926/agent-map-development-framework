---
type: requirement
artifact_kind: requirement
created: 2026-12-27
confidence: EXTRACTED
status: approved
module_ids: []
source_path: ledger/specs/project-layout-governance/spec.md
source_sha256: 600c05d2944973a6618ceebc03b217617390145216af8a73c6bb54273e51adca
problem_id:
sources:
  - ledger/specs/project-layout-governance/spec.md
---

# project-layout-governance 需求

本页提取自已同步的能力规格，不是另一份验收标准。当前需求以来源规格为准。

## 记录

- 来源：[ledger/specs/project-layout-governance/spec.md](../../../../../ledger/specs/project-layout-governance/spec.md)
- 模块：工程壳公共规则，无业务模块
- 结论：初始化或升级目标项目时只向 `.agent-framework/` 复制运行所需的明确文件集合，维护者测试、历史验收、历史计划、发布工作流与仅服务于公共壳开发的资料不因位于通用文档目录而被复制；运行时必需的公共规则、技能、模板、CLI 与许可证保持完整，已有项目人工内容被保留。分发复制保留源文件的可执行位：源分发中可执行的脚本在安装副本中同样可执行，不因复制降级为仅可读；安装副本中由系统写入的普通文档具有组可读权限，不退化为仅所有者可读。验证覆盖权限维度：清单登记为可执行的分发文件在分发源与安装副本中都可执行，登记为不可执行的文件不在安装副本中被赋予执行位；权限漂移由分发检查报出相对路径与期望权限，检查保持只读。
- 验证或批准依据：来源规格已同步。权限相关条款由变更 `2026-12-27-preserve-distribution-file-modes` 追加，其验证记录是该 change 的 `verified-problem.json`。置信度为 EXTRACTED。
- 限制：本页是规格摘要。ledger 主规格仍是当前需求。压缩包解压、第三方安装器、容器镜像层与网络文件系统上的权限保留不在该变更的验证范围内。
- 来源哈希：`600c05d2944973a6618ceebc03b217617390145216af8a73c6bb54273e51adca`
