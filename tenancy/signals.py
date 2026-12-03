"""Sinyal keamanan autentikasi."""

import time

from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from rest_framework.authtoken.models import Token

from .auth_events import record_auth_event


@receiver(pre_save, sender=get_user_model())
def remember_previous_password(sender, instance, **kwargs):
    if not instance.pk:
        instance._previous_password_hash = None
        return
    instance._previous_password_hash = (
        sender.objects.filter(pk=instance.pk).values_list("password", flat=True).first()
    )


@receiver(post_save, sender=get_user_model())
def revoke_tokens_after_password_change(sender, instance, created, **kwargs):
    if created:
        return
    previous = getattr(instance, "_previous_password_hash", None)
    if previous and previous != instance.password:
        Token.objects.filter(user=instance).delete()
        record_auth_event(
            "password-changed", user=instance, username=instance.username,
            detail="Kata sandi berubah; seluruh token API dicabut.",
        )


@receiver(user_logged_in)
def mark_login_activity(sender, request, user, **kwargs):
    if request is not None and hasattr(request, "session"):
        request.session["_last_activity"] = int(time.time())
    record_auth_event(
        "login-success", request=request, user=user, username=user.username,
        detail=f"Login sesi ({sender.__name__}).",
    )


@receiver(user_logged_out)
def record_logout(sender, request, user, **kwargs):
    if user is None:
        return
    event = "idle-logout" if getattr(request, "_auth_idle_logout", False) else "logout"
    record_auth_event(
        event, request=request, user=user, username=user.username,
        detail="Sesi diakhiri karena tidak aktif." if event == "idle-logout" else "Pengguna keluar.",
    )
