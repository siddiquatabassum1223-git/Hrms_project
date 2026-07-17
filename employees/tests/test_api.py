from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from employees.models import Employee, Department


class EmployeeAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )

        self.client.login(
            username="admin",
            password="admin123"
        )

        self.department = Department.objects.create(
            name="IT",
            code="IT001"
        )

        self.employee = Employee.objects.create(
            employee_id="EMP001",
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            department=self.department,
            salary=50000,
            joining_date="2024-01-01"
        )

    def test_get_employee_list(self):
        response = self.client.get("/api/v1/employees/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_single_employee(self):
        response = self.client.get(
            f"/api/v1/employees/{self.employee.pk}/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_employee(self):
        data = {
            "employee_id": "EMP002",
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice@example.com",
            "department": self.department.pk,
            "salary": 45000,
            "joining_date": "2024-01-10"
        }

        response = self.client.post(
            "/api/v1/employees/",
            data,
            format="json"
        )

        self.assertIn(
            response.status_code,
            [status.HTTP_201_CREATED, status.HTTP_200_OK]
        )

    def test_update_employee(self):
        data = {
            "first_name": "Updated"
        }

        response = self.client.patch(
            f"/api/v1/employees/{self.employee.pk}/",
            data,
            format="json"
        )

        self.assertIn(
            response.status_code,
            [status.HTTP_200_OK, status.HTTP_202_ACCEPTED]
        )

    def test_delete_employee(self):
        response = self.client.delete(
            f"/api/v1/employees/{self.employee.pk}/"
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_204_NO_CONTENT,
                status.HTTP_200_OK
            ]
        )


class AuthenticationAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )

    def test_login(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {
                "username": "admin",
                "password": "admin123"
            },
            format="json"
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_200_OK,
                status.HTTP_201_CREATED
            ]
        )

    def test_invalid_login(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {
                "username": "admin",
                "password": "wrongpassword"
            },
            format="json"
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_400_BAD_REQUEST,
                status.HTTP_401_UNAUTHORIZED
            ]
        )


class DepartmentAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )

        self.client.login(
            username="admin",
            password="admin123"
        )

        self.department = Department.objects.create(
            name="Finance",
            code="FIN001"
        )

    def test_department_list(self):
        response = self.client.get("/api/v1/departments/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_create_department(self):
        response = self.client.post(
            "/api/v1/departments/",
            {
                "name": "HR",
                "code": "HR001"
            },
            format="json"
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_201_CREATED,
                status.HTTP_200_OK
            ]
        )