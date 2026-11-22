# 后续工作安排

> 维护者计划。每项写明是什么、为什么、怎么做、做完怎么算闭环。
> 不收录已完成的工作；历史证据见[归档](../archive/)与[优化记录](optimization-log.md)。

## 怎么用这份计划

- **一批一个最小账本 change**，走完整闭环：建 change → 实施 → 门禁 → 同步规格 → 回执 → 移入 ledger/archive → 提交推送 → CI 双平台绿。
- **按价值排序，不按依赖排序**。只有真正被阻塞的项才往后放。
- **闭环判据是门禁通过，不是"看起来做完了"**。判据不明确的项，先把判据写清楚再动手。
- **做完了的写进[优化记录](optimization-log.md)**，那里记起因、改动、验证证据和结论。

每批的门禁：

```bash
python3 tools/check-framework
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 tools/check-changes
git diff --check <base>...HEAD
```

`python3 tools/pre-commit-check` 是这些门禁在本地的一次性版本，提交前跑它，提交后跑 `--committed`。

---

## 1. 真实项目接入验证（最高优先，项目已授权为 `61.videohao-generator`）

**是什么**：拿一个真实的业务项目跑一遍完整接入——`BOOTSTRAP.md` 的通用入口、模块下载、关系地图、资料生成、规格与实现、评审、验证、交付。

**当前状态（2026-11-15）**：项目已授权为 `61.videohao-generator`。已完成两步：

- 项目侧 `e41bf75`：四个已完成 change 的实现与验收证据进版本库（业务代码、测试、资产、验收报告），安装载荷升级到当前分发版；`pytest tests` 563 passed, 1 skipped。
- 项目侧 `fc412ba`：六个能力规格当时同步进该项目的规格目录（该提交记录的路径是 `openspec/specs/`）。本仓库现行规格目录是 `ledger/specs/`，不要在本仓库重建旧目录。

**余下**：写需求页与 `knowledge-receipt/v2` 回执 → 归档四个 change → `check-project` 不再报欠账。资料接受被一个框架侧缺陷卡住，见第 8 批。详细状态与顺序见 [`docs/plans/2026-11-15-remaining-batches-and-project-closure.md`](../plans/2026-11-15-remaining-batches-and-project-closure.md)。

**为什么**：**这份计划最初写错了前提。** 当时写的是"所有证据都来自它自己和自己造的合成样例，没有一项在真实项目上跑过"。2026-11-01 复查后确认不对：工作区里有四个真实项目接过公共壳——`61.videohao-generator`（207 个源文件、101 个测试文件，5 个 change、69 个已完成任务）、`23.auto_cut`（1 个 change、7 个已完成任务）、`prntscr-web`（逆向项目，6 份真实逆向分析）、`64.onzon`（Swift/iOS，3 个模块、13 个源文件）。`docs/guide/from-zero-to-one.md` 的图文版验证记录也早于这次复查。

**但没有一个走完闭环**，这才是真问题：videohao 与 auto_cut 当时的规格目录与归档目录全空（观察到的路径是 `openspec/specs/` 与 `openspec/changes/archive/`），doctor 一律报 `initialization=PARTIAL` 与 `handoff=READY_FOR_PLANNING`。那两条路径不是本仓库的现行账本，本仓库也不把 `initialization=PARTIAL` 修成完成。onzon 也一样——它的 `documentation` 因仓库新增了工程壳自身而变成 `STALE`。videohao 还有 43 项改动从未提交，两个 change 目录从未进 git。**"做"发生了，"收"没发生。**框架的成熟度不能靠技能数量量，只能靠真实项目里闭环的数量。

**怎么做**：
1. 你提供一个真实项目（仓库地址或本地路径）与模块划分——或者授权直接用 `61.videohao-generator` 收口。
2. 用当前 `main` 做一次完整接入，过程产物落在项目里，不污染本仓库。
3. 按 `docs/guide/from-zero-to-one.md` 的 15 条工作流走一遍真实任务，而不是走初始化。
4. 走完把规格同步进 `ledger/specs/`、把 change 移入 `ledger/archive/`，让 doctor 不再报 PARTIAL。

**工具已经就位**：2026-11-01 交付的 `tools/check-project` 随公共包分发，使用者项目装上就能自己跑出欠账清单。缺的是**在真实项目上真的走一遍收口**——那一步要写目标仓库，步骤与实测现状见 [`docs/plans/2026-11-01-project-closure-check.md`](../plans/2026-11-01-project-closure-check.md)。

