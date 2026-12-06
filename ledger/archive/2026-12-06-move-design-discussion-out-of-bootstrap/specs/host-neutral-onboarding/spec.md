## MODIFIED Requirements

### Requirement: HN-05 工程资料完整性

系统 MUST 区分骨架PREPARED与初始化COMPLETE。完整初始化需要项目事实、所有选定模块的局部开发资料和明确交接；空字段、占位模板或仅导航链接不能满足完整性。无源码的全新需求在方案讨论之前，设计类字段 MUST 标为 NOT_APPLICABLE 并写明原因，MUST NOT 以占位内容冒充设计；`goal` 与 `non_goals` MAY 记为 NOT_VERIFIED + INFERRED 并写明原因。源码事实、批准设计、推断和未验证命令 SHALL 分别标注来源及状态，不凭文档结构宣称语义正确。

#### Scenario: HN-05-DOCS

- 前置条件：三个已获取模块有当前有效分析，当前授权包含工程资料写入。
- **WHEN** Agent完成资料并请求初始化验收
- **THEN** 项目目标、架构、接口双方、集成顺序、约束及资源均有内容；每模块用途、入口、输入输出、内部职责、依赖、命令前提及验证状态均有来源；任一必需字段为占位或缺失则返回PARTIAL及缺项
- 超时：机器校验30秒；Agent分析单次20分钟，超时保留进度。
- 证据：Host；结构校验、文件内容、引用与Agent语义复核。
- 异常分类：INCOMPLETE_DOCUMENTATION或INVALID_EVIDENCE。

#### Scenario: HN-05-PRESERVE

- 前置条件：一个模块含人工AGENTS，一个只读模块缺入口，一个可写模块缺入口。
- **WHEN** 生成模块开发资料
- **THEN** 人工正文保持原字节；只读模块在项目侧建立等价完整入口；可写模块生成完整局部AGENTS；语义冲突单列交接并阻止COMPLETE，不覆盖人工规则
- 超时：30秒。
- 证据：Host；前后hash、只读目录零写入和导航检查。
- 异常分类：RULE_CONFLICT或CONSENT_REQUIRED。

#### Scenario: HN-05-NOSOURCE

- 前置条件：无源码的全新需求，方案讨论尚未进行
- **WHEN** Agent 完成项目资料并请求初始化验收
- **THEN** 设计类字段标 NOT_APPLICABLE 并写明原因；goal 与 non_goals 标 NOT_VERIFIED + INFERRED 并写明原因；不写设计草案，不以占位内容冒充设计
- 超时：机器校验30秒
- 证据：Host；结构校验、文件内容与 doctor 报告
- 异常分类：INCOMPLETE_DOCUMENTATION或INVALID_EVIDENCE

### Requirement: HN-07 新工程设计与开发交接

系统 SHALL 为已有及全新工程保存可恢复的开发交接；明确版本、目标、规格/计划引用、关键未知项、下一动作及所需授权。没有源码的新工程 SHALL 不虚构源码图，初始化阶段 MUST NOT 写设计草案，也 MUST NOT 因缺少设计批准而把交接记为 NEEDS_DESIGN_APPROVAL；讨论结论由 `flow-02` 的方案讨论环节写入 `docs/project/design-input.md`，未批准时交接为 NEEDS_DESIGN_APPROVAL。未批准设计或实施时 MUST NOT 自动开发业务。

#### Scenario: HN-07-NEW

- 前置条件：仅有新需求，无仓库、源码或讨论结论。
- **WHEN** 完成通用初始化入口并运行doctor
- **THEN** 不写设计草案；handoff不为NEEDS_DESIGN_APPROVAL；blockers为空且其余条件满足时initialization=COMPLETE；实际地图N/A；下一项是`flow-02`的方案讨论环节；不生成业务代码或Git
- 超时：机器校验30秒；等待用户决定不记超时失败。
- 证据：Host；目录差异、交接记录和doctor报告。
- 异常分类：CONSENT_REQUIRED或INVALID_EVIDENCE。

#### Scenario: HN-07-CONTINUE

- 前置条件：工程资料完整且相同范围的规格与实施计划已批准。
- **WHEN** 当前或新会话Agent收到继续开发请求
- **THEN** 读取交接和活动 change 的 proposal.md、delta spec、design.md 与 tasks.md，核对版本/权限后进入适用任务，不让用户重新填写机器参数或重复批准相同范围；缺关键审批只停止依赖它的操作
- 超时：上下文检查30秒。
- 证据：Host；状态核对及真实宿主轨迹。
- 异常分类：STALE或CONSENT_REQUIRED。

#### Scenario: HN-07-DISCUSSION

- 前置条件：方案讨论已把结论写入`docs/project/design-input.md`并被planning_refs引用，尚未批准。
- **WHEN** 运行doctor
- **THEN** handoff=NEEDS_DESIGN_APPROVAL；blockers为空且其余条件满足时initialization仍为COMPLETE；不生成业务代码或Git
- 超时：机器校验30秒。
- 证据：Host；交接记录与doctor报告。
- 异常分类：NEEDS_DESIGN_APPROVAL。
