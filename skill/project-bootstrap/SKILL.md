---
name: project-bootstrap
description: 被要求初始化项目、给出具名模块仓库地址、或在没有仓库时给出新需求时使用；也在恢复接入、刷新 Agent Map Framework 项目的模块地图时使用。
---

# 项目引导

当前编码代理是协调者。读 [BOOTSTRAP](../../BOOTSTRAP.md) 取得那一份可携带的工作流，读 [输入与结果协议](../../docs/project-intake.md) 取得确切格式。本参考不提供执行权限。项目事实属于 docs/project。

## 进入与完成

安装之前，用已知分发的 `python3 tools/framework --help`。目标的 `.agent-framework` 还不存在。安装之后用它的只读 doctor。代理跑命令并生成机器参数。用户提供启动输入和意图，不提供脚本、JSON 或哈希。当前会话的分析不要求安装 Codex。

| 情况 | 动作 |
|---|---|
| 具名模块地址 | 代理用 request、target、private 暂存跑接入预览；每个名字保留为 modules/name，然后在当前的写和克隆授权下执行 |
| 只有一条新需求 | 不建 Git、不建分支地准备；只把工程接入、资料、handoff 和 doctor 做好，不写设计草案，也不等设计批准。方案讨论在 `flow-02` 的「方案讨论」环节进行。遗留的新建保留它的三次批准检查 |
| 已有的本地工程项目 | 读已有规则，就地预览 prepare，保留人写的 AGENTS 和源码；不克隆，也不移动源码 |
| 新下载的模块 | `module add --target PATH --id ID --path REL`；确认身份，不是猜出来的角色 |
| 普通克隆或源码变了 | `module sync --target PATH --yes --allow write` 更新观察；`refresh` 是单独授权的分析或索引 |
| 任何一个当前编码代理 | 不启动 Codex 或其他代理命令行。有源码时：`refresh --index --allow write --allow index --allow index-install`，然后 `map` 直到第一张地图发布，然后 accept-docs 和 doctor。之后只在模块边界或跨模块关系改变时发布一次 `map` |
| 缺 CodeGraph | `index-install` 把锁定的命令行装到 `$TARGET/.framework/tools/codegraph`。没有全局 npm，也没有 `codegraph install`。已有的树用 `init`；之后的编辑在托管白名单更新之后用 `sync`。索引 READY 不发布关系地图 |
| 部分下载或输入变了 | 读私有启动状态，重新核对当前权限和身份，成功的模块不重新克隆就恢复；保留冲突的目录 |

`--yes` 不是权限。当前授权决定写、克隆、代理、索引、index-install 和钩子的授予。下载下来的已批准字段什么都不授予。已有授权不在每个阶段重新询问。缺少认证或工具能力要具体报告；不要全局安装，也不要执行下载的代码。纯聊天宿主报告 CAPABILITY_MISSING。私有启动快照留在项目和分发之外。

## 地图契约

实际关系包含 `id`、`from`、`to`、`kind`、`interface`、`provenance`、`runtime_validation`、`evidence`。种类：contains、build-dependency、runtime-call、data-exchange。静态分析始终用 runtime_validation=NOT_RUN。证据包含相对工作区的 `path`、确切的 `anchor`、SHA256 的 `sha256`。STATIC_SUPPORTED 要求两端都在。同名本身不建立边。记录不确定，不要编造连接。

生成器在发布观察之前核对源码、目录和框架绑定。绝不把大项目截成第一包：覆盖必须包含每一个声明的批次；范围外的文件保持为明确的限制。只对同一绑定恢复已接受的摘要，不再分析。已批准的设计保持分开。差异是 SPEC_MISMATCH，不是改写设计的许可。

## 完整文档，不是路由残桩

用链接的协议自己生成卷宗。项目文档描述目标、架构、接口所有者和集成顺序。模块文档包含全部局部角色、边界、输入输出、依赖、命令前提和证据。地图摘要不是完整的模块 AGENTS。命令保持 NOT_RUN。初始化之后，项目知识库壳是 SCAFFOLDED，摄入是 EMPTY。只有别名注册表不存在时才写 NOT_CONFIGURED。不要再次初始化 `knowledge/project/`。保留人写的文字。报告受管块的编辑和语义冲突，不要覆盖。只读模块得到完整的项目侧文档。公共技能和政策保持公共，不复制进每个模块。

## 交接

文档接受之后跑 doctor。只有 initialization=COMPLETE 时才报告完整初始化。PREPARED、一张 STATIC_SUPPORTED 地图或退出码 0 都不够。不要为了截止日期拿覆盖或文档去做交易。讨论结论未经批准时交接是 NEEDS_DESIGN_APPROVAL，但初始化仍可 COMPLETE；设计批准是进入开发的前置。代理只为真正批准的内容计算设计哈希，绝不把文件存在当成批准。

「继续」时，读已保存的交接，以及活动 change 的 proposal.md、delta spec、design.md 和 tasks.md，加上已批准的计划。只问缺少的决定。新增、缺失、移动的模块，或源码、文档变了，都会使先前的完成失效：更新观察和卷宗，不删除历史或人写的文件。这次任务改变模块边界或跨模块关系时，在把地图当成当前之前跑一次 `map`。内部编辑让地图留在原地。功能工作的下一项由活动 flow 宣布。实现用 tdd。需求页和已验证问题页写入初始化知识库，不再逐次询问。其他知识写入、新建库和推送仍要单独授权。没有注册表时记 NOT_CONFIGURED，不新建库。
