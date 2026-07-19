# Dev AC TDD 契约

## 准入输入

```yaml
tdd_request:
  baseline_ref: "BASELINE-001@1"
  baseline_status: "FROZEN"
  ac_ref: "AC-001"

  ontology_slice:
    refs:
      - ref: "organization@1.0.0#objects.Employee"
        kind: "OBJECT_TYPE"
      - ref: "organization@1.0.0#objects.Department"
        kind: "OBJECT_TYPE"
      - ref: "organization@1.0.0#links.Employee.belongsToDepartment"
        kind: "LINK_TYPE"

  acceptance_criterion:
    id: "AC-001"
    participants: {}
    preconditions: []
    action:
      id: "actions.TransferEmployee"
      description: "将员工调入目标部门"
    expected_outcome: {}
```

`baseline_ref` 必须指向 `FROZEN` 基线。一次请求只允许一个 `ac_ref`。正式 `ontology_slice` 只接受 `business-ontology` 输出的已确认精确版本条目，不要求重复发明新的状态字段。

## 缺少本体

```yaml
ontology_input_required:
  ac_ref: "AC-001"
  missing_or_ambiguous_terms: ["兼职部门"]
  required_next_step: "使用 business-ontology 补齐并确认精确版本本体引用。"
```

不得自行创建本体 ID 或继续实现依赖该语义的代码。

## 缺少冻结 AC

```yaml
frozen_ac_required:
  supplied_baseline_ref: "BASELINE-001@1"
  reason: "基线为 DRAFT，或未指定可执行 AC。"
  required_next_step: "使用 dev-verify 定义并冻结验收基线。"
```

## AC 与测试追溯

这是执行和交接所需的最小追溯信息，不要求保存完整开发过程。

```yaml
ac_test_trace:
  baseline_ref: "BASELINE-001@1"
  ac_ref: "AC-001"

  participants:
    employee:
      ontology_ref: "organization@1.0.0#objects.Employee"
      test_binding: "employeeID"
    destination_department:
      ontology_ref: "organization@1.0.0#objects.Department"
      test_binding: "destinationDepartmentID"

  preconditions: []

  action:
    action_ref: "BASELINE-001@1#actions.TransferEmployee"
    code_symbol: "organization.EmployeeService.TransferEmployee"
    test_call: "service.TransferEmployee(ctx, employeeID, destinationDepartmentID)"

  expected_outcomes:
    - ontology_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      test_assertion: "got.DepartmentID == destinationDepartmentID"
```

`code_symbol` 是工程实现位置，不是本体或基线条目。

## 测试值来源

```yaml
test_values:
  employee_id:
    value: "EMP-001"
    source: "GENERATED_TEST_INSTANCE"
  destination_department_id:
    value: "DEP-NEW"
    source: "GENERATED_TEST_INSTANCE"
  destination_department_status:
    value: "ACTIVE"
    source_ref: "organization@1.0.0#values.DepartmentStatus.ACTIVE"
```

只有不改变业务含义的实例值可以生成。会影响允许条件或预期结果的值必须来自 AC 或已确认本体。

## 最终 TDD 证据

证据格式与 `dev-verify` 对齐。测试报告必须能回链最终测试代码、执行命令和结果；单独一句 `Tests passed` 不足以证明 AC。

```yaml
evidence:
  id: "EVD-TDD-001"
  baseline_ref: "BASELINE-001@1"
  ac_ref: "AC-001"

  observed_preconditions: []

  executed_action:
    action_ref: "BASELINE-001@1#actions.TransferEmployee"
    artifact_ref: "ART-TDD-TEST"

  observed_outcomes:
    relations:
      - relation_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
        subject_observation_ref: "employee"
        observed_target_ref: "destination_department"
        artifact_ref: "ART-TDD-TEST"

  artifacts:
    - id: "ART-TDD-TEST"
      type: "test_report"
      test_ref: "organization/employee_service_test.go#TestTransferEmployeeChangesDepartment"
      command: "go test ./organization -run '^TestTransferEmployeeChangesDepartment$'"
      exit_code: 0
      result: "passed"
      production_code_refs:
        - "organization/employee_service.go#EmployeeService.TransferEmployee"
```

`test_report` 是最终测试证据摘要，不包含完整 RED/GREEN 历史。Verify 应读取测试引用和关键生产代码路径，确认测试语义确实覆盖 AC。

## Agent-run checks

```md
### Agent-run checks

- `go test ./organization -run '^TestTransferEmployeeChangesDepartment$'`: passed
- `go test ./organization`: passed
```

未运行的检查必须写明原因，不得写成通过。

## 完成输出

```yaml
tdd_delivery:
  baseline_ref: "BASELINE-001@1"
  ac_ref: "AC-001"
  evidence_ref: "EVD-TDD-001"
  implemented_code_refs:
    - "organization/employee_service.go#EmployeeService.TransferEmployee"
  test_code_refs:
    - "organization/employee_service_test.go#TestTransferEmployeeChangesDepartment"
  tested_scope: "SERVICE_BEHAVIOR"
  unverified_boundaries:
    - "HTTP API"
```

该输出表示已完成实现并准备证据，不表示 AC 已由 Verify 裁决为 `PASS`。
