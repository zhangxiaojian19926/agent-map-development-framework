## Why

起草时，六个 `generatedBy: "1.11.0"` 技能和 OpenSpec CLI 的产物图各自宣布下一步。会话会跟着这些收尾走，盖过活动 flow。`skill/openspec/openspec-propose/SKILL.md:133` 把下一项写成 `to-tickets`。`skill/openspec/openspec-sync-specs/SKILL.md:34` 先宣布正在使用哪个 change，再按 `openspec status --json` 找 delta。`skill/openspec/openspec-archive-change/SKILL.md:120` 在移动目录之前内联跑同步。本次创建本 change 时，CLI 自己打印了 `Next: openspec status`，随后 `status --json` 的 `nextSteps` 又指向 `openspec instructions`。去掉这套技能和产物图之后，下一步只由活动 flow 宣布。

起草时只有 `flow-02` 把这套技能写成必经。分工句在人格标记之外：当时 `AGENTS.md` 与 `docs/framework/development-workflow.md` 写明 OpenSpec 独占 proposal、delta spec、design、主规格，以及 propose、update、sync、archive。这两处已经改成最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动。标记止于 `AGENTS.md:48` 的 `<!-- AGENT_PERSONA_END -->`。

## What Changes

本次只写提案、delta spec 与 design。不实施。

### 本期做

完整删除 OpenSpec 套件，用一份最小账本接住它当时独占的四件事：proposal、delta spec、design、把已认可的 delta 写入主规格，以及回执留下之后移动 change 目录。这四件事现在只在 `ledger/`。

最小账本用 `ledger/` 这个短名，不叫 `openspec/`。起草时仓库根下还没有 `ledger/`；现在账本在 `ledger/`，`openspec/` 已从工作区删除。

不新增技能目录，也不保留六份 generatedBy 技能。备选「另建 `skill/ledger`，把四次操作写进一份技能」不采用：那份技能会自己宣布下一步，会话仍会跟着它走。活动 flow 是唯一宣布下一步的地方。三类目录和四次操作是账本本身。

三类目录：

- 活动 change：`ledger/changes/<name>/`
- 主规格：`ledger/specs/<capability>/spec.md`
- 归档：`ledger/archive/`

活动 change 放 `proposal.md`、`design.md`、`specs/<capability>/spec.md`、`tasks.md`，回执留下之后还有 `knowledge-receipt.json`。`design.md` 在新架构、新依赖或会改变规格的技术选择时写入；没有这些条件时不写空的 `design.md`。

四次操作：

1. 新建 `proposal.md`、delta spec，并在上述条件成立时写入 `design.md`。
2. 修订这三份里已经存在的文件。
3. 把已认可的 delta 写入 `ledger/specs/`。
4. 回执留下之后，把 change 目录移动到 `ledger/archive/`。

不带 CLI，不带 status/instructions 产物图，不带 store，不带 generatedBy 技能，也不在 `docs/` 再放一套规格。`tasks.md` 的切片正文仍只由 `to-tickets` 写。`- [ ]` 改成 `- [x]` 仍等该切片 `TASK_VERIFIED`，由 `tdd` 那一步做。回执仍由 `llm-wiki` 写入活动 change 的 `knowledge-receipt.json`。需求页 `source_path` 改指 `ledger/specs/<capability>/spec.md`。

装载不再是技能。`flow-02` 在隔离或委派条件走完之后，下一项是读这四份：`proposal.md`、delta spec、`design.md`、`tasks.md`。`design.md` 不存在就按缺文件读完，不因此去跑 CLI。

每个决定点只写一个下一步。新建、修订、同步、移动由活动 flow 点名其中一步，不把四步同时写成下一项。

### 本期不做

起草提案时不实施，当时也不删除目录。实施已按 tasks.md 做到 6.1。`openspec/` 与 `skill/openspec/` 已删除，不要恢复，不要执行 openspec 二进制。仍不提交，不推送，不归档本 change。

实施时也不做「不在这次拆的清单」里的那些事。doctor 的 `initialization=PARTIAL` 不修。

### 已核对事实

下面是起草日、删除目录之前读到的仓库状态，不是现行路径，不要照着重建，也不要把旧技能或旧 CLI 写成下一步。现行账本在 `ledger/`。

核对日的 `HEAD` 是 `675d2fa2f01ec31bf9e2b20e40a94ce81f848dea`。`main` 与 `origin/main` 指向同一提交。

