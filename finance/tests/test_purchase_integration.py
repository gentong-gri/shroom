from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from finance.api import post_material_receipt
from finance.models import Account, FinanceSetting, JournalEntry
from finance.services import close_period, get_open_period, initialize_tenant, post_journal
from tenancy.domain.purchases import create_purchase_draft, receive_purchase
from tenancy.models import (
    Customer, Material, MaterialBalance, MaterialMovement, Membership, Plan,
    Subscription, Tenant, TenantCustomer, UnitOfMeasure,
)
from tenancy.services import feature_enabled


class PurchaseFinanceIntegrationTests(TestCase):
    def setUp(self):
        call_command("seed_catalog", verbosity=0)
        user_model = get_user_model()
        self.owner = user_model.objects.create_user("purchase-finance-owner", password="SecurePass123!")
        self.admin = user_model.objects.create_user("purchase-finance-admin", password="SecurePass123!")
        self.tenant = Tenant.objects.create(
            name="Kebun Pembelian", slug="kebun-pembelian", status=Tenant.Status.ACTIVE,
        )
        Membership.objects.create(user=self.owner, tenant=self.tenant, role=Membership.Role.OWNER)
        Membership.objects.create(user=self.admin, tenant=self.tenant, role=Membership.Role.ADMIN)
        Subscription.objects.create(
            tenant=self.tenant, plan=Plan.objects.get(code=Plan.Code.BASIC),
            status=Subscription.Status.ACTIVE,
        )
        self.today = timezone.localdate()
        initialize_tenant(self.tenant, user=self.owner, year=self.today.year)
        self.unit = UnitOfMeasure.objects.create(tenant=self.tenant, code="kg", name="Kilogram")
        self.material = Material.objects.create(tenant=self.tenant, name="Dedak", unit=self.unit)
        MaterialBalance.objects.create(material=self.material)
        self.supplier = TenantCustomer.objects.create(
            tenant=self.tenant,
            customer=Customer.objects.create(name="Pemasok Dedak"),
            is_supplier=True,
        )

    def _draft(self, *, payment_type="cash", supplier=None, extra_cost="0", quantity="10", unit_cost="1000"):
        return create_purchase_draft(
            tenant=self.tenant,
            user=self.owner,
            purchase_date=self.today,
            supplier=supplier,
            payment_type=payment_type,
            extra_cost=Decimal(extra_cost),
            note="",
            line_data=[{
                "material": self.material,
                "quantity": Decimal(quantity),
                "unit_cost": Decimal(unit_cost),
            }],
        )

    def _journal(self, purchase):
        return JournalEntry.objects.get(
            tenant=self.tenant, source_key=f"purchase:{purchase.pk}",
        )

    def test_cash_purchase_posts_inventory_and_cash_for_owner(self):
        purchase = self._draft(payment_type="cash")
        receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.owner)

        entry = self._journal(purchase)
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        self.assertEqual(entry.entry_type, JournalEntry.EntryType.PURCHASE)
        self.assertEqual(entry.date, self.today)
        self.assertEqual(entry.source_type, "material_purchase")
        self.assertEqual(entry.source_id, str(purchase.pk))
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1300"].debit, Decimal("10000.00"))
        self.assertEqual(lines["1100"].credit, Decimal("10000.00"))
        self.assertEqual(entry.lines.count(), 2)
        self.material.balance.refresh_from_db()
        self.assertEqual(self.material.balance.inventory_value, Decimal("10000.00000000"))

    def test_credit_purchase_posts_inventory_and_payable_with_supplier_party(self):
        purchase = self._draft(
            payment_type="credit", supplier=self.supplier, extra_cost="300",
        )
        receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.owner)

        entry = self._journal(purchase)
        lines = {line.account.code: line for line in entry.lines.select_related("account")}
        self.assertEqual(lines["1300"].debit, Decimal("10300.00"))
        self.assertEqual(lines["2100"].credit, Decimal("10300.00"))
        self.assertEqual(entry.party_type, "supplier")
        self.assertEqual(entry.party_id, str(self.supplier.customer_id))
        self.assertEqual(entry.party_name, "Pemasok Dedak")

    def test_admin_receipt_creates_draft_until_owner_posts(self):
        purchase = self._draft(payment_type="cash")
        receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.admin)

        entry = self._journal(purchase)
        self.assertEqual(entry.status, JournalEntry.Status.DRAFT)
        self.assertIsNone(entry.posted_by_id)
        post_journal(entry, user=self.owner)
        entry.refresh_from_db()
        self.assertEqual(entry.status, JournalEntry.Status.POSTED)
        self.assertEqual(entry.posted_by, self.owner)

    def test_receipt_without_finance_setup_keeps_stock_flow_working(self):
        other_tenant = Tenant.objects.create(
            name="Kebun Tanpa Keuangan", slug="kebun-tanpa-keuangan", status=Tenant.Status.ACTIVE,
        )
        Membership.objects.create(user=self.owner, tenant=other_tenant, role=Membership.Role.OWNER)
        Subscription.objects.create(
            tenant=other_tenant, plan=Plan.objects.get(code=Plan.Code.BASIC),
            status=Subscription.Status.ACTIVE,
        )
        unit = UnitOfMeasure.objects.create(tenant=other_tenant, code="kg", name="Kilogram")
        material = Material.objects.create(tenant=other_tenant, name="Dedak lain", unit=unit)
        MaterialBalance.objects.create(material=material)
        purchase = create_purchase_draft(
            tenant=other_tenant, user=self.owner, purchase_date=self.today,
            supplier=None, payment_type="cash", extra_cost=Decimal("0"), note="",
            line_data=[{"material": material, "quantity": Decimal("2"), "unit_cost": Decimal("500")}],
        )

        self.assertFalse(FinanceSetting.objects.filter(tenant=other_tenant).exists())
        self.assertTrue(feature_enabled(other_tenant, "finance"))
        receive_purchase(tenant=other_tenant, purchase_id=purchase.pk, user=self.owner)

        material.balance.refresh_from_db()
        self.assertEqual(material.balance.on_hand, Decimal("2"))
        self.assertFalse(JournalEntry.objects.filter(tenant=other_tenant).exists())

    def test_closed_period_rolls_back_receipt_and_stock(self):
        purchase = self._draft(payment_type="cash")
        period = get_open_period(self.tenant, self.today)
        close_period(period, user=self.owner)

        with self.assertRaisesMessage(ValueError, "Jurnal pembelian gagal dibuat"):
            receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.owner)

        purchase.refresh_from_db()
        self.assertEqual(purchase.status, "draft")
        self.material.balance.refresh_from_db()
        self.assertEqual(self.material.balance.on_hand, Decimal("0"))
        self.assertFalse(MaterialMovement.objects.filter(purchase_line__purchase=purchase).exists())
        self.assertFalse(JournalEntry.objects.filter(tenant=self.tenant).exists())

    def test_posting_same_receipt_twice_reuses_journal(self):
        purchase = self._draft(payment_type="cash")
        receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.owner)
        entry = self._journal(purchase)

        purchase.refresh_from_db()
        again = post_material_receipt(
            tenant=self.tenant, purchase_id=purchase.pk, reference=purchase.reference,
            date_value=purchase.received_date, total=Decimal("10000"),
            payment_type="cash", user=self.owner,
        )

        self.assertEqual(again.pk, entry.pk)
        self.assertEqual(JournalEntry.objects.filter(tenant=self.tenant, source_key=f"purchase:{purchase.pk}").count(), 1)

    def test_purchase_form_requires_explicit_payment_type(self):
        self.client.force_login(self.owner)
        page = self.client.get("/stock/materials/purchases/")
        self.assertContains(page, "Tunai")
        self.assertContains(page, "Kredit")

        response = self.client.post("/stock/materials/purchases/new/", {
            "purchase_date": self.today.isoformat(), "extra_cost": "0",
            "lines-0-material": str(self.material.pk),
            "lines-0-quantity": "1", "lines-0-unit_cost": "1000",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pilih tunai atau kredit")
        self.assertEqual(self.tenant.material_purchases.count(), 0)

    def test_purchase_service_rejects_unknown_payment_type(self):
        with self.assertRaisesMessage(ValueError, "tunai atau kredit"):
            self._draft(payment_type="bank")

    def test_cash_purchase_reduces_mapped_cash_account_only_after_posting(self):
        cash = Account.objects.get(tenant=self.tenant, code="1100")
        purchase = self._draft(payment_type="cash")
        receive_purchase(tenant=self.tenant, purchase_id=purchase.pk, user=self.owner)
        entry = self._journal(purchase)
        line = entry.lines.get(account=cash)
        self.assertEqual(line.credit, Decimal("10000.00"))
        self.assertEqual(line.debit, Decimal("0.00"))
