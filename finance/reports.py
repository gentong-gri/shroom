from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .models import Account, JournalEntry, JournalLine


REPORTED_JOURNAL_STATUSES = (JournalEntry.Status.POSTED, JournalEntry.Status.REVERSED)


@dataclass(frozen=True)
class BalanceRow:
    account: Account
    opening: Decimal
    debit: Decimal
    credit: Decimal
    closing: Decimal

    @property
    def debit_balance(self):
        return self.closing if self.closing > 0 else Decimal("0")

    @property
    def credit_balance(self):
        return -self.closing if self.closing < 0 else Decimal("0")


def _movements(tenant, *, end_date, start_date=None):
    queryset = JournalLine.objects.filter(
        entry__tenant=tenant,
        entry__status__in=REPORTED_JOURNAL_STATUSES,
        entry__date__lte=end_date,
    ).select_related("account", "entry")
    totals = {}
    for line in queryset:
        item = totals.setdefault(line.account_id, {"opening": Decimal("0"), "debit": Decimal("0"), "credit": Decimal("0")})
        is_period = start_date is None or line.entry.date >= start_date
        if is_period:
            item["debit"] += line.debit
            item["credit"] += line.credit
        else:
            item["opening"] += line.debit - line.credit
    return totals


def account_balances(tenant, start_date, end_date):
    """Saldo per akun dengan saldo awal sebelum start_date dan mutasi periode."""
    totals = _movements(tenant, end_date=end_date, start_date=start_date)
    rows = []
    for account in Account.objects.filter(tenant=tenant).order_by("code"):
        item = totals.get(account.pk, {})
        opening = item.get("opening", Decimal("0"))
        debit = item.get("debit", Decimal("0"))
        credit = item.get("credit", Decimal("0"))
        rows.append(BalanceRow(
            account=account,
            opening=opening,
            debit=debit,
            credit=credit,
            closing=opening + debit - credit,
        ))
    return rows


def ledger(tenant, account, start_date, end_date):
    """Buku besar satu akun; saldo berjalan memakai saldo debit positif."""
    opening = sum(
        (line.debit - line.credit for line in JournalLine.objects.filter(
            entry__tenant=tenant,
            entry__status__in=REPORTED_JOURNAL_STATUSES,
            account=account,
            entry__date__lt=start_date,
        )),
        Decimal("0"),
    )
    lines = JournalLine.objects.filter(
        entry__tenant=tenant,
        entry__status__in=REPORTED_JOURNAL_STATUSES,
        account=account,
        entry__date__gte=start_date,
        entry__date__lte=end_date,
    ).select_related("entry").order_by("entry__date", "entry__number", "pk")
    rows = []
    running = opening
    for line in lines:
        running += line.debit - line.credit
        rows.append({"line": line, "balance": running})
    return {"account": account, "opening": opening, "rows": rows, "closing": running}


def trial_balance(tenant, as_of):
    rows = [row for row in account_balances(tenant, None, as_of) if row.account.is_postable and row.closing != 0]
    total_debit = sum((row.debit_balance for row in rows), Decimal("0"))
    total_credit = sum((row.credit_balance for row in rows), Decimal("0"))
    return {
        "as_of": as_of,
        "rows": rows,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "is_balanced": total_debit == total_credit,
    }


def income_statement(tenant, start_date, end_date):
    rows = account_balances(tenant, start_date, end_date)
    groups = []
    totals = {"revenue": Decimal("0"), "cogs": Decimal("0"), "expense": Decimal("0")}
    group_order = [
        Account.ReportGroup.REVENUE,
        Account.ReportGroup.OTHER_INCOME,
        Account.ReportGroup.COGS,
        Account.ReportGroup.OPERATING_EXPENSE,
        Account.ReportGroup.OTHER_EXPENSE,
    ]
    for group in group_order:
        group_rows = []
        for row in rows:
            if row.account.report_group != group or not row.account.is_postable:
                continue
            if row.account.account_type == Account.Type.REVENUE:
                amount = row.credit - row.debit
            elif row.account.account_type in {Account.Type.COGS, Account.Type.EXPENSE}:
                amount = row.debit - row.credit
            else:
                continue
            if amount == 0:
                continue
            group_rows.append({"account": row.account, "amount": amount})
            totals[row.account.account_type] += amount
        if group_rows:
            groups.append({"group": group, "label": Account.ReportGroup(group).label, "rows": group_rows, "total": sum((r["amount"] for r in group_rows), Decimal("0"))})
    gross_profit = totals["revenue"] - totals["cogs"]
    net_profit = gross_profit - totals["expense"]
    return {
        "start_date": start_date,
        "end_date": end_date,
        "groups": groups,
        "revenue_total": totals["revenue"],
        "cogs_total": totals["cogs"],
        "expense_total": totals["expense"],
        "gross_profit": gross_profit,
        "net_profit": net_profit,
    }


def balance_sheet(tenant, as_of):
    rows = [row for row in account_balances(tenant, None, as_of) if row.account.is_postable]
    sections = {"asset": [], "liability": [], "equity": []}
    for row in rows:
        if row.account.account_type == Account.Type.ASSET:
            amount = row.closing
            section = "asset"
        elif row.account.account_type == Account.Type.LIABILITY:
            amount = -row.closing
            section = "liability"
        elif row.account.account_type == Account.Type.EQUITY:
            amount = -row.closing
            section = "equity"
        else:
            continue
        if amount == 0:
            continue
        sections[section].append({"account": row.account, "amount": amount})
    profit_result = income_statement(tenant, date(as_of.year, 1, 1), as_of)
    current_profit = profit_result["net_profit"]
    total_assets = sum((row["amount"] for row in sections["asset"]), Decimal("0"))
    total_liabilities = sum((row["amount"] for row in sections["liability"]), Decimal("0"))
    total_equity = sum((row["amount"] for row in sections["equity"]), Decimal("0"))
    equity_with_profit = total_equity + current_profit
    return {
        "as_of": as_of,
        "assets": sections["asset"],
        "liabilities": sections["liability"],
        "equity": sections["equity"],
        "current_profit": current_profit,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": equity_with_profit,
        "total_liabilities_equity": total_liabilities + equity_with_profit,
        "is_balanced": total_assets == total_liabilities + equity_with_profit,
    }

