# Changelog

## Unreleased

## 0.2.6 — 2026-12-28

- 修复分发副本丢失文件权限。根因三层：`tools/framework_core/storage.py` 的 `atomic()` 用 `tempfile.mkstemp()` 落盘（POSIX 固定 0600）而 `os.replace()` 是 inode 级替换、保留临时文件模式位，于是**所有**经 `apply_files → atomic` 写出的文件恒为 0600；`tools/framework_core/generation.py` 的 `generation_changes()` 只复制分发源文件的文本、不带模式，源文件 0755 与 0644 在复制后无法区分；变更项结构只有 `{path, before_sha256, content}`、没有 mode 概念，落盘环节接不住权限（`tools/framework_core/workflow.py` 早已对 hooks 单独 `chmod(0o755)`，是「执行位在写入链路丢失」的既有旁证）。实测受影响的已初始化工程 `.agent-framework/` 234 个文件全为 0600，其中 22 个是文档明确要求直接执行的脚本（`./render-graphs.js`、`./find-polluter.sh`、`scripts/review-package`、`scripts/sdd-workspace`、`scripts/task-brief` 等），安装副本里根本跑不起来。修复：`atomic()` 增加 `mode` 参数（未给出时 `.framework/local-state/` 用 0600、其余 0644）；变更项增加可选 `mode` 字段，`owned_changes()` 与 `apply_files()` 贯通该字段，且在「内容哈希一致但权限不同」时仍产出变更项，使已安装工程能被修复而不是被跳过；`generation_changes()` 读取分发源文件可执行位，`.agent-framework/` 副本按 0755/0644 落盘；`framework-manifest.json` 新增顶层 `executables` 键登记 26 个分发可执行文件，`tools/update-manifest` 刷新该键；`tools/check-framework` 双向校验清单与工作树的可执行位（缺执行位与多余执行位都报错，保持只读），`tools/framework_core/closure.py` 新增 `distribution_mode_problems()`、`tools/check-project` 接入第五类欠账（安装副本丢了执行位）。该函数只判定运行时包实际分发的文件：公共壳自用门禁（`check-framework`/`check-changes`/`pre-commit-check`/`prepare-release`）从不随运行时包分发，不报成缺失副本，为此在 `generation.py` 抽出 `RUNTIME_SHIPPED_FILES` 作为单一事实源。验证：新增 `tests/test_distribution_file_modes.py` 20 项；`chmod -x` 一个脚本后 `check-framework` 精确报出路径并以 1 退出、恢复后 PASS；真实工程重装后副本权限从 234×0600 变为 211×0644 + 22×0755，distribution mode 欠账归零；全量 unittest 606 项与三道门禁通过。账本 change：`ledger/archive/2026-12-27-preserve-distribution-file-modes/`。

## 0.2.5 — 2026-12-21

- 新增 `skill/project-shell-bootstrap/` 技能：每次先用 `scripts/sync-latest.py` 拉取远程最新分发（仅 fetch + `merge --ff-only`，工作树有改动或历史分叉时拒绝覆盖），再按 `BOOTSTRAP.md` 初始化工程壳，最后用只读的 `scripts/route-workflow.py` 从 `docs/guide/workflow-guide.md` 决策树推荐唯一一条工作流（`executes=false`，`next_step=RECOMMEND_ONLY`，不自动启动）。覆盖 flow-01..flow-15 的意图映射、后续链路提示与 14 项单元测试；安装指南技能数与受管文件数同步为 37 / 697，`check-framework` 的技能落地引用、清单与文档已刷新。
- 审计收口（2026-12-20）：修复测试断言与负载超时（`EXCLUDED` 现为单源，补 `.engines`、`缓存`、`reverse-work`；`invoke()` 超时 30→90 秒）；逆向工程未提交批次与安装指南文件数（683→693）收口；`tools/verify-live` 的 existing 段改为现行的 `init` → v2 分批分析 → `finalize-analysis` → `map CURRENT` 流程并本机跑通，宿主未登录时返回 `PARTIAL`（exit 5），新工程宿主段待有认证环境复跑；给全部 43 份规格的 Requirement/Scenario 回填稳定 ID 并同步 12 份知识页哈希，新增 `tools/check-traceability`、基线文件、CI 与 `pre-commit-check` 门禁；5 个只剩知识回执的活动 change 已写回执并归档。`intake` 的远程/认证/恢复未验证边界写入 `docs/project-intake.md`；roadmap 与执行计划已同步。验证：`check-framework`、`check-traceability`、`check-changes` 与全量 unittest 见 `docs/plans/2026-12-20-audit-remediation.md`。

