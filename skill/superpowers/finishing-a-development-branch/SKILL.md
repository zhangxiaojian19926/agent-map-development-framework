---
name: finishing-a-development-branch
description: 实现已经完成、需要决定如何集成时使用。提交、推送、合并、删除和清理仍等待用户当次选择。
---

# 结束开发分支

## 概述

**核心原则：** 核对测试，识别环境，展示选项，等用户选定，再执行选定的那一项，然后按规则清理。

**开始时宣布：**「我在用 finishing-a-development-branch 来结束这份工作。」

提交、推送、合并、删除和清理仍等待用户当次选择。没有选定之前，不合并、不推送、不删除。

## 第 1 步：核对测试

跑项目的全量测试套件（`npm test`、`cargo test`、`pytest` 或 `go test ./...`）。

**测试失败**就报告失败并停止。菜单等套件变绿之后再出现。不在这里改生产代码：

```
测试失败（<N> 个失败）。完成之前必须先修：

[展示失败]
```

**测试通过：** 进入第 2 步。

## 第 2 步：识别环境

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
# Capture now, while still inside the workspace — Step 5 changes directory
# before cleanup (Step 6) needs this value
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

这决定展示哪份菜单，以及清理怎么做：

| 状态 | 菜单 | 清理 |
|-------|------|---------|
| `GIT_DIR == GIT_COMMON`（普通仓库） | 标准三项 | 没有工作区可清 |
| `GIT_DIR != GIT_COMMON`，有名字的分支 | 标准三项 | 按来源（见第 6 步） |
| `GIT_DIR != GIT_COMMON`，detached HEAD | 缩成两项（没有合并） | 外部管理，留在原地 |

## 第 3 步：确定基线分支

基线分支是这份工作从哪分出来的，通常写在计划、对话或分支的上游里。还不知道就问：「这条分支是从 <你最好的猜测> 分出来的，对吗？」合并之前先确认。合进错误的基线，撤销很贵。

## 第 4 步：展示选项

**普通仓库和有名字的工作区分支，精确展示这三项：**

```
实现已完成。你想怎么做？

1. 在本地合并回 <base-branch>
2. 推送并创建拉取请求
3. 保持分支原样（我以后再处理）

选哪一项？
```

**detached HEAD，精确展示这两项：**

```
实现已完成。你在 detached HEAD 上（外部管理的工作区）。

1. 作为新分支推送并创建拉取请求
2. 保持原样（我以后再处理）

选哪一项？
```

菜单按上面写的展示：简短，每个选项都来自这份清单。丢掉工作只在合作人明确要求时才发生（见下面「如果合作人要求丢掉工作」）。等他们的回答。集成决定是他们的。提交、推送、合并、删除和清理仍等待用户当次选择。

## 第 5 步：执行选定项

用户选定之后，只执行那一项。

### 选项 1：本地合并

```bash
# Get main repo root for CWD safety
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

# Merge first — verify success before removing anything
git checkout <base-branch>
git pull
git merge <feature-branch>

# Verify tests on merged result
<test command>
```

合并结果上测试失败：停，工作区和分支留在原地，并调查。什么都还没推送，所以这次合并是本地的，可以恢复。

合并结果变绿之后：清理工作区（第 6 步），再删除分支：

```bash
git branch -d <feature-branch>
```

### 选项 2：推送并创建拉取请求

```bash
git push -u origin <feature-branch>
# From a detached HEAD, name the new branch on the remote:
# git push origin HEAD:refs/heads/<new-branch>
```

然后用仓库所用平台的工具，对 `<base-branch>` 创建拉取或合并请求。有命令行就用命令行，否则用推送时平台印出的创建地址。仓库有拉取请求模板和约定就遵守，并把地址报告给合作人。

保留工作区。合作人在那里迭代拉取请求的反馈。

### 选项 3：保持原样

报告：「保持分支 <name>。工作区保留在 <path>。」

### 如果合作人要求丢掉工作

这条路只作为对「扔掉这份工作」的明确请求的回应。先确认：

```
这将永久删除：
- 分支 <name>
- 全部提交：<commit-list>
- 位于 <path> 的工作区

输入 discard 以确认。
```

等那个确切的确认。它到了之后：

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
```

然后清理工作区（第 6 步），并强制删除分支：

```bash
git branch -D <feature-branch>
```

## 第 6 步：清理工作区

**只对选项 1 和已确认的丢弃运行。** 选项 2 和 3 始终保留工作区。两个调用方都已经把目录换到主仓库根。移除工作区必须在工作区外面跑，并使用第 2 步、换目录之前抓到的 `GIT_DIR`、`GIT_COMMON` 和 `WORKTREE_PATH`。

**若 `GIT_DIR == GIT_COMMON`：** 普通仓库，没有工作区可清。结束。

**若 `WORKTREE_PATH` 在 `.worktrees/` 或 `worktrees/` 下：** 这个工作区是 Superpowers 创建的，清理归我们：

```bash
git worktree remove "$WORKTREE_PATH"
git worktree prune  # Self-healing: clean up any stale registrations
```

**若移除被拒绝**（`contains modified or untracked files`）：工作区里有别处不存在的文件，未提交的计划、笔记或草稿。不要自己加上 `--force`。把利害展示给合作人并询问：

```bash
git -C "$WORKTREE_PATH" status --porcelain -uall
```

```
工作区移除被拒绝。这些文件从未提交：

<file list>

1. 清理前先提交到 <branch>
2. 移进 <main repo root>
3. 删除它们（无法恢复）

选哪一项？
```

执行选定项，再移除工作区。

**否则：** 宿主环境拥有这个工作区，留在原地。平台提供离开工作区的工具时，用那个。

## 速查

| 选项 | 合并 | 推送 | 保留工作区 | 清理分支 |
|--------|-------|------|---------------|----------------|
| 1. 本地合并 | 是 | - | - | 是 |
| 2. 创建拉取请求 | - | 是 | 是 | - |
| 3. 保持原样 | - | - | 是 | - |
| 丢弃（仅明确要求） | - | - | - | 是（强制） |

## 常见借口

| 借口 | 事实 |
|--------|---------|
| 「这次会话前面测试过了」 | 在你即将集成的这棵树上跑套件。一次变绿只证明它跑过的那棵树。 |
| 「他们显然想合并」 | 集成是合作人的决定。展示菜单并等待。 |
| 「他们好像做完这个功能了，我提议丢掉」 | 菜单按写的就是完整的。丢掉只在合作人明说时发生。 |
| 「『行，弄掉它』算确认」 | 只有打出来的词 `discard` 才授权删除。 |
| 「拉取请求已经开了，工作区现在是杂物」 | 拉取请求的反馈在那个工作区里修。工作落地之前它留着。 |
| 「另一个工作区看起来过时了，我也清掉」 | 只清理 `.worktrees/` 或 `worktrees/` 下的工作区。其余属于宿主。 |
| 「移除被拒绝，`--force` 只是把清理做完」 | 拒绝意味着文件只存在于那个工作区。`--force` 会永久毁掉它们。展示给合作人并询问。 |
| 「合并结果失败大概是闪烁」 | 合并结果失败就全部停下。调查期间分支和工作区留在原地。 |
| 「基线分支显然是 main」 | 确认分叉点，或询问。合进错误的基线，撤销很贵。 |
| 「推送被拒绝，强推就能修好」 | 推送被拒绝意味着远端动过。去调查。只有合作人明确要求才强推。 |
