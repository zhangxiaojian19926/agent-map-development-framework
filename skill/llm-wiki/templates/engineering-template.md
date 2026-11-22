---
type: {{TYPE}}
artifact_kind: {{ARTIFACT_KIND}}
created: {{DATE}}
confidence: {{CONFIDENCE}}
status: {{STATUS}}
module_ids: []
source_path: {{SOURCE_PATH}}
source_sha256: {{SOURCE_SHA256}}
problem_id: {{PROBLEM_ID}}
sources: []
applies_when:
not_applicable_when:
preconditions: []
confusable_with: []
supersedes:
superseded_by:
retraction_reason:
derived_from: []
affects: []
---

# {{TITLE}}

`artifact_kind` 是 design、requirement、plan、problem、module、verification、constraint 或 concept。
`status` 是 approved、verified、temporary-workaround、superseded、retracted 或 needs-review。临时变通要写明根因仍在。
`status` 为 `superseded` 的页在 `superseded_by` 里点名后继，页面保留，但不再算规则。`status` 为 `retracted` 的页在 `retraction_reason` 里写明原因；原来的事件还在，只是不再指导新工作。`status` 为 `needs-review` 的页正在被质疑，定下来之前不得当作已确认的规则。
EXTRACTED 跟随来源。INFERRED 是综合，不是已发布的事实。
同一个 `source_sha256` 不重复写入。来源变了，就更新这一页和 log.md。
`applies_when` 写这条结论在什么条件下成立。`not_applicable_when` 写什么条件下不得使用它。值仍是没填的 `{{placeholder}}`，就视为缺失。
`artifact_kind` 为 problem 和 concept 时必须声明非空的 `applies_when`；problem 还必须声明非空的 `not_applicable_when`。`requirement` 不要求它们。
`preconditions`、`confusable_with`、`supersedes`、`superseded_by`、`derived_from` 和 `affects` 可选，可以留空。
概念页不重述定义：它通过 `source_path` 和 `source_sha256` 指向项目术语表，只补充扩展含义，包括适用性、易混对象、工程映射、约束，以及到哪里验证。

## 记录

- 来源：
- 模块：
- 结论：
- 验证或批准依据：
- 限制：
- 触发条件：
- 不适用条件：
- 被排除的解释：
