# Gemini CLI 工具对照

技能用动作说话（「派一个子代理」「建一条待办」「读一个文件」）。在 Gemini CLI 上，这些落到下面的工具。

| 技能要求的动作 | Gemini CLI 对应 |
|----------------------|----------------------|
| 读一个文件 | `read_file` |
| 一次读多个文件 | `read_many_files` |
| 新建文件 | `write_file` |
| 编辑文件 | `replace` |
| 跑一条 shell 命令 | `run_shell_command` |
| 搜索文件内容 | `grep_search` |
| 按名字找文件 | `glob` |
| 列出文件和子目录 | `list_directory` |
| 取一个 URL | `web_fetch` |
| 搜索网页 | `google_web_search` |
| 调用一个技能 | `activate_skill` |
| 派一个子代理（`Subagent (general-purpose):` 模板） | `invoke_agent`，`agent_name: "generalist"`（也可用聊天语法 `@generalist`。见[子代理支持](#子代理支持)） |
| 多次并行派发 | 在同一次回复里多次调用 `invoke_agent` |
| 任务跟踪（「建一条待办」「标完成」） | `write_todos`（状态：pending、in_progress、completed、cancelled、blocked）。tasks.md 的勾选仍等该切片 TASK_VERIFIED |

不要派 `task-reviewer-prompt.md`。评审用 code-review。被委派者仍用 tdd。实现者不提交。

## 指令文件

技能提到「你的指令文件」时，在 Gemini CLI 上这是 **`GEMINI.md`**。Gemini CLI 按层次加载 `GEMINI.md`：全局在 `~/.gemini/GEMINI.md`，项目级文件在工作区目录及其祖先，工具访问那些目录里的文件时再加载子目录的 `GEMINI.md`。

## 个人技能目录

用户级技能在 **`~/.gemini/skills/`**。**`~/.agents/skills/`** 是跨运行时的别名（与 Codex 和 Copilot CLI 共享）。同一范围两个目录都存在时，`.agents/skills/` 优先。每个技能是一个子目录，里面有带 `name` 和 `description` 前置的 `SKILL.md`。

## 子代理支持

Gemini CLI 通过 `invoke_agent` 工具派子代理。它接受 `agent_name` 和 `prompt`。同一次派发也有聊天语法捷径：输入 `@generalist <prompt>` 等于调用 `invoke_agent` 且 `agent_name: "generalist"`。内建代理名包括 `generalist`、`cli_help`、`codebase_investigator`，以及（启用浏览器工具时）`browser_agent`。

技能用 `Subagent (general-purpose):` 派发，要么引用一份提示模板文件（例如 `superpowers:subagent-driven-development` 的 `./implementer-prompt.md`），要么给一段内联提示。在 Gemini CLI 上：

| 技能的派发形式 | Gemini CLI 对应 |
|---------------------|----------------------|
| 引用 `*-prompt.md` 模板（实现者、代码评审者等） | 填好模板，然后 `invoke_agent`，`agent_name: "generalist"`，提示用填好的正文。不要派 `task-reviewer-prompt.md` |
| 引用 `superpowers:requesting-code-review` 的 `./code-reviewer.md` | `invoke_agent`，`agent_name: "generalist"`，提示用填好的评审模板 |
| 内联提示（没有引用模板） | `invoke_agent`，`agent_name: "generalist"`，提示用你的内联正文 |

### 填提示

技能提供带占位符的提示模板，例如 `{WHAT_WAS_IMPLEMENTED}` 或 `[FULL TEXT of task]`。把全部占位符填完，再把完整提示交给 `invoke_agent`。提示模板本身含有代理的角色、评审标准和预期输出格式。子代理会照它做。

### 并行派发

Gemini CLI 支持并行派子代理。在同一次回复里多次调用 `invoke_agent`（或在一条提示里多次 `@generalist`），让独立的子代理工作并行跑。有依赖的任务保持串行。不要只为了历史更简单，就把独立的子代理任务串行化。被委派者仍用 tdd。不并行改同一段源码。实现者不提交。

## Gemini CLI 额外的工具

这些工具是 Gemini CLI 特有的：

| 工具 | 用途 |
|------|---------|
| `save_memory`（遗留） | `experimental.memoryV2 = false` 时，把事实跨会话保存 |
| `get_internal_docs` | 查阅 Gemini CLI 自带的文档 |
| `ask_user` | 向用户提出结构化问题（文本、单选、多选） |
| `enter_plan_mode` / `exit_plan_mode` | 进入和离开只读的计划模式 |
| `update_topic` | 更新当前对话的话题或战略意图元数据 |
| `complete_task` | 表示一个 Gemini 子代理已完成，并把结果交回父代理 |
| `tracker_create_task`、`tracker_update_task`、`tracker_get_task`、`tracker_list_tasks`、`tracker_add_dependency`、`tracker_visualize` | 带依赖和可视化的任务跟踪 |
| `read_mcp_resource`、`list_mcp_resources` | 访问 MCP 资源 |
