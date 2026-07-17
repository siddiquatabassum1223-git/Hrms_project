from typing import Any, cast

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APITestCase, APIClient

from employees.factories import DepartmentFactory, EmployeeFactory


def make_user_with_role(role, username):
    user = User.objects.create_user(
        username=username,
        password="TestPass123!",
        email=f"{username}@company.com",
    )

    profile = EmployeeFactory(
        user=user,
        role=role,
        department=DepartmentFactory(),
    )

    return user, profile


class PermissionTestSuite(APITestCase):

    def setUp(self):
        self.client = cast(APIClient, self.client)

        self.department = DepartmentFactory(
            name="PermsDept",
            code="PRM",
        )

        self.admin, self.admin_profile = make_user_with_role(
            "ADMIN",
            "perm_admin",
        )

        self.hr, self.hr_profile = make_user_with_role(
            "HR",
            "perm_hr",
        )

        self.employee, self.employee_profile = make_user_with_role(
            "EMPLOYEE",
            "perm_emp",
        )

        self.other_employee, self.other_profile = make_user_with_role(
            "EMPLOYEE",
            "perm_emp2",
        )

from typing import Any, cast
from rest_framework.response import Response
from rest_framework.test import APIClient


def _auth(self, user):
    client = cast(APIClient, self.client)

    response = cast(
        Response,
        client.post(
            "/api/v1/auth/login/",
            {
                "username": user.username,
                "password": "TestPass123!",
            },
            format="json",
        ),
    )

    self.assertEqual(response.status_code, status.HTTP_200_OK)

    data = cast(dict[str, Any], response.data)
    token = data["access"]

    client.credentials(  # type: ignore[attr-defined]
        HTTP_AUTHORIZATION=f"Bearer {token}"
    )

    def test_admin_has_full_access_crud(self):
        self._auth(self.admin)

        payload = {
            "employee_id": "EMPADM01",
            "first_name": "Full",
            "last_name": "Access",
            "email": "full.access@company.com",
            "department": self.department.id,
            "role": "EMPLOYEE",
            "salary": "50000",
            "joining_date": "2024-01-01",
        }

        response = cast(
            Response,
            self.client.post(
                "/api/v1/employees/",
                payload,
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        emp_id = cast(dict[str, Any], response.data)["id"]

        response = cast(
            Response,
            self.client.get(
                f"/api/v1/employees/{emp_id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = cast(
            Response,
            self.client.patch(
                f"/api/v1/employees/{emp_id}/",
                {"salary": "60000"},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = cast(
            Response,
            self.client.delete(
                f"/api/v1/employees/{emp_id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_admin_can_delete_department(self):
        self._auth(self.admin)

        dept = DepartmentFactory()

        response = cast(
            Response,
            self.client.delete(
                f"/api/v1/departments/{dept.id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_hr_cannot_delete_employee(self):
        self._auth(self.hr)

        target = EmployeeFactory(
            department=self.department,
        )

        response = cast(
            Response,
            self.client.delete(
                f"/api/v1/employees/{target.id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_hr_cannot_delete_department(self):
        self._auth(self.hr)

        dept = DepartmentFactory()

        response = cast(
            Response,
            self.client.delete(
                f"/api/v1/departments/{dept.id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_hr_can_update_employee(self):
        self._auth(self.hr)

        target = EmployeeFactory(
            department=self.department,
            salary=20000,
        )

        response = cast(
            Response,
            self.client.patch(
                f"/api/v1/employees/{target.id}/",
                {"salary": "25000"},
                format="json",
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_employee_can_view_own_profile(self):
        self._auth(self.employee)

        response = cast(
            Response,
            self.client.get(
                f"/api/v1/employees/{self.employee_profile.id}/"
            ),
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(
            cast(dict[str, Any], response.data)["id"],
            self.employee_profile.id,
        )

    def test_employee_cannot_view_others_profile(self):
        self._auth(self.employee)

        response = cast(
            Response,
            self.client.get(
                f"/api/v1/employees/{self.other_profile.id}/"
            ),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_employee_list_only_shows_own_record(self):
        self._auth(self.employee)

        response = cast(
            Response,
            self.client.get("/api/v1/employees/")
        )

        data = cast(Any, response.data)

        if isinstance(data, dict):
            data = data.get("results", [])

        ids = [row["id"] for row in data]

        self.assertEqual(
            ids,
            [self.employee_profile.id],
        )

    def test_employee_cannot_create_employee(self):
        self._auth(self.employee)

        payload = {
            "employee_id": "EMPX001",
            "first_name": "No",
            "last_name": "Access",
            "email": "no.access@company.com",
            "department": self.department.id,
            "role": "EMPLOYEE",
            "salary": "10000",
            "joining_date": "2024-01-01",
        }

        response = cast(
            Response,
            self.client.post(
                "/api/v1/employees/",
                payload,
                format="json",
            ),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )