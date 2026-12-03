"""Sinyal keamanan autentikasi."""

from django.contrib.auth import get_user_model
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from rest_framework.authtoken.models import Token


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
