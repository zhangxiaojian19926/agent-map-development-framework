## 1. 初始化不再等设计批准

- [x] 1.1 无源码新需求的初始化完成工程接入，不再被设计批准卡住
      做什么：用户说「初始化工程」且只有一句新需求时，初始化把工程搞好就交付交接：没有设计草案、没有 `NEEDS_DESIGN_APPROVAL` 阻塞、`initialization=COMPLETE`，并且没有业务代码、Git 或模块目录。
      阻塞于：无（可以立刻开始）
      覆盖：BOOT-05，Scenario BOOT-05-NO-DRAFT，Scenario BOOT-05-EXISTING；BOOT-02，Scenario BOOT-02-INTAKE；HN-07，Scenario HN-07-NEW
      验收：无源码工程完成资料后，handoff 不是 NEEDS_DESIGN_APPROVAL，`initialization=COMPLETE`，`runtime=NOT_RUN`，目标工程没有 `docs/project/design-input.md`、没有 `.git`、没有 `modules/`。已有源码工程的地图、覆盖与 handoff 判定与改前一致。
      模块与文件：框架分发库。改 `tools/framework_core/project_docs.py` 的 `build_handoff` 与 `completion_checks`。断言放新文件 `tests/test_bootstrap_design_gate.py`；同步改 `tests/test_onboarding_completion.py` 里锁旧状态的用例。
      接口：本切片交给 1.2 的是「无源码且 dossier 没有引用 design-input.md 时 handoff 不是 NEEDS_DESIGN_APPROVAL」这条判定；交给 1.3 的是 `planning_refs` 里 design-input.md 的指纹集合。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文在没有批准设计时给 NEEDS_DESIGN_APPROVAL，且 `initialization` 因 handoff 不是 READY_FOR_PLANNING 而停在 PARTIAL。

- [x] 1.2 讨论结论写出但没批准时，交接显示待批准，初始化仍然是完成
      做什么：方案讨论把结论写进 `docs/project/design-input.md` 之后，读者在交接里看到 NEEDS_DESIGN_APPROVAL，知道还差一次批准；工程接入本身仍算完成，不被这次批准拖回未完成。
      阻塞于：1.1
      覆盖：BOOT-05，Scenario BOOT-05-DISCUSSION-ONLY；HN-07，Scenario HN-07-DISCUSSION
      验收：dossier 引用未批准的 design-input.md 时 handoff=NEEDS_DESIGN_APPROVAL；`blockers` 为空且其余条件满足时 `initialization=COMPLETE`；不生成业务代码、Git 或模块目录。
      模块与文件：同一 `tools/framework_core/project_docs.py` 的 `build_handoff` 与 `completion_checks`。断言在 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 1.1 的 handoff 判定与 `initialization` 解耦；交给 1.3 的批准门以同一份 `planning_refs` 指纹为准。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文下这条状态是 PARTIAL。

- [x] 1.3 批准前必须看到已确认决策和清空的未决项
      做什么：用户要批准设计时，Agent 给出的 `design-input.md` 必须有「## 已确认决策」与「## 未决项」两节，已确认决策非空、未决项是「无」。缺节就拒绝，未决项没清空也拒绝，批准后文件被改动则旧批准失效。
      阻塞于：1.2
      覆盖：BOOT-06，Scenario BOOT-06-APPROVE、BOOT-06-UNDECIDED、BOOT-06-STRUCTURE、BOOT-06-HASH
      验收：缺节时 `accept-docs --approve design=` 失败并给出 INVALID_DESIGN_STRUCTURE；未决项非「无」时失败并给出 UNDECIDED_DESIGN；两节齐全且未决项为「无」时批准成功，handoff=READY_FOR_PLANNING；改文件后重跑不带批准的 `accept-docs`，handoff 回到 NEEDS_DESIGN_APPROVAL。
      模块与文件：同一 `tools/framework_core/project_docs.py` 的 `publish_project_docs`，以及 `tools/framework_core/cli.py` 的错误码映射。断言在 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 1.2 的 `planning_refs` 指纹集合与 1.1 的 handoff 判定；交给 2.2 的路由文本引用同一对错误码。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文只校验哈希与路径，不看两节。

- [x] 1.4 无源码工程的资料能标出用户已给的目标，但不留空壳
      做什么：无源码工程在方案讨论之前也能把资料验收为完整：目标与非目标记为未核对并写明来源，设计类字段记为不适用并写明原因，不用占位内容冒充设计。
      阻塞于：1.1
      覆盖：BOOT-05 的 goal 与 non_goals 放宽句；HN-05，Scenario HN-05-NOSOURCE
      验收：goal 与 non_goals 用 NOT_VERIFIED + INFERRED + 非空 reason 时资料校验通过；其它字段用同样写法仍被拒（INVALID_EVIDENCE）；读到的资料里有来源类型、状态与原因。
      模块与文件：同一 `tools/framework_core/project_docs.py` 的 `validate_project_docs`。断言在 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 1.1 的无源码资料形状；不改变其它 capability 的证据要求。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文对 NOT_VERIFIED 一律要求证据。

