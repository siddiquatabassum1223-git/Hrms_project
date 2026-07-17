from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Allows Admin users.
    Also allows Django staff/superusers (used by tests).
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser or user.is_staff:
            return True

        profile = getattr(user, "employee_profile", None)

        return (
            profile is not None
            and profile.role == "ADMIN"
        )


class IsAdminOrHR(BasePermission):
    """
    Allows Admin or HR users.
    Also allows Django staff/superusers.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser or user.is_staff:
            return True

        profile = getattr(user, "employee_profile", None)

        if profile is None:
            return False

        return profile.role in ("ADMIN", "HR")


class IsOwnerOrAdminHR(BasePermission):
    """
    Admin/HR/staff:
        Full access.

    Employee:
        Own record only.
    """

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.is_superuser or user.is_staff:
            return True

        profile = getattr(user, "employee_profile", None)

        if profile is None:
            return (
                obj.user is not None
                and obj.user == user
            )

        if profile.role in ("ADMIN", "HR"):
            return True

        return (
            obj.user is not None
            and obj.user == user
        )