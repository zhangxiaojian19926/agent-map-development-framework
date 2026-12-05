# Antigravity 命令行（`agy`）工具对照

技能用动作说话（「派一个子代理」「建一条待办」「读一个文件」）。在 Antigravity 命令行（`agy`）上，这些落到下面的工具。

不要派 `task-reviewer-prompt.md`。评审用 code-review。被委派者仍用 tdd。实现者不提交。

| 技能要求的动作 | Antigravity 命令行对应 |
|----------------------|----------------------|
| 派一个子代理（`Subagent (general-purpose):` 模板） | `invoke_subagent`，用内建的 `TypeName`：全能力工作用 `self`，只读用 `research` |
| 任务跟踪（「建一条待办」「标完成」） | 一份**任务产物**：`write_to_file`，`IsArtifact: true`，`ArtifactType: "task"`（见[任务跟踪](#任务跟踪)）。**不是** `manage_task`，那个管的是后台进程。tasks.md 的勾选仍等该切片 TASK_VERIFIED |

## 任务跟踪

Antigravity **没有待办工具**（`manage_task` 管后台进程：`list`、`kill`、`status`、`send_input`，它不是清单）。技能说要建待办清单或跟踪任务时，维护一份**任务产物**：用 `write_to_file` 存一份 Markdown 清单（`IsArtifact: true`，`ArtifactMetadata.ArtifactType: "task"`），做的过程中用 `replace_file_content` 或 `multi_replace_file_content` 改它。

多步任务一开始，就建任务产物，列出计划的每一步。每做完一步，编辑产物，把它标成完成（`- [x]`）。计划变了就更新清单。保持它是当前的：它是还剩什么的依据；对话变长之后，开始下一步之前先重读它。
