# session-retrospective Specification

## Purpose

规定会话复盘的纪律：复盘如何被触发、候选必须有什么、七个检查类别在本框架里各自指向什么、复盘结果记到哪里以及如何标注状态。方法层来自上游参考，适配层规定其在本框架内的落点。

## Requirements

### Requirement: SESSION-RETROSPECTIVE-R01 按需触发，不主动发起

系统 SHALL 把会话复盘作为用户调用型技能：只有用户明确要求复盘时才执行，系统 MUST NOT 主动发起复盘。系统 SHALL 在 Claude 侧声明 `disable-model-invocation`，在 Codex 侧声明 `allow_implicit_invocation: false`，两种声明不得互相矛盾。

#### Scenario: SESSION-RETROSPECTIVE-R01-S01 用户未要求时不触发

- **WHEN** 会话中出现可以复盘的迹象但用户没有要求
- **THEN** 系统不主动发起复盘，也不因此打断当前任务

#### Scenario: SESSION-RETROSPECTIVE-R01-S02 两种形态声明一致

- **WHEN** 检查该技能的调用形态声明
- **THEN** 两侧声明都存在且指向同一种形态，不出现一侧禁止自动调用而另一侧允许的矛盾

### Requirement: SESSION-RETROSPECTIVE-R02 候选必须绑定证据

系统 SHALL 要求每条改进候选绑定会话中的具体证据，说明实际发生了什么、期望是什么。系统 MUST NOT 把无法绑定证据的猜测记入清单。

#### Scenario: SESSION-RETROSPECTIVE-R02-S01 候选需要可指向的证据

- **WHEN** 产出一条改进候选
- **THEN** 该候选指明会话中的具体依据；若指不出，则丢弃而不是记入

### Requirement: SESSION-RETROSPECTIVE-R03 本框架的检查范围映射

系统 SHALL 把上游的七个检查类别映射到本框架的实际位置：规范文档、分发检查与测试入口、steering 文件位置、工具与信息获取路径。系统 SHALL 在提出新检查前先读取本仓库已有的检查命令。

#### Scenario: SESSION-RETROSPECTIVE-R03-S01 先读已有检查

- **WHEN** 某类别下怀疑缺少自动化检查
- **THEN** 先核对仓库已有的检查命令与 CI 工作流，识别"已存在但未接线"的检查，而不是直接提出新增

#### Scenario: SESSION-RETROSPECTIVE-R03-S02 机械与判断项分界

- **WHEN** 判断某条规则应写成检查还是留在文档
- **THEN** 机械可判定的规则进入检查，判断项留在规范文档并指明归属文件

### Requirement: SESSION-RETROSPECTIVE-R04 复盘结果记录与状态标注

系统 SHALL 把复盘结果记录在维护者文档下，逐条标注已做、已排期或待决定。系统 SHALL 在下一次复盘时处理上一轮遗留的待决定项，而不是并列堆叠。

#### Scenario: SESSION-RETROSPECTIVE-R04-S01 每条候选有状态

- **WHEN** 一条候选被记入复盘记录
- **THEN** 它带有状态标注和证据出处，不出现无状态的候选

#### Scenario: SESSION-RETROSPECTIVE-R04-S02 遗留项被处理

- **WHEN** 进行下一次复盘
- **THEN** 上一轮的待决定项被重新处理或明确关闭，不被新候选淹没
