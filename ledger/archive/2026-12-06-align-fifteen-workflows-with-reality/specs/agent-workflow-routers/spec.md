## MODIFIED Requirements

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

#### Scenario: 空工程被指向初始化路由

- **WHEN** 目标工程没有任何框架标记文件，且请求是新的行为改动
- **THEN** `flow-01` 是唯一的主路由，不再把"项目角色未知"当成阻塞理由；已初始化工程的行为不变

#### Scenario: 明确逆向被指向逆向取证路由

- **WHEN** 请求明确要求逆向
- **THEN** `flow-06` 是主路由，`flow-07` 与 `flow-08` 按取证、归并、交接的先后留在下一项里，不再表述为"满足条件后进入"

#### Scenario: 没要求逆向时不进逆向链

- **WHEN** 请求没有明确要求逆向
- **THEN** `flow-06`、`flow-07`、`flow-08` 判为不适用，理由写明"本次请求没有明确要求逆向"，不留在条件桶

#### Scenario: 壳仓库由壳验证承接

- **WHEN** 目标工程是公共工程壳仓库
- **THEN** `flow-14` 是主路由，`flow-02` 留在条件桶并写明由 `flow-14` 承接

#### Scenario: 主路由只有一条

- **WHEN** 两条以上路由的进入条件同时成立
- **THEN** 只有一条是主路由，其余留在条件桶并写明由哪一条承接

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

#### Scenario: 提案完成后的下一项是计划

- **WHEN** 新行为路径中的最小账本新建已完成
- **THEN** 路由写明下一项是 `to-tickets` 与 `plan-format.md`，不采用该技能收尾中的直接 apply

#### Scenario: 无成员技能的工作流不提示下一个技能

- **WHEN** `flow-10` 的研究命令已经完成
- **THEN** 路由不点名下一个技能

#### Scenario: 规格同步后写入知识库

- **WHEN** 新行为路径中已把 delta 写入 `ledger/specs/`
- **THEN** 路由写明下一项是写入初始化知识库的需求页和适用的问题页并留下回执，然后才是把该 change 目录移动到 `ledger/archive/`，不采用询问是否摄入

#### Scenario: 三个人点名技能不是下一项

- **WHEN** 新行为路径要选择下一项
- **THEN** 路由不把 `executing-plans` 写成下一项

#### Scenario: 诊断完成后不写修复

- **WHEN** 新行为路径中的 `diagnosing-bugs` 已完成
- **THEN** 路由停在红信号、最小复现和根因，Phase 5 不应用修复，回归测试和修复只由 `tdd` 写

#### Scenario: 计划格式的交接不是下一项

- **WHEN** `to-tickets` 已写入切片正文
- **THEN** 路由不把 `plan-format.md` 的 Execution handoff 写成下一项，勾选仍等该切片 `TASK_VERIFIED`

#### Scenario: 初始化失败没有修复下一项

- **WHEN** `flow-01` 的失败路径已经得到红信号、最小复现和根因
- **THEN** 路由不把 `tdd` 写成下一项，也不写修复

#### Scenario: 设计交接不进入规格

- **WHEN** `flow-08` 的设计对话已经完成
- **THEN** 路由不把最小账本或 `to-tickets` 写成下一项，也不创建账本 change

#### Scenario: 壳验证的三种模式不互相交接

- **WHEN** `flow-14` 的失败模式已经停在红信号、最小复现和根因
- **THEN** 路由不把 `writing-skills`、`writing-for-agents` 或 `tdd` 写成下一项

#### Scenario: 写代码途中不扩跑全量

- **WHEN** `flow-02` 的 `tdd` 正在写这一轮生产代码
- **THEN** 额外检查只跑编译、类型检查这类秒级检查，切片自己的一次 RED 失败测试仍保留，全量、端到端和打包不在这一步用来声称验证通过

#### Scenario: 局部快测不代替验证

- **WHEN** `flow-02` 的 `code-review` 已经跑过与本次改动相关的局部快测
- **THEN** 路由仍把 `verification-before-completion` 写成下一项，并且不用这次局部快测通过来声称验证通过

#### Scenario: 收尾前先写只读事实

- **WHEN** `flow-02` 的验证已经通过，尚未点名 `finishing-a-development-branch`
- **THEN** 路由先说明每条分支和工作树在哪、相对主干推没推、进没进主干、有没有未提交改动，并且不把没有独立提交或工作区不干净的标成可清理

#### Scenario: 发布链下一项从产物登记开始

- **WHEN** 请求是设备发布类任务
- **THEN** 下一项的第一条是登记产物的命令，候选检查在它之后，渠道适配在最后

#### Scenario: 逆向链下一项按取证到交接排序

- **WHEN** 请求明确要求逆向
- **THEN** 下一项依次是取证、证据归并、设计交接，顺序与路由正文一致
