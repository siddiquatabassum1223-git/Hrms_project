"""
Module 7: Mocking External Services (Practical Task 5).

Mocks send_mail(), generate_pdf(), generate_qrcode(), file upload storage,
and the external payroll API; verifies function calls, parameters raised
exceptions are handled correctly.
"""
from unittest.mock import MagicMock, patch

import requests
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from employees.factories import DepartmentFactory, EmployeeFactory
from employees.services import DocumentService, EmailService, FileUploadService, PayrollAPIClient


class EmailServiceMockTests(TestCase):
    def setUp(self):
        self.employee = EmployeeFactory(department=DepartmentFactory(), email="mocktest@company.com")

    @patch("employees.services.send_mail")
    def test_send_welcome_email_calls_send_mail_with_correct_params(self, mock_send_mail):
        mock_send_mail.return_value = 1
        EmailService.send_welcome_email(self.employee)

        mock_send_mail.assert_called_once()
        _, kwargs = mock_send_mail.call_args
        self.assertEqual(kwargs["recipient_list"], [self.employee.email])
        self.assertIn(self.employee.first_name, kwargs["message"])

    @patch("employees.services.send_mail")
    def test_send_password_reset_email_params(self, mock_send_mail):
        EmailService.send_password_reset_email("someone@company.com", "https://reset.link/123")
        mock_send_mail.assert_called_once()
        _, kwargs = mock_send_mail.call_args
        self.assertEqual(kwargs["recipient_list"], ["someone@company.com"])
        self.assertIn("https://reset.link/123", kwargs["message"])

    @patch("employees.services.send_mail", side_effect=Exception("SMTP server unreachable"))
    def test_send_welcome_email_propagates_smtp_exception(self, mock_send_mail):
        with self.assertRaises(Exception) as ctx:
            EmailService.send_welcome_email(self.employee)
        self.assertIn("SMTP server unreachable", str(ctx.exception))


class DocumentServiceMockTests(TestCase):
    def setUp(self):
        self.employee = EmployeeFactory(department=DepartmentFactory())

    @patch("reportlab.pdfgen.canvas.Canvas")
    def test_generate_pdf_calls_canvas_and_draws_content(self, mock_canvas_cls):
        mock_canvas = MagicMock()
        mock_canvas_cls.return_value = mock_canvas

        DocumentService.generate_pdf(self.employee)

        mock_canvas_cls.assert_called_once()
        self.assertTrue(mock_canvas.drawString.called)
        mock_canvas.save.assert_called_once()

    @patch("qrcode.make")
    def test_generate_qrcode_calls_qrcode_make_with_employee_id(self, mock_make):
        mock_img = MagicMock()
        mock_make.return_value = mock_img

        DocumentService.generate_qrcode(self.employee)

        mock_make.assert_called_once_with(self.employee.employee_id)
        mock_img.save.assert_called_once()

    @patch("qrcode.make", side_effect=ValueError("invalid data for QR encoding"))
    def test_generate_qrcode_raises_on_bad_data(self, mock_make):
        with self.assertRaises(ValueError):
            DocumentService.generate_qrcode(self.employee)


class FileUploadServiceMockTests(TestCase):
    @patch("django.core.files.storage.default_storage.save")
    def test_upload_document_calls_storage_save(self, mock_save):
        mock_save.return_value = "documents/resume.pdf"
        file_obj = SimpleUploadedFile("resume.pdf", b"dummy pdf content", content_type="application/pdf")

        result = FileUploadService.upload_document(file_obj, "documents/resume.pdf")

        mock_save.assert_called_once_with("documents/resume.pdf", file_obj)
        self.assertEqual(result, "documents/resume.pdf")

    @patch("django.core.files.storage.default_storage.save", side_effect=OSError("disk full"))
    def test_upload_document_raises_on_storage_error(self, mock_save):
        file_obj = SimpleUploadedFile("resume.pdf", b"dummy pdf content")
        with self.assertRaises(OSError):
            FileUploadService.upload_document(file_obj, "documents/resume.pdf")


class PayrollAPIClientMockTests(TestCase):
    def setUp(self):
        self.employee = EmployeeFactory(department=DepartmentFactory(code="PAY"))
        self.client_obj = PayrollAPIClient()

    @patch("employees.services.requests.post")
    def test_sync_employee_calls_external_api_with_correct_payload(self, mock_post):
        mock_response = MagicMock()
        mock_response.json.return_value = {"status": "synced"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = self.client_obj.sync_employee(self.employee)

        mock_post.assert_called_once()
        _, kwargs = mock_post.call_args
        self.assertEqual(kwargs["json"]["employee_id"], self.employee.employee_id)
        self.assertEqual(result, {"status": "synced"})

    @patch("employees.services.requests.post", side_effect=requests.exceptions.Timeout("payroll API timed out"))
    def test_sync_employee_raises_on_timeout(self, mock_post):
        with self.assertRaises(requests.exceptions.Timeout):
            self.client_obj.sync_employee(self.employee)

    @patch("employees.services.requests.post")
    def test_sync_employee_raises_on_http_error(self, mock_post):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("500 Server Error")
        mock_post.return_value = mock_response

        with self.assertRaises(requests.exceptions.HTTPError):
            self.client_obj.sync_employee(self.employee)
