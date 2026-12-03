"""Kontrol keamanan autentikasi: throttle, IP klien, dan kebijakan admin."""

import hashlib
import ipaddress
import time

from django import forms
from django.conf import settings
from django.contrib.auth import logout
from django.core.cache import cache
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, resolve_url
from django.urls import reverse
from django.utils.http import urlencode

from .auth_events import record_auth_event

AUTH_THROTTLE_PREFIX = "auth-throttle:v1"


def client_ip(request):
    """Ambil IP klien tanpa mempercayai header proxy dari klien langsung.

    TRUSTED_PROXY_COUNT menentukan jumlah proxy tepercaya di depan aplikasi.
    Header X-Forwarded-For hanya dipakai bila jumlah proxy tersebut diatur,
    dan entri yang diambil adalah entri tepat sebelum proxy tepercaya terakhir.
    """
    remote = (request.META.get("REMOTE_ADDR") or "").strip() if request else ""
    try:
        trusted = max(0, int(getattr(settings, "TRUSTED_PROXY_COUNT", 0)))
    except (TypeError, ValueError):
        trusted = 0
    if not trusted:
        return remote or "unknown"
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    chain = [part.strip() for part in forwarded.split(",") if part.strip()]
    chain.append(remote)
    valid = []
    for value in chain:
        try:
            valid.append(str(ipaddress.ip_address(value)))
        except ValueError:
            continue
    if not valid:
        return remote or "unknown"
    # Entri paling kanan adalah hop terdekat; ambil klien sebelum proxy tepercaya.
    index = len(valid) - trusted - 1
    return valid[index] if index >= 0 else valid[0]


def _digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _cache_key(scope, bucket, value):
    return f"{AUTH_THROTTLE_PREFIX}:{scope}:{bucket}:{_digest(str(value).strip().lower())}"


def throttle_entries(request, username, *, scope="login"):
    """Kembalikan pasangan kunci cache dan batasnya.

    Batas per IP+username menahan tebakan sandi akun tertentu. Batas per IP
    dibuat jauh lebih longgar agar satu jaringan NAT tidak terkunci hanya karena
    beberapa pengguna gagal masuk.
    """
    username = str(username or "").strip().lower()
    ip = client_ip(request)
    window = int(getattr(settings, "AUTH_THROTTLE_WINDOW_SECONDS", settings.LOGIN_LOCKOUT_SECONDS))
    # Bool terakhir menandai apakah penghitung boleh dihapus saat login berhasil.
    # Penghitung IP-wide tidak boleh direset oleh login akun mana pun.
    entries = [
        (_cache_key(scope, "ip-user", f"{ip}|{username}"), int(settings.LOGIN_MAX_ATTEMPTS), True),
        (_cache_key(scope, "user", username), int(getattr(settings, "LOGIN_USER_MAX_ATTEMPTS", 20)), True),
        (_cache_key(scope, "ip", ip), int(getattr(settings, "LOGIN_IP_MAX_ATTEMPTS", 50)), False),
    ]
    return [(key, limit, window, reset) for key, limit, reset in entries]


def login_throttle_keys(request, username, *, scope="login"):
    """Nama kunci lama dipertahankan untuk pemanggil dan tes yang sudah ada."""
    return [key for key, _limit, _window, _reset in throttle_entries(request, username, scope=scope)]


def rate_limit_entries(request, *, scope, identifier, limit, window):
    """Satu penghitung untuk aksi publik seperti registrasi dan reset sandi."""
    key = _cache_key(scope, "rate", f"{client_ip(request)}|{identifier}")
    return [(key, int(limit), int(window), False)]


def is_throttled(entries):
    return any(int(cache.get(key, 0) or 0) >= limit for key, limit, *_rest in entries)


def retry_after_seconds(entries):
    longest = 0
    for key, _limit, window, *_rest in entries:
        try:
            ttl = int(cache.ttl(key))
        except (AttributeError, NotImplementedError, TypeError, ValueError):
            ttl = window
        longest = max(longest, ttl or window)
    return max(1, longest or int(settings.LOGIN_LOCKOUT_SECONDS))


def record_failure(entries):
    """Naikkan penghitung secara atomik; aman untuk cache bersama."""
    for key, _limit, window, *_rest in entries:
        if cache.add(key, 1, timeout=window):
            continue
        try:
            value = cache.incr(key)
        except ValueError:
            # Kunci kedaluwarsa di antara add dan incr: mulai jendela baru.
            cache.add(key, 1, timeout=window)
        else:
            if value == 1:
                # Redis membuat kunci baru tanpa TTL saat incr balapan dengan expiry.
                cache.touch(key, timeout=window)


def clear_failures(entries):
    for key, _limit, _window, reset_on_success in entries:
        if reset_on_success:
            cache.delete(key)


