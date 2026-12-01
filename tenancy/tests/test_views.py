from decimal import Decimal
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from openpyxl import Workbook, load_workbook
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from ..models import (
    BaglogInvoice, BaglogInvoiceLine, BaglogLocation, BaglogOrder, BaglogOrderLine, BaglogPayment, BaglogRack, BaglogRackStockMovement, BaglogReservation, BaglogReservationMovement, BaglogSalePrice, Customer, Feature, InoculationAllocation, InoculationPreset, InoculationPresetLine, InoculationPresetVersion, InoculationRun, InoculationRunMaterial, MachineEnergyRate, Material, MaterialBalance, MaterialMovement, MaterialPhase, MaterialUse, Membership,
    BaglogLogging, BaglogLoggingMaterial, MixingBatch, MixingRecipe, MixingRecipeLine, MixingRecipeVersion, Plan, PlanFeature, ProductionMachine, SterilizationInput, SterilizationRun, Subscription, Tenant, TenantCustomer, TenantFeatureAddon, UnitOfMeasure, Variety,
)
from ..services import feature_enabled
from ..domain.material_import import HEADERS, confirm_import, make_template, preview_workbook, sign_preview
from ..templatetags.querystring import querystring
from ..templatetags.number_format import angka_ringkas, rupiah


def create_material(*, phases=(), **kwargs):
    material = Material.objects.create(**kwargs)
    if phases:
        material.production_phases.set(phases)
    return material


