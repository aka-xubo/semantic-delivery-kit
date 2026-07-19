---
name: dev-ac-tdd
description: 基于 business-ontology 的已确认业务本体和 dev-verify 的冻结验收基线，针对一个指定 AC 以 RED-GREEN-REFACTOR 方式实现真实生产代码，并提交可供 Verify 裁决的测试与代码证据。用户要求“按冻结 AC 做 TDD”“根据本体和验收标准实现代码”“测试先行实现某个 AC”“为 Verify 生成 TDD 证据”时使用。本 Skill 不创建本体、不定义或冻结 AC、不设计 API，也不自行给出 PASS/FAIL 裁决。
---

# Dev AC TDD

## 目标

消费已确认业务本体和冻结验收基线，一次实现一个指定 AC。保持标准 TDD：先写一个行为测试并确认有效 RED，再写最小真实生产代码获得 GREEN，最后只在绿色状态重构。

本 Skill 是严格执行器，不编排 `business-ontology` 或 `dev-verify`。

## 准入门禁

编码前确认：

- 当前 AC 使用的 Object Type、Property、Value Type、标准值和 Link Type 均有 `CONFIRMED` 精确版本引用。
- 验收基线状态为 `FROZEN`，并提供 `baseline_ref`。
- 明确指定且只指定一个 `ac_ref`。
- AC 的 Participants、Preconditions、Action 和 Expected Outcome 足以形成可观察行为测试。

缺少本体时停止，输出 `ontology_input_required`，指向 `business-ontology`。缺少冻结基线或 AC 时停止，输出 `frozen_ac_required`，指向 `dev-verify`。不得调用上游 Skill，不得自行补写业务语义。

开始执行或输出证据前，完整读取 [contracts.md](references/contracts.md)。需要 Go 示例时读取 [example-go.md](references/example-go.md)。

## AC 到测试的映射

先将 AC 逐项映射到测试：

```text
Participants      -> 测试实例
Preconditions     -> Arrange
Action            -> Act
Expected Outcome  -> Assert
```

测试必须覆盖 AC 的完整业务结论。不得把“结果关系或属性成立”弱化为“方法没有报错”，不得只断言 Mock 调用次数。

值的来源顺序：

1. AC 中的明确值或 `value_ref`。
2. 已确认本体中的 Value Type 和标准值。
3. 项目现有 Fixture、Builder、常量和代码约束。
4. 不改变业务含义的生成测试实例值。

若某个值会改变允许条件或预期结果，但 AC 未定义，不得猜测或实现该规则；停止并要求 `dev-verify` 处理需求或基线变更。

## TDD 工作流

### 1. 读取工程上下文

读取相邻生产代码、现有测试、模块边界、命名约定和最小测试命令。优先复用项目既有代码级公开入口；不存在时创建完成当前 AC 所需的最小应用服务方法、导出函数、领域行为或用例入口。

不得为当前 AC 额外设计 HTTP、RPC、消息协议、路由、DTO 或 OpenAPI。接口协议由独立 API 能力负责。

### 2. RED

一次只写一个可观察行为测试。通过代码级公开入口执行 AC 的 Action，并断言 AC 的 Expected Outcome。

运行最小相关测试，确认失败原因是目标行为尚未实现或尚不符合 AC。语法错误、环境错误、无关测试失败不算有效 RED。

### 3. GREEN

编写使当前测试通过的最小真实生产代码。

- 不得 Mock 被测 Service、领域行为或当前 AC 的核心业务路径。
- 不得通过预设期望结果让测试通过。
- Mock 或替身只用于系统边界，并沿用项目现有测试基础设施。
- Repository 使用内存、数据库或其他实现由项目装配和测试惯例决定，本 Skill 不作强制规定。

运行同一聚焦测试直到通过。

### 4. 继续与重构

若当前 AC 仍需其他行为切片，逐个重复 RED 和 GREEN。不要先写完全部测试再统一实现。

只在相关测试为绿色时去重、改善命名或调整内部边界。测试继续面向公开代码行为，不因重构转而绑定私有实现。

### 5. 最终验证

运行当前 AC 的最终聚焦测试，并按改动风险运行合理范围内的回归测试。记录最终命令、结果、未运行项和未覆盖边界；不保留完整 RED/GREEN 历史。

## 证据交接

输出当前 AC 与测试、生产代码的追溯关系，以及最终测试结果。证据只声明实际覆盖范围，不得外推数据库适配器、API 或完整运行链路已经正确。

`dev-verify` 将动态测试结果与面向当前 AC 的语义审查结合：检查测试是否建立前置条件、执行真实 Action、断言预期事实或关系，并沿关键代码路径确认没有用 Mock 冒充实现。

本 Skill 不输出 `PASS / FAIL / UNVERIFIED` 或 REQ 满足性结论。测试通过只表示证据已准备好，最终裁决属于 `dev-verify`。

最终保留：

- `baseline_ref`、`ac_ref`、`action_ref`。
- Expected Outcome 与测试断言的对应关系。
- 测试代码与生产代码引用。
- 最终聚焦测试和必要回归测试结果。
- 未运行或未覆盖范围。

同时保留便于下游聚合的检查结果：

```md
### Agent-run checks

- `<command>`: passed / failed / not run
```

## 禁止行为

- 不创建、发布或修改业务本体。
- 不定义、补充、修改或冻结 REQ/AC。
- 不一次处理多个 AC。
- 不把合理推断写成业务规则。
- 不用 Mock 获得虚假 GREEN。
- 不把测试通过直接写成 AC `PASS`。
- 不执行通用代码质量、安全、性能或架构审查。
