# Domain 归属门禁

## 目标

Domain 归属表示谁拥有概念的业务定义和生命周期，不是文件分类、技术模块归属或引用热度统计。

## 强制流程

### 1. 定义概念

写出不依赖代码名的业务定义，并识别：

- 概念如何产生。
- 是否有独立身份和生命周期。
- 哪些规则决定它有效。
- 哪些业务只是使用它。

### 2. 搜索已有概念

检查所有 Domain 的 ID、label、aliases、description 和关系。输出：

- `REUSE`：语义一致，直接引用。
- `NAME_COLLISION`：同名但语义不同。
- `EXTEND`：可兼容扩展已有概念。
- `CREATE`：没有可复用概念。

### 3. 评估候选 Domain

逐项回答：

- 哪个 Domain 有权定义它是什么？
- 哪个 Domain 控制它的产生、变化和终止？
- 核心业务规则由谁维护？
- 哪个业务团队把它当作自己的核心语言？
- 定义改变时谁负责决策和影响处理？

引用次数不能作为归属依据。

### 4. 区分拥有与使用

例如 `identity` 拥有 `User`，`order` 可以通过 import 使用 `User`。使用方不得复制定义。

Link 的归属取决于谁定义“为什么存在这条关系”。跨 Domain Link 可以归属于任一有明确语义责任的 Domain，但必须给出依据。

### 5. 处理歧义

无法判断时输出：

```yaml
domain_assignment:
  concept: "管理员"
  status: "UNRESOLVED"
  candidates:
    - domain: "authorization"
      reason: "可能是授权角色"
    - domain: "approval"
      reason: "可能仅指审批管理员"
  question: "这里的管理员是全系统角色，还是审批领域专属角色？"
```

不得在歧义未解决时发布条目。

## 迁移

归属调整必须发布新版本并保留旧引用：

```yaml
old_ref: "approval@1.0.0#objects.User"
status: "DEPRECATED"
replaced_by: "identity@1.1.0#objects.User"
reason: "确认用户身份生命周期由 identity 维护。"
```

`replaced_by` 是迁移建议，不声明完全等价。

## 禁止行为

- 不因概念出现于当前需求就归入当前 Domain。
- 不因被多个 Domain 引用就迁入 `common` 或 `core`。
- 不以数据库表、代码包、微服务或页面名称直接决定业务归属。
- 不在来源只支持候选名称时补写生命周期、基数或业务定义。
