# reverse-engineering-governance Specification

## Purpose

为明确授权的逆向与设备改造任务提供可复核、可恢复、按权限分层的观察和交接能力，并保证这些能力不进入默认初始化及普通开发路径。

## Requirements

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R01 目标驱动且兼容的范围输入

系统 SHALL 支持版本化逆向范围和自动逆向请求，记录目标、问题或意图、验收条件、目标类型、允许动作、网络边界和证据策略；自动请求所需工具由受控计划生成，显式范围仍可记录所需工具。系统 MUST 保留旧版五字段 scope 和 `reverse-scope/v2` 的有效输入与拒绝语义。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R01-S01 有效 v2 静态范围

- **WHEN** 用户提供字段完整的 `reverse-scope/v2`，目标为本地普通文件且 SHA-256 与当前内容一致
- **THEN** 系统接受该范围并只选择该目标所需能力，不连接设备或网络目标

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R01-S02 自动请求生成执行范围

- **WHEN** 用户提交本地文件、网页快照或 URL 及明确静态/动态意图
- **THEN** 系统经画像和获批计划生成绑定目标与工具版本的执行范围，用户无需手工计算哈希或填写工具列表

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R01-S03 旧版范围继续可用

- **WHEN** 既有调用方提交符合旧契约的五字段 scope
- **THEN** 系统按旧语义处理，不因新增自动请求或网页字段而要求调用方迁移

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R01-S04 非法或过期范围

- **WHEN** 范围包含未知字段、非法标识、符号链接目标、不支持动作、不匹配的内容指纹或未经批准的计划变更
- **THEN** 系统在工具执行前拒绝并返回明确错误，不覆盖已有证据

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R02 多轮观察与可复核证据

系统 SHALL 支持同一目标的多轮假设和观察记录，并将每条记录绑定目标指纹、工具版本、动作、输出指纹和观察状态；推断 MUST 与已观察事实分离。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R02-S01 追加独立观察

- **WHEN** 用户对同一目标执行新的观察问题
- **THEN** 系统保留已有记录并追加新观察，不用新结果静默覆盖历史

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R02-S02 目标发生变化

- **WHEN** 目标文件或设备基线指纹与观察记录不一致
- **THEN** 系统将受影响记录标为 `STALE`，禁止把旧证据用于新的完成结论

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R03 原始证据和公开摘要的隐私边界

系统 SHALL 将原始分析输出写入本机私有状态目录并记录其 SHA-256，公开摘要 MUST 仅包含脱敏后的必要结论；若配置为不留存原文，系统 MUST 明确记录 `RAW_DISCARDED`，不得声称原文仍可复核。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R03-S01 默认原文留存

- **WHEN** 静态分析产生包含反编译文本或敏感内容的原始输出
- **THEN** 私有原文与公开摘要分别保存，原文哈希与记录一致，公开摘要不包含原始输出正文

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R03-S02 禁止原文留存

- **WHEN** 证据策略要求不留存原始输出
- **THEN** 系统仅保存输出哈希和 `RAW_DISCARDED` 状态，且不生成“原文已保留”的声明

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R04 状态与完成语义分离

系统 SHALL 分别报告工具链、观察、运行验证和设备变更状态；工具就绪 MUST NOT 表示动态动作或设备修改已经执行。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R04-S01 动态动作未获执行

- **WHEN** 工具链已就绪但 `run`、`network` 或设备变更未执行
- **THEN** 工具链可报告 `READY`，对应动作报告 `NOT_RUN` 或 `NOT_AUTHORIZED`，运行验证不得写成 `PASS`

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R04-S02 部分观察失败

- **WHEN** 多轮观察中只有部分动作成功
- **THEN** 系统逐项报告结果并保留失败项，不把整体标为完全验证

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R05 按目标选择最小工具链

系统 SHALL 根据目标画像、用户意图和允许动作自动选择最小必要工具及依赖，并继续执行版本、完整性、主机和安装授权校验；非必需工具缺失 MUST NOT 阻塞已可完成的观察。显式工具覆盖 MUST 仍受注册表、锁和计划授权约束。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R05-S01 仅需 REA 的静态任务

- **WHEN** v2 范围只需 REA 静态能力且 REA 已可用
- **THEN** 系统不安装或要求 Ghidra、JADX、WABT 等无关工具

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R05-S02 自动 WASM 静态任务

- **WHEN** 自动画像确认目标为 WASM 且用户仅请求静态分析
- **THEN** 系统选择能提供 WASM 静态能力的最小工具链，不要求浏览器、Ghidra、JDK 或 ADB

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R05-S03 缺少已锁定的必要工具

- **WHEN** 必要工具缺失且没有安装授权
- **THEN** 系统返回依赖缺失且不下载、不执行目标；具备安装授权时仍只允许已锁定工具

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R06 行为契约交接

