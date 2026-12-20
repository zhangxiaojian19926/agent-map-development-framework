# agent-workflow-routers Specification

## Purpose

规定十五条工作流各自以一个可自动选中的路由技能进入，路由再按固定组合点名成员技能与改编层，并只在已证实的 Coding Agent 载体上投影发现目录或安装写入拦截。

## Requirements

### Requirement: WR-01 十五条路由使用稳定标识

系统 SHALL 为 `flow-01` 至 `flow-15` 各生成一个路由技能，标识与 `docs/guide/from-zero-to-one.md`「15 条一览」的行号一一对应。系统 MUST NOT 另建第十六条工作流入口，也 MUST NOT 把流程标识当作需求标识。

#### Scenario: WR-01-S01 十五条路由都存在

- **WHEN** 生成路由产物
- **THEN** 存在 `flow-01` 到 `flow-15` 共十五个路由技能，每个技能的名称与对应工作流行号一致

#### Scenario: WR-01-S02 缺少一条路由被报出

- **WHEN** 十五条中任意一条没有路由产物
- **THEN** 结构检查失败并指出缺失的流程标识

### Requirement: WR-02 组合清单是路由正文的事实源

系统 SHALL 用一份组合清单生成路由正文、工作流目录中的技能字段，以及对外指南里每条工作流的技能列。三处技能集合 MUST 与清单一致。系统 MUST NOT 在路由正文里手写一份与清单不同的组合。

#### Scenario: WR-02-S01 三处技能集合一致

- **WHEN** 比对组合清单、生成后的路由正文、工作流目录和对外指南的技能列
- **THEN** 同一流程标识下的技能名称与必读改编层一致

#### Scenario: WR-02-S02 指南多写一个技能被报出

- **WHEN** 对外指南为某条工作流写出组合清单中没有的技能
- **THEN** 结构检查失败并指出该流程标识和多出的技能名

### Requirement: WR-03 路由可以被模型自动选中

系统 SHALL 让每个路由技能省略 `disable-model-invocation`，并且不把 Codex 侧声明为 `allow_implicit_invocation: false`。描述 MUST 使用第三人称，同时写明用途和触发条件，长度不超过 1024 字符。路由正文 MUST 不超过 500 行，必读文件从正文直接链接，只跳一层。

#### Scenario: WR-03-S01 路由描述进入自动调用

- **WHEN** 检查任意一条路由技能的 frontmatter
- **THEN** 不存在 `disable-model-invocation: true`，描述同时包含该工作流的用途和进入条件

#### Scenario: WR-03-S02 只声明一侧调用形态被报出

- **WHEN** 某条路由只在 Claude 或 Codex 一侧声明为用户调用型
- **THEN** 形态一致性检查失败并指出该路由

### Requirement: WR-04 成员技能不占第二份自动入口

系统 SHALL 把成员技能保留在原技能目录。系统 MUST NOT 把 `superpowers`、`matt-pocock`、`llm-wiki`、`project-bootstrap` 或 `reverse-engineer` 的技能正文复制到任何宿主发现目录。系统 MUST NOT 把 `retro` 放进任何自动组合。

#### Scenario: WR-04-S01 发现目录只有路由

- **WHEN** 检查已投影的宿主发现目录
- **THEN** 其中只有 `flow-01` 至 `flow-15`，没有成员技能的第二份 `SKILL.md`

#### Scenario: WR-04-S02 复盘不在自动组合中

- **WHEN** 读取全部十五条路由的必读列表
- **THEN** 列表中不出现 `retro`

### Requirement: WR-05 工作流 2 只有一个自动入口

系统 SHALL 只用 `flow-02` 一条描述覆盖日常开发。只读审计、纯文档、既有规格修复和新行为 MUST 写在该路由正文的内部路径中。系统 MUST NOT 为这四条路径各生成一个可自动选中的技能。

#### Scenario: WR-05-S01 四条路径不抢描述

- **WHEN** 列举可自动选中的路由描述
- **THEN** 日常开发只出现 `flow-02` 一条，四条路径只出现在它的正文里

#### Scenario: WR-05-S02 文档改变验收时改走新行为

- **WHEN** 请求通过文档改变公开接口或验收含义
- **THEN** `flow-02` 正文要求改走新行为路径，而不是停在纯文档路径

### Requirement: WR-06 工作流 2 按路径点名组合

系统 SHALL 让 `flow-02` 在进入时先点名读取根 `AGENTS.md`、当前 handoff 和只读 doctor。各路径的后续必读 MUST 如下，并且只要求读到当前步骤：

- 只读审计：不点名实现技能，不写文件。按熟悉度分档：单点问题直接检索；单模块再读该模块约束；陌生或跨模块才做结构快照。简报 MUST 至少含文件与行号、可复用代码、仓库里已经存在的局部快测命令、要用户拍板的问题。只有用户已授权且宿主提供子代理时，才按互不重叠的目录做只读切片；否则主 Agent MUST 自己读。结束仍停在只读审计，MUST NOT 把最小账本或 `to-tickets` 写成下一项。用户要看仓库卫生时，只出清单：死链、长期未改的文档是否和当前代码矛盾、没有任何入口执行的测试目录、嵌在主仓库目录里的 worktree、分支合入状态。清单 MUST NOT 改文件。之后要改 Agent 所读文档，仍走纯文档并点名 `writing-for-agents`。卫生清单 MUST NOT 重写 `AGENTS.md`，MUST NOT 新增小节，也 MUST NOT 执行 `git worktree remove`。
- 纯文档：被 Agent 读取的文档改动点名 `writing-for-agents`。
- 方案讨论：进入条件是全新需求初始化完成后、已有工程提出新需求时，或逆向观察交接之后。必读是 `brainstorming` 与其 `framework-rules.md`、`codebase-design`、`domain-modeling` 与其 `framework-rules.md`，三者都要；参考技能不产生完成状态。讨论节奏遵守 `discovery-questioning`：一条线索一次只问一个问题并优先给多选；互相独立的开放决策一次问完并各附推荐；需要环境事实的由 Agent 自查。产出是把讨论结论写入 `docs/project/design-input.md`，该文件 MUST 含「## 已确认决策」与「## 未决项」两节。Agent MUST NOT 在用户确认前把未决项写成已确认决策。未决项非空时 MUST NOT 进入规格，也 MUST NOT 记录设计批准。用户明确批准后 MUST 由 Agent 计算该文件的 SHA256 并用 `framework accept-docs --approve design=SHA256` 记录；用户 MUST NOT 计算哈希。本环节 MUST NOT 写实现步骤，MUST NOT 创建 `tasks.md`，MUST NOT 创建账本 change。记录批准之后，下一项才进入规格。
- 既有规格修复：依次点名 `diagnosing-bugs` 与其 `discipline.md`、`tdd` 与其 `discipline.md`、`code-review` 与其 `framework-rules.md`，结果写回原 change。点名 `tdd` 时 MUST 保留切片自己的一次 RED 失败测试。写这一轮生产代码时，额外检查 MUST 只跑编译、类型检查这类秒级检查。这一轮改动写完后 MUST 跑关联的局部快测；失败后 MUST 修并重跑同一条。全量、端到端和打包 MUST NOT 在这一步用来声称验证通过。点名 `code-review` 时 MUST 按风险分档决定是否需要独立只读上下文，对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码，缺陷修复再核对改动是否在坏数据第一次产生的位置，并亲自跑一次与本次改动相关的局部快测。这次通过 MUST NOT 代替 `verification-before-completion`。发现写入交付报告，不往 `tasks.md` 追加切片。要改源码回到 `tdd`。要改 change 的 proposal、delta spec 或 design 时，下一项只点名修订这三份里已经存在的文件。源码仍只由 `tdd` 改。修订 MUST NOT 写实现步骤，也 MUST NOT 创建 `tasks.md`。新建、同步和移动不同时成为下一项。
- 新行为按此顺序点名：故障时先 `diagnosing-bugs` 与 `discipline.md`。诊断停在红信号、最小复现和根因。`diagnosing-bugs` 的 Phase 5 MUST NOT 应用修复。回归测试和修复只由 `tdd` 写。澄清意图只走 `brainstorming` 与 `framework-rules.md`。只有要改行为、接口或验收才进入规格；探针停在建议。进入规格时下一项只点名最小账本的新建：写入 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`。不写实现步骤，也不创建 `tasks.md`。修订、同步和移动不同时成为下一项。然后 `to-tickets` 与 `plan-format.md` 独占 `tasks.md` 的切片正文。`plan-format.md` 的 Execution handoff 不是下一项。需要隔离才点名 `using-git-worktrees`。无委派授权时不读 `executing-plans`，按已批准切片进入实现。委派只在用户已授权且宿主提供子代理时发生；此时才点名 `subagent-driven-development` 与 `framework-rules.md`，或 `dispatching-parallel-agents`，二者择一，被委派者仍用 `tdd`。隔离或同一委派条件走完、准备修改业务源码之前，下一项是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`。`design.md` 不存在就按缺文件读完。读四份文件不是一份技能，也不是实现器。新建、修订、同步和移动不同时成为下一项。然后 `tdd` 与 `discipline.md`。切片自己的一次 RED 失败测试 MUST 保留。写这一轮生产代码时，额外检查 MUST 只跑编译、类型检查这类秒级检查。这一轮改动写完后 MUST 跑关联的局部快测；失败后 MUST 修并重跑同一条。全量、端到端和打包 MUST NOT 在这一步用来声称验证通过。该切片 `TASK_VERIFIED` 之后才把对应任务勾成 `- [x]`。评审判断只走 `code-review` 与 `framework-rules.md`。纯界面、文案、辅助脚本且没碰到高风险目录时 MUST 走轻量核对，不要求独立只读上下文。并发、数据格式与迁移、不可逆删除、鉴权、对外契约、打包发布，以及仓库已写明的高风险或禁改目录，才 MUST 使用独立只读上下文。没有已授权的只读子代理时，报告 MUST 标明自审。MUST 对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。缺陷修复 MUST 再核对改动是否在坏数据第一次产生的位置。`code-review` MUST 亲自跑一次与本次改动相关的局部快测。这次通过 MUST NOT 代替随后的验证。`code-review` 的发现写入交付报告，不往 `tasks.md` 追加切片。重要发现的修改回到 `tdd`。要改源码回到 `tdd`。`receiving-code-review` 若要改码，采纳的修改交给 `tdd`。然后 `verification-before-completion`。声称验证通过 MUST 只用这一步的全量、端到端和打包。局部快测通过 MUST NOT 代替这一步。进入 `finishing-a-development-branch` 之前，MUST 先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。没有独立提交或工作区不干净的，MUST NOT 标成可清理。然后 `finishing-a-development-branch`。提交、推送、合并、删除和清理仍等待用户当次选择。用户选定集成方式后，下一项只点名把已认可的 delta 写入 `ledger/specs/`。然后 `llm-wiki` 写需求页、适用问题页和活动 change 里的 `knowledge-receipt.json`，这两类不逐次询问。回执留下之后，下一项只点名把该 change 目录移动到 `ledger/archive/`。`executing-plans` MUST NOT 列为必经；人点名时仍可使用，且不再改源码或写实现步骤。

#### Scenario: WR-06-S01 新行为在写入前点名当前步骤

- **WHEN** 新行为路径准备修改业务源码
- **THEN** 路由已点名当前步骤的成员技能和改编层，且点名了 `tdd` 与 `discipline.md`

