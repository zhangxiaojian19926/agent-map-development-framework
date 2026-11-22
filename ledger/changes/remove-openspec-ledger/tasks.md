## 1. 收口将留下的主规格

- [x] 1.1 将留下的主规格已在 `ledger/specs/`
      做什么：读者打开 `ledger/specs/agent-workflow-routers/spec.md` 能看到 WR-22 及以前的现行主规格，其中 WR-06、WR-20、WR-21、WR-22 用 absorb 的改写，WR-21 的第一条切分线是最小账本独占 proposal、delta spec、design、主规格以及新建、修订、同步、移动；WR-23 只有「评审按风险分档」这一条，并有 WR-24、改号后的 WR-25、WR-30 至 WR-36、WR-37。其余 42 个现行 capability 主规格也在 `ledger/specs/`。
      阻塞于：无
      覆盖：WR-37，Scenario 实施开始前四份近期 delta 已并入且 WR-23 只剩一条；Scenario 删除套件发生在主规格句子进入新目录之后
      验收：`ledger/specs/agent-workflow-routers/spec.md` 含且只含一条 WR-23，含 WR-24、WR-25、WR-30 至 WR-37；「OpenSpec 独占规格账本」不在该文件。目录删除以 4.2 为准，不要为这一步把已删除的目录加回来。
      模块与文件：框架分发库。写 `ledger/specs/**/spec.md`。这一步当时不删目录；目录已在 4.2 删除。
      接口：后续切片读这份主规格，不从四份 delta 再抄一遍。
      测试：`python3 -c` 清点 Requirement 编号。不执行 openspec 二进制。

- [x] 1.2 两份 2026-09-25 change 各有一句取舍
      做什么：读者在两个旧 change 目录里各看到一句留下或放弃，以及范围。
      阻塞于：1.1
      覆盖：WR-37，Scenario 实施开始前四份近期 delta 已并入且 WR-23 只剩一条
      验收：`ledger/changes/add-project-bootstrap-and-maps/disposition.md` 与 `ledger/changes/agent-led-project-intake/disposition.md` 各写明留下及范围；未勾任务不被勾上。
      模块与文件：框架分发库。只新增这两份 `disposition.md`。
      接口：阶段 4 把这两个目录连同取舍记录一起搬进 `ledger/`。
      测试：两份文件存在，且各自含「留下」。

## 2. 改清单再渲染 flow

- [x] 2.1 `flow-02` 改后主链与 `flow-08` 停句已渲染，其余 flow 正文不变
      做什么：读者读 `skill/flows/flow-02/SKILL.md` 看到改后主链：进入规格只点名最小账本的新建，装载只读四份文件，同步只写主规格，回执留下之后才移动目录。`flow-08` 停在设计对话，不创建账本 change，不把最小账本或 `to-tickets` 写成下一项。`flow-01` 与 `flow-14` 失败停点保持，正文不出现账本创建。
      阻塞于：1.1
      覆盖：WR-37，Scenario flow-02 新建只点名新建，Scenario flow-02 修订只点名修订，Scenario flow-02 装载只读四份文件，Scenario flow-02 同步只写入主规格，Scenario flow-02 归档只在回执留下之后移动目录，Scenario flow-08 不创建账本 change，Scenario flow-01 与 flow-14 的失败停点保持
      验收：`skill/flows/flow-02/SKILL.md` 与 `combinations.json` 的 flow-02 一致；`git diff` 不改写 flow-03 至 flow-07、flow-09 至 flow-13、flow-15 的正文。`python3 -m unittest tests.test_flow_routers` 先在新断言上失败，渲染后通过。
      模块与文件：框架分发库。只改 `tools/framework_core/workflows/combinations.json` 里 `flow-02` 与 `flow-08`，用 `write_routers` 渲染。`catalog.json` 与 `docs/guide/from-zero-to-one.md` 的技能列只在 distribution 检查要求时跟着改。
      接口：阶段 3 的技能停点指向这里已经写明的下一步，不手改 flow 正文。
      测试：`python3 -m unittest tests.test_flow_routers`。
      依赖顺序：1.1 的主规格句子先在。
      接口责任：`combinations.json` 拥有正文，`skill/flows/*/SKILL.md` 只消费渲染结果。
      并行边界：与 2.2 同一次改阶段表，不和其他 flow 对象并行改同一 JSON 键。
      集成验收：Scenario flow-02 装载只读四份文件。
      恢复：渲染结果与改前不一致时，只回退被改的 flow-02 与 flow-08 对象，不手改 SKILL.md。

