# Hermes Agent 工具对照

技能用动作说话（「派一个子代理」「建一条待办」「读一个文件」）。在 Hermes Agent 上，这些落到下面的工具。

不要派 `task-reviewer-prompt.md`。评审用 code-review。被委派者仍用 tdd。实现者不提交。

## 工具

| 技能要求的动作 | Hermes 工具 |
|---|---|
| 读一个文件 | `read_file` |
| 新建文件 | `write_file` |
| 编辑文件（针对性补丁） | `patch` |
| 跑一条 shell 命令 | `terminal` |
| 搜索文件内容 | `search_files` |
| 按名字找文件 | `terminal` 配 `find` |
| 取一个 URL / 读一个网页 | `web_extract(urls=[...])` |
| 搜索网页 | `web_search(query=...)` |
| 派一个子代理 | `delegate_task(goal=..., context=..., toolsets=[...], role="leaf")` |
| 任务跟踪 | `todo` 工具 |
| 调用一个技能 | `skill_view("skill-name")` |

## 指令文件

技能提到「你的指令文件」时，在 Hermes Agent 上这是项目目录里的 **`AGENTS.md`**，或全局的 **`SOUL.md`**，路径是 `~/.hermes/SOUL.md`。

## 调用技能

Hermes Agent 有一个 `skills` 工具集，里面有 `skill_view` 和 `skills_list`。
要调用一个 superpowers 技能，用：

```
skill_view("brainstorming")
skill_view("tdd")
```

`skill_view` 找不到 superpowers 技能时（插件还没完全登记，它可能不在目录里），改为直接读 SKILL.md：

```
read_file(path="~/.hermes/plugins/superpowers/skills/<skill-name>/SKILL.md")
```

这个退路和其他没有原生技能加载的运行器是同一种办法。

## 派子代理

用 `delegate_task` 拉起隔离的子代理，做并行或串行的工作流：

```
delegate_task(goal="...", context="...", toolsets=[...], role="leaf")
```

`delegate_task` 不可用时，就在当轮把工作做完，不要编造工具调用。被委派者仍用 tdd。不并行改同一段源码。实现者不提交。

## 任务跟踪

会话内的任务跟踪用 `todo` 工具。多代理任务板在有 `hermes kanban` 命令行时用它。把较旧的 `TodoWrite` 引用当成上面的任务跟踪动作。tasks.md 的勾选仍等该切片 TASK_VERIFIED。
