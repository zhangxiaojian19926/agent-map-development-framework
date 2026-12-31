# 分发权限修复与 git 残留清理记录

> 2026-12-27 至 2026-12-31 的历史记录，不是现行操作说明。现行规则以 [验证指南](../../maintainer/verification.md) 与 [CHANGELOG](../../../CHANGELOG.md) 为准。

范围：分发副本丢失文件权限的修复（含一次已安装工程的权限恢复与资料重新接受）、陈旧 git 锁清理、残留 worktree 与遗留分支清理。验证环境为本机 macOS，Python 3.13；Linux 与 Windows 未验证。

## 一、分发副本丢失文件权限（2026-12-27）

### 根因

三层同时丢失，缺一层都无法解释观察到的现象：

| 层 | 位置 | 现象 |
|---|---|---|
| 落盘 | `tools/framework_core/storage.py` 的 `atomic()` | `tempfile.mkstemp()` 按 POSIX 固定创建 0600；`os.replace()` 是 inode 级替换、保留临时文件模式位，于是所有经 `apply_files → atomic` 写出的文件恒为 0600 |
| 分发复制 | `tools/framework_core/generation.py` 的 `generation_changes()` | 只复制分发源文件的文本、不带模式，源文件 0755 与 0644 复制后无法区分 |
| 变更项 | `owned_changes()` 与 `apply_files()` | 变更项只有 `{path, before_sha256, content}`，没有 mode 概念，落盘环节接不住权限 |

旁证：`tools/framework_core/workflow.py` 早已对 hooks 单独 `chmod(0o755)`，说明「执行位在写入链路丢失」是既有事实。

实测一个已初始化工程的 `.agent-framework/`：234 个文件全为 0600，其中 22 个是文档明确要求直接执行的脚本（`./render-graphs.js`、`./find-polluter.sh`、`scripts/review-package`、`scripts/sdd-workspace`、`scripts/task-brief` 等），在安装副本里根本跑不起来。

### 改动

- `atomic(root, rel, content, mode=None)`：未给出 mode 时 `.framework/local-state/` 用 0600、其余用 0644；mode 在 `os.replace` 之前设到临时文件上，因为 replace 保留 inode 模式位。
- 变更项增加可选 `mode`，`owned_changes(root, outputs, deletions, modes)` 与 `apply_files()` 贯通；内容哈希一致但权限不符时仍产出变更项，使已安装工程能被修复而不是被跳过。
- `generation_changes()` 读取分发源文件可执行位，`.agent-framework/` 副本按 0755/0644 落盘。
- `framework-manifest.json` 新增顶层 `executables` 键（26 项），`tools/update-manifest` 刷新它；`tools/check-framework` 双向校验清单与工作树的可执行位（缺执行位与多余执行位都报错，检查保持只读）。
- `tools/framework_core/closure.py` 新增 `distribution_mode_problems()`，`tools/check-project` 接入第五类欠账（安装副本丢了执行位）。

### 自查出的两处缺陷

1. `distribution_mode_problems()` 初版把清单全部 26 个可执行文件当成安装副本检查，但其中 4 个是公共壳自用的门禁（`check-framework`、`check-changes`、`pre-commit-check`、`prepare-release`），从不随运行时包分发。结果是每个真实工程都会误报 4 条 `MISSING_FILE`。为此在 `generation.py` 抽出 `RUNTIME_SHIPPED_FILES` 作为「运行时包实际分发哪些单文件」的单一事实源，`distribution_mode_problems()` 用它收窄判定范围；清单仍登记全部分发可执行文件，源仓库的分发检查照常校验每一个。
2. 两处中断模拟测试用 `patch.object(storage, 'atomic', 替身)` 注入故障，替身只接受 `(root, rel, content)`，在 journal 写入改带 `mode=` 关键字后抛 `TypeError`。已把两个替身的签名改为 `(root, rel, content, mode=None)` 并原样转发。

### 验证

| 检查 | 结果 |
|---|---|
| `tests/test_distribution_file_modes.py`（新增） | 20 项通过。覆盖落盘权限、内容一致而权限不符仍产出变更项、副本保留执行位、门禁双向校验、安装副本权限判定，以及「公共壳自用门禁不报成缺失副本」 |
| 门禁实测 | `chmod -x skill/llm-wiki/scripts/ingest.sh` 后 `tools/check-framework` 报 `declared executable but not executable: skill/llm-wiki/scripts/ingest.sh` 并以 1 退出；恢复后 `PASS: 704 inventoried files, 37 skills, 26 executables`（合并远端发布提交后为 708） |
| 已安装工程重装 | `.agent-framework/` 权限分布从 234 个 0600 变为 211 个 0644 与 22 个 0755；该工程 `check-project` 的 distribution mode 欠账归零 |
| 全量回归 | `python3 -m unittest discover -s tests` 606 项通过，退出码 0 |
| 三道门禁 | `check-framework`、`check-traceability`、`check-changes` 均通过 |

同一次修复之后，该工程重新接受项目资料（`accept-docs`）后 `documentation=COMPLETE`、`initialization=COMPLETE`、`maps=READY`。过程发现 200 条证据的锚点全部仍成立（0 丢失），失效的只是 16 个文件哈希。

账本 change `2026-12-27-preserve-distribution-file-modes` 已同步规格、写入知识页与回执，归档在 `ledger/archive/2026-12-27-preserve-distribution-file-modes/`。

## 二、陈旧 git 锁清理（2026-12-27）

### 现象