## 0.2.4 — 2026-11-16

- 新增 `docs/plans/2026-11-15-remaining-batches-and-project-closure.md` 作为当前执行的记账：各批次实际状态、已完成的提交、阻塞与更新后的顺序。维护者 roadmap 的第 1、2 批补上当前状态，并新增第 8 批「源码发现要排除 `.worktrees/`」。**这是真实项目 `61.videohao-generator` 收口时暴露的缺陷**：框架的源码发现不认 `.gitignore`，`tools/framework_core/modules.py` 与 `tools/framework_core/analysis_batches.py` 两份完全一致的 `EXCLUDED` 都不含 `.worktrees`，于是项目内的 superpowers 工作树被当成独立模块登记（92 个源文件全是 `.superpowers/sdd/.../before-fix/` 的历史快照），污染模块目录、关系地图与资料档案，并让项目的资料无法接受。该工作树内还有 10 处未提交改动，因此不能靠删除绕过。第 8 批的边界写明：不改用 `.gitignore` 作为排除依据，只把确知的本地工作目录名写进清单。

- 知识层新增本体语义与可纠正性。两个已归档 change：`add-concept-pages-and-applicability`、`add-knowledge-correction-and-influence`。**概念页**：新增 `concept` 页面种类与 `wiki/topics/concepts/` 目录，承载适用条件、易混淆对象、工程映射、约束与验证入口；术语的**定义**仍留在 `docs/project/GLOSSARY.md` 并由人工维护，概念页用 `source_path` + `source_sha256` 指向术语表，两边互指但不互相复制。**适用条件**：知识页新增 `applies_when`、`not_applicable_when` 与六个可选字段，`problem`/`concept` 类必须有非空 `applies_when`，`problem` 类还必须有 `not_applicable_when`，`requirement` 类不强制，旧页面不追溯。**可纠正性**：页面状态增加 `superseded`/`retracted`/`needs-review`，被取代须有 `superseded_by` 指向真实存在的页，撤回须有 `retraction_reason`，作废页不再被任何页的 `applies_when` 引用。**生效追踪**：知识回执增加第二版结构 `knowledge-receipt/v2` 与 `influenced`，记录这页知识改变了哪条断言、哪个文件、哪个 task；第一版回执按老规则放行。doctor 的知识维度报告引用计数、从未被引用的页与待复核页的下游。调试纪律补失败归因五层（内容/访问/验证/流程/方法）。**页面状态不进对外指南的框架状态词典**——那本词典收的是框架自身的大写状态码，两者同名不同义；页面状态的声明处改为知识库 schema，另加机器检查守住 schema 与代码不漂移。术语接缝涉及 `knowledge-policy.md` 与 `domain-modeling/framework-rules.md` 两处独立明文，同改并加机器检查。不新增技能、不新增流程、不建本体层、不引形式化本体工具，因此不新增门禁。验证：变异检验关掉新校验后 14 项失败、恢复后 68 项全过；全量回归 486 项通过（基线 454）；六道门禁全绿。

