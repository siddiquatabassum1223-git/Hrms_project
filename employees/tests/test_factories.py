from django.test import TestCase

from employees.factories import (
    DepartmentFactory,
    EmployeeFactory,
    UserFactory,
)


class FactoryTests(TestCase):

    def test_department_factory(self):
        department = DepartmentFactory()
        self.assertIsNotNone(department.id)

    def test_user_factory(self):
        user = UserFactory()
        self.assertTrue(user.check_password("TestPass123!"))

    def test_employee_factory(self):
        employee = EmployeeFactory()
        self.assertEqual(employee.role, "EMPLOYEE")
        self.assertIsNotNone(employee.department)
        self.assertIsNotNone(employee.user)