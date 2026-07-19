---
name: business-ontology
description: 从用户陈述、需求文档、业务制度、会议纪要、工单、网页、文件、现有系统或工程材料中解析并维护项目级业务本体，管理 Domain、Object Type、Property、Value Type、Link Type、来源、人工确认和不可变版本。用户要求“整理业务本体”“定义业务对象和关系”“更新领域模型”“根据文档生成本体草稿”“查找已有业务概念”“解决概念归属或重复定义”“为 dev-verify 补齐本体引用”时使用。本 Skill 只维护静态业务语义，不定义 Command、Query、AC、测试证据或工程绑定。
---

# Business Ontology

## 目标

维护人工确认、可追溯、可复用、可版本化的项目业务语言，只回答：业务中有什么，以及它们之间是什么关系。

V1 只包含：

- Domain
- Object Type
- Property
- Value Type
- Link Type
- Source、Status、Version、Human Confirmation

不得创建 Command、Action、Query、Function、Precondition、Postcondition、Expression、AC、测试证据、运行时实例或工程绑定。

## 模式识别

根据用户目标选择模式：

- `resolve`：只读查找已有概念，输出精确版本引用和本体切片。
- `propose`：从来源生成候选变更集，不发布。
- `publish`：消费人工逐项确认，校验并发布不可变版本。
- `evolve`：修改、迁移或废弃已有概念，先分析影响，再等待人工确认。

输入不明确时先检查项目现有 `ontology/manifest.yaml` 和用户提供的材料。只有模式会实质改变写入行为时才询问。

## Acquire 前置阶段

用户可以直接提供链接、文件、对话内容或系统材料。先识别载体，再复用适合的工具或 Skill 获取正文：

- 网页使用网页正文提取能力。
- PDF、Word、飞书、Jira、图片分别使用对应能力。
- 本地文本直接读取，代码仓库优先使用 `rg`。

本 Skill 负责路由、接收内容、建立 Source Record 和执行语义解析；不要自行重写网页爬虫、PDF 解析器、办公文档解析器或外部系统客户端。

获取失败时记录 `UNAVAILABLE` 和原因。不得根据 URL、标题、摘要、文件名或未读取的附件猜测正文。

## 核心工作流

### 1. 读取项目本体

定位 `ontology/manifest.yaml`、各 Domain 草稿和发布版本。不存在项目本体时，先在 `propose` 模式生成初始化草稿，不直接发布。

### 2. 提取原子候选

从来源中识别 Object Type、Property、Value Type 和 Link Type。每个候选必须有清晰定义和 `source_refs`。

工程材料只能用于发现候选或冲突，不能单独确认目标业务语义。

### 3. 查重与消歧

在所有 Domain 中搜索 ID、名称、别名和近义概念。区分：

- 可直接复用。
- 同名但语义不同。
- 可扩展已有概念。
- 确实需要新建。

不要因为概念出现在当前需求中就归入当前 Domain，也不要因为被多处引用就创建 `common` 或 `core`。

### 4. 判断 Domain 归属

完整执行 [domain-assignment.md](references/domain-assignment.md) 的归属门禁。归属不明确时保持 `UNRESOLVED`，提出一个最关键的问题，不发布条目。

### 5. 生成变更集

按照 [contracts.md](references/contracts.md) 输出可逐项确认的变更集，明确新增、修改、废弃、来源、归属依据、冲突和未决项。

### 6. 人工确认

AI 可以生成 `CANDIDATE`，但只有人可以：

- 将 `CANDIDATE` 发布为 `CONFIRMED`。
- 将 `CONFIRMED` 改为 `DEPRECATED`。
- 改变已发布条目的实质语义。

必须让人看到每项确切变化。笼统的“确认文档”不能替代对结构化变更集的确认。允许部分接受、部分拒绝。

### 7. 发布与版本

草稿可修改，发布版本不可变。冻结引用必须采用：

```text
domain@version#item-id
```

已发布 ID 永不改变原有含义。实质语义变化时创建新 ID，并通过 `replaced_by` 提供迁移建议。

发布前完整读取 [ontology-schema.md](references/ontology-schema.md)，并运行：

```bash
python3 scripts/validate_ontology.py <ontology-file-or-root>
```

## 与 Dev Verify 的接口

向 `dev-verify` 输出当前任务需要的 `CONFIRMED` 本体切片，只包含精确版本的 Object Type、Property、Value Type 和 Link Type 引用。

Verify 遇到缺失或歧义概念时，应返回本体缺口。本 Skill 负责提议和发布本体；不得替 Verify 定义行为、AC 或裁决结果。

## 输出要求

- `resolve`：matches、missing、ambiguous、ontology_slice。
- `propose`：change_set、domain_assignment、source_trace、open_questions。
- `publish`：published_versions、accepted_changes、rejected_changes、remaining_questions。
- `evolve`：impact_analysis、deprecated_refs、replacement_refs。

具体格式见 [contracts.md](references/contracts.md)。

始终区分来源、AI 候选和人工确认后的正式本体。不得把合理推断伪装成已确认业务事实。
