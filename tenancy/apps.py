from django.apps import AppConfig


class TenancyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tenancy"

    def ready(self):
        # Daftarkan invalidasi token saat kata sandi pengguna berubah.
        from . import signals  # noqa: F401
