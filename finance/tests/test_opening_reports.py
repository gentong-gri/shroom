from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from finance.models import Account, JournalEntry, OpeningBalanceBatch
from finance.reports import balance_sheet, income_statement, ledger, trial_balance
from finance.services import (
    approve_opening_batch,
    create_journal,
    create_opening_batch,
    lock_opening_batch,
    post_journal,
    post_opening_batch,
    reverse_journal,
)
from finance.tests.test_foundation import FinanceFoundationTestCase


class OpeningBalanceTests(FinanceFoundationTestCase):
    def _batch(self, *, lines=None, cutover_date=date(2026, 1, 31), user=None):
        return create_opening_batch(
            self.tenant,
            cutover_date=cutover_date,
            lines=lines or [
                {"account": self.cash, "debit": Decimal("1000"), "memo": "Kas awal", "support_reference": "BA-01"},
                {"account": self.equity, "credit": Decimal("1000"), "memo": "Modal awal", "support_reference": "BA-01"},
            ],
            user=user or self.owner,
            notes="Cutover awal",
        )

    def test_opening_batch_flows_from_draft_to_locked(self):
        batch = self._batch()
        self.assertEqual(batch.status, OpeningBalanceBatch.Status.DRAFT)
        self.assertEqual(batch.total_debit, Decimal("1000.00"))
        self.assertEqual(batch.total_credit, Decimal("1000.00"))
        approve_opening_batch(batch, user=self.owner)
        batch.refresh_from_db()
        self.assertEqual(batch.status, OpeningBalanceBatch.Status.APPROVED)
        self.assertEqual(batch.approved_by, self.owner)
        post_opening_batch(batch, user=self.owner)
        batch.refresh_from_db()
        self.assertEqual(batch.status, OpeningBalanceBatch.Status.LOCKED)
        self.assertIsNotNone(batch.journal)
        self.assertEqual(batch.journal.entry_type, JournalEntry.EntryType.OPENING)
        self.assertEqual(batch.journal.source_key, f"opening:{batch.pk}")
        self.assertEqual(batch.journal.status, JournalEntry.Status.POSTED)
        self.assertIsNotNone(batch.locked_at)
        lock_opening_batch(batch, user=self.owner)
        batch.refresh_from_db()
        self.assertEqual(batch.status, OpeningBalanceBatch.Status.LOCKED)
        self.assertIsNotNone(batch.locked_at)

    def test_opening_batch_cannot_post_without_approval(self):
        batch = self._batch()
        with self.assertRaises(ValidationError):
            post_opening_batch(batch, user=self.owner)

    def test_opening_batch_cannot_lock_before_post(self):
        batch = self._batch()
        approve_opening_batch(batch, user=self.owner)
        with self.assertRaises(ValidationError):
            lock_opening_batch(batch, user=self.owner)

    def test_opening_batch_rejects_profit_loss_account(self):
        with self.assertRaises(ValidationError):
            self._batch(lines=[
                {"account": self.revenue, "debit": Decimal("1000"), "support_reference": "BA-02"},
                {"account": self.equity, "credit": Decimal("1000"), "support_reference": "BA-02"},
            ])

    def test_opening_batch_requires_support_reference(self):
        with self.assertRaises(ValidationError):
            self._batch(lines=[
                {"account": self.cash, "debit": Decimal("1000")},
                {"account": self.equity, "credit": Decimal("1000")},
            ])

    def test_opening_batch_rejects_unbalanced_and_non_month_end(self):
        with self.assertRaises(ValidationError):
            self._batch(lines=[
                {"account": self.cash, "debit": Decimal("1000"), "support_reference": "BA-03"},
                {"account": self.equity, "credit": Decimal("900"), "support_reference": "BA-03"},
            ])
        with self.assertRaises(ValidationError):
            self._batch(cutover_date=date(2026, 1, 30))

    def test_operational_journal_is_blocked_until_opening_is_locked(self):
        self._batch()
        with self.assertRaises(ValidationError):
            self._journal()
        batch = OpeningBalanceBatch.objects.get(tenant=self.tenant)
        approve_opening_batch(batch, user=self.owner)
        post_opening_batch(batch, user=self.owner)
        entry = self._journal()
        self.assertEqual(entry.status, JournalEntry.Status.DRAFT)

    def test_opening_journal_cannot_be_reversed(self):
        batch = self._batch()
        approve_opening_batch(batch, user=self.owner)
        post_opening_batch(batch, user=self.owner)
        batch.refresh_from_db()
        with self.assertRaises(ValidationError):
            reverse_journal(batch.journal, user=self.owner, reason="Koreksi")

    def test_operational_draft_cannot_be_posted_before_opening_is_locked(self):
        entry = self._journal()
        self._batch()
        with self.assertRaises(ValidationError):
            post_journal(entry, user=self.owner)
        entry.refresh_from_db()
        self.assertEqual(entry.status, JournalEntry.Status.DRAFT)

    def test_only_one_opening_batch_per_tenant(self):
        self._batch()
        with self.assertRaises(ValidationError):
            self._batch()

    def test_only_owner_can_prepare_or_approve_opening(self):
        with self.assertRaises(PermissionError):
            self._batch(user=self.admin)
        batch = self._batch()
        with self.assertRaises(PermissionError):
            approve_opening_batch(batch, user=self.admin)


class ReportTests(FinanceFoundationTestCase):
    def setUp(self):
        super().setUp()
        self.ar = Account.objects.get(tenant=self.tenant, code="1200")
        self.inventory = Account.objects.get(tenant=self.tenant, code="1320")
        self.cogs = Account.objects.get(tenant=self.tenant, code="5100")
        self.rent = Account.objects.get(tenant=self.tenant, code="6100")
        create_journal(
            tenant=self.tenant,
            date_value=date(2026, 1, 1),
            description="Modal awal",
            lines=[
                {"account": self.cash, "debit": Decimal("1000")},
                {"account": self.equity, "credit": Decimal("1000")},
            ],
            user=self.owner,
            status=JournalEntry.Status.POSTED,
        )
        create_journal(
            tenant=self.tenant,
            date_value=date(2026, 1, 15),
            description="Penjualan baglog",
            lines=[
                {"account": self.ar, "debit": Decimal("500")},
                {"account": self.revenue, "credit": Decimal("500")},
                {"account": self.cogs, "debit": Decimal("200")},
                {"account": self.inventory, "credit": Decimal("200")},
            ],
            user=self.owner,
            status=JournalEntry.Status.POSTED,
        )
        create_journal(
            tenant=self.tenant,
            date_value=date(2026, 1, 20),
            description="Sewa bulanan",
            lines=[
                {"account": self.rent, "debit": Decimal("100")},
                {"account": self.cash, "credit": Decimal("100")},
            ],
            user=self.owner,
            status=JournalEntry.Status.POSTED,
        )

    def test_trial_balance_is_balanced(self):
        result = trial_balance(self.tenant, date(2026, 1, 31))
        self.assertTrue(result["is_balanced"])
        self.assertEqual(result["total_debit"], Decimal("1700.00"))
        self.assertEqual(result["total_credit"], Decimal("1700.00"))
        cash = next(row for row in result["rows"] if row.account == self.cash)
        self.assertEqual(cash.closing, Decimal("900.00"))

    def test_ledger_has_opening_and_running_balance(self):
        january = ledger(self.tenant, self.cash, date(2026, 1, 1), date(2026, 1, 31))
        self.assertEqual(january["opening"], Decimal("0"))
        self.assertEqual(january["closing"], Decimal("900.00"))
        self.assertEqual(len(january["rows"]), 2)
        february = ledger(self.tenant, self.cash, date(2026, 2, 1), date(2026, 2, 28))
        self.assertEqual(february["opening"], Decimal("900.00"))
        self.assertEqual(february["closing"], Decimal("900.00"))
        self.assertEqual(february["rows"], [])

    def test_income_statement_matches_manual_calculation(self):
        result = income_statement(self.tenant, date(2026, 1, 1), date(2026, 1, 31))
        self.assertEqual(result["revenue_total"], Decimal("500.00"))
        self.assertEqual(result["cogs_total"], Decimal("200.00"))
        self.assertEqual(result["expense_total"], Decimal("100.00"))
        self.assertEqual(result["gross_profit"], Decimal("300.00"))
        self.assertEqual(result["net_profit"], Decimal("200.00"))

    def test_balance_sheet_balances_with_current_profit(self):
        result = balance_sheet(self.tenant, date(2026, 1, 31))
        self.assertTrue(result["is_balanced"])
        self.assertEqual(result["total_assets"], Decimal("1200.00"))
        self.assertEqual(result["total_liabilities"], Decimal("0"))
        self.assertEqual(result["total_equity"], Decimal("1200.00"))
        self.assertEqual(result["current_profit"], Decimal("200.00"))

    def test_draft_journal_is_excluded_from_reports(self):
        create_journal(
            tenant=self.tenant,
            date_value=date(2026, 1, 25),
            description="Draft tidak boleh masuk laporan",
            lines=[
                {"account": self.cash, "debit": Decimal("9999")},
                {"account": self.equity, "credit": Decimal("9999")},
            ],
            user=self.owner,
        )
        self.assertEqual(trial_balance(self.tenant, date(2026, 1, 31))["total_debit"], Decimal("1700.00"))

    def test_reversal_nets_out_but_keeps_original_history(self):
        entry = create_journal(
            tenant=self.tenant,
            date_value=date(2026, 1, 25),
            description="Setoran yang dibatalkan",
            lines=[
                {"account": self.cash, "debit": Decimal("300")},
                {"account": self.equity, "credit": Decimal("300")},
            ],
            user=self.owner,
            status=JournalEntry.Status.POSTED,
        )
        reverse_journal(entry, user=self.owner, reason="Salah input", date_value=date(2026, 1, 26))
        self.assertEqual(trial_balance(self.tenant, date(2026, 1, 25))["total_debit"], Decimal("2000.00"))
        self.assertEqual(trial_balance(self.tenant, date(2026, 1, 31))["total_debit"], Decimal("1700.00"))

    def test_reports_are_isolated_per_tenant(self):
        from finance.services import initialize_tenant
        initialize_tenant(self.other_tenant, user=self.other_owner, year=2026)
        other_cash = Account.objects.get(tenant=self.other_tenant, code="1100")
        other_equity = Account.objects.get(tenant=self.other_tenant, code="3100")
        create_journal(
            tenant=self.other_tenant,
            date_value=date(2026, 1, 10),
            description="Milik tenant lain",
            lines=[
                {"account": other_cash, "debit": Decimal("777")},
                {"account": other_equity, "credit": Decimal("777")},
            ],
            user=self.other_owner,
            status=JournalEntry.Status.POSTED,
        )
        result = trial_balance(self.tenant, date(2026, 1, 31))
        self.assertEqual(result["total_debit"], Decimal("1700.00"))

