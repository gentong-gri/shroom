"""Endpoint penerbitan token dengan rotasi saat kedaluwarsa."""

from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.response import Response

from .auth import _is_expired


class ExpiringObtainAuthToken(ObtainAuthToken):
    """Terbitkan token baru bila token lama sudah kedaluwarsa."""

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, created = Token.objects.get_or_create(user=user)
        if not created and _is_expired(token):
            token.delete()
            token = Token.objects.create(user=user)
        return Response({"token": token.key})
