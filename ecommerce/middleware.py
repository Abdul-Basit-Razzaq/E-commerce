from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse


class AdminAccessMiddleware:
    """
    Ensures only staff (and active) users can access the Django admin.
    Extra safeguard on top of Django's built-in admin permission checks.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin'):
            # Allow admin login assets and the login view itself without redirecting in a loop.
            admin_login_path = reverse('admin:login')
            if request.path.startswith(admin_login_path):
                return self.get_response(request)

            if not request.user.is_authenticated:
                return redirect(f"{admin_login_path}?next={request.path}")
            if not (request.user.is_active and request.user.is_staff):
                raise PermissionDenied("Admin access restricted to staff users.")

        return self.get_response(request)