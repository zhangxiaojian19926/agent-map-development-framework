## Why

用户的问题：为什么整个工作流在初始化工程的时候，就已经把方案设计好了？没有讨论方案的过程。

现状是初始化把「方案设计」当成自己的一步：Agent 单方写出设计草案，用户只能在既成草案上批准或否决。下面是已核对的事实。

1. `BOOTSTRAP.md:55`：新需求无源码时，先在 `docs/project/design-input.md` 写公开、安全的需求设计草案，明确拟议模块、调用上下级与接口；用户决定前记录 DECLARED、NEEDS_DESIGN_APPROVAL。`BOOTSTRAP.md:61`：新工程经用户明确批准后，Agent 在 `accept-docs` 附加 `--approve design=SHA256`。`BOOTSTRAP.md:79`：新工程尚待设计确认时交付草案与 NEEDS_DESIGN_APPROVAL，不把它说成全完成。
2. `skill/project-bootstrap/SKILL.md` 的「只有一条新需求」行：写一份安全的公开设计草案和卷宗；在用户真正批准设计之前，交接是 NEEDS_DESIGN_APPROVAL，初始化是 PARTIAL。「交接」段：没有设计决定的新需求停在可恢复的 NEEDS_DESIGN_APPROVAL 草案，不声称完成。
3. `tools/framework_core/project_docs.py:190-196` 的 `build_handoff`：`not has_sources and not checks.get('approved_design')` 时 `status = 'NEEDS_DESIGN_APPROVAL'`。同文件 `:264-269` 的 `completion_checks`：`good` 要求 `handoff['status'] == 'READY_FOR_PLANNING'`，所以无源码新工程在设计批准前 `initialization=PARTIAL`。`tools/framework_core/completion_summary.py:24-25` 的下一步写「确认 docs/project/design-input.md 中的设计草案，再完成开发交接。」；`:81` 的条件性未生成写「尚无新工程设计草案；已有源码项目不需要」。
4. `tools/framework_core/workflows/combinations.json` 的 `flow-01`：进入节写「设计未批准时停止，不进入 flow-02。」，下一项写「设计未批准时没有下一项技能。」`tests/test_flow_routers.py:135-136` 锁这两句。
5. 主规格：`ledger/specs/project-bootstrap/spec.md` 的 BOOT-02 写「新工程创建前需要需求、设计和实施计划的明确确认」；`ledger/specs/host-neutral-onboarding/spec.md` 的 HN-07-NEW 写「PREPARED保持，实际地图N/A，handoff=NEEDS_DESIGN_APPROVAL；Agent形成拟议模块职责与接口供确认」。
6. 讨论纪律已经有规格：`ledger/specs/discovery-questioning/spec.md` 要求一条线索一次只问一个问题并优先给多选、互相独立的开放决策一次问完并各附推荐、需要环境事实的由 Agent 自查。缺的是把方案讨论放进流程，并点名它用哪些技能。

用户 2026-12-06 的三轮决策：

1. 初始化不做方案讨论，只把工程搞好（接入、模块、地图、资料、doctor、handoff）；方案讨论放到专门的工作流环节；全新需求、已有需求、逆向三种来源都要覆盖。
2. 无源码新需求：Agent 不再先写设计草案；草案降级为讨论结论记录。
3. 批准机制保留哈希绑定（`--approve design=SHA256` 仍绑文件哈希，文件内容来自讨论结论）。
4. 初始化改动只限无源码全新需求；已有源码接入与已初始化工程行为不变。
5. 不新建第十六条工作流（WR-01 恰好十五条）；把方案讨论做成既有引导体系里的一个环节，并明确它的技能。
6. 初始化不再等设计批准（不再产生 NEEDS_DESIGN_APPROVAL 阻塞，`initialization` 可 COMPLETE）；设计批准成为进入开发的前置。
7. 讨论结论落盘为 `docs/project/design-input.md`，由讨论环节写，必须含「已确认决策清单 + 未决项」，结构由机器检查守住。
8. 已有工程里提的新需求由 `flow-02` 的 DISCOVERY 承接。
9. 全新需求初始化完成后与已有需求同入口（`flow-02` DISCOVERY）；逆向仍走 `flow-06` → `flow-07` → `flow-08` 交接后进 `flow-02`。
10. 方案讨论环节点名技能：`brainstorming` 与 `framework-rules.md`、`codebase-design`、`domain-modeling` 与 `framework-rules.md`，三者都要。
11. NEEDS_DESIGN_APPROVAL 保留，但只由讨论环节产生。
12. 讨论节奏遵守 `discovery-questioning`。

## What Changes

### 本期做

**A. 初始化（只限无源码全新需求）**

