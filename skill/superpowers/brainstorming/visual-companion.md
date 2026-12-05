# 视觉伴侣指南

浏览器里的视觉头脑风暴伴侣，用来展示草图、图和选项。

探针停在建议。本伴侣只展示和记录选择。不按有界路径实现。不创建账本 change。下一项只由活动中的 flow 正文宣布。

## 何时使用

按问题决定，不按会话决定。检验是：**用户看见它，会比读它更明白吗？**

**内容本身是视觉的，用浏览器：**

- **界面草图。** 线框、布局、导航结构、组件设计
- **架构图。** 系统组件、数据流、关系图
- **并排的视觉比较。** 两种布局、两套配色、两个设计方向
- **设计打磨。** 问题是观感、间距、视觉层次
- **空间关系。** 状态机、流程图、实体关系，画成图

**内容是文字或表格的，用终端：**

- **需求和范围问题。** 「X 是什么意思？」「哪些功能在范围内？」
- **概念上的 A/B/C 选择。** 在用文字描述的做法之间挑选
- **取舍清单。** 利弊、比较表
- **技术决定。** 接口设计、数据建模、架构做法的选择
- **澄清问题。** 答案是文字，不是视觉偏好

一个**关于**界面话题的问题，不自动是视觉问题。「你要哪种向导？」是概念问题，用终端。「这几种向导布局哪一种感觉对？」是视觉问题，用浏览器。

## 它怎么工作

服务器监视一个目录里的 HTML 文件，把最新的那个提供给浏览器。你把 HTML 写到 `screen_dir`，用户在浏览器里看见，可以点击选择。选择记到 `state_dir/events`，你在下一轮读它。

**内容片段和完整文档：** HTML 文件以 `<!DOCTYPE` 或 `<html` 开头时，服务器按原样提供（只注入辅助脚本）。否则服务器自动用框架模板包住你的内容，加上页眉、CSS 主题、连接状态和全部交互设施。**默认写内容片段。** 只有需要完全控制页面时才写完整文档。

## 开始一次会话

```bash
# 用户同意使用伴侣之后再启动。--open 在第一屏自动打开浏览器。
# --project-dir 让草图留下来，并允许同一端口重启。
scripts/start-server.sh --project-dir /path/to/project --open

# 返回：{"type":"server-started","port":52341,
#           "url":"http://localhost:52341/?key=ab12…",
#           "screen_dir":"/path/to/project/.superpowers/brainstorm/12345-1706000000/content",
#           "state_dir":"/path/to/project/.superpowers/brainstorm/12345-1706000000/state"}
```

从返回里保存 `screen_dir` 和 `state_dir`。有 `--open` 时，你推第一屏，浏览器自己打开。不必请用户去开，但仍把 URL 当作后备给出去（无界面或远程环境不会自动打开）。

**URL 含有会话密钥（`?key=…`）。** 没有它，服务器拒绝任何请求。始终把 `url` 字段里的**完整** URL 给用户。不要剥掉查询串，也不要只给裸的 `http://host:port`。密钥守住 HTTP 和 WebSocket，避免乱开的浏览器标签或网上另一台机器读屏幕或注入事件。第一次加载之后，浏览器用 cookie 记住密钥，刷新和 `/files/*` 资源不必再带一次。

**找连接信息：** 服务器把启动 JSON 写到 `$STATE_DIR/server-info`。你在后台启动、没抓住标准输出时，读那个文件拿 URL 和端口。用了 `--project-dir` 时，到 `<project>/.superpowers/brainstorm/` 找会话目录。

**注意：** 把项目根作为 `--project-dir` 传进去，草图留在 `.superpowers/brainstorm/`，服务器重启还在。不传的话，文件进 `/tmp`，会被清掉。`.superpowers/` 还不在 `.gitignore` 里时，提醒用户加上。提交仍等用户当次选择。

**按平台启动服务器：**

**Claude Code（产品）：**

```bash
# 默认模式可用。脚本自己把服务器放到后台。
scripts/start-server.sh --project-dir /path/to/project --open
```

在 Windows 上，脚本自动检测并切到前台模式（这会堵住工具调用）。在 Bash 工具调用上用 `run_in_background: true`，让服务器跨对话轮次活着。下一轮读 `$STATE_DIR/server-info` 拿 URL 和端口。

