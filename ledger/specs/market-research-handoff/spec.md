# market-research-handoff Specification

## Purpose

将当前 Agent 已整理的公开市场研究转化为来源可追踪、事实与推断分层的研究摘要和待确认设计草案，同时保持需求审批、私有观察及外部执行边界。

## Requirements

### Requirement: MARKET-RESEARCH-HANDOFF-R01 显式研究交接与离线边界

系统 SHALL 仅在用户提供有效市场研究请求时生成交接报告，并 SHALL 拒绝与其他业务动作混用。系统 MUST NOT 在该能力中访问网络、抓取网页、调用浏览器或声称自行完成外部研究。

#### Scenario: MARKET-RESEARCH-HANDOFF-R01-S01 接收已整理研究

- **WHEN** 当前 Agent 提交基于用户授权公开来源整理的结构化研究请求
- **THEN** 系统离线校验并生成本能力的报告，不执行任何外部访问或业务代码

#### Scenario: MARKET-RESEARCH-HANDOFF-R01-S02 默认流程不受影响

- **WHEN** 用户未显式运行市场研究交接
- **THEN** 初始化、普通开发、逆向观察和发布候选不增加研究文件、网络或授权要求

### Requirement: MARKET-RESEARCH-HANDOFF-R02 公开来源与研究时效声明

系统 SHALL 为每项研究绑定安全 ID、研究问题以及至少一个公开来源；每个来源 SHALL 包含来源 ID、HTTP 或 HTTPS URL、访问日期和声明内容哈希。系统 SHALL 明确这些字段只证明请求内部的引用一致性，不证明来源仍在线或内容真实。

#### Scenario: MARKET-RESEARCH-HANDOFF-R02-S01 来源结构完整

- **WHEN** 请求包含合法公开 URL、ISO 访问日期、SHA-256 和明确研究问题
- **THEN** 系统接受并记录来源声明及 `source_verification=NOT_RUN`

#### Scenario: MARKET-RESEARCH-HANDOFF-R02-S02 非公开或不安全来源

- **WHEN** 来源使用非 HTTP 协议、包含用户凭据、缺少日期或哈希、重复使用来源 ID
- **THEN** 系统在写入前拒绝请求

### Requirement: MARKET-RESEARCH-HANDOFF-R03 事实、推断和局限分层

系统 SHALL 要求事实引用已声明来源，推断引用至少一个已声明事实，并保留推断置信度和研究局限。未知、重复或循环拼接的引用 SHALL 被拒绝，推断 MUST NOT 被呈现为来源直接证明的事实。

#### Scenario: MARKET-RESEARCH-HANDOFF-R03-S01 有效事实和推断

- **WHEN** 事实引用存在的来源，推断引用存在的事实并声明置信度
- **THEN** 报告分别展示来源事实、Agent 推断和局限

#### Scenario: MARKET-RESEARCH-HANDOFF-R03-S02 引用关系无效

- **WHEN** 事实或推断包含未知来源、未知事实、重复 ID 或无效置信度
- **THEN** 系统在写入前拒绝请求且不保留部分报告

### Requirement: MARKET-RESEARCH-HANDOFF-R04 公开研究与私有观察隔离

系统 SHALL 仅处理请求中明确声明为公开的研究字段，并 SHALL 拒绝私有框架状态、逆向原始证据或私有产品观察作为研究输入或附件。系统 MUST NOT 将私有自由文本复制到公开研究报告。

#### Scenario: MARKET-RESEARCH-HANDOFF-R04-S01 私有路径混入

- **WHEN** 请求试图引用 `.framework/`、逆向 raw/output 或私有产品观察路径
- **THEN** 系统拒绝该输入且既有公开文档保持不变

#### Scenario: MARKET-RESEARCH-HANDOFF-R04-S02 公开报告渲染

- **WHEN** 有效研究包含公开 URL、事实、推断及局限
- **THEN** 系统只渲染这些公开字段，不读取私有观察或证据正文补充内容

### Requirement: MARKET-RESEARCH-HANDOFF-R05 待确认设计交接而非需求批准

系统 SHALL 在同一受管公开报告中形成研究摘要和待确认设计草案，保留研究 ID 和引用关系，并将设计状态固定为 `NEEDS_DESIGN_APPROVAL`。系统 MUST NOT 自动创建、批准或勾选账本 change，不覆盖既有 `design-input.md`，不生成业务实现。

#### Scenario: MARKET-RESEARCH-HANDOFF-R05-S01 形成设计输入

- **WHEN** 研究请求通过校验并生成报告
- **THEN** 报告包含独立设计草案区和固定的待确认状态，后续仍从 DISCOVERY 和 SPEC 审批进入开发

#### Scenario: MARKET-RESEARCH-HANDOFF-R05-S02 既有设计文档存在

- **WHEN** 项目已有 `docs/project/design-input.md` 或其他人工设计资料
- **THEN** 系统不修改这些文件，仅写入本研究 ID 所属的受管报告

### Requirement: MARKET-RESEARCH-HANDOFF-R06 确定性、幂等与冲突恢复

系统 SHALL 支持 dry-run，并为每个研究 ID 维护固定公开报告和私有回执。重复输入、合法更新、人工修改和第二份写入失败 SHALL 分别得到可复核的幂等、更新、冲突或恢复结果。

#### Scenario: MARKET-RESEARCH-HANDOFF-R06-S01 预检与重复执行

- **WHEN** 用户执行 dry-run 或以完全相同输入重复生成交接
- **THEN** dry-run 不创建文件，重复执行返回 `UNCHANGED`

#### Scenario: MARKET-RESEARCH-HANDOFF-R06-S02 人工冲突或写入失败

- **WHEN** 报告或回执被人工修改、来源不匹配，或第二次原子写入失败
- **THEN** 系统保留人工内容或恢复先前报告，不宣称交接成功
