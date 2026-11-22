---
name: using-git-worktrees
description: 开始需要与当前工作区隔离的功能工作，或执行实现计划之前使用。用宿主原生工具或 git worktree 确保存在隔离工作区。
---

# 使用 Git 工作区

## 概述

确保工作发生在隔离的工作区里。优先用平台的原生工作区工具。只有没有原生工具时，才退回手工的 git worktree。

**核心原则：** 先探测已经存在的隔离。再用原生工具。再退回 git。绝不和运行器对着干。

**开始时宣布：**「我在用 using-git-worktrees 建立隔离工作区。」

隔离就绪之后，下一项由活动 flow 宣布。准备改业务源码之前，先读活动 change 的 proposal.md、delta spec、design.md 与 tasks.md。本技能不开始实现。不执行 `git worktree remove`。

## 第 0 步：探测已有隔离

**创建任何东西之前，先看你是否已经在隔离工作区里。**

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

**子模块防护：** `GIT_DIR != GIT_COMMON` 在 git 子模块里也成立。下结论「已经在工作区里」之前，确认你不在子模块里：

```bash
# If this returns a path, you're in a submodule, not a worktree — treat as normal repo
git rev-parse --show-superproject-working-tree 2>/dev/null
```

**若 `GIT_DIR != GIT_COMMON`（且不是子模块）：** 你已经在链接的工作区里。跳到第 2 步（项目搭建）。不要再创建一个工作区。

按分支状态报告：

- 在分支上：「已经在隔离工作区 `<path>`，分支 `<name>`。」
- detached HEAD：「已经在隔离工作区 `<path>`（detached HEAD，外部管理）。收尾时若要建分支，仍等用户当次选择。」

**若 `GIT_DIR == GIT_COMMON`（或在子模块里）：** 你在普通仓库检出里。

用户是否已经在指令里表明工作区偏好？没有的话，创建工作区之前先征得同意：

> 「要我建一个隔离工作区吗？它保护你当前的分支不被这次改动碰到。」

已声明的偏好照做，不再问。用户拒绝，就在原地工作，跳到第 2 步。

## 第 1 步：创建隔离工作区

**你有两种机制。按这个顺序试。**

### 1a. 原生工作区工具（优先）

用户已经要求隔离工作区（第 0 步的同意）。你是否已经有办法创建工作区？它可能是名叫 `EnterWorktree`、`WorktreeCreate` 的工具，一条 `/worktree` 命令，或一个 `--worktree` 标志。有的话就用它，然后跳到第 2 步。

原生工具自动处理目录位置、建分支和清理。你已经有原生工具时还用 `git worktree add`，会造出运行器看不见、也管不了的幽灵状态。

只有没有原生工作区工具时，才进入第 1b 步。

### 1b. Git worktree 退路

**只有第 1a 步不适用时才用这个**：你没有原生工作区工具。用 git 手工创建工作区。

#### 选择目录

按这个优先级。用户明确的偏好永远压过看到的文件系统状态。

1. **先看指令里有没有声明的工作区目录偏好。** 用户已经指定了，就用它，不再问。

2. **看项目里是否已有本地工作区目录：**

   ```bash
   ls -d .worktrees 2>/dev/null     # Preferred (hidden)
   ls -d worktrees 2>/dev/null      # Alternative
   ```

   找到了就用它。两个都在，`.worktrees` 赢。

3. **没有别的指引时**，默认用项目根下的 `.worktrees/`。

#### 安全核对（只对项目本地目录）

**创建工作区之前必须核对目录已被忽略：**

```bash
git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null
```

**若没有被忽略：** 写进 `.gitignore`。提交仍等用户当次选择。然后继续。

**为什么关键：** 防止把工作区内容意外提交进仓库。

#### 创建工作区

```bash
# Determine path based on chosen location
path="$LOCATION/$BRANCH_NAME"

git worktree add "$path" -b "$BRANCH_NAME"
cd "$path"
```

**沙箱退路：** `git worktree add` 因权限错误失败（沙箱拒绝）时，告诉用户沙箱挡住了工作区创建，你改为在当前目录工作。然后在原地做搭建和基线测试。

## 第 2 步：项目搭建

自动探测并跑合适的搭建：

```bash
# Node.js
if [ -f package.json ]; then npm install; fi

# Rust
if [ -f Cargo.toml ]; then cargo build; fi

# Python
if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
if [ -f pyproject.toml ]; then poetry install; fi

# Go
if [ -f go.mod ]; then go mod download; fi
```

## 第 3 步：核对干净的基线

跑测试，确认工作区从干净状态开始：

```bash
# Use project-appropriate command
npm test / cargo test / pytest / go test ./...
```

**测试失败：** 报告失败，问是继续还是调查。本技能不改生产代码。

**测试通过：** 报告就绪。

### 报告

```
工作区已就绪：<full-path>
基线测试：<N> 条，0 失败
隔离已完成。下一项由活动 flow 宣布。本技能不开始实现。
```

## 速查

| 情况 | 动作 |
|-----------|--------|
| 已经在链接的工作区里 | 跳过创建（第 0 步） |
| 在子模块里 | 当成普通仓库（第 0 步的防护） |
| 有原生工作区工具 | 用它（第 1a 步） |
| 没有原生工具 | Git worktree 退路（第 1b 步） |
| 有 `.worktrees/` | 用它（核对已被忽略） |
| 有 `worktrees/` | 用它（核对已被忽略） |
| 两个都有 | 用 `.worktrees/` |
| 两个都没有 | 先看指令文件，再默认 `.worktrees/` |
| 目录没被忽略 | 写入 .gitignore。提交仍等用户当次选择 |
| 创建时权限错误 | 沙箱退路，在原地工作 |
| 基线测试失败 | 报告失败并询问。不改生产代码 |
| 没有 package.json 或 Cargo.toml | 跳过依赖安装 |

## 常见借口

| 借口 | 事实 |
|--------|---------|
| 「我显然不在工作区里，不用查」 | 跑第 0 步。运行器造的隔离和子模块都会骗过眼看。探测命令才算数。 |
| 「`git worktree add` 比找原生工具快」 | 原生工具（例如 `EnterWorktree`）拥有位置、分支和清理。绕过它是头等错误。它造出运行器看不见、也管不了的幽灵状态。 |
| 「工作区目录肯定已经被忽略了」 | 跑 `git check-ignore`。没被忽略的工作区目录会把整棵树提交进仓库。 |
| 「目录叫什么都行」 | 明确指令压过已有的项目本地目录，项目本地目录压过 `.worktrees/` 默认。 |
| 「工作区是新的，基线测试可以等等」 | 脏的基线让后面每次失败都说不清。现在就跑测试。失败之后还要继续，是合作人的决定。 |
