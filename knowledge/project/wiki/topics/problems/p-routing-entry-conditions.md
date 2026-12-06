---
type: problem
artifact_kind: problem
created: 2026-12-06
confidence: EXTRACTED
status: verified
module_ids: []
source_path: ledger/archive/2026-12-06-align-fifteen-workflows-with-reality/verified-problem.json
source_sha256: 5fba4296b14cda131fb6ba51b3991529b4af435744635899890062629d4a2494
problem_id: p-routing-entry-conditions
sources:
  - ledger/changes/align-fifteen-workflows-with-reality/verified-problem.json
  - ledger/changes/align-fifteen-workflows-with-reality/proposal.md
applies_when: 机器路由给出的主路由与路由正文、教程的十五条一览、引导卡对不上，或同一条工作流在不同文档里出现两个名字时，用本页记录的结论去核对这三处。
not_applicable_when: 三处已经一致、每条路由在自己的进入条件成立时单独入选、同一时刻主路由唯一时，本页不再适用。
preconditions: []
confusable_with: []
supersedes:
superseded_by:
retraction_reason:
derived_from: []
affects: []
---

# p-routing-entry-conditions 问题

## 记录

- 来源：[verified-problem.json](../../../../../ledger/archive/2026-12-06-align-fifteen-workflows-with-reality/verified-problem.json)
- 模块：工程壳公共规则，无业务模块
- 结论：本次走查查出十处「路由正文—机器判定—教程—引导卡」不一致，根因是机器判定没有每条路由自己的进入条件字段，只能按目录顺序和粗粒度角色判断，落选的路由也留在条件桶里等条件成立。修复后的判定是：未接入的工程按定义是业务工程，空工程的新行为请求指向工作流 1；明确要求逆向时指向工作流 6，下一项按取证、证据归并、设计交接排序；模块结构变了、公共壳出新版要跟进、规格已批准且实现之后、需要市场或竞品事实、公共壳有未发布内容这五种事实各自成立时各自入选；设备发布按工作流 13 登记产物、11 检查候选、12 适配渠道的先后走。同一时刻只有一条主路由，其余留在条件桶并写明由哪一条承接；请求没有明确要求逆向时，逆向三条判为不适用；公共工程壳仓库里的改动由工作流 14 承接。
- 验证或批准依据：`tests/test_workflow_entry_conditions.py` 16 例、`tests/test_workflow_routes.py` 17 例、`tests/test_workflow_*.py` 67 例全绿；整库 `python3 -m unittest discover -s tests` 563 例退出码 0，其中按能力跳过 10 条；`python3 tools/check-framework` 与 `python3 tools/check-changes` 通过；十五条路由正文的 SKILL.md、AGENTS.md 托管段与状态词典托管段逐字节未变。
- 限制：本页只覆盖「进入条件」这一层结论，不改写十五条路由正文的文字。触发词与名称不互相包含是规格有意设计，不在本次范围。本机受限沙箱缺十条用例所需的写入能力（.claude/agents/*、.git/hooks/*、.gitmodules），这十条在本机按能力跳过，由 CI 与普通开发机执行，所以「全绿」指本机实际执行的部分，跳过数与缺的能力条数一致。
- 触发条件：判定一次请求该走哪条工作流，且判定结果与路由正文、教程、引导卡三处不一致时。
- 不适用条件：三处已经一致、进入条件已经落到 catalog.json 的 entry 字段并且判定结果唯一时。
- 被排除的解释：本次不新增第十六条路由，也不把机器判定写成路由正文的一部分。跳过不等于通过，本机的通过范围以整库输出的 skipped=10 为准。
- 来源哈希：`5fba4296b14cda131fb6ba51b3991529b4af435744635899890062629d4a2494`