- [x] 1.5 摘要与下一步指向方案讨论，不再催一份不存在的草案
      做什么：读者拿到 doctor 的中文摘要时，下一步是去做方案讨论并记录批准，而不是去确认一份初始化阶段不会写出来的草案。
      阻塞于：1.1、1.3
      覆盖：BOOT-05 的 next_action 口径；BOOT-06 的批准记录口径
      验收：handoff=NEEDS_DESIGN_APPROVAL 时摘要的「六、下一步」写确认讨论结论与清空未决项后记录批准；「三、条件性未生成」里 design-input.md 的原因是「方案讨论尚未产出结论」。
      模块与文件：`tools/framework_core/completion_summary.py`。断言在 `tests/test_completion_summary.py`。
      接口：依赖 1.2 的状态与 1.3 的批准口径。
      测试：`python3 -m unittest tests.test_completion_summary`。改正文前失败，因为现文写「确认 docs/project/design-input.md 中的设计草案」。

## 2. 方案讨论成为既有引导里的一个环节

- [x] 2.1 初始化完成后交接到方案讨论，不再因设计未批准而停住
      做什么：读者走初始化这条路由时，初始化完成就交接到日常开发里的方案讨论环节，拿到下一步；初始化失败时仍停在根因，不写修复。
      阻塞于：1.1
      覆盖：WR-07 的 `flow-01` 条目与 Scenario 初始化完成后交接到方案讨论；WR-38，Scenario 初始化不产生设计阻塞
      验收：`skill/flows/flow-01/SKILL.md` 不再出现「设计未批准时停止，不进入 flow-02。」与「设计未批准时没有下一项技能。」，改为初始化完成后下一项是 `flow-02` 的方案讨论环节；失败路径停点与「不把 tdd 写成下一项」原句仍在。
      模块与文件：框架分发库。改 `tools/framework_core/workflows/combinations.json` 里 `id` 为 `flow-01` 的对象，再用 `render_skill` 写出 `skill/flows/flow-01/SKILL.md`。断言在 `tests/test_flow_routers.py`。
      接口：交给 2.2 的是同一条链上的下一项名称；其它 flow 对象不动。
      测试：`python3 -m unittest tests.test_flow_routers`。改正文前失败，因为现文锁着旧的两句。

