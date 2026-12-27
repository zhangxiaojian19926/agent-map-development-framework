# 任务：分发副本保留文件权限

规格来源：`ledger/changes/2026-12-27-preserve-distribution-file-modes/specs/project-layout-governance/spec.md`
设计来源：`ledger/changes/2026-12-27-preserve-distribution-file-modes/design.md`

## 1. 规格与准备

- [x] 1.1 确认根因在框架落盘入口而非目标工程：`atomic()` 用 `mkstemp` 落盘导致 0600，`generation_changes()` 复制时不带模式（PROJECT-LAYOUT-GOVERNANCE-R02-S04、PROJECT-LAYOUT-GOVERNANCE-R02-S05）。
- [x] 1.2 确认 `workflow.py` 已对 hooks 单独 `chmod(0o755)`，作为「执行位在写入链路丢失」的既有旁证。

## 2. 落盘权限

- [x] 2.1 `atomic()` 增加 mode 参数：显式 mode 按值落盘；未给出时，`.framework/local-state/` 下用 0600，其余用 0644（PROJECT-LAYOUT-GOVERNANCE-R02-S05）。
- [x] 2.2 变更项新增可选 `mode` 字段，`owned_changes()` 与 `apply_files()` 贯通该字段（PROJECT-LAYOUT-GOVERNANCE-R02-S04）。
- [x] 2.3 `owned_changes()` 在「内容哈希一致但权限不同」时仍产出变更项，使已有工程能被修复而非跳过（PROJECT-LAYOUT-GOVERNANCE-R02-S04）。

## 3. 分发复制

- [x] 3.1 `generation_changes()` 读取分发源文件可执行位，`.agent-framework/` 副本按 0755/0644 落盘（PROJECT-LAYOUT-GOVERNANCE-R02-S04）。
- [x] 3.2 分发源脚本在安装副本中按文档调用方式可运行（PROJECT-LAYOUT-GOVERNANCE-R02-S04）。

## 4. 分发检查门禁

- [x] 4.1 `framework-manifest.json` 记录分发可执行文件清单，`tools/update-manifest` 刷新该键（PROJECT-LAYOUT-GOVERNANCE-R06-S03）。
- [x] 4.2 `tools/check-framework` 校验清单与工作树的可执行位一致，报错指出相对路径且保持只读（PROJECT-LAYOUT-GOVERNANCE-R06-S03）。
- [x] 4.3 `tools/check-project` 校验安装副本中清单登记可执行的文件确实可执行（PROJECT-CLOSURE-CHECK-R02-S06）。
- [x] 4.4 门禁接入 CI 与 pre-commit，文档契约（安装说明中的检查输出文案、zip 解压后的权限补救步骤）同步（PROJECT-LAYOUT-GOVERNANCE-R06-S01）。
- [x] 4.5 项目侧只判定运行时包实际分发的可执行文件，公共壳自用门禁不报成缺失副本（PROJECT-CLOSURE-CHECK-R02-S07、PROJECT-LAYOUT-GOVERNANCE-R06-S04）。

## 5. 验证与收口

- [x] 5.1 单元测试覆盖新增行为，关联局部快测通过。
- [x] 5.2 全量 unittest、`check-framework`、`check-traceability`、`check-changes` 通过。
- [ ] 5.3 知识摄入：把本次根因与判定规则写入项目知识库，留下符合 schema 的回执。
- [ ] 5.4 delta 同步进 `ledger/specs/project-layout-governance/spec.md`，change 移入 `ledger/archive/`。
