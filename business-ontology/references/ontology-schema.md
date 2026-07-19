# 业务本体 V1 Schema

## 目录

1. 基本原则
2. Manifest
3. Domain 文件
4. Value Type
5. Object Type 与 Property
6. Link Type
7. 引用和版本
8. 完整示例

## 1. 基本原则

V1 只描述静态业务语义：Domain、Object Type、Property、Value Type 和 Link Type。

基础类型由描述语言内置，不属于任何 Domain：`String`、`Boolean`、`Integer`、`Decimal`、`Date`、`DateTime`、`Duration`。

条目状态只允许：`CANDIDATE`、`CONFIRMED`、`DEPRECATED`。`UNRESOLVED` 是工作流状态，不得写成正式条目。

## 2. Manifest

```yaml
schema_version: "1.0"

domains:
  organization:
    name: "组织管理"
    description: "定义员工、部门及组织关系。"
    path: "organization"
    latest: "1.0.0"
    owner: "OrganizationDomain"
    status: "CONFIRMED"
```

不设置 `common` 或 `core`。每个 Domain 记录自己的语义边界和维护责任。

## 3. Domain 文件

```yaml
schema_version: "1.0"

ontology:
  id: "organization"
  name: "组织管理本体"
  description: "定义员工、部门及组织关系。"
  version: "1.0.0"
  status: "CONFIRMED"

  imports: {}

  sources:
    - id: "SRC-001"
      type: "USER_CONFIRMATION"
      locator: "conversation:2026-07-13"
      summary: "员工归属于部门。"
      status: "AVAILABLE"

  confirmation:
    confirmed_by: "user"
    confirmed_at: "2026-07-13T10:00:00+08:00"

value_types: {}
object_types: {}
link_types: {}
```

草稿允许 `ontology.status: CANDIDATE`，且可以没有 confirmation。正式发布版本必须是 `CONFIRMED` 并包含人工确认记录。

跨 Domain 引用必须声明精确版本：

```yaml
imports:
  identity:
    ontology: "identity"
    version: "1.2.0"
```

## 4. Value Type

支持三种业务值：

- `SCALAR`：基于单一基础类型。
- `ENUM`：有限标准值集合。
- `STRUCT`：无独立业务身份的复合值。

```yaml
value_types:
  EmployeeId:
    id: "value-types.EmployeeId"
    label: "员工标识"
    kind: "SCALAR"
    base_type: "String"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]

  EmployeeStatus:
    id: "value-types.EmployeeStatus"
    label: "员工状态"
    kind: "ENUM"
    base_type: "String"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]
    values:
      ACTIVE:
        id: "values.EmployeeStatus.ACTIVE"
        label: "在职"
        status: "CONFIRMED"
        source_refs: ["SRC-001"]

  Address:
    id: "value-types.Address"
    label: "地址"
    kind: "STRUCT"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]
    fields:
      city:
        base_type: "String"
        required: true
      detail:
        base_type: "String"
        required: true
```

## 5. Object Type 与 Property

Object Type 必须具有独立业务身份和生命周期，并声明不可变身份属性。

```yaml
object_types:
  Employee:
    id: "objects.Employee"
    label: "员工"
    description: "在组织中任职的人员。"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]

    identity:
      property_ref: "properties.Employee.id"

    properties:
      id:
        id: "properties.Employee.id"
        label: "员工标识"
        value_type_ref: "value-types.EmployeeId"
        cardinality: "ONE"
        required: true
        mutable: false
        status: "CONFIRMED"
        source_refs: ["SRC-001"]
```

Property 基数允许：`ZERO_OR_ONE`、`ONE`、`ZERO_OR_MANY`、`ONE_OR_MANY`。

## 6. Link Type

Link Type 两端必须为 Object Type，正反方向属于同一条关系。

```yaml
link_types:
  EmployeeBelongsToDepartment:
    id: "links.Employee.belongsToDepartment"
    label: "员工属于部门"
    inverse_label: "部门包含员工"
    description: "表示员工当前所属部门。"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]

    from:
      object_type_ref: "objects.Employee"
      role: "employee"

    to:
      object_type_ref: "objects.Department"
      role: "department"

    cardinality:
      from_to: "ONE"
      to_from: "ZERO_OR_MANY"
```

Link 不携带属性。具有自身属性、独立生命周期或需要单独引用的关系，应升级为 Object Type。

## 7. 引用和版本

Domain 文件内本地引用：

```text
objects.Employee
properties.Employee.id
value-types.EmployeeId
links.Employee.belongsToDepartment
```

跨 Domain 文件内引用：

```text
identity#objects.User
```

冻结或对外输出使用完整引用：

```text
identity@1.2.0#objects.User
organization@1.0.0#links.Employee.belongsToDepartment
```

发布版本不可变。显示名称可以调整；实质语义变化必须创建新 ID。

## 8. 完整示例

```yaml
schema_version: "1.0"

ontology:
  id: "organization"
  name: "组织管理本体"
  description: "定义员工、部门及组织关系。"
  version: "1.0.0"
  status: "CONFIRMED"
  imports: {}
  sources:
    - id: "SRC-001"
      type: "USER_CONFIRMATION"
      locator: "conversation:2026-07-13"
      summary: "员工归属于部门。"
      status: "AVAILABLE"
  confirmation:
    confirmed_by: "user"
    confirmed_at: "2026-07-13T10:00:00+08:00"

value_types:
  EmployeeId:
    id: "value-types.EmployeeId"
    label: "员工标识"
    kind: "SCALAR"
    base_type: "String"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]

  DepartmentId:
    id: "value-types.DepartmentId"
    label: "部门标识"
    kind: "SCALAR"
    base_type: "String"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]

object_types:
  Employee:
    id: "objects.Employee"
    label: "员工"
    description: "在组织中任职的人员。"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]
    identity:
      property_ref: "properties.Employee.id"
    properties:
      id:
        id: "properties.Employee.id"
        label: "员工标识"
        value_type_ref: "value-types.EmployeeId"
        cardinality: "ONE"
        required: true
        mutable: false
        status: "CONFIRMED"
        source_refs: ["SRC-001"]

  Department:
    id: "objects.Department"
    label: "部门"
    description: "承担组织职责的组织单元。"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]
    identity:
      property_ref: "properties.Department.id"
    properties:
      id:
        id: "properties.Department.id"
        label: "部门标识"
        value_type_ref: "value-types.DepartmentId"
        cardinality: "ONE"
        required: true
        mutable: false
        status: "CONFIRMED"
        source_refs: ["SRC-001"]

link_types:
  EmployeeBelongsToDepartment:
    id: "links.Employee.belongsToDepartment"
    label: "员工属于部门"
    inverse_label: "部门包含员工"
    description: "表示员工当前所属部门。"
    status: "CONFIRMED"
    source_refs: ["SRC-001"]
    from:
      object_type_ref: "objects.Employee"
      role: "employee"
    to:
      object_type_ref: "objects.Department"
      role: "department"
    cardinality:
      from_to: "ONE"
      to_from: "ZERO_OR_MANY"
```