#### Scenario: WR-06-S02 未授权不点名知识写入

- **WHEN** 要写入的不是需求页或适用问题页，且本次没有单独授权
- **THEN** 路由不把 `llm-wiki` 的写入步骤列为必读

#### Scenario: WR-06-S03 规格同步后不再询问知识写入

- **WHEN** 新行为路径中的规格已同步，且要写入的是需求页或适用问题页
- **THEN** 路由点名 `llm-wiki` 的写入步骤，不再询问是否摄入

#### Scenario: WR-06-S04 委派未授权不点名并行技能

- **WHEN** 新行为没有委派授权
- **THEN** 路由不把 `subagent-driven-development` 或 `dispatching-parallel-agents` 列为当前步骤必读

#### Scenario: WR-06-S05 委派条件不成立时不点名并行技能

- **WHEN** 新行为没有委派授权，或宿主不提供子代理能力
- **THEN** 路由不把 `subagent-driven-development` 或 `dispatching-parallel-agents` 列为当前步骤必读

#### Scenario: WR-06-S06 三个人点名技能不是必经

- **WHEN** 新行为路径选择当前必读
- **THEN** 路由不把 `executing-plans` 列为必经

#### Scenario: WR-06-S07 只读审计按熟悉度出简报

- **WHEN** `flow-02` 走只读审计
- **THEN** 它不点名实现技能，不写文件，并按单点直接检索、单模块再读该模块约束、陌生或跨模块才做结构快照来分档；简报至少含文件与行号、可复用代码、仓库里已经存在的局部快测命令、要用户拍板的问题

#### Scenario: WR-06-S08 只读切片只在已授权时切开

- **WHEN** 只读审计没有用户的委派授权，或宿主不提供子代理
- **THEN** 主 Agent 自己读，不按目录把只读工作交给子代理

#### Scenario: WR-06-S09 只读审计停在简报

- **WHEN** 只读审计的简报已经写出
- **THEN** 路由仍停在只读审计，不把最小账本或 `to-tickets` 写成下一项

#### Scenario: WR-06-S10 卫生清单不改文件

- **WHEN** 用户要看仓库卫生，并且当前路径是 `flow-02` 的只读审计
- **THEN** 路由只列出死链、长期未改的文档是否和当前代码矛盾、没有任何入口执行的测试目录、嵌在主仓库目录里的 worktree、分支合入状态，并且不改文件、不重写 `AGENTS.md`、不新增小节、不执行 `git worktree remove`
### Requirement: WR-07 其余工作流的组合固定

系统 SHALL 让其余路由的必读组合固定为：

- `flow-01`：先点名 `BOOTSTRAP.md` 与 `project-bootstrap`；失败时再点名 `diagnosing-bugs` 与 `discipline.md`。失败路径只停在红信号、最小复现和根因。`diagnosing-bugs` 的 Phase 5 MUST NOT 在本路由应用修复：MUST NOT 把最小复现写成回归测试，也 MUST NOT 应用修复。本路由 MUST NOT 写修复，也 MUST NOT 把 `tdd` 写成下一项。初始化不写设计草案，也不等设计批准；`initialization=COMPLETE` 之后下一项是 `flow-02` 的方案讨论环节。
- `flow-03`：接口或 seam 点名 `codebase-design`；术语或 ADR 点名 `domain-modeling`。两条不得同时作为同一次触发的必读。参考技能不产生完成状态。
- `flow-04`：评审受管 diff 时点名 `code-review` 与 `framework-rules.md`。存在人工改动冲突时停止。
- `flow-05`：只点名 `llm-wiki`。查询可进行；写入须先列出内容、目标和 alias 并获得本次授权。
- `flow-06`：只在明确要求逆向时点名 `reverse-engineer` 的取证部分。
- `flow-07`：点名 `reverse-engineer` 的证据归并部分。它的触发词 MUST 与 `flow-06` 不同。
- `flow-08`：先点名 `reverse-engineer` 的交接部分，再点名 `brainstorming` 的架构路径，并停在设计对话。MUST NOT 把最小账本或 `to-tickets` 当作下一项。MUST NOT 创建账本 change，包括未批准的 change。
- `flow-09`：规格已批准且实现之后，点名 `code-review` 与 `framework-rules.md`。找不到 change 时报告无可用规格。
- `flow-10` 至 `flow-13`：不点名成员技能。正文分别绑定研究、候选、渠道和产物登记的既有命令契约。`flow-13` 未完成时 `flow-11` 停止；候选未 `READY` 时 `flow-12` 停止。
- `flow-14`：改技能点名 `writing-skills`；改 Agent 所读文档点名 `writing-for-agents`；失败点名 `diagnosing-bugs` 与 `discipline.md`，并使用与 `flow-01` 失败路径相同的停点：只停在红信号、最小复现和根因，Phase 5 MUST NOT 在本路由应用修复，MUST NOT 把最小复现写成回归测试，也 MUST NOT 应用修复，本路由 MUST NOT 写修复，也 MUST NOT 把 `tdd` 写成下一项。三种模式同属这一条路由。
- `flow-15`：点名 `verification-before-completion`，并且要求已有 `flow-14` 的验证证据。它的触发词 MUST 与 `flow-14` 不同。

每条路由的"什么时候进入" MUST 能被机器路由判定识别，并 SHALL 落在该路由自己的进入条件上：`flow-01` 在目标工程尚未初始化时；`flow-03` 在模块新增、删除、移动或对外职责改变时；`flow-04` 在公共壳发布新版本且目标工程是业务工程时；`flow-06`、`flow-07`、`flow-08` 在请求明确要求逆向时；`flow-09` 在规格已批准且实现之后；`flow-10` 在需要市场或竞品事实时；`flow-11`、`flow-12`、`flow-13` 在设备发布类任务时；`flow-14`、`flow-15` 在目标工程是公共工程壳时。机器 MUST NOT 把已经满足的进入条件表述为"满足条件后进入"。

机器判定 MUST 把每条路由分到四种落点并写清理由：条件成立且只有它成立时是主路由；条件尚未成立时留在条件桶；条件不适用于当前目标（角色不符、事实已经过去、请求没有明确要求）时判为不适用；意图不足以判定时要求确认。同一条请求 MUST 只有一条主路由，多条同时成立时按"未接入工程 → 请求事实 → 角色常驻 → 任务类别"的先后取第一条，其余留在条件桶并写明由哪一条承接。逆向三条（`flow-06`、`flow-07`、`flow-08`）MUST 只在请求明确要求逆向时进入；请求没有明确要求时判为不适用，理由写明"本次请求没有明确要求逆向"，MUST NOT 留在条件桶。公共工程壳仓库里的改动 MUST 由 `flow-14` 承接主路由。

#### Scenario: WR-07-S01 逆向与产品观察触发词不同

- **WHEN** 比对 `flow-06` 与 `flow-07` 的描述
- **THEN** 两者触发词集合不相交，分别对应取证和证据归并

#### Scenario: WR-07-S02 发布候选缺少产物登记时停止

- **WHEN** 进入 `flow-11` 且 `flow-13` 尚未登记产物
- **THEN** 路由要求停止，不把候选判定为 `READY`

#### Scenario: WR-07-S03 壳发布与壳验证触发词不同

- **WHEN** 比对 `flow-14` 与 `flow-15` 的描述
- **THEN** 两者触发词集合不相交，分别对应验证和发布

#### Scenario: WR-07-S04 初始化失败停在根因

- **WHEN** `flow-01` 因失败点名 `diagnosing-bugs` 与 `discipline.md`
- **THEN** 失败路径只停在红信号、最小复现和根因，Phase 5 不在本路由应用修复，不写回归测试，不应用修复，也不把 `tdd` 写成下一项

#### Scenario: WR-07-S05 初始化完成后交接到方案讨论

- **WHEN** `flow-01` 完成初始化并得到 `initialization=COMPLETE`
- **THEN** 路由不写设计草案、不等设计批准，下一项是 `flow-02` 的方案讨论环节；失败路径仍停在红信号、最小复现和根因，不写修复，也不把 `tdd` 写成下一项

#### Scenario: WR-07-S06 设计交接停在设计对话

- **WHEN** `flow-08` 已点名 `reverse-engineer` 的交接部分并进入 `brainstorming` 的架构路径
- **THEN** 路由停在设计对话，不把最小账本或 `to-tickets` 当作下一项，也不创建账本 change

#### Scenario: WR-07-S07 壳验证失败使用同一停点

- **WHEN** `flow-14` 的失败模式点名 `diagnosing-bugs` 与 `discipline.md`
- **THEN** 失败路径使用与 `flow-01` 相同的停点，而改技能仍只点名 `writing-skills`，改 Agent 所读文档仍只点名 `writing-for-agents`

#### Scenario: WR-07-S08 空工程被指向初始化路由

- **WHEN** 目标工程没有任何框架标记文件，且请求是新的行为改动
- **THEN** `flow-01` 是唯一的主路由，不再把"项目角色未知"当成阻塞理由；已初始化工程的行为不变

#### Scenario: WR-07-S09 明确逆向被指向逆向取证路由

- **WHEN** 请求明确要求逆向
- **THEN** `flow-06` 是主路由，`flow-07` 与 `flow-08` 按取证、归并、交接的先后留在下一项里，不再表述为"满足条件后进入"

#### Scenario: WR-07-S10 没要求逆向时不进逆向链

- **WHEN** 请求没有明确要求逆向
- **THEN** `flow-06`、`flow-07`、`flow-08` 判为不适用，理由写明"本次请求没有明确要求逆向"，不留在条件桶

#### Scenario: WR-07-S11 壳仓库由壳验证承接

- **WHEN** 目标工程是公共工程壳仓库
- **THEN** `flow-14` 是主路由，`flow-02` 留在条件桶并写明由 `flow-14` 承接

#### Scenario: WR-07-S12 主路由只有一条

- **WHEN** 两条以上路由的进入条件同时成立
- **THEN** 只有一条是主路由，其余留在条件桶并写明由哪一条承接

### Requirement: WR-08 会拆开组合的收尾在路由中暂停

系统 SHALL 让路由正文声明自身顺序优先于成员技能的收尾提示。改变行为、接口或验收的有界设计 MUST 仍进入规格和 `to-tickets`；探针 MUST 停在建议。`tasks.md` 的切片正文 MUST 只有 `to-tickets` 一个作者。新建与修订 MUST NOT 写实现步骤，也 MUST NOT 创建 `tasks.md`。新建完成后下一项是 `to-tickets` 与 `plan-format.md`，不采用直接进入实现。`plan-format.md` 的 Execution handoff MUST NOT 成为下一项。`to-tickets` MUST 只写入切片正文。`- [ ]` 改成 `- [x]` MUST 等到该切片 `TASK_VERIFIED`，并且该文件仍在活动 change 目录。读四份文件 MUST NOT 被当成实现器，也 MUST NOT 在 `TASK_VERIFIED` 之前勾选任务；它只装载上下文。`executing-plans` MUST NOT 成为实现器，也 MUST NOT 按产品名单改走委派。同一段源码 MUST 只有一个实现器：没有委派授权，或宿主不提供子代理能力时，主 Agent 用 `tdd`；两者都有时，被委派者仍用 `tdd`，主 Agent 不再改同一段。`diagnosing-bugs` 的 Phase 5 MUST NOT 应用修复；回归测试和修复 MUST 只由 `tdd` 写。`code-review` 的发现 MUST 写入交付报告，MUST NOT 往 `tasks.md` 追加切片；重要发现的修改 MUST 回到 `tdd`。`receiving-code-review` 若要改码，采纳的修改 MUST 交给 `tdd`。`to-tickets` MUST 把切片写入当前 change 的 `tasks.md`，MUST NOT 写 `.scratch`，也 MUST NOT 要求本包不存在的安装命令。