知识查询已做，只读。注册表 `llm-wiki-aliases.json` 把 alias `project` 指到 `knowledge/project/`。`bash skill/llm-wiki/scripts/query.sh knowledge/project "OpenSpec 规格账本 工作流路由"` 退出码 0，命中 10 条需求页。不写知识页。不是 `NOT_CONFIGURED`。

入口只读 doctor（`python3 tools/framework doctor --target . --summary`）退出码 5：`initialization=PARTIAL`，`documentation=MISSING`，`coverage=MISSING`，`handoff=BLOCKED`，`runtime=NOT_RUN`。这是分发库既有状态。本变更不修。

路由：`skill/flows/` 里只有 `flow-02/SKILL.md` 把 OpenSpec 技能写成必经。`flow-08/SKILL.md:3`、`:11`、`:12` 点名它只为停住：不创建 OpenSpec change，也不把 `openspec-propose` 或 `to-tickets` 写成下一项。`flow-01/SKILL.md` 与 `flow-14/SKILL.md` 正文不出现 `openspec`。其余 flow 的 `SKILL.md` 不点名这套技能。

主规格 `openspec/specs/` 有 43 个 capability。`openspec/specs/agent-workflow-routers/spec.md` 写到 `WR-22`（`:454`）。没有 `WR-23` 及以后。全仓库没有 `WR-25` 至 `WR-29`。

四个近期活动 change 的实现任务已勾，回执未勾，目录里没有 `knowledge-receipt.json`，delta 未进主规格：

- `absorb-five-flow-02-practices`：delta 改写 `WR-06`、`WR-20`、`WR-21`、`WR-22`，另增 `WR-23`（`specs/agent-workflow-routers/spec.md:202`，评审按风险分档并跑一次局部快测）与 `WR-24`（`:226`）。`tasks.md:59` 的 2.2 未勾。
- `bind-skill-endings-to-active-flow`：另一条也叫 `WR-23`（`specs/agent-workflow-routers/spec.md:3`，成员技能原文服从活动路由）。`tasks.md:11` 的 2.2 未勾。
- `bind-six-cause-and-claim-checks`：`WR-30` 至 `WR-35`。`tasks.md:59` 的 2.1 未勾。
- `align-one-next-step-per-decision`：`WR-36`。`tasks.md:272` 的 2.1 未勾。该文件约 279 行。

两份 `WR-23` 不能原样并进同一条主规格。`WR-25` 至 `WR-29` 留给 `bind-skill-endings-to-active-flow` 改号：那份 delta 只有一条 Requirement，实施时改成 `WR-25`，`WR-26` 至 `WR-29` 继续空着。absorb 的「评审按风险分档」留在 `WR-23`。

另外两个活动 change 的 `.openspec.yaml:2` 都是 `created: 2026-09-25`：`add-project-bootstrap-and-maps`、`agent-led-project-intake`。本提案没有逐条比对它们的 delta。

六个技能在 `skill/openspec/`，每份 `SKILL.md:10` 为 `generatedBy: "1.11.0"`：`openspec-propose`、`openspec-update-change`、`openspec-apply-change`、`openspec-explore`、`openspec-sync-specs`、`openspec-archive-change`。`framework-manifest.json:9` 记 `openspec: 6`，`:16` 的来源是 `Fission-AI/OpenSpec`。

宿主安装器不复制 `skill/openspec`。`tools/framework_core/hosts/roster.json` 有 13 个宿主。`tools/framework_core/hosts/base.py:13` 的 `ADAPTERS` 只登记 7 个，`load_adapter` 在 `:37`。`CursorAdapter.preview`（`hosts/projection.py:261`）只写 `.cursor/skills/<flow-id>/SKILL.md` 与 `.cursor/hooks.json`。

要改的 CLI 与同意入口：`tools/framework_core/adapters.py:84` 的 `ensure_openspec`（`cli.py:400` 调用），`cli.py:31` 的 `--openspec`，`config.py:8` 的能力位以及 `:33`、`:42` 的开关，`storage.py:130` 的同意检查。`hosts/projection.py:12` 的 `MEMBER_PREFIXES` 与 `workflows/routers.py:12` 的 `MEMBER_GROUPS` 含 `openspec` 字面量，两处常量都没有调用点。删除时删掉这两行。

