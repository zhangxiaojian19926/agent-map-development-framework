## Why

用户的要求：详细把每条工作流都走一遍，保证工作流与给出来的是保持一致的，并且没有歧义。

下面是逐条走查 15 条路由后核对出的事实。所有结论都来自本机实际运行 `framework_core.workflows.catalog.route` 与读仓库文件，不是推断。

### 走查方法

对 `flow-01` 到 `flow-15` 每一条，取六个来源对照：

1. `tools/framework_core/workflows/combinations.json`（路由正文的事实源）
2. 渲染出的 `skill/flows/flow-XX/SKILL.md`（Agent 实际读到的正文）
3. `tools/framework_core/workflows/catalog.json`（机器路由用的目录）
4. `docs/guide/from-zero-to-one.md`「15 条一览」表（对外的权威表）
5. `docs/guide/workflow-guide.md`（给使用者的引导卡）
6. 机器判定结果：`route(root, request)` 真实跑出来的四个桶（main / conditional / not_applicable / needs_confirmation）

### 发现一：机器判定与文档不一致（5 处，均已实跑复现）

1. **flow-01 永远进不了 `main`。** `catalog.json` 给 flow-01 的 `main_for` 是 `["uninitialized_project"]`，但 `catalog.py` 的 `TASK_CATEGORIES` 只有 `read_only_audit / pure_doc / spec_fix / new_behavior / knowledge_ingestion / device_release` 六项，没有 `uninitialized_project`；请求里的 `task_category` 不在合法集合时会被置为 `None`。而 `route()` 里 flow-01 进 `main` 的实际条件是 `flow['id'] == 'flow-01' and not initialized`，这一句在 `enters` 计算里，可 `_bucket_for` 先一步按 role 判定：未初始化工程既没有 `framework-project.json` 也没有 `framework-manifest.json`，`detect_role` 返回 `unknown`，于是 flow-01 落进 `needs_confirmation`（理由是"项目角色未知，无法判定是否适用"），根本走不到 `enters`。实跑：空目录 + 新行为请求 → `main=['flow-02']`，flow-01 在 `needs_confirmation`。这与 `docs/guide/workflow-guide.md`「根目录还没有 framework-project.json → 工作流 1」和教程「工作流 1：工程初始化 / 项目第一次接入」直接矛盾：**用户第一次接入一个空工程时，机器不会指向工作流 1。**

2. **flow-06 / 07 / 08 在明确要求逆向时也进不了 `main`。** 这三条的 `intent_gate` 是 `reverse_requested`，`_bucket_for` 在 `reverse_requested=True` 时对它们返回 `(None, None)`，交给 `enters` 判断；但 `enters` 里的三个条件——`main_for`、`always_in_roles`、`main_when_intent`——对它们全不成立（`main_for=[]`、`always_in_roles=[]`，而 `main_when_intent` 这个字段在 `catalog.json` 里根本不存在，代码里那句 `'reverse_requested' in flow.get('main_when_intent', [])` 永远读到空列表）。实跑：业务工程 + `reverse_requested=True` → `main=['flow-02']`，flow-06/07/08 全部落进 `conditional`，理由是"满足条件后进入：需要看一个还不了解的目标"。也就是说：**机器把逆向链判成"等条件满足再进"，而条件此刻已经满足了**（`reverse_requested=True`）。与教程「明确要求逆向 → 工作流 6，之后 7 → 8」矛盾。`main_when_intent` 是一个被代码读取、但目录里无人填写的死字段。

3. **flow-03 / 04 / 09 / 10 / 15 永远只能是 `conditional`。** 同上原因：`main_for=[]` 且 `always_in_roles=[]`。但这五条在教程里的"什么时候进入"是有明确触发事实的：模块增删移动或对外职责改变（flow-03）、公共壳出新版要跟进（flow-04）、规格已批准且实现之后（flow-09）、需要市场或竞品事实（flow-10）、公共壳有 Unreleased 内容（flow-15）。实跑：业务工程 + 纯文档请求 → flow-03/04/09/10 全在 `conditional`。对 flow-04 而言更明显：它 `roles=['business']`，业务工程里 `not_applicable` 检查过后只剩 `conditional` 这一条路。

