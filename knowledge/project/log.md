# agent-map-framework — log

Created: 2026-11-08
Language: zh

## 2026-11-08 摄入 add-completion-knowledge-ingest

授权范围：初始化项目知识库 alias `project`，并写入该 change 的需求页与知识回执。未结晶、未删除、未建模块库、未推送、未归档。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

- requirement `agent-persona`，来源 `openspec/specs/agent-persona/spec.md`，source_sha256 `d22bf4518aa7cc1b0a02444ce5f7cf38d5235b073bfac7afb2a3199d46adbea3`
- requirement `agent-workflow-routers`，来源 `openspec/specs/agent-workflow-routers/spec.md`，source_sha256 `3df767eb824c31b3a4e2efcdf62d825cbd3e896197ac82d891384a0bd2b4b461`
- requirement `change-lifecycle`，来源 `openspec/specs/change-lifecycle/spec.md`，source_sha256 `eb5bb15e4df40c875de0108bec97e8a80dbba8c7c4bc1972928e757424635a60`
- requirement `completion-knowledge-ingest`，来源 `openspec/specs/completion-knowledge-ingest/spec.md`，source_sha256 `7b0e91a2e8de63ffebd75ccbf8fda8e4588f767f414c3672f5f8896946d1be87`
- requirement `project-closure-check`，来源 `openspec/specs/project-closure-check/spec.md`，source_sha256 `55b254017dcd0bd07072fb41d8dec3f07f57e56f947c27d432d332fc2181cb29`

## 2026-11-14 摄入 add-concept-pages-and-applicability 与 add-knowledge-correction-and-influence

授权范围：初始化项目知识库 alias `project`，写入两个 change 的需求页与知识回执。未结晶、未删除、未建模块库、未推送。

两个 change 都没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。
回执使用第二版结构 `knowledge-receipt/v2`，并记录 `influenced`——这页知识改变了哪个 task 的哪条断言。

- requirement `concept-pages`，来源 `openspec/specs/concept-pages/spec.md`，source_sha256 `ddc5184b463a95a82c560441357d2cd77af3eb4ec6eedc13ef9d76a0ccd39a1d`
- requirement `knowledge-applicability`，来源 `openspec/specs/knowledge-applicability/spec.md`，source_sha256 `0e5d6bc51a97a3d299ab35ed85013ced46c1ce9411fd87959491cec0ebf059d0`
- requirement `knowledge-correction`，来源 `openspec/specs/knowledge-correction/spec.md`，source_sha256 `457541c9992091e31ade0635185583792e5e22a174a00ef024e01d08764ba0c2`
- requirement `knowledge-influence-tracking`，来源 `openspec/specs/knowledge-influence-tracking/spec.md`，source_sha256 `10046fafde6acb0919ec308eb540e2772131266cb08d8634a90660e3513ac6e3`
- requirement `completion-knowledge-ingest`，来源 `openspec/specs/completion-knowledge-ingest/spec.md`，source_sha256 `3a137926b7f80d2ec98dc60e62a025506c00b7a99791107bda2bc9a8defde60b`

## 2026-11-15 摄入 exclude-worktrees-from-module-discovery

授权范围：规格同步之后、归档之前，把该 change 的需求页写入 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库、未推送。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

- requirement `module-lifecycle`，来源 `openspec/specs/module-lifecycle/spec.md`，source_sha256 `b7bce4fd51e810d454c1e64d2c05861a59a0a79bf1fcf340b937cb00567b0b73`

## 2026-11-15 摄入 bind-influence-to-worktree-assertions

授权范围：任务已全部勾完，把该 change 的知识回执留在 change 目录。未结晶、未删除、未建模块库。不写概念页。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

两条需求页的来源哈希与已同步主规格一致，相同 sha256 不重复写。回执引用既有页 `knowledge-influence-tracking` 与 `completion-knowledge-ingest`。`influenced` 为带理由的 `not_applicable`：工作树文件没有写出知识页路径，不虚构断言路径。

- requirement `knowledge-influence-tracking`，来源 `openspec/specs/knowledge-influence-tracking/spec.md`，source_sha256 `10046fafde6acb0919ec308eb540e2772131266cb08d8634a90660e3513ac6e3`
- requirement `completion-knowledge-ingest`，来源 `openspec/specs/completion-knowledge-ingest/spec.md`，source_sha256 `3a137926b7f80d2ec98dc60e62a025506c00b7a99791107bda2bc9a8defde60b`

## 2026-11-16 更新 complement-openspec-and-superpowers

授权范围：规格同步之后、归档之前，把该 change 的需求页更新进 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库、未推送。不写概念页。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

来源哈希已变，更新既有需求页 `agent-workflow-routers`。`influenced` 为带理由的 `not_applicable`：工作树里的路由、阶段表和测试没有写出知识页路径，不虚构生效记录。需求页只是按新的规格哈希存下来。

- requirement `agent-workflow-routers`，来源 `openspec/specs/agent-workflow-routers/spec.md`，source_sha256 `f8308e3f9003d8ffa9dc764d40aa6a736820aef63b66bfc63dfb27278547ffce`

## 2026-11-17 更新 align-remaining-flow-stops

