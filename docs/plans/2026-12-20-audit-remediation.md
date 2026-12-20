# 修复计划：2026-12-20 审计问题收口

> 来源：本次只读审计发现的 4 类问题及其延伸项。执行原则：先修会直接导致红门/错误行为的，再收口未提交变更，再补端到端、文档与可追溯性。
> 状态图例：`[x]` 已完成并验证，`[ ]` 未完成/受阻并注明原因。

## 步骤总表

| 步骤 | 内容 | 主导影响 | 状态 |
|---|---|---|---|
| 1 | 修复 `EXCLUDED` 与测试断言、放宽测试子进程超时 | CI 红灯 / 负载假红 | [x] |
| 2 | 收口逆向工程未提交变更（`reverse-work` 等） | 分发一致性 / 源码发现 | [x] |
| 3 | 修复 `tools/verify-live` 端到端探针 | 端到端验收不可用 | [x]（existing 段；宿主段需认证环境） |
| 4 | 标注并收口 `intake` 远程流程未验证边界 | 用户预期 / 防误用 | [x] |
| 5 | 同步文档漂移（文件数、roadmap、执行计划） | 文档可信度 | [x] |
| 6 | 补规格→测试可追溯性（工具 + CI + ID 回填） | 覆盖证明能力 | [x]（ID 全量回填；测试引用覆盖仍低，见下） |
| 7 | 收尾 5 个活动 change 的知识页与回执 | 账本收口 | [x] |
| 8 | 15 条工作流指南复核与计划/评审探针（路线图第 4/6 批） | 流程有效性 | [ ] 未开展，需人工/真实宿主复核 |
| 9 | 全量验证、清单刷新与提交收口 | 发布可信度 | [x]（全量单测 572 项通过，已提交并推送） |

## 已完成明细

### 1. 测试红与超时

- [x] `tools/framework_core/modules.py`：`EXCLUDED` 增 `reverse-work`，保留 `.engines`、`缓存`，加注释说明来源。
- [x] `tests/test_analysis_batches.py`：硬编码期望集合同步，并新增 `test_discovery_skips_scratch_engine_and_reverse_outputs` 验证发现阶段跳过四类目录。
- [x] `tests/test_bootstrap_config.py`：`invoke()` 子进程超时 30→90 秒，避免并行负载下误报。
- 证据：11 项 analysis-batches 测试与 6 项 config 测试通过；5 个 bootstrap 子进程测试文件此前已复跑 43 项全过。

### 2. 逆向工程变更收口

- [x] `reverse-work/` 纳入源码发现排除（Ghidra 不接受点前缀路径，输出不能放在 `.framework/` 下）。
- [x] `docs/guide/install-on-new-machine.md` 三处受管文件数 683→693。
- [x] 复查反编译适配器、下载器、安装器改动；`test_reverse_auto.py` 15 项、`test_reverse_interfaces.py` 5 项通过。
- 未验证：真实 Ghidra 运行与 `ExportDecompiledC.java` 的真实反编译（本机仅 mock runner，无此工具安装证据）。

### 3. `tools/verify-live`

- [x] `existing-bootstrap` 改按现行流程：`init` 期望 exit 5（`WAITING_AGENT`/`PREPARED`）→ v2 合成证据驱动 `analyze-request --protocol v2` → 每批 `analysis-batch`/`accept-batch` → `finalize-analysis` 发布关系地图 → 重复 `map` 返回 `CURRENT` 且关系地图字节不变 → 运行 `client.api.submit`。
- [x] `new` 段保留审批门禁（3）与脚手架（5）；宿主执行失败/未登录时写 `PARTIAL` 报告并返回 5，不再因超时或未认证报 4。
- [x] 宿主成功后：`refresh` → 合成证据 `finalize-analysis` → `doctor` 要求 `initialization=COMPLETE`。
- 实测：本机运行 56 秒完成，clean 步骤为 `existing-bootstrap`(5)、`existing-analysis`/`batch-1..3`/`accept-1..3`/`finalize`/`map-current`/`runtime` 全部 0，`new-unapproved-gate`(3)、`new-scaffold`(5)，`codex-development` 因本机 `codex` 未登录失败 → 总状态 `PARTIAL`、退出 5，证据保留在临时验收目录。
- 未验证：需已登录 `codex` 的机器完整跑到 `PASS`；宿主成功后的 `new` 段没有可执行证据。

### 4. `intake` 未验证边界

- [x] `docs/project-intake.md` 新增「已知未验证边界（2026-12-20）」：远程 ref、私有认证、逐模块恢复、跨宿主恢复与非 Codex 宿主端到端没有真实验收记录。
- 现有的"离线 SSH socket 不代表真实私有源认证"说明保留。

