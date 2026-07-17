"""
Module 8: Fixtures & Test Data (Practical Task 6).

Usage:
    python manage.py generate_fixtures

Generates 10 Departments, 100 Employees (including 5 Managers), and their
linked Users, then dumps them to employees/fixtures/{departments,employees,users}.json
so they can be loaded with `python manage.py loaddata` in tests or CI.
"""
import io
import json

from django.contrib.auth.models import User
from django.core import serializers
from django.core.management.base import BaseCommand
from django.db import transaction

from employees.factories import DepartmentFactory, EmployeeFactory, ManagerFactory
from employees.models import Department, Employee


class Command(BaseCommand):
    help = "Generate fixture data: 10 departments, 100 employees, 5 managers."

    def add_arguments(self, parser):
        parser.add_argument("--departments", type=int, default=10)
        parser.add_argument("--employees", type=int, default=100)
        parser.add_argument("--managers", type=int, default=5)

    @transaction.atomic
    def handle(self, *args, **options):
        n_departments = options["departments"]
        n_employees = options["employees"]
        n_managers = options["managers"]

        departments = [DepartmentFactory() for _ in range(n_departments)]
        self.stdout.write(self.style.SUCCESS(f"Created {len(departments)} departments"))

        employees = []
        for i in range(n_employees - n_managers):
            employees.append(EmployeeFactory(department=departments[i % n_departments]))
        for i in range(n_managers):
            employees.append(ManagerFactory(department=departments[i % n_departments]))
        self.stdout.write(self.style.SUCCESS(
            f"Created {len(employees)} employees ({n_managers} managers)"
        ))

        fixtures_dir = "employees/fixtures"

        self._dump(Department.objects.all(), f"{fixtures_dir}/departments.json")
        self._dump(Employee.objects.all(), f"{fixtures_dir}/employees.json")
        self._dump(User.objects.all(), f"{fixtures_dir}/users.json")

        self.stdout.write(self.style.SUCCESS("Fixtures written to employees/fixtures/"))

    def _dump(self, queryset, path):
        data = serializers.serialize("json", queryset, indent=2)
        with open(path, "w") as f:
            f.write(data)
        self.stdout.write(f"  wrote {path} ({queryset.count()} records)")