#### Scenario: WR-08-S01 有界设计不再直接实现

- **WHEN** 新行为被 `brainstorming` 分为有界路径，且该工作改变行为、接口或验收
- **THEN** `flow-02` 仍要求进入规格和 `to-tickets`，不按有界路径直接写实现

#### Scenario: WR-08-S02 apply 不提前勾选任务

- **WHEN** 四份文件已经读完但当前切片尚未 `TASK_VERIFIED`
- **THEN** 路由禁止把对应任务从 `- [ ]` 改为 `- [x]`

#### Scenario: WR-08-S03 propose 不创建任务文件

- **WHEN** 最小账本的新建已经写出 proposal、delta spec 和 design
- **THEN** 它不创建 `tasks.md`，下一项是 `to-tickets` 与 `plan-format.md`

#### Scenario: WR-08-S04 executing-plans 不改源码

- **WHEN** 人点名 `executing-plans`
- **THEN** 它不执行改码循环，也不按产品名单改走委派

#### Scenario: WR-08-S05 评审发现不追加切片

- **WHEN** `code-review` 得出发现
- **THEN** 发现写入交付报告，不往 `tasks.md` 追加切片，重要发现的修改回到 `tdd`

### Requirement: WR-20 下一项由路由正文写明

系统 SHALL 在路由正文里为每个已完成步骤写明下一项。系统 MUST NOT 要求成员技能在结束时各自提示下一个技能。下一项 MUST 取自该路由的顺序。成员技能收尾指向其他步骤时，路由写明的下一项优先。新行为只写当前步骤的下一项，不预告尚未到达的步骤。 汇总下一项时 MUST 按路由正文规定的先后顺序输出，MUST NOT 按目录顺序重新排列。

发布链的下一项 MUST 以 `flow-13` 开始：先登记构建产物，再检查发布候选，最后适配发布渠道。

新行为的下一项 MUST 为：

- `diagnosing-bugs` 完成后：停在红信号、最小复现和根因。Phase 5 不应用修复。回归测试和修复只由 `tdd` 写。澄清意图的下一项是 `brainstorming` 与 `framework-rules.md`。
- `brainstorming` 的设计被批准后：只有要改行为、接口或验收才进入规格；探针停在建议。进入规格时下一项只点名最小账本的新建，写入 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`。修订、同步和移动不同时成为下一项。
- 规格提案完成后：下一项是 `to-tickets` 与 `plan-format.md`，不采用该技能收尾中的直接 apply。`plan-format.md` 的 Execution handoff 不是下一项。`to-tickets` 只写入切片正文。
- `to-tickets` 且切片已批准后：需要隔离则下一项是 `using-git-worktrees`。无委派授权时不读 `executing-plans`，按已批准切片进入实现。委派只在用户已授权且宿主提供子代理时发生；此时才把 `subagent-driven-development` 与 `framework-rules.md`，或 `dispatching-parallel-agents`，写为下一项，被委派者仍用 `tdd`。`executing-plans` 不是下一项。
- 隔离或同一委派条件走完、准备修改业务源码之前：下一项是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`。`design.md` 不存在就按缺文件读完。新建、修订、同步和移动不同时成为下一项。四份文件读完后：下一项是 `tdd` 与 `discipline.md`。
- `tdd` 进行中：切片自己的一次 RED 失败测试保留。写这一轮生产代码时，额外检查只跑编译、类型检查这类秒级检查。这一轮改动写完后跑关联的局部快测，失败就修，修完重跑同一条。全量、端到端和打包不在这一步用来声称验证通过。
- `tdd` 到达 `TASK_VERIFIED` 后：才把对应任务从 `- [ ]` 改为 `- [x]`。下一项是 `code-review` 与 `framework-rules.md`。
- `code-review` 按风险分档决定是否需要独立只读上下文。没有已授权的只读子代理时，报告标明自审。对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。缺陷修复再核对改动是否在坏数据第一次产生的位置。亲自跑一次与本次改动相关的局部快测。这次通过不能代替 `verification-before-completion`。发现写入交付报告，不往 `tasks.md` 追加切片。重要发现的修改回到 `tdd`。要改源码回到 `tdd`。`receiving-code-review` 若要改码，采纳的修改交给 `tdd`。派发或接收反馈时，再把 `requesting-code-review` 与 `receiving-code-review` 写为下一项。
- 评审闭合后：下一项是 `verification-before-completion`。声称验证通过只用这一步的全量、端到端和打包。局部快测通过不能代替这一步。
- 验证通过后、进入 `finishing-a-development-branch` 之前：先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。没有独立提交或工作区不干净的，不标成可清理。下一项才是 `finishing-a-development-branch`。提交、推送、合并、删除和清理仍等待用户当次选择。
- 用户选定集成方式后：下一项只点名把已认可的 delta 写入 `ledger/specs/`。新建、修订和移动目录不同时成为下一项。
- 规格同步完成后：下一项是把该需求写入初始化知识库，并在该 change 含有已验证问题记录时写入问题页，然后留下知识回执。系统不再询问是否摄入。回执留下之后，下一项只点名把该 change 目录移动到 `ledger/archive/`。新建、修订和同步不同时成为下一项。

`executing-plans` 退出必经，人点名仍可用，且不再改源码或写实现步骤。

其余工作流的下一项 MUST 为：`flow-01` 的失败路径停在红信号、最小复现和根因，Phase 5 不在本路由应用修复，不写修复，不把 `tdd` 写成下一项；设计未批准时没有下一项技能，不进入 `flow-02`。`flow-08` 在 `reverse-engineer` 交接完成后进入 `brainstorming` 的架构路径并停在设计对话；最小账本与 `to-tickets` 不是下一项；不创建账本 change。`flow-14` 的三种模式各自结束，不把另一种模式写为下一项；失败模式使用与 `flow-01` 相同的停点，不写修复，不把 `tdd` 写成下一项。`flow-15` 不把 `flow-14` 写为完成后的下一项；进入 `flow-15` 之前必须已有 `flow-14` 的验证证据。`flow-10` 至 `flow-13` 完成后不点名下一个技能。

#### Scenario: WR-20-S01 提案完成后的下一项是计划

- **WHEN** 新行为路径中的最小账本新建已完成
- **THEN** 路由写明下一项是 `to-tickets` 与 `plan-format.md`，不采用该技能收尾中的直接 apply

#### Scenario: WR-20-S02 无成员技能的工作流不提示下一个技能

- **WHEN** `flow-10` 的研究命令已经完成
- **THEN** 路由不点名下一个技能

#### Scenario: WR-20-S03 规格同步后写入知识库

- **WHEN** 新行为路径中已把 delta 写入 `ledger/specs/`
- **THEN** 路由写明下一项是写入初始化知识库的需求页和适用的问题页并留下回执，然后才是把该 change 目录移动到 `ledger/archive/`，不采用询问是否摄入

#### Scenario: WR-20-S04 三个人点名技能不是下一项

- **WHEN** 新行为路径要选择下一项
- **THEN** 路由不把 `executing-plans` 写成下一项

#### Scenario: WR-20-S05 诊断完成后不写修复

- **WHEN** 新行为路径中的 `diagnosing-bugs` 已完成
- **THEN** 路由停在红信号、最小复现和根因，Phase 5 不应用修复，回归测试和修复只由 `tdd` 写

#### Scenario: WR-20-S06 计划格式的交接不是下一项

- **WHEN** `to-tickets` 已写入切片正文
- **THEN** 路由不把 `plan-format.md` 的 Execution handoff 写成下一项，勾选仍等该切片 `TASK_VERIFIED`

#### Scenario: WR-20-S07 初始化失败没有修复下一项

- **WHEN** `flow-01` 的失败路径已经得到红信号、最小复现和根因
- **THEN** 路由不把 `tdd` 写成下一项，也不写修复

#### Scenario: WR-20-S08 设计交接不进入规格

- **WHEN** `flow-08` 的设计对话已经完成
- **THEN** 路由不把最小账本或 `to-tickets` 写成下一项，也不创建账本 change

#### Scenario: WR-20-S09 壳验证的三种模式不互相交接

- **WHEN** `flow-14` 的失败模式已经停在红信号、最小复现和根因
- **THEN** 路由不把 `writing-skills`、`writing-for-agents` 或 `tdd` 写成下一项

#### Scenario: WR-20-S10 写代码途中不扩跑全量

- **WHEN** `flow-02` 的 `tdd` 正在写这一轮生产代码
- **THEN** 额外检查只跑编译、类型检查这类秒级检查，切片自己的一次 RED 失败测试仍保留，全量、端到端和打包不在这一步用来声称验证通过

#### Scenario: WR-20-S11 局部快测不代替验证

- **WHEN** `flow-02` 的 `code-review` 已经跑过与本次改动相关的局部快测
- **THEN** 路由仍把 `verification-before-completion` 写成下一项，并且不用这次局部快测通过来声称验证通过

#### Scenario: WR-20-S12 收尾前先写只读事实

- **WHEN** `flow-02` 的验证已经通过，尚未点名 `finishing-a-development-branch`
- **THEN** 路由先说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动，并且不把没有独立提交或工作区不干净的标成可清理

#### Scenario: WR-20-S13 发布链下一项从产物登记开始

- **WHEN** 请求是设备发布类任务
- **THEN** 下一项的第一条是登记产物的命令，候选检查在它之后，渠道适配在最后

#### Scenario: WR-20-S14 逆向链下一项按取证到交接排序

- **WHEN** 请求明确要求逆向
- **THEN** 下一项依次是取证、证据归并、设计交接，顺序与路由正文一致

### Requirement: WR-09 改编层被路由点名并登记

系统 SHALL 为 `brainstorming` 提供一份改编层，并把它登记进 `skill/local-layers.json`。活文档 MUST 同时点名该技能和该文件名。路由点名的既有改编层 `discipline.md`、`plan-format.md` 和 `framework-rules.md` MUST 继续满足既有可达性检查。

#### Scenario: WR-09-S01 新改编层有活文档指针

- **WHEN** 检查 `brainstorming` 的改编层登记
- **THEN** 登记文件存在，且至少一份活文档在同一语境中点名该技能和该文件名

### Requirement: WR-10 常用宿主使用封闭名册

系统 SHALL 为下列宿主各保存一份能力档案，国际与国内分开列出。档案字段 MUST 包含发现目录、拦截载体、能力类和证据等级。证据等级只允许 `DOCUMENTED`、`RECORDED` 和 `CARRIER_UNKNOWN`。

国际宿主：

