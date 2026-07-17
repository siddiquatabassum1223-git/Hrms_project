# HRMS Automated Testing Platform

A complete automated testing suite for the HRMS (Human Resource Management
System) project — built for QA sign-off before every release. Covers
Authentication APIs, Employee CRUD, Department Management, File Uploads,
Reports, and JWT Authentication, per Modules 1–12 of the QA training plan.

## Project Structure

```
hrms_testing_platform/
├── manage.py
├── requirements.txt
├── pytest.ini
├── .coveragerc
├── run_tests.sh                  # one-shot QA run: tests + coverage + report
├── company_portal/               # Django project (settings, urls, wsgi)
│   ├── settings.py               # DRF + SimpleJWT + logging config
│   └── urls.py
├── employees/                    # main app
│   ├── models.py                 # Employee, Department (custom manager/queryset)
│   ├── serializers.py
│   ├── views.py                  # auth, employee, department, profile, dashboard, reports
│   ├── permissions.py            # IsAdmin / IsAdminOrHR / IsOwnerOrAdminHR
│   ├── services.py                # Email / PDF / QR / Upload / Payroll API wrappers
│   ├── factories.py              # factory_boy factories for test data
│   ├── urls.py
│   ├── management/commands/generate_fixtures.py
│   ├── fixtures/
│   │   ├── departments.json      # 10 departments
│   │   ├── employees.json        # 100 employees (5 are MANAGER role)
│   │   └── users.json            # 100 linked auth users
│   └── tests/
│       ├── test_models.py        # Module 2 & 3: model + ORM tests
│       ├── test_forms.py         # Module 2: serializer/form validation
│       ├── test_views.py         # Module 5: authentication tests
│       ├── test_api.py           # Module 4: full API test suite
│       ├── test_permissions.py   # Module 6: Admin/HR/Employee permission matrix
│       ├── test_services.py      # Module 7: mocked external services
│       └── test_performance.py   # Module 11: response time / queries / memory
├── reports/
│   ├── generate_report.py        # builds testing_report.md from coverage+perf JSON
│   ├── coverage/                 # coverage.html / coverage.json output
│   └── performance_report.json   # written by test_performance.py runs
└── logs/
    ├── application.log
    ├── error.log
    └── test.log
```

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

## Loading fixtures (Module 8)

Fixtures are already generated (10 departments, 100 employees incl. 5
managers, 100 users). Load them with:

```bash
python manage.py loaddata employees/fixtures/departments.json
python manage.py loaddata employees/fixtures/users.json
python manage.py loaddata employees/fixtures/employees.json
```

To regenerate fresh randomized fixtures instead:

```bash
python manage.py generate_fixtures --departments 10 --employees 100 --managers 5
```

## Running the full QA suite (Module 10 & 12)

```bash
./run_tests.sh
```

This will:
1. Run `manage.py check` as a smoke test.
2. Run the entire test suite (`employees/tests/`) under `coverage run`.
3. Produce `coverage report`, `coverage html` (in `reports/coverage/htmlcov`),
   and `coverage json`.
4. Generate `reports/testing_report.md` — the consolidated report with
   pass/fail summary, coverage %, and performance results.

Minimum coverage target is **85%**, enforced via `fail_under = 85` in
`.coveragerc`.

### Running subsets

```bash
python manage.py test employees.tests.test_models          # Module 2 & 3
python manage.py test employees.tests.test_api              # Module 4
python manage.py test employees.tests.test_views            # Module 5 (auth)
python manage.py test employees.tests.test_permissions      # Module 6
python manage.py test employees.tests.test_services         # Module 7 (mocks)
python manage.py test employees.tests.test_performance       # Module 11
```

Or via pytest:

```bash
pytest employees/tests/ -v
pytest --cov=employees --cov-report=term-missing
```

## Testing pyramid this suite follows

```
        API / Integration Tests   (test_api.py, test_views.py, test_permissions.py)
                 ▲
        Service / Mock Tests      (test_services.py)
                 ▲
        Unit Tests                (test_models.py, test_forms.py)
```

## Notes

- Auth uses `djangorestframework-simplejwt`; tests cover valid login, invalid
  credentials, refresh, logout/blacklist, expired/invalid/missing tokens,
  change password, and forgot password (email sending is mocked).
- Permission model: **Admin** = full CRUD; **HR** = full access except
  delete; **Employee** = can view/edit only their own profile.
- External services (`send_mail`, PDF generation via `reportlab`, QR codes
  via `qrcode`, file storage, and a fictitious external Payroll API via
  `requests`) are all wrapped in `employees/services.py` and mocked with
  `unittest.mock.patch` in `test_services.py`, verifying call counts,
  parameters, and exception propagation.
- Logging is split into `application.log`, `error.log`, and `test.log`
  under `logs/` per Module 9.
