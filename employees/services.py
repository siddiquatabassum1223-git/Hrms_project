"""
Service layer wrapping external integrations so they can be mocked cleanly
in tests (Module 7: Mocking External Services).
"""
import logging

import requests
from django.core.mail import send_mail

logger = logging.getLogger("employees")


class EmailService:
    @staticmethod
    def send_welcome_email(employee):
        logger.info("Sending welcome email to %s", employee.email)
        return send_mail(
            subject="Welcome to the company",
            message=f"Hi {employee.first_name}, welcome aboard!",
            from_email="hr@company.com",
            recipient_list=[employee.email],
        )

    @staticmethod
    def send_password_reset_email(user_email, reset_link):
        logger.info("Sending password reset email to %s", user_email)
        return send_mail(
            subject="Password Reset Request",
            message=f"Reset your password: {reset_link}",
            from_email="noreply@company.com",
            recipient_list=[user_email],
        )


class DocumentService:
    @staticmethod
    def generate_pdf(employee):
        """Generates a payslip/report PDF for an employee. Wraps reportlab."""
        from reportlab.pdfgen import canvas
        from io import BytesIO

        logger.info("Generating PDF for employee %s", employee.employee_id)
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer)
        pdf.drawString(100, 750, f"Employee: {employee.full_name}")
        pdf.drawString(100, 730, f"ID: {employee.employee_id}")
        pdf.save()
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_qrcode(employee):
        """Generates a QR code encoding the employee_id."""
        import qrcode
        from io import BytesIO

        logger.info("Generating QR code for employee %s", employee.employee_id)
        img = qrcode.make(employee.employee_id)
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.getvalue()


class FileUploadService:
    @staticmethod
    def upload_document(file_obj, destination_path):
        """
        Wraps file storage so tests can mock the underlying storage backend
        without touching disk / cloud storage.
        """
        from django.core.files.storage import default_storage

        logger.info("Uploading document to %s", destination_path)
        saved_path = default_storage.save(destination_path, file_obj)
        return saved_path


class PayrollAPIClient:
    """Thin client around an external payroll microservice."""

    BASE_URL = "https://payroll.external-service.example.com/api/v1"

    def sync_employee(self, employee):
        logger.info("Syncing employee %s with external payroll API", employee.employee_id)
        response = requests.post(
            f"{self.BASE_URL}/employees/sync/",
            json={
                "employee_id": employee.employee_id,
                "salary": str(employee.salary),
                "department": employee.department.code,
            },
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