- `cursor`：项目发现目录 `.cursor/skills/`，证据等级 `DOCUMENTED`；拦截载体 `.cursor/hooks.json` 的 `preToolUse`，能力类为可阻断。
- `claude-code`：项目发现目录 `CARRIER_UNKNOWN`；拦截载体 `.claude/settings.json` 的 `PreToolUse`，证据等级 `RECORDED`，能力类为可阻断。
- `codex`：项目发现目录 `CARRIER_UNKNOWN`；拦截载体 `.codex/hooks.json`，证据等级 `RECORDED`，能力类为可阻断。用户级 `~/.agents/skills/` 不是安装目标。
- `gemini-cli`：项目发现目录 `CARRIER_UNKNOWN`；拦截载体 `.gemini/settings.json` 的 `BeforeTool`，证据等级 `RECORDED`，能力类为可阻断。用户级 `~/.gemini/skills/` 与 `~/.agents/skills/` 不是安装目标。
- `copilot-cli`：项目发现目录和拦截载体都是 `CARRIER_UNKNOWN`。用户级 `~/.agents/skills/` 只作为共享别名被记载，不是安装目标。能力类为只建议。
- `github-copilot`：发现目录和拦截载体都是 `CARRIER_UNKNOWN`，能力类为只建议。
- `windsurf`：发现目录和拦截载体都是 `CARRIER_UNKNOWN`，能力类为只建议。
- `grok`：项目发现目录和项目拦截载体都是 `CARRIER_UNKNOWN`。既有记录只见用户级钩子且项目配置为空。能力类为只建议。

国内宿主：

- `qwen-code`：项目发现目录 `CARRIER_UNKNOWN`；拦截载体 `.qwen/settings.json`，证据等级 `RECORDED`，能力类为可阻断。
- `codebuddy`：项目发现目录 `CARRIER_UNKNOWN`；无拦截载体，能力类为只建议。
- `trae`：发现目录和拦截载体都是 `CARRIER_UNKNOWN`，能力类为只建议。
- `lingma`：发现目录和拦截载体都是 `CARRIER_UNKNOWN`，能力类为只建议，并且与 `qwen-code` 分开登记。
- `deepseek-harness`：项目发现目录是含 `.git` 的项目根下的 `.dsh/skills/`，证据等级 `DOCUMENTED`。路由必须是该目录的直接子项。用户级 `<dshHome>/skills` 与 `<agentsHome>/skills` 不是安装目标。写入拦截只在 profile 把 `@deepseek-ai/dsh-hooks-claude-code` 的 `configPath` 指向项目内 `.dsh/hooks.json` 时成立；未挂载或配置读取失败时能力类按只建议记录。

#### Scenario: WR-10-S01 名册十三个宿主都有档案

- **WHEN** 读取宿主名册
- **THEN** 上列八个国际宿主和五个国内宿主各有一份档案，证据等级只取三种允许值

#### Scenario: WR-10-S02 名册外宿主不假装已覆盖

- **WHEN** 请求为名册外的宿主安装路由
- **THEN** 安装失败并报告该宿主不在名册中，不写入任何发现目录或钩子

### Requirement: WR-11 只向已记载的项目发现目录投影

系统 SHALL 把同一份路由正文投影到证据等级不是 `CARRIER_UNKNOWN` 的项目级发现目录。以本要求列出的档案为准，`cursor` 接收 `.cursor/skills/flow-01` 至 `flow-15`，`deepseek-harness` 接收 Git 根 `.dsh/skills/flow-01` 至 `flow-15`。DeepSeek 投影 MUST 是发现根的直接子目录，MUST NOT 嵌套在子目录中，也 MUST NOT 写入 `.agents/skills`。系统 MUST NOT 把路由安装到用户主目录。

#### Scenario: WR-11-S01 Cursor 收到十五条投影

- **WHEN** 在授权写入后为 `cursor` 安装路由
- **THEN** 目标项目的 `.cursor/skills/` 下出现十五条路由，内容与规范路由正文一致

#### Scenario: WR-11-S02 DeepSeek harness 收到扁平投影

- **WHEN** 在授权写入后为 `deepseek-harness` 安装路由
- **THEN** Git 根的 `.dsh/skills/flow-01` 至 `flow-15` 各有一份与规范正文一致的 `SKILL.md`，`.agents/skills` 与用户级技能目录都没有新增文件

#### Scenario: WR-11-S03 载体未知的发现目录不被创建

- **WHEN** 为 `trae`、`lingma`、`github-copilot`、`windsurf`、`grok`、`copilot-cli`、`codebuddy`、`claude-code`、`codex`、`gemini-cli` 或 `qwen-code` 安装路由
- **THEN** 不创建技能发现目录，缺口报告写明 `CARRIER_UNKNOWN`

### Requirement: WR-12 只在已记载载体上安装写入拦截

系统 SHALL 只为档案中已有拦截载体、且该载体会在项目内自动生效的宿主安装或更新写入门禁。`cursor`、`claude-code`、`codex`、`gemini-cli` 和 `qwen-code` 属于这一组。`deepseek-harness` 的钩子文件按 WR-19 单独安装。门禁 MUST 放行读文件。对业务写入，流程判定不是 `READY` 且不是 `NOT_APPLICABLE` 时，门禁 MUST 拒绝该次调用，并在宿主能够返回给模型的理由中写明应读取的 `flow-*` 路径和缺失步骤。已有适配器 MUST 保留已认证的工具名；尚未观察到的工具名保持未覆盖。`cursor` 的钩子在脚本失败、超时或返回无效结果时 MUST 关闭失败。

#### Scenario: WR-12-S01 未批准的写入被拒绝并指向路由

- **WHEN** 可阻断宿主上的已认证写工具被调用，且对应 change 没有有效批准
- **THEN** 该次写入被拒绝，拒绝理由包含应读取的路由路径，目标文件内容不变

#### Scenario: WR-12-S02 读路由文件不被拒绝

- **WHEN** 同一宿主读取 `flow-02` 路由或成员技能文件
- **THEN** 读取被放行

#### Scenario: WR-12-S03 未知工具名不记成已阻断

- **WHEN** 写操作使用的工具名不在该宿主已认证列表中
- **THEN** 该入口记为未覆盖，不把它报告为已阻断

### Requirement: WR-13 全局技能和用户目录保持不动

系统 SHALL NOT 删除或改写目标项目之外的技能，包括目标项目之外已经存在的技能。可阻断宿主 MUST 在业务写入完成组合中的当前实现步骤之前拒绝该写入，即使模型先读了目标项目之外的技能。只建议宿主 MUST 在缺口报告中说明无法请求宿主阻断。

#### Scenario: WR-13-S01 用户主目录没有被写入

- **WHEN** 对目标项目执行路由安装
- **THEN** 安装报告的文件路径全部位于目标项目内

#### Scenario: WR-13-S02 全局 apply 不能越过实现步骤

- **WHEN** 可阻断宿主中模型先读取目标项目之外的技能，然后调用已认证写工具修改业务源码，且 `tdd` 步骤尚未被路由点名为当前步骤
- **THEN** 写入被拒绝，理由指向 `flow-02` 和缺失的 `tdd` 步骤

### Requirement: WR-14 CodeBuddy 不获得钩子或记忆文件

系统 SHALL 让 `codebuddy` 继续只安装既有的只读子代理。系统 MUST NOT 创建 `CODEBUDDY.md`、项目钩子或家目录文件。CodeBuddy 对路由的到达方式是读取项目已有的 `AGENTS.md` 指针，系统 MUST NOT 把这种读取报告为自动发现。

#### Scenario: WR-14-S01 CodeBuddy 安装面不变

- **WHEN** 为 `codebuddy` 执行包含本变更的宿主安装
- **THEN** 不新增 `CODEBUDDY.md` 和钩子文件，已有子代理集合保持不变

### Requirement: WR-15 文件投影不等于现场拦截

系统 SHALL 把路由文件和钩子文件的安装结果与宿主执行轴分开记录。文件与规范一致时，安装轴可以为通过。宿主执行轴 MUST 保持 `NOT_RUN`，直到一次真实会话记录到工具被拒绝且目标文件内容未变。账号、模型或 CLI 缺失 MUST 记为 `NOT_RUN` 或 `INFRA_ERROR`，MUST NOT 记为已阻断。

#### Scenario: WR-15-S01 只安装了 Cursor 文件

- **WHEN** Cursor 的路由和钩子文件已写入且没有真实会话
- **THEN** 安装轴通过，宿主执行轴为 `NOT_RUN`

#### Scenario: WR-15-S02 真实拒绝后执行轴才通过

- **WHEN** 真实会话中的已认证写工具被拒绝，且拒绝前后目标文件内容一致
- **THEN** 该宿主该入口的执行轴记为已拦截

### Requirement: WR-16 托管段和 doctor 词表不因本变更改写

系统 SHALL NOT 改写 `FRAMEWORK_ENTRY` 托管段，也 SHALL NOT 把新的验收状态写入 `docs/guide/framework-model.md` 的状态词典。阶段表位于托管段之外时，可以增加指向 `skill/flows/flow-*` 的指针。

#### Scenario: WR-16-S01 托管段字节保持原样

- **WHEN** 完成本变更的文档指针更新
- **THEN** `FRAMEWORK_ENTRY` 托管段相对变更前的内容一致，状态词典不新增本能力专用状态码

### Requirement: WR-17 技能约束与组合清单一致

系统 SHALL 把 `docs/framework/skill-policy.md` 中「`skill/matt-pocock/` 全部不进入阶段必做步骤」改为与组合清单一致：`flow-02` 点名的 `diagnosing-bugs`、`to-tickets`、`tdd` 和 `code-review` 是对应路径的必读；`codebase-design`、`domain-modeling`、`writing-for-agents` 和 `retro` 仍按各自条件读取。

#### Scenario: WR-17-S01 旧的一刀切句子被替换

- **WHEN** 读取更新后的技能约束
- **THEN** 不再把 `to-tickets`、`tdd`、`diagnosing-bugs` 和 `code-review` 整组排除出阶段必读，同时 `retro` 仍不是自动必读

### Requirement: WR-18 路由检查可以被证伪

系统 SHALL 在分发结构检查中验证十五条路由、触发词不相交、成员技能未被投影、名册完整，以及 `CARRIER_UNKNOWN` 没有对应的安装路径。系统 SHALL 提供能让这些检查失败的测试。

#### Scenario: WR-18-S01 两条路由共用触发词时检查失败

- **WHEN** 测试让 `flow-14` 与 `flow-15` 使用同一个触发词
- **THEN** 分发结构检查以非零状态退出并指出这两个流程标识

#### Scenario: WR-18-S02 猜测路径被写入时检查失败

- **WHEN** 测试为 `trae` 写入一个技能目录
- **THEN** 分发结构检查失败并指出 `trae` 的证据等级是 `CARRIER_UNKNOWN`

### Requirement: WR-19 DeepSeek harness 的发现与条件拦截

系统 SHALL 让 `deepseek-harness` 通过 Git 根 `.dsh/skills/` 下的直接子技能自动发现十五条路由。省略 `disable-model-invocation` 的路由 MUST 被视为模型可调用。系统 SHALL 另写项目内 `.dsh/hooks.json`，其语义沿用 Claude Code 的 `PreToolUse` 拒绝理由，指向当前 `flow-*`。系统 MUST NOT 修改 `~/.dsh` 或 profile。未把 `configPath` 指向该文件时，系统 MUST 按只建议记录，MUST NOT 报告已阻断。配置读取或解析失败时钩子不运行，该次启动 MUST NOT 记为已阻断。工具名未经真实 `PreToolUse` 事件确认前，该入口保持未覆盖。

#### Scenario: WR-19-S01 未挂载桥时不报告已阻断

- **WHEN** 项目已有 `.dsh/skills/flow-*` 和 `.dsh/hooks.json`，但运行中的 profile 没有把 `configPath` 指向该钩子文件
- **THEN** 路由可被目录发现，写入拦截的宿主执行轴不是已阻断

