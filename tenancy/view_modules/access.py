"""Decorator akses bersama untuk view tenant."""

from functools import wraps

from django.http import HttpResponseForbidden
from django.shortcuts import render

from ..models import Membership


def tenant_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not getattr(request, "tenant", None):
            return render(request, "tenancy/auth/no_tenant.html", status=403)
        if not request.user.is_superuser and not Membership.objects.filter(
            user=request.user, tenant=request.tenant, is_active=True,
        ).exists():
            return HttpResponseForbidden()
        return view_func(request, *args, **kwargs)
    return wrapped


def tenant_role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        @tenant_required
        def wrapped(request, *args, **kwargs):
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            membership = Membership.objects.filter(
                user=request.user, tenant=request.tenant, is_active=True,
            ).first()
            if not membership or membership.role not in roles:
                return HttpResponseForbidden("Anda tidak memiliki hak untuk tindakan ini.")
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator
