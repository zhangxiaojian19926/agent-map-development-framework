## MODIFIED Requirements

### Requirement: PROJECT-LAYOUT-GOVERNANCE-R02 Runtime distribution allowlist

初始化或升级目标项目时，系统 SHALL 仅向 `.agent-framework/` 复制目标项目运行所需的明确文件集合。维护者测试、历史验收、历史计划、发布工作流及仅服务于公共工程壳开发的资料 MUST NOT 因位于通用文档目录而被复制。运行时必需的公共规则、技能、模板、CLI 和许可证 MUST 保持完整，已有项目人工内容 MUST 被保留。分发复制 SHALL 保留源文件的可执行位：源分发中可执行的脚本 MUST 在安装副本中同样可执行，MUST NOT 因复制而降级为仅可读。安装副本中由系统写入的普通文档 SHALL 具有组可读权限，MUST NOT 退化为仅所有者可读。

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R02-S01 New project receives only runtime content

- **WHEN** 用有效输入初始化一个新的目标项目
- **THEN** 目标项目的公共包包含运行所需入口、规则、技能、模板、CLI、清单和许可证
- **AND** 目标项目不包含公共壳测试、历史计划、历史验收、发布工作流或维护者专用资料

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R02-S02 Existing project is upgraded

- **WHEN** 在已有业务项目上执行受授权的公共包升级
- **THEN** 仅公共包和受管入口按归属规则更新
- **AND** `docs/project/` 人工正文、模块局部规则、业务源码、知识内容和活跃账本 change 不被覆盖或归档

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R02-S03 Runtime payload is incomplete

- **WHEN** 运行时白名单遗漏初始化或后续开发所需文件
- **THEN** 分发检查或目标项目验证 MUST 失败并指出缺失内容，不得仅凭复制命令成功报告完整接入

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R02-S04 Executable script loses its execute bit in the installed copy

- **WHEN** 一个目标项目安装了公共包副本，且分发源中的脚本在源仓库可执行
- **THEN** 安装副本中该脚本同样可执行，按文档给出的直接调用方式能够运行
- **AND** 权限退化时安装或升级流程 MUST 失败并指出具体文件，MUST NOT 仅凭复制成功报告接入完成

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R02-S05 Installed project documents are owner-only

- **WHEN** 框架向目标工程写入受管文档
- **THEN** 这些文档对同组用户可读，MUST NOT 因落盘实现而退化为仅所有者可读

### Requirement: PROJECT-LAYOUT-GOVERNANCE-R06 Layout validation and usable delivery flow

公共工程壳 SHALL 将目录治理纳入分发检查和目标项目验证，并提供初始化、日常开发、模块变更、框架升级和最终交付的可跟随流程。验证 MUST 覆盖链接、运行时文件完整性、文件权限、人工内容保护、本机状态隔离和变更追踪，不得仅以文档文件存在证明流程可用。分发检查 MUST 覆盖权限维度：清单登记为可执行的分发文件 MUST 在分发源与安装副本中都可执行；清单登记为不可执行的分发文件 MUST NOT 在安装副本中被赋予执行位。

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R06-S01 Distribution validation detects layout drift

- **WHEN** 文档链接失效、清单未更新、运行时包含维护者专用文件或必要文件缺失
- **THEN** 公共检查或相关测试失败并给出可定位的错误，CI 不得通过该分发状态

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R06-S02 User follows the standard development flow

- **WHEN** 使用者依次执行初始化、继续变更、模块变更、框架升级或交付指南
- **THEN** 指南能够说明各阶段的输入、目录读写范围、授权边界、验证证据和完成状态
- **AND** 查询、文档、缺陷修复与新行为仍遵循各自既有流程，不因目录指南被统一成无差别全量流程

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R06-S03 Permission drift is reported by the distribution check

- **WHEN** 分发清单登记的可执行文件在磁盘上没有执行位，或安装副本丢失了执行位
- **THEN** 分发检查失败并指出该文件的相对路径与期望权限
- **AND** 检查保持只读，MUST NOT 通过修改文件权限来让自身通过

#### Scenario: PROJECT-LAYOUT-GOVERNANCE-R06-S04 项目侧权限检查只判定运行时包实际分发的文件

- **WHEN** 清单登记的可执行文件属于公共壳自身保留、从不随运行时包分发的门禁
- **THEN** 目标工程的权限检查不把它当成缺失副本
- **AND** 清单仍登记全部分发可执行文件，源仓库的分发检查照常校验每一个的执行位
