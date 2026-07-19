# 业务本体 Skill 契约

## Source Record

```yaml
id: "SRC-001"
type: "USER_STATEMENT | BUSINESS_DOCUMENT | MEETING_NOTE | ISSUE | WEB_DOCUMENT | SYSTEM_OBSERVATION | CODE | API | DATABASE"
locator: "可复核位置"
title: "可选标题"
summary: "来源内容摘要，不添加来源未表达的结论"
retrieved_at: "2026-07-13T10:00:00+08:00"
content_ref: "可选的标准化正文位置"
status: "AVAILABLE | UNAVAILABLE"
```

## Resolve 输出

```yaml
matches:
  - term: "员工"
    ref: "organization@1.0.0#objects.Employee"
    match_type: "EXACT | ALIAS | SEMANTIC"
missing: []
ambiguous: []
ontology_slice:
  refs:
    - ref: "organization@1.0.0#objects.Employee"
      kind: "OBJECT_TYPE"
      label: "员工"
```

只允许 `CONFIRMED` 条目进入正式 ontology_slice。

## Propose 输出

```yaml
change_set:
  id: "OCS-20260713-001"
  status: "PENDING_CONFIRMATION"
  source_refs: ["SRC-001"]
  changes:
    - operation: "ADD"
      ref: "organization#objects.Department"
      item_status: "CANDIDATE"
      definition: "承担组织职责的组织单元。"
      source_refs: ["SRC-001"]

domain_assignment:
  - ref: "organization#objects.Department"
    proposed_domain: "organization"
    status: "PROPOSED"
    reasons:
      - "部门生命周期由组织管理域维护。"

source_trace:
  - item_ref: "organization#objects.Department"
    source_ref: "SRC-001"
    support: "DIRECT"

open_questions: []
```

## 人工决策输入

```yaml
change_set_ref: "OCS-20260713-001"
decisions:
  - ref: "organization#objects.Department"
    decision: "ACCEPT | REJECT"
    reason: "可选说明"
confirmed_by: "user"
confirmed_at: "2026-07-13T10:30:00+08:00"
```

没有此类明确逐项决策，不得进入 Publish。

## Publish 输出

```yaml
published_versions:
  - domain: "organization"
    version: "1.0.0"
    path: "ontology/organization/releases/1.0.0.yaml"
accepted_changes:
  - "organization@1.0.0#objects.Department"
rejected_changes: []
remaining_questions: []
```

## Evolve 输出

```yaml
impact_analysis:
  changed_ref: "organization@1.0.0#objects.Department"
  consumers:
    - "approval@1.0.0#links.ApprovalTask.belongsToDepartment"
deprecated_refs: []
replacement_refs: []
```

## Dev Verify 本体切片

```yaml
ontology_slice:
  refs:
    - ref: "organization@1.0.0#objects.Employee"
      kind: "OBJECT_TYPE"
      label: "员工"
    - ref: "organization@1.0.0#objects.Department"
      kind: "OBJECT_TYPE"
      label: "部门"
    - ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      kind: "LINK_TYPE"
      label: "员工属于部门"
  unresolved_terms: []
```

本体切片不包含 Action、Actor、AC、测试数据或工程实现。