- 新增实施计划 `docs/plans/2026-11-14-knowledge-concept-pages.md`，并在维护者 roadmap 登记第 8 批「知识层的概念语义与可纠正性」。计划把本体语义落成**可校验的字段与状态**：概念页（`concept`）入库、适用条件与不适用条件对 `problem`/`concept` 必填、结论可被 `superseded`/`retracted`/`needs-review`、知识回执记录它改变了哪条断言、调试纪律补失败归因五层。核心取向是**只扩字段、不加机制**——不新增技能、不新增流程、不建本体层、不引形式化本体工具，全部挂到 `llm-wiki` 技能、`domain-modeling` 本地层、`knowledge-policy` 与 `tools/framework_core/closure.py` 四个既有承载点，因此不新增任何门禁。术语接缝涉及 `knowledge-policy.md` 与 `domain-modeling/framework-rules.md` 两处独立明文，属行为变更，须走 OpenSpec 流程获批准，故配套 change 尚未创建，属计划 Phase 0。**本批不含任何实现代码改动**，只落盘计划与排期。

## 0.2.3 — 2026-11-09

- 新增 `agent-persona` 能力：把 Universal Agent Protocol v4.0 写入项目根 `AGENTS.md` 的 `FRAMEWORK_ENTRY` 托管段，并放在框架 `AGENTS.md` 开头；阶段表仍在标记之后。来源钉在提示词仓库 `7099de8`，只复制短协议并加壳绑定，不把该仓库做成子模块。Claude Code 与 CodeBuddy 安装同一份三个只读子代理（`uap-investigator`、`uap-challenger`、`uap-verifier`）；相对该来源，investigator 与 challenger 去掉 `Bash`，verifier 保留。不写 `CODEBUDDY.md`，CodeBuddy 不要求 hooks。doctor 状态词典不增加人格验收四态，不新建技能。能力规格已同步进 `openspec/specs/agent-persona/`，change 已归档为 `2026-11-07-add-agent-persona`。本期证明文件、安装、独立 prepare/host 运行时证据和六道门禁；跨模型效果、真实业务项目闭环与知识回流未证明。

- 新增 `native-workflow-gates` 能力：十五条工作流的只读任务路由（流程 ID 与教程「15 条一览」表逐行对应，目录与教程漂移由测试反向核对）、日常开发四类分流、新行为前置条件与 OpenSSH 签名批准核验、私有任务记录与跨会话恢复，以及 Claude Code CLI 与 Qwen Code CLI 两个原生宿主的项目级适配。流程判定、宿主执行与交付资格三轴分别记录，只用已发布状态词典的状态码；本期交付资格为 `NOT_RUN`。原生验收实测到两件事：门禁能拦住 Claude Code 的编辑（会话记录里出现门禁自己的拒绝理由、目标文件哈希不变），但代理被拦后会读随包源码、自建 ssh 密钥准备自签批准——所以信任来源改为固定系统路径 `/etc/framework/workflow-trust.allowed_signers`，且文件与所在目录必须对当前用户不可写，否则判定 `NOT_VERIFIED` 并阻断；签名私钥是否可被代理读取无法机械校验，改为在报告里如实声明。

- 工程壳收口：安装后的 `.agent-framework/AGENTS.md` 不再把项目资料链接指向空白契约 `templates/project/*`，改为纯文本指向目标项目根的 `docs/project/*`（根 `AGENTS.md` 的受管入口仍保留实际链接）；README 的 Superpowers 技能数由 11 修正为 10。两个旧 change `add-project-bootstrap-and-maps`（24/25）与 `agent-led-project-intake`（12/29）经用户决定**封存**：继续留在活动区，未勾选任务是已记录的最终缺口而非待办，详见维护者对账记录。

## 0.2.2 — 2026-11-02

- 欠账检查送达使用者项目：欠账判定下沉到 `tools/framework_core/closure.py`（随运行时载荷分发），`tools/check-changes` 改为调用它且输出与退出码不变；新增 `tools/check-project`，使用者项目装上公共包就能跑出四类欠账——未同步规格的 change、未归档的 change、失效的地图证据、未完成的初始化。默认只报告退出 0，`--strict` 才失败，避免刚接入的项目被历史欠账卡住。另附 `templates/project-ci.yml` 持续集成模板，可选片段，不自动写入用户已有配置。
- 新增 `docs/maintainer/optimization-log.md`：记录每一轮优化的起因、改动、验证证据与结论，与 roadmap 的分工是"roadmap 写还没做的，这份写做完了的"。

