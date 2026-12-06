## MODIFIED Requirements

### Requirement: WR-06 工作流 2 按路径点名组合

系统 SHALL 让 `flow-02` 在进入时先点名读取根 `AGENTS.md`、当前 handoff 和只读 doctor。各路径的后续必读 MUST 如下，并且只要求读到当前步骤：

- 只读审计：不点名实现技能，不写文件。按熟悉度分档：单点问题直接检索；单模块再读该模块约束；陌生或跨模块才做结构快照。简报 MUST 至少含文件与行号、可复用代码、仓库里已经存在的局部快测命令、要用户拍板的问题。只有用户已授权且宿主提供子代理时，才按互不重叠的目录做只读切片；否则主 Agent MUST 自己读。结束仍停在只读审计，MUST NOT 把最小账本或 `to-tickets` 写成下一项。用户要看仓库卫生时，只出清单：死链、长期未改的文档是否和当前代码矛盾、没有任何入口执行的测试目录、嵌在主仓库目录里的 worktree、分支合入状态。清单 MUST NOT 改文件。之后要改 Agent 所读文档，仍走纯文档并点名 `writing-for-agents`。卫生清单 MUST NOT 重写 `AGENTS.md`，MUST NOT 新增小节，也 MUST NOT 执行 `git worktree remove`。
- 纯文档：被 Agent 读取的文档改动点名 `writing-for-agents`。
- 方案讨论：进入条件是全新需求初始化完成后、已有工程提出新需求时，或逆向观察交接之后。必读是 `brainstorming` 与其 `framework-rules.md`、`codebase-design`、`domain-modeling` 与其 `framework-rules.md`，三者都要；参考技能不产生完成状态。讨论节奏遵守 `discovery-questioning`：一条线索一次只问一个问题并优先给多选；互相独立的开放决策一次问完并各附推荐；需要环境事实的由 Agent 自查。产出是把讨论结论写入 `docs/project/design-input.md`，该文件 MUST 含「## 已确认决策」与「## 未决项」两节。Agent MUST NOT 在用户确认前把未决项写成已确认决策。未决项非空时 MUST NOT 进入规格，也 MUST NOT 记录设计批准。用户明确批准后 MUST 由 Agent 计算该文件的 SHA256 并用 `framework accept-docs --approve design=SHA256` 记录；用户 MUST NOT 计算哈希。本环节 MUST NOT 写实现步骤，MUST NOT 创建 `tasks.md`，MUST NOT 创建账本 change。记录批准之后，下一项才进入规格。
- 既有规格修复：依次点名 `diagnosing-bugs` 与其 `discipline.md`、`tdd` 与其 `discipline.md`、`code-review` 与其 `framework-rules.md`，结果写回原 change。点名 `tdd` 时 MUST 保留切片自己的一次 RED 失败测试。写这一轮生产代码时，额外检查 MUST 只跑编译、类型检查这类秒级检查。这一轮改动写完后 MUST 跑关联的局部快测；失败后 MUST 修并重跑同一条。全量、端到端和打包 MUST NOT 在这一步用来声称验证通过。点名 `code-review` 时 MUST 按风险分档决定是否需要独立只读上下文，对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码，缺陷修复再核对改动是否在坏数据第一次产生的位置，并亲自跑一次与本次改动相关的局部快测。这次通过 MUST NOT 代替 `verification-before-completion`。发现写入交付报告，不往 `tasks.md` 追加切片。要改源码回到 `tdd`。要改 change 的 proposal、delta spec 或 design 时，下一项只点名修订这三份里已经存在的文件。源码仍只由 `tdd` 改。修订 MUST NOT 写实现步骤，也 MUST NOT 创建 `tasks.md`。新建、同步和移动不同时成为下一项。
- 新行为按此顺序点名：故障时先 `diagnosing-bugs` 与 `discipline.md`。诊断停在红信号、最小复现和根因。`diagnosing-bugs` 的 Phase 5 MUST NOT 应用修复。回归测试和修复只由 `tdd` 写。澄清意图只走 `brainstorming` 与 `framework-rules.md`。只有要改行为、接口或验收才进入规格；探针停在建议。进入规格时下一项只点名最小账本的新建：写入 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`。不写实现步骤，也不创建 `tasks.md`。修订、同步和移动不同时成为下一项。然后 `to-tickets` 与 `plan-format.md` 独占 `tasks.md` 的切片正文。`plan-format.md` 的 Execution handoff 不是下一项。需要隔离才点名 `using-git-worktrees`。无委派授权时不读 `executing-plans`，按已批准切片进入实现。委派只在用户已授权且宿主提供子代理时发生；此时才点名 `subagent-driven-development` 与 `framework-rules.md`，或 `dispatching-parallel-agents`，二者择一，被委派者仍用 `tdd`。隔离或同一委派条件走完、准备修改业务源码之前，下一项是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`。`design.md` 不存在就按缺文件读完。读四份文件不是一份技能，也不是实现器。新建、修订、同步和移动不同时成为下一项。然后 `tdd` 与 `discipline.md`。切片自己的一次 RED 失败测试 MUST 保留。写这一轮生产代码时，额外检查 MUST 只跑编译、类型检查这类秒级检查。这一轮改动写完后 MUST 跑关联的局部快测；失败后 MUST 修并重跑同一条。全量、端到端和打包 MUST NOT 在这一步用来声称验证通过。该切片 `TASK_VERIFIED` 之后才把对应任务勾成 `- [x]`。评审判断只走 `code-review` 与 `framework-rules.md`。纯界面、文案、辅助脚本且没碰到高风险目录时 MUST 走轻量核对，不要求独立只读上下文。并发、数据格式与迁移、不可逆删除、鉴权、对外契约、打包发布，以及仓库已写明的高风险或禁改目录，才 MUST 使用独立只读上下文。没有已授权的只读子代理时，报告 MUST 标明自审。MUST 对照活动 change 核对允许修改的路径、本期不做、方案点名必须复用的代码。缺陷修复 MUST 再核对改动是否在坏数据第一次产生的位置。`code-review` MUST 亲自跑一次与本次改动相关的局部快测。这次通过 MUST NOT 代替随后的验证。`code-review` 的发现写入交付报告，不往 `tasks.md` 追加切片。重要发现的修改回到 `tdd`。要改源码回到 `tdd`。`receiving-code-review` 若要改码，采纳的修改交给 `tdd`。然后 `verification-before-completion`。声称验证通过 MUST 只用这一步的全量、端到端和打包。局部快测通过 MUST NOT 代替这一步。进入 `finishing-a-development-branch` 之前，MUST 先用只读事实说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动。没有独立提交或工作区不干净的，MUST NOT 标成可清理。然后 `finishing-a-development-branch`。提交、推送、合并、删除和清理仍等待用户当次选择。用户选定集成方式后，下一项只点名把已认可的 delta 写入 `ledger/specs/`。然后 `llm-wiki` 写需求页、适用问题页和活动 change 里的 `knowledge-receipt.json`，这两类不逐次询问。回执留下之后，下一项只点名把该 change 目录移动到 `ledger/archive/`。`executing-plans` MUST NOT 列为必经；人点名时仍可使用，且不再改源码或写实现步骤。

