# plan-slicing Specification

## Purpose

规定计划阶段的任务分解纪律：工作如何切成垂直切片、切片之间如何声明阻塞关系、切片落在哪里、每条切片必须携带哪些字段、跨模块切片需要哪些额外信息、以及计划文档本身长什么样。技艺层来自上游参考，格式与纪律层为本框架本地改编，两者同属一个技能入口，不产生第二套任务状态。

## Requirements

### Requirement: PLAN-SLICING-R01 垂直切片分解

系统 SHALL 把工作切成切穿各层的 tracer bullet 垂直切片，每片单独可演示或可验证。系统 SHALL NOT 把工作拆成按层平铺的序列。系统 SHALL 对宽重构采用 expand–contract 三段，不把它塞进单个切片。

#### Scenario: PLAN-SLICING-R01-S01 切片是端到端的

- **WHEN** 分解工作
- **THEN** 每片交付一个从用户视角可观察的完整行为，横跨所需的各层，而不是只做其中一层

#### Scenario: PLAN-SLICING-R01-S02 拒绝水平切片

- **WHEN** 出现"先写完全部接口再写全部实现"或"先写完全部测试再写全部实现"的分解
- **THEN** Agent 改为逐片推进，每片是一轮可独立验证的完整路径

#### Scenario: PLAN-SLICING-R01-S03 宽重构的展开与收缩

- **WHEN** 一次机械改动的影响面横跨整个代码库
- **THEN** Agent 先扩展出并行形式、迁移调用方、再在无调用者后删除旧形式，每段各自成片并保持可运行

### Requirement: PLAN-SLICING-R02 阻塞边与任务图

系统 SHALL 要求每条切片声明它被哪些切片阻塞，无阻塞者的切片可立即开始。系统 SHALL 在发布前向用户展示分解结果，并就切片粒度与阻塞关系是否正确取得确认。

#### Scenario: PLAN-SLICING-R02-S01 阻塞边必须真实

- **WHEN** 声明某条切片的阻塞关系
- **THEN** 只声明真正构成前置条件的切片，不把"顺手可以做"写成阻塞

#### Scenario: PLAN-SLICING-R02-S02 粒度与阻塞关系需确认

- **WHEN** 切片分解完成
- **THEN** Agent 展示每条切片的标题、阻塞对象和交付行为，并请用户确认粒度与阻塞关系，直到用户认可

### Requirement: PLAN-SLICING-R03 切片落在变更的任务清单

系统 SHALL 把切片写入当前 change 的任务清单，并在其中声明交付行为、覆盖的 Requirement 与 Scenario、验收条件与阻塞边。系统 SHALL NOT 在计划文档中维护第二份任务状态。

#### Scenario: PLAN-SLICING-R03-S01 唯一任务状态源

- **WHEN** 切片完成并勾选
- **THEN** 勾选发生在 change 的任务清单中，计划文档不重复记录完成状态

#### Scenario: PLAN-SLICING-R03-S02 计划文档只承载细节

- **WHEN** 需要实施细节
- **THEN** 细节写在计划文档中并在 change 内引用，文档不复制任务清单内容

### Requirement: PLAN-SLICING-R04 每条切片的必备字段

系统 SHALL 要求每条切片声明目标模块与文件、输入输出、接口提供方与消费方、覆盖的 Requirement 与 Scenario、最小测试与预期结果。系统 SHALL 禁止占位内容。

#### Scenario: PLAN-SLICING-R04-S01 切片接口可被单独实施者理解

- **WHEN** 某条切片的实施者只读自己那一条
- **THEN** 其接口段写明它消费什么、产出什么，后续切片依赖的命名与类型可据此对接

#### Scenario: PLAN-SLICING-R04-S02 禁止占位

- **WHEN** 计划中出现"待定""补充错误处理""同上"或只有描述没有具体内容的代码步骤
- **THEN** Agent 判定为计划失败并补齐，不用占位符蒙混

### Requirement: PLAN-SLICING-R05 跨模块切片的额外字段

系统 SHALL 要求跨模块切片显式声明依赖顺序、接口责任、可并行边界、集成验收与恢复方式。系统 SHALL 保证同一文件只有一个写入责任方。

#### Scenario: PLAN-SLICING-R05-S01 可并行边界被显式化

- **WHEN** 多个切片涉及不同模块且互不依赖
- **THEN** 阻塞边让它们可并行执行，并声明各自的写入责任范围

#### Scenario: PLAN-SLICING-R05-S02 共享文件的切片被串行化

- **WHEN** 两个切片会写同一个文件
- **THEN** 它们之间声明阻塞关系，或把该文件的写入归给其中一条

#### Scenario: PLAN-SLICING-R05-S03 集成失败有恢复方式

- **WHEN** 跨模块集成在部分完成后失败
- **THEN** 切片已声明恢复方式，说明回到哪个状态、如何继续

### Requirement: PLAN-SLICING-R06 计划自查

系统 SHALL 在计划完成后自查规格覆盖、占位内容、命名与类型一致性，以及阻塞边无环且起始切片可独立开始。

#### Scenario: PLAN-SLICING-R06-S01 规格覆盖自查

- **WHEN** 计划写完
- **THEN** Agent 逐条 Requirement 与 Scenario 核对，指出没有切片覆盖的缺口并补上

#### Scenario: PLAN-SLICING-R06-S02 阻塞边自查

- **WHEN** 计划写完
- **THEN** Agent 确认阻塞关系无环，且没有阻塞者的切片确实可以独立开始

### Requirement: PLAN-SLICING-R07 技能替换与引用一致

系统 SHALL 以新的切片分解技能作为计划阶段的唯一入口，下线旧入口，并更新引擎内交叉引用、阶段路由、计划阶段步骤与文档计数。

#### Scenario: PLAN-SLICING-R07-S01 不再引用已下线的技能

- **WHEN** 检查引擎内技能引用、阶段路由、计划阶段步骤与指南
- **THEN** 其中不再出现已下线的计划技能名称，历史归档与历史 change 记录中的原有路径保持原样

#### Scenario: PLAN-SLICING-R07-S02 计数一致

- **WHEN** 运行分发结构检查
- **THEN** 检查通过，且清单声明的技能总数等于实际技能入口数
