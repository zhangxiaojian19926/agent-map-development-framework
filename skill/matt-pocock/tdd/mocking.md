# 何时 mock

只在**系统边界**上 mock：

- 外部接口（支付、邮件等）
- 数据库（有时。优先用测试数据库）
- 时间和随机
- 文件系统（有时）

不要 mock：

- 你自己的类或模块
- 内部协作者
- 你控制的任何东西

## 为可 mock 而设计

在系统边界上，设计容易 mock 的接口：

**1. 用依赖注入**

把外部依赖传进来，而不是在内部创建：

```typescript
// 容易 mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// 难 mock
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**2. 偏好 SDK 式接口，而不是通用的抓取器**

为每个外部操作建专门的函数，而不是一个带条件逻辑的通用函数：

```typescript
// 好：每个函数可以独立 mock
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch('/orders', { method: 'POST', body: data }),
};

// 坏：mock 时必须在 mock 内部写条件逻辑
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```

SDK 做法意味着：

- 每个 mock 返回一种具体形状
- 测试搭建里没有条件逻辑
- 更容易看出一条测试行使了哪些端点
- 每个端点有类型安全
