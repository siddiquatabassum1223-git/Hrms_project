#!/usr/bin/env bash
# HRMS Automated Testing Platform - full QA run
# 1. Runs the Django test suite under coverage
# 2. Generates terminal + HTML coverage reports (target: 85%)
# 3. Generates the final testing report (pass/fail, coverage %, performance)
set -e

echo "=================================================="
echo " HRMS Automated Testing Platform - QA Test Run"
echo "=================================================="

echo ""
echo "[1/4] Running smoke test (system check)..."
python manage.py check

echo ""
echo "[2/4] Running full test suite with coverage..."
coverage run manage.py test employees.tests -v 2

echo ""
echo "[3/4] Generating coverage reports..."
coverage report -m | tee reports/coverage_summary.txt
coverage html
coverage json -o reports/coverage/coverage.json

echo ""
echo "[4/4] Generating consolidated testing report..."
python reports/generate_report.py

echo ""
echo "Done. See reports/ for coverage/ and testing_report.md"
