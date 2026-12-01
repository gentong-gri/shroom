"""Autentikasi token API dengan masa berlaku."""

from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


def _max_age():
    return timedelta(days=settings.API_TOKEN_MAX_AGE_DAYS)


def _is_expired(token):
    return timezone.now() - token.created > _max_age()


class ExpiringTokenAuthentication(TokenAuthentication):
    """Tolak token yang lebih tua dari API_TOKEN_MAX_AGE_DAYS."""

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        if _is_expired(token):
            raise AuthenticationFailed("Token sudah kedaluwarsa. Silakan login ulang.")
        return user, token