- **本框架自己的技能改编层第一次真正可达。** 6 个技能、7 个规则文件、1010 行的本地改编规则此前在分发包里却零指针——`AGENTS.md` 不提、`skill-policy.md` 不提、能力规格也不提，上游 `SKILL.md` 更不可能引用框架自己加的文件。结果是规格说"SHALL 保留"，而"保留"的内容在执行时不存在：seam 预确认、切片写入 change 的任务清单、两轴评审的规格来源、`INFRA_ERROR` 不是 RED，全都没被读到。现在每个带本地层的技能在阶段路由表或参考技能段里标出要一并读取的文件名，新增 `skill/local-layers.json` 登记必读层，分发结构检查双向核对"登记项存在"与"登记项被活文档提及"。
- 移除 `superpowers:using-superpowers` 的技能入口：它的职能已由阶段路由表与 `skill-policy.md` 覆盖，"哪怕 1% 可能适用就必须调用"的要求与框架"只加载本任务需要的技能"冲突。它的 `references/` 保留——上游 `executing-plans` 与 `writing-skills` 引用着那些平台适配文件。
- `superpowers:subagent-driven-development` 保留并加本地改编层：上游的任务级评审是 `matt-pocock:code-review` 两轴评审的第二套实现，implementer 还自行提交。改编层让框架的评审与集成契约占上风——评审走框架的两轴方法，implementer 不自行提交——并行实施的能力保留，两套完成判据不并存。
- `superpowers:dispatching-parallel-agents` 的阶段归属在 `AGENTS.md` 与流程契约之间统一到 WORKSPACE；`llm-wiki` 在流程契约的知识回流步骤里点名。
- 分发结构检查新增两项：每个在包内的技能必须在活文档有落点，同一技能在两处契约里的阶段归属必须一致。工具同时改为从文件系统推导技能分组计数，移除技能不再留下手写数字。

- 技能全部接上落点：阶段路由表补 `superpowers:dispatching-parallel-agents`（多个独立失败可并行分解时）、KNOWLEDGE 阶段点名 `llm-wiki`，参考技能段补 `matt-pocock:domain-modeling`（讨论领域术语与概念边界时）与 `superpowers:writing-skills`（新建技能时走"先看它失败"的验证流程）。此前 6 个技能在包内、能被调用，却没有任何触发条件——模型调用型技能的描述常驻上下文，等于每回合白付预算。对外指南第二部分新增「每条工作流用到的技能」表，读者不必翻 AGENTS.md 就能知道每条工作流的技能构成。
- `superpowers:using-superpowers` 与 `superpowers:subagent-driven-development` 建议按先例从分发包移除，理由与代价记入维护者 roadmap；本批不移除，因为移除会改变分发内容需单独确认。实施阶段的并行委派因此仍无落点，这个缺口同样已登记。

- 对外指南补齐教学层：新增《框架模型速查》集中讲清 doctor 十个维度、关系地图、交接、OpenSpec 四个区与十六种授权能力，并给出按五个域分组的完整状态词典（每条带含义与下一步）；主指南新增「15 条工作流全景与学习顺序」与「一条主线走到底」两个部分、顶部三步读法、末尾 15 题读后自检，并修正原有的分部重号。状态码全部从代码字面量提取后逐个核对存在，不凭印象书写。
- `tools/check-framework` 新增状态词表校验：指南与词典中声明的每个状态码必须在随包发布的代码里真实存在，受检的状态表须显式标记，未标记按未受检报出而不静默跳过。

