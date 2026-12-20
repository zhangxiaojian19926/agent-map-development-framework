# guide-learning-path Specification

## Purpose
规定对外指南必须能让读者从零掌握 15 条工作流，而不只是逐条查阅怎么用。目的是让读者读完后能说出工作流彼此的关系、共享机制怎么运作、状态码意味着什么，以及自己是否真的掌握了。

## Requirements

### Requirement: GUIDE-LEARNING-PATH-R01 指南给出学习路径而非只给任务路由

系统 SHALL 让对外指南给出 15 条工作流之间的关系、哪几条构成主线、哪些是支线，以及按什么顺序学。系统 SHALL 把任务路由与学习路径区分开：任务路由回答"我现在该走哪条"，学习路径回答"我该按什么顺序读"。 教程「每条工作流详解」的每个小节 MUST 与对应路由正文的路径与环节同名、同数量。 教程 MUST NOT 保留一条路由正文里不存在的路径；属于其它路由的动作 MUST 以指向那一条路由的方式说明，不作为本路由的路径列出。

同一工作流在教程、对外指南与引导卡里 MUST 用同一个名称，教程内不同章节之间 MUST NOT 出现两个名字。

#### Scenario: GUIDE-LEARNING-PATH-R01-S01 读者看出主线

- **WHEN** 读者读完指南的全景部分
- **THEN** 能说出从接入到交付依次经过哪几条工作流，以及其余支线各自在什么时机进入

#### Scenario: GUIDE-LEARNING-PATH-R01-S02 两种导航不混淆

- **WHEN** 指南同时提供任务路由表和学习顺序
- **THEN** 两处各自说明自己回答什么问题，读者不会把"我现在该走哪条"当成学习顺序

#### Scenario: GUIDE-LEARNING-PATH-R01-S03 教程的路径与路由正文对齐

- **WHEN** 比对教程「工作流 2」列出的路径与 `flow-02` 正文的路径
- **THEN** 两者的路径集合相同，且包含方案讨论

#### Scenario: GUIDE-LEARNING-PATH-R01-S04 同一工作流只有一个名字

- **WHEN** 在同一份指南里查找某条工作流的名字
- **THEN** 所有出现处都相同

### Requirement: GUIDE-LEARNING-PATH-R02 指南给出连续主线走查

系统 SHALL 让对外指南给出一条从第一步到交付的连续走查。系统 SHALL 让走查中的每一步写清进入状态、做什么、状态怎么变、留下什么产物、以及该步特有的注意事项。

#### Scenario: GUIDE-LEARNING-PATH-R02-S01 读者看到连续状态演进

- **WHEN** 读者读主线走查
- **THEN** 能看到同一个项目在每一步的前后状态，以及每步留下的产物

#### Scenario: GUIDE-LEARNING-PATH-R02-S02 走查标明容易误读的地方

- **WHEN** 某一步的状态容易被当成"已经全部完成"
- **THEN** 走查在该步的注意事项里明确写出它不证明什么

### Requirement: GUIDE-LEARNING-PATH-R03 共享机制模型集中成文

系统 SHALL 让对外指南提供一处集中讲解共享机制模型的文档。系统 SHALL 让该文档覆盖 doctor 的各个维度、关系地图的发布时机、handoff 的状态含义、最小账本的三个区，以及授权能力的划分。系统 SHALL NOT 让这些机制只能从各条工作流的散落段落里拼出来。

#### Scenario: GUIDE-LEARNING-PATH-R03-S01 读者先建立心智模型

- **WHEN** 读者在读具体工作流之前查阅机制模型
- **THEN** 能一次性查到 doctor 各维度回答什么问题、地图什么时候必须重建、授权怎么分

#### Scenario: GUIDE-LEARNING-PATH-R03-S02 正文指向模型

- **WHEN** 指南正文出现状态码或机制名
- **THEN** 读者有明确的去处查它的完整含义，而不必自己拼凑

### Requirement: GUIDE-LEARNING-PATH-R04 状态词典集中且给出下一步

系统 SHALL 让对外指南提供一处按域分组的完整状态词典。系统 SHALL 让每个状态码同时给出含义与下一步动作。系统 SHALL 让容易混淆的状态组显式区分。

#### Scenario: GUIDE-LEARNING-PATH-R04-S01 读者看到状态就知道做什么

- **WHEN** 读者遇到一个状态码
- **THEN** 能在词典里查到它属于哪一域、代表什么、下一步做什么

#### Scenario: GUIDE-LEARNING-PATH-R04-S02 易混状态被区分

- **WHEN** 两个状态含义相近但修法不同
- **THEN** 词典分别列出并说明各自的原因与修法

### Requirement: GUIDE-LEARNING-PATH-R05 读后可以自检

系统 SHALL 让对外指南提供一份读后自检清单。系统 SHALL 让清单中的每一题指向读者答不上来时应回看的具体位置。系统 SHALL 说明自检只是自查，不能替代独立评审与真实环境证据。

#### Scenario: GUIDE-LEARNING-PATH-R05-S01 读者能定位自己的缺口

- **WHEN** 读者自检时有一题答不上来
- **THEN** 清单给出该题对应的回看位置，读者能直接补上

#### Scenario: GUIDE-LEARNING-PATH-R05-S02 自检的边界被写明

- **WHEN** 读者读自检清单的说明
- **THEN** 知道自检不能替代工作流要求的独立评审和真实环境证据
