> **本地改编。** 源自 `obra/superpowers` 的 `systematic-debugging`（MIT，版权 Jesse Vincent），钉在 `5bf4e78011075bcfc0dc295f0724994cd123ee71`。引入这一组时上游技能已停用。见 `THIRD_PARTY_NOTICES.md`。

# 多层校验

## 概述

非法数据造成的缺陷，在一处加校验感觉就够了。但那一次检查可以被不同的代码路径、重构或 mock 绕过。

**核心原则：** 数据经过的每一层都校验。让缺陷在结构上不可能。

根因已知之后，这些层才由 tdd 来加，而且只在活动路由把 tdd 写成下一项时。诊断阶段不改生产代码。入口校验如果就是坏数据第一次产生的地方，空值判断仍然算修复。说不清坏值从哪来，就在报错处加空值判断，不算修复。

## 为什么要多层

单层校验：「我们修了缺陷。」
多层：「我们让缺陷不可能。」

不同层抓住不同情况：

- 入口校验抓住大多数缺陷
- 业务逻辑抓住边界
- 环境防护防止特定上下文里的危险
- 调试日志在其他层失败时帮忙

## 四层

### 第 1 层：入口校验

**目的：** 在接口边界拒绝显然非法的输入。

```typescript
function createProject(name: string, workingDirectory: string) {
  if (!workingDirectory || workingDirectory.trim() === '') {
    throw new Error('workingDirectory cannot be empty');
  }
  if (!existsSync(workingDirectory)) {
    throw new Error(`workingDirectory does not exist: ${workingDirectory}`);
  }
  if (!statSync(workingDirectory).isDirectory()) {
    throw new Error(`workingDirectory is not a directory: ${workingDirectory}`);
  }
  // ... proceed
}
```

### 第 2 层：业务逻辑校验

**目的：** 确保数据对这次操作说得通。

```typescript
function initializeWorkspace(projectDir: string, sessionId: string) {
  if (!projectDir) {
    throw new Error('projectDir required for workspace initialization');
  }
  // ... proceed
}
```

### 第 3 层：环境防护

**目的：** 在特定上下文里防止危险操作。

```typescript
async function gitInit(directory: string) {
  // In tests, refuse git init outside temp directories
  if (process.env.NODE_ENV === 'test') {
    const normalized = normalize(resolve(directory));
    const tmpDir = normalize(resolve(tmpdir()));

    if (!normalized.startsWith(tmpDir)) {
      throw new Error(
        `Refusing git init outside temp dir during tests: ${directory}`
      );
    }
  }
  // ... proceed
}
```

### 第 4 层：调试插桩

**目的：** 为事后追查抓住上下文。诊断结束前去掉临时插桩。

```typescript
async function gitInit(directory: string) {
  const stack = new Error().stack;
  logger.debug('About to git init', {
    directory,
    cwd: process.cwd(),
    stack,
  });
  // ... proceed
}
```

## 使用这个模式

找到缺陷时：

1. **追数据流。** 坏值从哪来？用在哪？
2. **标出全部检查点。** 列出数据经过的每一点。
3. **停在根因陈述。** 每一层要加的校验写进建议。不在本文件里改生产代码。
4. **活动路由把 tdd 写成下一项时**，由 tdd 在每一层加校验，并各写一条失败测试。试着绕过第 1 层，核对第 2 层能抓住。

## 会话里的例子

缺陷：空的 `projectDir` 导致在源码里 `git init`。

**数据流：**

1. 测试搭建给出空字符串
2. `Project.create(name, '')`
3. `WorkspaceManager.createWorkspace('')`
4. `git init` 跑在 `process.cwd()`

**那次加上的四层（诊断之后，由实现步做）：**

- 第 1 层：`Project.create()` 校验非空、存在、可写
- 第 2 层：`WorkspaceManager` 校验 projectDir 非空
- 第 3 层：测试里 `WorktreeManager` 拒绝在临时目录之外 git init
- 第 4 层：git init 之前记录栈追踪

## 关键认识

四层都必要。测试期间，每一层抓住了其他层漏掉的缺陷：

- 不同的代码路径绕过了入口校验
- mock 绕过了业务逻辑检查
- 不同平台上的边界需要环境防护
- 调试日志认出了结构性的误用

**不要停在一个校验点上**，当根因已知并且 tdd 是下一项时。诊断本身停在根因。
