# Semantic Delivery Kit

用业务本体定义共同语言，用验收标准冻结交付承诺，用 TDD 实现承诺并提交可验证证据。

[English](./README_EN.md)

Semantic Delivery Kit 是一组可组合的 Agent Skills，帮助开发团队把业务语义、验收标准、代码实现和交付证据连接成一条可追溯的证明链。

它不把“测试通过”等同于“需求满足”。测试结果只是证据，最终结论还需要回到冻结的验收标准进行语义审查。

## 为什么需要 Semantic Delivery Kit

常见的 AI 开发流程可以生成代码、运行测试并报告成功，但仍可能存在几个关键缺口：

- 业务概念没有稳定定义，同一个词在需求、代码和测试中含义不同。
- 验收标准混入接口、类名或页面细节，无法表达真正的业务结果。
- 测试只证明代码按测试运行，不能证明测试本身覆盖了用户诉求。
- 需求、验收标准、测试、生产代码和裁决结果之间缺少可复核的引用关系。

Semantic Delivery Kit 将这些职责拆分给三个独立 Skill，并通过明确的输入输出契约连接它们。

> 测试通过只能证明测试执行成功，不能单独证明用户需求已经满足。

## 工作原理

```mermaid
flowchart LR
    A["业务材料"] --> B["Business Ontology<br/>定义业务语义"]
    B -->|"confirmed ontology"| C["Dev Verify / Define<br/>定义并冻结 AC"]
    C -->|"frozen baseline + ac_ref"| D["Dev AC TDD<br/>实现一个 AC"]
    D -->|"test result + code references + AC trace"| E["Dev Verify / Judge<br/>审查证据并裁决"]
    E --> F["PASS / FAIL / UNVERIFIED"]
```

整个过程包含两个必须显式完成的门禁：

1. 业务本体候选只有经过人工逐项确认，才能发布为带精确版本的 `CONFIRMED` 本体。
2. REQ 与 AC 只有经过用户明确确认，才能成为可用于正式验证的 `FROZEN` 基线。

`dev-verify` 在 TDD 前后出现两次，但承担的是同一个 Skill 的不同模式：

- `Define`：将用户诉求转成 REQ 和原子 AC，并冻结验收基线。
- `Judge`：检查证据是否真正覆盖 AC，给出 `PASS`、`FAIL` 或 `UNVERIFIED`。

## 包含的 Skills

### `business-ontology`

从需求文档、业务制度、会议纪要、工单、网页或工程材料中提取并维护项目级业务本体。

它负责定义：

- Domain
- Object Type
- Property
- Value Type 与标准值
- Link Type
- 来源、状态、版本和人工确认

它只回答“业务中有什么，以及它们之间是什么关系”，不定义 Action、AC、测试或代码绑定。

### `dev-verify`

基于已确认的业务本体定义 REQ/AC 验收基线，并根据结构化证据裁决交付是否满足用户需求。

它负责：

- 保存原始用户诉求并建立 REQ。
- 将 REQ 拆成可独立裁决的原子 AC。
- 冻结经过用户确认的验收基线。
- 审查测试结果、代码引用和结构化观察。
- 区分明确失败与尚未证明。

它不编写业务代码，也不会因为测试命令退出码为 `0` 就直接判定 AC 通过。

### `dev-ac-tdd`

消费已确认的业务本体和冻结的验收基线，以 RED-GREEN-REFACTOR 方式实现一个指定 AC。

它负责：

- 将 Participants、Preconditions、Action 和 Expected Outcome 映射到测试。
- 先获得有效 RED，再编写最小真实生产代码获得 GREEN。
- 运行聚焦测试和合理范围的回归测试。
- 提交测试结果、测试引用、生产代码引用和 AC 追溯信息。

它不创建本体、不修改 AC，也不输出最终验收裁决。

## 快速开始

### 1. 获取仓库

```bash
git clone https://github.com/aka-xubo/semantic-delivery-kit.git
cd semantic-delivery-kit
```

### 2. 安装 Skills

将三个 Skill 目录复制到你的 Agent Skills 目录。目标 Agent 需要能够发现包含 `SKILL.md` 的目录。

```bash
export AGENT_SKILLS_DIR="<your-agent-skills-directory>"

cp -R business-ontology "$AGENT_SKILLS_DIR/"
cp -R dev-verify "$AGENT_SKILLS_DIR/"
cp -R dev-ac-tdd "$AGENT_SKILLS_DIR/"
```

例如，OpenAI Codex 的默认目录可以设置为：

```bash
export AGENT_SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"
```

不同 Agent 的技能发现方式可能不同，请以对应平台的配置规则为准。

### 3. 从一条业务需求开始

示例需求：

```text
将员工调入新部门后，员工应归属于新部门，不再归属于原部门。
```

按顺序向 Agent 提出请求：