1. `BOOTSTRAP.md` 第 5 节：删掉「先在 `docs/project/design-input.md` 写需求设计草案」；改为初始化不写设计草案、不等设计批准，方案讨论在 `flow-02` 的方案讨论环节进行。同节 `accept-docs` 的 `--approve design=SHA256` 句保留，但明确它由讨论环节在批准时使用，初始化阶段不带。第 6 节交付句：不再说「新工程尚待设计确认时交付草案与 NEEDS_DESIGN_APPROVAL」，改为初始化完成不依赖设计批准、设计批准是进入开发的前置。
2. `skill/project-bootstrap/SKILL.md`：「只有一条新需求」行与「交接」段按同一口径改写。
3. `tools/framework_core/project_docs.py`：
   - `build_handoff`：无源码时，只有当 dossier 的 `planning_refs` 引用了 `docs/project/design-input.md` 且该引用未获批准，才是 `NEEDS_DESIGN_APPROVAL`；无源码且没有该引用时不再因缺少设计批准而阻塞，状态为 `READY_FOR_PLANNING`，`next_action` 指向方案讨论环节。已有源码分支不改。
   - `completion_checks`：`initialization=COMPLETE` 不再要求 handoff 必须是 `READY_FOR_PLANNING`；`NEEDS_DESIGN_APPROVAL` 在 `blockers` 为空时也允许 COMPLETE。其它条件（资料、覆盖、scaffold、缺模块、候选、索引、hooks、地图）不变。
   - `publish_project_docs`：`--approve design=SHA256` 增加结构检查，见 B3。
   - `validate_project_docs`：无源码工程允许 `goal` 与 `non_goals` 使用 `status=NOT_VERIFIED`、`provenance=INFERRED`、空 `evidence`、非空 `reason`。其它字段、其它情况不变。
4. `tools/framework_core/completion_summary.py`：下一步文案指向方案讨论与批准记录；`docs/project/design-input.md` 的条件性未生成原因改为「方案讨论尚未产出结论」。
5. 文档：`docs/framework/development-workflow.md:7`、`docs/project-intake.md:49,86,92`、`docs/guide/framework-model.md`（状态词典两处）、`docs/guide/from-zero-to-one.md`（工作流 1 章节与状态表里关于「无源码写设计草案」「初始化停在 NEEDS_DESIGN_APPROVAL」的句子）、`docs/guide/daily-development.md:50`、`docs/guide/workflow-guide.md` 与 `docs/guide/workflow-guide.html`（工作流 1 的提示词与「算完成 / 会被拦下」两句，两份必须同步，`tests/test_workflow_guide.py` 逐字对齐）、`tools/verify-live`（新工程路线的期望状态与提示词）。

**B. 方案讨论环节（`flow-02` 正文里的一个环节，不新增路由）**

1. `tools/framework_core/workflows/combinations.json` 的 `flow-02`：新增一节「方案讨论」，并把 `codebase-design`、`domain-modeling` 加进 `mentions`（按现有字母序插入）。这一节写明：
   - 进入条件：全新需求初始化完成后；已有工程提出新需求时；逆向观察交接（`flow-08`）之后。
   - 必读：`brainstorming` 与 `framework-rules.md`、`codebase-design`、`domain-modeling` 与 `framework-rules.md`，三者都要。
   - 节奏遵守 `discovery-questioning`：一条线索一次只问一个问题并优先给多选；互相独立的开放决策一次问完并各附推荐；需要环境事实的由 Agent 自查。
   - 产出：把讨论结论写入 `docs/project/design-input.md`，必须含「## 已确认决策」与「## 未决项」两节。
   - 停点：未决项非空时不进入规格；用户明确批准后由 Agent 计算该文件的 SHA256，用 `framework accept-docs --approve design=SHA256` 记录；记录之后才进入规格（最小账本的新建）。本环节不写实现步骤，不创建 `tasks.md`，不创建账本 change。
   - Agent 不得在用户确认前把未决项写成已确认决策。