4. **发布链顺序被颠倒。** `catalog.json` 的 `catalog_scope.device_release.flows` 是 `["flow-13", "flow-11", "flow-12"]`（先登记产物，再查候选，最后适配渠道），与教程"要发布 → 工作流 13 → 11 → 12"一致。但 `route()` 汇总 `next_actions` 时遍历 `classification['main']`，而 `main` 是按目录顺序排的，`flow-11/12/13` 三条都在 `main` 里，于是 `next_actions` 实际吐出 `framework candidate --request` → `framework channel --request` → `framework package`。实跑确认了这个顺序。**机器让 Agent 先查候选、再适配渠道、最后才登记产物**，而 flow-11 的正文写着"flow-13 尚未登记产物时停止"。机器给的顺序与路由正文自相矛盾。

5. **`main_when_intent` 与 `uninitialized_project` 是两个死字段。** 前者被 `catalog.py` 读取但 `catalog.json` 里没有；后者在 `catalog.json` 里但不在 `TASK_CATEGORIES` 里。两者共同造成发现一至三。

### 发现二：名称与文档漂移（3 处）

6. **flow-09 在教程里有两个名字。** `catalog.json`、`combinations.json`、渲染出的 `skill/flows/flow-09/SKILL.md`、引导卡、教程"15 条一览"表都写"已验证功能差距追踪"；但教程"每条工作流用到的技能"表与"## 工作流 9"章节标题写"证据驱动功能差距追踪"。同一份文件里第 9 行出现两个名字。`docs/guide/from-zero-to-one.md` 的技能表由 `sync_guide` 生成，它只替换技能列、不替换名字列，所以名字列是手写漂移。

7. **flow-04 与 flow-08 的章节标题与目录名不一致。** 教程章节标题写"工作流 4：公共工程壳升级"与"工作流 8：产品观察设计交接"，而目录、渲染正文、引导卡写"公共壳升级"与"产品设计交接"。四处来源三个说法。

8. **触发词与名称不互相包含（5 条）。** flow-01 触发词"初始化工程"vs 名称"工程初始化"；flow-06"逆向取证"vs"逆向观察"；flow-07"证据归并"vs"产品行为观察"；flow-14"公共壳验证"vs"公共工程壳验证与 CI"；flow-15"公共壳版本发布"vs"公共工程壳版本发布"。这一条**不是缺陷**：规格 WR-07 明确要求 flow-06 与 flow-07 的触发词不同、flow-14 与 flow-15 不同，名称是给人看的、触发词是给模型自动选路用的，两者本就不必同形。记录在此处只是为了说明它属于有意设计，不在本次修改范围。

### 发现三：教程正文与路由正文不一致（1 处）

9. **教程"工作流 2"缺"方案讨论"这一条路径。** 上一轮改造把方案讨论写进了 `flow-02` 的路由正文（`## 方案讨论` 一节，7 行），主规格 WR-06 与 WR-38 都已收录，引导卡也给了"方案讨论"提示词。但 `docs/guide/from-zero-to-one.md` 的"工作流 2：日常开发"仍只有路径 A（只读查询或审计）、B（纯文档修改）、C（恢复既有规格的缺陷）、D（新行为、接口或跨模块设计）、E（设备、部署或发布）五条，**没有方案讨论**。教程是读者看"每条工作流详解"时读的那份，缺这一节等于新环节在详解里不可见。同一节还留着路径 E（设备、部署或发布），而 `flow-02` 路由正文的四条路径是只读审计、纯文档、既有规格修复、新行为——设备发布按 `catalog.json` 属 `device_release`，进的是 flow-13/11/12，不是 flow-02 的第五条路径。引导卡同一处写的是"这一条有五条路径"并列出只读审计、纯文档、既有规格修复、方案讨论、新行为。**教程与引导卡在"工作流 2 有几条路径"上给出不同答案。**

### 发现四：`.tmp/workflow-flow.html` 是上一轮交付物，不在分发清单内

10. 上一轮交付的 HTML 流程图放在 `.tmp/`，该目录不在 `framework-manifest.json` 里，`python3 tools/check-framework` 会报 `FAIL: unexpected file: .tmp/workflow-flow.html`。它不是分发内容，但它污染了仓库的检查结论。本次修正后需要重新生成并放到正确位置（作为分发内的正式文档需另走一次提案），或明确留在仓库外。

## What Changes

### 本期做

**A. 让机器判定与文档一致（核心）**