```text
1. 使用 business-ontology，从这条需求中整理业务本体候选。
2. 在我逐项确认后，发布本任务需要的本体版本。
3. 使用 dev-verify，为这条需求定义 REQ 和原子 AC。
4. 在我确认后，冻结验收基线。
5. 使用 dev-ac-tdd，针对 AC-001 实现真实生产代码并生成证据。
6. 使用 dev-verify，根据证据裁决 AC-001 和对应 REQ。
```

每次只推进当前 Skill 负责的阶段。上游输入不完整时，Skill 应停止并明确返回缺口，而不是自行补写业务语义。

## 完整工作流示例

以下示例省略了完整结构化字段，详细材料位于 [`examples/employee-transfer/`](./examples/employee-transfer/) 中。

### 1. 确认业务本体

```text
Object Type: Employee
Object Type: Department
Link Type: Employee belongsToDepartment Department
```

本体条目经过人工确认并发布后，后续材料使用不可变的精确版本引用：

```text
hr@1.0.0#employee
hr@1.0.0#department
hr@1.0.0#belongs-to-department
```

### 2. 定义并冻结 AC

```text
AC-001
Participants: Employee, Original Department, Target Department
Preconditions: Employee belongsToDepartment Original Department
Action: TransferEmployee
Expected Outcome:
  - Employee belongsToDepartment Target Department
  - Employee no longer belongsToDepartment Original Department
```

用户确认后，`dev-verify` 将其冻结为指定版本的验收基线。

### 3. 针对一个 AC 执行 TDD

```text
Participants     -> 测试实例
Preconditions    -> Arrange
Action           -> Act
Expected Outcome -> Assert
```

`dev-ac-tdd` 先编写行为测试并确认有效 RED，再用真实生产代码获得 GREEN。被测业务行为不能通过 Mock 冒充实现。

### 4. 提交证据并裁决

证据包至少包含：

```text
baseline_ref
ac_ref
action_ref
test result
test code reference
production code reference
AC trace
```

`dev-verify` 检查测试是否建立了前置条件、执行了真实 Action，并断言预期事实与关系。最终结果可能是：

- `PASS`：关键证据完整，且观察结果符合 AC。
- `FAIL`：关键证据完整，但至少一个观察明确不符合 AC。
- `UNVERIFIED`：缺少关键证据，当前无法作出结论。

## 输入输出契约

| 阶段 | 主要输入 | 主要输出 | 人工门禁 |
|---|---|---|---|
| Ontology / Propose | 原始业务材料、已有本体 | 候选变更集、来源、未决问题 | 逐项确认候选 |
| Ontology / Publish | 已确认的变更集 | `CONFIRMED` 精确版本引用 | 确认发布内容 |
| Verify / Define | 用户诉求、已确认本体 | REQ、原子 AC、基线动作 | 明确确认并冻结基线 |
| AC TDD / Execute | `baseline_ref`、单个 `ac_ref`、本体切片、工程代码 | 测试结果、测试与生产代码引用、AC 追溯 | 无新增业务语义 |
| Verify / Judge | 冻结基线、结构化证据、原始 Artifact | AC 裁决、REQ 汇总结论、证据缺口 | 必要时复核证据 |

各 Skill 的完整字段定义和示例位于对应目录的 `references/` 中。

## 设计原则与职责边界

### 业务语义必须有来源

业务本体候选必须能够回链原始材料。AI 可以提议，但不能把推断伪装成已经确认的业务事实。

### 验收承诺必须冻结

正式验证只针对经过用户确认的冻结基线。冻结后的业务命题不能被静默覆盖，新增诉求必须经过变更判断。

### 一次实现一个 AC

`dev-ac-tdd` 每次只消费一个指定 AC，避免把多个业务结论混入同一测试和实现过程。

### GREEN 不等于 PASS

GREEN 表示相关测试已经执行并通过。PASS 表示证据经过语义审查后，能够证明冻结 AC 的业务结论。两者不可互相替代。

### 缺少证据不等于失败

环境不可用、测试未运行或关键材料丢失时，结果应为 `UNVERIFIED`。只有证据完整且观察结果明确不符合 AC 时，才应判定为 `FAIL`。

### 三个 Skill 保持独立

```text
Business Ontology 定义业务含义
Dev Verify 定义并裁决交付承诺
Dev AC TDD 实现承诺并提交证据
```

任何 Skill 都不应越过职责边界，替其他阶段发明输入或提前作出结论。

## 项目结构

```text
semantic-delivery-kit/
├── README.md
├── README_EN.md
├── business-ontology/
│   ├── SKILL.md
│   ├── agents/
│   ├── evals/
│   ├── references/
│   └── scripts/
├── dev-verify/
│   ├── SKILL.md
│   ├── agents/
│   ├── evals/
│   └── references/
├── dev-ac-tdd/
│   ├── SKILL.md
│   ├── agents/
│   ├── evals/
│   └── references/
├── examples/
│   └── employee-transfer/
└── docs/
    └── semantic-delivery-proof-chain.md
```

三个 Skill 可以独立安装和调用，但只有在保持版本引用、基线引用和证据追溯关系时，才能形成完整的语义交付证明链。
