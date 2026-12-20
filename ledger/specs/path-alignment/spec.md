# path-alignment Specification

## Purpose

规定工程壳内的目录名与调用前缀一致、计划文档位置的约定、发布调度避开整点，以及已失效的路径引用必须清理。目的是让"名字指向哪里"这件事没有第二种答案。

## Requirements

### Requirement: PATH-ALIGNMENT-R01 技能目录名与调用前缀一致

系统 SHALL 让技能组的目录名与该组技能的调用前缀一致，使按目录查找与按前缀称呼指向同一批文件。系统 SHALL 保持已归档 change 与未完成 change 正文中的历史路径不变。

#### Scenario: PATH-ALIGNMENT-R01-S01 按前缀能找到文件

- **WHEN** 按某个技能的调用前缀在仓库中定位它
- **THEN** 目录名与前缀一致，不存在两套名字

#### Scenario: PATH-ALIGNMENT-R01-S02 历史路径保持原样

- **WHEN** 已归档的 change 正文提到旧路径
- **THEN** 该路径保持原样，因为它记录的是当时的事实

### Requirement: PATH-ALIGNMENT-R02 计划文档位置有唯一约定

系统 SHALL 把工程壳的实施计划文档位置约定为 `docs/plans/`，SHALL NOT 在退役技能的命名空间下保留该约定。系统 SHALL 把计划文档排除在目标项目公共包之外。

#### Scenario: PATH-ALIGNMENT-R02-S01 新计划写入约定位置

- **WHEN** 需要写下工程壳的实施计划
- **THEN** 写入 `docs/plans/`，完成后归档到 `docs/archive/plans/`

#### Scenario: PATH-ALIGNMENT-R02-S02 计划文档不进入目标工程

- **WHEN** 生成目标项目的公共包
- **THEN** 计划文档及其链接不出现在载荷中

### Requirement: PATH-ALIGNMENT-R03 已失效的路径引用必须清理

系统 SHALL 清理指向已迁移或已删除目录的路径引用，包括代码里的排除清单、测试夹具和技能内的示例路径。

#### Scenario: PATH-ALIGNMENT-R03-S01 排除清单不留死项

- **WHEN** 运行时排除清单里有一条指向不存在的目录
- **THEN** 该条目被移除或更新到当前路径

#### Scenario: PATH-ALIGNMENT-R03-S02 示例路径不硬编码具体目录

- **WHEN** 技能正文里的示例写死了某个已变化的目录
- **THEN** 示例改为中性表述，不指向具体路径

### Requirement: PATH-ALIGNMENT-R04 发布调度避开整点

系统 SHALL 把周期发布的调度表达式设在整点之外，并在注释里说明原因。

#### Scenario: PATH-ALIGNMENT-R04-S01 调度时刻避开整点

- **WHEN** 检查发布工作流的调度表达式
- **THEN** 分钟数不是零，且注释说明避开整点的原因
