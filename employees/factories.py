"""
Factory Boy factories used across the test suite and for fixture generation.
"""

from decimal import Decimal
import random

import factory
from django.contrib.auth.models import User
from factory.django import DjangoModelFactory

from .models import Department, Employee


class DepartmentFactory(DjangoModelFactory):
    class Meta:
        model = Department
        django_get_or_create = ("code",)

    name = factory.Sequence(lambda n: f"Department {n}")
    code = factory.Sequence(lambda n: f"DPT{n:03d}")


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("username",)

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@company.com")

    password = factory.PostGenerationMethodCall(
        "set_password",
        "TestPass123!"
    )


class EmployeeFactory(DjangoModelFactory):
    class Meta:
        model = Employee

    employee_id = factory.Sequence(lambda n: f"EMP{n:05d}")

    user = factory.SubFactory(UserFactory)

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")

    email = factory.LazyAttribute(
        lambda obj: f"{obj.first_name}.{obj.last_name}@company.com".lower()
    )

    department = factory.SubFactory(DepartmentFactory)

    role = "EMPLOYEE"

    salary = factory.LazyFunction(
        lambda: Decimal(f"{random.randint(10000, 999999)}.00")
    )

    joining_date = factory.Faker(
        "date_between",
        start_date="-5y",
        end_date="today",
    )

    is_active = True


class ManagerFactory(EmployeeFactory):
    role = "MANAGER"