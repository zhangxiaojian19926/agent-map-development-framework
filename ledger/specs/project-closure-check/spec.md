# project-closure-check Specification

## Purpose
让使用者项目能自己发现并清掉收口欠账：活动 change 未同步规格、未归档、地图证据失效、初始化未完成。目的是让"做了一半"在项目自己的持续集成里当场暴露，而不是靠公共壳维护者事后发现。

## Requirements

### Requirement: PROJECT-CLOSURE-CHECK-R01 欠账检查随公共包送达使用者项目

系统 SHALL 把面向使用者的欠账检查放进公共包的运行时载荷，使使用者项目不依赖公共壳仓库即可运行该检查。系统 SHALL 让该检查与公共壳自身使用的是同一份判定实现。

#### Scenario: PROJECT-CLOSURE-CHECK-R01-S01 使用者项目能直接运行

- **WHEN** 使用者项目安装公共包后运行欠账检查
- **THEN** 检查可执行，并报告该项目自身的欠账，公共壳仓库不在场也能得出结论

#### Scenario: PROJECT-CLOSURE-CHECK-R01-S02 两边判定一致

- **WHEN** 公共壳与使用者项目分别对同一个 change 运行欠账判定
- **THEN** 两者对"该 change 是否已完成"的结论一致，不产生第二套完成判据

### Requirement: PROJECT-CLOSURE-CHECK-R02 检查只读并覆盖五类欠账

系统 SHALL 让该检查只读不写：它不移动 change，不合并规格，不改地图，不重跑索引，不改工程配置。系统 SHALL 报告以下四类欠账：活动 change 中任务已完成但能力规格未同步；能力规格已同步但 change 未归档；地图登记的证据因源码漂移而失效；工程初始化未完成。系统 SHALL 另外报告分发副本的权限漂移：清单登记为可执行的分发文件在安装副本中丢失执行位时，该检查 MUST 报出该文件。

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S01 报出未同步的 change

- **WHEN** 一个 change 的任务已全部完成，但它的能力规格不在 `ledger/specs/` 里
- **THEN** 检查报出该 change 及其缺失的能力

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S02 报出未归档的 change

- **WHEN** 一个 change 的能力规格已同步，但它仍在活动区
- **THEN** 检查报出它需要走归档流程

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S03 报出失效的地图证据

- **WHEN** 地图登记的证据哈希或锚点与当前源码不符
- **THEN** 检查报出失效的证据及失效原因，区分源码漂移与锚点丢失

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S04 报出未完成的初始化

- **WHEN** 工程的初始化状态不是 COMPLETE
- **THEN** 检查报出当前状态与缺口，不把未完成报成已完成

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S05 检查不修改仓库

- **WHEN** 运行该检查
- **THEN** 仓库内容不发生任何改变

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S06 报出丢失执行位的分发副本

- **WHEN** 安装副本中清单登记为可执行的文件没有执行位
- **THEN** 检查报出该文件及其相对路径，说明重新安装公共包才能修复
- **AND** 检查保持只读，MUST NOT 通过修改权限让自身通过

#### Scenario: PROJECT-CLOSURE-CHECK-R02-S07 不把公共壳自用门禁当成缺失副本

- **WHEN** 清单登记的可执行文件属于公共壳自身保留、从不随运行时包分发的门禁
- **THEN** 检查不把它报成安装副本缺失
- **AND** 运行时包确实分发而副本缺失的可执行文件仍然报出

### Requirement: PROJECT-CLOSURE-CHECK-R03 默认只报告，严格模式才失败

系统 SHALL 让该检查在检出欠账时默认写出报告并以成功状态退出。系统 SHALL 让严格模式在检出欠账时以失败状态退出。系统 SHALL 让两种模式的欠账清单内容一致。

#### Scenario: PROJECT-CLOSURE-CHECK-R03-S01 默认只报告

- **WHEN** 检出欠账且未启用严格模式
- **THEN** 检查输出欠账清单并以成功状态退出，Agent 不会被欠账卡死

#### Scenario: PROJECT-CLOSURE-CHECK-R03-S02 严格模式失败

- **WHEN** 检出欠账且启用严格模式
- **THEN** 检查以失败状态退出，且输出与默认模式相同的欠账清单

### Requirement: PROJECT-CLOSURE-CHECK-R04 持续集成模板按需提供

系统 SHALL 以可选片段的形式提供使用者项目的持续集成模板。系统 SHALL NOT 自动写入或改写使用者项目已有的持续集成配置。

#### Scenario: PROJECT-CLOSURE-CHECK-R04-S01 模板可取用

- **WHEN** 使用者项目要把欠账检查接入持续集成
- **THEN** 可以取到该模板并自行采用，模板中标明固定版本的依赖

#### Scenario: PROJECT-CLOSURE-CHECK-R04-S02 不改用户已有配置

- **WHEN** 公共包升级到使用者项目
- **THEN** 使用者项目已有的持续集成配置不被自动写入或改写

### Requirement: PROJECT-CLOSURE-CHECK-R05 知识回执进入同一份欠账报告

系统 SHALL 让使用者项目的欠账检查同时报告活动 change 的知识回执欠账。欠账包括回执缺失、回执指向的页面不存在，以及来源哈希不符。系统 MUST 使用与既有欠账相同的退出规则：默认写出报告并以成功状态退出，严格模式以失败状态退出。系统 MUST NOT 因该检查创建知识库、写入知识页或移动 change。本能力生效前已经归档且没有回执的 change，MUST NOT 被这份报告当成欠账。

#### Scenario: PROJECT-CLOSURE-CHECK-R05-S01 使用者项目看见缺失的回执

- **WHEN** 使用者项目中一个 change 的任务已全部完成，能力规格已同步，但没有相符的知识回执
- **THEN** 欠账报告列出该 change 的知识回执欠账，并且没有新建知识库

#### Scenario: PROJECT-CLOSURE-CHECK-R05-S02 严格模式因知识欠账失败

- **WHEN** 同一知识回执欠账存在且启用严格模式
- **THEN** 检查以失败状态退出，输出与默认模式相同的欠账清单