系统 SHALL 能从有效观察生成版本化行为契约，包含目标基线、能力、约束、观察、推断、验收条件和 `runtime_validation`；逆向证据 MUST NOT 成为源码关系地图证据或自动批准业务实现。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R06-S01 契约包含未确认项

- **WHEN** 观察同时包含事实和模型推断
- **THEN** 契约分别标记 `STATIC_SUPPORTED`、`DYNAMIC_OBSERVED` 或 `INFERRED`，未实际运行的验收保持 `NOT_RUN`

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R06-S02 尝试作为源码证据

- **WHEN** 调用方将逆向摘要、行为契约或本地原始记录作为源码关系证据
- **THEN** 系统拒绝该关系并保持既有地图不变

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R07 动态观察独立授权和受控执行

系统 SHALL 将设备连接、只读设备观察和网络捕获分别置于 `device-connect`、`device-observe`、`network-capture` 授权下，并且只允许范围声明的命名目标和只读动作配置。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R07-S01 没有设备授权

- **WHEN** 范围请求设备或网络观察但只有 `reverse` 授权
- **THEN** 系统不连接、不抓包并返回 `NOT_AUTHORIZED`

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R07-S02 动作超出允许配置

- **WHEN** 动态动作未登记为只读操作、目标不匹配、包含任意 shell 或重定向
- **THEN** 系统在执行前拒绝，不运行该动作

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R07-S03 动态观察成功

- **WHEN** 指定设备的只读动作经授权并由执行器成功返回
- **THEN** 系统保存绑定设备基线的脱敏证据并标记 `DYNAMIC_OBSERVED`，不据此隐式获得修改权限

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R08 单设备试点、备份与恢复门禁

系统 SHALL 将设备修改置于独立 `device-change` 授权下，并在执行前要求命名单台设备、兼容基线、备份证据、明确操作清单、验收条件和可用恢复方案；系统 MUST NOT 自动执行危险或计划外操作。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R08-S01 缺少恢复准备

- **WHEN** 设备修改缺少备份、恢复方案、设备匹配或操作清单中的任一项
- **THEN** 系统在修改前拒绝并保持设备状态未变

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R08-S02 试点执行或恢复失败

- **WHEN** 任一试点操作、验收或恢复动作失败
- **THEN** 系统停止后续动作并记录逐项状态，不自动重试危险操作或进入批量复制

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R09 受控逐台复制

系统 SHALL 将后续设备复制置于独立 `device-rollout` 授权下，并只允许与已验证试点基线兼容的命名设备逐台执行；一台失败 MUST NOT 被汇总为全部成功。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R09-S01 型号或系统基线不同

- **WHEN** 后续设备的型号、系统版本或兼容指纹不满足试点结论
- **THEN** 系统拒绝复制并要求新的观察与试点

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R09-S02 一台复制失败

- **WHEN** 多台已授权设备中的一台执行失败
- **THEN** 系统停止该设备后续动作、保留其他设备的独立结果并报告部分完成

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R10 设备能力与适配器契约

系统 SHALL 提供与具体界面无关的设备能力和适配器契约，支持能力查询、命令超时、重复命令、离线及错误结果的统一表达；公共框架 MUST NOT 因该契约自动创建业务模块或控制台。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R10-S01 不同设备实现同一能力

- **WHEN** 两个测试适配器提供同一能力但使用不同底层协议
- **THEN** 调用方获得一致的契约结果，底层设备标识和协议细节不泄漏到公开摘要

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R10-S02 设备离线或超时

- **WHEN** 适配器返回离线、超时或不确定结果
- **THEN** 契约保留可区分错误状态，不把未确认结果当成执行成功

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R11 非逆向工作流隔离

系统 MUST 保持普通初始化、地图、资料、索引、知识库、打包和开发交付流程在无逆向请求时不调用新增画像、工具链、网页、设备或网络能力，也不因这些能力改变既有完成状态。新增逆向运行时代码 MUST NOT 给普通流程增加第三方依赖、网络访问或自动健康执行。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R11-S01 普通项目无逆向授权

- **WHEN** 用户执行既有非逆向命令且没有逆向相关授权
- **THEN** 系统不安装逆向工具、不生成逆向计划、不读取设备配置、不连接设备或网络目标，既有输出与完成语义保持不变

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R11-S02 只读 doctor 检查逆向状态

- **WHEN** doctor 检查工具清单、目标或证据指纹
- **THEN** 它仅执行只读检查，不运行被检工具、不访问网络、不修复安装，也不改变 `initialization=COMPLETE`

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R11-S03 默认验证环境

- **WHEN** 在CI或开发机运行默认测试套件且未配置真实设备或网页 provider
- **THEN** 全部自动化验证离线完成，真实设备、真实网站、私有认证和部署项目明确保留为 `NOT_RUN`

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R12 命名适配器与类型化执行

