# 技能编写最佳实践

> 学习怎样写出代理能发现、并能成功使用的技能。

好的技能简练、结构清楚，并用真实使用测过。这份指南给出可动手的编写决定，帮助你写出代理能发现、能有效使用的技能。

技能怎样工作的概念背景，见 [技能概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)。

本文件是 Anthropic 的编写参考。它不宣布活动 flow 的下一步。本框架里，诊断停在根因，变绿只看刚写的那条测试和关联局部快测，评审不改业务源码，提交、推送、合并仍等用户当次选择。

## 核心原则

### 简练是关键

[上下文窗口](https://platform.claude.com/docs/en/build-with-claude/context-windows) 是公共资源。你的技能和代理还需要知道的一切共享这个窗口，包括：

* 系统提示
* 对话历史
* 其他技能的元数据
* 你的实际请求

技能里不是每个词元都立刻有成本。启动时，只预加载全部技能的元数据（`name` 和 `description`）。代理只在技能变得相关时才读 SKILL.md，只在需要时才读附加文件。SKILL.md 仍然要简练：一旦加载，每个词元都在和对话历史以及其他上下文竞争。

**默认假设：** 代理已经很聪明。

只加代理还没有的上下文。追问每一块信息：

* 「代理真的需要这段解释吗？」
* 「我能假定代理已经知道这个吗？」
* 「这一段配得上它的词元成本吗？」

**好例子：简练**（大约 50 个词元）：

````markdown
## 提取 PDF 文本

用 pdfplumber 提取文本：

```python
import pdfplumber

with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```
````

**坏例子：太啰嗦**（大约 150 个词元）：

```markdown
## 提取 PDF 文本

PDF（Portable Document Format）是一种常见文件格式，包含文本、图像和其他内容。
要从 PDF 提取文本，你需要用一个库。有很多库可以处理 PDF，但我们推荐
pdfplumber，因为它好用，也能处理大多数情况。首先你要用 pip 安装它。
然后你可以用下面的代码……
```

简练版本假定代理知道 PDF 是什么、库怎样工作。

### 设置合适的自由度

把具体程度配到任务的脆弱性和变化性上。

**高自由度**（基于文字的指令）：

在这些时候用：

* 多种做法都有效
* 决定依赖上下文
* 启发式引导做法

例子（这是自由度的例子，不是本框架 code-review 的停点。本框架的评审不改业务源码，发现写入交付报告）：

```markdown
## 代码评审过程

1. 分析代码结构和组织
2. 检查潜在缺陷或边界
3. 为可读性和可维护性提出改进
4. 核对是否遵守项目约定
```

**中自由度**（带参数的伪代码或脚本）：

在这些时候用：

* 存在偏好的模式
* 一些变化可以接受
* 配置影响行为

例子：

````markdown
## 生成报告

用这个模板，按需要定制：

```python
def generate_report(data, format="markdown", include_charts=True):
    # 处理数据
    # 按指定格式生成输出
    # 可选地包含可视化
```
````

**低自由度**（具体脚本，很少或没有参数）：

在这些时候用：

* 操作脆弱、容易出错
* 一致性关键
* 必须遵循特定顺序

例子：

````markdown
## 数据库迁移

精确跑这个脚本：

```bash
python scripts/migrate.py --verify --backup
```

不要改命令，也不要加额外标志。
````

**类比：** 把代理想成在探一条路的机器人。

* **两边是悬崖的窄桥：** 只有一条安全的路。给出具体护栏和精确指令（低自由度）。例子：必须按精确顺序跑的数据库迁移。
* **没有危险的开阔地：** 很多路都能成功。给大致方向，信任代理找到最好的路（高自由度）。例子：上下文决定最好做法的代码评审。

### 用你计划使用的全部模型来测

技能是加在模型上的，所以效果依赖底下的模型。用你计划一起使用的全部模型来测技能。

**按模型的测试考虑：**

* **Claude Haiku**（快、省）：技能给的指导够吗？
* **Claude Sonnet**（平衡）：技能清楚、有效率吗？
* **Claude Opus**（推理强）：技能有没有解释过度？

对 Opus 完美的东西，Haiku 可能需要更多细节。你计划跨多个模型使用时，目标是对它们都工作得好的指令。

## 技能结构

**YAML 前置：** SKILL.md 的前置需要两个字段：

* `name`：人能读的技能名（最多 64 个字符）
* `description`：一行，说明技能做什么、何时使用（最多 1024 个字符）

完整结构见 [技能概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#skill-structure)。

本框架的 writing-skills 更严：描述只写触发条件，不总结流程。两份都在时，以本框架的 writing-skills 为准。

### 命名约定

用一致的命名模式，让技能更容易引用和讨论。推荐技能名用**动名词形式**（动词加 -ing），这样清楚描述技能提供的活动或能力。

**好的命名（动名词）：**

* Processing PDFs
* Analyzing spreadsheets
* Managing databases
* Testing code
* Writing documentation

**可接受的替代：**

* 名词短语：PDF Processing、Spreadsheet Analysis
* 面向动作：Process PDFs、Analyze Spreadsheets

**避免：**

* 含糊的名字：Helper、Utils、Tools
* 过于通用：Documents、Data、Files
* 你的技能集合内部模式不一致

一致的命名让这些更容易：

* 在文档和对话里引用技能
* 一眼看出技能做什么
* 组织和搜索多个技能
* 维持专业、连贯的技能库

### 写有效的描述

`description` 字段让技能可被发现。Anthropic 原文要求它同时包含技能做什么、何时使用。本框架的 writing-skills 要求描述只写触发，不总结流程。在本仓库里写技能时，跟 writing-skills。

**始终用第三人称。** 描述被注入系统提示。人称不一致会造成发现问题。

* 好：「处理 Excel 文件并生成报告」
* 避免：「我可以帮你处理 Excel 文件」
* 避免：「你可以用这个来处理 Excel 文件」

**要具体，并包含关键词。** 每个技能恰好有一个描述字段。描述对技能选择至关重要：代理用它从可能一百个以上的技能里选对的那个。描述必须有足够细节，让代理知道何时选这份技能。SKILL.md 的其余部分提供实现细节。

有效例子：

**PDF 处理技能：**

```yaml
description: 从 PDF 文件提取文本和表格、填写表单、合并文档。处理 PDF 文件，或用户提到 PDF、表单、文档提取时使用。
```

**Excel 分析技能：**

```yaml
description: 分析 Excel 表格、创建数据透视表、生成图表。分析 Excel 文件、电子表格、表格式数据或 .xlsx 文件时使用。
```

**提交说明辅助技能：**

```yaml
description: 通过分析 git diff 生成有描述性的提交说明。用户请求帮助写提交说明或查看已暂存改动时使用。
```

提交说明的格式例子不是提交授权。提交仍等用户当次选择。

避免这样含糊的描述：

```yaml
description: 帮助处理文档
```

```yaml
description: 处理数据
```

```yaml
description: 对文件做些事
```

### 渐进披露模式

SKILL.md 是概述，按需要把代理指向详细材料，像入门指南的目录。渐进披露怎样工作，见概述里的 [技能怎样工作](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

**可动手的指导：**

* SKILL.md 正文保持在 500 行以内，以获得好的表现
* 接近这个限度时，把内容拆到单独文件
* 用下面的模式有效组织指令、代码和资源

#### 视觉概览：从简单到复杂

基本技能从一个只含元数据和指令的 SKILL.md 开始。原图：[简单的 SKILL.md 文件](https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png)。

技能变大时，可以打包附加内容，代理只在需要时加载。原图：[打包附加参考文件](https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png)。

完整的技能目录可能像这样：

```
pdf/
├── SKILL.md              # 主指令（触发时加载）
├── FORMS.md              # 填表指南（按需加载）
├── reference.md          # 接口参考（按需加载）
├── examples.md           # 用法例子（按需加载）
└── scripts/
    ├── analyze_form.py   # 工具脚本（执行，不加载）
    ├── fill_form.py      # 填表脚本
    └── validate.py       # 校验脚本
```

#### 模式 1：高层指南加引用

````markdown
---
name: PDF Processing
description: 从 PDF 文件提取文本和表格、填写表单、合并文档。处理 PDF 文件，或用户提到 PDF、表单、文档提取时使用。
---

# PDF 处理

## 快速开始

用 pdfplumber 提取文本：
```python
import pdfplumber
with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```

## 高级功能

**填表：** 完整指南见 [FORMS.md](FORMS.md)
**接口参考：** 全部方法见 [REFERENCE.md](REFERENCE.md)
**例子：** 常见模式见 [EXAMPLES.md](EXAMPLES.md)
````

代理只在需要时加载 FORMS.md、REFERENCE.md 或 EXAMPLES.md。

#### 模式 2：按领域组织

技能有多个领域时，按领域组织内容，避免加载无关上下文。用户问销售指标时，代理只需要读销售相关的 schema，不需要财务或市场数据。这让词元用量低，上下文聚焦。

```
bigquery-skill/
├── SKILL.md（概述和导航）
└── reference/
    ├── finance.md（收入、账单指标）
    ├── sales.md（机会、管道）
    ├── product.md（接口使用、功能）
    └── marketing.md（活动、归因）
```

````markdown
# BigQuery 数据分析

## 可用数据集

**财务：** 收入、ARR、账单。见 [reference/finance.md](reference/finance.md)
**销售：** 机会、管道、账户。见 [reference/sales.md](reference/sales.md)
**产品：** 接口使用、功能、采用。见 [reference/product.md](reference/product.md)
**市场：** 活动、归因、邮件。见 [reference/marketing.md](reference/marketing.md)

## 快速搜索

用 grep 找具体指标：

```bash
grep -i "revenue" reference/finance.md
grep -i "pipeline" reference/sales.md
grep -i "api usage" reference/product.md
```
````

#### 模式 3：有条件的细节

展示基本内容，把高级内容链出去：

```markdown
# DOCX 处理

## 创建文档

新文档用 docx-js。见 [DOCX-JS.md](DOCX-JS.md)。

## 编辑文档

简单编辑直接改 XML。

**修订追踪：** 见 [REDLINING.md](REDLINING.md)
**OOXML 细节：** 见 [OOXML.md](OOXML.md)
```

代理只在用户需要那些功能时才读 REDLINING.md 或 OOXML.md。

### 避免嵌套很深的引用

文件被其他被引用的文件再引用时，代理可能只读一部分。遇到嵌套引用，代理可能用 `head -100` 这类命令预览，而不是读完整文件，结果信息不完整。

**从 SKILL.md 出发，引用只深一层。** 全部参考文件都应从 SKILL.md 直接链接，确保代理在需要时读完整文件。

**坏例子：太深：**

```markdown
# SKILL.md
见 [advanced.md](advanced.md)……

# advanced.md
见 [details.md](details.md)……

# details.md
真正的信息在这里……
```

**好例子：只深一层：**

```markdown
# SKILL.md

**基本用法：** [指令在 SKILL.md 里]
**高级功能：** 见 [advanced.md](advanced.md)
**接口参考：** 见 [reference.md](reference.md)
**例子：** 见 [examples.md](examples.md)
```

### 较长的参考文件用目录结构

参考文件超过 100 行时，在顶部放目录。这样代理即使只用部分读取来预览，也能看见可用信息的全部范围。

**例子：**

```markdown
# 接口参考

## 目录
- 认证和搭建
- 核心方法（创建、读取、更新、删除）
- 高级功能（批量操作、webhook）
- 错误处理模式
- 代码例子

## 认证和搭建
...

## 核心方法
...
```

代理可以读完整文件，或按需要跳到具体节。

这种基于文件系统的架构怎样实现渐进披露，见下面高级一节的[运行环境](#运行环境)。

## 流程和反馈环

### 复杂任务用流程

把复杂操作拆成清楚的顺序步骤。特别复杂的流程，提供一份代理可以抄进回复、做完就勾的清单。

这些清单是流程自己的进度，不是活动 change 的 tasks.md。活动 change 的勾选仍等该切片 TASK_VERIFIED。

**例子 1：研究综合流程**（没有代码的技能）：

````markdown
## 研究综合流程

抄下这份清单，跟踪进度：

```
研究进度：
- [ ] 第 1 步：读全部源文档
- [ ] 第 2 步：认出关键主题
- [ ] 第 3 步：交叉核对主张
- [ ] 第 4 步：写出结构化摘要
- [ ] 第 5 步：核对引用
```

**第 1 步：读全部源文档**

审阅 `sources/` 目录里的每份文档。记下主要论点和支持证据。

**第 2 步：认出关键主题**

在来源之间找模式。哪些主题反复出现？来源在哪里一致、在哪里不一致？

**第 3 步：交叉核对主张**

对每条主要主张，核对它出现在源材料里。记下哪份来源支持哪一点。

**第 4 步：写出结构化摘要**

按主题组织发现。包括：
- 主要主张
- 来自来源的支持证据
- 冲突的观点（如果有）

**第 5 步：核对引用**

检查每条主张都引用了正确的源文档。引用不完整就回到第 3 步。
````

这个例子显示流程怎样用在不需要代码的分析任务上。清单模式适用于任何复杂的多步过程。

**例子 2：PDF 填表流程**（有代码的技能）：

````markdown
## PDF 填表流程

抄下这份清单，做完就勾：

```
任务进度：
- [ ] 第 1 步：分析表单（跑 analyze_form.py）
- [ ] 第 2 步：创建字段映射（编辑 fields.json）
- [ ] 第 3 步：校验映射（跑 validate_fields.py）
- [ ] 第 4 步：填写表单（跑 fill_form.py）
- [ ] 第 5 步：核对输出（跑 verify_output.py）
```

**第 1 步：分析表单**

跑：`python scripts/analyze_form.py input.pdf`

这提取表单字段和位置，保存到 `fields.json`。

**第 2 步：创建字段映射**

编辑 `fields.json`，为每个字段加值。

**第 3 步：校验映射**

跑：`python scripts/validate_fields.py fields.json`

继续之前先修校验错误。

**第 4 步：填写表单**

跑：`python scripts/fill_form.py input.pdf fields.json output.pdf`

**第 5 步：核对输出**

跑：`python scripts/verify_output.py output.pdf`

核对失败就回到第 2 步。
````

清楚的步骤防止代理跳过关键校验。清单帮助你和代理跟踪多步流程。删除、skip 或放宽不能当成通过。

### 实现反馈环

**常见模式：** 跑校验器，修错误，重复。

这个模式大幅提高输出质量。

**例子 1：风格指南符合**（没有代码的技能）：

```markdown
## 内容评审过程

1. 按 STYLE_GUIDE.md 里的指南起草内容
2. 对照清单评审：
   - 检查术语一致
   - 核对例子遵循标准格式
   - 确认全部必需节都在
3. 发现问题时：
   - 记下每个问题，带上具体节的引用
   - 修订内容
   - 再过一遍清单
4. 全部要求都满足才继续
5. 定稿并保存文档
```

这显示用参考文档而不是脚本的校验环。校验器是 STYLE_GUIDE.md。代理通过阅读和比较来检查。

**例子 2：文档编辑过程**（有代码的技能）：

```markdown
## 文档编辑过程

1. 编辑 `word/document.xml`
2. **立刻校验：** `python ooxml/scripts/validate.py unpacked_dir/`
3. 校验失败时：
   - 仔细看错误信息
   - 在 XML 里修问题
   - 再跑校验
4. **校验通过才继续**
5. 重新打包：`python ooxml/scripts/pack.py unpacked_dir/ output.docx`
6. 测试输出文档
```

校验环早早抓住错误。这里的「通过」是这条校验命令的结果，不是全量、端到端或打包。

## 内容指南

### 避免对时间敏感的信息

不要放会过时的信息。

**坏例子：对时间敏感**（会变成错的）：

```markdown
如果在 2025 年 8 月之前做这个，用旧接口。
2025 年 8 月之后，用新接口。
```

**好例子**（用「旧模式」一节）：

```markdown
## 现行方法

用 v2 接口端点：`api.example.com/v2/messages`

## 旧模式

<details>
<summary>遗留的 v1 接口（2025-08 弃用）</summary>

v1 接口用的是：`api.example.com/v1/messages`

这个端点不再被支持。
</details>
```

旧模式一节提供历史上下文，而不把主要内容弄乱。

### 用一致的术语

选一个词，在整份技能里用它。

**好，一致：**

* 始终用「接口端点」
* 始终用「字段」
* 始终用「提取」

**坏，不一致：**

* 混用「接口端点」「URL」「接口路由」「路径」
* 混用「字段」「框」「元素」「控件」
* 混用「提取」「拉出」「获取」「检索」

一致帮助代理理解和遵循指令。

## 常见模式

### 模板模式

为输出格式提供模板。严格程度配你的需要。

**严格要求**（例如接口响应或数据格式）：

````markdown
## 报告结构

始终使用这个精确的模板结构：

```markdown
# [分析标题]

## 执行摘要
[一段话概述关键发现]

## 关键发现
- 发现 1，带支持数据
- 发现 2，带支持数据
- 发现 3，带支持数据

## 建议
1. 具体、可动手的建议
2. 具体、可动手的建议
```
````

**灵活指导**（改编有用时）：

````markdown
## 报告结构

这是一个合理的默认格式。按分析用你的判断：

```markdown
# [分析标题]

## 执行摘要
[概述]

## 关键发现
[按你发现的来改编各节]

## 建议
[按具体上下文裁剪]
```

按具体分析类型调整各节。
````

### 例子模式

输出质量依赖看见例子的技能，提供输入和输出对，和普通提示一样。

````markdown
## 提交说明格式

按这些例子生成提交说明。这是格式，不是提交授权。提交仍等用户当次选择。

**例子 1：**
输入：用 JWT 令牌加上了用户认证
输出：
```
feat(auth): implement JWT-based authentication

Add login endpoint and token validation middleware
```

**例子 2：**
输入：修了报告里日期显示不正确的缺陷
输出：
```
fix(reports): correct date formatting in timezone conversion

Use UTC timestamps consistently across report generation
```

**例子 3：**
输入：更新了依赖，并重构了错误处理
输出：
```
chore: update dependencies and refactor error handling

- Upgrade lodash to 4.17.21
- Standardize error response format across endpoints
```

遵循这个风格：类型(范围)：简短描述，然后是详细解释。
````

例子比单独的描述更清楚地让代理理解想要的风格和细节程度。

### 条件流程模式

引导代理通过决定点：

```markdown
## 文档修改流程

1. 判断修改类型：

   **在创建新内容？** 走下面的「创建流程」
   **在编辑已有内容？** 走下面的「编辑流程」

2. 创建流程：
   - 用 docx-js 库
   - 从头建文档
   - 导出为 .docx

3. 编辑流程：
   - 解包已有文档
   - 直接改 XML
   - 每次改动之后校验
   - 完成时重新打包
```

流程变大、步骤很多时，考虑把它们推到单独文件，并告诉代理按手头任务读对应文件。

## 评估和迭代

### 先建评估

**写大量文档之前先创建评估。** 这确保技能解决真实问题，而不是记录想象中的问题。

**评估驱动的开发：**

1. **认出缺口。** 在没有技能时，让代理跑有代表性的任务。记下具体失败或缺失的上下文。
2. **创建评估。** 建三个场景来测这些缺口。
3. **建立基线。** 测量没有技能时代理的表现。
4. **写最小指令。** 只写够处理缺口并通过评估的内容。
5. **迭代。** 执行评估，对照基线，再打磨。

这确保你在解决实际问题，而不是预期可能永远不会出现的需求。

**评估结构：**

```json
{
  "skills": ["pdf-processing"],
  "query": "从这个 PDF 文件提取全部文本，保存到 output.txt",
  "files": ["test-files/document.pdf"],
  "expected_behavior": [
    "用合适的 PDF 处理库或命令行工具成功读到 PDF 文件",
    "从文档的全部页面提取文本，不漏页",
    "把提取的文本以清楚、可读的格式保存到名为 output.txt 的文件"
  ]
}
```

这个例子演示带简单评分标准的数据驱动评估。目前没有内建方式来跑这些评估。用户可以建自己的评估系统。评估是测量技能效果的事实来源。

### 和代理一起迭代开发技能

最有效的技能开发过程用上代理自己。和一个实例（「代理 A」）一起创建技能，给其他实例（「代理 B」）用。代理 A 帮你设计和打磨指令。代理 B 在真实任务上测试它们。这能工作，是因为底下的模型既理解怎样写有效的代理指令，也理解代理需要什么信息。

**创建新技能：**

1. **没有技能时完成一个任务。** 用普通提示和代理 A 一起做完一个问题。工作中你会自然提供上下文、解释偏好、分享过程知识。注意你反复提供的信息。

2. **认出可复用的模式。** 任务完成后，认出你提供的、对以后类似任务有用的上下文。

   **例子：** 如果你做完了一次 BigQuery 分析，你可能提供了表名、字段定义、过滤规则（例如「始终排除测试账户」）和常见查询模式。

3. **请代理 A 创建技能。** 「创建一份技能，抓住我们刚用的这个 BigQuery 分析模式。包括表 schema、命名约定，以及过滤测试账户的规则。」

   Anthropic 的提示说，现代代理原生理解技能格式，不必靠特殊系统提示或一份「写技能」技能才能得到帮助。在本框架里，创建或修改代理会读的文档仍用 writing-skills 和 writing-for-agents。不要把那句官方提示读成跳过它们。

4. **为简练而审。** 检查代理 A 没有加上不必要的解释。问：「删掉关于胜率是什么意思的解释。代理已经知道。」

5. **改进信息架构。** 请代理 A 更有效地组织内容。例如：「把表 schema 组织到单独的参考文件里。我们以后可能加更多表。」

6. **在类似任务上测。** 用代理 B（加载了技能的新实例）在相关用例上使用技能。观察代理 B 是否找到对的信息、正确应用规则、成功处理任务。

7. **按观察迭代。** 代理 B 挣扎或漏了什么，就带着具体事项回到代理 A：「代理用这份技能时，忘了按日期过滤第四季度。我们要不要加一节日期过滤模式？」

**迭代已有技能：**

改进技能时，同一套分层继续。你在这几者之间交替：

* **和代理 A 一起工作**（帮你打磨技能的专家）
* **用代理 B 测试**（用技能做真实工作的代理）
* **观察代理 B 的行为**，把认识带回代理 A

1. **在真实流程里使用技能。** 给加载了技能的代理 B 实际任务，不是测试场景。
2. **观察代理 B 的行为。** 记下它在哪里挣扎、成功，或做出意外选择。

   **观察例子：** 「我请代理 B 做区域销售报告时，它写了查询，却忘了滤掉测试账户，尽管技能提到了这条规则。」

3. **回到代理 A 寻求改进。** 分享当前 SKILL.md，描述你观察到的。问：「我请它做区域报告时，代理 B 忘了过滤测试账户。技能提到了过滤，但也许不够显眼？」
4. **审阅代理 A 的建议。** 代理 A 可能建议重组，让规则更显眼；用更强的措辞，例如「必须过滤」而不是「始终过滤」；或重组流程一节。
5. **应用并测试改动。** 用代理 A 的打磨更新技能，再用代理 B 在类似请求上测。
6. **按使用重复。** 遇到新场景时继续这个观察、打磨、测试的循环。每一轮按真实代理行为改进技能，不是按假设。

**收集团队反馈：**

1. 和队友分享技能，观察他们的使用
2. 问：技能在预期时激活了吗？指令清楚吗？缺什么？
3. 纳入反馈，处理你自己使用模式里的盲点

**为什么这有效：** 代理 A 理解代理的需要，你提供领域专长，代理 B 通过真实使用露出缺口，迭代打磨按观察到的行为改进技能，而不是按假设。

### 观察代理怎样在技能里导航

迭代技能时，注意代理在实践中实际怎样使用它们。留意：

* **意外的探索路径。** 代理按你没预期的顺序读文件吗？这可能说明结构没有你想的那么直觉。
* **错过的连接。** 代理没跟上指向重要文件的引用吗？链接可能需要更明确或更显眼。
* **过度依赖某些节。** 代理反复读同一个文件时，考虑那段内容是否应该放进主 SKILL.md。
* **被忽略的内容。** 代理从不访问某个打包文件时，它可能不必要，或在主指令里信号不好。

按这些观察迭代，不要按假设。技能元数据里的 `name` 和 `description` 特别关键。代理用它们决定是否为当前任务触发技能。确保它们清楚描述技能做什么、何时该用。

## 要避免的反模式

### 避免 Windows 风格的路径

文件路径始终用正斜杠，即使在 Windows 上：

* 好：`scripts/helper.py`、`reference/guide.md`
* 避免：`scripts\helper.py`、`reference\guide.md`

Unix 风格的路径在全部平台上工作。Windows 风格的路径在 Unix 系统上造成错误。

### 避免提供太多选项

除非必要，不要呈现多种做法：

````markdown
**坏例子：选择太多**（令人困惑）：
「你可以用 pypdf，或 pdfplumber，或 PyMuPDF，或 pdf2image，或……」

**好例子：给一个默认**（带逃生口）：
「文本提取用 pdfplumber：
```python
import pdfplumber
```

需要 OCR 的扫描 PDF，改用 pdf2image 加 pytesseract。」
````

## 高级：带可执行代码的技能

下面各节聚焦包含可执行脚本的技能。技能只用 Markdown 指令时，跳到[有效技能清单](#有效技能清单)。

### 解决，不要推回去

为技能写脚本时，处理错误条件，不要把问题推回给代理。

**好例子：明确处理错误：**

```python
def process_file(path):
    """处理一个文件。不存在就创建。"""
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        # 用默认内容创建文件，而不是失败
        print(f"File {path} not found, creating default")
        with open(path, 'w') as f:
            f.write('')
        return ''
    except PermissionError:
        # 提供替代，而不是失败
        print(f"Cannot access {path}, using default")
        return ''
```

**坏例子：推回给代理：**

```python
def process_file(path):
    # 直接失败，让代理自己想
    return open(path).read()
```

配置参数也应该有理由并写下来，避免「巫术常量」（Ousterhout 的定律）。你不知道正确的值，代理又怎么定？

**好例子：自解释：**

```python
# HTTP 请求通常在 30 秒内完成
# 更长的超时照顾慢连接
REQUEST_TIMEOUT = 30

# 三次重试平衡可靠性和速度
# 大多数间歇失败在第二次重试时解决
MAX_RETRIES = 3
```

**坏例子：魔术数字：**

```python
TIMEOUT = 47  # 为什么是 47？
RETRIES = 5   # 为什么是 5？
```

### 提供工具脚本

即使代理能写脚本，预制脚本也有好处：

**工具脚本的好处：**

* 比生成的代码更可靠
* 省词元（不必把代码放进上下文）
* 省时间（不必生成代码）
* 保证多次使用一致

原图：[可执行脚本和指令文件放在一起](https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png)。

上图显示可执行脚本怎样和指令文件一起工作。指令文件（forms.md）引用脚本，代理可以执行它，而不把内容加载进上下文。

**重要区分：** 在指令里写清代理应该：

* **执行脚本**（最常见）：「跑 `analyze_form.py` 来提取字段」
* **当参考来读**（复杂逻辑）：「字段提取算法见 `analyze_form.py`」

大多数工具脚本优先执行，因为它更可靠、更有效率。脚本执行怎样工作，见下面的[运行环境](#运行环境)。

**例子：**

````markdown
## 工具脚本

**analyze_form.py：** 从 PDF 提取全部表单字段

```bash
python scripts/analyze_form.py input.pdf > fields.json
```

输出格式：
```json
{
  "field_name": {"type": "text", "x": 100, "y": 200},
  "signature": {"type": "sig", "x": 150, "y": 500}
}
```

**validate_boxes.py：** 检查重叠的包围盒

```bash
python scripts/validate_boxes.py fields.json
# 返回 "OK"，或列出冲突
```

**fill_form.py：** 把字段值应用到 PDF

```bash
python scripts/fill_form.py input.pdf fields.json output.pdf
```
````

### 使用视觉分析

输入可以渲染成图像时，让代理分析它们：

````markdown
## 表单布局分析

1. 把 PDF 转成图像：
   ```bash
   python scripts/pdf_to_images.py form.pdf
   ```

2. 分析每一页图像，认出表单字段
3. 代理可以看见字段的位置和类型
````

这个例子里，你需要自己写 `pdf_to_images.py`。

代理的视觉能力帮助理解布局和结构。

### 创建可核对的中间输出

代理做复杂、开放的任务时会犯错。「计划、校验、执行」模式让代理先用结构化格式创建计划，再用脚本校验计划，然后才执行，从而早早抓住错误。

**例子：** 想象请代理根据一张表格更新 PDF 里的 50 个表单字段。没有校验时，它可能引用不存在的字段、造出冲突的值、漏掉必需字段，或错误地应用更新。

**做法：** 用上面的 PDF 填表流程，但加一个中间的 `changes.json`，应用改动之前先校验。流程变成：分析，创建计划文件，校验计划，执行，核对。

**为什么这个模式有效：**

* **早早抓住错误。** 校验在改动应用之前发现问题。
* **机器可核对。** 脚本提供客观核对。
* **计划可逆。** 代理可以在计划上迭代，而不碰原件。
* **调试清楚。** 错误信息指向具体问题。

**何时用：** 批量操作、破坏性改动、复杂校验规则、高风险操作。

**实现提示：** 让校验脚本啰嗦，带具体错误信息，例如「找不到字段 signature_date。可用字段：customer_name、order_total、signature_date_signed」，帮助代理修问题。

### 包依赖

技能在代码执行环境里跑，有平台专属的限制：

* **claude.ai：** 可以从 npm 和 PyPI 安装包，并从 GitHub 仓库拉取
* **Anthropic API：** 没有网络访问，也不能在运行时安装包

在 SKILL.md 里列出必需的包，并在[代码执行工具文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool)里核对它们可用。

### 运行环境

技能在有文件系统访问、bash 命令和代码执行能力的代码执行环境里跑。这个架构的概念解释见概述里的[技能架构](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#the-skills-architecture)。

**这怎样影响你的编写：**

**代理怎样访问技能：**

1. **元数据预加载。** 启动时，全部技能 YAML 前置里的 `name` 和 `description` 被加载进系统提示。
2. **按需读文件。** 代理在需要时用读文件工具从文件系统访问 SKILL.md 和其他文件。
3. **脚本高效执行。** 工具脚本可以通过 bash 执行，而不把全部内容加载进上下文。只有脚本的输出消耗词元。
4. **大文件没有上下文惩罚。** 参考文件、数据或文档在真正被读之前不消耗上下文词元。

* **文件路径要紧。** 代理像文件系统一样在技能目录里导航。用正斜杠（`reference/guide.md`），不用反斜杠。
* **文件名要有描述性。** 用表明内容的名字：`form_validation_rules.md`，不要 `doc2.md`。
* **为发现而组织。** 按领域或功能组织目录。
  * 好：`reference/finance.md`、`reference/sales.md`
  * 坏：`docs/file1.md`、`docs/file2.md`
* **打包完整资源。** 包括完整接口文档、大量例子、大数据集。访问之前没有上下文惩罚。
* **确定的操作用脚本。** 写 `validate_form.py`，而不是请代理生成校验代码。
* **把执行意图写清：**
  * 「跑 `analyze_form.py` 来提取字段」（执行）
  * 「提取算法见 `analyze_form.py`」（当参考来读）
* **测试文件访问模式。** 用真实请求测试，核对代理能在你的目录结构里导航。

**例子：**

```
bigquery-skill/
├── SKILL.md（概述，指向参考文件）
└── reference/
    ├── finance.md（收入指标）
    ├── sales.md（管道数据）
    └── product.md（使用分析）
```

用户问收入时，代理读 SKILL.md，看见指向 `reference/finance.md` 的引用，调用 bash 只读那个文件。sales.md 和 product.md 留在文件系统上，需要之前消耗零上下文词元。这种基于文件系统的模型就是渐进披露。代理可以导航，并按每个任务的需要选择性加载。

技术架构的完整细节见技能概述里的[技能怎样工作](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

### MCP 工具引用

技能使用 MCP（Model Context Protocol）工具时，始终用完全限定的工具名，避免「找不到工具」错误。

**格式：** `ServerName:tool_name`

**例子：**

```markdown
用 BigQuery:bigquery_schema 工具取表 schema。
用 GitHub:create_issue 工具创建议题。
```

其中：

* `BigQuery` 和 `GitHub` 是 MCP 服务器名
* `bigquery_schema` 和 `create_issue` 是那些服务器里的工具名

没有服务器前缀时，代理可能找不到工具，尤其是有多个 MCP 服务器时。

### 不要假定工具已安装

不要假定包可用：

````markdown
**坏例子：假定已安装：**
「用 pdf 库处理这个文件。」

**好例子：把依赖写明：**
「安装必需的包：`pip install pypdf`

然后使用它：
```python
from pypdf import PdfReader
reader = PdfReader("file.pdf")
```」
````

## 技术说明

### YAML 前置要求

SKILL.md 前置需要 `name`（最多 64 个字符）和 `description`（最多 1024 个字符）。完整结构见[技能概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#skill-structure)。

### 词元预算

SKILL.md 正文保持在 500 行以内，以获得好的表现。内容超过这个，用前面的渐进披露模式拆到单独文件。架构细节见[技能概述](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

## 有效技能清单

分享技能之前核对。这是编写者自己的清单，不是活动 change 的 tasks.md。活动 change 的勾选仍等该切片 TASK_VERIFIED。提交和推送仍等用户当次选择。

### 核心质量

* [ ] 描述具体，并包含关键词
* [ ] 描述包含技能做什么、何时使用（本框架里跟 writing-skills：只写触发，不总结流程）
* [ ] SKILL.md 正文少于 500 行
* [ ] 附加细节在单独文件里（如果需要）
* [ ] 没有对时间敏感的信息（或放在「旧模式」一节）
* [ ] 全文术语一致
* [ ] 例子具体，不抽象
* [ ] 文件引用只深一层
* [ ] 适当使用了渐进披露
* [ ] 流程有清楚的步骤

### 代码和脚本

* [ ] 脚本解决问题，而不是推回给代理
* [ ] 错误处理明确、有帮助
* [ ] 没有「巫术常量」（全部值都有理由）
* [ ] 必需的包写在指令里，并核对可用
* [ ] 脚本有清楚的文档
* [ ] 没有 Windows 风格的路径（全部正斜杠）
* [ ] 关键操作有校验和核对步骤
* [ ] 质量关键的任务包含反馈环

### 测试

* [ ] 至少创建了三个评估
* [ ] 用 Haiku、Sonnet 和 Opus 测过
* [ ] 用真实使用场景测过
* [ ] 纳入了团队反馈（如果适用）

## 下一步

这些是 Anthropic 文档的延伸阅读，不是活动 flow 的下一项。

* [开始使用代理技能](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/quickstart)：创建你的第一份技能
* [在 Claude Code 里使用技能](https://code.claude.com/docs/en/skills)：在 Claude Code 里创建和管理技能
* [用接口使用技能](https://platform.claude.com/docs/en/build-with-claude/skills-guide)：以编程方式上传和使用技能
