# reverse-toolchain-lifecycle Specification

## Purpose

为明确授权的逆向任务提供可预览、可复现、可恢复的工具链生命周期管理，使用户目标和分析意图能够确定性地转换为最小工具集合，并在安装、复用、修复和升级过程中保持安全边界与真实状态。

## Requirements

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R01 安全的版本化请求与目标画像

系统 SHALL 接受版本化逆向请求，记录目标、分析意图、允许动作、网络与证据边界，并在选择工具前生成轻量目标画像。本地画像 MUST 以内容特征为主而非只信扩展名，且在画像阶段 MUST NOT 执行目标、运行网页脚本、连接设备或访问网络。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R01-S01 本地二进制自动画像

- **WHEN** 用户提交哈希绑定的 ELF、PE、Mach-O、APK 或 WASM 文件并明确静态分析意图
- **THEN** 系统在本地识别目标类型和候选能力，不执行目标，也不要求用户填写工具列表

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R01-S02 扩展名与内容不一致

- **WHEN** 文件扩展名暗示一种类型但内容魔数不支持该判断
- **THEN** 系统以可验证内容为准并记录画像依据，无法确定时返回 `PROFILE_UNKNOWN`，不得安装整套兜底工具

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R01-S03 未授权的远程画像

- **WHEN** 请求目标为 URL 但尚未授予远程获取权限
- **THEN** 系统仅解析 URL 和范围并报告授权缺口，不发起网络请求

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R02 确定性能力解析与工具注册

系统 SHALL 先将画像和意图映射为命名能力，再依据版本化工具注册表、工具锁、主机和依赖关系确定工具集合。模型或调用方 MUST NOT 通过自然语言、未登记工具名、下载地址、安装脚本或任意 shell 扩大可安装集合。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R02-S01 能力映射到最小依赖闭包

- **WHEN** 画像需要深度本地二进制静态分析且注册表将该能力映射到 Ghidra 和 JDK
- **THEN** 计划仅包含该能力所需工具及未满足依赖，不加入浏览器、ADB 或 WABT

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R02-S02 工具未登记或完整性未固定

- **WHEN** 解析结果需要未登记工具、当前主机无对应 artifact 或缺少规定的完整性值
- **THEN** 系统返回 `INVALID_TOOLCHAIN`、`HOST_UNSUPPORTED` 或 `INTEGRITY_UNPINNED`，不得下载最新版或替换为未批准来源

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R03 可预览且授权绑定的工具链计划

系统 SHALL 为自动逆向请求生成 `toolchain-plan/v1`，包含请求与画像指纹、主机、能力、工具版本和 artifact 指纹、依赖、复用/安装/修复/跳过动作及原因、所需授权、网络来源、预期副作用和计划哈希。真实 dry-run MUST 返回该计划且不得写入工具状态、下载、安装或执行目标。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R03-S01 dry-run 零副作用

- **WHEN** 用户预览一个包含缺失工具的自动逆向请求
- **THEN** 输出完整计划和授权缺口，工具目录、安装清单、目标证据和网络调用均不发生

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R03-S02 批准后计划被扩大

- **WHEN** 已批准计划的工具、版本、artifact、网络来源或授权范围在执行前发生变化
- **THEN** 系统返回 `PLAN_CONFLICT` 并停止，不得沿用旧批准执行新计划

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R03-S03 缺失安装授权

- **WHEN** 计划含 `INSTALL` 或 `REPAIR` 但只有逆向观察授权
- **THEN** 系统返回依赖或授权缺口且不下载；已健康的必要工具仍可被报告为可复用

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R04 有界且原子化的项目内安装

系统 SHALL 仅将锁定工具安装到项目拥有的版本隔离目录，经过临时下载、完整性校验、安全解包和入口检查后原子激活。下载与解包 MUST 有大小、文件数量、路径和链接边界，同一工具并发安装 MUST 互斥，失败或中断 MUST NOT 留下可被判定为就绪的最终安装。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R04-S01 下载完整性不匹配

- **WHEN** 下载内容哈希与计划不符
- **THEN** 系统删除临时内容并返回 `INTEGRITY_MISMATCH`，最终版本目录和就绪清单不被创建

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R04-S02 解包或健康检查失败

- **WHEN** 归档包含越界路径、危险链接、超出资源限制，或入口/依赖检查失败
- **THEN** 系统清理本次临时安装并记录可区分失败，不将部分文件标记为 `READY`

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R04-S03 并发安装同一工具

- **WHEN** 两个执行同时需要安装同一版本的同一工具
- **THEN** 后到者等待或收到明确 `LOCKED`，并在继续前重新检查安装结果，不得并发覆盖最终目录

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R05 健康复用、修复与升级

系统 SHALL 以版本、平台、artifact、安装清单、可执行入口、依赖和规定的版本/最小健康探测判断复用。相同健康工具 MUST NOT 重复下载；标记存在但不可执行 MUST NOT 报告 `READY`。修复和升级 MUST 形成可审计计划，且普通只读 doctor MUST NOT 执行工具或自动修复。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R05-S01 第二次相同请求

- **WHEN** 第一次安装已完成且第二次请求的计划、主机和工具健康状态一致
- **THEN** 第二次工具动作全部为 `REUSE`，下载和安装次数为零

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R05-S02 安装清单存在但入口损坏

- **WHEN** 工具清单声称已安装但入口缺失、版本不匹配或依赖失效
- **THEN** 系统报告 `CORRUPT` 或 `UNSUPPORTED_VERSION`，仅在获批修复计划后重新安装

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R05-S03 工具锁升级

- **WHEN** 注册锁将所需工具切换到新版本或新 artifact
- **THEN** 系统生成新版本计划并隔离安装，不静默改写既有版本目录或沿用旧计划批准

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R06 生命周期状态与兼容入口

系统 SHALL 分别报告计划、安装、健康和观察状态，并保留既有 v1/v2 scope 的有效输入与拒绝语义。既有显式工具范围可继续作为兼容或覆盖入口，但 MUST NOT 绕过工具锁、主机校验和授权。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R06-S01 旧调用方继续执行

- **WHEN** 既有调用方提交合法 v1 或 v2 scope
- **THEN** 系统维持原观察与证据语义，不强制迁移为自动请求，也不额外安装自动画像推荐的工具

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R06-S02 工具就绪但观察未运行

- **WHEN** 工具链全部健康而观察未获授权、provider 缺失或未请求
- **THEN** 工具链可报告 `READY`，观察保持 `NOT_RUN`、`NOT_AUTHORIZED` 或 `PROVIDER_MISSING`，运行验证不得因此变为 `PASS`

### Requirement: REVERSE-TOOLCHAIN-LIFECYCLE-R07 默认离线验证与真实环境诚实性

系统 SHALL 使用本地 fixture、假下载、假执行器和假 provider 覆盖默认自动化验证，测试 MUST NOT 依赖公网下载、真实网站、个人登录态或真实设备。未实际执行的真实工具、网站、认证、设备和部署验证 MUST 明确保持 `NOT_RUN`。

#### Scenario: REVERSE-TOOLCHAIN-LIFECYCLE-R07-S01 默认测试无外部服务

- **WHEN** CI 在未配置真实逆向工具和外部 provider 的环境运行默认套件
- **THEN** 所有默认场景离线完成，外部集成项被单独标识而非伪造为通过
