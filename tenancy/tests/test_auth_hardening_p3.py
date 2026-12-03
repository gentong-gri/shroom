"""Tes pengerasan autentikasi Prioritas 3."""

import os
import re
import subprocess
import sys
import time
from unittest.mock import patch
from urllib.parse import urlparse

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail, signing
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from ..models import AuthEvent, Membership, Tenant


class _P3Fixture(TestCase):
    def setUp(self):
        cache.clear()
        mail.outbox.clear()
        self.User = get_user_model()
        self.owner = self.User.objects.create_user(
            "p3-owner", email="p3-owner@example.test", password="SecurePass123!",
        )
        self.platform = self.User.objects.create_superuser(
            "p3-platform", "p3-platform@example.test", "SecurePass123!",
        )
        self.tenant = Tenant.objects.create(name="P3 Tenant", slug="p3-tenant", status=Tenant.Status.ACTIVE)
        Membership.objects.create(user=self.owner, tenant=self.tenant, role=Membership.Role.OWNER)

    def tearDown(self):
        cache.clear()


class SessionHardeningTests(_P3Fixture):
    @override_settings(SESSION_IDLE_TIMEOUT_SECONDS=300)
    def test_idle_session_is_ended_and_next_path_is_kept(self):
        self.client.force_login(self.owner)
        session = self.client.session
        session["_last_activity"] = int(time.time()) - 301
        session.save()
        response = self.client.get("/workspace/")
        self.assertEqual(response.status_code, 302)
        parsed = urlparse(response.url)
        self.assertEqual(parsed.path, reverse("login"))
        self.assertIn("idle=1", parsed.query)
        self.assertIn("next=%2Fworkspace%2F", parsed.query)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.IDLE_LOGOUT, user=self.owner,
        ).exists())

    @override_settings(SESSION_IDLE_TIMEOUT_SECONDS=300)
    def test_active_session_is_refreshed(self):
        self.client.force_login(self.owner)
        session = self.client.session
        session["_last_activity"] = int(time.time()) - 60
        session.save()
        response = self.client.get("/accounts/password-change/")
        self.assertEqual(response.status_code, 200, response.content[:500])
        self.assertGreaterEqual(int(self.client.session["_last_activity"]), int(time.time()) - 5)

    @override_settings(
        DJANGO_ADMIN_ENABLED=True,
        DJANGO_ADMIN_REQUIRE_SUPERUSER=True,
        DJANGO_ADMIN_SESSION_IDLE_TIMEOUT_SECONDS=60,
    )
    def test_admin_idle_timeout_is_shorter(self):
        self.client.force_login(self.platform)
        session = self.client.session
        session["_last_activity"] = int(time.time()) - 61
        session.save()
        response = self.client.get("/django-admin/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.url).path, reverse("login"))
        self.assertIn("idle=1", response.url)

    @override_settings(
        DJANGO_ADMIN_ENABLED=True,
        DJANGO_ADMIN_REQUIRE_SUPERUSER=True,
        DJANGO_ADMIN_SESSION_EXPIRE_AT_BROWSER_CLOSE=True,
    )
    def test_admin_session_cookie_expires_with_browser(self):
        self.client.force_login(self.platform)
        session = self.client.session
        session["_last_activity"] = int(time.time())
        session.save()
        response = self.client.get("/django-admin/")
        self.assertEqual(response.status_code, 200)
        cookie = response.cookies[settings.SESSION_COOKIE_NAME]
        self.assertFalse(cookie["expires"])
        self.assertFalse(cookie["max-age"])


class AuthEventLoggingTests(_P3Fixture):
    def test_login_success_failure_and_logout_are_logged(self):
        failed = self.client.post("/accounts/login/", {
            "username": self.owner.username, "password": "salah",
        })
        self.assertEqual(failed.status_code, 200)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.LOGIN_FAILED, username=self.owner.username,
        ).exists())
        success = self.client.post("/accounts/login/", {
            "username": self.owner.username, "password": "SecurePass123!",
        })
        self.assertEqual(success.status_code, 302)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.LOGIN_SUCCESS, user=self.owner,
        ).exists())
        self.client.post("/accounts/logout/")
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.LOGOUT, user=self.owner,
        ).exists())

    def test_api_token_issue_and_revoke_are_logged(self):
        response = self.client.post("/api/auth/token/", {
            "username": self.owner.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 200)
        token = response.json()["token"]
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.TOKEN_ISSUED, user=self.owner,
        ).exists())
        api = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(api.post("/api/auth/token/revoke/").status_code, 204)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.TOKEN_REVOKED, user=self.owner,
        ).exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_request_and_completion_are_logged(self):
        response = self.client.post("/accounts/password-reset/", {"email": self.owner.email})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.PASSWORD_RESET_REQUESTED,
        ).exists())
        reset_url = re.search(r"https?://[^\s]+", mail.outbox[0].body).group(0)
        response = self.client.get(urlparse(reset_url).path)
        self.assertEqual(response.status_code, 302)
        response = self.client.get(response["Location"])
        self.assertEqual(response.status_code, 200)
        response = self.client.post(response.wsgi_request.path, {
            "new_password1": "ResetSecure789!",
            "new_password2": "ResetSecure789!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.PASSWORD_RESET_COMPLETED, user=self.owner,
        ).exists())

    def test_password_change_is_logged(self):
        token = Token.objects.create(user=self.owner)
        self.client.force_login(self.owner)
        response = self.client.post("/accounts/password-change/", {
            "old_password": "SecurePass123!",
            "new_password1": "NewSecurePass456!",
            "new_password2": "NewSecurePass456!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Token.objects.filter(pk=token.pk).exists())
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.PASSWORD_CHANGED, user=self.owner,
        ).exists())


