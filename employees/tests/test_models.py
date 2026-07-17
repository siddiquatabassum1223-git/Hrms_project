from django.test import TestCase
from employees.models import Department, Employee
from employees.factories import EmployeeFactory, DepartmentFactory


class DepartmentModelTest(TestCase):

    def test_create_department(self):
        department = DepartmentFactory()

        self.assertIsNotNone(department.id)
        self.assertTrue(department.name)
        self.assertTrue(department.code)


class EmployeeModelTest(TestCase):

    def test_create_employee(self):
        employee = EmployeeFactory()

        self.assertIsNotNone(employee.id)
        self.assertEqual(employee.role, "EMPLOYEE")
        self.assertIsNotNone(employee.department)
        self.assertIsNotNone(employee.user)