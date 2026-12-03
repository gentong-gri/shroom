"""Integrasi saldo awal bahan dan perolehan mesin ke jurnal keuangan."""
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from finance.models import JournalEntry
from finance.services import close_period, get_open_period, initialize_tenant
from tenancy.domain.material_import import confirm_import, preview_workbook, sign_preview
from tenancy.domain.material_stock import post_material_movement
from tenancy.models import (
    Material, MaterialBalance, MaterialMovement, Membership, MaterialPhase, MaterialUse,
    ProductionMachine, Tenant, UnitOfMeasure,
)

from tenancy.tests.base import _TenantApplicationTestCase
from tenancy.tests.base import *  # noqa: F401,F403


class MaterialAndMachineJournalTests(_TenantApplicationTestCase):
    def setUp(self):
        super().setUp()
        self.today = timezone.localdate()
        initialize_tenant(self.tenant, user=self.owner, year=self.today.year)

    def _new_material(self):
        material = Material.objects.create(tenant=self.tenant, name="Dedak awal", unit=self.unit)
        MaterialBalance.objects.create(material=material)
        return material

    def _material_journal(self, movement):
        return JournalEntry.objects.get(
            tenant=self.tenant, source_key=f"material_opening:{movement.pk}",
        )

    def _machine_form_data(self, **overrides):
        data = {
            "action": "save_machine",
            "name": "Mixer Jurnal",
            "category": ProductionMachine.Category.MIXER,
            "energy_type": "electricity",
            "motor_power_hp": "1",
            "throughput_baglogs_per_hour": "500",
            "rate_per_unit": "1.500",
            "effective_from": self.today.isoformat(),
            "acquisition_date": self.today.isoformat(),
            "payment_type": ProductionMachine.PaymentType.CASH,
            "acquisition_cost": "12.000.000",
            "useful_life_years": "8",
            "residual_value": "1.000.000",
        }
        data.update(overrides)
        return data

    def test_manual_material_opening_posts_inventory_and_opening_equity(self):
        material = self._new_material()
        movement = post_material_movement(
            tenant=self.tenant, material_id=material.pk,
            kind=MaterialMovement.Kind.OPENING, quantity=Decimal("10"),
            unit_cost=Decimal("2500"), note="Saldo awal saat material ditambahkan",
            user=self.owner,
        )

        entry = self._material_journal(movement)
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        self.assertEqual(entry.entry_type, JournalEntry.EntryType.OPENING)
        self.assertEqual(entry.source_type, "material_opening")
        self.assertEqual(entry.date, self.today)
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1300"].debit, Decimal("25000.00"))
        self.assertEqual(lines["3290"].credit, Decimal("25000.00"))
        self.assertEqual(entry.lines.count(), 2)

    def test_manual_material_create_view_posts_opening_journal(self):
        self.client.force_login(self.owner)
        response = self.client.post("/stock/materials/new/", {
            "name": "Dedak form",
            "kind": Material.Kind.RAW,
            "unit": self.unit.pk,
            "material_use": "",
            "opening_stock": "4",
            "minimum_stock": "1",
            "unit_price": "2.500",
        })

        self.assertEqual(response.status_code, 302)
        material = Material.objects.get(tenant=self.tenant, name="Dedak form")
        movement = MaterialMovement.objects.get(material=material)
        entry = self._material_journal(movement)
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1300"].debit, Decimal("10000.00"))
        self.assertEqual(lines["3290"].credit, Decimal("10000.00"))

    def test_excel_material_import_posts_opening_journal(self):
        for code, name in MaterialUse.Kind.choices:
            MaterialUse.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        for code, name in MaterialPhase.Code.choices:
            MaterialPhase.objects.get_or_create(tenant=self.tenant, code=code, defaults={"name": name})
        content = self._material_excel([["Dedak impor", "Bahan baku", "kg", 1, 2500, 10, "", ""]])
        rows = preview_workbook(SimpleUploadedFile("materials.xlsx", content), self.tenant)
        self.assertEqual(rows[0]["errors"], [])

        imported = confirm_import(sign_preview(rows, self.tenant), self.tenant, self.owner)

        material = imported[0]
        movement = MaterialMovement.objects.get(material=material)
        entry = self._material_journal(movement)
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        self.assertEqual(entry.description.startswith("Saldo awal bahan Dedak impor"), True)
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1300"].debit, Decimal("25000.00"))
        self.assertEqual(lines["3290"].credit, Decimal("25000.00"))

    def test_admin_material_opening_journal_waits_for_owner(self):
        admin = self.User.objects.create_user("material-admin", password="SecurePass123!")
        Membership.objects.create(user=admin, tenant=self.tenant, role=Membership.Role.ADMIN)
        material = self._new_material()
        movement = post_material_movement(
            tenant=self.tenant, material_id=material.pk,
            kind=MaterialMovement.Kind.OPENING, quantity=Decimal("2"),
            unit_cost=Decimal("3000"), note="Saldo awal oleh admin", user=admin,
        )

        entry = self._material_journal(movement)
        self.assertEqual(entry.status, JournalEntry.Status.DRAFT)
        self.assertIsNone(entry.posted_by_id)

    def test_machine_acquisition_posts_fixed_asset_and_cash(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", self._machine_form_data())

        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Mixer Jurnal")
        entry = JournalEntry.objects.get(
            tenant=self.tenant, source_key=f"machine_acquisition:{machine.pk}",
        )
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        self.assertEqual(entry.entry_type, JournalEntry.EntryType.PURCHASE)
        self.assertEqual(entry.source_type, "production_machine")
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1500"].debit, Decimal("12000000.00"))
        self.assertEqual(lines["1100"].credit, Decimal("12000000.00"))

    def test_credit_machine_acquisition_posts_ap(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", self._machine_form_data(
            name="Mixer Kredit", payment_type=ProductionMachine.PaymentType.CREDIT,
        ))

        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Mixer Kredit")
        entry = JournalEntry.objects.get(
            tenant=self.tenant, source_key=f"machine_acquisition:{machine.pk}",
        )
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1500"].debit, Decimal("12000000.00"))
        self.assertEqual(lines["2100"].credit, Decimal("12000000.00"))

    def test_machine_acquisition_rolls_back_when_period_is_closed(self):
        close_period(get_open_period(self.tenant, self.today), user=self.owner)
        self.client.force_login(self.owner)

        response = self.client.post("/settings/machines/", self._machine_form_data(name="Mixer Tutup"))

        self.assertEqual(response.status_code, 200)
        self.assertFalse(ProductionMachine.objects.filter(tenant=self.tenant, name="Mixer Tutup").exists())
        self.assertFalse(JournalEntry.objects.filter(
            tenant=self.tenant, source_type="production_machine",
        ).exists())
        self.assertContains(response, "Jurnal perolehan mesin gagal dibuat")

    def test_material_and_machine_without_finance_setup_skip_journal(self):
        tenant = Tenant.objects.create(name="Kebun Tanpa Jurnal", slug="kebun-tanpa-jurnal", status=Tenant.Status.ACTIVE)
        Membership.objects.create(user=self.owner, tenant=tenant, role=Membership.Role.OWNER)
        unit = UnitOfMeasure.objects.create(tenant=tenant, code="kg", name="Kilogram")
        material = Material.objects.create(tenant=tenant, name="Dedak tanpa jurnal", unit=unit)
        MaterialBalance.objects.create(material=material)

        post_material_movement(
            tenant=tenant, material_id=material.pk,
            kind=MaterialMovement.Kind.OPENING, quantity=Decimal("5"),
            unit_cost=Decimal("1000"), note="Saldo awal", user=self.owner,
        )

        self.assertFalse(JournalEntry.objects.filter(tenant=tenant).exists())


class MaterialOpeningEdgeTests(_TenantApplicationTestCase):
    def test_zero_value_opening_does_not_create_journal(self):
        from finance.services import initialize_tenant

        initialize_tenant(self.tenant, user=self.owner, year=timezone.localdate().year)
        material = Material.objects.create(tenant=self.tenant, name="Bahan gratis", unit=self.unit)
        MaterialBalance.objects.create(material=material)
        movement = post_material_movement(
            tenant=self.tenant, material_id=material.pk,
            kind=MaterialMovement.Kind.OPENING, quantity=Decimal("1"),
            unit_cost=Decimal("0"), user=self.owner,
        )

        self.assertFalse(JournalEntry.objects.filter(
            tenant=self.tenant, source_key=f"material_opening:{movement.pk}",
        ).exists())