- [x] 2.2 `flow-02` 正文里有名有姓的方案讨论环节，点名三个技能并守住停点
      做什么：读者在日常开发这条路由里能找到一个叫「方案讨论」的环节：三个技能同时点名，按一次问一个的节奏谈，谈完写进 `design-input.md`，未决项没清空不进规格，批准后才进规格，环节本身不建账本也不写实现。
      阻塞于：2.1、1.3
      覆盖：WR-06 新增的方案讨论条目；WR-38 全部 Scenario
      验收：`skill/flows/flow-02/SKILL.md` 含「方案讨论」一节，同时点名 `brainstorming` 与 `framework-rules.md`、`codebase-design`、`domain-modeling` 与 `framework-rules.md`；正文含两节与未决项规则、批准命令、停点与不建账本；`mentions`、`catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列三处一致；路由集合仍是 `flow-01` 到 `flow-15`；其它 flow 正文与改前字节相同。
      模块与文件：同一 `combinations.json` 的 `flow-02` 对象（新增一节并按字母序加两个 `mentions`），渲染 `skill/flows/flow-02/SKILL.md`，再跑 `sync_catalog` 与 `sync_guide`。断言在 `tests/test_flow_routers.py`。
      接口：依赖 1.3 的错误码与 2.1 的下一项名称；不改 `flow-03` 至 `flow-15` 的对象。
      测试：`python3 -m unittest tests.test_flow_routers`。改正文前失败，因为现文没有「方案讨论」这一节。

## 3. 入口、技能与引导文本说同一件事

- [x] 3.1 初始化入口与初始化技能不再承诺写设计草案
      做什么：读者读初始化入口和初始化技能时，看到的是「初始化只把工程搞好，方案讨论在日常开发的方案讨论环节」，不再看到先写一份设计草案、没批准就停在草案的写法。
      阻塞于：2.2
      覆盖：BOOT-05；HN-07 的入口口径
      验收：`BOOTSTRAP.md` 第 5、6 节与 `skill/project-bootstrap/SKILL.md` 的「只有一条新需求」行、「交接」段都不再要求初始化写设计草案或停在 NEEDS_DESIGN_APPROVAL；失败路径、设计批准记录命令、`--approve design=SHA256` 的用法仍在。
      模块与文件：`BOOTSTRAP.md`、`skill/project-bootstrap/SKILL.md`。断言放新文件 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 2.2 写定的环节名称与停点；不改 `AGENTS.md` 的托管段。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文仍写「先在 docs/project/design-input.md 写需求设计草案」。

- [x] 3.2 公共流程文档、输入协议与状态词典同步
      做什么：读者在公共开发流程、输入与结果协议和状态词典里看到的完成条件、状态含义与下一步，与这次的新语义一致。
      阻塞于：3.1
      覆盖：BOOT-05、BOOT-06 的对外口径
      验收：`docs/framework/development-workflow.md` 不再写「无源码时留下设计草案」；`docs/project-intake.md` 的完成条件与 design-input 段不再把初始化与设计批准绑在一起；`docs/guide/framework-model.md` 的 handoff 与 NEEDS_DESIGN_APPROVAL 两行写明由方案讨论产生、初始化不产生；`docs/guide/daily-development.md` 的判定句同步。
      模块与文件：上面四份文档。断言放新文件 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 3.1 的措辞；不新增状态码，不动状态词典里其它词条。
      测试：`python3 -m unittest tests.test_bootstrap_design_gate`。改正文前失败，因为现文仍写「无源码时留下设计草案」。

- [x] 3.3 对外指南与工作流引导卡说同一件事
      做什么：读者读对外指南的工作流 1 章节与工作流引导卡的工作流 1、工作流 2 时，看到同一套说法：初始化不写草案，方案讨论是日常开发里的一个环节。
      阻塞于：3.2
      覆盖：WR-38 的进入条件；BOOT-05 的对外口径
      验收：`docs/guide/from-zero-to-one.md` 不再写「无源码则写设计草案」与「初始化停在 NEEDS_DESIGN_APPROVAL」；`docs/guide/workflow-guide.md` 与 `docs/guide/workflow-guide.html` 的工作流 1 提示词与「算完成 / 会被拦下」两句、以及工作流 2 的方案讨论说明逐字一致；`tools/verify-live` 的新工程期望与提示词改为初始化可完成。
      模块与文件：上面两份指南与 `tools/verify-live`。断言在 `tests/test_workflow_guide.py` 与新文件 `tests/test_bootstrap_design_gate.py`。
      接口：依赖 3.2 的口径与 2.2 的环节名称；两份引导文件的 JSON 数据块与 Markdown 必须同步。
      测试：`python3 -m unittest tests.test_workflow_guide tests.test_bootstrap_design_gate`。改正文前失败，因为现文仍写「全新项目的设计还没确认时，它给设计草案和待确认项」。

- [x] 3.4 用整库命令复核这次没有把别的路由、状态词与切分线带偏
      做什么：读者能看到整库测试、框架检查与活动 change 检查都通过；除本 change 点名的文件外，其它路由正文与托管段字节不变。
      阻塞于：1.5、2.2、3.3
      覆盖：WR-01、WR-02、WR-05、WR-16 的现有句子不被这次改写
      验收：`python3 -m unittest discover -s tests`、`python3 tools/check-framework`、`python3 tools/check-changes` 退出码为 0；`skill/flows/flow-03` 至 `flow-15` 的 `SKILL.md` 与 HEAD 字节相同；`AGENTS.md` 托管段与 HEAD 字节相同。指纹不一致时只跑 `python3 tools/update-manifest`。
      模块与文件：不新增行为。指纹失败时只刷新 `framework-manifest.json`。不改其它未归档 change。
      接口：依赖前面全部切片的实现已落盘。
      测试：上面三条命令，外加 `python3 tools/framework doctor --target . --summary`。doctor 退出码 5 记为分发库既有状态。

- [x] 3.5 把已认可的 delta 写入主规格、留下知识回执并归档本 change
      做什么：用户选定集成方式之后，本 change 的三条 delta 进入 `ledger/specs/`，需求页与回执留在活动 change，然后目录移进 `ledger/archive/`。
      阻塞于：3.4。提交、合并、推送仍等用户当次选择，不由这一步代做
      覆盖：WR-20 规格同步后的知识回执与归档；BOOT-05、BOOT-06、WR-38 进入主规格
      验收：`ledger/specs/project-bootstrap/spec.md`、`ledger/specs/host-neutral-onboarding/spec.md`、`ledger/specs/agent-workflow-routers/spec.md` 含本次 delta；活动 change 里有 `knowledge-receipt.json`；目录进入 `ledger/archive/`。
      模块与文件：主规格三份、`knowledge/project/wiki/topics/requirements/` 的需求页、`ledger/changes/move-design-discussion-out-of-bootstrap/knowledge-receipt.json`，最后移动整个 change 目录。
      接口：依赖 3.4 的全量复核；不动其它未归档 change。
      测试：`python3 tools/check-changes` 退出码 0。未勾原因写在本条：等用户当次选择集成方式，本次不自行提交或推送。