1. `tools/framework_core/workflows/catalog.py`：
   - 新增一个能表达"这条路由按意图进入"的字段读取路径，让 `flow-06` / `flow-07` / `flow-08` 在 `reverse_requested=True` 时进入 `main`，并且按 6 → 7 → 8 的先后顺序给出下一项；不再把已经满足的条件说成"满足条件后进入"。
   - 让 `flow-01` 在目标工程未初始化时进入 `main`，不再因为项目角色未知而落到"请补充信息"；角色未知且确实不是初始化场景时仍保留 `needs_confirmation`。
   - 让 `flow-03` / `flow-04` / `flow-09` / `flow-10` / `flow-15` 在各自"什么时候进入"的事实成立时进入 `main`，而不是一律 `conditional`。
   - 汇总 `next_actions` 时按路由的实际先后顺序输出，让发布链回到 13 → 11 → 12。
2. `tools/framework_core/workflows/catalog.json`：填上被代码读取的意图字段，让上面三条有可依据的数据；补齐 `flow-03` 等条目缺失的进入条件字段。
3. `tools/framework_core/workflows/combinations.json`：不变。路由正文的文字本期不改；改的是机器判定与文档的对应关系。

**B. 消掉名称与文档漂移**

4. `docs/guide/from-zero-to-one.md`：把 flow-09 的技能表名字与章节标题统一为"已验证功能差距追踪"；flow-04 章节标题统一为"公共壳升级"；flow-08 章节标题统一为"产品设计交接"。
5. `docs/guide/from-zero-to-one.md` 的"工作流 2：日常开发"：补上"路径：方案讨论"（与 `flow-02` 正文同名、同必读、同停点），并把路径 E（设备、部署或发布）从 flow-02 的路径清单里移出——设备发布归工作流 13 → 11 → 12。改完后教程与引导卡对"工作流 2 有几条路径"给出同一个答案。

**C. 让机器判定可被证伪**

6. `tests/test_workflow_routes.py`：新增用例覆盖发现一的每一条——空工程走 flow-01、明确逆向走 flow-06 并按 6→7→8 排序、模块结构变走 flow-03、公共壳跟进走 flow-04、规格已批准后走 flow-09、市场事实走 flow-10、壳有未发布内容走 flow-15、发布链下一项以 flow-13 开头。
7. `tests/test_documentation_layout.py` 或新文件：加一条守卫，锁住"教程 15 条一览表的名称 = 目录名称 = 渲染正文标题"，以及"教程技能表的名字列与一览表一致"，让发现二与发现三不再复发。

### 追加（2026-12-06）：整库测试在本机的 11 例

第 4 组的复核要求整库 `unittest discover` 退出码为 0，而本机跑出 4 个失败与 7 个错误。逐条定位后确认：**11 例都不是本次改动引入的**——用 `git archive HEAD` 的干净副本在本机复跑，同样这 11 例失败。根因是本机执行环境的两个能力边界：

1. 受限沙箱保护能改写 Agent 自身行为的文件：`.claude/agents/*`、`.git/hooks/*`、`.gitmodules` 一律写入返回 `errno 1`（用 Python 直写、`git config --file .gitmodules` 写都试过，结论一致）。这 10 条用例的夹具根本建不起来：钩子冲突与钩子升级、Claude Code 宿主安装与事件阻断、子模块声明不被执行、导入模块时安装钩子。
2. 沙箱的临时目录路径长 164 字符，超过 macOS 上 unix socket 路径 104 字节的上限，第 11 例建 socket 时报 `AF_UNIX path too long`。

处置：

- 10 条按「本机缺这个能力」跳过，跳过理由写明缺的是哪一项；在有能力的机器（CI 与普通开发机）上它们照常执行，断言一条不减。技能路由与产品行为不因此改变，`combinations.json` 与 15 份路由正文仍逐字节不动。
- 第 11 例改成把 socket 放在路径足够短的临时目录里，本机照常执行，不进跳过名单。
- 顺带修掉一个真实的测试脆弱点：宿主事件里那条「有效批准时放行」并不依赖安装产物，不该跟着安装一起跳过。

依据：`docs/framework/knowledge-policy.md` 把这类情况归为 `CAPABILITY_MISSING`，如实说明能力边界，而不是把断言改松。

### 本期不做

