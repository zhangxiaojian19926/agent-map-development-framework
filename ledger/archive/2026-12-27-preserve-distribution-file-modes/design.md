# 设计：分发副本保留文件权限

## 问题定位

权限退化的唯一落盘入口是 `tools/framework_core/storage.py` 的 `atomic()`：

```python
fd, tmp = tempfile.mkstemp(prefix='.framework-tmp-', dir=str(path.parent))
...
os.replace(tmp, path)
```

`mkstemp` 按 POSIX 规定创建 0600 文件；`os.replace` 是 inode 级替换，保留临时文件的模式位。因此写入结果恒为 0600，与内容类型无关。

权限信息的第二条丢失点在 `tools/framework_core/generation.py`：`generation_changes()` 逐个读取分发源文件并把解码后的文本放进 `outputs` 字典，`outputs` 的值只有文本，没有模式位。分发源中 0755 的脚本与 0644 的文档在这里变得无法区分。

第三条在 `storage.owned_changes()` / `apply_files()`：变更项结构是 `{path, before_sha256, content}` 或 `{path, before_sha256, delete}`，没有 mode 字段。即使上游算出了权限，落盘环节也接不住。

## 设计决策

### 决策一：模式随变更项传递，不新增并行通道

在变更项上增加可选的 `mode` 字段，由 `owned_changes()` 产出、`apply_files()` 消费、`atomic()` 落盘。

选择理由：`apply_files` 是所有受管写入的唯一入口，且它已经负责冲突检测与运行日志（journal）。把 mode 放进变更项，意味着权限修复与内容写入共享同一条冲突保护与审计路径。若改为在 `apply_files` 之外单独 chmod，则会出现「内容已一致但权限不对」时无变更项可挂的缺口——而这正是当前目标工程的实际状态（内容正确、权限错误），必须能被覆盖。

`owned_changes()` 的冲突语义保持不变：它比较的是内容哈希。权限不同的文件内容仍相同，因此在内容一致时也要产出变更项，只带 mode、不带内容差异。

### 决策二：`atomic()` 的 mode 参数默认 None 表示「按内容类型推导」

`atomic(root, rel, content, mode=None)`：
- `mode` 显式给出 → 按给定值落盘。
- `mode` 为 None → 若路径在 `.framework/local-state/` 下则用 0600（本机状态，不应共享），否则用 0644。

选择理由：本机状态文件（`.framework/local-state/`）当前也是 0600，且规范明确要求它们不作为共享事实。本机状态保持 0600 是正确语义，不应被「统一 0644」误伤。受管文档、模块资料、账本与分发副本则应当是 0644。

对 `atomic()` 直接落盘的调用点（reverse、product_recon、handoff 等约 48 处），这个默认规则自动给出正确结果，无需逐个改调用点。分发副本走 `apply_files` 路径，由变更项显式带 mode。

### 决策三：分发副本的可执行位由源文件读取，落盘统一为 0755/0644

`generation_changes()` 读分发源文件时同时取其 `st_mode`，判定是否含执行位；生成 `.agent-framework/` 副本时把 0755 或 0644 写入变更项的 mode。

选择理由：只保留「可执行/不可执行」这一个区分，不复制源文件完整的 rwx 位。源文件当前是 0755/0644 两种，写出 0755 会引入组可写之外的差异，且不同开发机的 umask 可能让源文件呈现更多组合，复制完整位会把环境噪声带进分发。

### 决策四：清单记录可执行位，作为可外部校验的期望

`framework-manifest.json` 的 `files` 目前是 `{rel: sha256}`。新增 `executables` 顶层键，记录分发中可执行文件的相对路径列表。

选择理由：sha256 指纹只能证明内容一致，不能表达「这个文件应该可执行」。没有这份期望，外部（包括目标工程侧）无法校验安装副本的权限是否正确，只能依赖重新安装来碰运气。清单是分发的单一事实源，把权限期望放在清单里与把内容期望放在清单里是同一层级的做法。

`tools/update-manifest` 从源仓库工作树实测可执行位并刷新该键；`tools/check-framework` 用它做门禁。

### 决策五：门禁分两层

- `tools/check-framework`（源仓库侧，只读）：清单登记可执行的文件，在源仓库工作树中必须可执行；清单未登记的文件不得带执行位。清单与实际不一致时报错并指出路径。
- `tools/check-project`（目标工程侧，只读）：安装副本 `.agent-framework/` 中对应文件必须可执行。这条由使用者项目自己跑 `check-project` 触发，因为框架无法在目标工程里自动跑只读校验。

选择理由：`check-framework` 只在源仓库跑，检查源仓库自身的一致性；安装副本的漂移只能在目标工程里被发现。两者缺一不可。

### 决策六：不用 `shutil.copy2` 复制模式

另一种做法是在 `generation.py` 里用 `shutil.copy2` 直接复制文件。但 `generation_changes()` 的设计是「产出变更项 → 统一走 `apply_files` 走冲突检测与日志」，`copy2` 会绕过这条链路，破坏归属记录与可恢复性。因此不采用。

## 影响面

- `storage.atomic()` 新增可选参数，既有调用点不破坏。
- 变更项新增可选字段 `mode`，既有构造点（analysis_batches、handoff、workflow、hosts、adapters）不破坏。
- `generation.py` 与 `owned_changes()` 需要能表达「内容一致但权限不同」，这是新增能力。
- 清单新增 `executables` 键，`update-manifest` 与 `check-framework` 需同步；`check-framework` 的 PASS 文案需更新，文档中引用该文案的安装说明也要同步。

## 验证方式

单元测试覆盖：`atomic` 的默认权限与显式 mode、`owned_changes` 在内容一致而权限不同时产出变更项、`generation_changes` 复制后副本保留执行位、`check-framework` 对权限漂移报错且保持只读。
