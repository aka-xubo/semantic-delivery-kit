# 员工调入部门示例

## 已确认本体切片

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
```

本体只定义员工、部门和所属关系，不定义“调入”行为。

## REQ

```yaml
id: "REQ-001"
description: "支持将员工调入目标部门。"
sources:
  - type: "user_statement"
    content: "支持将员工调入目标部门。"
acceptance_criteria: ["AC-001"]
status: "UNVERIFIED"
```

## AC-001 主成功路径

```yaml
id: "AC-001"
description: "将员工调入目标部门后，员工的所属部门为目标部门。"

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

status: "UNVERIFIED"
```

`actions.TransferEmployee` 属于当前验收基线，不是本体条目。

## 待确认项

以下内容不能由原始诉求直接推出：

- 失效部门是否允许接收员工。
- 员工能否调入当前已经所属的部门。
- 谁拥有调动权限。
- 是否必须保留调动历史。

它们只能先作为待确认项，不能自动加入 AC 或本体。

## 证据不足示例

若只有“员工调动接口测试通过”，却没有调动后所属部门关系的可复核观察，则 `AC-001` 应为 `UNVERIFIED`，不是 `PASS`。
