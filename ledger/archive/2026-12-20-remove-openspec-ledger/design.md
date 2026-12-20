## Context

见 proposal.md 的 Why。这里只定目录、四次操作，以及回执门扫哪里。

账本在 `ledger/`：`ledger/changes/`（活动 change）、`ledger/specs/`（主规格）、`ledger/archive/`（归档）。`openspec/` 与 `skill/openspec/` 已从工作区删除，尚未提交。

## Goals / Non-Goals

**Goals:**

- 三类目录用 `ledger/` 这个短名。
- 四次操作各做一件事。
- 回执门改扫 `ledger/` 下的对应目录。

**Non-Goals:**

- 不写实现步骤。
- 不带 CLI、status/instructions 产物图、store 或 generatedBy 技能。
- 不在 `docs/` 放第二套规格。
- 不新增 `skill/ledger`。一份写全四次操作的技能会自己宣布下一步。

## Decisions

**目录名用 `ledger/`。** 仓库根下已有这个目录。备选是沿用 `openspec/`。不采用，该目录已从工作区删除。

**三类目录：**

- 活动 change：`ledger/changes/<name>/`。里面放 `proposal.md`、`design.md`（仅当有新架构、新依赖或会改变规格的技术选择）、`specs/<capability>/spec.md`、`tasks.md`。回执留下之后，同一目录里还有 `knowledge-receipt.json`。
- 主规格：`ledger/specs/<capability>/spec.md`。
- 归档：`ledger/archive/`。移动后的 change 目录放在这里。

**四次操作：**

1. 新建：写入 `proposal.md` 与 delta spec；条件成立时同时写入 `design.md`。
2. 修订：只改这三份里已经存在的文件。
3. 同步：把已认可的 delta 写入 `ledger/specs/<capability>/spec.md`。不移动目录。
4. 移动：回执留下之后，把 `ledger/changes/<name>/` 移到 `ledger/archive/`。

活动 flow 每次只点名其中一步。装载不是这四次操作，也不是技能：它只读活动 change 里的 `proposal.md`、delta spec、`design.md`、`tasks.md`。

**回执门扫哪里：**

- 活动 change 是否仍欠账：扫 `ledger/changes/<name>/`，不把 `ledger/archive/` 里的目录当成活动 change。
- 回执文件：活动 change 目录里的 `knowledge-receipt.json`。任务尚未全部勾选时不要求它。
- 主规格是否已经写入：看 `ledger/specs/<capability>/spec.md`。
- 目录是否已经移走：看 `ledger/archive/`。
- 回执引用计数：递归扫 `ledger/changes/` 下的 `knowledge-receipt.json`，因此已经移到 `ledger/archive/` 的回执仍被数到。

完成是四件事同时成立：任务全部勾选、主规格已在 `ledger/specs/`、回执合格、目录已在 `ledger/archive/`。

## Risks / Trade-offs

- [主规格句子还在 `openspec/specs/` 时就删除该目录] → 句子已经在 `ledger/specs/`，`openspec/` 已从工作区删除。
- [回执门仍扫 `openspec/changes`] → 扫描根是上面列出的 `ledger/` 路径，活动扫描与归档扫描分开。

## Migration Plan

目录状态只这一条顺序：

1. 将留下的主规格句子已经在 `ledger/specs/`。
2. `openspec/` 与 `skill/openspec/` 已从工作区删除，尚未提交。
3. 工作区只剩 `ledger/changes/`、`ledger/specs/`、`ledger/archive/`。

回执门从这一刻起只扫 `ledger/` 下上一节写明的位置。
