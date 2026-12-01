from django.conf import settings

from .models import Membership


class TenantContextMiddleware:
    """Attach only a tenant the signed-in user belongs to; never trust a raw tenant ID."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = None
        if request.user.is_authenticated:
            memberships = Membership.objects.filter(user=request.user, is_active=True, tenant__status="active").select_related("tenant")
            selected = request.session.get("tenant_id")
            if selected:
                membership = memberships.filter(tenant_id=selected).first()
                if membership:
                    request.tenant = membership.tenant
            if request.tenant is None:
                membership = memberships.first()
                if membership:
                    request.tenant = membership.tenant
                    request.session["tenant_id"] = membership.tenant_id
        if request.user.is_authenticated and settings.REGISTRATION_EMAIL_VERIFICATION_REQUIRED:
            pending = Membership.objects.filter(
                user=request.user, is_active=True, role="owner", tenant__status="pending",
                tenant__email_verified_at__isnull=True,
            ).exists()
            allowed_paths = {"/accounts/logout/", "/accounts/login/", "/registration/status/", "/register/resend-verification/"}
            if pending and request.path not in allowed_paths and not request.path.startswith(("/static/", "/register/verify/")):
                from django.shortcuts import redirect
                return redirect("registration-status")
        return self.get_response(request)