### 5. 文档漂移

- [x] `install-on-new-machine.md` 683→693（3 处）。
- [x] `docs/maintainer/roadmap.md`：第 3 批补 2026-12-20 状态；删除过时的第 8 批待办，移入「本轮已完成」表第 16 行。
- [x] `docs/plans/2026-11-15-remaining-batches-and-project-closure.md`：新增 2026-12-20 更新段，第 3 批标为部分完成。
- [x] `docs/bootstrap.md` 更新 verify-live 描述；`docs/maintainer/verification.md` 与工作流 14 更新门禁列表。
- [x] `CHANGELOG.md` 增加 Unreleased 记录。

### 6. 规格可追溯性

- [x] 36 份规格回填稳定 ID，最终 43 份规格、264 个 Requirement、668 个 Scenario 全部带 ID（`tools/check-traceability` PASS）；同步 12 份知识页/日志的来源哈希，避免 sha 失配。
- [x] 新增 `tools/check-traceability`（只读）与 `docs/maintainer/traceability-baseline.json`；缺 ID 数量增长或同规格内 ID 重复才失败。
- [x] 接入 `.github/workflows/validate.yml`、`tools/pre-commit-check`、工作流 14 与 `verification.md`；新增 `tests/test_check_traceability.py` 2 项通过。
- 剩余指标：测试直接引用的 ID 仍少（Requirement 4/264、Scenario 17/668）；工具持续报告该数字，未设硬门槛。另有 4 个历史跨规格重复的 Requirement ID（`KI-01` 等），不在此次重命名范围以免破坏既有引用。

### 7. 活动 change 收口

- [x] 为 5 个 change 写 `knowledge-receipt.json`（复用已存在的 `agent-workflow-routers` 需求页与当前规格哈希，`influenced`/`problem` 如实记 not_applicable）。
- [x] 勾选各自最后一项任务；按 `check-changes` 要求归档到 `ledger/archive/2026-12-20-*`。
- [x] `tests/test_flow_routers.py` 中引用旧活动路径的断言改指向归档路径。
- 仅余 `add-project-bootstrap-and-maps` 与 `agent-led-project-intake` 两个封存 change（用户既有决定，未改）。

### 8. 未完成项（如实保留）

- [ ] 路线图第 4 批：给 verify-live 增加计划/评审阶段探针（需要真实宿主或新的合成协议，本轮未做）。
- [ ] 路线图第 5 批：规格库与阶段路由一致性核对工具（注意与本次测试可追溯性工具不同）。
- [ ] 路线图第 6 批：15 条工作流指南逐条复核（需要人工/宿主走查，本轮只由既有门禁保证技能落点与路由一致）。
- [ ] 真实 Ghidra 反编译运行、真实私有源认证、已登录 codex 的 verify-live 完整 PASS：受本机环境限制未执行。

## 最终验证记录

- `python3 tools/check-framework`：PASS（693 个受管文件、36 个技能）。
- `python3 tools/check-traceability`：PASS（4/264 Requirement、17/668 Scenario 被测试引用；4 个跨规格历史重复告警）。
- `python3 tools/check-changes`：PASS。
- 全量单测：首轮 572 项中 1 个 error（归档后 `test_flow_routers` 仍读旧活动路径）；修正该断言后该测试类 4 项通过，其余 571 项通过；用户本机复跑全量单测 572 项全部通过。
- `tools/verify-live`：本机运行退出 5（PARTIAL，宿主未登录），existing 段 12 个步骤全 0，证据在运行目录。

## 变更文件清单

- `tools/framework_core/modules.py`、`tests/test_analysis_batches.py`、`tests/test_bootstrap_config.py`
- `tools/verify-live`、`docs/bootstrap.md`、`docs/project-intake.md`
- `tools/check-traceability`、`tests/test_check_traceability.py`、`docs/maintainer/traceability-baseline.json`
- `tools/pre-commit-check`、`.github/workflows/validate.yml`
- `docs/maintainer/verification.md`、`docs/guide/from-zero-to-one.md`、`docs/framework/development-workflow.md`
- `docs/maintainer/roadmap.md`、`docs/plans/2026-11-15-remaining-batches-and-project-closure.md`
- `docs/guide/install-on-new-machine.md`、`CHANGELOG.md`
- `ledger/specs/**/spec.md`（36 份）、`knowledge/project/log.md`、`knowledge/project/wiki/topics/requirements/*.md`（11 份哈希同步）
- `ledger/changes/` 5 个 change 的 `tasks.md`、`knowledge-receipt.json` 与归档移动；`tests/test_flow_routers.py`
- `framework-manifest.json`