核对时还读到、且有调用点的路径字面量，实施时改到 `ledger/`，不把函数本身当成无调用点字面量删掉：

- `tools/framework_core/workflows/evidence.py:48` 的 `change_dir`，`:71` 调用。
- `tools/framework_core/verified_feature_parity.py:114` 与 `:141`，`parse_specs` 在 `:422` 调用。
- `tools/framework_core/completion_summary.py:83` 把缺少 `openspec` 目录写成条件性未生成。改目录名，不把 `initialization=PARTIAL` 修成完成。
- `tools/framework_core/project_docs.py:62` 允许证据路径以 `openspec/` 开头。

回执门：`tools/framework_core/closure.py:133` 递归扫描 `openspec/changes` 下的 `knowledge-receipt.json`。`outstanding_changes`（`:366`）只把任务全勾的活动 change 列为欠账：`:384` 起要求规格已在 `openspec/specs/`，否则要求回执合格，再否则要求离开活动目录进入归档。`tools/check-changes:2` 把任务全勾、规格已同步、回执合格、目录进入 `openspec/changes/archive/` 当作完成。

测试：`tests/` 里 13 个文件、80 处点名 `openspec`。集中在 `tests/test_flow_routers.py`（23）、`tests/test_check_changes.py`（15）、`tests/test_doc_contract.py`（14）、`tests/test_ci_workflows.py`（10）、`tests/test_bootstrap_adapters.py`（5）。其余 8 个文件共 13 处。

知识页：`knowledge/project/wiki/topics/requirements/` 有 10 个需求页，`source_path` 都指向 `openspec/specs/<capability>/spec.md`。索引在 `knowledge/project/index.md:10`。`agent-workflow-routers` 页 `:17` 写明当前需求以来源规格为准。索引 `:7` 写明当前需求仍以 OpenSpec 规格为准。

### 六阶段计划

1.1 至 6.1 已做完。下面各阶段里的旧目录、旧 CLI 和旧技能名是删除前的改动说明，不是下一步。不要恢复 `openspec/` 或 `skill/openspec/`，不要执行 openspec 二进制。未做的只剩 tasks.md 的 6.2。

**1. 收口 delta**

改：四份近期 change 的 delta 并入将留下的主规格文本。`bind-skill-endings-to-active-flow` 的那条 `WR-23` 改号为 `WR-25`。absorb 的 `WR-23` 保持「评审按风险分档」。`WR-24`、`WR-30` 至 `WR-36` 按原文并入，不在本 delta 里重写。两份 `2026-09-25` change 先做取舍记录。实施第一阶段必须逐条比对，留下的并入，放弃的写明范围。

absorb 的 `WR-21` 写过「不得移动三条切分线」，第一条是 OpenSpec 独占规格账本。并入时这条切分线改成最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动。后两条保持：`tasks.md` 只由 `to-tickets` 写，源码只由 `tdd` 写。

不改：`skill/`、`combinations.json`、测试、`closure.py`、知识页、`openspec/` 目录的删除。不勾这四份 change 的回执项，不在这一阶段移动它们的目录。

验收：将留下的主规格里 `WR-23` 只有一条定义；`WR-24`、`WR-30` 至 `WR-36` 在；`WR-25` 是改号后的「成员技能原文服从活动路由」；两份旧 change 各有一份取舍记录，记录写明留下或放弃的范围。

风险：两份 `WR-23` 原样抄进同一文件会得到同一个编号的两条定义。取舍记录若只写「以后再看」，第二阶段会把未决 delta 和已决句子一起搬走。

**2. 改 `combinations.json` 再渲染**

改：`tools/framework_core/workflows/combinations.json` 里 `flow-02` 的 `mentions`（`:43` 至 `:48` 的六份 OpenSpec 技能）和正文（`:69`、`:87`、`:96`–`:97`、`:104`–`:105`、`:112`–`:113`、`:121`–`:122`、`:125`、`:131`–`:133`、`:141`–`:142`）。`flow-08` 的 `purpose`（`:233`）与「不创建 OpenSpec change」那句（`:241`）改成不创建账本 change，并且不把最小账本或 `to-tickets` 写成下一项。然后用 `tools/framework_core/workflows/routers.py:35` 的 `write_routers` 渲染。同一次改 `AGENTS.md:89` 起的第 2 节（标记外）和 `docs/framework/development-workflow.md:22`、`:42`、`:102`、`:128`、`:131`，使阶段表与改后主链一致。