#### Scenario: 新行为在写入前点名当前步骤

- **WHEN** 新行为路径准备修改业务源码
- **THEN** 路由已点名当前步骤的成员技能和改编层，且点名了 `tdd` 与 `discipline.md`

#### Scenario: 未授权不点名知识写入

- **WHEN** 要写入的不是需求页或适用问题页，且本次没有单独授权
- **THEN** 路由不把 `llm-wiki` 的写入步骤列为必读

#### Scenario: 规格同步后不再询问知识写入

- **WHEN** 新行为路径中的规格已同步，且要写入的是需求页或适用问题页
- **THEN** 路由点名 `llm-wiki` 的写入步骤，不再询问是否摄入

#### Scenario: 委派未授权不点名并行技能

- **WHEN** 新行为没有委派授权
- **THEN** 路由不把 `subagent-driven-development` 或 `dispatching-parallel-agents` 列为当前步骤必读

#### Scenario: 委派条件不成立时不点名并行技能

- **WHEN** 新行为没有委派授权，或宿主不提供子代理能力
- **THEN** 路由不把 `subagent-driven-development` 或 `dispatching-parallel-agents` 列为当前步骤必读

#### Scenario: 三个人点名技能不是必经

- **WHEN** 新行为路径选择当前必读
- **THEN** 路由不把 `executing-plans` 列为必经

#### Scenario: 只读审计按熟悉度出简报

- **WHEN** `flow-02` 走只读审计
- **THEN** 它不点名实现技能，不写文件，并按单点直接检索、单模块再读该模块约束、陌生或跨模块才做结构快照来分档；简报至少含文件与行号、可复用代码、仓库里已经存在的局部快测命令、要用户拍板的问题

#### Scenario: 只读切片只在已授权时切开

- **WHEN** 只读审计没有用户的委派授权，或宿主不提供子代理
- **THEN** 主 Agent 自己读，不按目录把只读工作交给子代理

#### Scenario: 只读审计停在简报

- **WHEN** 只读审计的简报已经写出
- **THEN** 路由仍停在只读审计，不把最小账本或 `to-tickets` 写成下一项

#### Scenario: 卫生清单不改文件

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

#### Scenario: 逆向与产品观察触发词不同

- **WHEN** 比对 `flow-06` 与 `flow-07` 的描述
- **THEN** 两者触发词集合不相交，分别对应取证和证据归并

#### Scenario: 发布候选缺少产物登记时停止

- **WHEN** 进入 `flow-11` 且 `flow-13` 尚未登记产物
- **THEN** 路由要求停止，不把候选判定为 `READY`

