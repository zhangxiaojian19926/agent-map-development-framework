## Context

见 proposal.md 的 Why。行为合同是本 change 的三份 delta：`specs/project-bootstrap/spec.md`、`specs/host-neutral-onboarding/spec.md`、`specs/agent-workflow-routers/spec.md`。

三处事实决定实现方式：

1. 路由正文的事实源是 `tools/framework_core/workflows/combinations.json`。`tools/framework_core/workflows/routers.py` 的 `render_skill` 用一个 flow 对象生成一份 `SKILL.md`，`write_routers` 对清单里的十五条都写回 `skill/flows/<id>/SKILL.md`，`distribution_errors` 在文件与渲染结果不一致时报 `router body drifted from the combination manifest`。`sync_catalog` 把每条 flow 的 `mentions` 写进 `catalog.json` 的 `skills`，`sync_guide` 把同一份 `mentions` 写进 `docs/guide/from-zero-to-one.md` 的技能列。所以改 `flow-01` 与 `flow-02` 之后要跑 `write_routers`、`sync_catalog`、`sync_guide`，再跑 `tools/check-framework`。

2. 初始化状态的耦合点在两处。`tools/framework_core/project_docs.py` 的 `build_handoff` 在 `not has_sources and not checks.get('approved_design')` 时给 `NEEDS_DESIGN_APPROVAL`；`completion_checks` 的 `good` 要求 `handoff['status'] == 'READY_FOR_PLANNING'`。所以「初始化不再等设计批准」必须同时改这两处，只改一处会让 `initialization` 仍停在 PARTIAL。

3. 设计批准的记录能力已经存在且可独立运行。`tools/framework_core/cli.py:191-199` 的 `accept-docs` 接受 `--approve design=SHA256`，`publish_project_docs` 把它与 dossier 的 `planning_refs` 里 `docs/project/design-input.md` 的指纹比对后写进 `.framework/local-state/project-docs.json` 的 `approved_design` 与 `.framework/local-state/handoff.json`。讨论环节只需要在批准时重新跑一次 `accept-docs`。

## Goals / Non-Goals

**Goals:**

- 无源码全新需求的初始化只做工程接入：不写设计草案，不因缺少设计批准而阻塞，`initialization` 可 COMPLETE。
- 方案讨论成为 `flow-02` 正文里的一个有名环节，点名三个技能，产出结构固定的讨论结论，批准仍绑文件哈希。
- `NEEDS_DESIGN_APPROVAL` 只由讨论环节产生；`framework flow --request` 的 check 这一既有开发门禁不变。
- 已有源码工程与 `new` 命令的行为不变。

**Non-Goals:**

- 不新增第十六条路由，不把方案讨论做成第五条可自动选中的路径。
- 不改 `new` 的三份批准门禁与退出码。
- 不改 `flow-03` 至 `flow-15` 的对象与正文，不改 `flow-08` 的停点。
- 不改 `native-workflow-gates` 与 `workflows/engine.py`。
- 不改 `market_research_handoff`、`product_design_handoff`、`reverse-engineer`。
- 不改 `AGENTS.md` 的托管段与 `FRAMEWORK_ENTRY`，不手改 `skill/flows/*/SKILL.md`。
- 不写 `tasks.md`，不改业务源码，不同步主规格，不写知识库。

## Decisions

1. 方案讨论放在 `flow-02` 正文里，不放 `flow-01`，也不新增路由。备选「新增第十六条路由」被 WR-01 禁止；备选「留在 `flow-01`」会让初始化继续承担讨论，与本期目标相反。放在 `flow-02` 还有一个好处：全新需求、已有工程的新需求、逆向交接三种来源都走同一个入口。

