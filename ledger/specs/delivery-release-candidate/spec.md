# delivery-release-candidate Specification

## Purpose

为已完成相应开发与验证的项目提供显式、可复核的交付就绪检查和发布候选报告，使候选版本、证据、公开产物及后续人工发布审批保持清晰边界。

## Requirements

### Requirement: DELIVERY-RELEASE-CANDIDATE-R01 显式候选请求与兼容边界

系统 SHALL 仅在用户提供有效候选请求时执行本能力，并 SHALL 拒绝与既有打包、逆向、差距报告或完成摘要动作混用。未使用本能力的初始化、开发、逆向及发布流程 MUST 保持原行为。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R01-S01 显式检查候选

- **WHEN** 用户为一个项目提交结构完整的发布候选请求
- **THEN** 系统仅执行该请求对应的检查和报告动作，不构建、测试、访问网络或执行发布

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R01-S02 未启用能力

- **WHEN** 用户执行既有初始化、开发、逆向或打包流程且未提供候选请求
- **THEN** 系统不创建候选产物且不增加授权、环境或外部平台要求

### Requirement: DELIVERY-RELEASE-CANDIDATE-R02 版本和证据来源绑定

系统 SHALL 将候选请求绑定到唯一候选 ID、公开版本和源码版本，并 SHALL 校验所引用构建与功能验证证据的结构、来源版本和哈希。证据存在 MUST NOT 被描述为证明历史上确实执行过测试。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R02-S01 有效来源

- **WHEN** 请求、构建证据、功能证据及各自公开验证附件均属于同一源码版本且哈希匹配
- **THEN** 系统接受这些输入并继续计算交付状态

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R02-S02 来源过期或篡改

- **WHEN** 任一证据或附件缺失、哈希不匹配、路径不安全或源码版本不一致
- **THEN** 系统在写入前以输入完整性错误失败并保留既有产物

### Requirement: DELIVERY-RELEASE-CANDIDATE-R03 诚实的交付状态与差距

系统 SHALL 仅从当前有效输入推导 `READY`、`GAPS_OPEN` 或 `FAILED`。`READY` SHALL 至少要求有效的构建通过记录、功能通过记录及全部声明产物可用；失败记录 SHALL 导致 `FAILED`，缺失必需证据、未运行记录、基础设施异常或交付缺项 SHALL 导致 `GAPS_OPEN`。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R03-S01 候选就绪

- **WHEN** 所有必需证据为通过、没有失败或开放交付缺口且全部公开产物可用
- **THEN** 系统输出 `READY` 且明确表示尚未执行发布

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R03-S02 验证失败

- **WHEN** 任一绑定的构建或功能记录为失败
- **THEN** 系统输出 `FAILED`，不得被其他通过记录抵消

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R03-S03 尚未验证

- **WHEN** 缺少构建或功能通过记录，或者存在未运行、基础设施异常或其他交付缺项
- **THEN** 系统输出 `GAPS_OPEN` 并列出公开差距代码，不声称环境不可用等同于业务失败

### Requirement: DELIVERY-RELEASE-CANDIDATE-R04 公开产物边界

系统 SHALL 仅接受项目内显式列出的普通文件作为候选产物，记录其相对路径、大小和哈希，并 SHALL 拒绝符号链接、路径逃逸、重复路径及私有框架状态、凭据、逆向原始证据或私有产品观察路径。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R04-S01 合法产物

- **WHEN** 请求列出项目 `dist/` 中允许公开且哈希匹配的普通文件
- **THEN** 系统将其实际元数据写入确定性候选清单而不复制或执行文件

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R04-S02 私有或不安全产物

- **WHEN** 请求包含私有目录、符号链接、项目外路径、重复路径或已变化文件
- **THEN** 系统在写入前拒绝请求且不生成部分公开报告

### Requirement: DELIVERY-RELEASE-CANDIDATE-R05 确定性候选报告与发布说明草案

系统 SHALL 为每个候选 ID 生成固定公开报告，包含版本来源、证据状态、产物清单、差距、发布说明草案和固定的 `release=NOT_RUN`；报告 SHALL 只渲染请求的公开字段，不复制验证附件正文或私有证据。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R05-S01 生成公开报告

- **WHEN** 有效请求通过完整性校验
- **THEN** 系统生成可离线复核的候选报告与发布说明草案，且即使状态为 `READY` 也保留 `release=NOT_RUN`

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R05-S02 私有内容隔离

- **WHEN** 验证附件或私有观察包含秘密、账号、URL 或原始正文
- **THEN** 系统不读取其正文进入报告，仅处理必要的哈希、状态和公开引用

### Requirement: DELIVERY-RELEASE-CANDIDATE-R06 幂等、冲突保留与恢复

系统 SHALL 支持不写文件的预检，并 SHALL 使用相同公开报告和私有回执的来源及哈希识别重复、合法更新和人工冲突。写入失败 MUST NOT 留下看似有效的新候选状态。

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R06-S01 预检和重复执行

- **WHEN** 用户执行预检或使用完全相同的有效输入重复执行
- **THEN** 预检不创建文件，重复执行返回 `UNCHANGED` 且产物保持一致

#### Scenario: DELIVERY-RELEASE-CANDIDATE-R06-S02 人工修改或部分写入失败

- **WHEN** 既有报告或回执被人工修改、来源不一致，或双产物写入中途失败
- **THEN** 系统保留冲突现状或恢复先前产物，不覆盖人工内容且不宣称更新成功
