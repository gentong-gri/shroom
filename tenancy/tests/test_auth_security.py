"""Tes pengerasan autentikasi Prioritas 1 dan 2."""

import re
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from ..models import Membership, Tenant
from ..security import client_ip


class ClientIpTests(TestCase):
    def test_without_trusted_proxy_remote_addr_is_used(self):
        request = RequestFactory().get("/", REMOTE_ADDR="127.0.0.1", HTTP_X_FORWARDED_FOR="203.0.113.9")
        with override_settings(TRUSTED_PROXY_COUNT=0):
            self.assertEqual(client_ip(request), "127.0.0.1")

    @override_settings(TRUSTED_PROXY_COUNT=1)
    def test_spoofed_left_entries_are_ignored(self):
        request = RequestFactory().get(
            "/", REMOTE_ADDR="10.0.0.2",
            HTTP_X_FORWARDED_FOR="198.51.100.7, 203.0.113.9",
        )
        self.assertEqual(client_ip(request), "203.0.113.9")

    @override_settings(TRUSTED_PROXY_COUNT=2)
    def test_client_before_two_trusted_proxies(self):
        request = RequestFactory().get(
            "/", REMOTE_ADDR="10.0.0.2",
            HTTP_X_FORWARDED_FOR="203.0.113.9, 10.0.0.1",
        )
        self.assertEqual(client_ip(request), "203.0.113.9")


class _AuthFixture(TestCase):
    def setUp(self):
        cache.clear()
        self.User = get_user_model()
        self.owner = self.User.objects.create_user("auth-owner", password="SecurePass123!")
        self.other = self.User.objects.create_user("auth-other", password="SecurePass123!")
        self.platform = self.User.objects.create_superuser("auth-platform", "platform@example.test", "SecurePass123!")
        self.tenant = Tenant.objects.create(name="Auth Tenant", slug="auth-tenant", status=Tenant.Status.ACTIVE)
        Membership.objects.create(user=self.owner, tenant=self.tenant, role=Membership.Role.OWNER)

    def tearDown(self):
        cache.clear()


