"""Tes laporan HPP per lot dan ekspornya."""

from datetime import date
from decimal import Decimal

from django.urls import reverse

from .base import _TenantApplicationTestCase
from .base import *  # noqa: F401,F403


class HppReportTests(_TenantApplicationTestCase):
    def setUp(self):
        super().setUp()
        self.report_url = reverse("hpp-report")

    def test_report_shows_snapshot_hpp_for_selected_month(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        self.client.force_login(self.owner)

        response = self.client.get(self.report_url, {"month": "2026-12"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, allocation.lot_number)
        self.assertContains(response, "Rp 100.000")
        self.assertContains(response, "Rp 1.000")
        self.assertContains(response, 'role="tablist"')
        self.assertContains(response, 'aria-controls="hpp-lot-panel"')
        self.assertContains(response, 'aria-controls="hpp-months-panel"')
        self.assertContains(response, 'role="tabpanel"')
        self.assertEqual(response.context["summary"].total_cost, Decimal("100000"))
        self.assertEqual(response.context["summary"].cost_per_baglog, Decimal("1000"))
        self.assertEqual(response.context["rows"][0].source_cost, Decimal("100000"))
        self.assertEqual(response.context["rows"][0].overhead_cost, Decimal("0"))

    def test_final_overhead_is_added_to_lot_hpp(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        logging = self._make_logging_lot(
            number="LOG-HPP", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 10),
        )
        SterilizationInput.objects.create(
            run=allocation.run.source_run, logging=logging,
            loaded_count=100, reject_count=0, good_count=100,
            source_cost_per_baglog=Decimal("1000"),
            input_cost=Decimal("100000"),
        )
        period = ProductionOverheadPeriod.objects.create(
            tenant=self.tenant, period=date(2026, 12, 1),
        )
        ProductionOverheadItem.objects.create(
            tenant=self.tenant, period=period, category=ProductionOverheadItem.Category.RENT,
            description="Sewa Desember", amount=Decimal("100000"), created_by=self.owner,
        )
        self.client.force_login(self.owner)

        close = self.client.post(
            reverse("production-overhead-close"), {"month": "2026-12"},
        )
        response = self.client.get(self.report_url, {"month": "2026-12"})

        self.assertEqual(close.status_code, 302)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["rows"][0].overhead_cost, Decimal("100000.0000"))
        self.assertEqual(response.context["rows"][0].total_cost, Decimal("200000.0000"))
        self.assertEqual(response.context["summary"].overhead_cost, Decimal("100000.0000"))
        self.assertEqual(response.context["summary"].total_cost, Decimal("200000.0000"))
        self.assertEqual(response.context["summary"].cost_per_baglog, Decimal("2000.0000"))
        self.assertContains(response, "Overhead")

        excel = self.client.get(
            reverse("hpp-report-excel"), {"month": "2026-12"},
        )
        lots = load_workbook(BytesIO(excel.content))["HPP Lot"]
        self.assertEqual(lots["K6"].value, 100000)
        self.assertEqual(lots["L6"].value, 200000)

    def test_provisional_overhead_uses_latest_final_rate_until_closed(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        logging = self._make_logging_lot(
            number="LOG-PROV", baglog_count=100, mixing_cost="100000",
            logging_cost="100000", process_date=date(2026, 12, 10),
        )
        SterilizationInput.objects.create(
            run=allocation.run.source_run, logging=logging,
            loaded_count=100, reject_count=0, good_count=100,
            source_cost_per_baglog=Decimal("1000"),
            input_cost=Decimal("100000"),
        )
        ProductionOverheadPeriod.objects.create(
            tenant=self.tenant, period=date(2026, 10, 1),
            status=ProductionOverheadPeriod.Status.FINAL,
            baglog_count=100, total_cost=Decimal("100000"),
            rate_per_baglog=Decimal("1000"), finalized_by=self.owner,
        )
        period = ProductionOverheadPeriod.objects.create(
            tenant=self.tenant, period=date(2026, 12, 1),
        )
        ProductionOverheadItem.objects.create(
            tenant=self.tenant, period=period, category=ProductionOverheadItem.Category.RENT,
            description="Sewa Desember", amount=Decimal("150000"), created_by=self.owner,
        )
        self.client.force_login(self.owner)

        before = self.client.get(self.report_url, {"month": "2026-12"})
        self.assertEqual(before.context["rows"][0].overhead_cost, Decimal("100000.0000"))
        self.assertEqual(before.context["rows"][0].total_cost, Decimal("200000.0000"))
        self.assertContains(before, "provisional")

        self.client.post(reverse("production-overhead-close"), {"month": "2026-12"})
        after = self.client.get(self.report_url, {"month": "2026-12"})
        self.assertEqual(after.context["rows"][0].overhead_cost, Decimal("150000.0000"))
        self.assertEqual(after.context["rows"][0].total_cost, Decimal("250000.0000"))
        self.assertEqual(after.context["summary"].cost_per_baglog, Decimal("2500.0000"))

    def test_monthly_average_is_weighted_by_good_baglogs(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        variety = Variety.objects.create(
            tenant=self.tenant, name="Tiram Mahal", code="tiram-mahal",
        )
        second_run = InoculationRun.objects.create(
            tenant=self.tenant, source_run=allocation.run.source_run,
            process_date=date(2026, 12, 11), baglog_count=50, good_count=50,
            total_cost=Decimal("100000"),
        )
        InoculationAllocation.objects.create(
            run=second_run, variety=variety, baglog_count=50, good_count=50,
            seed_material=allocation.seed_material, seed_quantity=Decimal("1"),
            seed_unit_cost=Decimal("0"), seed_cost=Decimal("0"),
            source_cost=Decimal("100000"), shared_material_cost=Decimal("0"),
            total_cost=Decimal("100000"), cost_per_baglog=Decimal("2000"),
            reject_memo=Decimal("0"),
        )
        self.client.force_login(self.owner)

        response = self.client.get(self.report_url, {"month": "2026-12"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["summary"].good_count, 150)
        self.assertEqual(response.context["summary"].total_cost, Decimal("200000"))
        self.assertEqual(
            response.context["summary"].cost_per_baglog, Decimal("1333.3333"),
        )

    def test_report_does_not_show_other_month(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=50, process_date=date(2026, 12, 10),
        )
        self.client.force_login(self.owner)

        response = self.client.get(self.report_url, {"month": "2026-11"})

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, allocation.lot_number)
        self.assertContains(response, "Belum ada lot Inokulasi pada bulan ini.")
        self.assertEqual(response.context["summary"].total_cost, Decimal("0"))

    def test_report_is_limited_to_current_tenant(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        self.client.force_login(self.other_owner)

        response = self.client.get(self.report_url, {"month": "2026-12"})

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, allocation.lot_number)
        self.assertEqual(response.context["summary"].total_cost, Decimal("0"))

        excel = self.client.get(
            reverse("hpp-report-excel"), {"month": "2026-12"},
        )
        lots = load_workbook(BytesIO(excel.content))["HPP Lot"]
        self.assertNotEqual(lots["B6"].value, allocation.lot_number)
        self.assertEqual(lots["D6"].value, 0)

    def test_operator_cannot_open_report(self):
        operator = self.User.objects.create_user("operator", password="SecurePass123!")
        Membership.objects.create(
            user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR,
        )
        self.client.force_login(operator)

        response = self.client.get(self.report_url)

        self.assertEqual(response.status_code, 403)

    def test_report_requires_feature_entitlement(self):
        PlanFeature.objects.filter(
            plan=self.basic, feature__code="hpp-report",
        ).delete()
        self.client.force_login(self.owner)

        response = self.client.get(self.report_url)

        self.assertEqual(response.status_code, 403)

    def test_pdf_export_returns_pdf(self):
        self._make_ready_baglog_stock(count=100, process_date=date(2026, 12, 10))
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("hpp-report-pdf"), {"month": "2026-12"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))
        self.assertIn("hpp-2026-12.pdf", response["Content-Disposition"])

    def test_excel_export_contains_lot_and_monthly_summary(self):
        _, allocation, _ = self._make_ready_baglog_stock(
            count=100, process_date=date(2026, 12, 10),
        )
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("hpp-report-excel"), {"month": "2026-12"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        workbook = load_workbook(BytesIO(response.content))
        lots = workbook["HPP Lot"]
        monthly = workbook["Rekap Bulanan"]
        self.assertEqual(lots["A5"].value, "Tanggal")
        self.assertEqual(lots["B6"].value, allocation.lot_number)
        self.assertEqual(lots["K6"].value, 0)
        self.assertEqual(lots["L6"].value, 100000)
        self.assertEqual(monthly["A2"].value, "Desember 2026")
        self.assertEqual(monthly["D2"].value, 100000)