**闭环判据**：真实项目完成一次新行为（规格 → 计划 → 实现 → 评审 → 验证 → 集成），**并且**规格已同步、change 已归档、doctor 不再报未完成状态；接入过程中的问题被逐条记为 change 或修复。

**阻塞**：项目已授权。剩下的阻塞是第 8 批的框架缺陷，不是环境问题。

---

## 2. 知识回流机制的真实验证

**是什么**：在本仓库（或接入的项目）里真正跑一次 llm-wiki 的知识回流：解决一个问题 → 判定归属模块 → 摄入 → 校验 → 下次检索得到。

**当前状态（2026-11-15）**：机制已具备但内容还是空的。壳侧 `7f2e4e8` 给知识回执加了第二版结构 `knowledge-receipt/v2` 与 `influenced`（这页知识改变了哪条断言、哪个文件、哪个 task），并给知识页加了适用条件、可纠正状态与概念页。项目侧 `61.videohao-generator` 的知识库八个目录仍全空，只有 `requirements/` 有内容。

**待写真实问题**：框架的源码发现不排除 `.worktrees/`，把项目内的 superpowers 工作树当成了独立模块（详见第 8 批）。这个问题的证据、影响与修法都已查清，正好是知识回流要记录的第一条真问题。

**怎么做**：
1. 挑一个已解决的真问题（例如本次会话里的"keychain 阻塞推送"或"引入技能漏带 agents/openai.yaml"）。
2. 按知识策略判定归属与授权，摄入对应模块库。
3. 换一个会话验证检索得到，且确认 `ingestion` 状态与实际一致。

**闭环判据**：知识页、索引与日志都真实存在且被检索命中；写入授权被明确记录。

---

## 3. `tools/verify-live` 的真实验收复跑

**是什么**：跑一次显式开启的真实验收探针（`tools/verify-live`）。

**为什么**：它覆盖接入、初始化、规格校验与 doctor 路径，是唯一对真实源码做端到端验收的工具。0.2.0 之后没有再跑过。

**边界要说清楚**：它**不覆盖**这轮改动落到的计划、评审、测试三个阶段的技能绑定。那三处目前只有契约测试与人工走查，没有端到端探针。想补的话是另一项（第 4 项）。

**闭环判据**：一次真实运行的完整输出，且失败项逐条归因。

---

## 4. 计划与评审阶段的端到端探针

**是什么**：给 `tools/verify-live` 增加对计划阶段（切片写入 `tasks.md`、阻塞边）与评审阶段（两轴评审、Spec 轴来源是账本 change）的探针。

**为什么**：这轮把计划阶段的核心产物从"计划文档里的微步骤"改成了"`tasks.md` 里的垂直切片加阻塞边"，把评审阶段从"单评审者"改成"双轴"。两处都是**流程语义**的改动，却只有契约测试覆盖——契约测试能证明配置写对了，证明不了流程跑得通。

**怎么做**：仿照现有的 `spec-validation`、`new-doctor` 步骤，加两个合成步骤：一个构造一个含阻塞边的 change 并检查切片写入与覆盖度，一个构造一次双轴评审并检查两轴分别产出。

**闭环判据**：新步骤在 `verify-live` 里通过，且覆盖"规格来源缺失时如实报无可用规格"这条分支。

---

## 5. 规格库与阶段路由的一致性复核

**是什么**：把 `ledger/specs/` 的能力规格与 `AGENTS.md` 的阶段路由表逐条对照，找出"规格存在但没有阶段用它"和"阶段用了但规格缺失"。

**为什么**：规格库和阶段表是两套手工维护的真相，这轮连续替换技能时已经出现过偏差（`AGENTS.md` 里"另有两个参考技能"在 matt-pocock 扩到 8 个后就过时了，靠人读出来的；2026-11-01 又出现"引入 `domain-modeling` 却没接路由"）。32 份规格对 11 行阶段表，人工对不完。

**怎么做**：写一个只读核对工具——读阶段表里点名的技能，反查它们对应的能力规格；读规格的 capability 名，反查它属于哪个阶段。报出对不上的。

**闭环判据**：核对工具进 CI，差异为零。

---

## 6. 15 条工作流指南与现技能的一致性复核

**是什么**：复核 `docs/guide/from-zero-to-one.md` 的 15 条工作流在技能替换后是否还准确。