- [x] 2.2 阶段表与流程正文是同一条改后主链
      做什么：读者看 `AGENTS.md` 标记外第 2 节和 `docs/framework/development-workflow.md` 的对应段，看到与渲染后的 flow-02 相同的下一步，不再把 OpenSpec 技能写成下一项。
      阻塞于：2.1
      覆盖：WR-21，Scenario 阶段表与流程正文同一条链；WR-37 的五条 flow-02 Scenario
      验收：人格标记字节与 `FRAMEWORK_ENTRY` 不变。两份文档的阶段表不再把 `openspec-propose`、`openspec status`、`openspec-sync-specs`、`openspec-archive-change` 写成下一项。
      模块与文件：框架分发库。改 `AGENTS.md` 第 49 行之后，以及 `docs/framework/development-workflow.md`。不改标记内字节。
      接口：消费 2.1 的改后主链句子。
      测试：`git diff -U0 AGENTS.md` 不出现标记内行；`python3 -m unittest tests.test_doc_contract` 中与阶段表相关的用例在新断言上先失败后通过。若该文件其余断言仍锁旧路径，留到 5.1 一起改完再跑整文件。

## 3. 成员技能停点指向活动 flow

- [x] 3.1 成员技能不再把 OpenSpec 技能或旧路径写成下一项
      做什么：读者读 brainstorming 的收尾时，下一步只是活动 flow 已经写明的那一个。code-review 的规格来源、to-tickets 的 `tasks.md` 路径、retro 的校验句改为 `ledger/` 或由活动 flow 宣布。探针仍停在建议，有界批准仍不直接实现。
      阻塞于：2.1
      覆盖：WR-25，Scenario brainstorming 收尾服从活动 flow；WR-36，Scenario 规格就是活动 change，Scenario 切片只写入当前 change，Scenario Execution handoff 不选择执行方式；WR-37，Scenario flow-02 新建只点名新建
      验收：`skill/openspec/` 之外，不再把六份 OpenSpec 技能写成下一项。`tdd`、`diagnosing-bugs`、`code-review` 里与账本路径无关的停点不动。
      模块与文件：框架分发库。改 `skill/superpowers/brainstorming/SKILL.md`、`skill/superpowers/brainstorming/framework-rules.md`、`skill/matt-pocock/code-review/SKILL.md`、`skill/matt-pocock/to-tickets/plan-format.md`、`skill/matt-pocock/retro/` 里点名 `openspec validate` 的句子。
      接口：下一步的句子以 2.1 渲染结果为准。
      测试：`rg` 在上述文件不再把 `openspec-propose`、`openspec status`、`openspec-sync-specs`、`openspec-archive-change` 写成下一项。

## 4. 停 CLI 并删除 OpenSpec 目录

- [x] 4.1 账本路径接到仍有调用点的代码，无调用点的 OpenSpec 入口删除
      做什么：安装与 doctor 不再提供 OpenSpec 开关。证据、特性对照、完成摘要、项目文档允许的规格路径改为 `ledger/`。宿主 preview 的文件列表不变。
      阻塞于：1.1
      覆盖：WR-37，Scenario 删除套件发生在主规格句子进入新目录之后
      验收：`ensure_openspec`、`--openspec`、config 能力位、storage 同意检查不再存在。`projection.py` 与 `routers.py` 无调用点的 `openspec` 字面量删除。`evidence.py`、`verified_feature_parity.py`、`completion_summary.py`、`project_docs.py` 的函数仍在，路径改为 `ledger/`。
      模块与文件：框架分发库。改 `tools/framework_core/adapters.py`、`cli.py`、`config.py`、`storage.py`、`hosts/projection.py`、`workflows/routers.py`、`workflows/evidence.py`、`verified_feature_parity.py`、`completion_summary.py`、`project_docs.py`。
      接口：4.2 删除目录后，这些调用点不再读 `openspec/`。
      测试：`python3 -m unittest tests.test_bootstrap_adapters` 在新断言上先失败后通过。doctor 仍退出码 5、`initialization=PARTIAL`。
      依赖顺序：1.1 已写入 `ledger/specs/`。
      接口责任：`framework_core` 拥有路径常量，flow 正文不消费这些 CLI 开关。
      并行边界：与 4.2 顺序执行，不并行删目录。
      集成验收：Scenario 删除套件发生在主规格句子进入新目录之后。
      恢复：若 preview 文件列表变化，只撤回宿主投影改动。