class AdminPolicyTests(_AuthFixture):
    @override_settings(DJANGO_ADMIN_ENABLED=False)
    def test_admin_is_disabled_by_default_policy(self):
        self.assertEqual(self.client.get("/django-admin/").status_code, 404)

    @override_settings(DJANGO_ADMIN_ENABLED=True, DJANGO_ADMIN_REQUIRE_SUPERUSER=True, DJANGO_ADMIN_ALLOWED_USERS=())
    def test_non_superuser_staff_is_rejected(self):
        self.owner.is_staff = True
        self.owner.save(update_fields=["is_staff"])
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get("/django-admin/").status_code, 403)

    @override_settings(DJANGO_ADMIN_ENABLED=True, DJANGO_ADMIN_REQUIRE_SUPERUSER=True, DJANGO_ADMIN_ALLOWED_USERS=("auth-owner",))
    def test_allowlisted_staff_can_enter(self):
        self.owner.is_staff = True
        self.owner.save(update_fields=["is_staff"])
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get("/django-admin/").status_code, 200)

    @override_settings(DJANGO_ADMIN_ENABLED=True, DJANGO_ADMIN_REQUIRE_SUPERUSER=True)
    def test_admin_login_is_throttled(self):
        for _ in range(5):
            response = self.client.post("/django-admin/login/", {
                "username": self.platform.username, "password": "salah", "next": "/django-admin/",
            })
            self.assertEqual(response.status_code, 200)
        response = self.client.post("/django-admin/login/", {
            "username": self.platform.username, "password": "SecurePass123!", "next": "/django-admin/",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class ApiTokenSecurityTests(_AuthFixture):
    def test_five_failures_block_correct_password(self):
        for _ in range(5):
            response = self.client.post("/api/auth/token/", {
                "username": self.owner.username, "password": "salah",
            })
            self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/auth/token/", {
            "username": self.owner.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 429)
        self.assertIn("Retry-After", response.headers)

    @override_settings(LOGIN_MAX_ATTEMPTS=2, LOGIN_IP_MAX_ATTEMPTS=100, LOGIN_USER_MAX_ATTEMPTS=100)
    def test_one_account_lockout_does_not_block_other_nat_user(self):
        for _ in range(2):
            self.client.post("/api/auth/token/", {"username": self.owner.username, "password": "salah"})
        response = self.client.post("/api/auth/token/", {
            "username": self.other.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 200)

    @override_settings(LOGIN_MAX_ATTEMPTS=100, LOGIN_IP_MAX_ATTEMPTS=2, LOGIN_USER_MAX_ATTEMPTS=100)
    def test_successful_login_does_not_clear_ip_wide_counter(self):
        self.client.post("/api/auth/token/", {"username": self.owner.username, "password": "salah"})
        self.assertEqual(self.client.post("/api/auth/token/", {
            "username": self.owner.username, "password": "SecurePass123!",
        }).status_code, 200)
        self.client.post("/api/auth/token/", {"username": self.other.username, "password": "salah"})
        response = self.client.post("/api/auth/token/", {
            "username": self.other.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 429)

    @override_settings(LOGIN_MAX_ATTEMPTS=100, LOGIN_IP_MAX_ATTEMPTS=2, LOGIN_USER_MAX_ATTEMPTS=100)
    def test_ip_wide_limit_is_separate_and_explicit(self):
        for _ in range(2):
            self.client.post("/api/auth/token/", {"username": self.owner.username, "password": "salah"})
        response = self.client.post("/api/auth/token/", {
            "username": self.other.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 429)

    def test_token_can_be_revoked(self):
        token = Token.objects.create(user=self.owner)
        api = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = api.post("/api/auth/token/revoke/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Token.objects.filter(user=self.owner).exists())
        response = api.get("/api/tenant/", HTTP_X_TENANT_ID=str(self.tenant.pk))
        self.assertEqual(response.status_code, 401)

    def test_password_change_revokes_existing_token(self):
        token = Token.objects.create(user=self.owner)
        self.client.force_login(self.owner)
        response = self.client.post("/accounts/password-change/", {
            "old_password": "SecurePass123!",
            "new_password1": "NewSecurePass456!",
            "new_password2": "NewSecurePass456!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Token.objects.filter(pk=token.pk).exists())
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.check_password("NewSecurePass456!"))

    @override_settings(REGISTRATION_EMAIL_VERIFICATION_REQUIRED=True)
    def test_token_is_not_issued_for_unverified_tenant_owner(self):
        pending = Tenant.objects.create(name="Pending Auth", slug="pending-auth", status=Tenant.Status.PENDING)
        Membership.objects.create(user=self.owner, tenant=pending, role=Membership.Role.OWNER)
        response = self.client.post("/api/auth/token/", {
            "username": self.owner.username, "password": "SecurePass123!",
        })
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Token.objects.filter(user=self.owner).exists())


class PasswordResetFlowTests(_AuthFixture):
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_reset_email_sets_new_password_and_invalidates_token(self):
        token = Token.objects.create(user=self.owner)
        self.owner.email = "owner@example.test"
        self.owner.save(update_fields=["email"])
        response = self.client.post("/accounts/password-reset/", {"email": self.owner.email})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Reset kata sandi akun Miselium", mail.outbox[0].subject)
        reset_url = re.search(r"https?://[^\s]+", mail.outbox[0].body).group(0)
        reset_path = urlparse(reset_url).path
        response = self.client.get(reset_path)
        self.assertEqual(response.status_code, 302)
        confirm_path = response["Location"]
        response = self.client.get(confirm_path)
        self.assertEqual(response.status_code, 200)
        response = self.client.post(confirm_path, {
            "new_password1": "ResetSecure789!",
            "new_password2": "ResetSecure789!",
        })
        self.assertEqual(response.status_code, 302)
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.check_password("ResetSecure789!"))
        self.assertFalse(Token.objects.filter(pk=token.pk).exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_reset_requests_are_rate_limited(self):
        self.owner.email = "owner@example.test"
        self.owner.save(update_fields=["email"])
        for _ in range(3):
            self.assertEqual(self.client.post("/accounts/password-reset/", {"email": self.owner.email}).status_code, 302)
        self.assertEqual(self.client.post("/accounts/password-reset/", {"email": self.owner.email}).status_code, 429)


class RegistrationVerificationTests(_AuthFixture):
    def _payload(self, username="new-owner"):
        return {
            "username": username,
            "email": f"{username}@example.test",
            "tenant_name": "Tenant Baru",
            "tenant_slug": f"{username}-tenant",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        REGISTRATION_EMAIL_VERIFICATION_REQUIRED=True,
    )
    def test_verification_link_is_one_time(self):
        response = self.client.post("/register/", self._payload())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        url = re.search(r"https?://[^\s]+", mail.outbox[0].body).group(0)
        path = urlparse(url).path + "?" + urlparse(url).query
        self.assertEqual(self.client.get(path).status_code, 302)
        self.assertEqual(self.client.get(path).status_code, 400)
        tenant = Tenant.objects.get(slug="new-owner-tenant")
        self.assertIsNotNone(tenant.email_verified_at)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        REGISTRATION_EMAIL_VERIFICATION_REQUIRED=True,
        VERIFICATION_RESEND_MAX_ATTEMPTS=3,
    )
    def test_resend_is_rate_limited(self):
        self.owner.email = "owner@example.test"
        self.owner.save(update_fields=["email"])
        pending = Tenant.objects.create(name="Resend Tenant", slug="resend-tenant", status=Tenant.Status.PENDING)
        Membership.objects.create(user=self.owner, tenant=pending, role=Membership.Role.OWNER)
        self.client.force_login(self.owner)
        for _ in range(3):
            self.client.post("/register/resend-verification/")
        self.assertEqual(len(mail.outbox), 3)
        response = self.client.post("/register/resend-verification/", follow=True)
        self.assertContains(response, "Terlalu banyak permintaan verifikasi")
        self.assertEqual(len(mail.outbox), 3)

    @override_settings(REGISTRATION_RATE_MAX_ATTEMPTS=1, REGISTRATION_RATE_WINDOW_SECONDS=3600)
    def test_registration_attempts_are_rate_limited(self):
        self.assertEqual(self.client.post("/register/", {}).status_code, 200)
        response = self.client.post("/register/", self._payload())
        self.assertEqual(response.status_code, 429)
        self.assertFalse(self.User.objects.filter(username="new-owner").exists())
