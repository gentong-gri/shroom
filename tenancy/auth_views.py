"""Endpoint autentikasi API dan alur reset kata sandi."""

from django.conf import settings
from django.contrib.auth.views import PasswordResetConfirmView, PasswordResetView
from django.shortcuts import render
from django.urls import reverse_lazy
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .auth import _is_expired
from .auth_events import record_auth_event
from .forms import TenantPasswordResetForm
from .security import (
    clear_failures,
    has_pending_email_verification,
    hit_rate_limit,
    is_throttled,
    rate_limit_entries,
    record_failure,
    retry_after_seconds,
    throttle_entries,
)


class ExpiringObtainAuthToken(ObtainAuthToken):
    """Terbitkan token baru bila token lama sudah kedaluwarsa."""

    throttle_scope = "api-token"

    def post(self, request, *args, **kwargs):
        username = str(request.data.get("username", "")).strip()
        entries = throttle_entries(request, username, scope=self.throttle_scope)
        if is_throttled(entries):
            record_auth_event(
                "login-locked", request=request, username=username,
                detail=f"Throttle {self.throttle_scope} aktif.",
            )
            retry_after = retry_after_seconds(entries)
            return Response(
                {"detail": "Terlalu banyak percobaan token. Coba lagi nanti."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
                headers={"Retry-After": str(retry_after)},
            )
        serializer = self.serializer_class(data=request.data, context={"request": request})
        try:
            serializer.is_valid(raise_exception=True)
        except ValidationError:
            record_failure(entries)
            record_auth_event(
                "login-failed", request=request, username=username,
                detail=f"Kredensial ditolak ({self.throttle_scope}).",
            )
            raise
        user = serializer.validated_data["user"]
        if has_pending_email_verification(user):
            record_auth_event(
                "login-failed", request=request, user=user, username=user.username,
                detail=f"Email pemilik belum diverifikasi ({self.throttle_scope}).",
            )
            return Response(
                {"detail": "Verifikasi email pemilik terlebih dahulu sebelum memakai token API."},
                status=status.HTTP_403_FORBIDDEN,
            )
        token, created = Token.objects.get_or_create(user=user)
        if not created and _is_expired(token):
            token.delete()
            token = Token.objects.create(user=user)
        clear_failures(entries)
        record_auth_event(
            "token-issued", request=request, user=user, username=user.username,
            detail="Token API dibuat." if created else "Token API dipakai ulang.",
        )
        return Response({"token": token.key})


class TokenRevokeView(APIView):
    """Cabut seluruh token API milik pengguna yang sedang masuk."""

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        revoked = Token.objects.filter(user=request.user).delete()[0]
        record_auth_event(
            "token-revoked", request=request, user=request.user, username=request.user.username,
            detail=f"{revoked} token API dicabut.",
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ThrottledPasswordResetView(PasswordResetView):
    """Kirim tautan reset dengan pembatas agar email tidak dibanjiri."""

    form_class = TenantPasswordResetForm
    template_name = "tenancy/auth/password_reset_form.html"
    email_template_name = "tenancy/auth/password_reset_email.txt"
    subject_template_name = "tenancy/auth/password_reset_subject.txt"
    success_url = reverse_lazy("password-reset-done")

    def post(self, request, *args, **kwargs):
        email = str(request.POST.get("email", "")).strip().lower()
        entries = rate_limit_entries(
            request,
            scope="password-reset",
            identifier=email,
            limit=settings.PASSWORD_RESET_RATE_MAX_ATTEMPTS,
            window=settings.PASSWORD_RESET_RATE_WINDOW_SECONDS,
        )
        if not hit_rate_limit(entries):
            return render(
                request,
                self.template_name,
                {
                    "form": self.form_class(),
                    "password_reset_throttled": True,
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        record_auth_event(
            "password-reset-requested", request=self.request,
            detail="Permintaan reset kata sandi diterima.",
        )
        return response


class AuditedPasswordResetConfirmView(PasswordResetConfirmView):
    """Catat penyelesaian reset setelah kata sandi benar-benar tersimpan."""

    def form_valid(self, form):
        user = getattr(form, "user", None)
        response = super().form_valid(form)
        record_auth_event(
            "password-reset-completed", request=self.request, user=user,
            username=getattr(user, "username", ""),
            detail="Kata sandi berhasil direset.",
        )
        return response
