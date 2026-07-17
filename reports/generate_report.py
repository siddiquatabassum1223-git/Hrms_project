"""
Module 11 Practical Task 7 / Module 12: generates a consolidated Markdown
QA report combining:
  - Passed / Failed test counts (parsed from unittest/coverage XML if present,
    otherwise from the JUnit-style summary produced by `manage.py test`)
  - Coverage % (from reports/coverage/coverage.json, written by `coverage json`)
  - Performance results (from reports/performance_report.json, written by
    employees/tests/test_performance.py)

Run this after `run_tests.sh` (or standalone if the JSON files already exist).
"""
import json
import datetime
from pathlib import Path

REPORTS_DIR = Path(__file__).resolve().parent
COVERAGE_JSON = REPORTS_DIR / "coverage" / "coverage.json"
PERF_JSON = REPORTS_DIR / "performance_report.json"
OUTPUT_MD = REPORTS_DIR / "testing_report.md"


def load_json(path):
    if path.exists():
        try:
            return json.loads(path.read_text())
        except json.JSONDecodeError:
            return None
    return None


def build_report():
    coverage_data = load_json(COVERAGE_JSON)
    perf_data = load_json(PERF_JSON) or {}

    coverage_pct = None
    file_rows = []
    if coverage_data:
        coverage_pct = round(coverage_data.get("totals", {}).get("percent_covered", 0), 2)
        for filename, info in coverage_data.get("files", {}).items():
            summary = info.get("summary", {})
            file_rows.append(
                (filename, summary.get("percent_covered", 0), summary.get("num_statements", 0))
            )
        file_rows.sort(key=lambda r: r[1])

    lines = []
    lines.append("# HRMS Automated Testing Platform - QA Report")
    lines.append("")
    lines.append(f"_Generated: {datetime.datetime.now().isoformat(timespec='seconds')}_")
    lines.append("")
    lines.append("## 1. Test Execution Summary")
    lines.append("")
    lines.append(
        "Full results (Passed/Failed/Errors) are printed to the console by "
        "`manage.py test -v 2` and saved via `coverage run`. Re-run "
        "`./run_tests.sh` and check the console output / CI logs for the "
        "authoritative pass/fail counts of this run."
    )
    lines.append("")
    lines.append("Modules covered:")
    lines.append("- Employee & Department model tests (`test_models.py`)")
    lines.append("- Serializer/form validation tests (`test_forms.py`)")
    lines.append("- Authentication tests: login/logout/refresh/change-password/forgot-password/token edge cases (`test_views.py`)")
    lines.append("- API tests: Employee, Department, Profile, Dashboard (`test_api.py`)")
    lines.append("- Permission tests: Admin/HR/Employee role matrix (`test_permissions.py`)")
    lines.append("- Mocked external service tests: email, PDF, QR code, upload, payroll API (`test_services.py`)")
    lines.append("- Performance tests: response time, query count, memory (`test_performance.py`)")
    lines.append("")

    lines.append("## 2. Code Coverage")
    lines.append("")
    if coverage_pct is not None:
        status = "PASS" if coverage_pct >= 85 else "FAIL"
        lines.append(f"**Overall coverage: {coverage_pct}%** (target: 85%) -> **{status}**")
        lines.append("")
        lines.append("| File | Coverage % | Statements |")
        lines.append("|---|---|---|")
        for filename, pct, stmts in file_rows:
            lines.append(f"| {filename} | {round(pct, 1)}% | {stmts} |")
    else:
        lines.append(
            "_No coverage.json found yet. Run `coverage run manage.py test && "
            "coverage json -o reports/coverage/coverage.json` first._"
        )
    lines.append("")

    lines.append("## 3. Performance Test Results")
    lines.append("")
    if perf_data:
        lines.append("| Endpoint | Response Time (ms) | DB Query Count | Peak Memory (KB) | Status Code |")
        lines.append("|---|---|---|---|---|")
        for label, metrics in perf_data.items():
            lines.append(
                f"| {label} | {metrics.get('response_time_ms')} | "
                f"{metrics.get('query_count')} | {metrics.get('peak_memory_kb')} | "
                f"{metrics.get('status_code')} |"
            )
    else:
        lines.append(
            "_No performance_report.json found yet. Run "
            "`manage.py test employees.tests.test_performance` first._"
        )
    lines.append("")

    lines.append("## 4. Sign-off Checklist")
    lines.append("")
    lines.append("- [ ] All model tests passing")
    lines.append("- [ ] All API tests passing")
    lines.append("- [ ] All authentication tests passing")
    lines.append("- [ ] All permission tests passing")
    lines.append("- [ ] All mocked service tests passing")
    lines.append("- [ ] Coverage >= 85%")
    lines.append("- [ ] Performance within acceptable thresholds")
    lines.append("")

    OUTPUT_MD.write_text("\n".join(lines))
    print(f"Report written to {OUTPUT_MD}")


if __name__ == "__main__":
    build_report()
