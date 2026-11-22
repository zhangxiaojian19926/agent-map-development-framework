> **本地改编。** 源自 `obra/superpowers` 的 `systematic-debugging`（MIT，版权 Jesse Vincent），钉在 `5bf4e78011075bcfc0dc295f0724994cd123ee71`。引入这一组时上游技能已停用。见 `THIRD_PARTY_NOTICES.md`。

# 追根因

## 概述

缺陷常常表现在调用栈深处（在错误的目录里 `git init`，文件建在错误的位置，数据库用错误的路径打开）。本能是在报错出现的地方修，那是在治症状。

**核心原则：** 沿调用链往回追，直到找到原来的触发。然后停在源头。

本文件不改生产代码。不写回归测试。回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。不要在症状处加空值判断来让报错消失。

## 何时使用

```dot
digraph when_to_use {
    "缺陷出现在栈的深处？" [shape=diamond];
    "能往回追吗？" [shape=diamond];
    "停。不要在症状处修补" [shape=box];
    "追到原来的触发" [shape=box];
    "停在根因。本文件不改生产代码" [shape=box];

    "缺陷出现在栈的深处？" -> "能往回追吗？" [label="是"];
    "能往回追吗？" -> "追到原来的触发" [label="是"];
    "能往回追吗？" -> "停。不要在症状处修补" [label="否，死路"];
    "追到原来的触发" -> "停在根因。本文件不改生产代码";
}
```

**在这些时候用：**

- 错误发生在执行深处（不在入口）
- 栈追踪显示长调用链
- 不清楚非法数据从哪来
- 需要找出是哪条测试或哪段代码触发了问题

## 追踪过程

### 1. 观察症状

```
Error: git init failed in ~/project/packages/core
```

### 2. 找直接原因

**哪段代码直接造成这个？**

```typescript
await execFileAsync('git', ['init'], { cwd: projectDir });
```

### 3. 问：谁调用了它？

```typescript
WorktreeManager.createSessionWorktree(projectDir, sessionId)
  → called by Session.initializeWorkspace()
  → called by Session.create()
  → called by test at Project.create()
```

### 4. 继续往上追

**传进来的值是什么？**

- `projectDir = ''`（空字符串）
- 空字符串作为 `cwd` 会解析成 `process.cwd()`
- 那就是源码目录

### 5. 找原来的触发

**空字符串从哪来？**

```typescript
const context = setupCoreTest(); // Returns { tempDir: '' }
Project.create('name', context.tempDir); // Accessed before beforeEach!
```

写出根因就停。本文件不把上面的例子改成生产代码。

## 加上栈追踪

手工追不了时，加插桩：

```typescript
// Before the problematic operation
async function gitInit(directory: string) {
  const stack = new Error().stack;
  console.error('DEBUG git init:', {
    directory,
    cwd: process.cwd(),
    nodeEnv: process.env.NODE_ENV,
    stack,
  });

  await execFileAsync('git', ['init'], { cwd: directory });
}
```

**关键：** 测试里用 `console.error()`（不要用可能不显示的 logger）。

**跑并抓住：**

```bash
npm test 2>&1 | grep 'DEBUG git init'
```

**分析栈追踪：**

- 找测试文件名
- 找触发调用的行号
- 认出模式（同一条测试？同一个参数？）

插桩是诊断。离开诊断之前去掉 `[DEBUG-...]`。本文件不因此改生产代码。

## 找出哪条测试造成污染

测试期间出现了某样东西，但不知道是哪条测试：

用本目录里的二分脚本 `find-polluter.sh`：

```bash
./find-polluter.sh '.git' 'src/**/*.test.ts'
```

一条一条跑测试，停在第一个污染者。用法见脚本。

## 真实例子：空的 projectDir

**症状：** `.git` 建在 `packages/core/`（源码）里。

**追踪链：**

1. `git init` 跑在 `process.cwd()`，因为 cwd 参数是空的
2. WorktreeManager 被用空的 projectDir 调用
3. Session.create() 传了空字符串
4. 测试在 beforeEach 之前访问了 `context.tempDir`
5. setupCoreTest() 最初返回 `{ tempDir: '' }`

**根因：** 顶层变量初始化时访问了空值。

那次会话里的修复（做成在 beforeEach 之前访问就抛错的 getter）不是本文件的下一步。回归测试和修复只在活动路由把 tdd 写成下一项时由 tdd 做。

那次还加了多层校验，作为根因已知之后的参考，不是诊断阶段要写的生产代码：

- 第 1 层：Project.create() 校验目录
- 第 2 层：WorkspaceManager 校验非空
- 第 3 层：NODE_ENV 防护拒绝在临时目录之外 git init
- 第 4 层：git init 之前记录栈追踪

## 关键原则

```dot
digraph principle {
    "找到了直接原因" [shape=ellipse];
    "还能往上追一层吗？" [shape=diamond];
    "往回追" [shape=box];
    "这是源头吗？" [shape=diamond];
    "停在源头。本文件不改生产代码" [shape=box];
    "多层校验留给 tdd" [shape=box];
    "根因已陈述" [shape=doublecircle];
    "绝不只在症状处修补" [shape=octagon, style=filled, fillcolor=red, fontcolor=white];

    "找到了直接原因" -> "还能往上追一层吗？";
    "还能往上追一层吗？" -> "往回追" [label="是"];
    "还能往上追一层吗？" -> "绝不只在症状处修补" [label="否"];
    "往回追" -> "这是源头吗？";
    "这是源头吗？" -> "往回追" [label="否，继续"];
    "这是源头吗？" -> "停在源头。本文件不改生产代码" [label="是"];
    "停在源头。本文件不改生产代码" -> "多层校验留给 tdd";
    "多层校验留给 tdd" -> "根因已陈述";
}
```

**绝不只在报错出现的地方修。** 往回追，找到原来的触发，然后停。

## 栈追踪提示

**测试里：** 用 `console.error()`，不要用 logger。logger 可能被压掉。
**操作之前：** 在危险操作之前记日志，不要等它失败之后。
**带上上下文：** 目录、cwd、环境变量、时间戳。
**抓住栈：** `new Error().stack` 显示完整调用链。

## 那次会话的结果

来自 2025-10-03 的调试会话：通过五层追踪找到根因。源头上的修复和四层防护是那次会话在诊断之后做的，不是本文件授权的下一步。