class RegistrationRaceTests(_P3Fixture):
    def _payload(self):
        return {
            "username": "p3-new-owner",
            "email": "p3-new-owner@example.test",
            "tenant_name": "P3 Baru",
            "tenant_slug": "p3-baru",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }

    @patch("tenancy.view_modules.platform.Membership.objects.create", side_effect=IntegrityError("duplicate"))
    def test_registration_integrity_error_rolls_back_and_shows_tooltip(self, mocked_create):
        response = self.client.post("/register/", self._payload())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Registrasi tidak dapat diselesaikan")
        self.assertFalse(self.User.objects.filter(username="p3-new-owner").exists())
        self.assertFalse(Tenant.objects.filter(slug="p3-baru").exists())
        self.assertTrue(AuthEvent.objects.filter(
            event=AuthEvent.Event.REGISTRATION_FAILED, username="p3-new-owner",
        ).exists())

    def test_email_uniqueness_is_enforced_case_insensitively_in_database(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.User.objects.create_user(
                    "p3-case-dupe", email=self.owner.email.upper(), password="SecurePass123!",
                )


class BrandingTests(_P3Fixture):
    def test_login_page_uses_miselium_brand(self):
        response = self.client.get("/accounts/login/")
        self.assertContains(response, "Miselium")
        self.assertContains(response, "miselium-mark.svg")
        self.assertNotContains(response, "MP Mushroom")
        self.assertNotContains(response, "ShroomFlow")


class ProductionConfigTests(TestCase):
    def _run_settings(self, **overrides):
        env = {
            key: value for key, value in os.environ.items()
            if not key.startswith("DJANGO_")
        }
        env["DJANGO_ENV_FILE"] = os.devnull
        env.update(overrides)
        return subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            cwd=settings.BASE_DIR, env=env, capture_output=True, text=True, timeout=30,
        )

    def test_missing_debug_fails_closed(self):
        result = self._run_settings()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_DEBUG", result.stderr)

    def test_missing_secret_key_fails_closed(self):
        result = self._run_settings(DJANGO_DEBUG="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr)

    def test_invalid_debug_value_fails_closed(self):
        result = self._run_settings(DJANGO_DEBUG="true", DJANGO_SECRET_KEY="x" * 60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_DEBUG", result.stderr)

    def test_production_requires_shared_cache(self):
        result = self._run_settings(
            DJANGO_DEBUG="0", DJANGO_SECRET_KEY="x" * 60,
            DJANGO_ALLOWED_HOSTS="example.test",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_CACHE_URL", result.stderr)

    def test_valid_production_config_loads(self):
        result = self._run_settings(
            DJANGO_DEBUG="0", DJANGO_SECRET_KEY="x" * 60,
            DJANGO_ALLOWED_HOSTS="example.test",
            DJANGO_CACHE_URL="redis://127.0.0.1:6379/1",
            DJANGO_ADMIN_ENABLED="0",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