#### Scenario: WR-19-S02 桥挂载且退出码 2 才记为已拦截

- **WHEN** profile 的 `configPath` 指向 `.dsh/hooks.json`，已确认工具名的 `PreToolUse` 钩子以退出码 2 结束，且目标文件内容不变
- **THEN** 该入口的宿主执行轴记为已拦截

#### Scenario: WR-19-S03 钩子配置损坏时不阻断启动

- **WHEN** `.dsh/hooks.json` 无法被桥接读取或解析
- **THEN** 该次启动不记为已阻断，执行轴保持 `NOT_RUN` 或 `INFRA_ERROR`

### Requirement: WR-21 十三个宿主共用主路径且阶段表同次修改

系统 SHALL 让已登记的 13 个宿主共用 `flow-02` 的主路径。子代理 MUST 被视为任何一个 coding agent 都可以有的能力，而不是只有 Claude Code 与 CodeBuddy 的产品专属。进入委派分支 MUST 同时满足用户已授权委派且宿主提供子代理能力；否则主 Agent MUST 自己做 `tdd` 和 `code-review`，并写明未委派。系统 MUST NOT 把「给 13 个宿主安装只读子代理文件」写成这条主路径完整的条件，也 MUST NOT 为此修改宿主安装器。当前只有 Claude Code 与 CodeBuddy 安装那三个只读子代理的事实保持不变。

系统 SHALL 在同一次变更里修改 `AGENTS.md` 第 2 节的分工句和阶段表，以及 `docs/framework/development-workflow.md` 里与旧链冲突的步骤，使它们与 `flow-02` 一致。阶段表 MUST 先同步规格，再把回执留在活动 change，再移动目录。系统 MUST NOT 修改 `<!-- AGENT_PERSONA_START -->` 与 `<!-- AGENT_PERSONA_END -->` 之间的正文，也 MUST NOT 修改 `docs/framework/agent-persona.md`。系统 MUST NOT 修改 `FRAMEWORK_ENTRY` 托管段。系统 MUST NOT 移动这三条切分线：最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动，`tasks.md` 的切片正文只由 `to-tickets` 写，源码只由 `tdd` 写。当新行为链改的是实现检查、评审分档、验证声称或进入收尾前的事实时，阶段表第 6–9 行与 `docs/framework/development-workflow.md` 的对应步骤 MUST 在同一次变更里写成同一条链。

#### Scenario: WR-21-S01 委派条件不全时主 Agent 自己做

- **WHEN** 用户未授权委派，或宿主不提供子代理能力
- **THEN** 主 Agent 自己做 `tdd` 和 `code-review`，并写明未委派

#### Scenario: WR-21-S02 子代理能力不按两个宿主分流

- **WHEN** 路由说明谁可以进入委派分支
- **THEN** 它把子代理写成任何一个 coding agent 都可以有的能力，不以 Claude Code 或 CodeBuddy 的产品名单作为分流条件

#### Scenario: WR-21-S03 阶段表与流程正文同一条链

- **WHEN** `flow-02` 的新行为链被修改
- **THEN** `AGENTS.md` 第 2 节与 `docs/framework/development-workflow.md` 的对应步骤在同一次变更里改成同一条链，托管段字节不变

#### Scenario: WR-21-S04 检查与评审的新句子进入同一条链

- **WHEN** `flow-02` 的新行为链写入实现时的秒级检查、评审风险分档、一次局部快测、验证声称或收尾前的只读事实
- **THEN** 阶段表第 6–9 行与 `docs/framework/development-workflow.md` 的对应步骤写成同一条链，三条切分线保持不动，人格标记与 `FRAMEWORK_ENTRY` 托管段保持不动

### Requirement: WR-22 评审发现不进入任务清单

系统 SHALL 让 `code-review` 的本地改编层把发现只写入交付报告。该改编层 MUST NOT 把 change 的 task list 写成发现的记录位置，也 MUST NOT 授权往 `tasks.md` 追加切片。`flow-04` 与 `flow-09` MUST 沿用这句，并且它们的入口句和技能点名保持不变。`flow-09` MUST 仍在规格已批准且实现之后才点名评审；找不到 change 时 MUST 报告无可用规格。系统 MUST NOT 为这句去改写 `flow-04` 或 `flow-09` 的路由正文。阅读已有 `tasks.md` 以核对切片 MUST 仍然允许。风险分档中的问题在 `flow-04` 与 `flow-09` MUST 只写入交付报告，MUST NOT 把修改交回 `tdd`，也 MUST NOT 要求这两条亲自跑局部快测。

#### Scenario: WR-22-S01 壳升级的发现不追加切片

- **WHEN** `flow-04` 点名 `code-review` 与 `framework-rules.md` 并得出发现
- **THEN** 发现只写入交付报告，不往 `tasks.md` 追加切片，入口仍是评审受管 diff，人工改动冲突时停止

#### Scenario: WR-22-S02 差距评审的发现不追加切片

- **WHEN** `flow-09` 在规格已批准且找得到 change 之后点名 `code-review` 与 `framework-rules.md` 并得出发现
- **THEN** 发现只写入交付报告，不往 `tasks.md` 追加切片

#### Scenario: WR-22-S03 找不到 change 时仍无可用规格

- **WHEN** `flow-09` 找不到 change
- **THEN** 路由报告无可用规格，并且不创建切片来代替规格

#### Scenario: WR-22-S04 改编层不再提供任务清单记录位置

- **WHEN** 读取 `code-review` 的 `framework-rules.md` 中原先允许把 Minor 发现记入 change task list 的句子
- **THEN** 该句改为发现只写入交付报告，不往 `tasks.md` 追加切片

#### Scenario: WR-22-S05 壳升级与差距评审不把风险问题交回实现

- **WHEN** `flow-04` 或 `flow-09` 在风险分档中得出问题
- **THEN** 问题只写入交付报告，不把修改交回 `tdd`，不要求亲自跑局部快测，入口句和技能点名保持不变


### Requirement: WR-23 flow-02 的评审按风险分档并跑一次局部快测

系统 SHALL 在 `flow-02` 点名 `code-review` 时按改动风险决定要不要独立只读上下文。纯界面、文案、辅助脚本，且没碰到高风险目录时，系统 MUST 走轻量核对，不要求独立只读上下文。并发、数据格式与迁移、不可逆删除、鉴权、对外契约、打包发布，以及仓库已写明的高风险或禁改目录，系统 MUST 才要求独立只读上下文。系统 MUST NOT 为此新造一份目录名册。没有已授权的只读子代理时，报告 MUST 标明自审。系统 MUST 对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。缺陷修复 MUST 再核对改动是否在坏数据第一次产生的位置。发现 MUST 写入交付报告，MUST NOT 往 `tasks.md` 追加切片。要改源码 MUST 回到 `tdd`。`code-review` MUST 亲自跑一次与本次改动相关的局部快测。全量、端到端和打包 MUST 仍只在 `verification-before-completion` 用来声称验证通过。局部快测通过 MUST NOT 代替那一步。风险分档的句子若写在 `code-review` 的 `framework-rules.md`，系统 MUST 只追加句子，MUST NOT 把评审改回改业务源码。`flow-04` 与 `flow-09` MUST 只把这些问题写入报告，MUST NOT 把修改交回 `tdd`，入口 MUST 保持不变，并且 MUST NOT 因这句去跑局部快测。

#### Scenario: WR-23-S01 轻量改动不要求独立只读上下文

- **WHEN** `flow-02` 的 `code-review` 看到的改动是纯界面、文案或辅助脚本，且没碰到高风险目录，也没碰到仓库已写明的禁改目录
- **THEN** 评审走轻量核对，不要求独立只读上下文，发现仍写入交付报告

#### Scenario: WR-23-S02 高风险改动才要求独立只读上下文

- **WHEN** `flow-02` 的改动涉及并发、数据格式与迁移、不可逆删除、鉴权、对外契约、打包发布，或仓库已写明的高风险或禁改目录
- **THEN** 评审要求独立只读上下文；没有已授权的只读子代理时，报告标明自审

#### Scenario: WR-23-S03 评审对照活动 change 并且缺陷看首次产生处

- **WHEN** `flow-02` 的 `code-review` 面对一个活动 change，且本次工作是缺陷修复
- **THEN** 评审核对允许修改的路径、本期不做、方案点名必须复用的代码，并核对改动是否在坏数据第一次产生的位置；要改源码回到 `tdd`，不往 `tasks.md` 追加切片

#### Scenario: WR-23-S04 一次局部快测不能声称验证通过

- **WHEN** `flow-02` 的 `code-review` 已亲自跑过与本次改动相关的局部快测并且通过
- **THEN** 这次通过不代替 `verification-before-completion`，声称验证通过仍只使用那一步的全量、端到端和打包
### Requirement: WR-24 flow-02 的实现检查节奏与收尾前只读事实

系统 SHALL 在 `flow-02` 点名 `tdd` 时保留切片自己的一次 RED 失败测试。写这一轮生产代码时，额外检查 MUST 只跑编译、类型检查这类秒级检查。这一轮改动写完后，系统 MUST 跑关联的局部快测；失败后 MUST 修并重跑同一条。全量、端到端和打包 MUST 仍留在 `verification-before-completion`，MUST NOT 在 `tdd` 这一步用来声称验证通过。`tdd` 的 `discipline.md` 若需要与这句一致，系统 MUST 只在已有的 framework addition 追加句子，MUST NOT 重写 RED 到 GREEN 的循环。进入 `finishing-a-development-branch` 之前，系统 MUST 先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。没有独立提交或工作区不干净的，系统 MUST NOT 标成可清理。推送、合并、删除和清理 MUST 仍等用户当次选择。卫生清单与这份只读事实 MUST NOT 执行 `git worktree remove`。

#### Scenario: WR-24-S01 一轮写完后重跑同一条局部快测

- **WHEN** `flow-02` 的 `tdd` 写完这一轮改动，关联的局部快测失败
- **THEN** 实现者修复后重跑同一条局部快测，并且不把全量、端到端或打包提前用来声称验证通过

#### Scenario: WR-24-S02 不干净的工作树不标成可清理

- **WHEN** `flow-02` 准备进入 `finishing-a-development-branch`，某条分支没有独立提交，或某个工作树有未提交改动
- **THEN** 只读事实写明该分支或工作树的位置、相对主干是否已推送、是否已进入主干、是否有未提交改动，并且不把它标成可清理；推送、合并、删除和清理仍等用户当次选择
### Requirement: WR-25 成员技能原文服从活动路由

系统 SHALL 让会带走会话的成员技能原文服从活动 flow 已经写明的下一项，而不是只在路由正文里再重复一句。现有路由口径保持不变：`flow-02` 的切片正文仍只由 `to-tickets` 写，源码仍只由 `tdd` 写；`flow-04`、`flow-08`、`flow-09` 的入口句保持不变。

`diagnosing-bugs` 的技能原文 MUST 默认不改码。Phase 5 MUST NOT 应用修复，MUST NOT 写回归测试，也 MUST NOT 写生产代码。本阶段 MUST NOT 成为第二个实现器。技能中「有明确理由可跳过阶段」可以保留，但 Phase 5 MUST NOT 再是默认的改码步骤。根因之后的回归测试和修复 MUST 只在活动路由把 `tdd` 写成下一项时由 `tdd` 做。`flow-01` 与 `flow-14` 不把 `tdd` 写成下一项，所以这两条读完诊断就停。同目录 `discipline.md` 在查完根因后 MUST NOT 把「现在写代码」或「先写测试再修复」写成下一步。