class TenantApplicationTests(TestCase):
    def setUp(self):
        call_command("seed_catalog", verbosity=0)
        self.User = get_user_model()
        self.owner = self.User.objects.create_user("owner", password="SecurePass123!")
        self.other_owner = self.User.objects.create_user("other-owner", password="SecurePass123!")
        self.platform = self.User.objects.create_superuser("platform", "platform@example.test", "SecurePass123!")
        self.tenant = Tenant.objects.create(name="Kebun Satu", slug="kebun-satu", status=Tenant.Status.ACTIVE)
        self.other_tenant = Tenant.objects.create(name="Kebun Dua", slug="kebun-dua", status=Tenant.Status.ACTIVE)
        Membership.objects.create(user=self.owner, tenant=self.tenant, role=Membership.Role.OWNER)
        Membership.objects.create(user=self.other_owner, tenant=self.other_tenant, role=Membership.Role.OWNER)
        self.basic = Plan.objects.get(code=Plan.Code.BASIC)
        Subscription.objects.create(tenant=self.tenant, plan=self.basic, status=Subscription.Status.ACTIVE)
        Subscription.objects.create(tenant=self.other_tenant, plan=self.basic, status=Subscription.Status.ACTIVE)
        self.unit = UnitOfMeasure.objects.create(tenant=self.tenant, code="kg", name="Kilogram")
        self.material = create_material(tenant=self.tenant, name="Serbuk kayu", unit=self.unit)
        MaterialBalance.objects.create(
            material=self.material,
            on_hand=Decimal("5.0000"),
            average_unit_cost=Decimal("3000.00000000"),
            inventory_value=Decimal("15000.00000000"),
        )

    def test_mixing_material_cost_estimate_uses_global_parser_and_updates_live(self):
        from pathlib import Path

        app_js = (Path(__file__).resolve().parent.parent / "static/tenancy/app.js").read_text()
        picker = app_js.split("Alpine.data('materialPicker'", 1)[1]
        self.assertIn("window.Angka.multiplyRounded(row.quantity,material.unit_cost)", picker)
        self.assertIn("multiplyRounded(left,right)", app_js)
        self.assertIn("recalculate(row,value)", picker)
        self.assertIn("@input=\"recalculate(row,$event.target.value)\"", (Path(__file__).resolve().parent.parent / "templates/tenancy/partials/material_picker_rows.html").read_text())
        picker_template = (Path(__file__).resolve().parent.parent / "templates/tenancy/partials/material_picker_rows.html").read_text()
        self.assertIn("@angka:input", picker_template)
        self.assertIn(':readonly="quantityLocked(row)"', picker_template)
        self.assertIn("quantityLocked(row)", picker)
        self.assertIn("row.materialId===String(recipe?.reference_material_id)", picker)
        self.assertIn("recipeBaseLines", picker)
        self.assertIn("(baseScaled*referenceValue+referenceBase/2n)/referenceBase", picker)
        self.assertIn('data-recipe-locked="quantityLocked(row)', picker_template)
        self.assertIn("qty-locked", picker_template)
        self.assertIn('data-cost-summary-value="formula"', (Path(__file__).resolve().parent.parent / "templates/tenancy/partials/production_cost_summary.html").read_text())
        self.assertIn("total ÷ ${quantity.toString()} ${quantityLabel}", picker)
        self.assertIn("(totalCost+quantity/2n)/quantity", picker)
        self.assertIn("trimDecimalZeros", app_js)
        self.assertIn("if(this.batchMode||this.loggingMode||this.sterilizationMode||this.inoculationMode)this.totalCost()", app_js)
        self.assertIn("if(this.loggingMode||this.sterilizationMode||this.inoculationMode)this.totalCost()", app_js)

    def test_sterilization_preview_rounds_scaled_cost_through_shared_rupiah_formatter(self):
        from pathlib import Path

        app_js = (Path(__file__).resolve().parent.parent / "static/tenancy/app.js").read_text()
        self.assertIn("roundScaled(value,scale)", app_js)
        self.assertIn("const display=value=>this.formatRupiah(window.Angka.roundScaled(value,4))", app_js)
        self.assertIn("this.updateCostSummary(root,{previous:inputCost,materials:materialCost*10000n,machine:null,total,quantity:good,quantityLabel:'baglog baik',goodLabel:'baglog baik'})", app_js)
        self.assertIn("const total=inputCost+materialCost*10000n", app_js)

    def test_shared_number_parser_accepts_decimal_dot_and_comma(self):
        from core.angka import parse_angka

        self.assertEqual(parse_angka("0.5"), Decimal("0.5"))
        self.assertEqual(parse_angka("0,5"), Decimal("0.5"))
        self.assertEqual(parse_angka("1.234"), Decimal("1234"))
        self.assertEqual(parse_angka("1,234"), Decimal("1.234"))

    def test_shared_number_format_removes_trailing_decimal_zeroes(self):
        cases = [
            (Decimal("1.2300"), "1,23"), (Decimal("1.0000"), "1"),
            (Decimal("0.0000"), "0"), (Decimal("12345.6700"), "12.345,67"),
            (Decimal("-0.5000"), "-0,5"), (Decimal("1000"), "1.000"),
            (Decimal("1234567.0000"), "1.234.567"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(angka_ringkas(value), expected)

    def test_production_setup_wizard_saves_each_step_and_completes(self):
        self.tenant.reviewed_at = timezone.now()
        self.tenant.save(update_fields=["reviewed_at"])
        self.client.force_login(self.owner)
        dashboard = self.client.get("/workspace/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, "0 dari 4 langkah selesai")
        self.assertContains(dashboard, "Lanjutkan penyiapan")

        page = self.client.get("/settings/production-setup/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "LANGKAH 1 DARI 4")
        self.assertContains(page, 'data-open-on-load="true"')
        self.assertNotContains(page, "Tiram Coklat")

        saved_source = self.client.post("/settings/production-setup/", {
            "step": "1", "seed_sourcing": "purchased",
        })
        self.assertRedirects(saved_source, "/settings/production-setup/?step=2")
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.seed_sourcing, Tenant.SeedSourcing.PURCHASED)
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.VARIETIES)
        self.assertIsNone(self.tenant.production_setup_completed_at)

        varieties_page = self.client.get("/settings/production-setup/?step=2")
        self.assertEqual(varieties_page.status_code, 200)
        self.assertContains(varieties_page, "LANGKAH 2 DARI 4")
        self.assertContains(varieties_page, "Tiram Putih")
        self.assertContains(varieties_page, "Tiram Coklat")
        self.assertContains(varieties_page, "Jamur Kuping")
        self.assertContains(varieties_page, 'data-angka="int"')

        payload = {
            "step": "2",
            "varieties-TOTAL_FORMS": "3",
            "varieties-INITIAL_FORMS": "0",
            "varieties-MIN_NUM_FORMS": "0",
            "varieties-MAX_NUM_FORMS": "100",
            "varieties-0-selected": "on",
            "varieties-0-name": "Tiram Putih",
            "varieties-0-code": "tiram-putih",
            "varieties-0-incubation_days": "45",
            "varieties-1-name": "Tiram Coklat",
            "varieties-1-code": "tiram-coklat",
            "varieties-2-selected": "on",
            "varieties-2-name": "Jamur Lokal",
            "varieties-2-code": "jamur-lokal",
        }
        saved_varieties = self.client.post("/settings/production-setup/", payload)
        self.assertRedirects(saved_varieties, "/settings/production-setup/?step=3")
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.MATERIALS)
        self.assertIsNone(self.tenant.production_setup_completed_at)
        selected = list(Variety.objects.filter(tenant=self.tenant, is_active=True).order_by("code"))
        self.assertEqual([item.code for item in selected], ["jamur-lokal", "tiram-putih"])
        self.assertEqual(Variety.objects.get(tenant=self.tenant, code="tiram-putih").incubation_days, 45)
        self.assertIsNone(Variety.objects.get(tenant=self.tenant, code="jamur-lokal").incubation_days)

        materials_page = self.client.get("/settings/production-setup/?step=3")
        self.assertContains(materials_page, "Kesiapan bahan produksi")
        self.assertContains(materials_page, "Serbuk kayu")
        self.assertContains(materials_page, "Belum lengkap")

        saved_materials = self.client.post("/settings/production-setup/", {"step": "3"})
        self.assertRedirects(saved_materials, "/settings/production-setup/?step=4")
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.SUMMARY)

        summary = self.client.get("/settings/production-setup/?step=4")
        self.assertContains(summary, "Ringkasan penyiapan")
        self.assertContains(summary, "Membeli dari pemasok")
        self.assertContains(summary, "Tiram Putih")

        completed = self.client.post("/settings/production-setup/", {"step": "4", "action": "complete"})
        self.assertRedirects(completed, "/workspace/")
        self.tenant.refresh_from_db()
        self.assertIsNotNone(self.tenant.production_setup_completed_at)
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.SUMMARY)
        self.assertNotContains(self.client.get("/workspace/"), "langkah selesai")

    def test_production_setup_rejects_cross_tenant_or_duplicate_varieties_atomically(self):
        foreign = Variety.objects.create(tenant=self.other_tenant, name="Jamur Tetangga", code="jamur-tetangga")
        self.client.force_login(self.owner)
        payload = {
            "step": "2",
            "varieties-TOTAL_FORMS": "1",
            "varieties-INITIAL_FORMS": "0",
            "varieties-MIN_NUM_FORMS": "0",
            "varieties-MAX_NUM_FORMS": "100",
            "varieties-0-variety_id": str(foreign.pk),
            "varieties-0-selected": "on",
            "varieties-0-name": "Manipulasi",
            "varieties-0-code": "manipulasi",
        }
        response = self.client.post("/settings/production-setup/", payload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jenis jamur tidak ditemukan pada tenant ini.")
        self.assertFalse(Variety.objects.filter(tenant=self.tenant).exists())
        self.tenant.refresh_from_db()
        self.assertIsNone(self.tenant.production_setup_completed_at)

        payload = {
            "step": "2",
            "varieties-TOTAL_FORMS": "2",
            "varieties-INITIAL_FORMS": "0",
            "varieties-MIN_NUM_FORMS": "0",
            "varieties-MAX_NUM_FORMS": "100",
            "varieties-0-selected": "on",
            "varieties-0-name": "Tiram Putih",
            "varieties-0-code": "tiram-putih",
            "varieties-1-selected": "on",
            "varieties-1-name": "Jamur Duplikat",
            "varieties-1-code": "tiram-putih",
        }
        response = self.client.post("/settings/production-setup/", payload)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Variety.objects.filter(tenant=self.tenant).exists())
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.SEED_SOURCING)

    def test_production_setup_can_skip_varieties_but_blocks_completion(self):
        self.client.force_login(self.owner)
        self.client.post("/settings/production-setup/", {"step": "1", "seed_sourcing": "purchased"})
        skipped = self.client.post("/settings/production-setup/", {"step": "2", "action": "skip"})
        self.assertRedirects(skipped, "/settings/production-setup/?step=3")
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.MATERIALS)

        advanced = self.client.post("/settings/production-setup/", {"step": "3"})
        self.assertRedirects(advanced, "/settings/production-setup/?step=4")

        blocked = self.client.post("/settings/production-setup/", {"step": "4", "action": "complete"}, follow=True)
        self.assertEqual(blocked.redirect_chain[-1][0], "/settings/production-setup/?step=2")
        self.assertContains(blocked, "Pilih setidaknya satu jenis jamur")
        self.tenant.refresh_from_db()
        self.assertIsNone(self.tenant.production_setup_completed_at)
        self.assertFalse(Variety.objects.filter(tenant=self.tenant).exists())

    def test_variety_settings_saves_without_completing_the_wizard(self):
        self.client.force_login(self.owner)
        page = self.client.get("/settings/varieties/")
        self.assertContains(page, "Kelola jenis jamur yang dibudidayakan tenant")

        response = self.client.post("/settings/varieties/", {
            "varieties-TOTAL_FORMS": "1",
            "varieties-INITIAL_FORMS": "0",
            "varieties-MIN_NUM_FORMS": "0",
            "varieties-MAX_NUM_FORMS": "100",
            "varieties-0-selected": "on",
            "varieties-0-name": "Tiram Putih",
            "varieties-0-code": "tiram-putih",
        })
        self.assertRedirects(response, "/settings/varieties/")
        self.assertTrue(Variety.objects.filter(tenant=self.tenant, code="tiram-putih", is_active=True).exists())
        self.tenant.refresh_from_db()
        self.assertIsNone(self.tenant.production_setup_completed_at)
        self.assertEqual(self.tenant.production_setup_step, Tenant.SetupStep.SEED_SOURCING)

    def test_dashboard_checklist_counts_classified_materials(self):
        use = MaterialUse.objects.create(tenant=self.tenant, code=MaterialUse.Kind.BAGLOG, name="Baglog")
        phase = MaterialPhase.objects.create(tenant=self.tenant, code=MaterialPhase.Code.LOGGING, name="Logging")
        create_material(
            tenant=self.tenant, name="Cincin Baglog", unit=self.unit,
            kind=Material.Kind.RAW, material_use=use, phases=[phase],
        )
        Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        self.tenant.seed_sourcing = Tenant.SeedSourcing.PURCHASED
        self.tenant.reviewed_at = timezone.now()
        self.tenant.save(update_fields=["seed_sourcing", "reviewed_at"])
        self.client.force_login(self.owner)

        page = self.client.get("/workspace/")
        self.assertContains(page, "3 dari 4 langkah selesai")
        self.assertContains(page, "1 dari 2 bahan siap")
        self.assertContains(page, "Konfirmasi")

    def test_stock_value_metrics_render_as_indonesian_rupiah(self):
        self.client.force_login(self.owner)
        stock_page = self.client.get("/stock/materials/")
        dashboard_page = self.client.get("/workspace/")
        self.assertEqual(stock_page.status_code, 200)
        self.assertEqual(dashboard_page.status_code, 200)
        self.assertContains(stock_page, "Rp 15.000")
        self.assertContains(dashboard_page, "Rp 15.000")
        self.assertNotContains(stock_page, "15000.0000")
        self.assertNotContains(dashboard_page, "15000.0000")

    def test_rupiah_metric_format_has_thousands_separator_and_no_decimals(self):
        self.assertEqual(rupiah(Decimal("1234567.8900")), "Rp 1.234.568")
        self.assertEqual(rupiah(Decimal("0.0000")), "Rp 0")

    def test_metric_partial_formats_numeric_values_and_keeps_text_values(self):
        from django.template.loader import render_to_string
        html = render_to_string("tenancy/partials/metric.html", {"label": "Total", "value": Decimal("1234567.5000"), "detail": "Detail"})
        self.assertIn("1.234.567,5", html)
        self.assertNotIn("1234567.5000", html)
        html = render_to_string("tenancy/partials/metric.html", {"label": "Workspace", "value": "Kebun Satu", "detail": "Detail"})
        self.assertIn("Kebun Satu", html)

    def test_material_use_options_are_tenant_scoped_and_material_form_omits_active(self):
        from ..forms import MaterialForm
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.create(tenant=self.tenant, code=code, name=name)
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.create(tenant=self.tenant, code=code, name=name)
        other_use = MaterialUse.objects.create(tenant=self.other_tenant, code="baglog", name="Baglog")
        form = MaterialForm(tenant=self.tenant)
        self.assertEqual(set(form.fields["material_use"].queryset.values_list("code", flat=True)), {"baglog", "seed", "both"})
        self.assertNotIn("is_active", form.fields)
        self.assertFalse(form.fields["material_use"].required)
        self.assertEqual(set(form.fields["production_phases"].queryset.values_list("code", flat=True)), {"mixing", "logging", "sterilization", "inoculation"})
        self.assertFalse(form.fields["production_phases"].required)
        self.assertNotIn(other_use, form.fields["material_use"].queryset)

    def test_material_form_accepts_per_baglog_rule_only_for_logging_raw_material(self):
        from ..forms import MaterialForm

        use = MaterialUse.objects.create(tenant=self.tenant, code="baglog", name="Baglog")
        logging_phase = MaterialPhase.objects.create(tenant=self.tenant, code="logging", name="Logging")
        mixing_phase = MaterialPhase.objects.create(tenant=self.tenant, code="mixing", name="Mixing")
        data = {
            "name": "Tali Baglog", "kind": Material.Kind.RAW, "unit": str(self.unit.pk),
            "material_use": str(use.pk), "production_phases": [str(logging_phase.pk)],
            "follows_baglog_count": "on", "quantity_per_baglog": "0,25",
            "minimum_stock": "0", "unit_price": "0",
        }
        form = MaterialForm(data, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        material = form.save()
        self.assertEqual(set(material.production_phases.values_list("code", flat=True)), {"logging"})
        self.assertTrue(material.follows_baglog_count)
        self.assertEqual(material.quantity_per_baglog, Decimal("0.2500"))

        invalid = {**data, "name": "Cincin Salah Fase", "production_phases": [str(mixing_phase.pk)]}
        form = MaterialForm(invalid, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("follows_baglog_count", form.errors)

    def test_material_can_be_used_in_inoculation_and_logging(self):
        from ..forms import MaterialForm
        from ..domain.material_filters import inoculation_materials, logging_materials

        use = MaterialUse.objects.create(tenant=self.tenant, code="both", name="Keduanya")
        inoculation = MaterialPhase.objects.create(tenant=self.tenant, code="inoculation", name="Inokulasi")
        logging = MaterialPhase.objects.create(tenant=self.tenant, code="logging", name="Logging")
        form = MaterialForm({
            "name": "Majun", "kind": Material.Kind.SUPPORT, "unit": str(self.unit.pk),
            "material_use": str(use.pk),
            "production_phases": [str(inoculation.pk), str(logging.pk)],
            "minimum_stock": "0", "unit_price": "0",
        }, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        material = form.save()
        self.assertEqual(material.kind, Material.Kind.SUPPORT)
        self.assertEqual(material.production_phase_codes, {"inoculation", "logging"})
        self.assertEqual(set(inoculation_materials(self.tenant)), {material})
        self.assertEqual(set(logging_materials(self.tenant)), {material})

    def test_material_seed_variety_mapping_is_tenant_scoped_and_inoculation_locks_match(self):
        from ..forms.inoculation import InoculationRunForm

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        white = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        brown = Variety.objects.create(tenant=self.tenant, name="Tiram Coklat", code="tiram-coklat")
        mapped = create_material(tenant=self.tenant, name="Bibit F2 Tiram Putih", unit=self.unit, material_use=use, phases=[phase], seed_variety=white)
        generic = create_material(tenant=self.tenant, name="Bibit F2 Umum", unit=self.unit, material_use=use, phases=[phase])
        self.assertEqual(list(white.seed_materials.all()), [mapped])
        form = InoculationRunForm(tenant=self.tenant)
        white_field = form[f"seed_material_{white.pk}"]
        brown_field = form[f"seed_material_{brown.pk}"]
        self.assertEqual(white_field.value(), str(mapped.pk))
        self.assertEqual(white_field.field.widget.attrs["data-seed-locked"], "true")
        self.assertEqual(white_field.field.widget.attrs.get("disabled"), "disabled")
        rendered = str(white_field)
        self.assertIn('disabled="disabled"', rendered)
        self.assertIn(f'value="{mapped.pk}" selected', rendered)
        self.assertNotIn(generic.name, rendered)
        self.assertEqual([key for key, _ in white_field.field.choices if key], [str(mapped.pk)])
        self.assertNotIn("data-seed-locked", brown_field.field.widget.attrs)
        self.assertIn((str(generic.pk), generic.name), brown_field.field.choices)
        other_variety = Variety.objects.create(tenant=self.other_tenant, name="Jenis Asing", code="jenis-asing")
        with self.assertRaisesMessage(ValueError, "tenant yang sama"):
            create_material(tenant=self.tenant, name="Bibit Asing", unit=self.unit, material_use=use, phases=[phase], seed_variety=other_variety)

    def test_material_rejects_cross_tenant_use_classification(self):
        other_use = MaterialUse.objects.create(tenant=self.other_tenant, code="baglog", name="Baglog")
        material = Material(tenant=self.tenant, name="Bahan silang", unit=self.unit, material_use=other_use)
        with self.assertRaises(ValueError):
            material.save()

    def test_seed_sourcing_is_operational_setting_separate_from_package_entitlement(self):
        self.client.force_login(self.owner)
        url = "/settings/seed-production/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["seed_module_available"])
        self.assertContains(response, "Hak memakai fitur Produksi Bibit ditentukan oleh paket langganan.")
        self.assertContains(response, 'value="purchased"')
        self.assertNotContains(response, 'value="own"')
        response = self.client.post(url, {"save_seed_sourcing": "1", "seed_sourcing": "own"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("seed_sourcing", response.context["form"].errors)
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.seed_sourcing, "")
        response = self.client.post(url, {"save_seed_sourcing": "1", "seed_sourcing": "purchased"})
        self.assertEqual(response.status_code, 302)
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.seed_sourcing, Tenant.SeedSourcing.PURCHASED)

        pro = Plan.objects.get(code=Plan.Code.PRO)
        self.tenant.subscriptions.update(plan=pro)
        response = self.client.get(url)
        self.assertTrue(response.context["seed_module_available"])
        self.assertContains(response, 'value="own"')
        self.assertContains(response, 'value="both"')
        response = self.client.post(url, {"save_seed_sourcing": "1", "seed_sourcing": "both"})
        self.assertEqual(response.status_code, 302)
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.seed_sourcing, Tenant.SeedSourcing.BOTH)

        material_uses = {option.code: option for option in self.tenant.material_uses.all()}
        response = self.client.post(url, {
            "save_material_uses": "1",
            f"material_use_{self.material.pk}": material_uses["both"].pk,
            f"production_phases_{self.material.pk}": [str(self.tenant.material_phases.get(code="mixing").pk)],
        })
        self.assertEqual(response.status_code, 302)
        self.material.refresh_from_db()
        self.assertEqual(self.material.material_use, material_uses["both"])
        self.assertEqual(set(self.material.production_phases.values_list("code", flat=True)), {"mixing"})
        self.client.force_login(self.other_owner)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["seed_module_available"])
        self.assertNotContains(response, 'value="own"')

    def _material_excel(self, data_rows):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Bahan"
        sheet.append(HEADERS)
        for row in data_rows:
            sheet.append(row)
        output = BytesIO()
        workbook.save(output)
        return output.getvalue()

    def test_material_import_template_and_preview_include_use_and_phase(self):
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.create(tenant=self.tenant, code=code, name=name)
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.create(tenant=self.tenant, code=code, name=name)
        content = make_template(self.tenant)
        self.assertTrue(content.startswith(b"PK"))
        workbook = load_workbook(BytesIO(content))
        sheet = workbook["Bahan"]
        self.assertEqual(len(sheet.data_validations.dataValidation), 5)
        validation_ranges = {validation.sqref.__str__(): validation.formula1 for validation in sheet.data_validations.dataValidation}
        self.assertIn("B2:B1001", validation_ranges)
        self.assertIn("C2:C1001", validation_ranges)
        self.assertIn("G2:G1001", validation_ranges)
        self.assertIn("H2:H1001", validation_ranges)
        self.assertIn("I2:I1001", validation_ranges)
        self.assertIn("Referensi", workbook.sheetnames)

    def test_material_import_is_tenant_scoped_and_posts_opening_stock(self):
        from ..models import MaterialUse, MaterialPhase
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        content = self._material_excel([["Dedak impor", "Bahan baku", "kg", 1, 2500, 10, "", ""]])
        upload = SimpleUploadedFile("materials.xlsx", content)
        rows = preview_workbook(upload, self.tenant)
        self.assertEqual(rows[0]["errors"], [])
        imported = confirm_import(sign_preview(rows, self.tenant), self.tenant, self.owner)
        self.assertEqual(len(imported), 1)
        material = imported[0]
        self.assertEqual(material.balance.on_hand, Decimal("10"))
        self.assertEqual(material.balance.inventory_value, Decimal("25000"))
        self.assertEqual(MaterialMovement.objects.get(material=material).kind, MaterialMovement.Kind.OPENING)
        with self.assertRaises(ValueError):
            confirm_import(sign_preview(rows, self.tenant), self.other_tenant, self.other_owner)

    def test_material_import_accepts_two_phases(self):
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        content = self._material_excel([[
            "Majun impor", "Bahan pendukung", "kg", 0, 100, 0,
            "Keduanya", "Inokulasi", "Logging",
        ]])
        rows = preview_workbook(SimpleUploadedFile("materials.xlsx", content), self.tenant)
        self.assertEqual(rows[0]["errors"], [])
        self.assertEqual(rows[0]["phase_label"], "Inokulasi, Logging")
        imported = confirm_import(sign_preview(rows, self.tenant), self.tenant, self.owner)
        self.assertEqual(imported[0].production_phase_codes, {"inoculation", "logging"})

    def test_material_import_preview_is_available_to_operator_but_confirmation_is_not(self):
        operator = self.User.objects.create_user("operator", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR)
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        self.client.force_login(operator)
        template_response = self.client.get("/stock/materials/import/template/")
        preview_response = self.client.post("/stock/materials/import/", {"file": SimpleUploadedFile("materials.xlsx", self._material_excel([["Bahan", "Bahan baku", "kg", 0, 100, 2, "", ""]]))})
        confirm_response = self.client.post("/stock/materials/import/confirm/")
        self.assertEqual(template_response.status_code, 200)
        self.assertEqual(preview_response.status_code, 200)
        self.assertEqual(confirm_response.status_code, 403)
        self.assertTrue(preview_response.context["can_confirm_import"] is False)

    def test_template_number_filters_are_registered_and_usable(self):
        from django.template import engines
        template = engines["django"].from_string("{% load number_format %}{{ value|angka_ringkas }}|{{ value|rupiah }}")
        self.assertEqual(template.render({"value": Decimal("1200.50")}), "1.200,5|Rp 1.201")

    def test_templates_do_not_use_inconsistent_builtin_number_formatters(self):
        from pathlib import Path

        templates = Path(__file__).resolve().parent.parent / "templates"
        for template_path in templates.rglob("*.html"):
            with self.subTest(template=template_path.relative_to(templates)):
                contents = template_path.read_text()
                self.assertNotIn("floatformat", contents)
                self.assertNotIn("intcomma", contents)

    def test_select_empty_option_is_translated_without_weakening_required_validation(self):
        from django import forms

        class SelectForm(forms.Form):
            required_choice = forms.ChoiceField(choices=[("", "---------"), ("a", "Pilihan A")])
            optional_choice = forms.ChoiceField(required=False, choices=[("", "---------"), ("a", "Pilihan A")])
            required_model = forms.ModelChoiceField(queryset=UnitOfMeasure.objects.all())
            optional_model = forms.ModelChoiceField(queryset=UnitOfMeasure.objects.all(), required=False)

        form = SelectForm()
        self.assertIn("Pilih…", str(form["required_choice"]))
        self.assertIn("Pilih…", str(form["optional_choice"]))
        self.assertIn("Pilih…", str(form["required_model"]))
        self.assertIn("Pilih…", str(form["optional_model"]))
        self.assertIn(" required", str(form["required_choice"]))
        self.assertNotIn(" required", str(form["optional_choice"]))
        self.assertIn(" required", str(form["required_model"]))
        self.assertNotIn(" required", str(form["optional_model"]))
        self.assertNotIn("---------", str(form))

    def test_operational_modal_numeric_fields_use_shared_formatter(self):
        from ..forms import MaterialForm, PlanForm
        from ..forms.machine import ProductionMachineForm
        from ..models import ProductionMachine

        material = Material(
            tenant=self.tenant, name="Serbuk uji", unit=self.unit,
            minimum_stock=Decimal("1.2300"), unit_price=Decimal("1234.5000"),
            quantity_per_baglog=Decimal("0.0050"),
        )
        material_form = MaterialForm(instance=material, tenant=self.tenant)
        self.assertIn('value="1,23"', str(material_form["minimum_stock"]))
        self.assertIn('data-angka="qty"', str(material_form["minimum_stock"]))
        self.assertIn('value="1.234,5"', str(material_form["unit_price"]))
        self.assertIn('data-angka="rupiah"', str(material_form["unit_price"]))
        self.assertIn('value="0,005"', str(material_form["quantity_per_baglog"]))
        self.assertIn('data-angka="qty"', str(material_form["quantity_per_baglog"]))

        plan_form = PlanForm(instance=Plan(monthly_price=Decimal("1234.00"), yearly_price=Decimal("0.00")))
        self.assertIn('value="1.234"', str(plan_form["monthly_price"]))
        self.assertIn('value="0"', str(plan_form["yearly_price"]))
        self.assertIn('data-angka="rupiah"', str(plan_form["monthly_price"]))

        machine = ProductionMachine(
            tenant=self.tenant, name="Mixer uji", category=ProductionMachine.Category.MIXER,
            motor_power_hp=Decimal("1.2300"), motor_efficiency_percent=Decimal("85.00"),
            throughput_baglogs_per_hour=Decimal("500.0000"), acquisition_cost=Decimal("0.0000"),
            residual_value=Decimal("0.0000"),
        )
        machine_form = ProductionMachineForm(instance=machine, tenant=self.tenant)
        self.assertIn('value="1,23"', str(machine_form["motor_power_hp"]))
        self.assertIn('value="85"', str(machine_form["motor_efficiency_percent"]))
        self.assertIn('data-angka="takaran"', str(machine_form["throughput_baglogs_per_hour"]))
        self.assertIn('data-angka="int"', str(machine_form["acquisition_year"]))

        from ..forms.machine import MachineCostCalculatorForm
        calculator_form = MachineCostCalculatorForm(tenant=self.tenant)
        self.assertIn('data-angka="int"', str(calculator_form["baglog_quantity"]))

    def test_machine_rate_form_and_estimator_are_tenant_scoped_and_use_power_and_throughput(self):
        from core.machine_costing import estimate_electric_machine_cost
        from ..forms.machine import ProductionMachineForm

        rate = MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("1500"), effective_from=timezone.localdate(),
        )
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.other_tenant).count(), 0)
        form = ProductionMachineForm(data={
            "name": "Mixer Uji", "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY, "motor_power_hp": "1,5",
            "motor_efficiency_percent": "85", "throughput_baglogs_per_hour": "500",
            "steamer_capacity": "", "acquisition_year": "2024", "acquisition_cost": "12.000.000",
            "useful_life_years": "8", "residual_value": "1.000.000",
        }, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertEqual(machine.energy_unit, "kWh")
        self.assertIsNone(machine.steamer_capacity)
        result = estimate_electric_machine_cost(
            motor_power_hp=machine.motor_power_hp,
            efficiency_percent=machine.motor_efficiency_percent,
            throughput_baglogs_per_hour=machine.throughput_baglogs_per_hour,
            baglog_quantity=1000, rate_per_unit=rate.rate_per_unit,
        )
        self.assertEqual(result["energy_quantity"], Decimal("2.632941"))
        self.assertEqual(result["total_cost"], Decimal("3949.4118"))
        self.assertEqual(result["cost_per_baglog"], Decimal("3.9494"))
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_rate", "energy_type": MachineEnergyRate.EnergyType.GASOLINE,
            "rate_per_unit": "1.500", "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 2)

    def test_machine_form_creates_inline_electric_rate_and_calculates_new_formula(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Mixer Inline",
            "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY,
            "motor_power_hp": "1", "throughput_baglogs_per_hour": "500",
            "steamer_capacity": "", "acquisition_year": "2024",
            "acquisition_cost": "12.000.000", "useful_life_years": "8",
            "residual_value": "1.000.000", "rate_per_unit": "1.500",
            "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Mixer Inline")
        self.assertEqual(machine.motor_efficiency_percent, Decimal("85"))
        self.assertIsNone(machine.fuel_rate_liters_per_hour)
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 1)
        rate = MachineEnergyRate.objects.get(tenant=self.tenant)
        self.assertEqual(rate.rate_per_unit, Decimal("1500"))

        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "500",
        })
        self.assertEqual(response.status_code, 200)
        result = response.context["result"]
        self.assertEqual(result["basis"], "electric")
        self.assertEqual(result["runtime_hours"], Decimal("1.000000"))
        self.assertEqual(result["energy_quantity"], Decimal("0.877647"))
        self.assertEqual(result["total_cost"], Decimal("1316.4706"))
        self.assertEqual(result["cost_per_baglog"], Decimal("2.6329"))

    def test_machine_form_creates_inline_fuel_rate_and_rejects_duplicate_date(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Genset Solar",
            "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.DIESEL,
            "motor_power_hp": "", "motor_efficiency_percent": "",
            "throughput_baglogs_per_hour": "500", "fuel_rate_liters_per_hour": "1,2",
            "steamer_capacity": "", "acquisition_year": "2024",
            "acquisition_cost": "8.000.000", "useful_life_years": "8",
            "residual_value": "500.000", "rate_per_unit": "6.800",
            "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Genset Solar")
        self.assertEqual(machine.fuel_rate_liters_per_hour, Decimal("1.2"))
        self.assertIsNone(machine.motor_power_hp)
        self.assertIsNone(machine.motor_efficiency_percent)
        self.assertEqual(machine.energy_unit, "liter")

        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "1000",
        })
        self.assertEqual(response.status_code, 200)
        result = response.context["result"]
        self.assertEqual(result["basis"], "fuel")
        self.assertEqual(result["energy_quantity"], Decimal("2.400000"))
        self.assertEqual(result["total_cost"], Decimal("16320.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("16.3200"))

        response = self.client.post("/settings/machines/", {
            "action": "save_rate", "energy_type": MachineEnergyRate.EnergyType.DIESEL,
            "rate_per_unit": "7.000", "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "sudah tercatat")
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 1)

    def test_machine_model_rejects_residual_above_acquisition_cost(self):
        from django.core.exceptions import ValidationError

        machine = ProductionMachine(
            tenant=self.tenant, name="Mesin Invalid", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("1"), basis_baglogs=100,
            acquisition_cost=Decimal("100"), residual_value=Decimal("101"),
        )
        with self.assertRaises(ValidationError):
            machine.clean()

    def test_machine_calculator_view_is_tenant_scoped_and_manager_only_for_changes(self):
        self.tenant.subscriptions.update(plan=Plan.objects.get(code=Plan.Code.PRO))
        rate = MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.DIESEL,
            rate_per_unit=Decimal("6800"), effective_from=timezone.localdate(),
        )
        machine = ProductionMachine.objects.create(
            tenant=self.tenant, name="Mixer tenant A", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.DIESEL, motor_power=Decimal("10"),
            standard_consumption=Decimal("2"), basis_baglogs=500,
        )
        self.client.force_login(self.owner)
        page = self.client.get("/settings/machines/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Mixer tenant A")
        self.assertContains(page, 'role="tablist" aria-label="Data mesin dan energi"', html=False)
        self.assertContains(page, 'id="machines-panel"', html=False)
        self.assertContains(page, 'id="energy-rates-panel"', html=False)
        self.assertContains(page, 'id="steamer-capacity-field" hidden', html=False)
        self.assertContains(page, "updateMachineFields", html=False)
        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "1000",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["result"]["energy_quantity"], Decimal("4"))
        self.assertEqual(response.context["result"]["total_cost"], Decimal("27200.0000"))

        self.client.force_login(self.other_owner)
        page = self.client.get("/settings/machines/")
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, "Mixer tenant A")
        self.assertEqual(page.context["calculator_form"].fields["machine"].queryset.count(), 0)
        operator = self.User.objects.create_user("machine-operator", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR)
        self.client.force_login(operator)
        self.assertEqual(self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Mesin Tidak Sah",
        }).status_code, 403)

    def test_customer_roles_are_tenant_scoped(self):
        customer = Customer.objects.create(name="Supplier")
        link = TenantCustomer.objects.create(tenant=self.tenant, customer=customer, is_supplier=True)
        self.assertEqual(link.tenant, self.tenant)
        self.assertFalse(TenantCustomer.objects.filter(tenant=self.other_tenant, customer=customer).exists())

    def test_customer_form_role_dropdown_supports_buyer_supplier_and_both(self):
        from ..forms import CustomerForm

        self.tenant.subscriptions.update(plan=Plan.objects.get(code=Plan.Code.PRO))
        self.client.force_login(self.owner)
        page = self.client.get("/customers/")
        self.assertContains(page, '<select name="role"', html=False)
        self.assertContains(page, "Pembeli dan Pemasok")
        for role, expected in (("buyer", (True, False)), ("supplier", (False, True)), ("both", (True, True))):
            with self.subTest(role=role):
                form = CustomerForm(data={"name": "Customer Uji", "role": role, "email": "", "phone": ""}, tenant=self.tenant)
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual((form.cleaned_data["is_buyer"], form.cleaned_data["is_supplier"]), expected)

    def test_material_create_form_has_opening_stock_before_minimum_and_price_and_posts_ledger(self):
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.create(tenant=self.tenant, code=code, name=name)
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.create(tenant=self.tenant, code=code, name=name)
        self.client.force_login(self.owner)
        form_response = self.client.get("/stock/materials/new/")
        self.assertEqual(form_response.status_code, 200)
        self.assertEqual(list(form_response.context["form"].fields), ["name", "kind", "unit", "material_use", "production_phases", "seed_variety", "follows_baglog_count", "quantity_per_baglog", "opening_stock", "minimum_stock", "unit_price"])
        self.assertContains(form_response, "Jumlah Stock Awal")
        self.assertNotContains(form_response, "Aktif")
        response = self.client.post("/stock/materials/new/", {
            "name": "Dedak Awal", "kind": Material.Kind.RAW, "unit": self.unit.pk,
            "material_use": "", "opening_stock": "12,5",
            "minimum_stock": "2", "unit_price": "3500",
        })
        self.assertEqual(response.status_code, 302)
        material = Material.objects.get(tenant=self.tenant, name="Dedak Awal")
        self.assertEqual(material.balance.on_hand, Decimal("12.5"))
        self.assertEqual(material.balance.average_unit_cost, Decimal("3500"))
        opening = MaterialMovement.objects.get(material=material)
        self.assertEqual(opening.kind, MaterialMovement.Kind.OPENING)
        self.assertEqual(opening.quantity_delta, Decimal("12.5"))
        self.assertEqual(opening.unit_cost, Decimal("3500"))

    def test_baglog_stock_is_standalone_under_production_with_independent_entitlement(self):
        from ..services import feature_enabled

        stock_feature = Feature.objects.get(code="baglog-stock")
        self.assertIsNone(stock_feature.parent)
        self.assertTrue(self.basic.features.filter(pk=stock_feature.pk).exists())
        self.assertTrue(Plan.objects.get(code=Plan.Code.PRO).features.filter(pk=stock_feature.pk).exists())
        self.assertTrue(Plan.objects.get(code=Plan.Code.PREMIUM).features.filter(pk=stock_feature.pk).exists())
        self.assertTrue(feature_enabled(self.tenant, "baglog-stock"))

        self.client.force_login(self.owner)
        stock_page = self.client.get("/production/baglog/stock/")
        self.assertEqual(stock_page.status_code, 200)
        self.assertContains(stock_page, "Manajemen Baglog")
        self.assertContains(stock_page, "Inkubasi")
        self.assertContains(stock_page, "Kumbung")
        self.assertContains(stock_page, "Penjualan Baglog")
        self.assertContains(stock_page, 'href="/production/baglog/incubation/"', html=False)
        self.assertContains(stock_page, 'href="/production/baglog/kumbung/"', html=False)
        self.assertContains(stock_page, 'href="/production/baglog/sales/"', html=False)
        incubation_page = self.client.get("/production/baglog/incubation/")
        self.assertEqual(incubation_page.status_code, 200)
        self.assertContains(incubation_page, "Lot hasil Inokulasi")
        kumbung_page = self.client.get("/production/baglog/kumbung/")
        self.assertEqual(kumbung_page.status_code, 200)
        self.assertContains(kumbung_page, "Rak Kumbung")
        sales_page = self.client.get("/production/baglog/sales/")
        self.assertEqual(sales_page.status_code, 200)
        self.assertContains(sales_page, "Pesanan Baglog")
        self.assertContains(sales_page, "Belum ada pesanan baglog.")
        self.assertContains(kumbung_page, 'data-modal-open="location-modal"', html=False)
        self.assertNotContains(kumbung_page, "Inkubasi — belum ditempatkan")
        self.assertNotContains(stock_page, "---------")
        self.assertContains(stock_page, "Stok fisik")
        self.assertContains(stock_page, "Siap jual · perkiraan")
        self.assertNotContains(stock_page, "Pesanan dan tagihan belum tersedia")
        self.assertNotContains(stock_page, "Inkubasi — belum ditempatkan")
        self.assertContains(stock_page, 'href="/production/baglog/incubation/"', html=False)
        self.assertEqual(stock_page.content.decode().count(">Produksi</div>"), 1)
        baglog_menu = next(item for item in stock_page.context["nav_features"] if item["feature"].code == "production-baglog")
        self.assertNotIn("baglog-stock", [child["feature"].code for child in baglog_menu["children"]])

        PlanFeature.objects.filter(plan=self.basic, feature=stock_feature).delete()
        self.assertFalse(feature_enabled(self.tenant, "baglog-stock"))
        self.assertEqual(self.client.get("/production/baglog/stock/").status_code, 403)

    def test_date_inputs_default_to_today_across_operational_forms(self):
        from ..forms.inoculation import InoculationRunForm
        from ..forms.logging import BaglogLoggingForm
        from ..forms.machine import MachineEnergyRateForm
        from ..forms.mixing import MixingBatchForm
        from ..forms.purchase import MaterialPurchaseForm
        from ..forms.sterilization import SterilizationRunForm

        today = timezone.localdate()
        forms_and_fields = [
            (MixingBatchForm(tenant=self.tenant), "process_date"),
            (BaglogLoggingForm(tenant=self.tenant), "process_date"),
            (SterilizationRunForm(tenant=self.tenant), "process_date"),
            (InoculationRunForm(tenant=self.tenant), "process_date"),
            (MaterialPurchaseForm(tenant=self.tenant), "purchase_date"),
            (MachineEnergyRateForm(tenant=self.tenant), "effective_from"),
        ]
        for form, field_name in forms_and_fields:
            with self.subTest(form=type(form).__name__):
                self.assertEqual(form[field_name].value(), today)

    def test_dashboard_shows_baglog_readiness_alerts_when_feature_is_active(self):
        from datetime import date
        from types import SimpleNamespace
        from unittest.mock import patch

        allocation = SimpleNamespace(
            lot_number="BG-LOT-SIAP",
            variety=SimpleNamespace(name="Tiram Putih"),
        )
        rows = [{"allocation": allocation, "quantity": 12}]
        readiness = {
            "ready_date": date(2026, 11, 27),
            "days_until_ready": -1,
            "readiness_status": "ready",
        }
        self.client.force_login(self.owner)
        with patch("tenancy.domain.baglog_racks.baglog_stock_rows", return_value=rows), patch(
            "tenancy.domain.baglog_racks.baglog_readiness", return_value=readiness
        ):
            response = self.client.get("/workspace/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pengingat kesiapan baglog")
        self.assertContains(response, "BG-LOT-SIAP")
        self.assertContains(response, "Masa inkubasi terlewati")
        self.assertContains(response, "Buka Manajemen Baglog")

    def test_baglog_readiness_uses_variety_incubation_days_and_exposes_unconfigured(self):
        from datetime import date
        from types import SimpleNamespace
        from ..domain.baglog_racks import baglog_readiness

        today = date(2026, 11, 28)
        allocation = SimpleNamespace(
            variety=SimpleNamespace(incubation_days=30),
            run=SimpleNamespace(process_date=date(2026, 11, 25)),
        )
        soon = baglog_readiness(allocation, today=today)
        self.assertEqual(soon["ready_date"], date(2026, 12, 25))
        self.assertEqual(soon["days_until_ready"], 27)
        self.assertEqual(soon["readiness_status"], "incubating")

        allocation.run.process_date = date(2026, 11, 1)
        soon = baglog_readiness(allocation, today=today)
        self.assertEqual(soon["days_until_ready"], 3)
        self.assertEqual(soon["readiness_status"], "soon")

        allocation.run.process_date = date(2026, 10, 1)
        ready = baglog_readiness(allocation, today=today)
        self.assertEqual(ready["days_until_ready"], -28)
        self.assertEqual(ready["readiness_status"], "ready")

        allocation.variety.incubation_days = None
        unconfigured = baglog_readiness(allocation, today=today)
        self.assertIsNone(unconfigured["ready_date"])
        self.assertEqual(unconfigured["readiness_status"], "unconfigured")

    def test_production_baglog_feature_has_mixing_child_and_is_seeded_into_plans(self):
        production = Feature.objects.get(code="production-baglog")
        mixing = Feature.objects.get(code="mixing")
        logging = Feature.objects.get(code="logging")
        sterilization = Feature.objects.get(code="sterilization")
        self.assertEqual(mixing.parent, production)
        self.assertEqual(logging.parent, production)
        self.assertEqual(sterilization.parent, production)
        inoculation = Feature.objects.get(code="inoculation")
        self.assertEqual(inoculation.parent, production)
        for feature in (mixing, logging, sterilization, inoculation):
            self.assertTrue(self.basic.features.filter(pk=feature.pk).exists())
            self.assertTrue(Plan.objects.get(code=Plan.Code.PRO).features.filter(pk=feature.pk).exists())
            self.assertTrue(Plan.objects.get(code=Plan.Code.PREMIUM).features.filter(pk=feature.pk).exists())
        call_command("seed_catalog", verbosity=0)
        mixing.refresh_from_db()
        logging.refresh_from_db()
        sterilization.refresh_from_db()
        self.assertEqual(mixing.parent_id, production.pk)
        self.assertEqual(logging.parent_id, production.pk)
        sterilization.refresh_from_db()
        self.assertEqual(sterilization.parent_id, production.pk)
        inoculation.refresh_from_db()
        self.assertEqual(inoculation.parent_id, production.pk)

    def test_inoculation_foundation_page_is_tenant_scoped_and_read_only(self):
        own_variety = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih", incubation_days=35)
        Variety.objects.create(tenant=self.other_tenant, name="Jamur Tenant Lain", code="tenant-lain")
        seed_use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        inoculation_phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        inoculation_material = create_material(
            tenant=self.tenant, name="Bibit F2 Valid", unit=self.unit,
            material_use=seed_use, phases=[inoculation_phase],
        )
        support_material = create_material(
            tenant=self.tenant, name="Alkohol Inokulasi", kind=Material.Kind.SUPPORT,
            unit=self.unit, material_use=seed_use, phases=[inoculation_phase],
        )
        preset = InoculationPreset.objects.create(tenant=self.tenant, name="Alkohol 100")
        preset_version = InoculationPresetVersion.objects.create(preset=preset, version=1, standard_baglog_count=100)
        InoculationPresetLine.objects.create(version=preset_version, material=support_material, quantity=Decimal("0.25"))
        create_material(tenant=self.other_tenant, name="Bibit Tenant Lain", unit=self.other_tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0])
        own_batch = self._make_logging_lot(
            number="LG-INOC-OWN", baglog_count=20, mixing_cost="10000", logging_cost="0",
        )
        other_batch = self._make_logging_lot(
            number="LG-INOC-OTHER", baglog_count=30, mixing_cost="15000", logging_cost="0",
            tenant=self.other_tenant,
        )
        machine = self._make_steamer(capacity=20)
        from ..domain.sterilization_runs import create_sterilization_run
        run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            machine_id=machine.pk, reject_count=2,
        )
        other_machine = self._make_steamer(tenant=self.other_tenant, capacity=30)
        other_run = create_sterilization_run(
            tenant=self.other_tenant, user=self.other_owner, process_date=timezone.localdate(),
            machine_id=other_machine.pk, reject_count=1,
        )
        self.client.force_login(self.owner)
        response = self.client.get("/production/baglog/inoculation/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["sterilized_run_count"], 1)
        self.assertEqual(response.context["total_baglogs_ready"], 18)
        self.assertContains(response, run.run_number)
        self.assertNotContains(response, "LG-INOC-OWN")
        self.assertNotContains(response, "LG-INOC-OTHER")
        self.assertContains(response, 'role="tablist" aria-label="Data Inokulasi"', html=False)
        self.assertContains(response, 'role="tabpanel" aria-labelledby="inoculation-ready-tab"', html=False)
        self.assertContains(response, 'role="tabpanel" aria-labelledby="inoculation-history-tab"', html=False)
        self.assertContains(response, "Simpan Inokulasi")
        self.assertContains(response, "Catat Inokulasi")
        self.assertContains(response, 'id="id_source_run"', html=False)
        self.assertContains(response, f'name="source_qty_{run.pk}" value="18"', html=False)
        self.assertContains(response, 'id="inoculation-preset-select"', html=False)
        self.assertContains(response, 'applyInoculationPreset($event.target.value)', html=False)
        self.assertContains(response, f'app.js?v={settings.STATIC_VERSION}', html=False)
        self.assertContains(response, 'data-inoculation-quantity', html=False)
        self.assertContains(response, f'name="variety_count_{own_variety.pk}"', html=False)
        material_options = {item["id"]: item for item in response.context["material_picker_options"]}
        self.assertIn(inoculation_material.pk, material_options)
        self.assertIn(support_material.pk, material_options)
        self.assertNotIn("Bibit Tenant Lain", [item["name"] for item in material_options.values()])
        self.assertEqual(response.context["preset_picker_data"][0]["lines"], [{"material_id": support_material.pk, "quantity": "0.2500"}])
        self.assertContains(response, f'"material_id": {support_material.pk}', html=False)
        self.assertContains(response, "Bahan Pendukung Inokulasi")
        self.assertContains(response, 'data-modal-open="inoculation-preset-modal"', html=False)
        self.assertContains(response, "Buat Preset")
        self.assertEqual(response.content.count(b"Aksi Inokulasi"), 1)
        self.assertContains(response, "Ringkasan Biaya Tahap Inokulasi")
        self.assertContains(response, "Bibit F2 Valid")
        self.assertNotContains(response, "Jamur Tenant Lain")
        self.assertContains(response, "Simpan Inokulasi")
        nav = response.context["nav_features"]
        baglog_menu = next(item for item in nav if item["feature"].code == "production-baglog")
        self.assertEqual([child["feature"].code for child in baglog_menu["children"]], ["mixing", "logging", "sterilization", "inoculation"])
        before = SterilizationRun.objects.count()
        self.assertEqual(self.client.post("/production/baglog/inoculation/", {}).status_code, 403)
        self.assertEqual(SterilizationRun.objects.count(), before)
        self.client.force_login(self.other_owner)
        session = self.client.session
        session["tenant_id"] = self.other_tenant.pk
        session.save()
        other_page = self.client.get("/production/baglog/inoculation/")
        self.assertEqual(other_page.status_code, 200)
        self.assertEqual(other_page.context["sterilized_run_count"], 1)
        self.assertContains(other_page, other_run.run_number)
        self.assertContains(other_page, other_run.run_number)
        self.assertNotContains(other_page, own_variety.name)

    def test_inoculation_action_is_hidden_when_no_sterilized_stock_is_available(self):
        Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        self.client.force_login(self.owner)

        response = self.client.get("/production/baglog/inoculation/")

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-modal-open="inoculation-modal"', html=False)
        self.assertContains(response, "Catat run Sterilisasi terlebih dahulu")
        self.assertNotContains(response, 'id="inoculation-modal"', html=False)

    def test_sterilization_foundation_page_is_tenant_scoped_and_entitled(self):
        own_version, _ = self._make_mixing_recipe()
        own_batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=own_version, estimated_baglog_count=600,
        )
        other_version, _ = self._make_mixing_recipe(tenant=self.other_tenant)
        MixingBatch.objects.create(
            tenant=self.other_tenant, recipe_version=other_version, estimated_baglog_count=800,
        )

        self.client.force_login(self.owner)
        response = self.client.get("/production/baglog/sterilization/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["mixing_batch_count"], 1)
        self.assertEqual(response.context["logging_record_count"], 0)
        self.assertEqual(
            response.context["breadcrumbs"],
            ["Produksi", "Produksi Baglog", "Sterilisasi"],
        )
        self.assertContains(response, "Belum ada baglog Logging yang menunggu Sterilisasi")
        self.assertNotContains(response, 'data-modal-open="sterilization-run-modal"', html=False)
        self.assertNotContains(response, 'id="sterilization-run-modal"', html=False)
        self.assertContains(response, "Sterilisasi")
        self.assertNotContains(response, own_batch.batch_number)

        self.client.force_login(self.other_owner)
        other_response = self.client.get("/production/baglog/sterilization/")
        self.assertEqual(other_response.status_code, 200)
        self.assertEqual(other_response.context["mixing_batch_count"], 1)
        stranger = self.User.objects.create_user("sterilization-stranger", password="SecurePass123!")
        self.client.force_login(stranger)
        self.assertEqual(self.client.get("/production/baglog/sterilization/").status_code, 403)

    def _make_logging_lot(self, *, number, baglog_count, mixing_cost, logging_cost, process_date=None, tenant=None):
        tenant = tenant or self.tenant
        version, _ = self._make_mixing_recipe(tenant=tenant)
        batch = MixingBatch.objects.create(
            tenant=tenant, recipe_version=version, estimated_baglog_count=baglog_count,
            total_cost=Decimal(mixing_cost),
        )
        record = BaglogLogging.objects.create(
            tenant=tenant, log_number=number, process_date=process_date or timezone.localdate(),
            mixing_batch=batch, baglog_count=baglog_count,
            total_cost=Decimal(logging_cost), cost_per_baglog=Decimal(logging_cost) / Decimal(baglog_count),
        )
        return record

    def _make_steamer(self, *, tenant=None, capacity=400):
        tenant = tenant or self.tenant
        MachineEnergyRate.objects.get_or_create(
            tenant=tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            effective_from=timezone.localdate(), defaults={"rate_per_unit": Decimal("20")},
        )
        return ProductionMachine.objects.create(
            tenant=tenant, name="Steamer", category=ProductionMachine.Category.STEAMER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("10"), basis_baglogs=100, steamer_capacity=capacity,
        )

    def test_sterilization_run_allocates_fifo_partial_lots_and_proportional_reject_with_cost_snapshot(self):
        from ..domain.sterilization_runs import create_sterilization_run

        old = self._make_logging_lot(number="LG-OLD", baglog_count=200, mixing_cost="80000", logging_cost="20000")
        new = self._make_logging_lot(number="LG-NEW", baglog_count=600, mixing_cost="90000", logging_cost="27000")
        steamer = self._make_steamer(capacity=400)
        run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            machine_id=steamer.pk, reject_count=20,
        )

        self.assertEqual(run.run_number, f"ST-{timezone.localdate():%d%m%y}-01")
        self.assertEqual((run.steamer_capacity, run.effective_capacity, run.loaded_count), (400, 400, 400))
        self.assertEqual((run.reject_count, run.good_count), (20, 380))
        self.assertEqual(run.input_cost, Decimal("139000.0000"))
        self.assertEqual(run.direct_cost, Decimal("0.0000"))
        self.assertEqual(run.cost_per_baglog, Decimal("365.7895"))
        self.assertEqual(run.reject_memo, Decimal("6950.0000"))
        rows = list(run.inputs.all())
        self.assertEqual([(row.logging_id, row.loaded_count, row.reject_count, row.good_count) for row in rows], [
            (old.pk, 200, 10, 190), (new.pk, 200, 10, 190),
        ])
        self.assertEqual([row.source_cost_per_baglog for row in rows], [Decimal("500.0000"), Decimal("195.0000")])
        self.assertEqual(old.sterilization_inputs.get().loaded_count, 200)
        self.assertEqual(new.sterilization_inputs.get().loaded_count, 200)
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/sterilization/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual([(row["logging"].pk, row["remaining"]) for row in page.context["queue"]], [(new.pk, 400)])
        for heading in ("Tanggal", "Nomor Lot", "Sumber / Proses", "Jumlah Baglog", "Biaya Bahan", "Overhead Mesin", "HPP/baglog"):
            self.assertContains(page, f"<th>{heading}</th>", html=False)
        self.assertContains(page, run.run_number)

    def test_sterilization_run_is_partial_fifo_and_reject_validation_rolls_back(self):
        from ..domain.sterilization_runs import create_sterilization_run

        old = self._make_logging_lot(number="LG-PARTIAL", baglog_count=50, mixing_cost="25000", logging_cost="0")
        steamer = self._make_steamer(capacity=400)
        with self.assertRaisesMessage(ValueError, "lebih kecil"):
            create_sterilization_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                machine_id=steamer.pk, reject_count=50,
            )
        self.assertFalse(SterilizationRun.objects.filter(tenant=self.tenant).exists())
        run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            machine_id=steamer.pk, reject_count=0,
        )
        self.assertEqual((run.steamer_capacity, run.effective_capacity, run.loaded_count), (400, 50, 50))
        self.assertEqual(run.good_count, 50)
        self.assertEqual(old.sterilization_inputs.get().loaded_count, 50)
        self.client.force_login(self.owner)
        self.assertEqual(list(self.client.get("/production/baglog/sterilization/").context["queue"]), [])

    def test_sterilization_rejects_cross_tenant_machine_and_source_lot(self):
        from ..domain.sterilization_runs import create_sterilization_run

        local = self._make_logging_lot(number="LG-LOCAL", baglog_count=20, mixing_cost="1000", logging_cost="0")
        remote = self._make_logging_lot(number="LG-REMOTE", baglog_count=20, mixing_cost="1000", logging_cost="0", tenant=self.other_tenant)
        local_steamer = self._make_steamer(capacity=20)
        remote_steamer = self._make_steamer(tenant=self.other_tenant, capacity=20)
        with self.assertRaisesMessage(ValueError, "tidak tersedia"):
            create_sterilization_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                machine_id=remote_steamer.pk, reject_count=0,
            )
        self.client.force_login(self.owner)
        post_response = self.client.post("/production/baglog/sterilization/", {
            "action": "save_sterilization", "process_date": timezone.localdate().isoformat(),
            "machine": local_steamer.pk, "reject_count": "0", "note": "",
        })
        self.assertEqual(post_response.status_code, 302)
        run = SterilizationRun.objects.get(tenant=self.tenant)
        self.assertEqual([row.logging_id for row in run.inputs.all()], [local.pk])
        self.assertNotIn(remote.pk, list(run.inputs.values_list("logging_id", flat=True)))

    def test_sterilization_material_filter_is_tenant_use_and_phase_scoped(self):
        from ..domain.material_filters import sterilization_materials

        baglog = self.tenant.material_uses.create(code="baglog", name="Baglog")
        both = self.tenant.material_uses.create(code="both", name="Keduanya")
        sterilization = self.tenant.material_phases.create(code="sterilization", name="Sterilisasi")
        logging_phase = self.tenant.material_phases.create(code="logging", name="Logging")
        accepted = {
            create_material(tenant=self.tenant, name="Bahan Steril Baglog", unit=self.unit, material_use=baglog, phases=[sterilization]),
            create_material(tenant=self.tenant, name="Bahan Steril Keduanya", unit=self.unit, material_use=both, phases=[sterilization]),
        }
        create_material(tenant=self.tenant, name="Bahan Steril Kemasan", kind=Material.Kind.PACKAGING, unit=self.unit, material_use=baglog, phases=[sterilization])
        create_material(tenant=self.tenant, name="Bahan Fase Logging", unit=self.unit, material_use=baglog, phases=[logging_phase])
        create_material(tenant=self.tenant, name="Bahan Steril Tanpa Penggunaan", unit=self.unit, phases=[sterilization])
        create_material(tenant=self.tenant, name="Bahan Steril Nonaktif", unit=self.unit, material_use=baglog, phases=[sterilization], is_active=False)
        other_unit = self.other_tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0]
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="sterilization", name="Sterilisasi")
        create_material(tenant=self.other_tenant, name="Bahan Tenant Lain", unit=other_unit, material_use=other_use, phases=[other_phase])

        self.assertEqual(set(sterilization_materials(self.tenant)), accepted)

    def test_sterilization_run_charges_energy_material_without_machine_overhead(self):
        from ..domain.sterilization_runs import create_sterilization_run

        self._make_logging_lot(number="LG-FUEL", baglog_count=20, mixing_cost="1000", logging_cost="0")
        steamer = self._make_steamer(capacity=20)
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="sterilization", defaults={"name": "Sterilisasi"})[0]
        fuel = create_material(
            tenant=self.tenant, name="Solar Steamer", kind=Material.Kind.ENERGY,
            unit=self.unit, material_use=use, phases=[phase],
        )
        MaterialBalance.objects.create(
            material=fuel, on_hand=Decimal("10"),
            average_unit_cost=Decimal("7000"), inventory_value=Decimal("70000"),
        )
        run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            machine_id=steamer.pk, reject_count=0,
            material_lines=[(fuel, Decimal("2"))],
        )
        self.assertEqual(run.material_cost, Decimal("14000.0000"))
        self.assertEqual(run.direct_cost, Decimal("0.0000"))
        self.assertEqual(run.total_cost, Decimal("15000.0000"))
        self.assertEqual(run.cost_per_baglog, Decimal("750.0000"))
        self.assertEqual(run.materials.get().line_cost, Decimal("14000.0000"))

    def test_inoculation_material_helper_filters_category_use_phase_and_tenant(self):
        from ..domain.material_filters import inoculation_materials

        seed = self.tenant.material_uses.create(code="seed", name="Bibit")
        both = self.tenant.material_uses.create(code="both", name="Keduanya")
        baglog = self.tenant.material_uses.create(code="baglog", name="Baglog")
        inoculation = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        sterilization = self.tenant.material_phases.create(code="sterilization", name="Sterilisasi")
        seed_a = create_material(tenant=self.tenant, name="Bibit Inokulasi", unit=self.unit, material_use=baglog, phases=[inoculation])
        seed_b = create_material(tenant=self.tenant, name="Bahan Keduanya Inokulasi", unit=self.unit, material_use=both, phases=[inoculation])
        support = create_material(tenant=self.tenant, name="Disinfektan Pendukung", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=baglog, phases=[inoculation])
        accepted = {seed_a, seed_b, support}
        create_material(tenant=self.tenant, name="Penggunaan Bibit saja", unit=self.unit, material_use=seed, phases=[inoculation])
        create_material(tenant=self.tenant, name="Kategori Kemasan", kind=Material.Kind.PACKAGING, unit=self.unit, material_use=baglog, phases=[inoculation])
        create_material(tenant=self.tenant, name="Fase Sterilisasi", unit=self.unit, material_use=baglog, phases=[sterilization])
        create_material(tenant=self.tenant, name="Nonaktif", unit=self.unit, material_use=seed, phases=[inoculation], is_active=False)
        other_unit = self.other_tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0]
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="inoculation", name="Inokulasi")
        create_material(tenant=self.other_tenant, name="Tenant Lain", unit=other_unit, material_use=other_use, phases=[other_phase])

        self.assertEqual(set(inoculation_materials(self.tenant)), accepted)
        from ..domain.material_filters import inoculation_preset_materials
        self.assertEqual(set(inoculation_preset_materials(self.tenant)), {support})

    def test_inoculation_preset_form_saves_tenant_scoped_basis_and_material_lines(self):
        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed = create_material(tenant=self.tenant, name="Bibit F2", unit=self.unit, material_use=use, phases=[phase])
        support = create_material(tenant=self.tenant, name="Disinfektan", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=use, phases=[phase])
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation_preset", "name": "Standar 100", "standard_baglog_count": "100",
            "material_id_1": str(support.pk), "material_qty_1": "0,5",
        })
        self.assertRedirects(response, "/production/baglog/inoculation/")
        preset = InoculationPreset.objects.get(tenant=self.tenant, name="Standar 100")
        version = preset.versions.get()
        self.assertEqual(version.standard_baglog_count, 100)
        self.assertEqual(set(version.lines.values_list("material_id", flat=True)), {support.pk})
        self.assertEqual(version.lines.get(material=support).quantity, Decimal("0.5"))
        self.assertFalse(version.lines.filter(material=seed).exists())
        with self.assertRaisesMessage(ValueError, "Preset Inokulasi hanya boleh memakai bahan pendukung."):
            InoculationPresetLine.objects.create(version=version, material=seed, quantity=Decimal("1"))
        self.assertFalse(InoculationPreset.objects.filter(tenant=self.other_tenant).exists())
        self.assertFalse(MaterialMovement.objects.filter(kind=MaterialMovement.Kind.CONSUMPTION).exists())
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/inoculation/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(len(page.context["preset_picker_data"]), 1)
        picker_preset = page.context["preset_picker_data"][0]
        self.assertEqual(picker_preset["id"], version.pk)
        self.assertEqual(picker_preset["standard_baglog_count"], 100)
        self.assertEqual(picker_preset["lines"], [{"material_id": support.pk, "quantity": "0.5000"}])

    def test_inoculation_run_consumes_seed_and_support_and_snapshots_cost_per_variety(self):
        from ..domain.inoculation_runs import create_inoculation_run

        seed_use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        inoculation_phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed_white = create_material(tenant=self.tenant, name="Bibit Putih", unit=self.unit, material_use=seed_use, phases=[inoculation_phase])
        seed_brown = create_material(tenant=self.tenant, name="Bibit Coklat", unit=self.unit, material_use=seed_use, phases=[inoculation_phase])
        support = create_material(tenant=self.tenant, name="Alkohol", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=seed_use, phases=[inoculation_phase])
        MaterialBalance.objects.create(material=seed_white, on_hand=Decimal("100"), average_unit_cost=Decimal("8000"), inventory_value=Decimal("800000"))
        MaterialBalance.objects.create(material=seed_brown, on_hand=Decimal("100"), average_unit_cost=Decimal("8000"), inventory_value=Decimal("800000"))
        MaterialBalance.objects.create(material=support, on_hand=Decimal("100"), average_unit_cost=Decimal("1000"), inventory_value=Decimal("100000"))
        white = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        brown = Variety.objects.create(tenant=self.tenant, name="Tiram Coklat", code="tiram-coklat")
        self._make_logging_lot(number="LG-INOC-SERVICE", baglog_count=1000, mixing_cost="850000", logging_cost="0")
        machine = self._make_steamer(capacity=1000)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        run = create_inoculation_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), source_run_id=sterilized.pk,
            allocations=[
                {"variety_id": white.pk, "baglog_count": 600, "reject_count": 6, "seed_material_id": seed_white.pk, "seed_quantity": Decimal("12")},
                {"variety_id": brown.pk, "baglog_count": 400, "reject_count": 0, "seed_material_id": seed_brown.pk, "seed_quantity": Decimal("8")},
            ],
            material_lines=[(support, Decimal("40"))],
        )
        allocations = {row.variety_id: row for row in run.allocations.all()}
        self.assertEqual(run.run_number, f"IN-{timezone.localdate():%d%m%y}-01")
        self.assertEqual(run.baglog_count, 1000)
        self.assertEqual(run.good_count, 994)
        self.assertEqual(allocations[white.pk].source_cost, Decimal("510000.0000"))
        self.assertEqual(allocations[white.pk].seed_cost, Decimal("96000.0000"))
        self.assertEqual(allocations[white.pk].shared_material_cost, Decimal("23903.4205"))
        self.assertEqual(allocations[white.pk].cost_per_baglog, Decimal("1060.4435"))
        self.assertEqual(allocations[brown.pk].cost_per_baglog, Decimal("1050.2414"))
        self.assertEqual(sum(row.shared_material_cost for row in allocations.values()), Decimal("40000.0000"))
        self.assertEqual(MaterialBalance.objects.get(material=seed_white).on_hand, Decimal("88.0000"))
        self.assertEqual(MaterialBalance.objects.get(material=seed_brown).on_hand, Decimal("92.0000"))
        self.assertEqual(MaterialBalance.objects.get(material=support).on_hand, Decimal("60.0000"))
        self.assertEqual(MaterialMovement.objects.filter(note__contains=run.run_number, kind=MaterialMovement.Kind.CONSUMPTION).count(), 3)

    def test_inoculation_run_charges_selected_machine_overhead_by_input_baglog(self):
        from ..domain.inoculation_runs import create_inoculation_run

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed = create_material(tenant=self.tenant, name="Bibit Mesin", unit=self.unit, material_use=use, phases=[phase])
        support = create_material(tenant=self.tenant, name="Alkohol Mesin", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=seed, on_hand=Decimal("100"), average_unit_cost=Decimal("8000"), inventory_value=Decimal("800000"))
        MaterialBalance.objects.create(material=support, on_hand=Decimal("100"), average_unit_cost=Decimal("1000"), inventory_value=Decimal("100000"))
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Mesin", code="tiram-mesin")
        self._make_logging_lot(number="LG-INOC-MACHINE", baglog_count=1000, mixing_cost="850000", logging_cost="0")
        steamer = self._make_steamer(capacity=1000)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=steamer.pk, reject_count=0)
        machine = ProductionMachine.objects.create(
            tenant=self.tenant, name="Laminar Inokulasi", category=ProductionMachine.Category.INOCULATION,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            standard_consumption=Decimal("1"), basis_baglogs=100,
        )
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/inoculation/")
        self.assertContains(page, f'<option value="{machine.pk}">{machine.name}</option>', html=False)
        self.assertContains(page, f'"{machine.pk}": "0.2000"')
        run = create_inoculation_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), source_run_id=sterilized.pk,
            allocations=[{
                "variety_id": variety.pk, "baglog_count": 1000, "reject_count": 20,
                "seed_material_id": seed.pk, "seed_quantity": Decimal("10"),
            }],
            material_lines=[(support, Decimal("40"))], machine_id=machine.pk,
        )
        allocation = run.allocations.get()
        self.assertEqual(run.machine, machine)
        self.assertEqual(run.machine_overhead, Decimal("200.0000"))
        self.assertEqual(allocation.machine_overhead, Decimal("200.0000"))
        self.assertEqual(run.shared_material_cost, Decimal("40000.0000"))
        self.assertEqual(run.total_cost, Decimal("970200.0000"))
        self.assertEqual(allocation.total_cost, Decimal("970200.0000"))
        self.assertEqual(allocation.cost_per_baglog, Decimal("990.0000"))
        self.assertEqual(allocation.reject_memo, Decimal("19404.0000"))

    def test_inoculation_lot_stock_uses_variety_agnostic_racks_and_separate_transfers(self):
        from ..domain.baglog_racks import move_baglog_to_rack
        from ..domain.inoculation_runs import create_inoculation_run
        from ..domain.sterilization_runs import create_sterilization_run

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        seed = create_material(tenant=self.tenant, name="Bibit Putih", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=seed, on_hand=Decimal("10"), average_unit_cost=Decimal("100"), inventory_value=Decimal("1000"))
        self._make_logging_lot(number="LG-RACK-STOCK", baglog_count=10, mixing_cost="10000", logging_cost="0")
        machine = self._make_steamer(capacity=10)
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        run = create_inoculation_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), source_run_id=sterilized.pk,
            allocations=[{"variety_id": variety.pk, "baglog_count": 10, "reject_count": 0, "seed_material_id": seed.pk, "seed_quantity": Decimal("1")}],
        )
        allocation = run.allocations.get()
        self.assertEqual(allocation.lot_number, f"BG{self.tenant.pk}-{timezone.localdate():%d%m%y}-{allocation.pk}")
        unplaced = BaglogLocation.objects.get(tenant=self.tenant, name="Inkubasi — belum ditempatkan")
        incubation = BaglogLocation.objects.create(tenant=self.tenant, name="Ruang Inkubasi A", kind=BaglogLocation.Kind.INCUBATION)
        rack_a = BaglogRack.objects.create(tenant=self.tenant, location=incubation, name="Rak A")
        rack_b = BaglogRack.objects.create(tenant=self.tenant, location=incubation, name="Rak B", capacity=4)

        move_baglog_to_rack(tenant=self.tenant, user=self.owner, allocation_id=allocation.pk, target_rack_id=rack_a.pk, quantity=4)
        move_baglog_to_rack(
            tenant=self.tenant, user=self.owner, allocation_id=allocation.pk, source_rack_id=rack_a.pk,
            target_rack_id=rack_b.pk, quantity=3,
        )
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, location=incubation, rack=rack_a).values_list("quantity_delta", flat=True)), 1)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, location=incubation, rack=rack_b).values_list("quantity_delta", flat=True)), 3)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, location=unplaced, rack__isnull=True).values_list("quantity_delta", flat=True)), 6)
        with self.assertRaisesMessage(ValueError, "Stok lot"):
            move_baglog_to_rack(
                tenant=self.tenant, user=self.owner, allocation_id=allocation.pk, source_rack_id=rack_a.pk,
                target_rack_id=rack_b.pk, quantity=2,
            )
        foreign_location = BaglogLocation.objects.create(tenant=self.other_tenant, name="Ruang asing", kind=BaglogLocation.Kind.INCUBATION)
        foreign_rack = BaglogRack.objects.create(tenant=self.other_tenant, location=foreign_location, name="Rak asing")
        with self.assertRaisesMessage(ValueError, "Rak tidak aktif atau bukan milik tenant ini."):
            move_baglog_to_rack(tenant=self.tenant, user=self.owner, allocation_id=allocation.pk, target_rack_id=foreign_rack.pk, quantity=1)

        self.client.force_login(self.owner)
        rack_page = self.client.get(f"/production/baglog/racks/{rack_b.qr_token}/")
        self.assertEqual(rack_page.status_code, 200)
        self.assertContains(rack_page, allocation.lot_number)
        self.assertContains(rack_page, "Tiram Putih")
        self.assertEqual(self.client.get(f"/production/baglog/racks/{foreign_rack.qr_token}/").status_code, 404)
        stock_page = self.client.get("/production/baglog/stock/")
        self.assertEqual(stock_page.status_code, 200)
        self.assertContains(stock_page, allocation.lot_number)
        self.assertContains(stock_page, "Aksi Inkubasi")
        self.assertContains(stock_page, "Cari lot, varietas, ruang, atau rak")
        self.assertNotContains(stock_page, 'aria-label="Submodul Manajemen Baglog"')
        self.assertContains(stock_page, 'href="/production/baglog/incubation/"', html=False)
        self.assertContains(stock_page, 'href="/production/baglog/kumbung/"', html=False)
        self.assertContains(stock_page, 'href="/production/baglog/sales/"', html=False)
        filtered_page = self.client.get("/production/baglog/stock/?q=tidak-ada-lot-ini")
        self.assertEqual(filtered_page.status_code, 200)
        self.assertEqual(filtered_page.context["stock_rows"], [])
        self.assertContains(stock_page, 'id="baglog-incubation-modal"', html=False)
        self.assertContains(stock_page, 'data-transfer-field="process_date"', html=False)
        self.assertContains(stock_page, 'data-transfer-field="allocation"', html=False)
        self.assertContains(stock_page, 'data-transfer-field="quantity"', html=False)
        self.assertContains(stock_page, 'data-transfer-field="reject_count"', html=False)
        self.assertContains(stock_page, 'data-transfer-field="target_rack"', html=False)
        self.assertContains(stock_page, "Baglog rusak")
        self.assertNotContains(stock_page, "Rak asal")
        self.assertContains(stock_page, 'id="location-modal"', html=False)
        self.assertContains(stock_page, 'class="tab-button"', html=False)
        self.assertContains(stock_page, 'id="incubation-lots-tab"', html=False)
        self.assertContains(stock_page, 'id="incubation-racks-tab"', html=False)
        self.assertContains(stock_page, 'id="incubation-rooms-tab"', html=False)
        self.assertContains(stock_page, "Ruang Inkubasi")
        self.assertContains(stock_page, "Rak Inkubasi")
        self.assertContains(stock_page, f'/production/baglog/racks/{rack_b.qr_token}/')
        self.assertEqual(stock_page.context["location_form"]["kind"].value(), BaglogLocation.Kind.INCUBATION)
        incubation_location_response = self.client.post("/production/baglog/incubation/", {
            "action": "create_location_and_racks", "name": "Inkubasi Baru", "kind": BaglogLocation.Kind.INCUBATION,
            "racks-TOTAL_FORMS": "1", "racks-INITIAL_FORMS": "0",
            "racks-MIN_NUM_FORMS": "0", "racks-MAX_NUM_FORMS": "30",
            "racks-0-capacity": "20", "racks-0-DELETE": "",
        })
        self.assertRedirects(incubation_location_response, "/production/baglog/incubation/")
        self.assertTrue(BaglogLocation.objects.filter(tenant=self.tenant, name="Inkubasi Baru", kind=BaglogLocation.Kind.INCUBATION).exists())
        self.assertContains(self.client.get("/production/baglog/incubation/"), "Inkubasi Baru")
        kumbung_page = self.client.get("/production/baglog/kumbung/")
        self.assertContains(kumbung_page, 'id="location-modal"', html=False)
        self.assertContains(kumbung_page, 'id="location-modal-title"', html=False)
        self.assertNotContains(stock_page, foreign_rack.name)

        location_response = self.client.post("/production/baglog/kumbung/", {
            "action": "create_location_and_racks", "name": "Saya", "kind": BaglogLocation.Kind.KUMBUNG,
            "racks-TOTAL_FORMS": "1", "racks-INITIAL_FORMS": "0",
            "racks-MIN_NUM_FORMS": "0", "racks-MAX_NUM_FORMS": "30",
            "racks-0-capacity": "5",
            "racks-0-DELETE": "",
        })
        self.assertRedirects(location_response, "/production/baglog/kumbung/")
        kumbung = BaglogLocation.objects.get(tenant=self.tenant, name="Saya")
        kumbung_rack = BaglogRack.objects.get(tenant=self.tenant, location=kumbung)
        self.assertEqual(kumbung.name, "Saya")
        self.assertEqual(kumbung_rack.code, "KU-SA001")
        self.assertContains(self.client.get("/production/baglog/kumbung/"), "Saya")
        self.assertEqual(kumbung_rack.capacity, 5)
        with self.assertRaisesMessage(ValueError, "Kode rak yang sudah diterbitkan tidak dapat diubah."):
            kumbung_rack.code = "KU-KA002"
            kumbung_rack.save()
        move_response = self.client.post(f"/production/baglog/racks/{rack_b.qr_token}/", {
            "allocation": str(allocation.pk), "target_rack": str(kumbung_rack.pk),
            "good_count": "1", "reject_count": "0",
        })
        self.assertRedirects(move_response, f"/production/baglog/racks/{rack_b.qr_token}/")
        with self.assertRaisesMessage(ValueError, "Kapasitas rak KU-SA001 tidak mencukupi."):
            move_baglog_to_rack(
                tenant=self.tenant, user=self.owner, allocation_id=allocation.pk,
                source_location_id=unplaced.pk, target_rack_id=kumbung_rack.pk, quantity=5,
            )
        rack_page = self.client.get(f"/production/baglog/racks/{kumbung_rack.qr_token}/")
        self.assertContains(rack_page, "KU-SA001")
        self.assertContains(rack_page, "1")
        self.assertNotContains(rack_page, "Transfer ke Kumbung")
        incubation_rack_page = self.client.get(f"/production/baglog/racks/{rack_b.qr_token}/")
        self.assertContains(incubation_rack_page, "Transfer ke Kumbung")
        self.assertContains(incubation_rack_page, "data:image/png;base64,")
        self.assertContains(incubation_rack_page, 'data-rack-qr-panel hidden', html=False)
        self.assertContains(incubation_rack_page, "Tampilkan QR-Code")
        to_kumbung_rack = BaglogRack.objects.create(
            tenant=self.tenant, location=BaglogLocation.objects.create(
                tenant=self.tenant, name="Kumbung Transfer", kind=BaglogLocation.Kind.KUMBUNG,
            ), name="KU-KU001", code="KU-KU001", capacity=5,
        )
        transfer_response = self.client.post(f"/production/baglog/racks/{rack_b.qr_token}/", {
            "allocation": str(allocation.pk), "target_rack": str(to_kumbung_rack.pk),
            "good_count": "1", "reject_count": "1",
        })
        self.assertEqual(transfer_response.status_code, 302, transfer_response.context["move_form"].errors if transfer_response.context else transfer_response.content[:500])
        rack_page = self.client.get(f"/production/baglog/racks/{rack_b.qr_token}/")
        self.assertContains(rack_page, "Rak kosong")
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(rack=rack_b).values_list("quantity_delta", flat=True)), 0)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(rack=to_kumbung_rack).values_list("quantity_delta", flat=True)), 1)
        self.assertEqual(
            sum(BaglogRackStockMovement.objects.filter(rack=rack_b, note="Reject saat transfer ke Kumbung").values_list("quantity_delta", flat=True)),
            -1,
        )
        move_to_incubation = self.client.post("/production/baglog/stock/", {
            "action": "move_to_incubation", "process_date": timezone.localdate().isoformat(),
            "allocation": str(allocation.pk), "target_rack": str(rack_b.pk),
            "quantity": "2", "reject_count": "1",
        })
        self.assertRedirects(move_to_incubation, "/production/baglog/incubation/")
        updated_incubation_page = self.client.get("/production/baglog/incubation/")
        self.assertContains(updated_incubation_page, 'data-available="4"', html=False)
        self.assertNotContains(updated_incubation_page, 'data-available="6"', html=False)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(
            allocation=allocation, location=unplaced, rack__isnull=True,
            note__contains="Reject saat transfer ke Inkubasi",
        ).values_list("quantity_delta", flat=True)), -1)
        rack_page = self.client.get(f"/production/baglog/racks/{rack_b.qr_token}/")
        self.assertContains(rack_page, allocation.lot_number)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(rack=rack_b).values_list("quantity_delta", flat=True)), 1)

        brown = Variety.objects.create(tenant=self.tenant, name="Tiram Coklat", code="tiram-coklat")
        self._make_logging_lot(number="LG-RACK-BROWN", baglog_count=5, mixing_cost="5000", logging_cost="0")
        brown_sterilization = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            machine_id=machine.pk, reject_count=0,
        )
        brown_run = create_inoculation_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            source_run_id=brown_sterilization.pk,
            allocations=[{"variety_id": brown.pk, "baglog_count": 5, "reject_count": 0,
                          "seed_material_id": seed.pk, "seed_quantity": Decimal("1")}],
        )
        brown_allocation = brown_run.allocations.get()
        rack_balance = sum(BaglogRackStockMovement.objects.filter(rack=rack_b).values_list("quantity_delta", flat=True))
        empty_rack_response = self.client.post(f"/production/baglog/racks/{rack_b.qr_token}/", {
            "allocation": str(allocation.pk), "target_rack": str(to_kumbung_rack.pk),
            "good_count": str(rack_balance), "reject_count": "0",
        })
        self.assertEqual(empty_rack_response.status_code, 302, empty_rack_response.context["move_form"].errors if empty_rack_response.context else empty_rack_response.content[:300])
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(rack=rack_b).values_list("quantity_delta", flat=True)), 0)
        self.assertEqual(BaglogRack.objects.get(pk=rack_b.pk).qr_token, rack_b.qr_token)
        move_baglog_to_rack(
            tenant=self.tenant, user=self.owner, allocation_id=brown_allocation.pk,
            target_rack_id=rack_b.pk, quantity=2,
        )
        rack_page = self.client.get(f"/production/baglog/racks/{rack_b.qr_token}/")
        self.assertContains(rack_page, "Tiram Coklat")
        with self.assertRaisesMessage(ValueError, f"Kapasitas rak {rack_b.code} tidak mencukupi."):
            move_baglog_to_rack(
                tenant=self.tenant, user=self.owner, allocation_id=brown_allocation.pk,
                target_rack_id=rack_b.pk, quantity=3,
            )

    def _make_ready_baglog_stock(self, *, count=100, process_date=None):
        from datetime import timedelta

        process_date = process_date or (timezone.localdate() - timedelta(days=45))
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Jual", code="tiram-jual", incubation_days=30)
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="inoculation", defaults={"name": "Inokulasi"})[0]
        seed = create_material(tenant=self.tenant, name="Bibit Jual", unit=self.unit, material_use=use, phases=[phase])
        machine = self._make_steamer(capacity=count)
        sterilized = SterilizationRun.objects.create(
            tenant=self.tenant, process_date=process_date, machine=machine,
            steamer_capacity=count, effective_capacity=count, loaded_count=count,
            good_count=count, total_cost=Decimal(count * 1000), cost_per_baglog=Decimal("1000"),
        )
        inoculation = InoculationRun.objects.create(
            tenant=self.tenant, process_date=process_date, source_run=sterilized,
            baglog_count=count, good_count=count,
        )
        allocation = InoculationAllocation.objects.create(
            run=inoculation, variety=variety, baglog_count=count, reject_count=0,
            good_count=count, seed_material=seed, seed_quantity=Decimal("1"),
            seed_unit_cost=Decimal("0"), seed_cost=Decimal("0"), source_cost=Decimal(count * 1000),
            shared_material_cost=Decimal("0"), total_cost=Decimal(count * 1000),
            reject_memo=Decimal("0"), cost_per_baglog=Decimal("1000"),
        )
        location = BaglogLocation.objects.create(tenant=self.tenant, name="Kumbung Jual", kind=BaglogLocation.Kind.KUMBUNG)
        rack = BaglogRack.objects.create(tenant=self.tenant, location=location, name="Rak Jual", capacity=count)
        from ..domain.baglog_racks import move_baglog_to_rack
        move_baglog_to_rack(
            tenant=self.tenant, user=self.owner, allocation_id=allocation.pk,
            target_rack_id=rack.pk, quantity=count,
        )
        return variety, allocation, rack

    def test_baglog_sales_order_reserves_kumbung_stock_fulfills_and_calculates_partial_payment(self):
        from datetime import timedelta
        from ..domain.baglog_sales import (
            confirm_baglog_order, create_baglog_order, fulfill_baglog_order,
            invoice_balance, record_baglog_payment,
        )

        variety, allocation, rack = self._make_ready_baglog_stock(count=100)
        customer = Customer.objects.create(name="Pembeli Baglog")
        link = TenantCustomer.objects.create(tenant=self.tenant, customer=customer, is_buyer=True)
        BaglogSalePrice.objects.create(
            tenant=self.tenant, variety=variety, price_per_baglog=Decimal("2500"),
            effective_from=timezone.localdate() - timedelta(days=2),
        )
        BaglogSalePrice.objects.create(
            tenant=self.tenant, variety=variety, customer=link, price_per_baglog=Decimal("2300"),
            effective_from=timezone.localdate(),
        )
        order = create_baglog_order(
            tenant=self.tenant, customer_id=link.pk, user=self.owner,
            order_date=timezone.localdate(), note="Uji penjualan", lines=[(variety.pk, 120)],
        )
        line = order.lines.get()
        self.assertEqual(line.unit_price, Decimal("2300"))
        confirm_baglog_order(tenant=self.tenant, order_id=order.pk, user=self.owner)
        reservation = line.reservations.get()
        self.assertEqual(reservation.quantity, 100)
        self.assertEqual(sum(BaglogReservationMovement.objects.filter(reservation=reservation).values_list("quantity_delta", flat=True)), 100)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, rack=rack).values_list("quantity_delta", flat=True)), 100)
        with self.assertRaisesMessage(ValueError, "melebihi stok pesanan yang sudah dicadangkan"):
            fulfill_baglog_order(
                tenant=self.tenant, order_id=order.pk, user=self.owner,
                quantities={str(line.pk): 101},
            )
        self.assertFalse(BaglogInvoice.objects.filter(order=order).exists())
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, rack=rack).values_list("quantity_delta", flat=True)), 100)
        invoice = fulfill_baglog_order(
            tenant=self.tenant, order_id=order.pk, user=self.owner,
            quantities={str(line.pk): 60},
        )
        self.assertEqual(invoice.total, Decimal("138000"))
        invoice_line = invoice.lines.get()
        self.assertEqual(invoice_line.quantity, 60)
        self.assertEqual(invoice_line.line_total, Decimal("138000"))
        order.refresh_from_db()
        self.assertEqual(order.status, BaglogOrder.Status.PARTIAL)
        record_baglog_payment(
            tenant=self.tenant, invoice_id=invoice.pk, user=self.owner,
            payment_date=timezone.localdate(), amount=Decimal("40000"),
        )
        record_baglog_payment(
            tenant=self.tenant, invoice_id=invoice.pk, user=self.owner,
            payment_date=timezone.localdate(), amount=Decimal("25000"),
        )
        self.assertEqual(invoice_balance(invoice), Decimal("73000"))
        with self.assertRaisesMessage(ValueError, "melebihi sisa tagihan"):
            record_baglog_payment(
                tenant=self.tenant, invoice_id=invoice.pk, user=self.owner,
                payment_date=timezone.localdate(), amount=Decimal("74000"),
            )
        self.assertEqual(BaglogPayment.objects.filter(invoice=invoice).count(), 2)

    def test_baglog_sales_cancellation_releases_reservations_and_cross_tenant_reads_are_blocked(self):
        from ..domain.baglog_sales import confirm_baglog_order, create_baglog_order, reject_or_cancel_baglog_order

        variety, allocation, rack = self._make_ready_baglog_stock(count=10)
        customer = Customer.objects.create(name="Pembeli A")
        link = TenantCustomer.objects.create(tenant=self.tenant, customer=customer, is_buyer=True)
        BaglogSalePrice.objects.create(tenant=self.tenant, variety=variety, price_per_baglog=Decimal("1000"), effective_from=timezone.localdate())
        order = create_baglog_order(tenant=self.tenant, customer_id=link.pk, user=self.owner, order_date=timezone.localdate(), note="", lines=[(variety.pk, 8)])
        confirm_baglog_order(tenant=self.tenant, order_id=order.pk, user=self.owner)
        reservation = order.lines.get().reservations.get()
        reject_or_cancel_baglog_order(tenant=self.tenant, order_id=order.pk, user=self.owner, cancel=True)
        self.assertEqual(sum(BaglogReservationMovement.objects.filter(reservation=reservation).values_list("quantity_delta", flat=True)), 0)
        self.assertEqual(sum(BaglogRackStockMovement.objects.filter(allocation=allocation, rack=rack).values_list("quantity_delta", flat=True)), 10)

        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/sales/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Penjualan Baglog")
        self.assertContains(page, "Buat Pesanan Baglog")
        self.assertContains(page, "data-angka=\"rupiah\"", html=False)
        self.assertContains(page, 'id="baglog-order-modal"', html=False)
        self.assertContains(page, 'id="baglog-payment-modal"', html=False)
        self.client.force_login(self.other_owner)
        other_page = self.client.get("/production/baglog/sales/")
        self.assertEqual(other_page.status_code, 200)
        self.assertNotContains(other_page, order.order_number)
        self.assertNotContains(other_page, "Pembeli A")
        cross_tenant_post = self.client.post("/production/baglog/sales/", {"action": "confirm_order", "order_id": order.pk})
        self.assertEqual(cross_tenant_post.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, BaglogOrder.Status.CANCELLED)

    def test_baglog_sales_rejects_tenant_customer_and_variety_crossing(self):
        from ..domain.baglog_sales import create_baglog_order

        variety = Variety.objects.create(tenant=self.tenant, name="Jenis Harga", code="jenis-harga")
        foreign_variety = Variety.objects.create(tenant=self.other_tenant, name="Jenis Asing Harga", code="jenis-asing-harga")
        customer = Customer.objects.create(name="Customer Tenant A")
        link = TenantCustomer.objects.create(tenant=self.tenant, customer=customer, is_buyer=True)
        BaglogSalePrice.objects.create(tenant=self.tenant, variety=variety, price_per_baglog=Decimal("1000"), effective_from=timezone.localdate())
        with self.assertRaisesMessage(ValueError, "bukan milik tenant"):
            create_baglog_order(tenant=self.tenant, customer_id=link.pk, user=self.owner, order_date=timezone.localdate(), note="", lines=[(foreign_variety.pk, 1)])
        with self.assertRaisesMessage(ValueError, "tidak ditemukan"):
            create_baglog_order(tenant=self.other_tenant, customer_id=link.pk, user=self.other_owner, order_date=timezone.localdate(), note="", lines=[(variety.pk, 1)])
        self.assertFalse(BaglogOrder.objects.exists())
        self.client.force_login(self.owner)
        price_response = self.client.post("/production/baglog/sales/", {
            "action": "save_price", "price-variety": variety.pk, "price-customer": "",
            "price-price_per_baglog": "1.500", "price-effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(price_response.status_code, 302)
        self.assertEqual(BaglogSalePrice.objects.filter(tenant=self.tenant, variety=variety).count(), 2)
        order_response = self.client.post("/production/baglog/sales/", {
            "action": "create_order", "order-customer": link.pk,
            "order-order_date": timezone.localdate().isoformat(), "order-note": "",
            "lines-TOTAL_FORMS": "3", "lines-INITIAL_FORMS": "0",
            "lines-MIN_NUM_FORMS": "0", "lines-MAX_NUM_FORMS": "10",
            "lines-0-variety": variety.pk, "lines-0-quantity": "5",
            "lines-1-variety": "", "lines-1-quantity": "",
            "lines-2-variety": "", "lines-2-quantity": "",
        })
        self.assertEqual(order_response.status_code, 302)
        self.assertEqual(BaglogOrder.objects.filter(tenant=self.tenant).count(), 1)

    def test_rack_code_prefix_uses_first_two_letters_consistently(self):
        from ..models import rack_code_prefix

        self.assertEqual(rack_code_prefix(BaglogLocation.Kind.KUMBUNG, "Saya"), "KU-SA")
        self.assertEqual(rack_code_prefix(BaglogLocation.Kind.INCUBATION, "Équipe"), "IN-EQ")
        self.assertEqual(rack_code_prefix(BaglogLocation.Kind.INCUBATION, "Ruang 1"), "IN-RU")

    def test_rack_code_sequence_stops_at_999_without_partial_location(self):
        from ..models import next_rack_number

        BaglogRack.objects.create(
            tenant=self.tenant, location=BaglogLocation.objects.create(
                tenant=self.tenant, name="Teras Lama", kind=BaglogLocation.Kind.KUMBUNG,
            ), name="KU-TE999", code="KU-TE999", capacity=10,
        )
        self.assertEqual(next_rack_number(self.tenant.pk, "KU-TE"), 1000)
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/kumbung/", {
            "action": "create_location_and_racks", "name": "Teras Baru", "kind": BaglogLocation.Kind.KUMBUNG,
            "racks-TOTAL_FORMS": "1", "racks-INITIAL_FORMS": "0",
            "racks-MIN_NUM_FORMS": "0", "racks-MAX_NUM_FORMS": "30",
            "racks-0-capacity": "10",
            "racks-0-DELETE": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(BaglogLocation.objects.filter(tenant=self.tenant, name="Teras Baru").exists())
        self.assertContains(response, "melebihi batas 999")

    def test_inoculation_post_records_run_and_redirects_to_history(self):
        from pathlib import Path

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        variety_unused = Variety.objects.create(tenant=self.tenant, name="Tiram Coklat", code="tiram-coklat")
        seed = create_material(tenant=self.tenant, name="Bibit F2 Tiram Putih", unit=self.unit, material_use=use, phases=[phase], seed_variety=variety)
        unused_seed = create_material(tenant=self.tenant, name="Bibit F2 Tiram Coklat", unit=self.unit, material_use=use, phases=[phase], seed_variety=variety_unused)
        MaterialBalance.objects.create(material=seed, on_hand=Decimal("5"), average_unit_cost=Decimal("8000"), inventory_value=Decimal("40000"))
        MaterialBalance.objects.create(material=unused_seed, on_hand=Decimal("5"), average_unit_cost=Decimal("8000"), inventory_value=Decimal("40000"))
        self._make_logging_lot(number="LG-INOC-POST", baglog_count=10, mixing_cost="1000", logging_cost="0")
        machine = self._make_steamer(capacity=10)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/inoculation/")
        seed_field = page.context["form"][f"seed_material_{variety.pk}"]
        self.assertEqual(seed_field.value(), str(seed.pk))
        self.assertEqual(seed_field.field.widget.attrs["data-seed-locked"], "true")
        self.assertContains(page, f'name="seed_material_{variety.pk}" value="{seed.pk}"', html=False)
        self.assertContains(page, f'<select name="seed_material_{variety.pk}"', html=False)
        self.assertContains(page, 'data-inoculation-variety-cost=', html=False)
        self.assertContains(page, "Ringkasan Biaya Tahap Inokulasi")
        self.assertContains(page, "Biaya Tahap Sebelumnya")
        self.assertContains(page, "Belum diketahui")
        self.assertContains(page, "Rumus HPP: total biaya kumulatif sampai Inokulasi ÷ jumlah baglog baik.")
        self.assertContains(page, 'data-inoculation-seed-cost=', html=False)
        self.assertContains(page, 'data-inoculation-cost-per-baglog', html=False)
        self.assertContains(page, 'name="machine"', html=False)
        self.assertContains(page, "Biaya Overhead Bahan Pendukung")
        self.assertNotContains(page, "Overhead mesin tidak dibebankan")
        app_js = (Path(__file__).resolve().parent.parent / "static/tenancy/app.js").read_text()
        self.assertIn("const allocationCost=item.sourceCost+item.seedCost+shared+item.machineCost", app_js)
        self.assertIn("support:sharedMaterialCostScaled,machine:totalMachineCost", app_js)
        self.assertIn("totalSeedCost+=item.seedCost", app_js)
        self.assertIn("(totalCost+totalGood/2n)/totalGood", app_js)
        self.assertIn("`${this.formatRupiah(window.Angka.roundScaled(perGood,4))} / baglog baik`", app_js)
        self.assertNotIn(" / ${this.formatRupiah(window.Angka.roundScaled(allocationCost,4))} total", app_js)
        self.assertIn("maximumFractionDigits:0", app_js)
        self.assertContains(page, "Aksi Inokulasi")
        self.assertNotContains(page, "Pencatatan Inokulasi</h2>", html=False)
        response = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation", "process_date": timezone.localdate().isoformat(),
            "source_run": sterilized.pk, f"variety_count_{variety.pk}": "10",
            f"variety_reject_{variety.pk}": "0", f"seed_material_{variety.pk}": seed.pk,
            f"seed_qty_{variety.pk}": "1,5",
            f"variety_count_{variety_unused.pk}": "0", f"variety_reject_{variety_unused.pk}": "0",
            f"seed_material_{variety_unused.pk}": unused_seed.pk, f"seed_qty_{variety_unused.pk}": "0",
        })
        self.assertRedirects(response, "/production/baglog/inoculation/")
        run = InoculationRun.objects.get(tenant=self.tenant)
        self.assertEqual(run.good_count, 10)
        self.assertEqual(run.allocations.get().seed_quantity, Decimal("1.5000"))
        allocation = run.allocations.get()
        self.assertEqual(allocation.lot_number, f"BG{self.tenant.pk}-{timezone.localdate():%d%m%y}-{allocation.pk}")
        self.assertContains(self.client.get("/production/baglog/inoculation/"), run.allocations.get().lot_number)

    def test_inoculation_run_accepts_multiple_sources_with_weighted_cost_and_tracks_each_lot(self):
        from ..domain.inoculation_runs import create_inoculation_run
        from ..domain.sterilization_runs import create_sterilization_run
        from ..models import InoculationRunSource

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        seed = create_material(tenant=self.tenant, name="Bibit", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=seed, on_hand=Decimal("10"), average_unit_cost=Decimal("0"), inventory_value=Decimal("0"))
        self._make_logging_lot(number="LG-SOURCE-A", baglog_count=10, mixing_cost="10000", logging_cost="0")
        self._make_logging_lot(number="LG-SOURCE-B", baglog_count=10, mixing_cost="20000", logging_cost="0")
        machine = self._make_steamer(capacity=10)
        first = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        second = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        run = create_inoculation_run(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            source_runs=[
                {"source_run_id": first.pk, "baglog_count": 5},
                {"source_run_id": second.pk, "baglog_count": 5},
            ],
            allocations=[{"variety_id": variety.pk, "baglog_count": 10, "reject_count": 0, "seed_material_id": seed.pk, "seed_quantity": Decimal("1")}],
        )
        snapshots = list(InoculationRunSource.objects.filter(run=run).order_by("sterilization_run_id"))
        self.assertEqual(len(snapshots), 2)
        self.assertEqual([item.baglog_count for item in snapshots], [5, 5])
        self.assertEqual(run.allocations.get().source_cost, Decimal("15000.0000"))
        self.assertEqual(run.allocations.get().cost_per_baglog, Decimal("1500.0000"))
        with self.assertRaisesMessage(ValueError, "melebihi sisa 5"):
            create_inoculation_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                source_runs=[{"source_run_id": first.pk, "baglog_count": 6}, {"source_run_id": second.pk, "baglog_count": 4}],
                allocations=[{"variety_id": variety.pk, "baglog_count": 10, "reject_count": 0, "seed_material_id": seed.pk, "seed_quantity": Decimal("1")}],
            )

        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation", "process_date": timezone.localdate().isoformat(),
            "source_run": [str(first.pk), str(second.pk)],
            f"source_qty_{first.pk}": "4", f"source_qty_{second.pk}": "4",
            f"variety_count_{variety.pk}": "8", f"variety_reject_{variety.pk}": "0",
            f"seed_material_{variety.pk}": str(seed.pk), f"seed_qty_{variety.pk}": "1",
        })
        self.assertRedirects(response, "/production/baglog/inoculation/")
        self.assertEqual(InoculationRun.objects.filter(tenant=self.tenant).count(), 2)
        self.assertEqual(InoculationRunSource.objects.filter(run__tenant=self.tenant).count(), 4)

    def test_inoculation_run_stock_failure_rolls_back_run_allocations_and_source_use(self):
        from ..domain.inoculation_runs import create_inoculation_run

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed = create_material(tenant=self.tenant, name="Bibit Stok Kurang", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=seed, on_hand=Decimal("1"), average_unit_cost=Decimal("100"), inventory_value=Decimal("100"))
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Putih", code="tiram-putih")
        self._make_logging_lot(number="LG-INOC-ROLLBACK", baglog_count=10, mixing_cost="1000", logging_cost="0")
        machine = self._make_steamer(capacity=10)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        with self.assertRaisesMessage(ValueError, "Stok bibit"):
            create_inoculation_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), source_run_id=sterilized.pk,
                allocations=[{"variety_id": variety.pk, "baglog_count": 10, "reject_count": 0, "seed_material_id": seed.pk, "seed_quantity": Decimal("2")}],
            )
        self.assertFalse(InoculationRun.objects.filter(tenant=self.tenant).exists())
        self.assertEqual(MaterialBalance.objects.get(material=seed).on_hand, Decimal("1"))
        self.assertEqual(MaterialMovement.objects.filter(material=seed, kind=MaterialMovement.Kind.CONSUMPTION).count(), 0)
        self.client.force_login(self.owner)
        response = self.client.get("/production/baglog/inoculation/")
        self.assertEqual(response.context["available_by_run"][sterilized.pk], 10)

    def test_inoculation_rejects_cross_tenant_source_or_variety(self):
        from ..domain.inoculation_runs import create_inoculation_run

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed = create_material(tenant=self.tenant, name="Bibit Lokal", unit=self.unit, material_use=use, phases=[phase])
        other_variety = Variety.objects.create(tenant=self.other_tenant, name="Jamur Lain", code="jamur-lain")
        self._make_logging_lot(number="LG-INOC-TENANT", baglog_count=10, mixing_cost="1000", logging_cost="0")
        machine = self._make_steamer(capacity=10)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=machine.pk, reject_count=0)
        with self.assertRaisesMessage(ValueError, "Jenis jamur tidak aktif atau bukan milik tenant ini"):
            create_inoculation_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), source_run_id=sterilized.pk,
                allocations=[{"variety_id": other_variety.pk, "baglog_count": 10, "reject_count": 0, "seed_material_id": seed.pk, "seed_quantity": Decimal("1")}],
            )

    def test_inoculation_rejects_foreign_or_wrong_category_machine(self):
        from ..domain.inoculation_runs import create_inoculation_run

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        seed = create_material(tenant=self.tenant, name="Bibit Mesin Asing", unit=self.unit, material_use=use, phases=[phase])
        variety = Variety.objects.create(tenant=self.tenant, name="Tiram Mesin Asing", code="tiram-mesin-asing")
        self._make_logging_lot(number="LG-INOC-MACHINE-ASING", baglog_count=10, mixing_cost="1000", logging_cost="0")
        steamer = self._make_steamer(capacity=10)
        from ..domain.sterilization_runs import create_sterilization_run
        sterilized = create_sterilization_run(tenant=self.tenant, user=self.owner, process_date=timezone.localdate(), machine_id=steamer.pk, reject_count=0)
        allocation = [{
            "variety_id": variety.pk, "baglog_count": 10, "reject_count": 0,
            "seed_material_id": seed.pk, "seed_quantity": Decimal("1"),
        }]
        foreign = ProductionMachine.objects.create(
            tenant=self.other_tenant, name="Laminar Asing", category=ProductionMachine.Category.INOCULATION,
        )
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/inoculation/")
        self.assertNotContains(page, foreign.name)
        with self.assertRaisesMessage(ValueError, "Mesin Inokulasi tidak aktif atau bukan milik tenant ini"):
            create_inoculation_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                source_run_id=sterilized.pk, allocations=allocation, machine_id=foreign.pk,
            )
        mixer = ProductionMachine.objects.create(
            tenant=self.tenant, name="Mixer Bukan Inokulasi", category=ProductionMachine.Category.MIXER,
        )
        with self.assertRaisesMessage(ValueError, "Mesin Inokulasi tidak aktif atau bukan milik tenant ini"):
            create_inoculation_run(
                tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                source_run_id=sterilized.pk, allocations=allocation, machine_id=mixer.pk,
            )

    def test_inoculation_preset_rejects_cross_tenant_material_and_operator_cannot_manage(self):
        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="inoculation", name="Inokulasi")
        local = create_material(tenant=self.tenant, name="Disinfektan Lokal", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=use, phases=[phase])
        other_unit = self.other_tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0]
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="inoculation", name="Inokulasi")
        foreign = create_material(tenant=self.other_tenant, name="Bibit Asing", unit=other_unit, material_use=other_use, phases=[other_phase])
        self.client.force_login(self.owner)
        denied = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation_preset", "name": "Preset Silang", "standard_baglog_count": "100",
            "material_id_1": str(foreign.pk), "material_qty_1": "1",
        })
        self.assertEqual(denied.status_code, 200)
        self.assertTrue(denied.context["preset_modal_open"])
        self.assertFalse(InoculationPreset.objects.filter(tenant=self.tenant).exists())
        seed = create_material(tenant=self.tenant, name="Bibit F2", unit=self.unit, material_use=use, phases=[phase])
        raw_denied = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation_preset", "name": "Preset Bibit", "standard_baglog_count": "100",
            "material_id_1": str(seed.pk), "material_qty_1": "1",
        })
        self.assertEqual(raw_denied.status_code, 200)
        self.assertTrue(raw_denied.context["preset_modal_open"])
        self.assertFalse(InoculationPreset.objects.filter(tenant=self.tenant).exists())
        valid = self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation_preset", "name": "Preset Operator", "standard_baglog_count": "50",
            "material_id_1": str(local.pk), "material_qty_1": "1",
        })
        self.assertRedirects(valid, "/production/baglog/inoculation/")
        operator = self.User.objects.create_user("inoculation-operator", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR)
        self.client.force_login(operator)
        self.assertEqual(self.client.post("/production/baglog/inoculation/", {
            "action": "save_inoculation_preset", "name": "Tak Sah", "standard_baglog_count": "1",
        }).status_code, 403)

    def test_sterilization_form_consumes_phase_material_and_includes_cost_in_hpp(self):
        logging = self._make_logging_lot(number="LG-MATERIAL", baglog_count=50, mixing_cost="25000", logging_cost="0")
        machine = self._make_steamer(capacity=50)
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="sterilization", defaults={"name": "Sterilisasi"})[0]
        material = create_material(tenant=self.tenant, name="Kapur Sterilisasi", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=material, on_hand=Decimal("10"), average_unit_cost=Decimal("2000"), inventory_value=Decimal("20000"))
        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/sterilization/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual({item["id"] for item in page.context["material_picker_options"]}, {material.pk})
        preview = page.context["sterilization_preview_data"][str(machine.pk)]
        self.assertEqual(Decimal(preview["input_cost"]), Decimal("25000.0000"))
        self.assertEqual(preview["loaded_count"], 50)
        self.assertContains(page, "Pemakaian Bahan Sterilisasi")
        self.assertContains(page, "Ringkasan Biaya Tahap Sterilisasi")
        self.assertContains(page, "Tidak dibebankan pada tahap ini")
        self.assertContains(page, 'role="tablist" aria-label="Data produksi Sterilisasi"', html=False)
        self.assertContains(page, 'role="tab" aria-controls="sterilization-queue-panel"', html=False)
        self.assertContains(page, 'role="tabpanel" aria-labelledby="sterilization-queue-tab"', html=False)
        self.assertContains(page, 'role="tabpanel" aria-labelledby="sterilization-history-tab"', html=False)
        self.assertContains(page, "Biaya Overhead Mesin", html=False)
        self.assertContains(page, "Tidak dibebankan pada tahap ini", html=False)
        self.assertContains(page, 'data-angka="qty"', html=False)
        self.assertContains(page, 'data-sterilization-reject="true"', html=False)
        self.assertNotContains(page, "name=\"note\"", html=False)
        self.assertNotContains(page, "Catatan", html=False)

        response = self.client.post("/production/baglog/sterilization/", {
            "action": "save_sterilization", "process_date": timezone.localdate().isoformat(),
            "machine": machine.pk, "reject_count": "5",
            "material_id_1": str(material.pk), "material_qty_1": "2",
        })
        self.assertRedirects(response, "/production/baglog/sterilization/")
        run = SterilizationRun.objects.get(tenant=self.tenant)
        self.assertEqual(run.material_cost, Decimal("4000.0000"))
        self.assertEqual(run.direct_cost, Decimal("0.0000"))
        self.assertEqual(run.total_cost, Decimal("29000.0000"))
        self.assertEqual(run.cost_per_baglog, Decimal("644.4444"))
        snapshot = run.materials.get()
        self.assertEqual((snapshot.quantity, snapshot.unit_cost, snapshot.line_cost), (Decimal("2"), Decimal("2000"), Decimal("4000.0000")))
        movement = MaterialMovement.objects.get(material=material, kind=MaterialMovement.Kind.CONSUMPTION)
        self.assertEqual(movement.quantity_delta, Decimal("-2"))
        self.assertIn(run.run_number, movement.note)
        self.assertEqual(MaterialBalance.objects.get(material=material).on_hand, Decimal("8"))
        self.assertEqual(logging.sterilization_inputs.get().loaded_count, 50)

    def test_sterilization_material_stock_failure_rolls_back_run_and_queue(self):
        logging = self._make_logging_lot(number="LG-ROLLBACK", baglog_count=20, mixing_cost="10000", logging_cost="0")
        machine = self._make_steamer(capacity=20)
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="sterilization", defaults={"name": "Sterilisasi"})[0]
        material = create_material(tenant=self.tenant, name="Bahan Stok Kurang", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=material, on_hand=Decimal("1"), average_unit_cost=Decimal("500"), inventory_value=Decimal("500"))
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/sterilization/", {
            "action": "save_sterilization", "process_date": timezone.localdate().isoformat(),
            "machine": machine.pk, "reject_count": "0", "material_id_1": str(material.pk), "material_qty_1": "2",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["modal_open"])
        self.assertFalse(SterilizationRun.objects.filter(tenant=self.tenant).exists())
        self.assertFalse(MaterialMovement.objects.filter(material=material, kind=MaterialMovement.Kind.CONSUMPTION).exists())
        self.assertEqual(logging.sterilization_inputs.count(), 0)
        self.assertContains(response, "Stok")

    def test_sterilization_rejects_material_from_wrong_phase_or_tenant(self):
        logging = self._make_logging_lot(number="LG-BAD-MATERIAL", baglog_count=20, mixing_cost="10000", logging_cost="0")
        machine = self._make_steamer(capacity=20)
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        logging_phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        wrong_phase = create_material(tenant=self.tenant, name="Bahan Logging saja", unit=self.unit, material_use=use, phases=[logging_phase])
        other_unit = self.other_tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0]
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="sterilization", name="Sterilisasi")
        remote = create_material(tenant=self.other_tenant, name="Bahan tenant lain", unit=other_unit, material_use=other_use, phases=[other_phase])
        self.client.force_login(self.owner)
        for material in (wrong_phase, remote):
            response = self.client.post("/production/baglog/sterilization/", {
                "action": "save_sterilization", "process_date": timezone.localdate().isoformat(),
                "machine": machine.pk, "reject_count": "0", "material_id_1": material.pk, "material_qty_1": "1",
            })
            self.assertEqual(response.status_code, 200)
            self.assertFalse(SterilizationRun.objects.filter(tenant=self.tenant).exists())
        self.assertEqual(logging.sterilization_inputs.count(), 0)

    def test_machine_capacity_is_required_only_for_steamer_and_hidden_field_is_cleared(self):
        from ..forms.machine import ProductionMachineForm

        MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("20"), effective_from=timezone.localdate(),
        )
        base = {
            "name": "Steamer Form", "category": ProductionMachine.Category.STEAMER,
            "steamer_capacity": "", "acquisition_year": "2020",
            "acquisition_cost": "12.000.000", "useful_life_years": "10", "residual_value": "1.000.000",
        }
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("steamer_capacity", form.errors)
        base.update(name="Steamer Form", steamer_capacity="400")
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertEqual(machine.steamer_capacity, 400)
        self.assertEqual(machine.energy_type, MachineEnergyRate.EnergyType.ELECTRICITY)
        self.assertEqual(machine.motor_power, Decimal("0"))
        self.assertEqual(machine.standard_consumption, Decimal("0"))
        self.assertEqual(machine.useful_life_years, 10)
        self.assertEqual(machine.acquisition_cost, Decimal("12000000"))
        self.assertEqual(machine.residual_value, Decimal("1000000"))
        base.update(
            name="Mixer Form", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power_hp="1",
            motor_efficiency_percent="85", throughput_baglogs_per_hour="500",
            steamer_capacity="400",
        )
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertIsNone(machine.steamer_capacity)
        self.assertEqual(machine.motor_power_hp, Decimal("1"))
        self.assertEqual(machine.motor_efficiency_percent, Decimal("85"))
        self.assertEqual(machine.throughput_baglogs_per_hour, Decimal("500"))

        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Steamer UI", "category": ProductionMachine.Category.STEAMER,
            "steamer_capacity": "400", "acquisition_year": "2020",
            "acquisition_cost": "12.000.000", "useful_life_years": "10", "residual_value": "1.000.000",
        })
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/settings/machines/")
        self.assertContains(page, "Kapasitas Steamer")
        self.assertContains(page, "Data penyusutan mesin")
        self.assertContains(page, 'id="machine-energy-fields"')

    def test_mixing_material_filter_matches_all_requested_criteria_and_tenant(self):
        from ..domain.material_filters import mixing_recipe_materials

        baglog = self.tenant.material_uses.create(code="baglog", name="Baglog")
        both = self.tenant.material_uses.create(code="both", name="Keduanya")
        mixing = self.tenant.material_phases.create(code="mixing", name="Mixing")
        logging = self.tenant.material_phases.create(code="logging", name="Logging")
        accepted = [
            create_material(tenant=self.tenant, name="Serbuk Baglog", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[mixing]),
            create_material(tenant=self.tenant, name="Dedak Keduanya", kind=Material.Kind.RAW, unit=self.unit, material_use=both, phases=[mixing]),
        ]
        create_material(tenant=self.tenant, name="Kemasan Mixing", kind=Material.Kind.PACKAGING, unit=self.unit, material_use=baglog, phases=[mixing])
        create_material(tenant=self.tenant, name="Serbuk Bibit", kind=Material.Kind.RAW, unit=self.unit, material_use=self.tenant.material_uses.create(code="seed", name="Bibit"), phases=[mixing])
        create_material(tenant=self.tenant, name="Serbuk Logging", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[logging])
        create_material(tenant=self.tenant, name="Serbuk Tanpa Fase", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog)
        inactive = create_material(tenant=self.tenant, name="Serbuk Nonaktif", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[mixing], is_active=False)
        other_unit = self.other_tenant.units.create(code="kg", name="Kilogram")
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="mixing", name="Mixing")
        create_material(tenant=self.other_tenant, name="Bahan tenant lain", kind=Material.Kind.RAW, unit=other_unit, material_use=other_use, phases=[other_phase])

        results = list(mixing_recipe_materials(self.tenant))
        self.assertEqual(set(results), set(accepted))
        self.assertNotIn(inactive, results)
        self.assertEqual(list(mixing_recipe_materials(None)), [])

        self.client.force_login(self.owner)
        response = self.client.get("/production/baglog/mixing/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {item["id"] for item in response.context["material_picker_options"]},
            {material.pk for material in accepted},
        )
        self.assertContains(response, "Nama Bahan")
        self.assertContains(response, "Jumlah")
        self.assertContains(response, "Satuan")
        self.assertContains(response, "Biaya")
        response_html = response.content.decode()
        self.assertLess(response_html.index("/static/tenancy/app.js"), response_html.index("alpinejs@3.x.x"))
        self.assertContains(response, 'x-data="materialPicker()"', html=False)
        self.assertNotContains(response, "Pemilih bahan reusable untuk baris resep")
        self.assertNotContains(response, "material_picker_script_id")
        self.assertContains(response, "Pengaturan Resep Mixing")
        self.assertContains(response, 'id="mixing-recipe-modal"', html=False)
        self.assertNotContains(response, "data-validation-failed", html=False)
        self.assertNotContains(response, "recipe_modal_open", html=False)
        self.assertNotContains(response, "data-validation-failed", html=False)
        self.assertContains(response, 'data-angka="int"', html=False)
        self.assertContains(response, 'name="standard_baglog_count"', html=False)
        self.assertContains(response, 'data-angka="int"', html=False)
        self.assertContains(response, "Simpan resep")
        self.assertContains(response, 'role="tablist" aria-label="Data Mixing"', html=False)
        self.assertContains(response, 'id="mixing-recipes-panel"', html=False)
        self.assertContains(response, 'id="mixing-history-panel"', html=False)

    def test_mixing_recipe_post_saves_tenant_scoped_version_and_lines(self):
        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="mixing", name="Mixing")
        material = create_material(
            tenant=self.tenant, name="Dedak Resep", kind=Material.Kind.RAW,
            unit=self.unit, material_use=use, phases=[phase],
        )
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/mixing/", {
            "name": "Resep Standar", "standard_baglog_count": "35",
            "reference_material_id": str(material.pk),
            "material_id_1": str(material.pk), "material_qty_1": "3,5",
        })
        self.assertRedirects(response, "/production/baglog/mixing/")
        recipe = MixingRecipe.objects.get(tenant=self.tenant, name="Resep Standar")
        version = MixingRecipeVersion.objects.get(recipe=recipe, version=1)
        line = MixingRecipeLine.objects.get(version=version)
        self.assertEqual(version.standard_baglog_count, 35)
        self.assertEqual(version.reference_material, material)
        self.assertEqual(line.quantity, Decimal("3.5"))
        self.assertContains(self.client.get("/production/baglog/mixing/"), "Resep Standar")

    def test_mixing_recipe_post_rejects_cross_tenant_material_and_operator(self):
        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        phase = self.tenant.material_phases.create(code="mixing", name="Mixing")
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="mixing", name="Mixing")
        other_unit = self.other_tenant.units.create(code="kg", name="Kilogram")
        other_material = create_material(
            tenant=self.other_tenant, name="Rahasia tenant lain", kind=Material.Kind.RAW,
            unit=other_unit, material_use=other_use, phases=[other_phase],
        )
        own_material = create_material(
            tenant=self.tenant, name="Dedak Lokal", kind=Material.Kind.RAW,
            unit=self.unit, material_use=use, phases=[phase],
        )
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/mixing/", {
            "name": "Resep Tak Valid", "standard_baglog_count": "35",
            "reference_material_id": str(other_material.pk),
            "material_id_1": str(other_material.pk), "material_qty_1": "2",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["recipe_modal_open"])
        self.assertFalse(MixingRecipe.objects.filter(tenant=self.tenant).exists())
        self.assertContains(response, "Bahan tidak tersedia")
        self.assertContains(response, 'id="mixing-recipe-modal"', html=False)

        operator = self.User.objects.create_user("mixing-operator", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR)
        self.client.force_login(operator)
        denied = self.client.post("/production/baglog/mixing/", {
            "name": "Resep Operator", "standard_baglog_count": "35",
            "reference_material_id": str(own_material.pk),
            "material_id_1": str(own_material.pk), "material_qty_1": "2",
        })
        self.assertEqual(denied.status_code, 403)
        self.assertFalse(MixingRecipe.objects.filter(tenant=self.tenant).exists())

    def _make_mixing_recipe(self, *, tenant=None, material=None):
        tenant = tenant or self.tenant
        suffix = Material.objects.filter(tenant=tenant).count()
        if material is None:
            use = tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
            phase = tenant.material_phases.get_or_create(code="mixing", defaults={"name": "Mixing"})[0]
            unit = self.unit if tenant == self.tenant else tenant.units.get_or_create(code="kg", defaults={"name": "Kilogram"})[0]
            material = create_material(
                tenant=tenant, name=f"Bahan Resep Mixing {suffix}", kind=Material.Kind.RAW,
                unit=unit, material_use=use, phases=[phase],
            )
        recipe = MixingRecipe.objects.create(tenant=tenant, name=f"Resep Batch {suffix}")
        version = MixingRecipeVersion.objects.create(
            recipe=recipe, version=1, standard_baglog_count=100,
            reference_material=material,
        )
        MixingRecipeLine.objects.create(version=version, material=material, quantity=Decimal("10"))
        return version, material

    def test_mixing_batch_post_generates_number_and_snapshots_costs(self):
        from ..models import MachineEnergyRate

        version, material = self._make_mixing_recipe()
        MaterialBalance.objects.create(
            material=material, on_hand=Decimal("10"),
            average_unit_cost=Decimal("3000"), inventory_value=Decimal("30000"),
        )
        MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("10"), effective_from=timezone.localdate(),
        )
        machine = ProductionMachine.objects.create(
            tenant=self.tenant, name="Mixer Uji", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("10"), basis_baglogs=100,
        )
        ProductionMachine.objects.create(
            tenant=self.tenant, name="Mixer Tidak Dipakai", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("30"), basis_baglogs=100,
        )
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "recipe_version_id": str(version.pk), "material_id_1": str(material.pk),
            "material_qty_1": "5", "machine_ids": [str(machine.pk)],
        })
        self.assertEqual(response.status_code, 302, response.context["batch_form"].errors.as_json() if response.context else response.content[:2000])
        batch = MixingBatch.objects.get(tenant=self.tenant)
        self.assertEqual(batch.batch_number, f"MX-{timezone.localdate():%d%m%y}-01")
        self.assertEqual(batch.estimated_baglog_count, 50)
        self.assertEqual(batch.material_cost, Decimal("15000.0000"))
        self.assertEqual(batch.machine_overhead, Decimal("50.0000"))
        self.assertEqual(batch.total_cost, Decimal("15050.0000"))
        self.assertEqual(batch.estimated_cost_per_baglog, Decimal("301.0000"))
        self.assertNotContains(self.client.get("/production/baglog/mixing/"), "data-batch-error", html=False)
        self.assertNotContains(self.client.get("/production/baglog/mixing/"), "data-validation-failed", html=False)
        self.assertEqual(batch.materials.get().unit_cost, Decimal("3000.00000000"))
        self.assertEqual(MaterialMovement.objects.filter(material=material, kind=MaterialMovement.Kind.CONSUMPTION).count(), 1)

        response = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "recipe_version_id": str(version.pk), "material_id_1": str(material.pk),
            "material_qty_1": "1",
        })
        self.assertEqual(response.status_code, 302)
        without_machine = MixingBatch.objects.exclude(pk=batch.pk).get()
        self.assertEqual(without_machine.machine_overhead, Decimal("0.0000"))

    def test_mixing_batch_manual_mode_requires_estimate_and_saves_without_recipe(self):
        _, material = self._make_mixing_recipe()
        MaterialBalance.objects.create(
            material=material, on_hand=Decimal("10"),
            average_unit_cost=Decimal("3000"), inventory_value=Decimal("30000"),
        )
        self.client.force_login(self.owner)
        rejected = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "material_id_1": str(material.pk), "material_qty_1": "2",
        })
        self.assertEqual(rejected.status_code, 200)
        self.assertContains(rejected, "Isi estimasi jumlah baglog untuk mode manual.", html=False)
        self.assertFalse(MixingBatch.objects.filter(tenant=self.tenant).exists())

        saved = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "estimated_baglog_count": "40",
            "material_id_1": str(material.pk), "material_qty_1": "2",
        })
        self.assertEqual(saved.status_code, 302)
        batch = MixingBatch.objects.get(tenant=self.tenant)
        self.assertIsNone(batch.recipe_version)
        self.assertEqual(batch.estimated_baglog_count, 40)
        self.assertEqual(batch.material_cost, Decimal("6000.0000"))
        self.assertEqual(batch.machine_overhead, Decimal("0.0000"))
        self.assertEqual(batch.estimated_cost_per_baglog, Decimal("150.0000"))
        page = self.client.get("/production/baglog/mixing/")
        self.assertContains(page, "Manual (tanpa resep)")
        self.assertContains(page, 'name="estimated_baglog_count"', html=False)
        self.assertContains(page, ':readonly="quantityLocked(row)"', html=False)
        self.assertContains(page, "quantityLocked(row) ? 'true' : 'false'", html=False)

    def test_daily_process_numbers_are_sequential_and_tenant_scoped(self):
        process_date = timezone.localdate()
        version, _ = self._make_mixing_recipe()
        first_batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version,
            estimated_baglog_count=10, process_date=process_date,
        )
        second_batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version,
            estimated_baglog_count=10, process_date=process_date,
        )
        other_version, _ = self._make_mixing_recipe(tenant=self.other_tenant)
        other_batch = MixingBatch.objects.create(
            tenant=self.other_tenant, recipe_version=other_version,
            estimated_baglog_count=10, process_date=process_date,
        )
        date_suffix = process_date.strftime("%d%m%y")
        self.assertEqual(first_batch.batch_number, f"MX-{date_suffix}-01")
        self.assertEqual(second_batch.batch_number, f"MX-{date_suffix}-02")
        self.assertEqual(other_batch.batch_number, f"MX-{date_suffix}-01")

        first_logging = BaglogLogging.objects.create(
            tenant=self.tenant, mixing_batch=first_batch, process_date=process_date, baglog_count=10,
        )
        second_logging = BaglogLogging.objects.create(
            tenant=self.tenant, mixing_batch=second_batch, process_date=process_date, baglog_count=10,
        )
        self.assertEqual(first_logging.log_number, f"LG-{date_suffix}-01")
        self.assertEqual(second_logging.log_number, f"LG-{date_suffix}-02")

        steamer = self._make_steamer(capacity=10)
        from ..domain.sterilization_runs import create_sterilization_run
        first_run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=process_date,
            machine_id=steamer.pk, reject_count=0,
        )
        second_run = create_sterilization_run(
            tenant=self.tenant, user=self.owner, process_date=process_date,
            machine_id=steamer.pk, reject_count=0,
        )
        self.assertEqual(first_run.run_number, f"ST-{date_suffix}-01")
        self.assertEqual(second_run.run_number, f"ST-{date_suffix}-02")

    def test_mixing_batch_rejects_insufficient_stock_without_partial_writes(self):
        version, material = self._make_mixing_recipe()
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "recipe_version_id": str(version.pk), "material_id_1": str(material.pk),
            "material_qty_1": "50",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["batch_modal_open"])
        self.assertFalse(MixingBatch.objects.filter(tenant=self.tenant).exists())
        self.assertFalse(MaterialMovement.objects.filter(material=material, kind=MaterialMovement.Kind.CONSUMPTION).exists())
        self.assertContains(response, "Stok")

    def test_mixing_batch_cannot_use_another_tenants_recipe(self):
        version, _ = self._make_mixing_recipe(tenant=self.other_tenant)
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/mixing/", {
            "action": "save_batch", "process_date": timezone.localdate().isoformat(),
            "recipe_version_id": str(version.pk), "material_id_1": str(self.material.pk),
            "material_qty_1": "1",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(MixingBatch.objects.filter(tenant=self.tenant).exists())

    def test_sterilization_materials_accept_energy_and_mixing_rejects_it(self):
        from ..domain.material_filters import mixing_recipe_materials, sterilization_materials

        use = self.tenant.material_uses.create(code="baglog", name="Baglog")
        sterilization_phase = self.tenant.material_phases.create(code="sterilization", name="Sterilisasi")
        mixing_phase = self.tenant.material_phases.create(code="mixing", name="Mixing")
        raw = create_material(
            tenant=self.tenant, name="Bahan Sterilisasi", kind=Material.Kind.RAW,
            unit=self.unit, material_use=use, phases=[sterilization_phase],
        )
        fuel = create_material(
            tenant=self.tenant, name="Solar Steamer", kind=Material.Kind.ENERGY,
            unit=self.unit, material_use=use, phases=[sterilization_phase],
        )
        mixing_material = create_material(
            tenant=self.tenant, name="Bahan Mixing", kind=Material.Kind.RAW,
            unit=self.unit, material_use=use, phases=[mixing_phase],
        )
        self.assertEqual(set(sterilization_materials(self.tenant)), {raw, fuel})
        self.assertEqual(set(mixing_recipe_materials(self.tenant)), {mixing_material})

    def test_logging_material_filter_matches_all_requested_criteria_and_tenant(self):
        from ..domain.material_filters import logging_materials

        baglog = self.tenant.material_uses.create(code="baglog", name="Baglog")
        both = self.tenant.material_uses.create(code="both", name="Keduanya")
        logging = self.tenant.material_phases.create(code="logging", name="Logging")
        mixing = self.tenant.material_phases.create(code="mixing", name="Mixing")
        accepted = [
            create_material(tenant=self.tenant, name="Bahan Logging", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[logging]),
            create_material(tenant=self.tenant, name="Bahan Logging Keduanya", kind=Material.Kind.RAW, unit=self.unit, material_use=both, phases=[logging]),
            create_material(tenant=self.tenant, name="Majun Logging", kind=Material.Kind.SUPPORT, unit=self.unit, material_use=both, phases=[logging]),
        ]
        create_material(tenant=self.tenant, name="Kemasan Logging", kind=Material.Kind.PACKAGING, unit=self.unit, material_use=baglog, phases=[logging])
        create_material(tenant=self.tenant, name="Bahan Mixing", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[mixing])
        create_material(tenant=self.tenant, name="Bahan tanpa penggunaan", kind=Material.Kind.RAW, unit=self.unit, phases=[logging])
        create_material(tenant=self.tenant, name="Bahan tanpa fase", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog)
        create_material(tenant=self.tenant, name="Bahan Logging nonaktif", kind=Material.Kind.RAW, unit=self.unit, material_use=baglog, phases=[logging], is_active=False)

        other_unit = self.other_tenant.units.create(code="kg", name="Kilogram")
        other_use = self.other_tenant.material_uses.create(code="baglog", name="Baglog")
        other_phase = self.other_tenant.material_phases.create(code="logging", name="Logging")
        create_material(tenant=self.other_tenant, name="Bahan Logging tenant lain", kind=Material.Kind.RAW, unit=other_unit, material_use=other_use, phases=[other_phase])

        self.assertEqual(set(logging_materials(self.tenant)), set(accepted))
        self.assertEqual(list(logging_materials(None)), [])

    def test_logging_post_uses_mixing_results_consumes_stock_and_snapshots_cost(self):
        from ..domain.material_filters import logging_materials

        version, _ = self._make_mixing_recipe()
        batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version, estimated_baglog_count=100,
            material_cost=Decimal("30000"), machine_overhead=Decimal("5000"), total_cost=Decimal("35000"),
        )
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        material = create_material(
            tenant=self.tenant, name="Plastik Logging", kind=Material.Kind.RAW,
            unit=self.unit, material_use=use, phases=[phase],
        )
        MaterialBalance.objects.create(material=material, on_hand=Decimal("10"), average_unit_cost=Decimal("2000"), inventory_value=Decimal("20000"))
        MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("20"), effective_from=timezone.localdate(),
        )
        press = ProductionMachine.objects.create(
            tenant=self.tenant, name="Press Logging Uji", category=ProductionMachine.Category.BAGLOG_PRESS,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("10"), basis_baglogs=100,
        )
        ProductionMachine.objects.create(
            tenant=self.tenant, name="Press Tidak Dipakai", category=ProductionMachine.Category.BAGLOG_PRESS,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("30"), basis_baglogs=100,
        )
        self.client.force_login(self.owner)
        self.client.force_login(self.other_owner)
        other_page = self.client.get("/production/baglog/logging/")
        self.assertEqual(other_page.status_code, 200)
        self.assertEqual(list(other_page.context["available_batches"]), [])
        self.assertEqual(list(other_page.context["logging_records"]), [])
        operator = self.User.objects.create_user("logging-viewer", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.VIEWER)
        self.client.force_login(operator)
        self.assertEqual(self.client.post("/production/baglog/logging/", {"action": "save_logging"}).status_code, 403)

        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/logging/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual([item.pk for item in page.context["available_batches"]], [batch.pk])
        self.assertContains(page, "Catat Logging")
        self.assertEqual({item["id"] for item in page.context["material_picker_options"]}, {material.pk})
        self.assertContains(page, 'id="logging-batch-modal"', html=False)
        self.assertContains(page, 'data-angka="int"', html=False)
        self.assertContains(page, 'id="logging-batches"', html=False)
        self.assertContains(page, "hasil Mixing", html=False)
        self.assertNotContains(page, "data-validation-failed", html=False)
        self.assertNotContains(page, "data-logging-mixing-cost", html=False)
        self.assertContains(page, "data-logging-machine-cost-per-baglog", html=False)
        self.assertContains(page, "data-logging-machine-cost", html=False)
        self.assertContains(page, "Biaya Overhead Mesin", html=False)
        self.assertContains(page, "Biaya Tenaga Kerja", html=False)
        self.assertContains(page, "Belum diketahui", html=False)
        self.assertContains(page, "Biaya Tahap Sebelumnya", html=False)
        self.assertContains(page, "Ringkasan Biaya Tahap Logging", html=False)
        for heading in ("Tanggal", "Nomor Lot", "Sumber / Proses", "Jumlah Baglog", "Biaya Bahan", "Overhead Mesin", "HPP/baglog"):
            self.assertContains(page, f"<th>{heading}</th>", html=False)
        self.assertContains(page, 'updateLoggingCostPreview();', html=False)
        response = self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "50",
            "material_id_1": str(material.pk), "material_qty_1": "2",
            "machine_ids": [str(press.pk)],
        })
        self.assertRedirects(response, "/production/baglog/logging/")
        record = BaglogLogging.objects.get(tenant=self.tenant)
        self.assertEqual(record.log_number, f"LG-{timezone.localdate():%d%m%y}-01")
        self.assertEqual(record.material_cost, Decimal("4000.0000"))
        self.assertEqual(record.machine_overhead, Decimal("100.0000"))
        self.assertEqual(record.total_cost, Decimal("4100.0000"))
        self.assertEqual(record.cost_per_baglog, Decimal("82.0000"))
        self.assertEqual(BaglogLoggingMaterial.objects.get(logging=record).unit_cost, Decimal("2000"))
        self.assertEqual(MaterialMovement.objects.filter(material=material, kind=MaterialMovement.Kind.CONSUMPTION, note__contains=record.log_number).count(), 1)
        self.assertEqual(list(MixingBatch.objects.filter(tenant=self.tenant).exclude(logging_record__isnull=False)), [])
        history = self.client.get("/production/baglog/logging/")
        self.assertContains(history, record.log_number)
        self.assertContains(history, batch.batch_number)
        self.assertContains(history, "Rp 4.000")
        self.assertContains(history, "Rp 82")

    def test_logging_auto_baglog_materials_use_configured_factor(self):
        from ..forms.logging import BaglogLoggingForm

        version, _ = self._make_mixing_recipe()
        batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version, estimated_baglog_count=100,
            total_cost=Decimal("1000"),
        )
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        majun = create_material(
            tenant=self.tenant, name="Majun", kind=Material.Kind.RAW, unit=self.unit,
            material_use=use, phases=[phase],
            follows_baglog_count=True, quantity_per_baglog=Decimal("0.005"),
        )
        tali = create_material(
            tenant=self.tenant, name="Tali Pengikat", kind=Material.Kind.RAW, unit=self.unit,
            material_use=use, phases=[phase],
            follows_baglog_count=True, quantity_per_baglog=Decimal("0.25"),
        )
        MaterialBalance.objects.create(
            material=majun, on_hand=Decimal("100"), average_unit_cost=Decimal("100"),
            inventory_value=Decimal("10000"),
        )
        MaterialBalance.objects.create(
            material=tali, on_hand=Decimal("100"), average_unit_cost=Decimal("50"),
            inventory_value=Decimal("5000"),
        )

        submitted = {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "40",
            "material_id_1": str(majun.pk), "material_qty_1": "",
            "material_id_2": str(tali.pk), "material_qty_2": "",
        }
        form = BaglogLoggingForm(submitted, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(
            {material.pk: quantity for material, quantity in form.material_lines},
            {majun.pk: Decimal("0.2000"), tali.pk: Decimal("10.0000")},
        )

        self.client.force_login(self.owner)
        page = self.client.get("/production/baglog/logging/")
        options = {item["id"]: item for item in page.context["material_picker_options"]}
        self.assertTrue(options[majun.pk]["follows_baglog_count"])
        self.assertEqual(options[majun.pk]["quantity_per_baglog"], "0.0050")
        self.assertTrue(options[tali.pk]["follows_baglog_count"])
        self.assertEqual(page.context["auto_baglog_materials"], ["Majun", "Tali Pengikat"])
        self.assertContains(page, "Majun, Tali Pengikat")
        self.assertContains(page, 'data-logging-auto-quantity="loggingQuantityLocked(row)', html=False)

        response = self.client.post("/production/baglog/logging/", {
            **submitted, "material_qty_1": "1", "material_qty_2": "2",
        })
        self.assertRedirects(response, "/production/baglog/logging/")
        record = BaglogLogging.objects.get(tenant=self.tenant)
        lines = {line.material_id: line for line in BaglogLoggingMaterial.objects.filter(logging=record)}
        self.assertEqual(lines[majun.pk].quantity, Decimal("0.2000"))
        self.assertEqual(lines[majun.pk].line_cost, Decimal("20.0000"))
        self.assertEqual(lines[tali.pk].quantity, Decimal("10.0000"))
        self.assertEqual(lines[tali.pk].line_cost, Decimal("500.0000"))
        self.assertEqual(record.material_cost, Decimal("520.0000"))
        self.assertEqual(record.cost_per_baglog, Decimal("13.0000"))
        movements = {
            movement.material_id: movement.quantity_delta
            for movement in MaterialMovement.objects.filter(
                kind=MaterialMovement.Kind.CONSUMPTION, note__contains=record.log_number,
            )
        }
        self.assertEqual(movements, {majun.pk: Decimal("-0.2000"), tali.pk: Decimal("-10.0000")})

    def test_logging_accepts_support_material_assigned_to_logging(self):
        from ..domain.logging_batches import create_baglog_logging

        version, _ = self._make_mixing_recipe()
        batch = MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version, estimated_baglog_count=10,
            total_cost=Decimal("1000"),
        )
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        majun = create_material(
            tenant=self.tenant, name="Majun Pendukung", kind=Material.Kind.SUPPORT,
            unit=self.unit, material_use=use, phases=[phase],
        )
        MaterialBalance.objects.create(
            material=majun, on_hand=Decimal("10"), average_unit_cost=Decimal("100"),
            inventory_value=Decimal("1000"),
        )
        record = create_baglog_logging(
            tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
            mixing_batch_id=batch.pk, baglog_count=10,
            material_lines=[(majun, Decimal("2"))],
        )
        self.assertEqual(record.material_cost, Decimal("200.0000"))
        self.assertEqual(record.cost_per_baglog, Decimal("20.0000"))
        self.assertTrue(MaterialMovement.objects.filter(
            material=majun, kind=MaterialMovement.Kind.CONSUMPTION,
            quantity_delta=Decimal("-2"),
        ).exists())

    def test_logging_rejects_insufficient_stock_without_partial_writes(self):
        version, _ = self._make_mixing_recipe()
        batch = MixingBatch.objects.create(tenant=self.tenant, recipe_version=version, estimated_baglog_count=10, total_cost=Decimal("100"))
        use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        material = create_material(tenant=self.tenant, name="Bahan Logging Kurang", unit=self.unit, material_use=use, phases=[phase])
        MaterialBalance.objects.create(material=material, on_hand=Decimal("1"), average_unit_cost=Decimal("200"), inventory_value=Decimal("200"))
        self.client.force_login(self.owner)
        response = self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "5",
            "material_id_1": str(material.pk), "material_qty_1": "2",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["modal_open"])
        self.assertFalse(BaglogLogging.objects.filter(tenant=self.tenant).exists())
        self.assertFalse(MaterialMovement.objects.filter(material=material, kind=MaterialMovement.Kind.CONSUMPTION).exists())
        self.assertContains(response, "Stok")

    def test_logging_rejects_duplicate_mixing_batch_and_cross_tenant_data(self):
        version, _ = self._make_mixing_recipe()
        batch = MixingBatch.objects.create(tenant=self.tenant, recipe_version=version, estimated_baglog_count=10, total_cost=Decimal("100"))
        logging_use = self.tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        logging_phase = self.tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        local_material = create_material(tenant=self.tenant, name="Bahan Logging", unit=self.unit, material_use=logging_use, phases=[logging_phase])
        MaterialBalance.objects.create(material=local_material, on_hand=Decimal("5"), average_unit_cost=Decimal("200"), inventory_value=Decimal("1000"))
        other_version, _ = self._make_mixing_recipe(tenant=self.other_tenant)
        other_batch = MixingBatch.objects.create(tenant=self.other_tenant, recipe_version=other_version, estimated_baglog_count=10)
        other_unit = self.other_tenant.units.get(code="kg")
        other_use = self.other_tenant.material_uses.get_or_create(code="baglog", defaults={"name": "Baglog"})[0]
        other_phase = self.other_tenant.material_phases.get_or_create(code="logging", defaults={"name": "Logging"})[0]
        other_material = create_material(tenant=self.other_tenant, name="Bahan Rahasia", unit=other_unit, material_use=other_use, phases=[other_phase])
        self.client.force_login(self.owner)

        cross_batch = self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(other_batch.pk), "baglog_count": "5",
            "material_id_1": str(local_material.pk), "material_qty_1": "1",
        })
        self.assertEqual(cross_batch.status_code, 200)
        self.assertFalse(BaglogLogging.objects.filter(tenant=self.tenant).exists())

        invalid_material = self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "5",
            "material_id_1": str(other_material.pk), "material_qty_1": "1",
        })
        self.assertEqual(invalid_material.status_code, 200)
        self.assertFalse(BaglogLogging.objects.filter(tenant=self.tenant).exists())

        self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "5",
            "material_id_1": str(local_material.pk), "material_qty_1": "1",
        })
        self.assertEqual(BaglogLogging.objects.filter(tenant=self.tenant).count(), 1)
        duplicate = self.client.post("/production/baglog/logging/", {
            "action": "save_logging", "process_date": timezone.localdate().isoformat(),
            "mixing_batch_id": str(batch.pk), "baglog_count": "5",
            "material_id_1": str(local_material.pk), "material_qty_1": "1",
        }, follow=True)
        self.assertRedirects(duplicate, "/production/baglog/logging/")
        self.assertEqual(BaglogLogging.objects.filter(tenant=self.tenant).count(), 1)
        self.assertContains(duplicate, "Hasil Mixing ini sudah tercatat sebagai")

        raced_batch = MixingBatch.objects.create(tenant=self.tenant, recipe_version=version, estimated_baglog_count=10)

        def simulate_concurrent_save(**kwargs):
            BaglogLogging.objects.create(
                tenant=self.tenant, mixing_batch=raced_batch, baglog_count=5,
            )
            raise ValueError("Hasil Mixing ini sudah dicatat pada Logging.")

        with patch("tenancy.view_modules.production.logging.create_baglog_logging", side_effect=simulate_concurrent_save):
            raced = self.client.post("/production/baglog/logging/", {
                "action": "save_logging", "process_date": timezone.localdate().isoformat(),
                "mixing_batch_id": str(raced_batch.pk), "baglog_count": "5",
                "material_id_1": str(local_material.pk), "material_qty_1": "1",
            }, follow=True)
        self.assertRedirects(raced, "/production/baglog/logging/")
        self.assertContains(raced, "Hasil Mixing ini sudah tercatat sebagai")
        self.assertEqual(BaglogLogging.objects.filter(tenant=self.tenant).count(), 2)

        integrity_batch = MixingBatch.objects.create(tenant=self.tenant, recipe_version=version, estimated_baglog_count=10)
        from ..domain.logging_batches import create_baglog_logging

        with patch.object(BaglogLogging.objects, "create", side_effect=IntegrityError("unrelated database constraint")):
            with self.assertRaisesMessage(ValueError, "Catatan Logging tidak dapat disimpan karena konflik data"):
                create_baglog_logging(
                    tenant=self.tenant, user=self.owner, process_date=timezone.localdate(),
                    mixing_batch_id=integrity_batch.pk, baglog_count=5,
                    material_lines=[(local_material, Decimal("1"))],
                )
        self.assertFalse(BaglogLogging.objects.filter(mixing_batch=integrity_batch).exists())

    def test_production_action_buttons_require_ready_work(self):
        self.client.force_login(self.owner)

        mixing_page = self.client.get("/production/baglog/mixing/")
        self.assertNotContains(mixing_page, 'data-modal-open="mixing-batch-modal"', html=False)
        self.assertNotContains(mixing_page, 'id="mixing-batch-modal"', html=False)
        self.assertContains(mixing_page, "Pengaturan Resep Mixing")

        logging_page = self.client.get("/production/baglog/logging/")
        self.assertNotContains(logging_page, 'data-modal-open="logging-batch-modal"', html=False)
        self.assertNotContains(logging_page, 'id="logging-batch-modal"', html=False)
        self.assertContains(logging_page, "Belum ada hasil Mixing yang siap dicatat ke Logging.")

    def test_mixing_page_is_nested_under_production_and_tenant_scoped(self):
        version, _ = self._make_mixing_recipe()
        MixingBatch.objects.create(
            tenant=self.tenant, recipe_version=version, estimated_baglog_count=50,
            material_cost=Decimal("12000"), machine_overhead=Decimal("500"),
            total_cost=Decimal("12500"), estimated_cost_per_baglog=Decimal("250"),
        )
        self.client.force_login(self.owner)
        response = self.client.get("/production/baglog/mixing/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Produksi Baglog")
        self.assertContains(response, "Riwayat Mixing")
        self.assertContains(response, "Mixing")
        self.assertEqual(response.context["breadcrumbs"], ["Produksi", "Produksi Baglog", "Mixing"])
        for heading in ("Tanggal", "Nomor Lot", "Sumber / Proses", "Jumlah Baglog", "Biaya Bahan", "Overhead Mesin", "HPP/baglog"):
            self.assertContains(response, heading, html=False)
        self.assertContains(response, "Rp 12.000")
        self.assertContains(response, "Rp 500")
        self.assertContains(response, "Rp 250")
        self.assertNotContains(response, 'data-modal-open="mixing-batch-modal"', html=False)
        self.assertNotContains(response, 'id="mixing-batch-modal"', html=False)
        navigation = response.context["nav_features"]
        baglog_menu = next(item for item in navigation if item["feature"].code == "production-baglog")
        self.assertEqual([child["feature"].code for child in baglog_menu["children"]], ["mixing", "logging", "sterilization", "inoculation"])
        self.client.force_login(self.other_owner)
        self.assertEqual(self.client.get("/production/baglog/mixing/").status_code, 200)
        stranger = self.User.objects.create_user("mixing-stranger", password="SecurePass123!")
        self.client.force_login(stranger)
        self.assertEqual(self.client.get("/production/baglog/mixing/").status_code, 403)

    def test_generic_operational_forms_render_inside_modal(self):
        self.client.force_login(self.owner)
        response = self.client.get("/settings/users/new/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<dialog id="operational-form-modal"', html=False)
        self.assertContains(response, "showModal()", html=False)

    def test_global_modal_uses_one_scroll_area_with_fixed_header_and_footer(self):
        from pathlib import Path

        self.client.force_login(self.owner)
        response = self.client.get("/settings/users/new/")
        self.assertContains(response, 'popover="manual"', html=False)
        self.assertContains(response, 'class="mp-form-dialog"', html=False)
        self.assertContains(response, 'id="operational-form-modal"', html=False)

        base = Path(__file__).resolve().parent.parent
        js = (base / "static/tenancy/app.js").read_text()
        self.assertIn("prepareModalLayout", js)
        self.assertIn("mp-form-dialog__scroll-body", js)
        self.assertIn("mp-form-dialog__header", js)
        self.assertIn("mp-form-dialog__footer", js)
        self.assertIn("hasAttribute('data-validation-conditional')", js)
        self.assertIn("MPToast?.bringToFront()", js)
        self.assertIn("!error.hidden", js)
        self.assertIn("error.textContent.trim()", js)
        self.assertIn("parentFields.length === 1 ? parentFields[0]", js)

        css = (base / "static/tenancy/app.css").read_text()
        # Lebar seragam 900px di desktop; header/footer tetap, hanya isi bergulir.
        self.assertIn("width:min(92vw,900px)", css)
        self.assertIn(".mp-form-dialog[open]{display:flex;flex-direction:column;overflow:hidden}", css)
        self.assertIn(
            ".mp-form-dialog__scroll-body{flex:1 1 auto;min-height:0;overflow-x:hidden;overflow-y:auto",
            css,
        )
        # Toast memakai popover, jadi posisinya harus dipaksa.
        self.assertIn(".mp-toast-host{position:fixed!important", css)
        self.assertIn("z-index:2147483000!important", css)

    def test_generic_form_validation_error_uses_persistent_tooltip_markup(self):
        from django.template.loader import render_to_string
        from django import forms

        class InvalidForm(forms.Form):
            email = forms.EmailField()

        form = InvalidForm(data={"email": "alamat-tidak-valid"})
        self.assertFalse(form.is_valid())
        from django.test import RequestFactory
        request = RequestFactory().get("/settings/users/new/")
        request.user = self.owner
        html = render_to_string("tenancy/form_page.html", {
            "form": form, "page_title": "Form uji", "breadcrumbs": ["Uji"],
            "submit_label": "Simpan",
        }, request=request)
        self.assertIn('class="field-error-tooltip" role="alert"', html)
        self.assertIn('id="operational-form-modal"', html)

    def test_inbound_and_outbound_stock_transaction(self):
        self.client.force_login(self.owner)
        response = self.client.post("/stock/materials/movement/", {
            "material": self.material.id, "kind": MaterialMovement.Kind.PURCHASE,
            "quantity_delta": "3", "unit_cost": "4000", "note": "Pembelian test",
        })
        self.assertEqual(response.status_code, 302)
        self.material.balance.refresh_from_db()
        self.assertEqual(self.material.balance.on_hand, Decimal("8.0000"))
        self.assertEqual(self.material.balance.average_unit_cost, Decimal("3375.00000000"))
        self.assertEqual(self.material.balance.inventory_value, Decimal("27000.00000000"))