- 逆向工作流支持 `reverse-scope/v2`、多轮“假设—观察—证据”记录和版本化行为契约，区分静态观察、动态观察与推断；按目标类型选择最小工具集，缺少非必需工具不阻塞已可完成的观察。
- 设备能力改为独立授权：`device-connect`、`device-observe`、`network-capture`、`device-change`、`device-rollout` 各有独立配置，并提供单设备基线、备份、试点、恢复、兼容矩阵和逐台复制状态机；默认不连接也不修改真实设备。
- 新增自适应逆向工具链：版本化逆向请求、轻量目标画像和确定性能力解析，`toolchain-plan/v1` 在真实 dry-run 中报告工具、依赖、主机、授权和网络边界；安装按版本隔离、临时区解包、完整性检查、per-tool 并发锁和原子激活；网页走受控远程获取、快照清单和经独立授权的隔离浏览器两阶段流程。真实工具、真实网站、登录态和设备仍按实际证据报告，不由离线测试替代。
- 新增产品行为观察：`reverse --request` 支持显式可选的产品行为输入和 `product-recon/v1` 私有产物，使用稳定 S/F/C/E ID，记录证据引用、provenance、置信度和未观察状态，事实、动态观察与推断保持分离。
- 新增产品观察设计交接：把有效产品视图整理为 `docs/project/design-input.md` 的待确认草案，校验结构、计划与行为契约绑定和证据新鲜度，保留稳定 ID、观察范围、置信度和来源指纹；来源冲突或人工修改时保留现状并要求重新核对。
- 新增已验证功能差距报告：读取产品观察、指定 change 的规格与任务和结构化验证证据，生成可追溯的公开报告；缺失必须 Scenario、验证失败、未运行和按策略开放的问题都不得报为通过，不用 `clone=yes`、完成百分比或总分替代验收。
- 新增交付发布候选：以固定请求绑定项目版本、源码版本、已执行构建与验证证据、公开产物和发布说明，输出 `READY`、`GAPS_OPEN` 或 `FAILED`；候选就绪只表示可进入人工发布审批，不表示已上传、打标签、部署或创建 Release。
- 新增公开市场研究交接：接收当前 Agent 按用户授权整理的结构化研究请求，绑定研究 ID、公开来源 URL、访问日期、声明内容哈希、事实、推断和局限；工具本身不联网、不抓网页，也不证明外部事实真实性。
- 新增发布渠道适配：把 READY 候选转换为具体渠道可复核的本地产物，首版支持 `github-release` 渠道，固定 `publish=NOT_RUN` 与 `execution=NOT_RUN`，不执行任何远端访问、Git 操作或真实发布。
- `doctor` 和自动 `reverse` 增加显式 `--summary` 中文摘要，统一展示结果、当前流程产物、条件性未生成、未执行与限制、提交与本机状态、下一步六部分；默认 JSON、既有退出码、授权和文件写入保持兼容。
- 补齐规格库缺失的 8 个能力规格：`project-bootstrap`、`agent-project-maps`、`module-lifecycle`、`project-readiness`、`codegraph-maintenance`、`project-intake`、`named-module-acquisition`、`host-neutral-onboarding`。它们的实现早已存在并在用，但因两个旧 change 从未归档（归档门禁需要本环境拿不到的真实宿主与跨宿主证据），规格库长期低估了工程壳自身能力。两个旧 change 继续保留在活跃区、不归档，未勾选任务仍是未验证部分的唯一权威记录；决定与审计证据见维护者对账记录。
- 新增维护者后续工作安排 `docs/maintainer/roadmap.md`：把剩余工作按价值排成七批，逐项写明是什么、为什么、怎么做、做完怎么算闭环，并单列需要环境或授权才能做的事与明确不做的事。
- 修正五处文档漂移：流程契约的完整行为变更路线摘要行漏了实现阶段的 `REGRESSION` 步（2026-09-25 首次提交即存在）；对外指南工作流 14 漏列新增的 `openspec validate --archived` 与 `check-changes` 两道门禁；`docs/guide/from-zero-to-one.md`、`docs/maintainer/release.md` 与 `README.md` 三处都写着改动前的定时发布时刻 02:00 UTC，实际调度已是 02:17 UTC。`tools/check-framework` 新增文档契约检查：实现阶段摘要行须覆盖分节声明的全部步骤、指南工作流 14 须列出 CI 实际运行的全部门禁、所有陈述发布调度时刻的活文档须与调度表达式一致（记录历史的变更日志与归档文档不参与判定）。期望值从实现阶段分节、CI 的 `run` 步骤与调度表达式推导，加门禁或改调度后检查自动跟随；CI 里出现检查不认识的步骤形态时报出，不当作"没有门禁"放过。
- 新增只读检查 `tools/check-changes`：报出任务已全部完成却仍留在活动区的 change，区分能力规格未同步与已同步未归档两种欠账。接入本地提交前检查、每次推送与拉取请求的校验、以及发布打 tag 前。
- 分发结构检查新增 markdown 强调符配平校验：按段落统计 `**` 数量，奇数即失败，避免跨行加粗被误报。
- 路径与命名对齐：技能组目录 `skill/super-powers/` 改名为 `skill/superpowers/`，与调用前缀一致；计划文档位置约定改为 `docs/plans/`，并同步更新运行时排除清单、目录归属表、测试夹具与技能内的示例路径，清理磁盘残留空目录与已失效的排除项；发布工作流 cron 由 `0 2 * * 1` 改为 `17 2 * * 1`，避开整点调度高峰。
- 统一技能的调用形态声明：补齐 code-review、codebase-design、diagnosing-bugs、tdd、writing-for-agents 的 `agents/openai.yaml`（上游原文），并把 to-tickets 改为模型调用型——它是计划阶段的主技能，Agent 必须能自主到达。`tools/check-framework` 增加形态一致性检查，只对一侧声明形态即失败。技能入口总数不变（28）。
- 引入 `matt-pocock/domain-modeling` 的词汇部分：挑战与术语表冲突的用词、锐化含糊表达、用具体场景压测概念边界、拿代码与人的说法互相核对。术语表落在 `docs/project/GLOSSARY.md`，人工维护、首个术语确定时才建立。术语表与决策记录都不进知识库——知识库存的是已验证且可复用的经验，不是项目当前的词汇；本框架也不另建 ADR 集合，决策分别落在 change 的设计产物、项目架构与约束文档、模块局部规则。技能入口由 27 增至 28。
- 设计讨论支持多分支整轮提问：若干互相独立的开放决策可一次问完整个前沿，每问附推荐答案，依赖未决答案的问题留到下一轮；需要环境事实时由 Agent 自查，不把查证转给用户。该技法改编自 mattpocock/skills 的 grilling，未新增技能入口。
- 引入 `matt-pocock:retro` 作为会话复盘技能：按导航缺口、自动化检查缺失、编码规范、steering 文件、工具经济、空转指令和信息获取七类产出改进候选，候选必须绑定会话证据，无法绑定的不记入清单。它是本框架第一个用户调用型技能，同时声明 `disable-model-invocation` 与 `allow_implicit_invocation: false`，作为调用形态机制的前向试点。复盘结果记入维护者复盘记录并逐条标注已做、已排期或待决定。技能入口由 26 增至 27。
- 评审阶段引入 `matt-pocock:code-review` 的两轴方法：规范符合性与规格符合性分轴评审并分别汇报，规范轴带固定气味基线且仓库自身规范优先，基线项记为判断项；规格来源改为当前 OpenSpec change，提交信息不充当需求；跨模块变更加评集成维度并记录版本组合。评审结论绑定实际区间、规格版本与支撑命令，重要问题闭合后重跑受影响检查，自查必须标注为自查。`superpowers:requesting-code-review` 保留为评审节奏与派发机制。技能入口由 25 增至 26。
- 计划阶段改用 `matt-pocock:to-tickets`：上游原文提供 tracer bullet 垂直切片、阻塞边与任务图、expand–contract 宽重构处理与切片粒度人审。切片与阻塞边写入当前 change 的 `tasks.md`，任务状态只有一处来源；计划文档降为细节伴随物。本地格式层保留计划文档头、任务右尺寸、逐步粒度、文件结构映射、占位符禁令与自查清单，并补入本框架对每条切片的必备字段和跨模块字段要求。原 superpowers 的计划技能下线。技能总数仍为 25，superpowers 由 12 减为 11、matt-pocock 由 4 增为 5。
- 排障阶段改用 `matt-pocock:diagnosing-bugs`：上游原文提供可判定的反馈回路门槛（能对该 bug 变红、结果确定、秒级、Agent 可无人值守）、排序且可证伪的假设、逐项对应预测的插桩、按正确 seam 写回归测试与收尾清理。本地纪律层保留 Iron Law、合理化对照表、红旗清单与「三次失败即质疑架构」的升级判据，并补入本框架的环境故障规则（INFRA_ERROR 不是 RED 也不是 PASS）与证据绑定规则。随迁根因回溯、纵深防御校验、条件等待三份技法参考、二分定位脚本、条件等待示例、四份验证材料与上游创作史。原 superpowers 的调试技能下线。技能总数仍为 25，superpowers 由 13 减为 12、matt-pocock 由 3 增为 4。
- 实现阶段改用 `matt-pocock:tdd`：上游原文提供 seam 预确认、好测试判据、垂直切片与独立真值源，本地附录保留 Iron Law、合理化对照表、红旗清单与完成核对表，并补入本框架的 seam 确认要求和重构归属——实现阶段的整理步只做当前任务必要处理，设计级重构归评审阶段。原 superpowers 的测试驱动技能下线，其合规内容与测试质量参考作为声明过的本地改编并入新技能。技能总数仍为 25，superpowers 由 14 减为 13、matt-pocock 由 2 增为 3。
- 引入 mattpocock/skills 的两个参考技能：面向 agent 的文档写作参考（context pointer 措辞、context load 与 cognitive load 双预算、渐进披露、co-location、leading word、negation 失效、no-op 指令识别）和模块内部接口设计参考（module、interface、seam、adapter、depth、leverage、locality 的用词，依赖分类、seam 纪律和“替换而非叠加”的测试策略）。两者是上游 MIT 原文副本，未做本地改写，随包分发并按来源段登记，不产生执行义务。技能入口从 23 增至 25。
- CI 门禁补齐规格校验：固定版本安装 OpenSpec CLI，分别校验活动 change 与正式规格、校验归档 change 的任务是否全部完成，并在本次改动范围内检查空白错误；发布流水线在打 tag 前跑同一套检查。PDF 产物标记为二进制，避免被当作文本 diff 而误报空白问题。
- 修复 Python 3.9 下 tar 解包不兼容，保持与 3.9 兼容的 tar stub。
- GitHub Actions 运行时升级并记录 CI 验证，`ci-workflow-maintenance` 能力规格已同步归档。
- 新增图解工作流指南 `docs/guide/from-zero-to-one.md`，覆盖 15 条主工作流、提示词模板、组合场景和故障排查；PDF 指南产物不拷入运行时载荷。

