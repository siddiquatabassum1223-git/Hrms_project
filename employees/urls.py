from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

router = DefaultRouter()
router.register(r"employees", views.EmployeeViewSet, basename="employee")
router.register(r"departments", views.DepartmentViewSet, basename="department")

urlpatterns = [
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/logout/", views.logout_view, name="logout"),
    path("auth/change-password/", views.change_password_view, name="change_password"),
    path("auth/forgot-password/", views.forgot_password_view, name="forgot_password"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("reports/employees/<int:pk>/pdf/", views.EmployeeReportPDFView.as_view(), name="employee_pdf_report"),
    path("", include(router.urls)),
]
