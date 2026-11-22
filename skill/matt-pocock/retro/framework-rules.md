# 在本框架里做复盘（本地改编）

> **层说明：** [SKILL.md](SKILL.md) 是上游方法。本文件把它指到本框架实际存放标准、检查和证据的地方。**两处不一致时，以本文件为准。**
>
> 这是分发里第一个由人点名的技能：它同时带 Claude 的 `disable-model-invocation: true` 和 Codex 的 `policy.allow_implicit_invocation: false`，所以代理不会自己提出复盘。

只在人显式调用时读本技能。它不是活动 flow 的下一项。

## 什么算会话的原始来源

上游方法读会话的原始来源，这可能意味着在机器上搜会话日志。在本框架里，记录在案的证据是：

| 来源 | 它回答什么 |
|---|---|
| 受影响范围上的 `git log` | 实际改了什么，何时 |
| 该范围的 GitHub Actions 运行 | 检查跑了没有，绿了没有 |
| 该 change 的 `tasks.md` 及其归档副本 | 宣称了什么，勾了什么 |
| `docs/maintainer/legacy-change-status.md` | 故意留下什么没做完，为什么 |
| 会话自己的记录 | 时间丢在哪，查了什么，猜了什么 |

**一次变红的 CI 是关于本地验证顺序的发现，不自动是关于这次改动的。** 检查在本地能抓住、却只在 CI 上才抓住时，缺的通常是本地顺序，不是检查本身。

## 本框架的标准在哪

这里没有 `CODING_STANDARDS.md`。对应物是公共规则集加上工作流契约：

| 路径 | 它管什么 |
|---|---|
| `AGENTS.md` | 入口和阶段路由表。实现时为了路由去读 |
| `docs/framework/skill-policy.md` | 技能怎么选，它们可以声称什么、不可以声称什么 |
| `docs/framework/development-workflow.md` | 阶段契约：进入条件、步骤、退出条件 |
| `docs/framework/collaboration-policy.md` | 模块职责、接口、交接、集成 |
| `docs/framework/knowledge-policy.md` | 知识路由、摄入、确认 |
| `docs/maintainer/verification.md` | 维护者的门序列，以及每项检查覆盖什么 |
| `docs/maintainer/repository-layout.md` | 目录所有权，以及什么可以移动或覆盖 |

判断（跨文件一致、「和周围风格一致」、任何机械检查替代不了的事）住在这些文档里，不住在另一份标准文件里。提议加一条规则时，点名它该落进的文档，不要新造文件。不要改人格标记，不要改 `FRAMEWORK_ENTRY`。

## 仓库自己的检查

提议新检查之前先读这些。已经存在但没接上的检查才是发现。新检查是最后一招。

```bash
python3 tools/check-framework        # 分发：指纹、链接、语法、技能数量
python3 tools/pre-commit-check       # 维护者的完整序列，按顺序
python3 tools/check-changes                        # ledger/changes 与 ledger/specs 的完成情况
python3 -m unittest discover -s tests -q            # 行为
git diff --check <base> HEAD         # 已提交范围内的空白
```

护栏是 `validate.yml`（每次推送和拉取请求）和 `release.yml`（打发布标签之前）。两者都跑分发检查和测试。发布还跑规格验证。

## 机械和判断的分界

- **机械**：文件位置、清单指纹、技能数量、链接解析、空白、规格结构、归档任务完成。这些属于检查。`tools/check-framework` 已经覆盖前一组。`python3 tools/check-changes` 覆盖账本完成。
- **判断**：改动是不是对的分解，接口形状对不对，需求是否被忠实满足，文档是否说了代码在做的事。这些属于评审阶段，由 `matt-pocock:code-review` 来判断。评审不改业务源码。

如上游方法所说，默认去建检查，而不是写规则。在本框架里，加到 `tools/check-framework` 通常比加到工作流更便宜，并且也保护目标项目。

## 本框架里最贵的上下文消费者

`AGENTS.md` 被推进每个在这里工作的代理的上下文，它带一张阶段路由表和指针。把它保持在路由和指针。细节属于 `docs/framework/`。参考材料属于技能。技能的描述是让一件事可被发现的最便宜的地方。

复盘时值得点名的两个已知消费者：

- `using-superpowers` 以一条每次对话都会触发的指令开头。它花费永久上下文，并在一个按任务的技能更有用的时刻争夺代理的注意力。
- `AGENTS.md` 里的阶段路由表为每个阶段点名一个技能。某个阶段的方法来自一组好几个技能时，表应该点名角色，而不是枚举每一个入口。

## 怎么呈现发现

按严重程度排序，如上游方法所说。每个候选给出：

1. **类别**：导航、自动检查、标准、转向文件、工具经济、空操作指令，或信息获取
2. **证据**：会话里表明这个问题的具体事情
3. **提议的动作**：一个具体改动，点名它落进的文件
4. **它花费什么**：以及现在就能做，还是需要一个决定

绑不到会话里证据的候选是猜测。丢掉，不要立案。

## 本组进一步阅读

- [SKILL.md](SKILL.md)：上游方法和它的类别
- [../../../docs/maintainer/retro-findings.md](../../../docs/maintainer/retro-findings.md)：本仓库的复盘记录