- [x] 4.2 `skill/openspec/` 与 `openspec/` 消失，未收口 change 仍可在 `ledger/` 查到
      做什么：仓库不再有这两棵目录。本 change、四份近期 change、两份旧 change 及其取舍记录在 `ledger/changes/` 或 `ledger/archive/`。任务未全勾或未留回执的仍在活动目录。已归档的旧 change 在 `ledger/archive/`。
      阻塞于：4.1
      覆盖：WR-37，Scenario 删除套件发生在主规格句子进入新目录之后
      验收：`test -d skill/openspec` 与 `test -d openspec` 均为假。`ledger/changes`、`ledger/specs`、`ledger/archive` 存在。`ledger/specs/agent-workflow-routers/spec.md` 仍含 WR-37。两份 `disposition.md` 仍在。宿主 preview 文件列表与改前相同。不碰 `61.videohao-generator`。
      模块与文件：框架分发库。移动 `openspec/changes/**` 后删除 `skill/openspec/` 与 `openspec/`。
      接口：5.1 的扫描根就是这里的 `ledger/changes` 与 `ledger/specs`。
      测试：目录存在性检查；`python3 tools/framework host` 的 preview 列表与改前一致。

## 5. 回执门与测试锁新目录

- [x] 5.1 完成检查扫 `ledger/`，点名旧路径的测试改为锁新目录和新的唯一下一步
      做什么：任务没勾完的活动 change 不要求回执。任务全勾、主规格已在 `ledger/specs/`、回执合格、目录进入 `ledger/archive/` 才算完成。13 个测试文件里点名 `openspec` 的断言改为锁 `ledger/` 和活动 flow 的唯一下一步。
      阻塞于：4.2
      覆盖：WR-37，Scenario 回执门扫描新目录；Scenario tasks.md 的作者与勾选时机不变
      验收：`python3 tools/check-changes` 通过，且与「有未勾任务就不要求回执」一致。`python3 -m unittest tests.test_flow_routers tests.test_check_changes tests.test_doc_contract tests.test_ci_workflows tests.test_bootstrap_adapters` 通过。不删测试。
      模块与文件：框架分发库。改 `tools/framework_core/closure.py`、`tools/check-changes`，以及 `tests/` 里点名 `openspec` 的断言。
      接口：回执仍由 `llm-wiki` 写入活动 change 的 `knowledge-receipt.json`。本切片不写回执。
      测试：先改断言使旧实现失败，再改 `closure.py` 与 `check-changes`，然后重跑上述测试。
      依赖顺序：4.2 已删除 `openspec/`。
      接口责任：`closure.py` 拥有欠账判断，`tools/check-changes` 消费它。
      并行边界：测试断言与实现顺序固定，不并行改同一断言。
      集成验收：Scenario 回执门扫描新目录。
      恢复：断言改完实现未绿时停在这一切片，不进入删测试。

## 6. 知识页与清单

- [x] 6.1 十个需求页指向 `ledger/specs/`，manifest 不再把 openspec 计为 6
      做什么：读者从需求页的 `source_path` 能打开留下的主规格。索引写明当前需求以 ledger 主规格为准，「以来源规格为准」的意思保持。
      阻塞于：5.1
      覆盖：WR-37，Scenario 回执门扫描新目录
      验收：10 个需求页的 `source_path` 都指向 `ledger/specs/<capability>/spec.md`。`framework-manifest.json` 不再有 `openspec: 6`。哈希只由 `python3 tools/update-manifest` 写出。
      模块与文件：框架分发库。改 `knowledge/project/wiki/topics/requirements/*.md`、`knowledge/project/index.md`、`framework-manifest.json`。
      接口：不改 `llm-wiki-aliases.json`，不新建知识库。
      测试：`rg source_path knowledge/project/wiki/topics/requirements`；`python3 tools/check-framework`。

- [ ] 6.2 回执留到知识步骤，本次不勾
      做什么：本 change 的需求页与 `knowledge-receipt.json` 只在按 `llm-wiki` 规则写出合格回执且主规格已同步时才勾。
      阻塞于：6.1
      覆盖：WR-37，Scenario tasks.md 的作者与勾选时机不变
      验收：没有合格回执时，本项保持 `- [ ]`。`python3 tools/check-changes` 因本项未勾而不把缺回执当成欠账。
      模块与文件：框架分发库。不伪造 `knowledge-receipt.json`。
      接口：完成条件仍是任务全勾、规格已同步、回执合格、目录进入 `ledger/archive/`。
      测试：`python3 tools/check-changes` 退出码 0，且本项仍未勾。