不改：`AGENTS.md:1` 至 `:48` 的人格标记字节，含 `:47` 的 `FRAMEWORK_ENTRY` 句。不手改 `skill/flows/*/SKILL.md` 后再渲染。`flow-01` 的失败停点保持 `combinations.json:15` 与 `:22` 的原意。`flow-14` 保持 `:340`。`flow-03` 至 `flow-07`、`flow-09` 至 `flow-13`、`flow-15` 的对象不改。

验收：渲染后的 `skill/flows/flow-02/SKILL.md` 与清单一致，主链是下面的改后主链。`flow-01` 与 `flow-14` 的正文仍不出现账本创建。`flow-08` 仍停在设计对话。`python3 -m unittest tests.test_flow_routers` 在这一阶段的新断言上先失败、改完后通过。不执行 openspec 二进制。

风险：手改 flow 正文会被下一次 `write_routers` 盖掉。`write_routers` 会重写全部十五条；其余对象一字不改，渲染结果才与改前一致。

**3. 改技能停点**

改：仍在宣布 OpenSpec 技能名的成员技能。核对到的是 `skill/superpowers/brainstorming/SKILL.md:103` 与 `:245`，以及 `skill/superpowers/brainstorming/framework-rules.md:11`、`:13`、`:15`。这些句子改成只指向活动 flow 已经写明的那一个下一步，不再把 `openspec-propose` 写成可以跟着走的收尾。

不改：六份 `skill/openspec/*/SKILL.md` 不在这一阶段改收尾。它们在下一阶段整目录删除。不改 `flow-02` 正文（那是上一阶段的渲染结果）。不改 `tdd`、`code-review`、`to-tickets` 里与账本无关的方法句。

验收：`skill/` 下除即将删除的 `skill/openspec/` 外，不再把六份 OpenSpec 技能写成下一项。brainstorming 仍是澄清的唯一下一项，探针仍停在建议，有界批准仍不直接实现。

风险：只改 `framework-rules.md`、留下 `SKILL.md:103` 的技能名，会话仍会读到旧收尾。

**4. 停 CLI 并删除目录**

先把将留下的主规格句子写入 `ledger/specs/`。句子进目录之后，才删除 `skill/openspec/` 与 `openspec/`。

改：`adapters.py:84` 的 `ensure_openspec` 与其在 `cli.py:13`、`:400` 的引用；`cli.py:31` 的 `--openspec` 以及 `:69`、`:109`、`:137`、`:149`、`:161`、`:174`、`:332` 的传递；`config.py:8`、`:33`、`:42`；`storage.py:130`。删掉无调用点的 `projection.py:12` 与 `routers.py:12`。把上一节列出的 `evidence.py`、`verified_feature_parity.py`、`completion_summary.py`、`project_docs.py` 路径改到 `ledger/`。建立 `ledger/changes`、`ledger/specs`、`ledger/archive`。

不改：宿主 preview 的文件列表。不改 `load_adapter` 的 7 个登记和 `roster.json` 的 13 个宿主。不把 `initialization=PARTIAL` 修掉。不碰 `61.videohao-generator`。

验收：仓库里不再有 `skill/openspec/` 与 `openspec/`。`ledger/specs/agent-workflow-routers/spec.md` 已含将留下的句子，包括本 change 的 `WR-37`。`python3 tools/framework host` 的 preview 文件列表与改前相同。doctor 仍是退出码 5、`initialization=PARTIAL`。

风险：句子还没进 `ledger/specs/` 就删 `openspec/`，主规格会空窗。`completion_summary.py:83` 若留着旧目录名，doctor 摘要会多一条「尚未进入 OpenSpec」的条件项；改的是这条文案所指向的目录，不是 PARTIAL 本身。

**5. 换回执门与测试**

改：`tools/framework_core/closure.py` 的扫描根从 `openspec/changes`（`:133`、`:369`）和 `openspec/specs`（`:72`、`:285`、`:342`、`:370`、`:386`）换成 `ledger/changes` 与 `ledger/specs`。活动 change 扫描继续跳过归档目录。回执引用计数继续递归扫 `ledger/changes` 下的 `knowledge-receipt.json`，因此 `ledger/archive/` 里的回执仍被数到。任务全勾才要求回执。`tools/check-changes:2` 的完成条件改成：任务全勾、规格已同步进 `ledger/specs/`、回执合格、目录进入 `ledger/archive/`。

