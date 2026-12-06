## MODIFIED Requirements

### Requirement: BOOT-02 正确规划根和一致审批

系统 SHALL 校验所选规划根下的账本目录是 `ledger/`，而不是上级工程的账本；`new` 命令创建新工程前需要需求、设计和实施计划的明确确认，不以目录或布尔配置伪造审批。通用初始化入口（`intake` / `prepare` / `map` / `accept-docs` / `doctor`）不适用这一前置：它 MUST NOT 因缺少设计批准而拒绝接入或阻塞交接，设计确认在方案讨论环节之后、进入开发之前完成。

#### Scenario: BOOT-02-ROOT

- 前置条件：上级目录存在其他工程的 `ledger/`
- **WHEN** 初始化本项目规格
- **THEN** 建立获授权的本地规划根或报阻塞，任何后续写入不得落到上级工程
- 超时：60 秒
- 环境与证据：Host：CLI 根返回值、写入路径审计
- 异常分类：ROOT_MISMATCH

#### Scenario: BOOT-02-LEGACY

- 前置条件：使用 `new` 命令且缺少已确认的 requirements / design / plan 指纹
- **WHEN** 执行 `new`
- **THEN** 仍返回 NEEDS_DESIGN_APPROVAL 并列出缺失项，不建目录；旧 CLI 退出码不变
- 超时：30 秒
- 环境与证据：Host：CLI 返回值与目录快照
- 异常分类：NEEDS_DESIGN_APPROVAL

#### Scenario: BOOT-02-INTAKE

- 前置条件：无源码的全新需求，尚未做方案讨论
- **WHEN** 通过通用初始化入口完成接入并运行 doctor
- **THEN** 不因缺少设计批准而拒绝或阻塞；该前置只在进入开发时由流程判定生效
- 超时：30 秒
- 环境与证据：Host：doctor 报告与目录快照
- 异常分类：CONSENT_REQUIRED / INVALID_EVIDENCE

## ADDED Requirements

### Requirement: BOOT-05 无源码初始化不做方案讨论

系统 SHALL 让通用初始化入口在无源码的全新需求上只完成工程接入：框架入口、项目资料、关系地图（无源码时 NOT_APPLICABLE）、按授权的索引与 hooks、handoff 与只读诊断。系统 MUST NOT 在初始化阶段写需求设计草案，MUST NOT 因缺少设计批准而把 handoff 记为 `NEEDS_DESIGN_APPROVAL`，也 MUST NOT 因此让 `initialization` 停在 PARTIAL。方案讨论 MUST 由 `flow-02` 的方案讨论环节承担。

无源码且 dossier 的 `planning_refs` 引用了 `docs/project/design-input.md` 而该引用未获批准时，handoff MUST 为 `NEEDS_DESIGN_APPROVAL`；这一状态 MUST NOT 把 `initialization` 打回 PARTIAL，只要 `blockers` 为空且其余完成条件满足。已有源码工程的判定 MUST NOT 因本 requirement 改变。

无源码工程的 `goal` 与 `non_goals` MAY 记为 `status=NOT_VERIFIED`、`provenance=INFERRED`、空 `evidence` 与非空 `reason`；其余字段与其余情况 MUST NOT 因此放宽。

#### Scenario: BOOT-05-NO-DRAFT

- 前置条件：仅有全新需求，无源码，也没有讨论结论
- **WHEN** 完成通用初始化入口、接受项目资料并运行 doctor
- **THEN** 目标工程没有 `docs/project/design-input.md`；handoff 不是 NEEDS_DESIGN_APPROVAL；initialization=COMPLETE；runtime=NOT_RUN；不创建业务代码、Git 或模块目录
- 超时：30 秒（不含交互等待）
- 环境与证据：Host：目录快照与 doctor 报告
- 异常分类：CONSENT_REQUIRED / INVALID_EVIDENCE

#### Scenario: BOOT-05-DISCUSSION-ONLY

- 前置条件：方案讨论已把结论写入 `docs/project/design-input.md` 并被 dossier 的 `planning_refs` 引用，尚未批准
- **WHEN** 运行 doctor
- **THEN** handoff=NEEDS_DESIGN_APPROVAL；blockers 为空且其余条件满足时 initialization 仍为 COMPLETE；不生成业务代码、Git 或模块目录
- 超时：30 秒
- 环境与证据：Host：handoff 记录与 doctor 报告
- 异常分类：NEEDS_DESIGN_APPROVAL

#### Scenario: BOOT-05-EXISTING

- 前置条件：有白名单源码的已有工程
- **WHEN** 运行通用初始化入口与 doctor
- **THEN** 地图、覆盖、资料与 handoff 的判定与本 requirement 之前一致
- 超时：30 秒
- 环境与证据：Host：doctor 报告与回归测试
- 异常分类：PARTIAL / STALE

### Requirement: BOOT-06 讨论结论的结构与哈希批准

系统 SHALL 让设计批准继续绑定 `docs/project/design-input.md` 的 SHA256。被批准的文件 MUST 含「## 已确认决策」与「## 未决项」两节，「已确认决策」MUST 非空，「未决项」MUST 为空或「无」才允许批准。系统 MUST NOT 在未决项非空时记录批准，MUST NOT 在缺节或已确认决策为空时记录批准。两个错误码写在错误字段里，CLI 状态仍取已发布词表。批准 MUST 由 `accept-docs --approve design=SHA256` 记录，SHA256 由 Agent 计算，用户不计算。批准后文件被修改时，旧批准 MUST 失效。

#### Scenario: BOOT-06-APPROVE

- 前置条件：讨论结论两节齐全、已确认决策非空、未决项为空或「无」，用户明确批准
- **WHEN** Agent 运行 `accept-docs --approve design=<sha256>`
- **THEN** 批准写入项目资料状态与 handoff，handoff=READY_FOR_PLANNING；不产生业务实现、Git 或发布权限
- 超时：30 秒
- 环境与证据：Host：`project-docs.json`、`handoff.json` 与 doctor 报告
- 异常分类：INVALID_DESIGN_APPROVAL

#### Scenario: BOOT-06-UNDECIDED

- 前置条件：「未决项」不是「无」
- **WHEN** 附 `--approve design=<sha256>` 运行 `accept-docs`
- **THEN** 拒绝批准并返回带 UNDECIDED_DESIGN 的错误，CLI 状态为 NEEDS_DESIGN_APPROVAL；handoff 保持 NEEDS_DESIGN_APPROVAL
- 超时：30 秒
- 环境与证据：Host：CLI 返回值与 handoff 记录
- 异常分类：UNDECIDED_DESIGN

#### Scenario: BOOT-06-STRUCTURE

- 前置条件：缺「## 已确认决策」或「## 未决项」，或已确认决策为空
- **WHEN** 附 `--approve design=<sha256>` 运行 `accept-docs`
- **THEN** 拒绝批准并返回带 INVALID_DESIGN_STRUCTURE 的错误，CLI 状态为 INVALID_INPUT；handoff 保持 NEEDS_DESIGN_APPROVAL
- 超时：30 秒
- 环境与证据：Host：CLI 返回值与文件内容
- 异常分类：INVALID_DESIGN_STRUCTURE

#### Scenario: BOOT-06-HASH

- 前置条件：批准之后 `docs/project/design-input.md` 被修改
- **WHEN** 再次运行 `accept-docs` 而不带新的批准
- **THEN** 旧批准失效，handoff 回到 NEEDS_DESIGN_APPROVAL
- 超时：30 秒
- 环境与证据：Host：文件指纹与 handoff 记录
- 异常分类：NEEDS_DESIGN_APPROVAL
