# workflow-guide-consistency Specification

## Purpose
规定框架的流程契约、对外操作指南与 CI 实际执行三者之间的一致性要求，并规定用自动检查发现这类漂移。目的是让读者照指南执行时走的就是 CI 跑的那一套，而不是两套各跑各的。

## Requirements

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R01 流程摘要与分节步骤一致

系统 SHALL 让流程契约文件的完整行为变更路线摘要行覆盖该文件分节声明的实现阶段全部步骤。系统 SHALL NOT 让摘要行遗漏分节已声明的步骤。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R01-S01 摘要行覆盖全部实现阶段步骤

- **WHEN** 比对流程契约文件的任务循环摘要行与实现阶段分节
- **THEN** 分节声明的每个步骤名都出现在摘要行中，步骤顺序相同

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R01-S02 摘要行漏步被检出

- **WHEN** 摘要行遗漏了分节已声明的某个步骤
- **THEN** 自动检查报出该摘要行与被遗漏的步骤名

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R02 指南列出的门禁与 CI 实际一致

系统 SHALL 让对外操作指南中描述公共壳验证工作流的部分，列出 CI 验证工作流实际执行的全部检查命令。系统 SHALL NOT 让指南的门禁清单少于 CI 实际执行的检查。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R02-S01 指南覆盖 CI 全部门禁

- **WHEN** 从 CI 验证工作流中提取实际执行的检查命令
- **THEN** 指南工作流的流程行与提示词都包含这些命令

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R02-S02 指南漏掉一道门禁被检出

- **WHEN** 指南的流程行或提示词缺少 CI 实际执行的某道门禁
- **THEN** 自动检查报出缺失的门禁命令

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R03 活文档的时刻与调度表达式一致

系统 SHALL 让所有陈述当前发布调度时刻的活文档，与发布工作流实际的调度表达式表示同一时刻。系统 SHALL 让这些文档同时给出 UTC 时刻与对应的本地时刻。系统 SHALL NOT 把记录历史事实的文档纳入该一致性判定。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R03-S01 活文档时刻匹配调度表达式

- **WHEN** 读取发布工作流的调度表达式并换算为 UTC 与北京时间
- **THEN** 每个陈述发布调度时刻的活文档写出的时刻都与换算结果一致

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R03-S02 时刻过期被检出

- **WHEN** 调度表达式变更而某个活文档仍写旧的时刻
- **THEN** 自动检查报出该文档中的旧时刻与当前调度表达式的差异

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R03-S03 历史文档不参与判定

- **WHEN** 变更日志或归档记录里提到改动前的时刻
- **THEN** 这些文档不被报出，因为它们记录的是当时的事实

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R04 检查从事实源推导期望值

系统 SHALL 让文档契约检查的期望值从仓库内的事实源推导，而不是维护者手写的清单。事实源包括流程契约文件的实现阶段分节、CI 验证工作流的实际检查命令与发布工作流的调度表达式。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R04-S01 新增门禁后检查自动跟随

- **WHEN** CI 验证工作流新增一道检查命令
- **THEN** 检查期望的门禁集合随之改变，指南被要求补上该门禁

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R04-S02 未知形态的 CI 步骤被拦下

- **WHEN** CI 验证工作流新增一道检查命令，其形态不在检查器认识的范围内
- **THEN** 检查报出该步骤未识别，不把它当作"没有门禁"放过

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R05 自动检查接入分发检查

系统 SHALL 在公共壳的分发结构检查中执行文档契约检查。系统 SHALL 保证该检查能通过人为制造偏差被证伪。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R05-S01 文档漂移使分发检查失败

- **WHEN** 人为改坏指南中的门禁清单
- **THEN** 分发结构检查以非零状态退出并指出该文档

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R05-S02 检查可被证伪

- **WHEN** 测试人为制造摘要行漏步、门禁漏列与时刻过期三种偏差
- **THEN** 三种偏差都被检出，而当前仓库的实际文件通过检查

### Requirement: WORKFLOW-GUIDE-CONSISTENCY-R06 指南声明的状态码必须真实存在

系统 SHALL 让对外指南与其状态词典中声明的每个状态码，都在随公共包发布的代码里真实存在。系统 SHALL 让分发结构检查把这一条作为门禁，使文档无法声明代码从不会产生的状态。系统 SHALL 让受检的状态表在文档中被显式标记，未标记的状态表按未受检报出而不是静默跳过。

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R06-S01 词典只声明真实状态

- **WHEN** 运行分发结构检查
- **THEN** 检查通过，且通过信息说明已校验状态词表

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R06-S02 编造的状态码被检出

- **WHEN** 指南或状态词典里出现随包代码中不存在的状态码
- **THEN** 检查报出该状态码与所在文档并以失败状态退出

#### Scenario: WORKFLOW-GUIDE-CONSISTENCY-R06-S03 未标记的状态表被检出

- **WHEN** 某个文档里的状态表没有被标记为受检区域
- **THEN** 检查报出该文档未受检，不把它当成"没有状态码"放过