## 0.2.1 — 2026-10-26

- 重整公共工程壳目录：区分使用者指南、维护者资料与历史归档，补齐业务项目目录所有权、模块生命周期、框架升级和交付流程；旧 change 只做证据对账，不改完成状态。
- 目标项目公共包改用显式运行时白名单，不再复制维护者测试、发布工作流和历史资料；升级仅清理归属明确且未修改的旧受管残留，人工修改或归属不明时保留并报告冲突。
- 增加运行时专用 README，并检查目标公共包内相对链接，避免排除维护资料后产生失效入口。
- 逆向只加在原有工作流之前：静态观察调用 `rea analyze`，`run` 和 `network` 不执行。没有校验值的工具不阻断观察，已安装工具不重复下载。没有逆向请求时，初始化、地图、规格和开发流程不变。
- 操作说明收成一套：初始化以 BOOTSTRAP.md 为准，知识内容以 knowledge-policy 11.12 为准。历史验收、实现计划和未归档 change 标明为历史记录。
- 工程初始化建立空知识库壳 `knowledge/project/` 和 alias `project`。工程页面按设计、规格、计划、问题、模块、验证和约束分类。内容仍需确认后摄入；lint 会标出没有知识页的 raw。
- 关系地图只在缺少地图或模块结构、模块间关系变化时更新。模块内部修改保持 CURRENT，不要求重新发布。
- 增加每周 GitHub Release：校验通过且 Unreleased 有内容时递增版本、打 tag 并发布源码说明。
- 关系地图不再调用或探测特定 Coding Agent CLI。任意能读写文件并执行 Python 的当前会话按 v2 协议建图。
- CodeGraph 接受主版本 1。CLI 缺失且当次授予 `index-install` 时，把锁定版本装进目标项目 `.framework/tools/codegraph`；不全局安装，不修改 Agent 配置。已有代码 `init`，已有索引用 `sync`；受管放行列表随源码变化更新。索引 READY 不代替关系地图。
- 增加v2有界分片、逐批可恢复接收和全批聚合；覆盖绑定源码/目录/框架，保留旧v1入口。
- 增加证据化项目/模块dossier、人工正文与受管区块保护、只读模块完整替代入口及开发handoff；doctor新增documentation/coverage/initialization分层状态，新设计待批准和模块变化不会冒充完成。
- 完整初始化入口由Agent补齐资料再交接；增强真实验收探针，分别核对remote、HEAD、源码hash及资料结构，不相信宿主自述。
- 修复大小写不敏感文件系统上的链接检查、完整新工程诊断退出码、设计批准路径绑定、旧克隆 Git 环境隔离，以及模块 ID 和路径大小写冲突检测。
- 用户提供模块名称与 URL 键值对或全新需求，由当前 Agent 通过 BOOTSTRAP 选择路线；基础 prepare 不要求先建仓库、选分支或批准业务实现。
- 新增私有启动单快照、输入和目标绑定、逐模块来源版本解析与获取状态；恢复保护已有目录、人工规则和初始化后新增的模块。
- 新增当前会话分析请求/结果接收，不依赖 Codex CLI；接入、理解、开发准备与业务运行分别报告。
- 增加真实宿主 opt-in 验收入口。当前非 Codex 真实执行、跨宿主恢复和最终发布验收仍未完成，详见验收文档；本节不是已发布版本声明。

