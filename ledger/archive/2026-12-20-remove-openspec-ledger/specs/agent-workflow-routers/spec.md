## ADDED Requirements

### Requirement: WR-37 OpenSpec 套件退出必经路径，规格账本改为最小账本

系统 SHALL 让 OpenSpec 套件退出必经路径。规格账本 MUST 改为最小账本，目录名是 `ledger/`。活动 change MUST 放在 `ledger/changes/<name>/`，主规格 MUST 放在 `ledger/specs/<capability>/spec.md`，归档 MUST 放在 `ledger/archive/`。活动 change MUST 能放下 `proposal.md`、`design.md`、`specs/<capability>/spec.md`、`tasks.md`，以及回执留下之后的 `knowledge-receipt.json`。

四次操作 MUST 是：新建 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`；修订这三份里已经存在的文件；把已认可的 delta 写入主规格；回执留下之后把 change 目录移动到归档。系统 MUST NOT 为这四次操作配备 CLI、status/instructions 产物图、store 或 generatedBy 技能，也 MUST NOT 在 `docs/` 再放一套规格。

活动 flow 在每个决定点 MUST 只写一个下一步。新建、修订、同步、移动 MUST 由活动 flow 点名其中一步。系统 MUST NOT 把这四步同时写成下一项。

`flow-02` 进入规格时，下一项 MUST 只点名新建。修订已有提案、delta spec 或 design 时，下一项 MUST 只点名修订。隔离或同一委派条件走完、准备修改业务源码之前，下一项 MUST 是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`。装载 MUST NOT 再是一份技能。`design.md` 不存在时，读取 MUST 按缺文件结束，MUST NOT 因此改走 CLI。用户选定集成方式后，下一项 MUST 只点名把已认可的 delta 写入主规格。回执留下之后，下一项 MUST 只点名移动目录。

`flow-08` MUST NOT 创建账本 change，也 MUST NOT 把最小账本或 `to-tickets` 写成下一项。`flow-01` 与 `flow-14` 的失败路径 MUST 仍停在红信号、最小复现和根因，MUST NOT 写修复，也 MUST NOT 把最小账本或 `tdd` 写成下一项。

`tasks.md` 的切片正文 MUST 仍只由 `to-tickets` 写入。`- [ ]` 改成 `- [x]` MUST 仍等该切片 `TASK_VERIFIED`，并且 MUST 由 `tdd` 那一步完成。回执 MUST 仍由 `llm-wiki` 写入活动 change 的 `knowledge-receipt.json`。需求页的 `source_path` MUST 指向 `ledger/specs/<capability>/spec.md`。

完成检查 MUST 扫描 `ledger/changes` 下的活动 change，MUST NOT 再扫描 `openspec/changes`。任务尚未全部勾选时，完成检查 MUST NOT 要求 `knowledge-receipt.json`。任务全部勾选、主规格已写入 `ledger/specs/`、回执合格、目录已进入 `ledger/archive/` 时，该 change MUST 算完成。

删除 `skill/openspec` 与 `openspec/` MUST 发生在将留下的主规格句子已经进入 `ledger/specs/` 之后。本 Requirement MUST NOT 重写 `WR-23` 至 `WR-36` 的正文。

#### Scenario: flow-02 新建只点名新建

- **WHEN** 活动 flow 是 `flow-02`，设计已被批准，并且要改行为、接口或验收
- **THEN** 下一项只点名最小账本的新建，写入 `proposal.md` 与 delta spec，并在新架构、新依赖或会改变规格的技术选择时写入 `design.md`；修订、同步和移动不同时成为下一项

#### Scenario: flow-02 修订只点名修订

- **WHEN** 活动 flow 是 `flow-02`，并且要改活动 change 里已经存在的 `proposal.md`、delta spec 或 `design.md`
- **THEN** 下一项只点名修订这三份里已经存在的文件；新建、同步和移动不同时成为下一项

#### Scenario: flow-02 装载只读四份文件

- **WHEN** 活动 flow 是 `flow-02`，切片已被批准，隔离或同一委派条件已经走完，并且准备修改业务源码
- **THEN** 下一项是读该活动 change 的 `proposal.md`、delta spec、`design.md` 与 `tasks.md`；`design.md` 缺失时按缺文件读完；新建、修订、同步和移动不同时成为下一项，也不再跑 status 或 instructions

#### Scenario: flow-02 同步只写入主规格

- **WHEN** 活动 flow 是 `flow-02`，并且用户已经选定集成方式
- **THEN** 下一项只点名把已认可的 delta 写入 `ledger/specs/`；新建、修订和移动目录不同时成为下一项

#### Scenario: flow-02 归档只在回执留下之后移动目录

- **WHEN** 活动 flow 是 `flow-02`，主规格已经写入 `ledger/specs/`，并且活动 change 里已经留下 `knowledge-receipt.json`
- **THEN** 下一项只点名把该 change 目录移动到 `ledger/archive/`；新建、修订和同步不同时成为下一项

#### Scenario: flow-08 不创建账本 change

- **WHEN** 活动 flow 是 `flow-08`
- **THEN** 停在设计对话，不创建 `ledger/changes` 下的 change，也不把最小账本或 `to-tickets` 写成下一项

#### Scenario: flow-01 与 flow-14 的失败停点保持

- **WHEN** 活动 flow 是 `flow-01` 或 `flow-14`，并且诊断失败
- **THEN** 仍停在红信号、最小复现和根因，不写修复，也不把最小账本或 `tdd` 写成下一项

#### Scenario: tasks.md 的作者与勾选时机不变

- **WHEN** 要写入切片正文，或要把对应任务从 `- [ ]` 改成 `- [x]`
- **THEN** 切片正文仍只由 `to-tickets` 写入；勾选仍等该切片 `TASK_VERIFIED`，并由 `tdd` 那一步完成

#### Scenario: 回执门扫描新目录

- **WHEN** 完成检查查看活动 change
- **THEN** 扫描 `ledger/changes` 下的该目录，不扫描 `openspec/changes`；任务尚未全部勾选时不要求 `knowledge-receipt.json`；任务全部勾选、主规格已在 `ledger/specs/`、回执合格、目录已进入 `ledger/archive/` 时，该 change 算完成

#### Scenario: 删除套件发生在主规格句子进入新目录之后

- **WHEN** 将要删除 `skill/openspec` 或 `openspec/`
- **THEN** 将留下的主规格句子已经写在 `ledger/specs/` 的对应 `spec.md` 里

#### Scenario: 实施开始前四份近期 delta 已并入且 WR-23 只剩一条

- **WHEN** 开始实施本变更
- **THEN** `absorb-five-flow-02-practices`、`bind-skill-endings-to-active-flow`、`bind-six-cause-and-claim-checks` 与 `align-one-next-step-per-decision` 的 delta 已并入将留下的主规格，且 `WR-23` 只剩一条定义