**Codex（产品）：**

```bash
# Codex 会收割后台进程。脚本检测到 CODEX_CI 就切到前台模式。
# 正常跑。不需要额外标志。
scripts/start-server.sh --project-dir /path/to/project --open
```

**Gemini CLI（命令行）：**

```bash
# 用 --foreground，并在 shell 工具调用上设 is_background: true，
# 让进程跨轮次活着。
scripts/start-server.sh --project-dir /path/to/project --open --foreground
```

**Copilot CLI（命令行）：**

```bash
# 用 Copilot CLI 的非阻塞或后台 shell 机制启动，让服务器跨轮次活着。
# 保留 --foreground，让运行器而不是脚本拥有后台化。启动器是 .sh，
# 用 bash 调用（Windows 上从 PowerShell 工具调用 Git Bash 的 bash.exe）。
bash scripts/start-server.sh --project-dir /path/to/project --open --foreground
```

**其他环境：** 服务器必须在后台跨对话轮次一直跑。环境会收割脱离的进程时，用 `--foreground`，并用平台自己的后台执行机制启动。

浏览器访问不到 URL 时（远程或容器里常见），绑一个非回环主机：

```bash
scripts/start-server.sh \
  --project-dir /path/to/project \
  --host 0.0.0.0 \
  --url-host localhost
```

用 `--url-host` 控制返回的 URL JSON 里印出哪个主机名。

## 循环

1. **确认服务器还活着**，然后把 **HTML 写到** `screen_dir` 里的新文件：
   - **必须：在引用 URL 或推屏幕之前，确认服务器还活着。** 检查 `$STATE_DIR/server-info` 存在，且 `$STATE_DIR/server-stopped` 不存在。它已经关掉时，用**同一个 `--project-dir`** 重新跑 `start-server.sh`。它复用同一端口，用户打开的标签会自己重连（服务器关掉时显示暂停遮罩），不必再发一个新 URL。服务器空闲四小时后自动退出（用 `--idle-timeout-minutes` 可配）。
   - 用有语义的文件名：`platform.html`、`visual-style.html`、`layout.html`
   - **绝不复用文件名。** 每一屏一个新文件
   - 用你的建文件工具。**绝不用 cat 或 heredoc**（会把噪声倒进终端）
   - 服务器自动提供最新的文件

2. **告诉用户会看到什么，然后结束你这一轮：**
   - 每一步都提醒 URL，不只是第一步
   - 用一两句文字概括屏幕上有什么（例如「正在展示首页的三种布局」）
   - 请他们在终端里回应：「看一下，告诉我你的想法。想选的话就点击。」

3. **你的下一轮**，用户在终端回应之后：
   - `$STATE_DIR/events` 存在就读它。里面是用户的浏览器交互（点击、选择），一行一个 JSON
   - 和用户的终端文字合在一起，得到完整图景
   - 终端消息是主要反馈。`state_dir/events` 提供结构化的交互数据

4. **迭代或前进。** 反馈改变当前屏幕时，写一个新文件（例如 `layout-v2.html`）。只有当前这一步被确认，才进入下一个问题。

5. **回到终端时卸下屏幕。** 下一步不需要浏览器时（澄清问题、取舍讨论），推一个等待屏，清掉过时内容：

   ```html
   <!-- filename: waiting.html（或 waiting-2.html 等） -->
   <div style="display:flex;align-items:center;justify-content:center;min-height:60vh">
     <p class="subtitle">继续在终端里进行……</p>
   </div>
   ```

   这避免用户盯着一个已经定了的选择，而对话已经往前走。下一个视觉问题来时，照常推新的内容文件。

6. 重复，直到做完。

## 写内容片段

只写放进页面里面的内容。服务器自动用框架模板包住它（页眉、主题 CSS、连接状态和全部交互设施）。

**最小例子：**

```html
<h2>哪种布局更好？</h2>
<p class="subtitle">考虑可读性和视觉层次</p>

<div class="options">
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content">
      <h3>单列</h3>
      <p>干净、专注的阅读</p>
    </div>
  </div>
  <div class="option" data-choice="b" onclick="toggleSelect(this)">
    <div class="letter">B</div>
    <div class="content">
      <h3>双列</h3>
      <p>侧边导航加主内容</p>
    </div>
  </div>
</div>
```

