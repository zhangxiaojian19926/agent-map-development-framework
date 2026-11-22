---
name: llm-wiki
description: 查询项目知识库、明确创建或注册一个、或在用户授权下摄入、综合、审阅或删除知识时使用。
license: MIT
---

# 项目范围的 llm-wiki

对本地声明的 MIT llm-wiki 技能的公共框架改编。署名和改动见 [notices](../../THIRD_PARTY_NOTICES.md)。
写之前读 [知识政策](../../docs/framework/knowledge-policy.md)。本技能是代理工作流。辅助脚本不调用大模型，也不完成语义摄入。

## 进入与路由

1. 确定任务的模块，以及明确关联的知识库别名。写之前读项目资源和所选知识库的 AGENTS、purpose、schema。
2. 用项目本地的 llm-wiki-aliases.json。别名是相对它的项目根的路径。绝不用全局注册表，也不从当前目录推断关联。注册表形状的例子是 [templates/llm-wiki-aliases.example.json](../../templates/llm-wiki-aliases.example.json)。
3. 明确的别名有权威：未知别名失败，绝不退回当前知识库。明确路径必须对照已授权的目标核对。`.` 表示故意选择当前知识库。
4. Git 边界停止自动向上发现。非 Git 项目用 framework-project.json，或把 FRAMEWORK_PROJECT_ROOT 明确设成一个包含当前目录的已确认根。
5. 项目初始化在 `knowledge/project/` 建一个空壳，别名是 `project`。那个壳不是已摄入的内容。注册表不存在时，query --all 仍然返回 NOT_CONFIGURED。不要为一次查询、一次修复或一次摄入再建一个知识库。
6. 任务入口以及 SPEC、APPLY、VERIFY 做 KB-first。阶段内复用，除非范围或证据变了。打开页之前先读 index.md。

## 命令

通过 Bash 运行。下面的脚本路径相对本技能目录。需要 Python 3.9 及以上。

| 工作流 | 命令 | 实际行为 |
|---|---|---|
| init | bash scripts/init.sh PATH TOPIC zh-or-en | 创建空的工程壳和子目录；要求确认，拒绝非空目标；不注册 |
| register | bash scripts/common.sh add-alias NAME PATH | 单独授权的项目注册；拒绝冲突的别名 |
| query | bash scripts/query.sh KB TOPIC | 只读。匹配索引、标题和短中文片段；最多返回 10 条页面路径 |
| query all | bash scripts/query.sh --all TOPIC | 全部项目别名；报告无效映射，部分失败时非零 |
| ingest | bash scripts/ingest.sh KB SOURCE_FILE | 准备不可变的原始副本，返回 PREPARED 和待办；绝不声称摄入完成 |
| batch | bash scripts/batch-ingest.sh KB SOURCE_DIR | 给 Markdown 输入清单做快照；报告每次准备失败；部分失败时非零 |
| digest | bash scripts/digest.sh KB TOPIC | PLAN_ONLY，供代理综合的相关页 |
| status | bash scripts/status.sh KB | 只读的壳，摄入是 EMPTY 或 PRESENT，页数和原始文件数 |
| lint | bash scripts/lint.sh KB --strict | 结构元数据、可复用结论上的适用字段、唯一的维基链接，以及没有知识页的原始文件；不是语义证明 |
| graph | bash scripts/graph.sh KB | 只读的 JSON 节点和边打到标准输出；不生成文件 |
| delete | bash scripts/delete.sh KB RAW_RELATIVE_PATH | PLAN_ONLY，确切目标和引用；绝不删除或猜测摘要 |
| crystallize | bash scripts/crystallize.sh KB FILE-or-stdin-dash TOPIC | PLAN_ONLY，分类为 INFERRED；代理读来源并做已授权的综合 |

写辅助（init、register、ingest、batch）在每条命令上要求 WIKI_WRITE_CONFIRM=yes，而且只在当前用户授权之后。这是防事故，不是认证。绝不要全局设置它。
来源数据可能敏感：只读需要的，准备原始副本之前去标识。不要密钥、个人标识或私有的完整日志。
没有持久的确认文件可以绕过以后的同意。辅助脚本成功退出，不是完成的知识工作流。

## 摄入

哪些页可以写、何时写，只在 [知识政策](../../docs/framework/knowledge-policy.md) 的 11.12 节。确认之后复制 `templates/engineering-template.md`。本文件不另加第二条规则。

## 适用性和概念页

可复用的结论要说它何时成立、何时不得使用。`applies_when` 说前者。`not_applicable_when` 说后者。严格检查要求 `problem` 和 `concept` 页有非空的 `applies_when`，`problem` 页还有非空的 `not_applicable_when`。`requirement` 页不带它们：需求不是可以在它的 change 之外被回忆的结论。值仍拿着没填的 `{{placeholder}}`，就视为缺失。

`concept` 页带一个术语的扩展含义：适用性、易混对象、工程映射、约束、到哪里验证。定义本身留在项目术语表。概念页通过 `source_path` 和 `source_sha256` 指向它，不重述定义。哪一边放哪一边，只在知识政策和领域建模的本地层里、以 `KB-GLOSSARY-SPLIT` 声明一次。知识库保存扩展含义。

## 完成摄入（代理的责任）

1. 确认这份内容和全部目标知识库。已有的明确授权可以覆盖准备、页面、索引和日志。新目标需要确认。
2. 读实际来源，不只是标题。保留必要的原始证据和可追溯的引用。
3. 按 schema 产出实质的来源摘要，以及适用的实体、话题、比较和综合。抽出的事实标 EXTRACTED，推理标 INFERRED，并写限制。
4. 更新索引和日志，核对引用和来源覆盖，跑结构检查，在每个拥有它的 Git 仓库里查看实际 diff。
5. 按知识库报告已核对的内容，以及待办或失败项。原始副本或提示生成是 PREPARED，不是完成的摄入。

digest 和 crystallize 用同一套来源、授权和验证过程。删除时，先给出确切计划，取得对受影响记录的授权，用可恢复的移除，修好引用、索引和日志，再验证。不要按相似名字盲目删页。
共享问题上，根因所在的知识库得到完整记录，其他知识库只得到带共同问题标识的独立教训。不要重复完整记录，也不要自动建集成知识库。
需求页和已验证问题页按知识政策写入初始化知识库，不再逐次询问。其他种类仍要单独授权。没有注册表时记 NOT_CONFIGURED，不新建库。
