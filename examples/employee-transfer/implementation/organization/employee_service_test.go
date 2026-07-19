package organization_test

import (
	"context"
	"fmt"
	"testing"

	"example.com/semantic-delivery-kit/employee-transfer/organization"
)

func TestTransferEmployeeChangesDepartment(t *testing.T) {
	ctx := context.Background()
	repository := newMemoryEmployeeRepository()
	service := organization.NewEmployeeService(repository)

	employeeID := "EMP-001"
	originalDepartmentID := "DEP-OLD"
	destinationDepartmentID := "DEP-NEW"
	repository.seed(organization.Employee{
		ID:           employeeID,
		DepartmentID: originalDepartmentID,
	})

	err := service.TransferEmployee(ctx, employeeID, destinationDepartmentID)
	if err != nil {
		t.Fatalf("transfer employee: %v", err)
	}

	got, err := service.GetEmployee(ctx, employeeID)
	if err != nil {
		t.Fatalf("get employee: %v", err)
	}
	if got.DepartmentID != destinationDepartmentID {
		t.Fatalf("expected destination department %q, got %q", destinationDepartmentID, got.DepartmentID)
	}
	if got.DepartmentID == originalDepartmentID {
		t.Fatalf("employee still belongs to original department %q", originalDepartmentID)
	}
}

type memoryEmployeeRepository struct {
	employees map[string]organization.Employee
}

func newMemoryEmployeeRepository() *memoryEmployeeRepository {
	return &memoryEmployeeRepository{employees: make(map[string]organization.Employee)}
}

func (r *memoryEmployeeRepository) seed(employee organization.Employee) {
	r.employees[employee.ID] = employee
}

func (r *memoryEmployeeRepository) FindByID(_ context.Context, employeeID string) (*organization.Employee, error) {
	employee, ok := r.employees[employeeID]
	if !ok {
		return nil, fmt.Errorf("employee %q not found", employeeID)
	}
	copy := employee
	return &copy, nil
}

func (r *memoryEmployeeRepository) Save(_ context.Context, employee *organization.Employee) error {
	r.employees[employee.ID] = *employee
	return nil
}
