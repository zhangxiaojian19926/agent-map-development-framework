# 好测试和坏测试

## 好测试

**集成风格**：通过真实接口测试，不 mock 内部零件。

```typescript
// 好：测试可观察的行为
test("user can checkout with valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

特征：

- 测试用户或调用者关心的行为
- 只用公开接口
- 挺过内部重构
- 描述做什么，不描述怎么做
- 每条测试一个逻辑断言

## 坏测试

**实现细节测试**：绑在内部结构上。

```typescript
// 坏：测试实现细节
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

红旗：

- mock 内部协作者
- 测试私有方法
- 断言调用次数或顺序
- 行为没变、重构却弄坏测试
- 测试名描述怎么做，不描述做什么
- 不走接口，从外部手段验证

```typescript
// 坏：绕过接口去验证
test("createUser saves to database", async () => {
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

// 好：通过接口验证
test("createUser makes user retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

**同义反复的测试**：期望值复述实现，所以测试按构造就能通过。

```typescript
// 坏：期望值用代码的算法重算
test("calculateTotal sums line items", () => {
  const items = [{ price: 10 }, { price: 5 }];
  const expected = items.reduce((sum, i) => sum + i.price, 0);
  expect(calculateTotal(items)).toBe(expected);
});

// 好：期望值是独立的、已知的字面量
test("calculateTotal sums line items", () => {
  expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
});
```

这一轮变绿只看刚写的那条测试，以及这轮结束后的关联局部快测。全量、端到端和打包留到 verification-before-completion。删除、skip 或放宽不能当成通过。
