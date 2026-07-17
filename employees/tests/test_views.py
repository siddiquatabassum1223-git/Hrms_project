from django.test import TestCase
from django.urls import reverse

from employees.factories import EmployeeFactory


class EmployeeViewTest(TestCase):

    def setUp(self):
        self.employee = EmployeeFactory()

    def test_employee_created(self):
        self.assertEqual(self.employee.role, "EMPLOYEE")