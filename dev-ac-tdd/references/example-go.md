# Go 示例：员工调入目标部门

## 冻结 AC 摘要

```yaml
baseline_ref: "BASELINE-001@1"
ac_ref: "AC-001"

participants:
  employee:
    ontology_ref: "organization@1.0.0#objects.Employee"
  destination_department:
    ontology_ref: "organization@1.0.0#objects.Department"

action:
  id: "actions.TransferEmployee"
  description: "将员工调入目标部门"

expected_outcome:
  relation_expectations:
    - relation_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      subject: "employee"
      operator: "eq"
      expected_target: "destination_department"
```

## RED：先写行为测试

```go
package organization_test

import (
	"context"
	"testing"

	"example.com/project/organization"
)

func TestTransferEmployeeChangesDepartment(t *testing.T) {
	ctx := context.Background()
	service := newTestEmployeeService(t)

	employeeID := "EMP-001"
	oldDepartmentID := "DEP-OLD"
	destinationDepartmentID := "DEP-NEW"

	createEmployee(t, service, employeeID, oldDepartmentID)

	err := service.TransferEmployee(ctx, employeeID, destinationDepartmentID)
	if err != nil {
		t.Fatalf("transfer employee: %v", err)
	}

	got, err := service.GetEmployee(ctx, employeeID)
	if err != nil {
		t.Fatalf("get employee: %v", err)
	}

	if got.DepartmentID != destinationDepartmentID {
		t.Fatalf(
			"expected department %q, got %q",
			destinationDepartmentID,
			got.DepartmentID,
		)
	}
}
```

运行最小测试，确认它因 `TransferEmployee` 尚未实现或行为不符合 AC 而失败。

## GREEN：最小真实生产代码

```go
package organization

import "context"

type EmployeeService struct {
	employees EmployeeRepository
}

func (s *EmployeeService) TransferEmployee(
	ctx context.Context,
	employeeID string,
	destinationDepartmentID string,
) error {
	employee, err := s.employees.FindByID(ctx, employeeID)
	if err != nil {
		return err
	}

	employee.TransferTo(destinationDepartmentID)

	return s.employees.Save(ctx, employee)
}
```

这里的 `EmployeeService.TransferEmployee` 和 `Employee.TransferTo` 都是真实生产代码。测试基础设施如何提供 `EmployeeRepository` 由项目现有惯例决定，不是本 Skill 的固定架构要求。

## AC 追溯

```yaml
ac_test_trace:
  baseline_ref: "BASELINE-001@1"
  ac_ref: "AC-001"

  action:
    action_ref: "BASELINE-001@1#actions.TransferEmployee"
    code_symbol: "organization.EmployeeService.TransferEmployee"
    test_call: "service.TransferEmployee(ctx, employeeID, destinationDepartmentID)"

  expected_outcomes:
    - ontology_ref: "organization@1.0.0#links.Employee.belongsToDepartment"
      test_assertion: "got.DepartmentID == destinationDepartmentID"
```

具体 ID 是不改变业务含义的测试实例值，可以生成。若 AC 要求目标部门状态为 `ACTIVE`，测试必须使用 AC 或本体中的正式标准值；若 AC 没有该规则，不得自行增加失效部门校验。

## 最终检查

```md
### Agent-run checks

- `go test ./organization -run '^TestTransferEmployeeChangesDepartment$'`: passed
- `go test ./organization`: passed
```

最终证据提交给 `dev-verify`，由 Verify 结合测试结果与面向 AC 的语义审查作出裁决。
