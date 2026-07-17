"""
Module 2 required file: test_forms.py

This project exposes data validation through DRF serializers rather than
classic Django Forms, so this file exercises serializer-level validation
(the functional equivalent of "form" validation) to keep the required
project structure intact.
"""
from django.test import TestCase

from employees.factories import DepartmentFactory
from employees.serializers import DepartmentSerializer, EmployeeSerializer


class DepartmentSerializerValidationTests(TestCase):
    def test_valid_department_data(self):
        serializer = DepartmentSerializer(data={"name": "Quality Assurance", "code": "QA1"})
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_missing_name_invalid(self):
        serializer = DepartmentSerializer(data={"code": "QA2"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_duplicate_code_invalid(self):
        DepartmentFactory(name="Existing Dept", code="EXD")
        serializer = DepartmentSerializer(data={"name": "New Dept", "code": "EXD"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)


class EmployeeSerializerValidationTests(TestCase):
    def setUp(self):
        self.department = DepartmentFactory(name="QA Team", code="QAT")

    def valid_payload(self, **overrides):
        payload = {
            "employee_id": "EMPFORM1",
            "first_name": "Form",
            "last_name": "Test",
            "email": "form.test@company.com",
            "department": self.department.id,
            "role": "EMPLOYEE",
            "salary": "42000.00",
            "joining_date": "2024-02-01",
        }
        payload.update(overrides)
        return payload

    def test_valid_employee_payload(self):
        serializer = EmployeeSerializer(data=self.valid_payload())
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_invalid_email_format(self):
        serializer = EmployeeSerializer(data=self.valid_payload(email="not-an-email"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_negative_salary_invalid(self):
        serializer = EmployeeSerializer(data=self.valid_payload(salary="-10.00"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("salary", serializer.errors)

    def test_missing_department_invalid(self):
        payload = self.valid_payload()
        payload.pop("department")
        serializer = EmployeeSerializer(data=payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("department", serializer.errors)

    def test_invalid_role_choice(self):
        serializer = EmployeeSerializer(data=self.valid_payload(role="SUPERUSER"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("role", serializer.errors)
