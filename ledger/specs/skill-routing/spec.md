# skill-routing Specification

## Purpose
规定随包分发的每个技能都有可指名的落点，阶段技能都带触发条件，并让对外指南能查到每条工作流用哪些技能。目的是让技能不再只是躺在包里占着上下文预算，而是每个都有"什么时候该用它"。

## Requirements

### Requirement: SKILL-ROUTING-R01 每个技能都有可指名的落点

系统 SHALL 让随公共包分发的每个技能，在阶段路由表或按需取用的参考技能段里有一个可指名的落点。系统 SHALL NOT 让技能只存在于分发包里而没有任何触发条件。系统 SHALL 让已被明确取代的技能移出分发，而不是留在包里不点名也不移除。

#### Scenario: SKILL-ROUTING-R01-S01 技能能被指名调用

- **WHEN** 一个技能在分发包内
- **THEN** 它的名称出现在阶段路由表或参考技能段，Agent 知道在什么条件下取用它

#### Scenario: SKILL-ROUTING-R01-S02 无落点的技能被报出

- **WHEN** 核对分发清单里的技能入口与路由表的点名
- **THEN** 某个技能在两处都没有名字时被报出，而不是被当作已接线放过

### Requirement: SKILL-ROUTING-R02 阶段技能必须带触发条件

系统 SHALL 让阶段路由表里点名的每个技能都带触发条件，说明在什么情况下用它。系统 SHALL NOT 只列技能名而不说条件。

#### Scenario: SKILL-ROUTING-R02-S01 条件可读

- **WHEN** 阅读阶段路由表的某一行
- **THEN** 该行每个技能名旁边都能看出它在什么情况下被取用

#### Scenario: SKILL-ROUTING-R02-S02 相邻技能的条件不混

- **WHEN** 同一阶段有两个都可能适用的技能
- **THEN** 各自的触发条件不同，Agent 不会两个都取或都不取

### Requirement: SKILL-ROUTING-R03 参考技能之间分工不重叠

系统 SHALL 让每个按需取用的参考技能带自己的触发条件。系统 SHALL NOT 让两个参考技能在同一条件下都成立。

#### Scenario: SKILL-ROUTING-R03-S01 参考技能各有位置

- **WHEN** 阅读按需取用的参考技能段
- **THEN** 每个参考技能都写明自己的触发条件，读者不会把两个技能当成同一件事的两种写法

### Requirement: SKILL-ROUTING-R04 对外指南能查到每条工作流的技能

系统 SHALL 让对外指南列出每条工作流用到的技能。系统 SHALL 让读者不必读阶段路由表就能知道一条工作流的技能构成。

#### Scenario: SKILL-ROUTING-R04-S01 读者查到工作流的技能

- **WHEN** 读者在指南里看某条工作流
- **THEN** 能看到这条工作流用哪些技能、哪些环节不靠技能

#### Scenario: SKILL-ROUTING-R04-S02 技能密集的工作流给出指向

- **WHEN** 某条工作流背后的技能多到不能逐个展开
- **THEN** 指南给出一行指向完整链条所在的位置

### Requirement: SKILL-ROUTING-R05 阶段归属在两处契约里一致

系统 SHALL 让同一个技能在技能路由文档与开发流程契约里被归到同一个阶段。系统 SHALL NOT 让同一技能在两处契约里归属不同阶段。系统 SHALL 以开发流程契约为准，因为它是完整流程的事实源，路由文档是它的精简指针。

#### Scenario: SKILL-ROUTING-R05-S01 归属一致时通过

- **WHEN** 一个技能在两处契约里被归到同一个阶段
- **THEN** 核对通过

#### Scenario: SKILL-ROUTING-R05-S02 归属不一致被检出

- **WHEN** 一个技能在路由文档里被归到一个阶段、在流程契约里被归到另一个阶段
- **THEN** 核对报出这两个阶段与该技能，不任选其一放过

### Requirement: SKILL-ROUTING-R06 被移除的技能不留悬空落点

系统 SHALL 让一个技能被移除后，活文档里不再有指向它的落点。系统 SHALL NOT 让路由文档继续点名一个已不在分发包里的技能。

#### Scenario: SKILL-ROUTING-R06-S01 移除后不再被点名

- **WHEN** 一个技能已从分发包移除
- **THEN** 活文档里不再出现它的名字，或出现时明确说明它已被取代

#### Scenario: SKILL-ROUTING-R06-S02 核对不把已移除技能算作无落点

- **WHEN** 核对每个技能的落点
- **THEN** 只检查仍在分发包里的技能，已移除的技能不产生误报

### Requirement: SKILL-ROUTING-R07 每条工作流恰好一个自动路由落点

系统 SHALL 让 `flow-01` 至 `flow-15` 在阶段路由表和对外指南中各有一个可指名的路由落点。系统 SHALL NOT 为同一工作流再提供第二个可自动选中的入口技能。工作流 2 的四条内部路径 MUST 留在 `flow-02` 正文中。

每条路由 SHALL 在它自己的进入条件成立时被机器路由单独选中为唯一主路由。同一时刻 MUST NOT 有两条路由同时成为主路由；不成立的路由仍留在条件桶里。

#### Scenario: SKILL-ROUTING-R07-S01 十五条都能被指名

- **WHEN** 核对分发清单中的路由技能与活文档落点
- **THEN** `flow-01` 至 `flow-15` 都出现在阶段路由或指南的工作流技能列中

#### Scenario: SKILL-ROUTING-R07-S02 日常开发不拆成多个自动入口

- **WHEN** 阅读工作流 2 的自动落点
- **THEN** 自动落点只有 `flow-02`，只读、文档、修复和新行为不是各自的技能名

#### Scenario: SKILL-ROUTING-R07-S03 每条路由在自己的条件下单独入选

- **WHEN** 路由判定给出主路由
- **THEN** 主路由恰好一条，且它的进入条件与该请求的事实一致

### Requirement: SKILL-ROUTING-R08 相邻路由的触发词不相交

系统 SHALL 让任意两条路由描述的触发词集合不相交。系统 SHALL 特别保证 `flow-06` 与 `flow-07`、`flow-14` 与 `flow-15` 的触发词不同。系统 MUST NOT 只写技能名而不写触发条件。

#### Scenario: SKILL-ROUTING-R08-S01 共用触发词被报出

- **WHEN** 两条路由描述包含同一个触发词
- **THEN** 核对报出这两个流程标识和该触发词

#### Scenario: SKILL-ROUTING-R08-S02 取证与归并不会同时成为唯一入口

- **WHEN** 用固定的取证说法和固定的证据归并说法分别匹配路由描述
- **THEN** 前者只匹配 `flow-06`，后者只匹配 `flow-07`

### Requirement: SKILL-ROUTING-R09 组合清单与两处契约的技能列一致

系统 SHALL 让组合清单、阶段路由所点名的成员技能，以及对外指南的工作流技能列，对同一流程标识列出同一组技能。系统 SHALL 以组合清单为准。成员技能的阶段归属仍 MUST 与开发流程契约一致。

#### Scenario: SKILL-ROUTING-R09-S01 指南技能列漂移被报出

- **WHEN** 指南为某条工作流列出的技能与组合清单不同
- **THEN** 核对报出该流程标识以及多出或缺少的技能名

#### Scenario: SKILL-ROUTING-R09-S02 成员技能的阶段归属保持原契约

- **WHEN** `to-tickets` 仍被开发流程契约归到计划阶段
- **THEN** 阶段路由也把它归到计划阶段，不因新增 `flow-02` 落点而改到另一个阶段
