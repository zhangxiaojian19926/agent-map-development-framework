# 在公司电脑上使用这套框架

版本 0.2.4 · MIT License · 37 个技能 · 697 个受管文件

本包是「Agent Map Development Framework」公共工程壳的完整快照：在公司电脑上解压后，直接可用。

---

## 一、先看这三件事

**1. 这不是插件包，别去找安装器。**
它是一套「规则 + 技能 + 工具 + 模板」的工程壳，由 Coding Agent 读取执行。你不需要装任何插件。

**2. 必须整体解压，不要拆散挑文件。**
技能之间用相对路径互相引用，也引用根目录的 `BOOTSTRAP.md` 和 `docs/`。拆散会导致链接断裂、技能读不到。

**3. 不含你的任何东西。**
包里没有业务代码、个人知识库、设备配置、凭据、历史会话，也没有 Git 提交历史。

---

## 二、解压

包里有两个压缩格式，**按你的系统选**：

| 文件 | 用在哪 |
|---|---|
| `agent-map-framework-0.2.4-portable.tar.gz` | **macOS / Linux 首选**，保留文件权限 |
| `agent-map-framework-0.2.4-windows.zip` | Windows 用 |

解压到公司电脑上的一个固定目录，例如：

```
~/agent-map-framework/          # macOS / Linux
D:\agent-map-framework\         # Windows
```

macOS / Linux：

```bash
tar -xzf agent-map-framework-0.2.4-portable.tar.gz
```

Windows（PowerShell）：

```powershell
Expand-Archive -Path agent-map-framework-0.2.4-windows.zip -DestinationPath D:\agent-map-framework
```

解压后目录里应该有 `AGENTS.md`、`BOOTSTRAP.md`、`skill/`、`docs/`、`tools/`、`templates/`、`framework-manifest.json`。

> **用 zip 解压后要补一次权限**（Windows 资源管理器会丢掉可执行位）：
>
> ```bash
> chmod +x tools/check-framework tools/check-changes tools/check-project tools/pre-commit-check tools/prepare-release
> chmod +x skill/llm-wiki/scripts/*.sh skill/llm-wiki/scripts/wiki.py \
>   skill/matt-pocock/diagnosing-bugs/find-polluter.sh \
>   skill/project-shell-bootstrap/scripts/*.py \
>   skill/superpowers/brainstorming/scripts/*.sh \
>   skill/superpowers/subagent-driven-development/scripts/review-package \
>   skill/superpowers/subagent-driven-development/scripts/sdd-workspace \
>   skill/superpowers/subagent-driven-development/scripts/task-brief \
>   skill/superpowers/writing-skills/render-graphs.js
> ```
>
> macOS / Linux 用 tar.gz 就不用这一步。权限缺失时 `tools/check-framework` 会逐个指出丢了执行位的文件。

---

## 三、验证包是好的

打开终端，进到解压目录：

```bash
cd ~/agent-map-framework
python3 tools/check-framework
```

正常输出：

```
PASS: 703 inventoried files, 37 skills, 26 executables; hashes, links, syntax, invocation forms, document contract, status vocabulary, skill routing and local layers
```

看到 `PASS` 就说明文件完整、链接有效、清单指纹一致，脚本的执行位与清单登记一致。这一步只读，不联网、不写文件。

> Windows 若没有 `python3`，用 `python` 代替。框架要求 Python 3.9+，只用标准库，无第三方 pip 依赖。