测试改上面 13 个文件里点名 `openspec` 的断言，使它们锁新目录和新的唯一下一步。

不改：回执的写入者。仍是 `llm-wiki`，仍写在活动 change 的 `knowledge-receipt.json`。不改「任务没勾完就不要求回执」。不在这一阶段改知识页正文。

验收：`python3 tools/check-changes` 对一个任务全勾、尚未归档、没有合格回执的 `ledger/changes/<name>/` 报欠账；目录进入 `ledger/archive/` 且回执合格、主规格已在后，不再把该 change 当成活动欠账。`python3 -m unittest tests.test_check_changes tests.test_flow_routers tests.test_doc_contract tests.test_ci_workflows tests.test_bootstrap_adapters` 通过。

风险：只改 `check-changes` 的说明、留下 `closure.py` 的旧路径，完成判断仍扫 `openspec/changes`。只改五份集中测试、留下其余 8 个文件的 13 处点名，全量测试会在旧字符串上失败。

**6. 知识页与 manifest**

改：10 个需求页的 `source_path` 与页内来源句，改为 `ledger/specs/<capability>/spec.md`。`knowledge/project/index.md:7` 改为当前需求以新的主规格为准。`agent-workflow-routers` 页 `:17` 的「以来源规格为准」保持这个意思，来源路径改掉。`framework-manifest.json:9` 的 `openspec: 6` 去掉。`:16` 的 `Fission-AI/OpenSpec` 来源项随六份技能删除一起从技能计数中拿掉；文件哈希用仓库已有的 `tools/update-manifest` 更新，不手写哈希。

不改：别的知识页种类。不新建知识库，不改 `llm-wiki-aliases.json`。不把 doctor PARTIAL 写进知识页当成已修好。

验收：10 个需求页的 `source_path` 都指向 `ledger/specs/` 下的 `spec.md`。`framework-manifest.json` 不再把 `openspec` 计为 6。只读查询仍能命中 `agent-workflow-routers` 需求页。

风险：只改索引、不改页内 `source_path`，页仍指向已删除的 `openspec/specs/`。手改 manifest 哈希会和 `update-manifest` 的结果不一致。

### 改前主链与改后主链

改前，`flow-02` 新行为（`AGENTS.md:95` 至 `:107`，以及 `skill/flows/flow-02/SKILL.md` 的「下一项」）：

diagnosing-bugs → brainstorming → openspec-propose 或 openspec-update-change → to-tickets → 隔离或同一委派条件 → openspec status --json、openspec instructions apply --json、读完全部 contextFiles → tdd → code-review → verification-before-completion → 只读分支事实 → finishing-a-development-branch → openspec-sync-specs → llm-wiki → openspec-archive-change

改后：

diagnosing-bugs → brainstorming → 最小账本只写 proposal、delta spec、design → to-tickets → 隔离或同一委派条件 → 读四份文件 → tdd → code-review → verification-before-completion → 只读分支事实 → finishing-a-development-branch → 最小账本把 delta 写入主规格 → llm-wiki → 最小账本移动目录

读四份文件是 `proposal.md`、delta spec、`design.md`、`tasks.md`。同步那一步只写主规格，不移动目录。移动目录只发生在回执留下之后。

### 工作流改进

1. 六份 generatedBy 技能和 CLI 的 status/instructions 产物图退出之后，下一步只由活动 flow 写明。
2. 规格账本收成 `ledger/` 的三类目录和四次操作，没有 CLI、store，也没有第二套 `docs/` 规格。
3. 新建、修订、同步、移动在每个决定点只被点名一次，四步不会同时成为下一项。
4. 进入实现前的装载改为读活动 change 里的四份文件，不再是一份技能，也不再跑 status 与 instructions。
5. 回执门改为扫描 `ledger/changes`；任务全勾才要求 `knowledge-receipt.json`，完成仍要规格已同步且目录进入 `ledger/archive/`。
6. 删除 `skill/openspec` 与 `openspec/` 排在主规格句子已经写入 `ledger/specs/` 之后，账本不会先空掉。

### 不在这次拆的清单