授权范围：规格同步之后、归档之前，把该 change 的需求页更新进 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库。不写概念页。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

来源哈希已变，更新既有需求页 `agent-workflow-routers`。`influenced` 为带理由的 `not_applicable`：工作树里的路由正文、改编层和测试没有写出知识页路径，不虚构生效记录。需求页只是按新的规格哈希存下来。

- requirement `agent-workflow-routers`，来源 `openspec/specs/agent-workflow-routers/spec.md`，source_sha256 `82e68c829313c75397b26a91ec24fee51aa172332a9d657ce027e0bdf22a5fa0`

## 2026-12-06 摄入 move-design-discussion-out-of-bootstrap

授权范围：规格同步之后、归档之前，把该 change 的需求页写入 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库、未推送。不写概念页。

没有 `verified-problem.json`。问题页不适用，回执中的 problem 状态为 `not_applicable`。

来源哈希已变，新增 `project-bootstrap` 与 `host-neutral-onboarding` 两张需求页，并更新 `agent-workflow-routers`。`influenced` 为带理由的 `not_applicable`：工作树里的路由正文、初始化代码和测试没有写出知识页路径，不虚构生效记录。需求页只是按新的规格哈希存下来。

- requirement `project-bootstrap`，来源 `ledger/specs/project-bootstrap/spec.md`，source_sha256 `d960d76f2a395fe9fe76abe5d13556cf9bc764c2400f94c5e77bf3c20fd799a0`
- requirement `host-neutral-onboarding`，来源 `ledger/specs/host-neutral-onboarding/spec.md`，source_sha256 `2c7a9e63a8977b8a8c8fcf2ec815feaf6d2834e142254340c309ba2a8d865c10`
- requirement `agent-workflow-routers`，来源 `ledger/specs/agent-workflow-routers/spec.md`，source_sha256 `ffcfbbbaa70a9074af3de83460d0c0a4634ef764bdd2ebbf4b2d77f2f064e912`

## 2026-12-06 摄入 align-fifteen-workflows-with-reality

授权范围：规格同步之后、归档之前，把该 change 的需求页与已验证问题页写入 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库、未推送。

该 change 的 `verified-problem.json` 结论为 `pass`，所以问题页适用，回执中的 problem 状态是 `verified`，不是 `not_applicable`。来源哈希已变，新增 `skill-routing` 与 `guide-learning-path` 两张需求页，更新 `agent-workflow-routers` 需求页，并新增问题页 `p-routing-entry-conditions`（来源是该 change 的 `verified-problem.json`）。`influenced` 为带理由的 `not_applicable`：工作树里的路由判定、教程与测试没有写出知识页路径，不虚构生效记录。这些页只是按同步后的规格哈希和验证记录存下来。

- requirement `agent-workflow-routers`，来源 `ledger/specs/agent-workflow-routers/spec.md`，source_sha256 `643ff9e8e207693301ea24ccd3eea3e4fb7519371d62a79072c749a538f81247`
- requirement `skill-routing`，来源 `ledger/specs/skill-routing/spec.md`，source_sha256 `2b94362eda502d9bef2a31b030b8a63fbd3a74f956379e4d2cb64eecb027bde7`
- requirement `guide-learning-path`，来源 `ledger/specs/guide-learning-path/spec.md`，source_sha256 `f75c1d1c11abbc891272c0aace235110f80c799d38a4a255e5c3d29033184b10`
- problem `p-routing-entry-conditions`，来源 `ledger/archive/2026-12-06-align-fifteen-workflows-with-reality/verified-problem.json`，source_sha256 `5fba4296b14cda131fb6ba51b3991529b4af435744635899890062629d4a2494`

## 2026-12-27 摄入 2026-12-27-preserve-distribution-file-modes

授权范围：规格同步之后、归档之前，把该 change 的需求页与已验证问题页写入 alias `project`，并留下 `knowledge-receipt/v2`。未结晶、未删除、未建模块库、未推送。

该 change 的 `verified-problem.json` 结论为 `pass`，所以问题页适用，回执中的 problem 状态是 `verified`，不是 `not_applicable`。新增 `project-layout-governance` 需求页，更新 `project-closure-check` 需求页（来源哈希已变），并新增问题页 `p-distribution-loses-file-modes`（来源是该 change 的 `verified-problem.json`）。`influenced` 为带理由的 `not_applicable`：工作树里的落盘实现、门禁与测试没有写出知识页路径，不虚构生效记录。这些页只是按同步后的规格哈希和验证记录存下来。

- requirement `project-layout-governance`，来源 `ledger/specs/project-layout-governance/spec.md`，source_sha256 `600c05d2944973a6618ceebc03b217617390145216af8a73c6bb54273e51adca`
- requirement `project-closure-check`，来源 `ledger/specs/project-closure-check/spec.md`，source_sha256 `0a66569e4b980d38527b97dae84876f36ba0bd9fda4ae389ba4d27ed5ab48dbe`
- problem `p-distribution-loses-file-modes`，来源 `ledger/archive/2026-12-27-preserve-distribution-file-modes/verified-problem.json`，source_sha256 `46a2e53009511d1405d7bd052e6fb4fc59cac6373eeb03e88e09f03501bddc90`