**为什么**：这轮换掉了实现、计划、排障、评审四个阶段的技能，指南里 15 条工作流的提示词与流程描述可能已经与实际路径不一致。初步扫过，指南用的是通用表述（"TDD"）而不是技能名，所以看起来一致——但那是抽样，不是复核。

**现在有了落点**：2026-11-01 的技能接线批次给指南第二部分补了「每条工作流用到的技能」表，15 条工作流与阶段路由表的对应关系第一次写下来了。逐条走查可以从这张表开始，差异会被具体到"这条工作流背后该站哪个技能"，而不是笼统的"看起来一致"。

**闭环判据**：15 条工作流逐条走查，每条要么确认一致，要么记录差异并修。

---

## 7. 技能路由的核对方法（本轮教训）

**是什么**：判断一个技能"有没有落点"，必须扫**全部活文档**，不能只扫常驻的那一份。

**为什么**：2026-11-01 上一轮基于只扫 `AGENTS.md` 的不完整扫描，得出"6 个技能没有落点"，并建议移除 `superpowers:subagent-driven-development`。全量扫描活文档后结论完全不同：

- `superpowers:subagent-driven-development` 与 `superpowers:dispatching-parallel-agents` 在 `docs/framework/development-workflow.md` 第 6 节早已有委派落点，只是不在 `AGENTS.md` 的路由表里。
- 真正无落点的只有 `superpowers:using-superpowers` 一个。
- `superpowers:dispatching-parallel-agents` 是**两处归属不同**（路由表写 DISCOVERY、流程契约写 WORKSPACE），不是没落点。

**已经改正**：`using-superpowers` 的技能入口已移除，`references/` 保留（上游 `executing-plans` 与 `writing-skills` 引用着那些平台适配文件）；`dispatching-parallel-agents` 的归属统一到 WORKSPACE；`subagent-driven-development` 保留，并加了本地改编层，让框架的评审与提交契约占上风，不再引入第二套评审实现。

**怎么防复发**：`tools/check-framework` 现在会核对每个在包内的技能是否在活文档里有落点，以及同一技能在两处契约里的阶段归属是否一致。归属不一致会被报出。

**闭环判据**：核对工具进 CI 且差异为零。

---

## 8. 源码发现要排除 `.worktrees/`（真实项目暴露的缺陷）

**是什么**：把 `.worktrees` 加进源码发现的排除清单，让项目内的 superpowers 工作树不再被当成独立模块。

**为什么**：这是 2026-11-15 在 `61.videohao-generator` 收口时暴露的**真实缺陷**，不是设想。项目的模块目录里多了一个 `module-eb717aae36`，路径 `.worktrees/feishu-preflight`，92 个源文件全是 `.superpowers/sdd/2026-10-24-feishu-preflight/*/before-fix/` 下的历史快照副本。

根因在 `tools/framework_core/modules.py` 与 `tools/framework_core/analysis_batches.py` 各有一份 `EXCLUDED`。两份内容完全一致，但都不含 `.worktrees`：

```
EXCLUDED = {'.git', '.framework', '.agent-framework', '.codegraph', '.agents',
            'node_modules', 'dist', 'build', 'coverage', '__pycache__', '.venv', 'venv'}
```

框架的源码发现**不认 `.gitignore`**，而项目的 `.gitignore` 明明写着 `.worktrees/`。后果是幻影模块污染模块目录、关系地图、资料档案与覆盖统计（376 个"源文件"里有 92 个是工作树快照），并直接让项目的资料无法接受——档案必须覆盖目录里的每个模块。

**为什么不能靠删工作树绕过**：`61.videohao-generator/.worktrees/feishu-preflight` 里有 10 处未提交改动与一个未跟踪的计划文档，删它就是毁掉未完成的工作。

**怎么做**：
1. 开一个账本 change，声明"源码发现排除清单要包含工作树目录"。
2. 在两份 `EXCLUDED` 里加入 `.worktrees`（保持两份一致——它们今天完全相同）。
3. 加回归用例：构造一个带 `.worktrees/` 的工程，断言其中的文件不进模块目录、不进覆盖统计。
4. 同步规格、写知识回执、归档 change。
5. 用修好的壳重新刷新 `61.videohao-generator` 的目录，幻影模块应当消失，资料随即可以接受。

**闭环判据**：带 `.worktrees/` 的工程不再产出幻影模块；`61.videohao-generator` 的模块目录只剩真实业务模块，`initialization` 回到 `COMPLETE`。