- 不改 15 条路由的正文文字，不改 `combinations.json`。本期修的是"机器判定 ↔ 文档"的对应关系，不是路由说了什么。
- 不新增第十六条工作流，不改 WR-01、WR-02。
- 不改 `AGENTS.md` 的托管段，不改 `docs/guide/framework-model.md` 的状态词典托管段。
- 不改 `engine.py` 的批准门禁，不改 `flow-03` 至 `flow-15` 的正文。
- 不把 `.tmp/workflow-flow.html` 纳入分发；本期先把它移出仓库工作区，正式文档另议。
- 不提交、不推送。

### 需要你确认的三处

下面三处我给了推荐与依据，批准提案即按推荐执行；要改就在批准时指出条目。

1. **`flow-03`（模块生命周期）算不算 `main`？** 推荐算。依据：教程"15 条一览"表写它的"什么时候进入"是"模块结构变了"，这是可判定的事实；而模块增删移动会改代码、会被 `classify_development` 判成 `new_behavior` 进 flow-02，若 flow-03 永远只是 `conditional`，机器在一次模块结构改动请求里同时给出 flow-02 与 flow-03，用户无从判断该走哪条。备选：保持 `conditional`——但那机器判定与"一条请求只命中其中一个"的既有口径冲突。

2. **`flow-04`（公共壳升级）与 `flow-15`（壳发布）在业务工程里怎么判？** 推荐按角色给确定答案：flow-04 的 `roles=['business']`，业务工程里 `not_applicable`、公共壳工程里 `main`；flow-15 只在公共壳工程里 `main`，业务工程里 `not_applicable`，不再给业务工程一个"满足条件后进入"的模糊提示。依据：这两条本来就是壳侧的事，教程"学习顺序"也写"要维护公共壳本身 → 工作流 14 → 15"。

3. **教程"工作流 2"补方案讨论后，路径 E（设备、部署或发布）怎么处置？** 推荐从 flow-02 的路径清单里移出，改为在"工作流 2"末尾写一句指向工作流 13 → 11 → 12 的说明。依据：`catalog.json` 的 `catalog_scope` 已经把 `device_release` 判给 flow-13/11/12，flow-02 正文也没有设备发布这一节；留在路径清单里等于教程说它属于 flow-02、机器说它属于发布链。备选：保留路径 E 并改标题为"超出本工作流"——更啰嗦，且仍与机器判定不一致。

## Capabilities

### Modified Capabilities

- `agent-workflow-routers`：修订 WR-07 与 WR-20，补上"每条路由的进入条件必须能被机器判定识别"与"下一项顺序由路由正文决定"的机器侧对应，使 `flow-01`、`flow-03`、`flow-04`、`flow-06`、`flow-09`、`flow-10`、`flow-15` 在各自条件下进入 `main`，发布链下一项以 `flow-13` 开头。
- `skill-routing`：修订"每条工作流恰好一个自动路由落点"，明确每条路由在它自己的进入条件下能被单独选中，不与另一条同桶。
- `guide-learning-path`：修订"指南给出学习路径而非只给任务路由"，明确教程"每条工作流详解"的小节数与路由正文的路径数一致，方案讨论在教程里可见。

## Impact

- 事实源不变：`combinations.json` 与渲染出的 15 份 `SKILL.md` 本期逐字节不动，`tests/test_flow_routers.py` 里"除 flow-01 与 flow-02 外其余路由器与 HEAD 相同"的守卫继续有效。
- 改动面：`tools/framework_core/workflows/catalog.py`（判定与下一项汇总）、`tools/framework_core/workflows/catalog.json`（进入条件字段）、`docs/guide/from-zero-to-one.md`（名称与路径）、`tests/`（新增用例与守卫）。
- 语义变化（可观测）：`framework flow --request` 的 `classification` 四个桶与 `next_actions` 顺序会变。空工程的新行为请求从"flow-02 主、flow-01 请补充信息"变成"flow-01 主"；明确逆向的请求从"flow-06 等条件满足"变成"flow-06 主"，且下一项按 6 → 7 → 8 给出；发布请求的下一项从"candidate → channel → package"变成"package → candidate → channel"。已有业务工程、已有源码工程的行为不变。
- 风险：机器开始给出更确定的路由后，一次请求可能同时命中两条路由。必须保证同一时刻只有一条是 `main`，其余仍留在 `conditional`；用例按这条写。
- 测试面：`tests/test_workflow_routes.py` 新增用例、`tests/test_documentation_layout.py` 新增守卫、`tests/test_distribution.py` 走 `check-framework`。