`code-review` 的 `framework-rules.md` MUST NOT 授权评审改业务源码，也 MUST NOT 授权往 `tasks.md` 追加切片。发现 MUST 写入交付报告。活动路由把 `tdd` 写成下一项时，修改回到 `tdd`。`flow-04` 与 `flow-09` 没有这句，评审到报告为止。Minor 发现仍只写入交付报告，不往 `tasks.md` 追加切片。阅读已有 `tasks.md` 以核对切片 MUST 仍然允许。

`brainstorming` 的下一项 MUST 只由活动中的 flow 正文宣布。`flow-02` 宣布进入规格时下一项只点名最小账本的新建，然后再 `to-tickets`。`flow-08` 已宣布停在设计对话、不创建账本 change、不把最小账本或 `to-tickets` 当作下一项，这句优先，不能被「改行为、接口或验收就进入规格 / to-tickets」盖过。上游 `SKILL.md` 架构路径第 6–9 步把进入规格和 `to-tickets` 写成收尾时，该收尾不是下一项，除非活动 flow 点名它们。

#### Scenario: WR-25-S01 诊断技能默认不改码

- **WHEN** 读取 `diagnosing-bugs` 的 Phase 5 与同目录 `discipline.md`
- **THEN** 原文不应用修复，也不写生产代码；查完根因后不把「现在写代码」或「先写测试再修复」写成下一步；回归测试和修复只在活动路由把 `tdd` 写成下一项时由 `tdd` 做；`flow-01` 与 `flow-14` 读完诊断就停

#### Scenario: WR-25-S02 评审不改业务源码

- **WHEN** 读取 `code-review` 的 `framework-rules.md` 中重要发现的闭合句
- **THEN** 评审不改业务源码，不往 `tasks.md` 追加切片，发现写入交付报告；活动路由把 `tdd` 写成下一项时修改回到 `tdd`；`flow-04` 与 `flow-09` 没有这句，评审到报告为止；Minor 句仍只写入交付报告

#### Scenario: WR-25-S03 brainstorming 收尾服从活动 flow

- **WHEN** 读取 `brainstorming` 的 `framework-rules.md`，且活动 flow 为 `flow-08`
- **THEN** 下一项只由活动中的 flow 正文宣布；`flow-08` 停在设计对话、不创建账本 change、不把最小账本或 `to-tickets` 当作下一项，这句优先；上游架构路径收尾不是下一项，除非活动 flow 点名它们

#### Scenario: WR-25-S04 flow-02 的规格落点仍在

- **WHEN** 活动 flow 为 `flow-02`，且它宣布进入规格
- **THEN** 下一项只点名最小账本的新建，然后再 `to-tickets`；切片正文仍只由 `to-tickets` 写，源码仍只由 `tdd` 写
### Requirement: WR-30 根因要解释为什么以前不出现

`diagnosing-bugs` 的根因陈述 MUST 同时写出因果链和代码位置，并且 MUST 能解释全部现象，包括为什么以前不出现、为什么只在某些输入或环境下出现。查过历史时 MUST 写引入提交的短哈希；没查历史时 MUST 写未验证，MUST NOT 凭提交说明下结论。该技能 MUST NOT 因此写回归测试，也 MUST NOT 改生产代码。修复 MUST 仍只在活动路由把 `tdd` 写成下一项时由 `tdd` 做。这句 MUST 出现在 `skill/matt-pocock/diagnosing-bugs/SKILL.md` 的 Phase 5，以及同目录 `discipline.md`。

#### Scenario: WR-30-S01 根因陈述解释以前不出现

- **WHEN** 读取 `diagnosing-bugs` 的 Phase 5 与同目录 `discipline.md`
- **THEN** 两处都要求根因陈述包含因果链、代码位置、为什么以前不出现、为什么只在某些输入或环境下出现；查过历史写引入提交的短哈希，没查写未验证，并且不凭提交说明下结论；Phase 5 仍不写回归测试，也不改生产代码
### Requirement: WR-31 二分放在临时 worktree

提交多、范围看不出时，`diagnosing-bugs` MUST 用 `git worktree add --detach` 在临时目录里 `git bisect run`。复现材料还没提交的，MUST 用新文件名拷进去。结束时 MUST 只 `git worktree remove` 这个临时目录。当前分支、工作区和暂存区 MUST 保持不动。构建失败的版本 MUST 用退出码 125 跳过。新 worktree 要装依赖或联网时 MUST 先问。这句 MUST 出现在 `skill/matt-pocock/diagnosing-bugs/SKILL.md` 与同目录 `discipline.md`。`flow-02` 的卫生清单 MUST 仍不执行 `git worktree remove`。进入 `finishing-a-development-branch` 之前的只读事实 MUST 仍不执行 `git worktree remove`。本技能 MUST NOT 改生产代码。

#### Scenario: WR-31-S01 二分不碰当前工作区

- **WHEN** 读取 `diagnosing-bugs` 的二分句，以及 `flow-02` 的卫生清单和进入 finishing 之前的只读事实
- **THEN** 二分使用临时目录里的 `git worktree add --detach` 与 `git bisect run`，结束只移除该临时目录，当前分支、工作区和暂存区不动，构建失败用退出码 125 跳过，装依赖或联网前先问；卫生清单和收尾前的只读事实仍不执行 `git worktree remove`
### Requirement: WR-32 这些动作不算修复

说不清坏值从哪来，就在报错处加空值判断、try/catch、重试、sleep 或加大超时；只对报告的那一个输入写特判；放宽、跳过或删除失败测试；一次改好几处却说不清是哪一处起作用。这些动作 MUST NOT 算作修好。兜底如果还要，MUST 单独写明，MUST NOT 把它当成根因修复。入口校验如果就是坏数据第一次产生的地方，空值判断 MUST 仍然算修复。这句 MUST 写在 `skill/matt-pocock/tdd/discipline.md` 写修复时的判定，以及 `skill/matt-pocock/code-review/framework-rules.md` 已有「是否改在坏数据第一次产生的位置」旁边。`diagnosing-bugs` 的 `discipline.md` 已有「报错消失但没解释原因不算修复」的英文原句时，MUST 只补这份否定清单，MUST NOT 重写那句，并且 MUST 仍不改产品代码。

#### Scenario: WR-32-S01 兜底和特判不算根因修复

- **WHEN** 读取 `tdd` 的 `discipline.md`、`code-review` 的 `framework-rules.md`，以及 `diagnosing-bugs` 的 `discipline.md`
- **THEN** 三处都把空值判断、try/catch、重试、sleep、加大超时、单输入特判、放宽或删除失败测试、以及说不清哪一处起作用的多处修改排除在修好之外；兜底单独写明；入口处的空值判断仍然算修复；诊断纪律的英文原句保持不变，诊断仍不改产品代码
### Requirement: WR-33 规格里写成已经有的路径先核对

最小账本新建或修订并写出 design 时，proposal 或 design 里写成已经有的文件路径、可复用符号和测试命令，MUST 在落盘前于仓库里核对。对不上时 MUST 改这句或标成待确认。将要新建的文件 MUST NOT 被要求事先存在。MUST NOT 另写 `docs/` 规格，也 MUST NOT 另建任务契约。核对通过 MUST NOT 等于 Requirement 已被认可。新建和修订没有单独的技能文件。核对句 MUST 写在 `flow-02` 点名最小账本新建或修订并写出 design 的句子上，包括新行为、下一项和既有规格修复三处。MUST NOT 把这句只写进会被下次导入覆盖的 `SKILL.md` 而路由句没有同样的约束。

#### Scenario: WR-33-S01 路由句保住路径核对

- **WHEN** 读取渲染后的 `flow-02` 里点名最小账本新建或修订并写出 design 的句子
- **THEN** 新行为、下一项和既有规格修复三处都要求落盘前核对已经有的文件路径、可复用符号和测试命令，对不上就改这句或标成待确认，将要新建的文件不要求事先存在，不另写 `docs/` 规格，不另建任务契约，并且核对通过不等于 Requirement 已被认可
### Requirement: WR-34 别人的结论对不上就不往下传

测试被删除、skip 或放宽 MUST NOT 当成通过。对方说基线本来就失败时，MUST 在主干上跑同一条命令，MUST NOT 为了证明无关而 stash 或 reset 当前改动。`verification-before-completion` 已有的不信外部自报句子 MUST 保持原样，MUST NOT 再写一句重复它。这些新句子 MUST 写在 `skill/superpowers/verification-before-completion/SKILL.md`。独立只读上下文返回的每条问题，MUST 回读对应代码后才写入交付报告；读不出依据的 MUST 标成待确认或剔除，MUST NOT 交给 `tdd`。审完 MUST 看到 `git status` 没有变化。只 mock 自证、没有业务断言、靠固定长 sleep 的测试，MUST 同样只记进报告。自审 MUST 标明自审。`flow-04` 与 `flow-09` MUST 仍只写报告，MUST NOT 把修改交回 `tdd`，这两条路由的入口 MUST NOT 改。主干对照 MUST NOT 用来声称全量验证已过。评审侧的新句子 MUST 写在 `skill/matt-pocock/code-review/framework-rules.md`。

#### Scenario: WR-34-S01 对不上的结论停在报告

- **WHEN** 读取 `verification-before-completion` 的 `SKILL.md` 与 `code-review` 的 `framework-rules.md`
- **THEN** 删除、skip 或放宽的测试不能当成通过；基线声称失败时在主干上跑同一条命令，并且不为了证明无关而 stash 或 reset；已有的不信外部自报句子仍在且不重复；独立只读上下文的问题回读对应代码后才写入报告，读不出依据的标待确认或剔除并且不交给 `tdd`；审完 `git status` 没有变化；只 mock 自证、没有业务断言或靠固定长 sleep 的测试只记进报告；自审标明自审；`flow-04` 与 `flow-09` 仍只写报告；主干对照不能用来声称全量验证已过
### Requirement: WR-35 收尾前的只读事实再补判断

`flow-02` 进入 `finishing-a-development-branch` 之前的已有只读事实 MUST 保留，并 MUST 追加判断，且这一步 MUST NOT 清理。对还没进主干、且要用户决定或仍在进行的分支，MUST 读改动最多的一两个文件，用一句人话写改了什么，并给一条建议和理由。建议合并前 MUST 用 `git merge-tree --write-tree --name-only` 看冲突文件，这条命令 MUST NOT 改分支，也 MUST NOT 改工作目录。云端分支已删除 MUST NOT 单独当成可清理。只看是不是主干祖先 MUST 被写成会漏掉 squash，也会把还没提交的新分支误判成已合入。squash 或 rebase 之后整体补丁已在主干且工作区干净时，MUST 可以标成可清理候选。推送、合并、删除 MUST 仍等用户当次选择。读不到 PR 时 MUST NOT 猜。MUST NOT 新做看板脚本。这句 MUST 同时出现在新行为与下一项两处已有只读事实之后。`flow-02` 正文 MUST 先改 `tools/framework_core/workflows/combinations.json` 再渲染，MUST NOT 手改出漂移。

#### Scenario: WR-35-S01 只读事实补上判断并且不清理