提交权限修复时 `git commit` 失败：

```text
fatal: cannot lock ref 'HEAD': Unable to create '.../.git/HEAD.lock': File exists.
Another git process seems to be running in this repository, or the lock file may be stale
```

清理 `HEAD.lock` 后再次提交，又报 `refs/heads/main.lock` 存在；清理后提交成功。提交时另有一条 `error: task 'reflog-expire' failed`，原因是残留 worktree 的 `HEAD.lock` 仍在，提交本身不受影响。

### 判定依据

- 锁文件时间：`HEAD.lock`、`refs/heads/main.lock`、`logs/refs/heads/main.lock`、`logs/HEAD.lock`、`objects/maintenance.lock` 均为 12-27 08:32 的同一秒；`ORIG_HEAD.lock` 为 12:08。
- 仓库最后一次提交是 12-20 19:25，锁文件却停在 12-27，与任何可达的 git 操作对不上。
- 在锁文件上跑 `lsof` 没有输出，说明没有进程持有它们。
- `pgrep` 查到的都是无关常驻进程（Clash、uv 启动的 MCP 服务、WorkBuddy 沙箱、CodeGraph 节点），没有任何 git 事务在执行。

### 处理

分两次删除 9 个陈旧锁文件（没有改动任何被跟踪文件）：

| 轮次 | 删除的文件 |
|---|---|
| 第一次 | `.git/HEAD.lock`、`.git/ORIG_HEAD.lock` |
| 第二次 | `.git/refs/heads/main.lock`、`.git/logs/refs/heads/main.lock`、`.git/logs/HEAD.lock`、`.git/objects/maintenance.lock`、`.git/refs/heads/fix/exclude-worktrees-from-discovery.lock`、`.git/logs/refs/heads/fix/exclude-worktrees-from-discovery.lock`、`.git/logs/refs/remotes/origin/HEAD.lock` |

`.git/cursor/crepe/build.lock` 是 Cursor IDE 自己的构建锁（11-01 创建），不是 git 事务锁，保留未动。

## 三、残留 worktree 与遗留分支清理（2026-12-31）

### 只读确认

`git worktree list` 显示 `.../62.project_arch-wt  e28e819 [fix/exclude-worktrees-from-discovery] prunable`。逐项核实，全部只读：

| 检查 | 结果 |
|---|---|
| worktree 工作目录 | 已不存在（`No such file or directory`） |
| 残留元数据 | `.git/worktrees/62.project_arch-wt/`，含 `HEAD`、`index`（84269 字节）、`ORIG_HEAD`、`logs/`、`refs/` |
| 索引与分支 tip | 607 个条目，`git diff --cached e28e819` 无差异 |
| 该 worktree 的 reflog | 仅 2 条：创建分支与 `reset: moving to HEAD`，无提交 |
| `ORIG_HEAD` | 等于分支 tip `e28e8196d737b7920d7dfa2c481dc6dd91bbdce0` |
| 分支 tip 是否已进 main | 是（`git merge-base --is-ancestor` 判定为真）；main 领先该分支 27 个提交 |
| 索引最后写入时间 | 11-15 08:09:42，与 worktree 创建时间一致，此后 46 天未被写过 |
| 分支是否有上游 | 无，从未推送 |

边界：目录已被删除，**工作区未暂存的改动无法验证**。能证明的是索引（已暂存内容）干净、分支 tip 已合并；「删除前工作区一定干净」只能由索引时间戳与 reflog 记录作旁证，不能当作已确认。

### 执行

```text
git worktree prune -v
Removing worktrees/62.project_arch-wt: gitdir file points to non-existent location

git branch -d fix/exclude-worktrees-from-discovery
Deleted branch fix/exclude-worktrees-from-discovery (was e28e819).
```

### 清理后

- `git worktree list` 只剩主仓库 `75f49c8 [main]`
- `git branch` 只剩 `main`（上游 `origin/main`）
- `.git/worktrees/` 已不存在
- 工作树干净，与远程 `0 / 0`

分支用 `-d` 删除，由 git 校验已完全合并后才放行；tip `e28e819` 仍在 main 历史中可达。

## 四、提交与推送（2026-12-27 至 2026-12-28）

- 权限修复与配套改动提交为 `75f49c8`（`fix: 分发副本保留文件权限，修复安装后脚本不可执行`）。
- 推送前 `git fetch` 发现远端已有 `b893108`（`release: v0.2.5`），两边都改了 `CHANGELOG.md` 与 `framework-manifest.json`，于是变基到远端之上：`CHANGELOG.md` 保留 `Unreleased` 下的新条目并把 `0.2.5 — 2026-12-21` 段落保留；`framework-manifest.json` 的冲突项按冲突上下文重建（删除冲突标记后由 `tools/update-manifest` 重新生成指纹），再跑三道门禁确认仍全绿。
- 推送成功：`b893108..75f49c8  main -> main`。

## 五、未验证与边界

- 跨平台：权限结论只在本机 macOS 实测，Linux 与 Windows 未验证。
- 压缩包解压、第三方安装器、容器镜像层、网络文件系统上的权限保留不在本轮范围；zip 解压后仍需人工执行安装指南里的 `chmod`。
- 目标工程侧只验证了权限恢复与欠账归零，未验证这些脚本在目标工程里被实际业务调用。
- 残留 worktree 的工作区未暂存内容无法验证（目录已删除），只能证明索引干净且分支已合并。
- `.git/cursor/crepe/build.lock` 未处理，属于 IDE 文件。