系统 SHALL 将工具安装与观察执行解耦，通过版本化命名适配器把静态或动态观察映射到已就绪工具。适配器 MUST 声明所需能力、工具版本、目标类型、参数 schema、授权、超时和证据格式，调用方 MUST NOT 注入任意 argv、shell、重定向、输出路径或替代目标。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R12-S01 按画像选择静态适配器

- **WHEN** 工具链已就绪且观察分别为通用二进制、深度本地二进制或 WASM 静态分析
- **THEN** 系统仅调用与能力和目标匹配的命名适配器，并记录实际工具版本和命令标识

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R12-S02 未登记或不匹配的操作

- **WHEN** 观察引用未登记适配器、目标类型不匹配或参数超出类型化 schema
- **THEN** 系统在目标执行前拒绝，不调用工具且不覆盖同 ID 的既有观察

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R12-S03 安装完成不等于观察完成

- **WHEN** 工具安装和健康检查成功但适配器未执行、失败、超时或输出超限
- **THEN** 系统分别保留工具链 `READY` 与对应观察状态，不将部分结果汇总为完整验证

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R13 网页两阶段快照与增量计划

系统 SHALL 将远程网页逆向分为受控获取/快照与后续能力解析/观察。远程获取 MUST 绑定协议、域名、端口、重定向、资源数量、字节数、超时和允许方法；快照 MUST 记录原始及最终 URL、获取时间、响应元数据、逐资源 SHA-256 和清单根指纹。快照发现新能力时 SHALL 生成增量计划，不得沿用不包含新增工具或网络范围的旧批准。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R13-S01 静态网页不安装浏览器

- **WHEN** 用户仅请求静态网页资源分析且快照未需要动态观察
- **THEN** 系统只选择静态资源能力，不安装或启动浏览器

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R13-S02 快照发现 WASM

- **WHEN** 已批准网页快照中发现需要分析的 WASM 资源而原计划没有 WASM 能力
- **THEN** 系统生成仅含新增依赖的增量计划，获批后复用既有健康网页工具

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R13-S03 URL 内容变化

- **WHEN** 同一 URL 的新获取内容与既有快照资源或清单根指纹不同
- **THEN** 新观察绑定新快照，旧观察保持历史身份；受影响新鲜度按契约报告，不改写旧证据

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R13-S04 重定向或资源超出范围

- **WHEN** 远程获取遇到未批准协议、主机、端口、内网目标、方法或超出资源限制
- **THEN** 系统在相应请求或保存前停止并报告范围错误，不自动扩大允许范围

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R14 网页动态观察隔离授权

系统 SHALL 将远程获取、浏览器执行/JavaScript 观察、网络记录和登录态使用分别置于明确授权下。浏览器观察 MUST 使用隔离会话和命名动作，默认 MUST NOT 使用个人浏览器资料、Cookie、Authorization、表单提交、状态修改方法、下载执行或任意浏览器操作。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R14-S01 静态授权不包含浏览器执行

- **WHEN** 用户具有逆向和远程获取授权但没有浏览器观察授权
- **THEN** 系统可完成获批静态快照，动态 DOM 观察为 `NOT_AUTHORIZED` 且不启动浏览器

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R14-S02 隔离动态观察成功

- **WHEN** 用户在获批域名和命名动作范围内执行浏览器观察且 provider 成功返回
- **THEN** 系统保存绑定快照、浏览器版本和动作的私有证据并标记 `DYNAMIC_OBSERVED`，不据此声称业务运行验证为 `PASS`

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R14-S03 登录态未获独立授权

- **WHEN** 请求需要既有登录会话但未明确授予登录态使用
- **THEN** 系统不读取个人会话或凭据并报告授权缺口，公开摘要不得包含会话秘密

### Requirement: REVERSE-ENGINEERING-GOVERNANCE-R15 网页证据隐私与行为交接

系统 SHALL 将 HTML、JavaScript、DOM、console、截图、HAR、Cookie、Authorization 和其他网页原始产物按私有证据治理，公开摘要 MUST 仅含脱敏结论及证据状态。有效网页观察 SHALL 能进入版本化行为契约，事实、动态观察和推断 MUST 分离，且不得成为源码地图证据或自动批准实现。

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R15-S01 网络记录包含秘密

- **WHEN** 私有网络记录包含 Cookie、令牌或个人信息
- **THEN** 原文只按证据策略保存在私有状态或标记 `RAW_DISCARDED`，公开摘要不复制秘密正文

#### Scenario: REVERSE-ENGINEERING-GOVERNANCE-R15-S02 部分网页观察未完成

- **WHEN** 静态资源观察成功但浏览器或网络观察未授权、缺 provider 或失败
- **THEN** 系统逐项报告 `RECORDED`、`NOT_AUTHORIZED`、`PROVIDER_MISSING` 或失败状态，整体不得伪装为完全验证
