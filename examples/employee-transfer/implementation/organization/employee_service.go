package organization

import "context"

type Employee struct {
	ID           string
	DepartmentID string
}

func (e *Employee) TransferTo(destinationDepartmentID string) {
	e.DepartmentID = destinationDepartmentID
}

type EmployeeRepository interface {
	FindByID(ctx context.Context, employeeID string) (*Employee, error)
	Save(ctx context.Context, employee *Employee) error
}

type EmployeeService struct {
	employees EmployeeRepository
}

func NewEmployeeService(employees EmployeeRepository) *EmployeeService {
	return &EmployeeService{employees: employees}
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

func (s *EmployeeService) GetEmployee(ctx context.Context, employeeID string) (*Employee, error) {
	return s.employees.FindByID(ctx, employeeID)
}
