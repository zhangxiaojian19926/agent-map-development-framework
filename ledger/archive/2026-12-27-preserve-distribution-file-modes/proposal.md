## Why

公共工程壳初始化到目标工程后，分发副本的文件权限全部退化为 `-rw-------`（0600），且脚本丢失可执行位。

实测（2026-12-27，目标工程 `情感博主出片系统`）：`.agent-framework/` 内 234 个文件全部为 0600 或 0711，没有一个是 0644/0755；源仓库同���文件为 0644/0755。直接后果有两类：

1. **可执行位丢失，脚本无法按文档调用。** 运行时包内 22 个文件在源仓库是 100755（`skill/llm-wiki/scripts/*.sh` 13 个、`find-polluter.sh`、`render-graphs.js`、`review-package`/`sdd-workspace`/`task-brief`、`start-server.sh`/`stop-server.sh`、`project-shell-bootstrap` 2 个、`tools/check-project`），文档中以 `./render-graphs.js`、`scripts/review-package`、`bash scripts/ingest.sh` 等形式调用它们。安装副本丢失执行位后，这些调用在目标工程里不可用。
2. **默认权限退化为仅所有者可读。** 全部 0600 使协作环境下的组/其他用户无法读取，连同 `docs/project/*.md`、`AGENTS.md`、`framework-project.json` 也受影响；Git 记录的是内容而不是权限，问题在提交后仍持续存在。

根因在框架侧，不在目标工程：

- `tools/framework_core/storage.py:40` 的 `atomic()` 用 `tempfile.mkstemp()` 落盘。`mkstemp` 固定创建 0600 文件，而 `os.replace()` 保留临时文件的模式，因此**所有**经 `apply_files → atomic` 写出的文件都是 0600。这是唯一落盘入口，所以工程根文档、`docs/project/`、知识库、`.agent-framework/` 副本全部受影响。
- `tools/framework_core/generation.py:39` 的 `generation_changes()` 把分发载荷复制进 `.agent-framework/` 时只复制文本，不携带模式。源文件的 0755 信息在复制中丢失。
- `owned_changes()` 与 `apply_files()` 的变更项只有 `path`/`before_sha256`/`content`/`delete`，没有 mode 概念，落盘环节无从恢复权限。
- `tools/check-framework` 的 `inventory()` 只算 sha256 指纹，不校验 mode，因此分发完整性检查无法发现该退化。

`workflow.py:46` 已对 hooks 单独做了 `chmod(0o755)` 补救，说明执行位在写入链路中确实会丢失，只是此前没有覆盖分发副本。

## What Changes

- `storage.atomic()` 落盘后按内容类型恢复权限：普通文档默认 0644，显式传入 mode 时按传入值落盘。
- `generation.py` 复制分发载荷时读取源文件的可执行位，并把它作为变更元数据传递到落盘环节。
- `owned_changes()` / `apply_files()` 的变更项新增 mode 字段，贯穿生成到落盘的完整链路。
- `tools/check-framework` 增加「分发内可执行文件在安装副本中必须保持可执行」的门禁，并纳入清单指纹。
- `framework-manifest.json` 记录分发文件的可执行位，使安装副本的权限期望可被外部校验。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `project-layout-governance`：运行时分发必须保留源文件的可执行位；分发检查必须覆盖权限维度。

## Impact

涉及 `tools/framework_core/storage.py`、`tools/framework_core/generation.py`、`tools/check-framework`、`tools/update-manifest`、`framework-manifest.json`、相关单元测试与文档契约。

行为变化：经框架写入的文件权限从 0600 变为 0644（可执行脚本为 0755）。目标工程中已存在的 0600 文件不会被本次变更自动改写；已初始化工程需要重跑分发安装流程才能修复副本权限，这一步由使用者按升级流程执行。

不涉及：业务源码、模块局部规则、`docs/project/` 人工正文、知识内容、活跃账本 change 的归档，以及真实宿主/设备/部署。
