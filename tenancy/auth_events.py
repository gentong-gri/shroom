"""Pencatatan peristiwa autentikasi untuk audit keamanan."""

import ipaddress
import logging

from django.db import DatabaseError

from .models import AuthEvent

logger = logging.getLogger(__name__)


def _safe_ip(request):
    if request is None:
        return None
    from .security import client_ip

    value = client_ip(request)
    try:
        return str(ipaddress.ip_address(value))
    except (TypeError, ValueError):
        return None


def record_auth_event(event, *, request=None, user=None, username="", tenant=None, detail=""):
    """Simpan satu peristiwa tanpa pernah menyimpan kata sandi atau token mentah.

    Kegagalan pencatatan tidak boleh menggagalkan proses autentikasi itu sendiri.
    """
    if user is None and request is not None:
        candidate = getattr(request, "user", None)
        if candidate is not None and getattr(candidate, "is_authenticated", False):
            user = candidate
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None
    if tenant is None and request is not None:
        tenant = getattr(request, "tenant", None)
    if tenant is not None and not getattr(tenant, "pk", None):
        tenant = None
    username = str(username or getattr(user, "username", "") or "").strip()[:150]
    user_agent = ""
    if request is not None:
        user_agent = str(request.META.get("HTTP_USER_AGENT", ""))[:255]
    try:
        AuthEvent.objects.create(
            event=str(event),
            user=user if getattr(user, "pk", None) else None,
            tenant=tenant,
            username=username,
            ip_address=_safe_ip(request),
            user_agent=user_agent,
            detail=str(detail or "")[:255],
        )
    except DatabaseError:
        logger.exception("Gagal mencatat peristiwa autentikasi %s untuk %s.", event, username or "anonim")
