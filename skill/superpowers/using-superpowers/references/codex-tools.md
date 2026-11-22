## 派子代理需要多代理支持

在 Codex 配置（`~/.codex/config.toml`）里加上：

```toml
[features]
multi_agent = true
```

这打开 `dispatching-parallel-agents` 和 `subagent-driven-development` 这类技能用的多代理工具。你拿到哪些工具，取决于模型预设选中的多代理版本（当前预设跑 V2，更早的跑 V1）。实际工具列表和任何表（包括本表）不一致时，以实际工具列表为准。

被委派者仍用 tdd。实现者不提交。不要派 `task-reviewer-prompt.md`。不并行改同一段源码。

- **生成：** 用 `spawn_agent {fork_turns: "none"}` 给子代理干净的上下文。默认 `"all"` 会把整份对话抄进子代理。Codex 0.145 及以上，`~/.codex/agents/` 下的角色文件通过 `agent_type` 挂到隔离的分叉上。完整历史的分叉接受 `model` 和 `reasoning_effort` 覆盖（那里只拒绝 `agent_type`）。隔离分叉是子代理开发的默认，为的是上下文卫生，不是因为覆盖必须用它。
- **修复轮：** 用 `followup_task` 继续同一个实现者。它送达你的消息，触发一轮，并在运行器把子代理清掉时透明地重新加载。不要因为「生成出来的代理不能再发消息」就另派一个新的实现者。在 V2 上它始终可以。改生产代码仍回到 tdd。
- **生命周期：** V2 没有 `close_agent`。子代理做完后，需要空位时会被自动清掉。不关闭它们没有成本。只有 V1 会话有 `close_agent`。在 V1 上，评审返回后关闭评审者，任务的评审通过后关闭对应的实现者。
- **模型名：** 不要把技能、表格或旧会话里的模型名抄进 `spawn_agent`，除非先对照当前的生成允许列表。V2 只接受具备 V2 能力的预设，其余会硬错误。

## 等待子代理

`wait_agent` 是事件订阅，不是轮询。一次长等待在子代理产生邮箱活动的那一刻醒来，延迟和短等待一样。短超时的轮询什么也买不到，每次轮询还要付一次工具调用和一次上下文重计费。在测过的会话里，大约三分之二的等待调用是超时的短轮询。

- 你还有本地工作时，完全不要等。做完的子代理的最终回答会被推进你的邮箱，随你的下一轮到达。
- 你确实空闲、子代理还没回来时，按有界的一段来等：`wait_agent` 的 `timeout_ms` 用 300000 到 600000（五到十分钟）。每一段之后（醒来或超时）写一行状态，跑 `list_agents`，追任何一个做完却没报告的子代理。不要堆短于五分钟的轮询。事件订阅唤醒一段有界等待，和短等待一样快。
- 完成邮件不能唤醒空闲的控制器（它送达时不触发一轮）。盖住这段空闲窗口是 `wait_agent` 唯一的工作。一段等待超时且没有活动，是去核对的信号，不是把下一段改短的信号。

## 生成时的模型路由

你发出的每一次 `spawn_agent`（包括你自己是被生成出来、正在扇出的子代理）都显式设置 `model` 和 `reasoning_effort`，按你正在执行的技能里的模型选择规则。只设 `model` 是陷阱：子代理的力度会悄悄重置成那个模型的默认，不是你的。

请人在 `~/.codex/config.toml` 里加一层机器级兜底，让漏过去的生成仍然走到选定的档，而不是悄悄继承会话里最贵的模型：

```toml
[agents]
default_subagent_model = "<a mid-tier model from your spawn allowlist>"
default_subagent_reasoning_effort = "medium"
```

## 环境检测

创建工作树或收尾分支的技能，继续之前先用只读 git 命令检测环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

- `GIT_DIR != GIT_COMMON`：已经在链接的工作树里（跳过创建）
- `BRANCH` 为空：分离的 HEAD（不能从沙箱里建分支、推送或开 PR）

各技能怎样用这些信号，见 `using-git-worktrees` 的第 0 步和 `finishing-a-development-branch` 的第 1 步。

## Codex 应用里的收尾

沙箱挡住建分支和推送（外部管理的工作树里是分离的 HEAD）时，不要在这里提交、推送或合并。提交、推送、合并仍等用户当次选择。告诉用户用应用自己的控件：

- **Create branch**：应用界面里给分支起名，再提交、推送、开 PR
- **Hand off to local**：把工作交到用户本地的检出

代理仍可以跑测试、暂存文件，并写出建议的分支名、提交说明和 PR 描述，给用户复制。
