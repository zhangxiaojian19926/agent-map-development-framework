---
type: problem
artifact_kind: problem
created: 2026-12-27
confidence: EXTRACTED
status: verified
module_ids: []
source_path: ledger/archive/2026-12-27-preserve-distribution-file-modes/verified-problem.json
source_sha256: 46a2e53009511d1405d7bd052e6fb4fc59cac6373eeb03e88e09f03501bddc90
problem_id: p-distribution-loses-file-modes
sources:
  - ledger/archive/2026-12-27-preserve-distribution-file-modes/verified-problem.json
  - ledger/archive/2026-12-27-preserve-distribution-file-modes/proposal.md
  - ledger/archive/2026-12-27-preserve-distribution-file-modes/design.md
applies_when: 已初始化的工程里安装副本脚本报「权限不够」或「找不到命令」，或安装副本的文件权限整体是 0600，或需要判断落盘链路是否丢权限时，用本页记录的根因与判定规则核对。
not_applicable_when: 权限位由用户手工改动、与分发源不一致，或问题出在压缩包解压、第三方安装器、容器镜像层与网络文件系统时，本页不适用；那些环节的权限保留不在本轮结论范围内。
preconditions: []
confusable_with: []
supersedes:
superseded_by:
retraction_reason:
derived_from: []
affects: []
---

# p-distribution-loses-file-modes 问题

## 记录

- 来源：[verified-problem.json](../../../../../ledger/archive/2026-12-27-preserve-distribution-file-modes/verified-problem.json)
- 模块：工程壳公共规则，无业务模块
- 结论：安装副本权限退化的根因在框架落盘入口，不在目标工程。三层同时丢失：`tools/framework_core/storage.py` 的 `atomic()` 用 `tempfile.mkstemp()` 落盘，POSIX 固定创建 0600，而 `os.replace()` 是 inode 级替换、保留临时文件的模式位，于是所有经 `apply_files → atomic` 写出的文件恒为 0600；`tools/framework_core/generation.py` 的 `generation_changes()` 只复制分发源文件的文本、不带模式，源文件 0755 与 0644 复制后无法区分；变更项结构只有 `{path, before_sha256, content}`，没有 mode 概念，落盘环节接不住权限。`tools/framework_core/workflow.py` 早已对 hooks 单独 `chmod(0o755)`，是「执行位在写入链路丢失」的既有旁证。修复后的判定是：mode 随变更项传递，`atomic()` 未给出 mode 时 `.framework/local-state/` 用 0600、其余用 0644；分发副本只保留可执行与不可执行的区分，统一写 0755 与 0644；`owned_changes()` 在内容哈希一致但权限不符时仍产出变更项，使已安装工程能被修复而不是被跳过；清单新增 `executables` 顶层键登记分发可执行文件，`check-framework` 双向校验清单与工作树；项目侧 `distribution_mode_problems` 只判定运行时包实际分发的文件，公共壳自用门禁不报成缺失副本。
- 验证或批准依据：`tests/test_distribution_file_modes.py` 20 例全绿；`chmod -x skill/llm-wiki/scripts/ingest.sh` 后 `tools/check-framework` 报 `declared executable but not executable: skill/llm-wiki/scripts/ingest.sh` 并以 1 退出，恢复后 `PASS: 704 inventoried files, 37 skills, 26 executables`；真实工程重装公共包后 `.agent-framework/` 权限分布从 234 个 0600 变为 211 个 0644 与 22 个 0755，该工程 `check-project` 的 distribution mode 欠账归零；全量 unittest 606 例、`check-framework`、`check-traceability`、`check-changes` 通过。
- 限制：只覆盖落盘与分发复制两个环节。压缩包解压、第三方安装器、容器镜像层与网络文件系统上的权限保留不在本轮范围，zip 解压后仍需人工执行安装指南里的 `chmod`。跨平台只在本机 macOS 上实测，Linux 与 Windows 未验证。目标工程侧只验证了权限恢复与欠账归零，未验证这些脚本在目标工程里被实际业务调用。
- 触发条件：安装副本脚本报「权限不够」或「找不到命令」，或安装副本文件权限整体是 0600，或需要判断落盘链路是否丢权限时。
- 不适用条件：权限位由用户手工改动，或问题出在解压、安装器、镜像层、网络文件系统时。
- 被排除的解释：不是 git 的 `core.fileMode` 导致，源仓库磁盘 mode 与 git index 完全一致（672×644 与 26×755）；不是 `umask` 噪声，分发副本统一写 0755 与 0644 而不复制完整 rwx 正是为了避免它。
- 来源哈希：`46a2e53009511d1405d7bd052e6fb4fc59cac6373eeb03e88e09f03501bddc90`