#### Scenario: 壳发布与壳验证触发词不同

- **WHEN** 比对 `flow-14` 与 `flow-15` 的描述
- **THEN** 两者触发词集合不相交，分别对应验证和发布

#### Scenario: 初始化失败停在根因

- **WHEN** `flow-01` 因失败点名 `diagnosing-bugs` 与 `discipline.md`
- **THEN** 失败路径只停在红信号、最小复现和根因，Phase 5 不在本路由应用修复，不写回归测试，不应用修复，也不把 `tdd` 写成下一项

#### Scenario: 初始化完成后交接到方案讨论

- **WHEN** `flow-01` 完成初始化并得到 `initialization=COMPLETE`
- **THEN** 路由不写设计草案、不等设计批准，下一项是 `flow-02` 的方案讨论环节；失败路径仍停在红信号、最小复现和根因，不写修复，也不把 `tdd` 写成下一项

#### Scenario: 设计交接停在设计对话

- **WHEN** `flow-08` 已点名 `reverse-engineer` 的交接部分并进入 `brainstorming` 的架构路径
- **THEN** 路由停在设计对话，不把最小账本或 `to-tickets` 当作下一项，也不创建账本 change

#### Scenario: 壳验证失败使用同一停点

- **WHEN** `flow-14` 的失败模式点名 `diagnosing-bugs` 与 `discipline.md`
- **THEN** 失败路径使用与 `flow-01` 相同的停点，而改技能仍只点名 `writing-skills`，改 Agent 所读文档仍只点名 `writing-for-agents`

## ADDED Requirements

### Requirement: WR-38 方案讨论环节

系统 SHALL 在 `flow-02` 正文里提供一个名为「方案讨论」的环节，并让它成为全新需求、已有工程的新需求与逆向观察交接之后进入规格之前的环节。系统 MUST NOT 为它新增第十六条路由，也 MUST NOT 把它做成第五条可自动选中的路径；`flow-01` MUST NOT 承担方案讨论。

该环节 MUST 同时点名 `brainstorming` 与其 `framework-rules.md`、`codebase-design`、`domain-modeling` 与其 `framework-rules.md`。WR-07 中 `flow-03` 的「两条不得同时作为同一次触发的必读」只约束 `flow-03` 的触发，MUST NOT 被读成禁止本环节同时点名这三者。

该环节 MUST 遵守 `discovery-questioning`：一条线索一次只问一个问题并优先给多选；互相独立的开放决策一次问完并各附推荐；需要环境事实的由 Agent 自查，MUST NOT 把查证转给用户。

该环节 MUST 把讨论结论写入 `docs/project/design-input.md`，且该文件 MUST 含「## 已确认决策」与「## 未决项」两节。Agent MUST NOT 在用户确认前把未决项写成已确认决策。未决项非空时 MUST NOT 进入规格，也 MUST NOT 记录设计批准。用户明确批准后 MUST 由 Agent 计算该文件的 SHA256 并用 `framework accept-docs --approve design=SHA256` 记录；用户 MUST NOT 计算哈希。

该环节 MUST NOT 写实现步骤，MUST NOT 创建 `tasks.md`，MUST NOT 创建账本 change，包括未批准的 change。批准记录之后，下一项才进入规格。

`NEEDS_DESIGN_APPROVAL` MUST 只由该环节产生：初始化 MUST NOT 因缺少设计批准而产生它。`framework flow --request` 的 check 在缺可核验批准时仍返回 `NEEDS_DESIGN_APPROVAL`，这一既有门禁不变。

#### Scenario: 三种来源都进方案讨论

- **WHEN** 全新需求初始化完成、已有工程提出新需求，或逆向观察交接结束
- **THEN** 下一项是 `flow-02` 的方案讨论环节，而不是直接进入规格或实现

#### Scenario: 三者同时点名

- **WHEN** 读取渲染后的 `flow-02` 的方案讨论一节
- **THEN** 它同时点名 `brainstorming` 与 `framework-rules.md`、`codebase-design`、`domain-modeling` 与 `framework-rules.md`

#### Scenario: 未决项非空不进入规格

- **WHEN** `docs/project/design-input.md` 的「## 未决项」不是「无」
- **THEN** 路由停在方案讨论，不进入规格，也不记录设计批准

#### Scenario: 讨论环节不建账本

- **WHEN** 方案讨论写完结论
- **THEN** 不创建 `tasks.md`，不创建账本 change，也不写实现步骤

#### Scenario: 初始化不产生设计阻塞

- **WHEN** 无源码的全新需求完成初始化
- **THEN** `flow-01` 不写设计草案、不等设计批准，也不因缺少设计批准而停止

#### Scenario: 触发词不互串

- **WHEN** 检查 `flow-01` 与 `flow-02` 的描述与新增正文
- **THEN** 其中不出现其它 flow 的触发词，路由集合仍是 `flow-01` 到 `flow-15`