**边界**：不改用 `.gitignore` 作为排除依据——发现阶段跑在索引之前，依赖 git 会引入另一种耦合。只把确知的本地工作目录名写进清单。

---

## 需要环境或授权才能做的事

| 事项 | 阻塞在哪 |
|---|---|
| 真实宿主 / 跨宿主恢复证据 | 需要对应的宿主环境与授权；两个旧 change 的归档门禁依赖它 |
| 私有源认证 | SSH 接口有离线回归，真实私有源未验收；HTTPS credential helper 不自动加载 |
| 真实设备 / 部署 | 框架不预建业务设备适配器，需具体项目提供 |
| 概念页的真实试写 | 概念页要写在一个真实项目里才有意义；本仓库是分发侧，不产生业务术语 |

这些不是仓库能自己解决的，写在这里是为了别被当成"待办"漏掉。

---

## 明确不做（附理由，避免反复讨论）

- **不引入上游的编排型技能**（`to-spec` / `implement` / `implement-spec` / `wayfinder` / `triage` / `setup-matt-pocock-skills`）：它们是与最小账本竞争的规格体系，且依赖 issue tracker。
- **不引入上游的 issue-tracker 依赖族**（`ask-matt` / `grill-with-docs` / `improve-codebase-architecture` / `teach` / `to-questionnaire` / `wait-what` / `harness` 等）：路由目标不存在或是个人工作流形态。
- **不引入上游 `misc/`（4 个）与 `in-progress/`（7 个）**：上游自述冻结或未稳定。
- **不建独立 ADR 集合**：账本 change 的 design 产物与 `docs/project/architecture.md` 已经是决策记录，再来一套就是第二个来源。
- **不追溯改造既有技能的形态声明**：形态机制前向落地，新技能按需选用，存量技能保持现状。
- **不建本体层、不引 OWL 2 / SHACL / 图数据库**：工程壳已是三层结构，本体落在语义层与经验层；形式化工具不是当前需要，"连接更多节点"与"表达更准确的关系"也不是同一个目标。
- **不把术语表搬进知识库**：那是推翻既定规则而不是集成。术语表继续留在 `docs/project/` 管定义，知识库以 concept 页管扩展语义，用来源哈希双向锚定。
- **不拿外部文章的单个效果数字当本工程的验收标准**：无样本量、无置信区间、无分层对照、成本未披露的数字只能当方向性信号。

---

## 本轮已完成

| 批次 | 内容 | 证据 |
|---|---|---|
| 0 | `matt-pocock/code-review` 双轴评审 | `bd08518` |
| 1 | `matt-pocock/retro` 与首份复盘记录 | `774a1cf` |
| 2 | grilling 的 frontier 整轮提问并入 brainstorming | `cb336f4` |
| 3 | `matt-pocock/domain-modeling` 与知识边界 | `dbb3fea` |
| 4 | 调用形态统一与一致性断言 | `57a5012` |
| 5 | 路径与命名对齐、发布调度避让 | `02a9558` |
| 6 | "完成但未归档"检查与 markdown 强调符校验 | `b73b3d0` |
| 7 | 后续工作安排 roadmap 本身 | `195a7db` |
| 8 | 文档契约检查：摘要行、门禁清单、发布时刻三处漂移修正 | `7debe82` |
| 9 | 指南教学层：模型速查、全景与学习顺序、主线走查、读后自检、状态词表校验 | `6f86f66` |
| 10 | 使用者项目收口检查的规划（`2026-11-01-project-closure-check`，停在 SPEC 阶段） | `57d007b` |
| 11 | 技能全部接上落点，指南补「每条工作流用到的技能」表 | `92e4c1c` |
| 12 | 本地改编层可达化：登记 + 指针 + 双向核对；移除 using-superpowers 入口；统一委派技能归属 | `deffeb1` |
| 13 | 收口检查送达使用者项目：`framework_core/closure.py` + `tools/check-project` + CI 模板 | `3a1d072` |
| 14 | 原生工作流门禁：十五条目录 + 只读路由 + 批准核验 + 任务记录 + Claude Code / Qwen Code 两个宿主适配；原生验收实测出信任锚点可被代理改写，据此加 WF-08 | `6d18fa1` |
| 15 | 知识层的概念语义与可纠正性：概念页、适用条件、可纠正状态机、v2 回执与失败归因五层；两个 change 已归档 | `7f2e4e8` |

证据索引：[归档的 change](../../ledger/archive/)与[复盘记录](retro-findings.md)。