- **WHEN** 读取 `flow-02` 新行为与下一项里进入 `finishing-a-development-branch` 之前的只读事实
- **THEN** 两处都保留原有的分支与工作树事实，并要求对未进主干且待决定或仍在进行的分支读改动最多的一两个文件、写一句人话和一条带理由的建议；合并前用 `git merge-tree --write-tree --name-only` 看冲突文件且该命令不改分支、不改工作目录；云端分支已删除不能单独当成可清理；只看主干祖先会漏掉 squash，也会误判未提交的新分支；squash 或 rebase 之后整体补丁已在主干且工作区干净可以标成可清理候选；推送、合并、删除仍等用户当次选择；读不到 PR 就不要猜；不新做看板脚本；仍不执行 `git worktree remove`
### Requirement: WR-36 同一决定只剩活动 flow 的一个下一步

系统 SHALL 只改 `skill/` 这一处共享文本，使下面 12 个决定各自只剩活动 flow 已经写死的那一个下一步。`skill/` 由已登记的 13 个宿主共用。系统 MUST NOT 把成员技能复制到宿主发现目录。系统 MUST NOT 改 `skill/flows/flow-01/SKILL.md`、`skill/flows/flow-02/SKILL.md`、`skill/flows/flow-08/SKILL.md`、`skill/flows/flow-14/SKILL.md`、`tools/framework_core/workflows/combinations.json` 或 `docs/framework/development-workflow.md`。系统 MUST NOT 修改 `<!-- AGENT_PERSONA_START -->` 与 `<!-- AGENT_PERSONA_END -->` 之间的字节，也 MUST NOT 修改 `FRAMEWORK_ENTRY` 托管段。

同一句在流程图、示例或后文里再次作为指令出现时，系统 MUST 一起改。系统 MUST NOT 把其余英文方法正文译成中文。命令、技能 ID、schema 字段、Requirement ID 与 `TASK_VERIFIED` MUST 保持原文。

`tdd` 的 `discipline.md` 在这一轮变绿时 MUST 只看刚写的那条测试，以及这轮结束后的关联局部快测。全量、端到端和打包 MUST 留到 `verification-before-completion`。`:52–:57` 的 `RED` / `VERIFY` / `GREEN` / `REPEAT` 四行 MUST 保持不动。`:71` 的 “fix the code, not the test” MUST 保持不动。

`diagnosing-bugs` 的 `SKILL.md` 记下症状的目的从句 MUST 改为：记下症状是为了后面核对根因能不能解释同一现象。本技能 MUST NOT 因此应用修复，也 MUST NOT 把循环跑绿。Phase 1–4、Phase 5 与 Phase 6 MUST 保持不动。`:61` 的 “green once fixed” MUST 保持不动。

`diagnosing-bugs` 的 `discipline.md` MUST 在根因前后都不改生产代码，并且 MUST NOT 存在「先试三次修复」。三次失败若发生在 `tdd` 里，MUST 由 `tdd` 在活动 flow 把 `tdd` 写成下一项之后处理。`flow-01` 与 `flow-14` MUST 仍不把 `tdd` 写成下一项。铁律 “NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST” MUST 保持不动。环境故障仍是 `INFRA_ERROR` 的句子 MUST 保持不动。

同一份 `discipline.md` 的根因陈述 MUST 点明失败落在内容、取用、验证、流程还是方法。本技能 MUST NOT 因此新建概念页，也 MUST NOT 改 flow 契约。概念页和问题页 MUST 仍走 `flow-02` 的知识步骤。

`brainstorming` 的 `SKILL.md` 在有界清单第 5 步旁边 MUST 写明：批准之后收尾指向活动 flow；要改行为、接口或验收就等 flow 进入规格；探针停在建议；本技能不按有界路径直接写实现。这句 MUST NOT 只留在 `framework-rules.md`。`brainstorming` 的 `framework-rules.md` MUST 保持不动。架构路径里已经指向活动 flow 的句子 MUST 保持不动。每个子项目 MUST 只单独做一轮设计对话，结束时指向当时活动 flow 的下一项。本技能 MUST NOT 替子项目启动 spec、plan 或 implementation。`flow-08` MUST 仍不创建账本 change。

`tdd` 的 `SKILL.md` 与 `discipline.md` 里「两句都对」的并立 MUST 改为一个下一步：红到绿不夹带设计级重构；当前任务里的重复、命名和辅助函数仍在本技能的整理步做完；改 seam、模块职责或接口放到评审里讨论；真要改源码，回到 `tdd`。`:80–:86` 已经写明的范围清单 MUST 保持不动。

`code-review` 的 `SKILL.md` MUST 把规格写成活动账本 change。找不到时 MUST 在报告里写无可用规格。系统 MUST NOT 要求运行 `setup-matt-pocock-skills`，也 MUST NOT 把 `docs/`、`specs/` 或 `.scratch/` 写成规格来源。两轴对照和气味基线 MUST 保持不动。气味清单里的 “how to fix” MUST 仍只是发现标签。

`code-review` 的 `SKILL.md` 与 `framework-rules.md` 里「每次都派两个并行子代理」的指令 MUST 改为：低风险不派独立上下文；高风险只在已有授权的只读子代理时派；没有时报告标明自审。评审 MUST NOT 改业务源码。`framework-rules.md` 里除这句以外的「不改源码」和后半报告格式 MUST 保持不动。

`subagent-driven-development` 的 `SKILL.md` MUST 写明被委派者仍用 `tdd`，实现者不提交，不派上游任务评审，评审用 `code-review`。本技能 MUST NOT 把 `finishing-a-development-branch` 写成自己的下一项。`task-reviewer-prompt` MUST NOT 再作为要执行的指令出现在该 `SKILL.md`。委派时机、新鲜子代理，以及控制器不自己改发现的方法句 MUST 保持不动。同目录 `framework-rules.md` MUST 保持不动。

`to-tickets` 的 `SKILL.md` MUST 只把切片正文写入当前 change 的 `tasks.md`。系统 MUST NOT 写 `.scratch`，MUST NOT 要求安装命令，也 MUST NOT 发到外部 tracker。垂直切片和阻塞边的切法 MUST 保持不动。`plan-format.md` 的 Execution handoff MUST NOT 再提供子代理执行或当轮执行的选择，也 MUST NOT 在这里把 `- [ ]` 改成 `- [x]`。勾选 MUST 仍等该切片 `TASK_VERIFIED`。下一项 MUST 由活动 flow 宣布。切片字段和自检 MUST 保持不动。

#### Scenario: WR-36-S01 变绿只看刚写的测试和局部快测

- **WHEN** 读取 `skill/matt-pocock/tdd/discipline.md` 的变绿句和完成清单
- **THEN** 这一轮变绿只看刚写的那条测试，以及这轮结束后的关联局部快测；全量、端到端和打包留到 `verification-before-completion`；“The test passes, the other tests still pass” 与 “All tests pass” 不再作为指令出现；红绿循环四行仍在

#### Scenario: WR-36-S02 诊断记下症状是为了核对根因

- **WHEN** 读取 `skill/matt-pocock/diagnosing-bugs/SKILL.md` 记下症状的那一句，以及 Phase 5 与 Phase 6
- **THEN** 目的从句是为了后面核对根因能不能解释同一现象；本技能不应用修复，也不把循环跑绿；Phase 5 与 Phase 6 的停点原文仍在

#### Scenario: WR-36-S03 诊断技能不试三次修复

- **WHEN** 读取 `skill/matt-pocock/diagnosing-bugs/discipline.md` 里提出修复、三次失败后停止、以及 “A fix that works” 的句子
- **THEN** 本技能在根因前后都不改生产代码；不存在「先试三次修复」；铁律 “NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST” 仍在；环境故障仍是 `INFRA_ERROR`

#### Scenario: WR-36-S04 根因分层不新建概念页

- **WHEN** 读取 `skill/matt-pocock/diagnosing-bugs/discipline.md` 的失败分层，包括 “The layer decides what you write down next”
- **THEN** 根因陈述点明失败落在内容、取用、验证、流程还是方法；本技能不因此新建概念页，也不改 flow 契约；概念页和问题页仍走 `flow-02` 的知识步骤

#### Scenario: WR-36-S05 有界批准后不直接实现

- **WHEN** 读取 `skill/superpowers/brainstorming/SKILL.md` 的有界清单第 5 步、图终点和 “Bounded: after approval”
- **THEN** 批准之后收尾指向活动 flow；要改行为、接口或验收就等 flow 进入规格；探针停在建议；本技能不按有界路径直接写实现；“Implement via normal workflow” 不再作为指令出现；架构路径里已经指向活动 flow 的句子仍在；`framework-rules.md` 未被本 requirement 改写

#### Scenario: WR-36-S06 子项目不自启实现循环

- **WHEN** 读取 `skill/superpowers/brainstorming/SKILL.md` 里拆开大需求的那一句，并读取 `flow-08`
- **THEN** 每个子项目单独做一轮设计对话，结束时指向当时活动 flow 的下一项；本技能不替它启动 spec、plan、implementation；`flow-08` 仍不创建账本 change

#### Scenario: WR-36-S07 窄整理留在实现步

- **WHEN** 读取 `skill/matt-pocock/tdd/SKILL.md` 的整理句和 `discipline.md` 里 “Both are true” 的段落
- **THEN** 红到绿不夹带设计级重构；当前任务里的重复、命名和辅助函数仍在本技能的整理步做完；改 seam、模块职责或接口放到评审里讨论；真要改源码，回到 `tdd`；`:80–:86` 的范围清单仍在

#### Scenario: WR-36-S08 规格就是活动 change

- **WHEN** 读取 `skill/matt-pocock/code-review/SKILL.md` 里寻找规格的句子
- **THEN** 规格就是活动账本 change；找不到就在报告里写无可用规格；不要求运行 `setup-matt-pocock-skills`；不把 `docs/`、`specs/` 或 `.scratch/` 写成规格来源；两轴对照和气味基线仍在

#### Scenario: WR-36-S09 低风险不派两个子代理

- **WHEN** 读取 `skill/matt-pocock/code-review/SKILL.md` 的并行子代理指令，以及 `framework-rules.md` 里 “runs Standards and Spec as parallel sub-agents” 的句子
- **THEN** 低风险不派独立上下文；高风险只在已有授权的只读子代理时派；没有时报告标明自审；评审不改业务源码；“Issue both sub-agent calls” 不再作为指令出现；气味清单的 “how to fix” 仍只是发现标签

#### Scenario: WR-36-S10 实现者不提交也不派任务评审

- **WHEN** 读取 `skill/superpowers/subagent-driven-development/SKILL.md` 里实现者提交、派任务评审和结束技能的句子
- **THEN** 被委派者仍用 `tdd`；实现者不提交；不派上游任务评审，评审用 `code-review`；本技能不把 `finishing-a-development-branch` 写成下一项；`task-reviewer-prompt` 不再作为指令出现；新鲜子代理和控制器不自己改发现的方法句仍在

#### Scenario: WR-36-S11 切片只写入当前 change

- **WHEN** 读取 `skill/matt-pocock/to-tickets/SKILL.md` 的发布步骤
- **THEN** 切片正文只写入当前 change 的 `tasks.md`；不写 `.scratch`，不要求安装命令，不发到外部 tracker；垂直切片和阻塞边的切法仍在

#### Scenario: WR-36-S12 Execution handoff 不选择执行方式

