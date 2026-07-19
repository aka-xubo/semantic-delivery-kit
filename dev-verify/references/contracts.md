# dev-verify 契约

## REQ

```yaml
id: "REQ-001"
description: "用户业务诉求"
sources:
  - type: "user_statement | jira | prd | bug_report | document"
    content: "原始内容或引用"
acceptance_criteria: ["AC-001"]
status: "UNVERIFIED | SATISFIED | PARTIALLY_SATISFIED | NOT_SATISFIED"
```

REQ 只表达业务诉求、来源和 AC 引用，不复制本体绑定。

## 本体切片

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

正式 AC 只允许引用 `CONFIRMED` 且带精确版本的本体条目。

## AC

```yaml
id: "AC-001"
description: "单一、可独立裁决的业务命题"

participants:
  employee:
    ontology_ref: "organization@1.0.0#objects.Employee"
  destination_department:
    ontology_ref: "organization@1.0.0#objects.Department"

preconditions: []

action:
  id: "actions.TransferEmployee"
  description: "将员工调入目标部门"

expected_outcome:
  relation_expectations:
    - relation_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      subject: "employee"
      operator: "eq"
      expected_target: "destination_department"

status: "UNVERIFIED | PASS | FAIL"
```

属性事实：

```yaml
preconditions:
  - subject: "task"
    property_ref: "approval@1.0.0#properties.ApprovalTask.executionStatus"
    operator: "eq | neq | in | not_in | gt | gte | lt | lte | contains"
    value_ref: "approval@1.0.0#values.ExecutionStatus.NOT_STARTED"

expected_outcome:
  facts:
    - subject: "task"
      property_ref: "approval@1.0.0#properties.ApprovalTask.status"
      operator: "eq"
      value_ref: "approval@1.0.0#values.ApprovalTaskStatus.WITHDRAWN"
```

否定型 AC：

```yaml
expected_outcome:
  action_result: "rejected"
  protected_facts: []
  protected_relations: []
```

Action ID 只在当前基线内稳定，不是本体引用。

## 本体缺口

```yaml
ontology_gaps:
  - term: "兼职部门"
    used_in: "AC-002"
    reason: "现有本体只有所属部门关系，无法确认兼职部门是否为不同关系。"
    requested_resolution: "ONTOLOGY_PROPOSE"
```

存在关键本体缺口时不得生成正式 AC。

## 基线

```yaml
baseline:
  id: "BASELINE-001"
  version: 1
  status: "DRAFT | FROZEN"
  confirmed_by: "user"
  confirmed_at: "2026-07-13T10:00:00+08:00"
  ontology_refs:
    - "organization@1.0.0#objects.Employee"
    - "organization@1.0.0#objects.Department"
    - "organization@1.0.0#links.Employee.belongsToDepartment"
  requirements: ["REQ-001"]
```

`DRAFT` 不得产生正式满足性结论。

## 证据包

```yaml
id: "EVD-001"
ac_ref: "AC-001"
baseline_ref: "BASELINE-001@1"

observed_preconditions: []

executed_action:
  action_ref: "BASELINE-001@1#actions.TransferEmployee"
  artifact_ref: "ART-001"

observed_outcomes:
  relations:
    - relation_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      subject_observation_ref: "OBS-EMPLOYEE"
      observed_target_ref: "OBS-DESTINATION-DEPARTMENT"
      artifact_ref: "ART-002"

artifacts:
  - id: "ART-001"
    type: "api_exchange | test_report | command_output | structured_data | log | code_reference"
    location: "evidence/path-or-reference"
```

结构化观察必须引用 Artifact。Artifact 证明材料存在，观察项负责把原始材料映射到本体事实。

## 裁决输出

```yaml
verification:
  baseline_ref: "BASELINE-001@1"
  acceptance_criteria:
    - ac_ref: "AC-001"
      status: "PASS | FAIL | UNVERIFIED"
      reason: "裁决理由"
      evidence_refs: ["EVD-001"]
      missing_evidence: []
  requirements:
    - req_ref: "REQ-001"
      status: "SATISFIED | PARTIALLY_SATISFIED | NOT_SATISFIED | UNVERIFIED"
      reason: "汇总理由"
```

## 变更记录

```yaml
change:
  id: "CHANGE-001"
  base_version: 1
  classification: "MODIFY_REQUIREMENT | EXTEND_REQUIREMENT | NEW_REQUIREMENT"
  source:
    type: "user_statement"
    content: "新诉求原文"
  proposed_changes:
    - description: "具体变化"
```