2. `flow-02` 的 `mentions` 增加 `codebase-design` 与 `domain-modeling`，按现有字母序插入（`code-review` 之后是 `codebase-design`，`dispatching-parallel-agents` 之后是 `domain-modeling`）。`catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列由 `sync_catalog` 与 `sync_guide` 同步，不手改。备选「不改 mentions、只在正文里提名字」会让 `distribution_errors` 的三处一致性检查与实际必读不一致。

3. WR-07 里 `flow-03` 的「两条不得同时作为同一次触发的必读」不改。这句约束的是 `flow-03` 的触发（接口或 seam、术语或 ADR）；方案讨论在 `flow-02` 内同时点名三者，WR-38 写明这一作用域，避免被读成互相矛盾。

4. `NEEDS_DESIGN_APPROVAL` 的产生条件从「无源码且未批准」改为「无源码、dossier 的 `planning_refs` 引用了 `docs/project/design-input.md` 且该引用未获批准」。无源码且没有该引用时，handoff 为 `READY_FOR_PLANNING`，`next_action` 指向方案讨论环节。`has_sources` 分支不改，所以已有源码工程的行为不变。备选「无源码一律 READY_FOR_PLANNING」会让讨论环节写出的未批准结论在 doctor 里看不出来。

5. `initialization=COMPLETE` 与设计批准解耦：`completion_checks` 的 `good` 允许 handoff 为 `READY_FOR_PLANNING` 或 `NEEDS_DESIGN_APPROVAL`，后者只在 `blockers` 为空时接受。其余条件不变。备选「只在无 design-input 引用时给 COMPLETE」会让讨论一写结论就把初始化打回 PARTIAL，与「设计批准是进入开发的前置、不是初始化完成的前置」不符。

6. 批准仍用 `framework accept-docs --approve design=SHA256`，不新增命令。讨论环节写完 `design-input.md` 后重新生成 dossier（把该文件作为 `planning_refs`）并运行 `accept-docs`；批准时由 Agent 计算 SHA256，用户不计算。备选「新增 `approve-design` 命令」要重新处理哈希绑定、handoff 重算与 CLI 面，本期不做。

7. 批准前加结构门：文件必须含「## 已确认决策」与「## 未决项」两节，「已确认决策」非空，「未决项」为空或「无」才允许批准；否则分别返回 `UNDECIDED_DESIGN` 与 `INVALID_DESIGN_STRUCTURE`。这一门对所有 `--approve design=` 生效，包括逆向交接产生的 `design-input.md`；本期不改 `product_design_handoff` 的渲染器，逆向来源由讨论环节补写两节。备选「只对讨论产物生效」需要额外标记区分同一路径下的两类文件，且会让逆向来源绕过「未决项必须清空」。

8. 无源码 dossier 的 `goal` 与 `non_goals` 允许 `status=NOT_VERIFIED`、`provenance=INFERRED`、空 `evidence`、非空 `reason`；其余字段与其余情况不变。依据：`validate_project_docs` 的 allowed 集合只有模块源码与 `docs/project/`、`ledger/` 下的 `.md`，而 `docs/project/*.md` 生成物会触发 SELF_REFERENTIAL_EVIDENCE；初始化不再写 `design-input.md` 之后，无源码工程没有任何合法证据路径。备选「全部标 NOT_APPLICABLE」会丢掉用户已经给出的目标；备选「新增公开启动摘要文件」会新增受管产物与校验。

9. `new` 命令的三份批准门禁与退出码不改，BOOT-02 的主语收窄到 `new`。依据：BOOTSTRAP/intake 路线走 `prepare`（`tools/framework_core/intake.py:210`），不经过 `new`；HN-03-LEGACY 与 `docs/project-intake.md:49` 已写明旧门禁保留。

10. 文字约束：`flow-01` 的描述不得出现「日常开发」；`flow-02` 的描述与新增正文不得出现「设计交接」「逆向取证」「证据归并」等其它 flow 的触发词；正文不超过 500 行；`retro` 不进组合。这些由 `distribution_errors` 机械检查。

## Risks / Trade-offs

- [`initialization=COMPLETE` 被读成「方案已定、可以开工」] → handoff 的 `next_action`、`completion_summary` 的下一步、`flow-02` 的方案讨论环节三处都写明设计批准是进入开发的前置；`framework flow --request` 的 check 仍在缺批准时返回 `NEEDS_DESIGN_APPROVAL`。
- [无源码 dossier 放宽证据后，资料看起来更空] → 只放宽两个字段，且必须 `NOT_VERIFIED` + `INFERRED` + 非空 `reason`；渲染会显示来源类型、状态与原因。
- [逆向来源在批准前多一步补写两节] → 未补写时批准被拒并返回 `INVALID_DESIGN_STRUCTURE`，错误码明确；不静默通过。
- [`write_routers` 重写十五条] → 只改 `flow-01` 与 `flow-02` 两个对象，其余对象的字节不变，渲染结果就不变；改完跑 `tools/check-framework` 确认没有正文漂移。
- [`mentions` 变化导致 `catalog.json` 与指南技能列漂移] → 必须跑 `sync_catalog` 与 `sync_guide`，不手改这两处。
- [`tools/verify-live` 的新工程期望从 PARTIAL 变为 COMPLETE] → 该脚本是真实宿主验收，需要 `--allow-live`，不在单测里；实现时同步改它的期望与提示词，不在本期声称它已跑过。
- [已初始化的无源码工程升级后的状态] → 已存在未批准的 `design-input.md` 且被 `planning_refs` 引用时，handoff 仍是 `NEEDS_DESIGN_APPROVAL`；`initialization` 可能从 PARTIAL 变为 COMPLETE。这是本期预期的状态语义变化，不是回归。

## Migration Plan

没有数据迁移，也没有目录迁移。

升级后：已初始化的无源码工程若 `planning_refs` 引用了未批准的 `docs/project/design-input.md`，handoff 仍为 `NEEDS_DESIGN_APPROVAL`，`initialization` 在无阻塞时为 `COMPLETE`；已批准的工程不变；已有源码工程不变。

回退时把下面几处一起退回，避免正文、状态与文档再次分叉：`combinations.json` 的 `flow-01` 与 `flow-02` 对象、`skill/flows/flow-01/SKILL.md` 与 `skill/flows/flow-02/SKILL.md`（重新渲染）、`catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列（重新同步）、`project_docs.py` 的四个改动点、`completion_summary.py`、`BOOTSTRAP.md` 与 `skill/project-bootstrap/SKILL.md`、以及本提案点名的文档与测试。主规格 `ledger/specs/` 留到以后的同步步骤，不在这次设计里提前改。