- **WHEN** 读取 `skill/matt-pocock/to-tickets/plan-format.md` 的 Execution handoff
- **THEN** 不再提供子代理执行或当轮执行的选择，也不在这里把 `- [ ]` 改成 `- [x]`；勾选仍等该切片 `TASK_VERIFIED`；下一项由活动 flow 宣布；切片字段和自检仍在

#### Scenario: WR-36-S13 路由测试锁改到新的唯一下一步

- **WHEN** 实现本 requirement 后读取 `tests/test_flow_routers.py` 的 `test_flow_02_tdd_keeps_one_red_and_limits_the_round`
- **THEN** 原先锁着 “The test passes, the other tests still pass” 的断言改为这一轮变绿的唯一下一步；同函数里红绿循环四行的断言仍在；`setup-matt-pocock-skills`、`Issue both sub-agent calls`、`Implement via normal workflow`、`All tests pass` 与 `task-reviewer-prompt` 不再作为上述决定句里的指令出现

#### Scenario: WR-36-S14 活动 flow 与三个未归档 change 不动

- **WHEN** 核对本 requirement 允许修改的路径
- **THEN** `flow-01`、`flow-02`、`flow-08`、`flow-14`、`combinations.json` 与 `development-workflow.md` 不因本 requirement 改写；`bind-skill-endings-to-active-flow`、`absorb-five-flow-02-practices` 与 `bind-six-cause-and-claim-checks` 三个目录不改，它们的任务不被勾选
### Requirement: WR-37 OpenSpec 套件退出必经路径，规格账本改为最小账本

系统 SHALL 让 OpenSpec 套件退出必经路径。规格账本 MUST 改为最小账本，目录名是 `ledger/`。活动 change MUST 放在 `ledger/changes/<name>/`，主规格 MUST 放在 `ledger/specs/<capability>/spec.md`，归档 MUST 放在 `ledger/archive/`。活动 change MUST 能放下 `proposal.md`、`design.md`、`specs/<capability>/spec.md`、`tasks.md`，以及回执留下之后的 `knowledge-receipt.json`。

四次操作 MUST 是：新建 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`；修订这三份里已经存在的文件；把已认可的 delta 写入主规格；回执留下之后把 change 目录移动到归档。系统 MUST NOT 为这四次操作配备 CLI、status/instructions 产物图、store 或 generatedBy 技能，也 MUST NOT 在 `docs/` 再放一套规格。

活动 flow 在每个决定点 MUST 只写一个下一步。新建、修订、同步、移动 MUST 由活动 flow 点名其中一步。系统 MUST NOT 把这四步同时写成下一项。

`flow-02` 进入规格时，下一项 MUST 只点名新建。修订已有提案、delta spec 或 design 时，下一项 MUST 只点名修订。隔离或同一委派条件走完、准备修改业务源码之前，下一项 MUST 是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`。装载 MUST NOT 再是一份技能。`design.md` 不存在时，读取 MUST 按缺文件结束，MUST NOT 因此改走 CLI。用户选定集成方式后，下一项 MUST 只点名把已认可的 delta 写入主规格。回执留下之后，下一项 MUST 只点名移动目录。

`flow-08` MUST NOT 创建账本 change，也 MUST NOT 把最小账本或 `to-tickets` 写成下一项。`flow-01` 与 `flow-14` 的失败路径 MUST 仍停在红信号、最小复现和根因，MUST NOT 写修复，也 MUST NOT 把最小账本或 `tdd` 写成下一项。

`tasks.md` 的切片正文 MUST 仍只由 `to-tickets` 写入。`- [ ]` 改成 `- [x]` MUST 仍等该切片 `TASK_VERIFIED`，并且 MUST 由 `tdd` 那一步完成。回执 MUST 仍由 `llm-wiki` 写入活动 change 的 `knowledge-receipt.json`。需求页的 `source_path` MUST 指向 `ledger/specs/<capability>/spec.md`。

完成检查 MUST 扫描 `ledger/changes` 下的活动 change，MUST NOT 再扫描 `openspec/changes`。任务尚未全部勾选时，完成检查 MUST NOT 要求 `knowledge-receipt.json`。任务全部勾选、主规格已写入 `ledger/specs/`、回执合格、目录已进入 `ledger/archive/` 时，该 change MUST 算完成。

删除 `skill/openspec` 与 `openspec/` MUST 发生在将留下的主规格句子已经进入 `ledger/specs/` 之后。本 Requirement MUST NOT 重写 `WR-23` 至 `WR-36` 的正文。

#### Scenario: WR-37-S01 flow-02 新建只点名新建

- **WHEN** 活动 flow 是 `flow-02`，设计已被批准，并且要改行为、接口或验收
- **THEN** 下一项只点名最小账本的新建，写入 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`；修订、同步和移动不同时成为下一项

#### Scenario: WR-37-S02 flow-02 修订只点名修订

- **WHEN** 活动 flow 是 `flow-02`，并且要改活动 change 里已经存在的 `proposal.md`、delta spec 或 `design.md`
- **THEN** 下一项只点名修订这三份里已经存在的文件；新建、同步和移动不同时成为下一项

#### Scenario: WR-37-S03 flow-02 装载只读四份文件

- **WHEN** 活动 flow 是 `flow-02`，切片已被批准，隔离或同一委派条件已经走完，并且准备修改业务源码
- **THEN** 下一项是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`；`design.md` 缺失时按缺文件读完；新建、修订、同步和移动不同时成为下一项，也不再跑 status 或 instructions

#### Scenario: WR-37-S04 flow-02 同步只写入主规格

- **WHEN** 活动 flow 是 `flow-02`，并且用户已经选定集成方式
- **THEN** 下一项只点名把已认可的 delta 写入 `ledger/specs/`；新建、修订和移动目录不同时成为下一项

#### Scenario: WR-37-S05 flow-02 归档只在回执留下之后移动目录

- **WHEN** 活动 flow 是 `flow-02`，主规格已经写入 `ledger/specs/`，并且活动 change 里已经留下 `knowledge-receipt.json`
- **THEN** 下一项只点名把该 change 目录移动到 `ledger/archive/`；新建、修订和同步不同时成为下一项

#### Scenario: WR-37-S06 flow-08 不创建账本 change

- **WHEN** 活动 flow 是 `flow-08`
- **THEN** 停在设计对话，不创建 `ledger/changes` 下的 change，也不把最小账本或 `to-tickets` 写成下一项

#### Scenario: WR-37-S07 flow-01 与 flow-14 的失败停点保持

- **WHEN** 活动 flow 是 `flow-01` 或 `flow-14`，并且诊断失败
- **THEN** 仍停在红信号、最小复现和根因，不写修复，也不把最小账本或 `tdd` 写成下一项

#### Scenario: WR-37-S08 tasks.md 的作者与勾选时机不变

- **WHEN** 要写入切片正文，或要把对应任务从 `- [ ]` 改成 `- [x]`
- **THEN** 切片正文仍只由 `to-tickets` 写入；勾选仍等该切片 `TASK_VERIFIED`，并由 `tdd` 那一步完成

#### Scenario: WR-37-S09 回执门扫描新目录

- **WHEN** 完成检查查看活动 change
- **THEN** 扫描 `ledger/changes` 下的该目录，不扫描 `openspec/changes`；任务尚未全部勾选时不要求 `knowledge-receipt.json`；任务全部勾选、主规格已在 `ledger/specs/`、回执合格、目录已进入 `ledger/archive/` 时，该 change 算完成

#### Scenario: WR-37-S10 删除套件发生在主规格句子进入新目录之后

- **WHEN** 将要删除 `skill/openspec` 或 `openspec/`
- **THEN** 将留下的主规格句子已经写在 `ledger/specs/` 的对应 `spec.md` 里

#### Scenario: WR-37-S11 实施开始前四份近期 delta 已并入且 WR-23 只剩一条

- **WHEN** 开始实施本变更
- **THEN** `absorb-five-flow-02-practices`、`bind-skill-endings-to-active-flow`、`bind-six-cause-and-claim-checks` 与 `align-one-next-step-per-decision` 的 delta 已并入将留下的主规格，且 `WR-23` 只剩一条定义

### Requirement: WR-38 方案讨论环节

系统 SHALL 在 `flow-02` 正文里提供一个名为「方案讨论」的环节，并让它成为全新需求、已有工程的新需求与逆向观察交接之后进入规格之前的环节。系统 MUST NOT 为它新增第十六条路由，也 MUST NOT 把它做成第五条可自动选中的路径；`flow-01` MUST NOT 承担方案讨论。

该环节 MUST 同时点名 `brainstorming` 与其 `framework-rules.md`、`codebase-design`、`domain-modeling` 与其 `framework-rules.md`。WR-07 中 `flow-03` 的「两条不得同时作为同一次触发的必读」只约束 `flow-03` 的触发，MUST NOT 被读成禁止本环节同时点名这三者。

该环节 MUST 遵守 `discovery-questioning`：一条线索一次只问一个问题并优先给多选；互相独立的开放决策一次问完并各附推荐；需要环境事实的由 Agent 自查，MUST NOT 把查证转给用户。

该环节 MUST 把讨论结论写入 `docs/project/design-input.md`，且该文件 MUST 含「## 已确认决策」与「## 未决项」两节。Agent MUST NOT 在用户确认前把未决项写成已确认决策。未决项非空时 MUST NOT 进入规格，也 MUST NOT 记录设计批准。用户明确批准后 MUST 由 Agent 计算该文件的 SHA256 并用 `framework accept-docs --approve design=SHA256` 记录；用户 MUST NOT 计算哈希。

该环节 MUST NOT 写实现步骤，MUST NOT 创建 `tasks.md`，MUST NOT 创建账本 change，包括未批准的 change。批准记录之后，下一项才进入规格。

`NEEDS_DESIGN_APPROVAL` MUST 只由该环节产生：初始化 MUST NOT 因缺少设计批准而产生它。`framework flow --request` 的 check 在缺可核验批准时仍返回 `NEEDS_DESIGN_APPROVAL`，这一既有门禁不变。

#### Scenario: WR-38-S01 三种来源都进方案讨论

- **WHEN** 全新需求初始化完成、已有工程提出新需求，或逆向观察交接结束
- **THEN** 下一项是 `flow-02` 的方案讨论环节，而不是直接进入规格或实现

#### Scenario: WR-38-S02 三者同时点名

- **WHEN** 读取渲染后的 `flow-02` 的方案讨论一节
- **THEN** 它同时点名 `brainstorming` 与 `framework-rules.md`、`codebase-design`、`domain-modeling` 与 `framework-rules.md`

#### Scenario: WR-38-S03 未决项非空不进入规格

- **WHEN** `docs/project/design-input.md` 的「## 未决项」不是「无」
- **THEN** 路由停在方案讨论，不进入规格，也不记录设计批准

#### Scenario: WR-38-S04 讨论环节不建账本

- **WHEN** 方案讨论写完结论
- **THEN** 不创建 `tasks.md`，不创建账本 change，也不写实现步骤

#### Scenario: WR-38-S05 初始化不产生设计阻塞

- **WHEN** 无源码的全新需求完成初始化
- **THEN** `flow-01` 不写设计草案、不等设计批准，也不因缺少设计批准而停止

#### Scenario: WR-38-S06 触发词不互串

- **WHEN** 检查 `flow-01` 与 `flow-02` 的描述与新增正文
- **THEN** 其中不出现其它 flow 的触发词，路由集合仍是 `flow-01` 到 `flow-15`