2. 同一文件的 `flow-01`：删掉「设计未批准时停止，不进入 flow-02。」与「设计未批准时没有下一项技能。」；改为初始化完成后下一项是 `flow-02` 的方案讨论环节。失败路径停点不变：仍停在红信号、最小复现和根因，不写修复，不把 `tdd` 写成下一项。
3. 机器检查：`--approve design=SHA256` 批准的文件必须含「## 已确认决策」与「## 未决项」两节，「已确认决策」非空，「未决项」为空或「无」才允许批准；否则拒绝批准，分别返回带 `UNDECIDED_DESIGN`（未决项非空）与 `INVALID_DESIGN_STRUCTURE`（缺节或已确认决策为空）的错误，CLI 状态仍取已发布词表。哈希绑定不变：批准后文件被修改，旧批准失效。
4. 渲染与同步：改完 `combinations.json` 后用现有 `write_routers` 写出 `skill/flows/*/SKILL.md`，用 `sync_catalog` 与 `sync_guide` 同步 `catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列。不手改路由正文。
5. 测试：`tests/test_flow_routers.py` 的 `test_flow_01_failure_stops_before_a_fix` 改为锁新句子，并新增方案讨论环节的断言；`tests/test_onboarding_completion.py`、`tests/test_completion_summary.py` 按新状态改写，并新增结构门与无源码初始化的用例。

### 本期不做

- 不改 `framework new` 的三份批准门禁与退出码。`ledger/specs/host-neutral-onboarding/spec.md` 的 HN-03-LEGACY 与 `docs/project-intake.md:49` 已写明旧门禁保留；BOOTSTRAP/intake 路线走 `prepare`（`tools/framework_core/intake.py:210` 的 `onboarding_mode='prepare'`），不经过 `new`。
- 不改已有源码工程的初始化行为：`has_sources` 分支、地图、覆盖、索引、hooks、资料要求、handoff 状态都不动。
- 不改 `flow-03` 至 `flow-15` 的对象与正文；`flow-08` 仍停在设计对话、不创建账本 change；`flow-06`、`flow-07` 不动。WR-07 里 `flow-03` 的「两条不得同时作为同一次触发的必读」只约束 `flow-03` 的触发，本期不改这句。
- 不改 `ledger/specs/native-workflow-gates/spec.md` 与 `tools/framework_core/workflows/engine.py`：`framework flow --request` 的 check 在缺可核验批准时仍返回 `NEEDS_DESIGN_APPROVAL`。这就是「设计批准是进入开发的前置」的既有实现。
- 不改 `market_research_handoff` 与 `product_design_handoff` 自身的 `design_status` / `design_approval` 字段，也不改 `reverse-engineer` 的取证、归并与交接实现。
- 不新增第十六条工作流，不改 WR-01、WR-02、WR-05。
- 不改 `AGENTS.md` 里 `<!-- AGENT_PERSONA_START -->` 与 `<!-- AGENT_PERSONA_END -->` 之间的任何字节，不改 `FRAMEWORK_ENTRY` 托管段，不改 `docs/framework/agent-persona.md`。
- 不手改 `skill/flows/*/SKILL.md`。
- 不写 `tasks.md`（切片正文只由 `to-tickets` 写）；不改业务源码；不提交，不推送；不写知识库内容。

### 需要你确认的四处

下面四处我给了推荐与依据。批准提案即按推荐执行；要改就在批准时指出条目。

1. **BOOT-02 的主语收窄。** 现句「新工程创建前需要需求、设计和实施计划的明确确认，不以目录或布尔配置伪造审批」。推荐收窄为：这句话约束的是 `new` 命令的三份批准门禁（保留不变），通用初始化入口（intake / prepare）不适用这一前置，设计确认在方案讨论环节之后、进入开发之前完成；「不以目录或布尔配置伪造审批」原句保留。依据：BOOT-02 的场景 BOOT-02-ROOT 讲规划根，句子里的三份确认对应 `cli.py:364-368` 的 `approval_check`（requirements / design / plan）；若不收窄，它会和「初始化不再等设计批准」直接冲突。备选：整句删除——会削弱旧门禁的规格依据，不推荐。

2. **批准记录落点。** 推荐复用 `framework accept-docs --approve design=SHA256`，不新增命令。依据：该命令已能独立运行（`cli.py:191-199`），只要求 dossier 与 catalog 一致，批准写进 `.framework/local-state/project-docs.json` 的 `approved_design` 与 `.framework/local-state/handoff.json`；讨论环节写完 `design-input.md` 后重新 `accept-docs` 并附批准即可。备选：新增独立 `approve-design` 命令——要重新处理哈希绑定与 handoff 重算，并扩大 CLI 与测试面，本期不做。

3. **结构门是否同样约束逆向来源。** 推荐对所有 `--approve design=` 生效，包括逆向观察交接（`flow-08`）产生的 `docs/project/design-input.md`；讨论环节必须补写「## 已确认决策」与「## 未决项」两节才能批准，本期不改 `product_design_handoff` 的渲染器。依据：批准是同一个动作，只对讨论产物生效会让逆向来源绕过「未决项必须清空」。代价：逆向来源在批准前多一步补写。备选：只对讨论产物生效（用固定标记区分）——保留旧行为，但门不统一。

4. **无源码工程的 `goal` / `non_goals` 证据。** 推荐窄放宽：只这两个字段、只在 catalog 无源码时、必须 `NOT_VERIFIED` + `INFERRED` + 非空 `reason`。依据：初始化不再写 `design-input.md` 后，无源码 dossier 没有任何合法证据路径——`validate_project_docs` 的 allowed 集合只有模块源码与 `docs/project/`、`ledger/` 下的 `.md`，而 `docs/project/*.md` 生成物会触发 SELF_REFERENTIAL_EVIDENCE；不放宽则资料无法 COMPLETE，初始化也完不成。备选：全部字段标 NOT_APPLICABLE（资料近乎空壳，丢掉用户已经给出的目标）；或新增一份公开启动摘要文件（新增受管产物与校验，面更大）。

## Capabilities

### New Capabilities

- 无。不新增 capability 目录。

### Modified Capabilities

- `project-bootstrap`：新增 BOOT-05（无源码初始化不做方案讨论、不等设计批准）与 BOOT-06（讨论结论的结构与哈希批准）；修改 BOOT-02，把三份确认的前置收窄到 `new` 命令。BOOT-01、BOOT-03、BOOT-04 不改。
- `host-neutral-onboarding`：修改 HN-07（HN-07-NEW 场景改为初始化不产生 NEEDS_DESIGN_APPROVAL、讨论结论由 `flow-02` 的方案讨论环节产出）与 HN-05（无源码工程在方案讨论之前，设计类字段标 NOT_APPLICABLE 并写明原因，不以占位内容冒充设计）。HN-01 至 HN-04、HN-06、HN-08 不改。
- `agent-workflow-routers`：修改 WR-06（`flow-02` 增加「方案讨论」这一路径的必读与停点）与 WR-07（`flow-01` 不再因设计未批准而停止）；新增 WR-38（方案讨论环节的技能、节奏、产出、停点与禁止项）。WR-01、WR-02、WR-05、WR-08、WR-20 至 WR-37 不改。

## Impact

- 路由事实源是 `tools/framework_core/workflows/combinations.json`。`routers.py` 的 `render_skill` 由一个 flow 对象生成一份 `SKILL.md`，`write_routers` 重写全部十五条，`distribution_errors` 在正文与清单不一致时报 `router body drifted from the combination manifest`。`flow-02` 的 `mentions` 决定 `catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列，所以这次要跑 `sync_catalog` 与 `sync_guide`。
- `distribution_errors` 还检查：路由集合恰好是 `flow-01` 到 `flow-15`；任一 flow 的触发词不得出现在另一条 flow 的描述里；描述不超过 1024 字符；正文不超过 500 行；`retro` 不进组合。改写 `flow-01` 与 `flow-02` 的文字时，`flow-01` 的描述不能出现「日常开发」，`flow-02` 的描述与新增正文不能出现「设计交接」「逆向取证」「证据归并」等其它 flow 的触发词。
- 状态语义变化：无源码新工程在设计批准前，`handoff` 从 `NEEDS_DESIGN_APPROVAL` 变为 `READY_FOR_PLANNING`，`initialization` 从 `PARTIAL` 变为 `COMPLETE`；讨论环节写出未批准的 `design-input.md` 后，`handoff` 为 `NEEDS_DESIGN_APPROVAL`，`initialization` 仍可为 `COMPLETE`。`docs/guide/framework-model.md` 的状态词典与 `docs/project-intake.md` 的完成条件要同次改写，避免两套说法。
- 已有源码工程不受影响：`build_handoff` 的 `has_sources` 分支、地图与覆盖判定、资料校验都不改。
- 测试面：`tests/test_flow_routers.py`（flow-01 两句、flow-02 新环节）、`tests/test_onboarding_completion.py`（`test_prepare_alone_needs_documentation_and_design_handoff`、`test_new_design_approval_is_explicit_and_does_not_create_code_or_git`）、`tests/test_completion_summary.py`（`test_partial_next_step_and_repeated_doctor_are_read_only`、`complete_new`）、`tests/test_workflow_guide.py`（提示词与说明逐字对齐）。`tests/test_bootstrap_config.py` 锁的是 `new` 的门禁，本期不改。
- 风险：把 `initialization=COMPLETE` 与设计批准解耦后，「完整初始化」不再隐含「方案已定」，容易读成业务可以开工。缓解：handoff 的 `next_action`、`completion_summary` 的下一步、`flow-02` 的方案讨论环节三处都写明设计批准是进入开发的前置；`framework flow --request` 的 check 仍在缺批准时返回 `NEEDS_DESIGN_APPROVAL`。
- 非目标：本期不写 `tasks.md`，不改业务源码，不提交，不推送，不写知识库内容。入口只读 doctor 的当前状态（`initialization=PARTIAL`、`documentation=MISSING`、`coverage=MISSING`、`handoff=BLOCKED`、`runtime=NOT_RUN`）是分发库既有状态，本变更不为把它变绿而改工程。
