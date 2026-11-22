> **本地改编。** 源自 `obra/superpowers` 的 `systematic-debugging`（MIT，版权 Jesse Vincent），钉在 `5bf4e78011075bcfc0dc295f0724994cd123ee71`。引入这一组时上游技能已停用。见 `THIRD_PARTY_NOTICES.md`。

# 按条件等待

## 概述

闪烁的测试常常用任意延迟去猜时间。这造出竞态：测试在快的机器上通过，在负载下或 CI 里失败。

**核心原则：** 等待你真正关心的条件，而不是猜它要多久。

改测试仍按 tdd。不要用加大 sleep 或超时来让失败消失。放宽、skip 或删除失败测试不算修复。

## 何时使用

```dot
digraph when_to_use {
    "测试用了 setTimeout 或 sleep？" [shape=diamond];
    "在测时间行为本身吗？" [shape=diamond];
    "写明为什么需要超时" [shape=box];
    "改用按条件等待" [shape=box];

    "测试用了 setTimeout 或 sleep？" -> "在测时间行为本身吗？" [label="是"];
    "在测时间行为本身吗？" -> "写明为什么需要超时" [label="是"];
    "在测时间行为本身吗？" -> "改用按条件等待" [label="否"];
}
```

**在这些时候用：**

- 测试有任意延迟（`setTimeout`、`sleep`、`time.sleep()`）
- 测试闪烁（有时过，负载下失败）
- 并行跑时测试超时
- 在等异步操作完成

**在这些时候不用：**

- 在测真正的时间行为（防抖、节流间隔）
- 若仍用任意超时，始终写明为什么

## 核心模式

```typescript
// 之前：猜时间
await new Promise(r => setTimeout(r, 50));
const result = getResult();
expect(result).toBeDefined();

// 之后：等条件
await waitFor(() => getResult() !== undefined);
const result = getResult();
expect(result).toBeDefined();
```

## 速查

| 场景 | 模式 |
|----------|---------|
| 等事件 | `waitFor(() => events.find(e => e.type === 'DONE'))` |
| 等状态 | `waitFor(() => machine.state === 'ready')` |
| 等数量 | `waitFor(() => items.length >= 5)` |
| 等文件 | `waitFor(() => fs.existsSync(path))` |
| 复杂条件 | `waitFor(() => obj.ready && obj.value > 10)` |

## 实现

通用轮询函数：

```typescript
async function waitFor<T>(
  condition: () => T | undefined | null | false,
  description: string,
  timeoutMs = 5000
): Promise<T> {
  const startTime = Date.now();

  while (true) {
    const result = condition();
    if (result) return result;

    if (Date.now() - startTime > timeoutMs) {
      throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    }

    await new Promise(r => setTimeout(r, 10)); // Poll every 10ms
  }
}
```

完整实现和领域专用辅助（`waitForEvent`、`waitForEventCount`、`waitForEventMatch`）见本目录的 `condition-based-waiting-example.ts`。它们来自一次真实的调试会话。

## 常见错误

**轮询太快：** `setTimeout(check, 1)` 浪费 CPU。改为每 10 毫秒轮询一次。

**没有超时：** 条件永远不满足就死循环。始终带上超时和清楚的错误。

**数据过期：** 在循环之前缓存了状态。在循环里调用取值函数，拿新鲜数据。

## 任意超时什么时候是对的

```typescript
// 工具每 100 毫秒跳一次。需要两跳来核对部分输出。
await waitForEvent(manager, 'TOOL_STARTED'); // 先等条件
await new Promise(r => setTimeout(r, 200));   // 再等有时间的行为
// 200 毫秒等于 100 毫秒间隔的两跳。写明了，也有理由。
```

**要求：**

1. 先等触发条件
2. 基于已知的时间，不是猜
3. 注释说明为什么

## 那次会话的结果

来自 2025-10-03 的调试会话：三个文件里十五条闪烁测试被改成按条件等待。那是诊断之后的测试修改，仍按 tdd。不要把加大固定 sleep 当成修复。