- `tdd` 的 RED、GREEN、这一轮秒级检查和局部快测。
- `code-review` 的发现只进交付报告，不往 `tasks.md` 追加切片。
- brainstorming 仍是澄清的唯一下一项。
- 探针停在建议。
- 有界批准不直接实现。
- `verification-before-completion` 仍是声称验证通过的那一步。
- finishing 前的只读分支事实。
- `llm-wiki` 仍写需求页、适用问题页和回执。
- 15 条 flow，一条请求只命中一个。
- 委派条件：用户已授权且宿主提供子代理；否则主 Agent 自己做 `tdd` 和 `code-review`，并写明未委派。
- `executing-plans` 不是实现器。
- 人格标记（`AGENTS.md:1` 至 `:48`）与 `FRAMEWORK_ENTRY`。
- `flow-01` 失败停在红信号、最小复现和根因，不写修复（`skill/flows/flow-01/SKILL.md:11`、`:16`）。
- `flow-08` 不创建账本 change，也不把最小账本或 `to-tickets` 写成下一项。
- `flow-14` 失败不写修复（`skill/flows/flow-14/SKILL.md:12`）。
- doctor 退出码 5 与 `initialization=PARTIAL`。
- `61.videohao-generator`。
- 13 个宿主的 preview 文件列表。

### 工作量

下列是估算，不是实测。

| 阶段 | 估算 | 主要分量 |
|---|---|---|
| 1. 收口 delta | 1.5 人日 | 四份近期 delta、`WR-23` 改号、两份 2026-09-25 change 的逐条比对 |
| 2. 清单再渲染 | 1 人日 | `flow-02` 长正文、阶段表、`development-workflow.md` |
| 3. 技能停点 | 0.5 人日 | brainstorming 的 `SKILL.md` 与 `framework-rules.md` |
| 4. 停 CLI 并删目录 | 1.5 人日 | 先写入 `ledger/specs/`，再停入口、改有调用点的路径、删目录 |
| 5. 回执门与测试 | 2 人日 | `closure.py`，13 个测试文件、80 处点名 |
| 6. 知识页与 manifest | 0.5 人日 | 10 个需求页的 `source_path`，manifest 计数与 `update-manifest` |
| 合计 | 约 7 人日 | 阶段 1 的旧 change 比对若放弃面很大，会超过这个估算 |

### BREAKING

已经按 `openspec-propose`、`openspec status`、`openspec-sync-specs`、`openspec-archive-change` 做的会话，改为改后主链上的唯一下一步：

- 新建规格时，下一项只是最小账本的新建，不再跑 `openspec-propose` 或 `openspec status`。
- 修订已有提案时，下一项只是修订那三份规格文件。
- 进入实现前，下一项只是读四份文件，不再跑 `openspec status --json` 与 `openspec instructions apply --json`。
- 用户选定集成方式后，下一项只是把已认可的 delta 写入 `ledger/specs/`，不再跑 `openspec-sync-specs`。
- 回执留下之后，下一项只是把目录移动到 `ledger/archive/`，不再跑 `openspec-archive-change`。

## Capabilities

### New Capabilities

无。不新造与 `agent-workflow-routers` 竞争的规格。

### Modified Capabilities

- `agent-workflow-routers`：新增 `WR-37`。OpenSpec 套件退出必经路径，规格账本改为最小账本。不重写 `WR-23` 至 `WR-36` 的正文。

## Impact

- 13 个宿主共用 `skill/`（`tools/framework_core/hosts/roster.json`）。宿主 preview 的文件列表不变：安装器复制的是 flow 路由，不是 `skill/openspec`。
- `load_adapter` 仍只登记现在的 7 个宿主。名册仍是 13 个。
- 不碰 `61.videohao-generator`。
- 不改 `AGENTS.md:1` 至 `:48` 的人格标记字节，不改 `FRAMEWORK_ENTRY` 托管段。
- doctor 退出码 5、`initialization=PARTIAL` 不修。`documentation=MISSING`、`coverage=MISSING`、`handoff=BLOCKED`、`runtime=NOT_RUN` 同样不修。
- 实施会删除 `skill/openspec/` 与 `openspec/`，并新增 `ledger/`。这发生在主规格句子进入 `ledger/specs/` 之后。
- 完成检查的扫描根从 `openspec/changes` 改为 `ledger/changes`。`tools/check-changes` 的完成条件跟着改。
- 10 个需求页的 `source_path` 改指新的主规格文件。