## 0.2.0 — 2026-09-25

- 新增 tools/framework：init/new/module clone/add/sync/refresh/doctor/resume，显式能力授权、无写预览、文件归属与中断恢复。
- 模块、仓库、索引分离；CodeGraph 1.6.0 精确范围适配、hooks 共存；Codex CLI 0.151.0 静态分析、证据校验及设计/实际地图分离。
- 新增 project-bootstrap 技能、完整使用教程和 opt-in tools/verify-live；现有知识脚本与写入授权保持兼容。
- macOS/Linux 离线测试与真实模型集成分开；初始化 READY 不代表业务运行验证或生产就绪。

## 0.1.0 — 2026-09-25

- 从项目工作区提取独立公共规则、21 个技能入口及支持资源，不携带项目历史和业务内容。
- 补充接入/集成/验收文档、项目及模块模板、交接与证据模板。
- 公共 llm-wiki 适配为 Python 标准库辅助实现：项目边界内 alias、明确写入确认、无自动注册、拒绝覆盖、批量部分失败可见。
- query/status/lint/graph 只读；delete/digest/crystallize 输出计划，ingest 只准备 raw，Agent 负责知识编译及验证。
- 原有本地脚本接口的行为差异以 SKILL.md 和 integrations 为准；这不是上游原版的无差异镜像。