def hit_rate_limit(entries):
    """Catat satu aksi; kembalikan False bila batas sudah tercapai."""
    if is_throttled(entries):
        return False
    record_failure(entries)
    return True


def has_pending_email_verification(user):
    """True bila pengguna memiliki tenant pending yang email pemiliknya belum terverifikasi."""
    if not getattr(settings, "REGISTRATION_EMAIL_VERIFICATION_REQUIRED", False):
        return False
    from .models import Membership, Tenant

    return Membership.objects.filter(
        user=user,
        role=Membership.Role.OWNER,
        is_active=True,
        tenant__status=Tenant.Status.PENDING,
        tenant__email_verified_at__isnull=True,
    ).exists()


class LoginThrottleMixin:
    """Batasi percobaan login berdasarkan IP+username, username, dan IP."""

    throttle_scope = "login"
    throttle_message = "Terlalu banyak percobaan masuk. Coba lagi dalam {minutes} menit."

    def clean(self):
        username = str(self.data.get("username", "")).strip()
        entries = throttle_entries(self.request, username, scope=self.throttle_scope)
        if is_throttled(entries):
            record_auth_event(
                "login-locked", request=self.request, username=username,
                detail=f"Throttle {self.throttle_scope} aktif.",
            )
            minutes = max(1, retry_after_seconds(entries) // 60)
            raise forms.ValidationError(
                self.throttle_message.format(minutes=minutes),
                code="login-throttled",
            )
        try:
            cleaned = super().clean()
        except forms.ValidationError:
            record_failure(entries)
            record_auth_event(
                "login-failed", request=self.request, username=username,
                detail=f"Kredensial ditolak ({self.throttle_scope}).",
            )
            raise
        clear_failures(entries)
        return cleaned


def _admin_allowed_users():
    raw = getattr(settings, "DJANGO_ADMIN_ALLOWED_USERS", ())
    if isinstance(raw, str):
        raw = raw.split(",")
    return {str(item).strip().lower() for item in raw if str(item).strip()}


def admin_user_allowed(user):
    if not user or not user.is_authenticated or not user.is_active or not user.is_staff:
        return False
    allowlist = _admin_allowed_users()
    username = user.get_username().strip().lower()
    if allowlist and username not in allowlist and not user.is_superuser:
        return False
    if getattr(settings, "DJANGO_ADMIN_REQUIRE_SUPERUSER", True) and not user.is_superuser:
        return bool(allowlist and username in allowlist)
    return True


def _session_timeout_seconds(request):
    """Batas idle detik; 0 berarti pemeriksaan idle dimatikan untuk jalur itu."""
    try:
        base = int(getattr(settings, "SESSION_IDLE_TIMEOUT_SECONDS", 1800))
    except (TypeError, ValueError):
        base = 1800
    if request.path.startswith("/django-admin/"):
        try:
            admin = int(getattr(settings, "DJANGO_ADMIN_SESSION_IDLE_TIMEOUT_SECONDS", 900))
        except (TypeError, ValueError):
            admin = 900
        if admin > 0:
            base = min(base, admin) if base > 0 else admin
    return base


class SessionIdleTimeoutMiddleware:
    """Akhiri sesi yang menganggur dan paksa sesi admin berakhir saat browser ditutup."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            now = int(time.time())
            try:
                last = int(request.session.get("_last_activity"))
            except (TypeError, ValueError):
                last = None
            timeout = _session_timeout_seconds(request)
            if timeout > 0 and last is not None and now - last > timeout:
                request._auth_idle_logout = True
                logout(request)
                if request.path.startswith("/api/"):
                    return JsonResponse(
                        {"detail": "Sesi berakhir karena tidak aktif. Silakan login kembali."},
                        status=401,
                    )
                login_url = resolve_url(settings.LOGIN_URL)
                query = urlencode({"next": request.get_full_path(), "idle": "1"})
                return redirect(f"{login_url}?{query}")
            # Tulis aktivitas maksimal sekali per menit agar tidak membebani sesi DB.
            if timeout > 0 and (last is None or last > now or now - last >= 60):
                request.session["_last_activity"] = now
            if request.path.startswith("/django-admin/") and getattr(
                settings, "DJANGO_ADMIN_SESSION_EXPIRE_AT_BROWSER_CLOSE", True
            ):
                request.session.set_expiry(0)
        return self.get_response(request)


class AdminPolicyMiddleware:
    """Terapkan kebijakan akses Django Admin sebelum view admin dijalankan."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/django-admin/"):
            if not getattr(settings, "DJANGO_ADMIN_ENABLED", settings.DEBUG):
                raise Http404("Django Admin tidak diaktifkan.")
            if request.user.is_authenticated and not admin_user_allowed(request.user):
                return HttpResponseForbidden(
                    "Akses Django Admin dibatasi untuk staf yang diizinkan.",
                    content_type="text/plain; charset=utf-8",
                )
        return self.get_response(request)