### 想跑完整测试？

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
```

**会有 5 个 error，属正常**：那 5 个全部来自 `tests/test_flow_routers.py`，它们用 `git show HEAD:<文件>` 取上一版本做对比，而本包按设计**不含 Git 提交历史**（见 `README.md` 的「包含与不包含」）。这 5 项是框架自身仓库的回归测试，需要 Git 上下文才能跑；其余测试不依赖 Git，在分发副本上全部通过。

要让这 5 项也能跑，就把本包放进一个 Git 仓库（或从源仓库 clone），再执行测试。

---

## 四、接入方式（选你用的宿主）

### 方式 A：把这套框架作为「工程壳」接到你的项目里（推荐）

这是框架设计的主路径。对每个要规范化的业务项目：

1. 在项目根目录准备一份输入（有现成工程就写「模块名 = 仓库 URL」，全新需求就描述项目和目标），模板见 `templates/PROJECT-START.md`。
2. 打开你的 Coding Agent（Claude Code / Codex / Qwen Code / Cursor 等），把**这个框架包的位置**和输入文件的位置告诉它，说一句：

   > 初始化工程。框架在 `~/agent-map-framework`，输入在 `<你的输入文件路径>`。

3. Agent 会自己下载、预览、建图、生成项目资料，并跑 `doctor` 留下交接。

只要 `initialization=COMPLETE` 就是完整初始化。这期间 Agent 需要读文件、跑 Git 和 Python 的权限。

### 方式 B：把 37 个技能直接装进宿主的技能目录

如果你的宿主是靠「技能目录」发现技能的（而不是靠工程入口读取路径），把 `skill/` 下的技能注册进去：

**macOS / Linux**（以 MiniMax Code 为例）——全局技能目录：

```bash
mkdir -p ~/.minimax/skills
for d in skill/flows/*/ skill/llm-wiki skill/project-bootstrap skill/project-shell-bootstrap skill/reverse-engineer skill/matt-pocock/*/ skill/superpowers/*/; do
  [ -f "$d/SKILL.md" ] && cp -R "$d" ~/.minimax/skills/"$(basename "$d")"
done
```

这一行装出 37 个技能目录（目录名与技能 `name` 字段一致）。注意 `cp -R` 的目标必须写成 `~/.minimax/skills/"$(basename "$d")"`——写成 `~/.minimax/skills/` 会把技能内容平铺进同一个目录，装出来是坏的。

**Windows（PowerShell）**：

```powershell
$dest = "$env:USERPROFILE\.minimax\skills"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Get-ChildItem -Path skill -Recurse -Filter SKILL.md | ForEach-Object {
  Copy-Item -Recurse -Force $_.Directory $dest
}
```

装完重启宿主会话即可看到技能。

> **注意**：方式 B 只让技能「可被发现」。技能之间的相对引用仍指向本包内，所以**本包目录要保留**，别删。
> 技能名 `brainstorming` 和 `writing-skills` 与 MiniMax Code 自带的同名技能重名，本包版本会覆盖它们；不想要覆盖就跳过这两个目录。

### 方式 C：只用文档和规则，不接任何工具

把 `docs/guide/`、`docs/framework/` 交给人读，或者作为 Coding Agent 的项目规则。适合只想借鉴方法论、不想跑流程的情况。

---

## 五、开始用

接好之后，日常就在你的**业务项目目录**里工作，不用待在框架包目录里。

对 Agent 说的话，按任务类型来：

| 你想做什么 | 你怎么说 |
|---|---|
| 初始化一个新工程 | 「初始化工程」（并给框架位置和输入文件） |
| 查代码 / 解释 / 审计 | 「查一下 X 是怎么实现的」 |
| 修一个已知缺陷 | 「修复这个缺陷：<描述>」 |
| 做新功能 | 「实现 X：<需求>」 |
| 不知道该走哪条流程 | 「我该怎么说这个需求」——Agent 会给一条推荐路径 |

Agent 读根 `AGENTS.md` 决定走哪条流程，自己打分，只在关键点找你确认。

---

## 六、目录速查

| 路径 | 是什么 |
|---|---|
| `AGENTS.md` | 公共开发流程入口（受管段自动注入主 Agent 人格） |
| `BOOTSTRAP.md` | **唯一的初始化入口**——说「初始化工程」时读它 |
| `docs/guide/` | 使用者指南：布局、日常开发、工作流引导、测试交付、框架升级 |
| `docs/framework/` | 跨项目公共规则：知识政策、协作政策、开发流程、技能约束 |
| `skill/flows/flow-01..15` | 15 条流程路由，一条请求只命中一条 |
| `skill/matt-pocock/` | TDD、调试诊断、切片分解、两轴评审、会话复盘等 8 个 |
| `skill/superpowers/` | 10 个上游工作流（brainstorming、worktrees、并行派发等） |
| `skill/llm-wiki/` | 项目知识库入口与本地辅助脚本 |
| `skill/project-bootstrap/`、`skill/reverse-engineer/` | 接入刷新 / 授权内逆向观察 |
| `skill/project-shell-bootstrap/` | 每次先拉取远程最新分发，再初始化工程壳并只推荐一条后续工作流 |
| `templates/` | 项目与模块模板，未配置项目的填空版本 |
| `tools/framework` | 工程壳 CLI（init/doctor/map/flow 等） |
| `tools/check-framework` | 完整性自检（只读） |
| `framework-manifest.json` | 697 个文件的指纹清单，`check-framework` 的比对依据 |
| `ledger/`、`knowledge/` | 本框架自身的开发账本与知识库（公共包不需要） |
| `tests/` | 回归测试（公共包不需要） |

---

## 七、运行依赖

| 依赖 | 要求 | 缺失时 |
|---|---|---|
| Python | 3.9+，仅标准库 | 必需，缺了跑不了任何命令 |
| Git | CLI | 涉及仓库协作、worktree、模块下载时需要 |
| Node.js | 可选 | 只有用 Superpowers 的 JS 可视化/审查辅助才需要 |
| 模型 / API | 由你用的宿主提供 | 框架不含也不装任何模型或凭据 |

逆向工具（REA、Ghidra 等）、CodeGraph 索引**不随包安装**，只在对应授权后才下载或安装。

---

## 八、常见问题

**Q：`check-framework` 报 `fingerprint mismatch`？**
文件被改过了。如果是有意修改，需要用 `python3 tools/update-manifest` 重新生成清单；如果是误改，从原来源重新取一份。

**Q：报 `unexpected file` / `missing file`？**
目录结构被动过。按上面第三节解压说明保持完整结构。

**Q：技能装了但 Agent 说找不到某个技能？**
先确认用的是方式 A 还是 B。方式 B 装完要重启会话；另外 `using-superpowers` 在本包里只有 `references/` 目录、没有 `SKILL.md`，它是上游产物，不属于这 37 个技能之一。

**Q：能更新到最新版吗？**
本包不含 Git 历史。要更新，从源仓库重新取一份覆盖解压目录即可：
`git@github.com:zhangxiaojian19926/agent-map-development-framework.git`
覆盖前先看你本地有没有改过文件——`check-framework` 能告诉你是否偏离了清单。

---

## 九、许可与来源

MIT License（见 `LICENSE`）。第三方来源、许可证与本地改编说明见 `THIRD_PARTY_NOTICES.md`，技能来源与改编层登记见 `skill/local-layers.json`。
