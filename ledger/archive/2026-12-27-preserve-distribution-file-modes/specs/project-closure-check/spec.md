## MODIFIED Requirements

### Requirement: PROJECT-CLOSURE-CHECK-R02 检查只读并覆盖四类欠账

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
