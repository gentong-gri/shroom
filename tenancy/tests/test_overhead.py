"""Tes input overhead produksi bulanan."""

from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse

from .base import *  # noqa: F401,F403
from .base import _TenantApplicationTestCase


class ProductionOverheadTests(_TenantApplicationTestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("production-overhead")

    def _period(self, month=date(2026, 12, 1), tenant=None):
        tenant = tenant or self.tenant
        period, _ = ProductionOverheadPeriod.objects.get_or_create(tenant=tenant, period=month)
        return period

    def _item(self, *, month=date(2026, 12, 1), tenant=None, category="rent", description="Sewa kumbung", amount="1500000"):
        tenant = tenant or self.tenant
        period = self._period(month, tenant=tenant)
        return ProductionOverheadItem.objects.create(
            tenant=tenant, period=period, category=category,
            description=description, amount=Decimal(amount), created_by=self.owner,
        )

    def _final_period(self, *, rate="1000", month=date(2026, 10, 1), tenant=None):
        tenant = tenant or self.tenant
        period = self._period(month, tenant=tenant)
        period.status = ProductionOverheadPeriod.Status.FINAL
        period.baglog_count = 100
        period.total_cost = Decimal(rate) * 100
        period.rate_per_baglog = Decimal(rate)
        period.finalized_by = self.owner
        period.save()
        return period

    def _post_save(self, **overrides):
        data = {
            "action": "save_overhead",
            "period": "2026-12",
            "category": "rent",
            "description": "Sewa kumbung",
            "amount": "1.500.000",
        }
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_owner_can_add_overhead_with_indonesian_amount(self):
        self.client.force_login(self.owner)

        response = self._post_save()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, f"{self.url}?month=2026-12")
        item = ProductionOverheadItem.objects.get(tenant=self.tenant)
        self.assertEqual(item.amount, Decimal("1500000.0000"))
        self.assertEqual(item.description, "Sewa kumbung")
        self.assertEqual(item.period.period, date(2026, 12, 1))
        page = self.client.get(self.url, {"month": "2026-12"})
        self.assertContains(page, "Rp 1.500.000")
        self.assertContains(page, "Sewa kumbung")
        self.assertContains(page, "Aksi Overhead")
        self.assertEqual(page.context["summary"]["total"], Decimal("1500000"))
        self.assertEqual(page.context["summary"]["count"], 1)

    def test_edit_moves_item_and_removes_empty_old_period(self):
        item = self._item(description="Sewa lama")
        self.client.force_login(self.owner)

        response = self.client.post(self.url, {
            "action": "save_overhead",
            "item_id": item.pk,
            "period": "2027-01",
            "category": "utilities",
            "description": "Listrik dan air",
            "amount": "275000",
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, f"{self.url}?month=2027-01")
        item.refresh_from_db()
        self.assertEqual(item.description, "Listrik dan air")
        self.assertEqual(item.period.period, date(2027, 1, 1))
        self.assertEqual(item.category, ProductionOverheadItem.Category.UTILITIES)
        self.assertFalse(
            ProductionOverheadPeriod.objects.filter(tenant=self.tenant, period=date(2026, 12, 1)).exists()
        )

    def test_delete_removes_item_and_empty_period(self):
        item = self._item()
        self.client.force_login(self.owner)

        response = self.client.post(self.url, {"action": "delete_overhead", "item_id": item.pk})

        self.assertEqual(response.status_code, 302)
        self.assertFalse(ProductionOverheadItem.objects.filter(pk=item.pk).exists())
        self.assertFalse(ProductionOverheadPeriod.objects.filter(tenant=self.tenant).exists())

    def test_month_filter_only_shows_selected_month(self):
        december = self._item(month=date(2026, 12, 1), description="Sewa Desember")
        november = self._item(month=date(2026, 11, 1), description="Sewa November")
        self.client.force_login(self.owner)

        response = self.client.get(self.url, {"month": "2026-12"})

        self.assertContains(response, december.description)
        self.assertNotContains(response, november.description)
        self.assertEqual(response.context["summary"]["total"], Decimal("1500000"))
        self.assertEqual(response.context["summary"]["count"], 1)

    def test_summary_and_category_composition_use_python_decimal(self):
        self._item(description="Sewa", amount="1500000")
        self._item(category="labor", description="Upah produksi", amount="2000000")
        self.client.force_login(self.owner)

        response = self.client.get(self.url, {"month": "2026-12"})

        self.assertEqual(response.context["summary"]["total"], Decimal("3500000"))
        self.assertEqual(response.context["summary"]["labor_total"], Decimal("2000000"))
        self.assertEqual(response.context["summary"]["count"], 2)
        self.assertEqual(
            [(row["category"], row["total"]) for row in response.context["composition"]],
            [
                ("rent", Decimal("1500000.0000")),
                ("labor", Decimal("2000000.0000")),
            ],
        )

    def test_final_period_blocks_edit_and_delete(self):
        item = self._item(description="Sewa final")
        period = item.period
        period.status = ProductionOverheadPeriod.Status.FINAL
        period.save(update_fields=["status"])
        self.client.force_login(self.owner)

        edit = self.client.post(self.url, {
            "action": "save_overhead",
            "item_id": item.pk,
            "period": "2026-12",
            "category": "rent",
            "description": "Diubah",
            "amount": "1",
        })
        delete = self.client.post(self.url, {"action": "delete_overhead", "item_id": item.pk})
        create = self._post_save(description="Item baru")

        self.assertEqual(edit.status_code, 302)
        self.assertEqual(delete.status_code, 302)
        self.assertEqual(create.status_code, 302)
        item.refresh_from_db()
        self.assertEqual(item.description, "Sewa final")
        self.assertTrue(ProductionOverheadItem.objects.filter(pk=item.pk).exists())
        self.assertEqual(ProductionOverheadItem.objects.filter(tenant=self.tenant).count(), 1)

    def test_owner_closes_month_and_allocates_pool_to_logging(self):
        self._make_logging_lot(
            number="LOG-1", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 5),
        )
        self._make_logging_lot(
            number="LOG-2", baglog_count=50, mixing_cost="50000",
            logging_cost="50000", process_date=date(2026, 12, 10),
        )
        self._item(description="Sewa Desember", amount="1500000")
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse("production-overhead-close"), {"month": "2026-12"},
        )

        self.assertEqual(response.status_code, 302)
        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        self.assertEqual(period.status, ProductionOverheadPeriod.Status.FINAL)
        self.assertEqual(period.baglog_count, 150)
        self.assertEqual(period.total_cost, Decimal("1500000.0000"))
        self.assertEqual(period.rate_per_baglog, Decimal("10000.00000000"))
        self.assertEqual(period.provisional_rate_per_baglog, Decimal("0.00000000"))
        self.assertEqual(period.provisional_total, Decimal("0.0000"))
        self.assertEqual(period.true_up_total, Decimal("1500000.0000"))
        allocations = list(period.allocations.order_by("logging__process_date"))
        self.assertEqual([row.amount for row in allocations], [Decimal("1000000.0000"), Decimal("500000.0000")])
        self.assertEqual(sum((row.amount for row in allocations), Decimal("0")), period.total_cost)
        self.assertTrue(all(row.provisional_amount == 0 for row in allocations))
        self.assertTrue(all(row.true_up_amount == row.amount for row in allocations))

        page = self.client.get(self.url, {"month": "2026-12"})
        self.assertContains(page, "Final · terkunci")
        self.assertContains(page, "Terkunci")
        self.assertNotContains(page, "Tambah overhead")
        with self.assertRaisesMessage(ValueError, "sudah ditutup"):
            self._make_logging_lot(
                number="LOG-3", baglog_count=10, mixing_cost="10000",
                logging_cost="10000", process_date=date(2026, 12, 15),
            )

    def test_preview_uses_latest_final_rate_as_provisional(self):
        self._make_logging_lot(
            number="LOG-PROV", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 5),
        )
        self._item(description="Sewa Desember", amount="150000")
        self._final_period(rate="1000", month=date(2026, 10, 1))
        self.client.force_login(self.owner)

        page = self.client.get(self.url, {"month": "2026-12"})

        preview = page.context["preview"]
        self.assertEqual(preview["previous_rate"], Decimal("1000.00000000"))
        self.assertEqual(preview["provisional_total"], Decimal("100000.0000"))
        self.assertEqual(preview["true_up_total"], Decimal("50000.0000"))
        self.assertEqual(preview["rows"][0]["provisional_amount"], Decimal("100000.0000"))
        self.assertContains(page, "True-up")

    def test_close_stores_provisional_and_true_up(self):
        self._make_logging_lot(
            number="LOG-TU", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 5),
        )
        self._item(description="Sewa Desember", amount="150000")
        self._final_period(rate="1000", month=date(2026, 10, 1))
        self.client.force_login(self.owner)

        self.client.post(reverse("production-overhead-close"), {"month": "2026-12"})

        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        allocation = period.allocations.get()
        self.assertEqual(period.provisional_rate_per_baglog, Decimal("1000.00000000"))
        self.assertEqual(period.provisional_total, Decimal("100000.0000"))
        self.assertEqual(period.true_up_total, Decimal("50000.0000"))
        self.assertEqual(allocation.provisional_amount, Decimal("100000.0000"))
        self.assertEqual(allocation.true_up_amount, Decimal("50000.0000"))

    def test_true_up_can_be_negative_when_provisional_exceeds_final(self):
        self._make_logging_lot(
            number="LOG-NEG", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 5),
        )
        self._item(description="Sewa Desember", amount="150000")
        self._final_period(rate="2000", month=date(2026, 10, 1))
        self.client.force_login(self.owner)

        self.client.post(reverse("production-overhead-close"), {"month": "2026-12"})

        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        self.assertEqual(period.provisional_total, Decimal("200000.0000"))
        self.assertEqual(period.true_up_total, Decimal("-50000.0000"))

    def test_close_requires_logging_and_owner_role(self):
        self._item(description="Sewa Desember", amount="1500000")
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse("production-overhead-close"), {"month": "2026-12"}, follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Belum ada Logging baglog pada bulan ini.")
        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        self.assertEqual(period.status, ProductionOverheadPeriod.Status.DRAFT)

        for role in (Membership.Role.ADMIN, Membership.Role.MANAGER):
            user = self.User.objects.create_user(f"close-{role}", password="SecurePass123!")
            Membership.objects.create(user=user, tenant=self.tenant, role=role)
            self.client.force_login(user)
            response = self.client.post(
                reverse("production-overhead-close"), {"month": "2026-12"},
            )
            self.assertEqual(response.status_code, 403)

    def test_close_uses_deterministic_residual_on_last_logging(self):
        for index in range(3):
            self._make_logging_lot(
                number=f"LOG-{index + 1}", baglog_count=100,
                mixing_cost="100000", logging_cost="100000",
                process_date=date(2026, 12, index + 1),
            )
        self._item(description="Pool kecil", amount="1000")
        self.client.force_login(self.owner)

        self.client.post(reverse("production-overhead-close"), {"month": "2026-12"})

        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        amounts = list(
            period.allocations.order_by("logging__process_date").values_list("amount", flat=True)
        )
        self.assertEqual(
            amounts,
            [Decimal("333.3333"), Decimal("333.3334"), Decimal("333.3333")],
        )
        self.assertEqual(sum(amounts, Decimal("0")), Decimal("1000.0000"))

    def test_close_is_isolated_per_tenant(self):
        self._item(description="Sewa tenant satu", amount="1500000")
        self.client.force_login(self.other_owner)

        response = self.client.post(
            reverse("production-overhead-close"), {"month": "2026-12"},
        )

        self.assertEqual(response.status_code, 302)
        period = ProductionOverheadPeriod.objects.get(tenant=self.tenant, period=date(2026, 12, 1))
        self.assertEqual(period.status, ProductionOverheadPeriod.Status.DRAFT)
        self.assertFalse(period.allocations.exists())
        self.assertFalse(
            ProductionOverheadPeriod.objects.filter(tenant=self.other_tenant).exists()
        )

    def test_other_tenant_cannot_read_edit_or_delete_item(self):
        other_item = self._item(tenant=self.other_tenant, description="Sewa tenant lain")
        self.client.force_login(self.owner)

        page = self.client.get(self.url, {"month": "2026-12"})
        edit = self.client.post(self.url, {
            "action": "save_overhead",
            "item_id": other_item.pk,
            "period": "2026-12",
            "category": "rent",
            "description": "Diambil alih",
            "amount": "1",
        })
        delete = self.client.post(self.url, {"action": "delete_overhead", "item_id": other_item.pk})

        self.assertNotContains(page, "Sewa tenant lain")
        self.assertEqual(edit.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        other_item.refresh_from_db()
        self.assertEqual(other_item.description, "Sewa tenant lain")

    def test_operator_and_manager_cannot_open_page(self):
        user_model = get_user_model()
        for role in (Membership.Role.OPERATOR, Membership.Role.MANAGER):
            user = user_model.objects.create_user(f"user-{role}", password="SecurePass123!")
            Membership.objects.create(user=user, tenant=self.tenant, role=role)
            self.client.force_login(user)
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 403)

    def test_page_requires_feature_entitlement(self):
        PlanFeature.objects.filter(
            plan=self.basic, feature__code="production-overhead",
        ).delete()
        self.client.force_login(self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_rejects_zero_amount_without_creating_item(self):
        self.client.force_login(self.owner)

        response = self._post_save(amount="0")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(ProductionOverheadItem.objects.filter(tenant=self.tenant).exists())