就这些。不需要 `<html>`、CSS 或 `<script>`。服务器提供那些。

## 可用的 CSS 类

框架模板给你的内容提供这些 CSS 类。类名保持原文。

### 选项（A/B/C 选择）

```html
<div class="options">
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content">
      <h3>标题</h3>
      <p>说明</p>
    </div>
  </div>
</div>
```

**多选：** 在容器上加 `data-multiselect`，让用户选多项。每次点击切换该项的选中样式。

```html
<div class="options" data-multiselect>
  <!-- 同样的 option 标记。用户可以选中或取消多项 -->
</div>
```

### 卡片（视觉设计）

```html
<div class="cards">
  <div class="card" data-choice="design1" onclick="toggleSelect(this)">
    <div class="card-image"><!-- 草图内容 --></div>
    <div class="card-body">
      <h3>名称</h3>
      <p>说明</p>
    </div>
  </div>
</div>
```

### 草图容器

```html
<div class="mockup">
  <div class="mockup-header">预览：仪表盘布局</div>
  <div class="mockup-body"><!-- 你的草图 HTML --></div>
</div>
```

### 分栏（并排）

```html
<div class="split">
  <div class="mockup"><!-- 左 --></div>
  <div class="mockup"><!-- 右 --></div>
</div>
```

### 利弊

```html
<div class="pros-cons">
  <div class="pros"><h4>利</h4><ul><li>好处</li></ul></div>
  <div class="cons"><h4>弊</h4><ul><li>代价</li></ul></div>
</div>
```

### 草图元件（线框积木）

```html
<div class="mock-nav">标志 | 首页 | 关于 | 联系</div>
<div style="display: flex;">
  <div class="mock-sidebar">导航</div>
  <div class="mock-content">主内容区</div>
</div>
<button class="mock-button">动作按钮</button>
<input class="mock-input" placeholder="输入框">
<div class="placeholder">占位区域</div>
```

### 排版和分区

- `h2`：页面标题
- `h3`：小节标题
- `.subtitle`：标题下的次要文字
- `.section`：带下边距的内容块
- `.label`：小号大写标签文字

## 浏览器事件格式

用户在浏览器里点击选项时，交互记到 `$STATE_DIR/events`（一行一个 JSON 对象）。你推新屏幕时，这个文件自动清空。

```jsonl
{"type":"click","choice":"a","text":"选项 A，简单布局","timestamp":1706000101}
{"type":"click","choice":"c","text":"选项 C，复杂网格","timestamp":1706000108}
{"type":"click","choice":"b","text":"选项 B，混合","timestamp":1706000115}
```

完整事件流显示用户的探索路径。他们可能点过多个选项才定下来。最后一个 `choice` 事件通常是最终选择，但点击的模式能露出犹豫或值得追问的偏好。

`$STATE_DIR/events` 不存在时，用户没有和浏览器交互。只用他们的终端文字。

## 设计提示

- **保真度配问题。** 布局用线框。打磨问题才打磨。
- **每一页都说明问题。** 「哪种布局更专业？」而不是只说「选一个」。
- **前进之前先迭代。** 反馈改变当前屏幕时，写一个新版本。
- **每屏最多两到四个选项。**
- **要紧时用真实内容。** 摄影作品集用真实图片（Unsplash）。占位内容会盖住设计问题。
- **草图保持简单。** 聚焦布局和结构，不追求像素级。

## 文件命名

- 用有语义的名字：`platform.html`、`visual-style.html`、`layout.html`
- 绝不复用文件名。每一屏必须是新文件
- 迭代时加版本后缀，例如 `layout-v2.html`、`layout-v3.html`
- 服务器按修改时间提供最新文件

## 清理

```bash
scripts/stop-server.sh $SESSION_DIR
```

会话用了 `--project-dir` 时，草图文件留在 `.superpowers/brainstorm/`，供以后参考。只有 `/tmp` 会话在停止时被删除。

## 参考

- 框架模板（CSS 参考）：`scripts/frame-template.html`
- 辅助脚本（客户端）：`scripts/helper.js`
