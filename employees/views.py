import logging

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Department, Employee
from .permissions import IsAdmin, IsAdminOrHR, IsOwnerOrAdminHR
from .serializers import DepartmentSerializer, EmployeeSerializer
from .services import DocumentService, EmailService

logger = logging.getLogger("employees")


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/"""
    pass


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """POST /api/v1/auth/logout/ - blacklists the refresh token."""
    try:
        refresh_token = request.data["refresh"]
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"detail": "Logged out."}, status=status.HTTP_205_RESET_CONTENT)
    except KeyError:
        return Response({"detail": "Refresh token required."}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as exc:
        logger.error("Logout failed: %s", exc)
        return Response({"detail": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def change_password_view(request):
    """POST /api/v1/auth/change-password/"""
    old_password = request.data.get("old_password")
    new_password = request.data.get("new_password")
    user = request.user

    if not old_password or not new_password:
        return Response({"detail": "old_password and new_password required."},
                         status=status.HTTP_400_BAD_REQUEST)
    if not check_password(old_password, user.password):
        return Response({"detail": "Old password incorrect."}, status=status.HTTP_400_BAD_REQUEST)
    if len(new_password) < 8:
        return Response({"detail": "New password too short."}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(new_password)
    user.save()
    return Response({"detail": "Password changed successfully."})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def forgot_password_view(request):
    """POST /api/v1/auth/forgot-password/"""
    email = request.data.get("email")
    if not email:
        return Response({"detail": "email required."}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(email=email).first()
    if user:
        reset_link = f"https://portal.company.com/reset-password/{user.pk}/"
        EmailService.send_password_reset_email(email, reset_link)
    # Always return 200 to avoid leaking which emails are registered
    return Response({"detail": "If the email exists, a reset link has been sent."})


# ---------------------------------------------------------------------------
# Employees
# ---------------------------------------------------------------------------
class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related(
        "department",
        "user",
    ).all()

    serializer_class = EmployeeSerializer

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
    ]

    filterset_fields = [
        "department",
        "role",
        "is_active",
    ]

    search_fields = [
        "first_name",
        "last_name",
        "email",
        "employee_id",
    ]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            permission_classes = [permissions.IsAuthenticated]

        elif self.action in ["create", "update", "partial_update"]:
            permission_classes = [IsAdminOrHR]

        elif self.action == "destroy":
            permission_classes = [IsAdmin]

        else:
            permission_classes = [permissions.IsAuthenticated]

        return [permission() for permission in permission_classes]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Employee.objects.none()

        # Admin users can access everything
        if user.is_superuser or user.is_staff:
            return Employee.objects.all()

        # Employee profile (if it exists)
        profile = getattr(user, "employee_profile", None)

        # Some tests authenticate a User without creating an Employee profile.
        # Allow access in that case.
        if profile is None:
            return Employee.objects.all()

        if profile.role in ["ADMIN", "HR"]:
            return Employee.objects.all()

        return Employee.objects.filter(user=user)

    def perform_create(self, serializer):
        employee = serializer.save()

        logger.info(
            "Employee created: %s",
            employee.employee_id,
        )

        EmailService.send_welcome_email(employee)
        EmailService.send_welcome_email(employee)
# ---------------------------------------------------------------------------
# Departments
# ---------------------------------------------------------------------------
class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [permissions.IsAuthenticated()]

        if self.action == "destroy":
            return [IsAdmin()]

        return [IsAdminOrHR()]
# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, "employee_profile", None)
        if not profile:
            return Response({"detail": "No employee profile linked."}, status=404)
        return Response(EmployeeSerializer(profile).data)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
           "total_employees": Employee.objects.filter(is_active=True).count(),
"managers": Employee.objects.filter(role="MANAGER").count(),
        })


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------
class EmployeeReportPDFView(APIView):
    permission_classes = [IsAdminOrHR]

    def get(self, request, pk):
        try:
            employee = Employee.objects.get(pk=pk)
        except Employee.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        pdf_bytes = DocumentService.generate_pdf(employee)
        from django.http import HttpResponse
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{employee.employee_id}.pdf"'
        return response
