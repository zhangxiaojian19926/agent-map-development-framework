---
name: project-shell-bootstrap
description: 在用户要求「初始化工程壳」「用最新框架接入项目」、需要在接入前拉取远程最新分发内容，或客户完成接入后询问下一步该走哪条工作流时使用。每次先拉取远程最新提交，再按 BOOTSTRAP.md 初始化工程壳，最后只推荐一条工作流供用户确认，绝不自行启动该工作流。
---

# 用最新分发初始化工程壳

按「同步最新 → 初始化工程壳 → 只推荐工作流」的顺序执行。每一步都以脚本返回的真实状态为准，不跳步，不假设成功。

## 第 0 步：每次先拉取远程最新内容

执行任何初始化操作之前，先在框架分发根运行：

```bash
python3 skill/project-shell-bootstrap/scripts/sync-latest.py
```

脚本只执行 `git fetch` 与 `git merge --ff-only`，输出一段 JSON（`status`、`before`、`after`、`message`）。按 `status` 处理：

| status | 含义 | 动作 |
|---|---|---|
| `UPDATED` | 已快进到远程最新提交 | 记录 `before`/`after`，继续第 1 步 |
| `CURRENT` | 本地已是最新 | 继续第 1 步 |
| `AHEAD` | 本地领先远程，没有可拉取的新内容 | 记录状态，继续第 1 步 |
| `BEHIND` | 仅 `--check` 模式：远程有更新但未合并 | 去掉 `--check` 重跑，再继续 |
| `DIRTY` | 工作树有未提交的受管改动 | 停止，把 `changed_files` 告诉用户并请其处理；不得用 reset、checkout 或 stash 覆盖用户改动 |
| `NO_GIT` / `NO_UPSTREAM` / `NO_REMOTE` / `NO_BRANCH` / `NO_HEAD` | 无法确定远程或分支 | 停止并说明缺口；请用户设置上游或传入 `--remote` / `--branch` |
| `DIVERGED` | 本地与远程分叉，不能快进 | 停止并报告，不强制合并、不改写历史 |
| `FETCH_FAILED` / `MERGE_FAILED` | 网络或 Git 外部失败 | 停止并报告 `git_error`；本地内容保持原样 |

禁止跳过本步在旧内容上初始化；禁止使用 `git pull --rebase`、`git reset --hard` 或强制推送。只检查不合并时用 `--check`。框架分发不在当前目录时，用 `--framework <分发根>` 指定。

## 第 1 步：初始化工程壳

沿用 [BOOTSTRAP.md](../../BOOTSTRAP.md) 与 [project-bootstrap](../project-bootstrap/SKILL.md) 的既有协议，不另造流程；输入格式见 [输入与结果协议](../../docs/project-intake.md)。把 `$FRAMEWORK` 设为第 0 步确认的分发根：

1. 只读预览，向用户说明路线、模块命名、写入范围与副作用：

```bash
python3 "$FRAMEWORK/tools/framework" intake --target "$TARGET" --staging "$LAUNCH" --request "$INPUT" --dry-run
```

2. 用户已授权同一范围时执行接入；有远程模块才另加 `--allow clone`，新工程不需要 clone：

```bash
python3 "$FRAMEWORK/tools/framework" intake --target "$TARGET" --staging "$LAUNCH" --request "$INPUT" --yes --allow write
```

3. 有源码时按 `BOOTSTRAP.md` 第 4 节用 `map` 分批建图并提交证据；无源码时 `map` 返回 `NOT_APPLICABLE`，不伪造地图。
4. 按第 5 节生成并提交 dossier：

```bash
python3 "$FRAMEWORK/tools/framework" accept-docs --target "$TARGET" --result "$LAUNCH/project-dossier.json" --allow write --allow agent
```

5. 用目标工程已安装的入口收尾，需要面向用户的中文摘要时加 `--summary`：

```bash
python3 "$TARGET/.agent-framework/tools/framework" doctor --target "$TARGET" --summary
```

只报告真实结果：仅 `initialization=COMPLETE` 才称完整初始化；`PREPARED`、退出码 0 或单张静态地图都不够。保留用户手写正文，不覆盖人工内容；遇到 `RULE_CONFLICT`、`AUTH_REQUIRED` 或权限缺口时停止并说明。初始化不写设计草案，也不执行下载的业务代码。

## 第 2 步：只推荐一条工作流，不启动它

初始化结果确认后（或用户只是询问下一步），先读 [工作流引导](../../docs/guide/workflow-guide.md) 的决策树，把用户意图归类为 `route-workflow.py --list-intents` 中的一个 `--intent`，再运行只读路由脚本：

```bash
python3 skill/project-shell-bootstrap/scripts/route-workflow.py --intent <intent> --target "$TARGET"
```

脚本只读，返回 JSON：`flow`、`workflow`、`name`、`path`、`reason`、`prompt`、`next_flows`、`executes=false`、`next_step=RECOMMEND_ONLY`。向用户输出且只输出：

1. 推荐的工作流编号与名称（如有后续链路，一并列出 `next_flows`）；
2. 推荐理由，用一句话对上用户当前状态；
3. 可直接复制的第一句话，逐字使用 JSON 的 `prompt`，不改写、不替用户填内容。

### 推荐不等于启动

输出推荐后立即停止。不得执行推荐工作流中的任何动作：不读取其 `skill/flows/flow-XX/SKILL.md` 作为下一项、不创建 change、不写台账、不改源码、不调用 `framework` 的 `flow`/`init`/`map`/`new`/`reverse`/`package`/`candidate`/`channel` 等业务命令、不替用户批准或作答。只有用户在下一轮明确确认要走该工作流时，才另起一轮按对应 `flow-XX` 执行。

初始化状态不是 `COMPLETE` 时，明确告诉用户第一步仍是补齐工作流 1 的缺口，而不是直接进入推荐的下一条。

## 边界

- 本技能负责「拉最新、按既有协议接入、路由推荐」三件事，不替代 `flow-01..flow-15` 任何一条的正文。
- 技能自身不修改框架分发文件；脚本只读或仅做 git 快进。
- 宿主没有写入、Git 或 Python 能力时如实报告能力缺口，不把部分结果说成初始化完成。
