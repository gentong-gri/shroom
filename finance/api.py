"""Kontrak posting dokumen sumber ke buku besar keuangan."""
from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError

from .models import FinanceSetting, JournalEntry
from .services import create_journal, mapping_account


MONEY = Decimal("0.01")


def _money(value):
    return Decimal(value or 0).quantize(MONEY, rounding=ROUND_HALF_UP)


def _is_owner(tenant, user):
    if not user or not user.is_authenticated:
        return False
    from tenancy.models import Membership

    return Membership.objects.filter(
        tenant=tenant, user=user, role=Membership.Role.OWNER, is_active=True,
    ).exists()


def _error_text(error):
    messages = getattr(error, "messages", None)
    return "; ".join(messages) if messages else str(error)


def _ledger_ready(tenant):
    from tenancy.services import feature_enabled

    return (
        feature_enabled(tenant, "finance")
        and FinanceSetting.objects.filter(tenant=tenant).exists()
    )


def post_material_receipt(
    *,
    tenant,
    purchase_id,
    reference,
    date_value,
    total,
    payment_type,
    supplier_id="",
    supplier_name="",
    user=None,
):
    """Catat penerimaan bahan ke persediaan dan kas/utang usaha.

    Mengembalikan ``None`` bila fitur keuangan tidak aktif atau tenant belum
    menyiapkan COA. Jurnal hanya dibuat bila buku besar sudah siap, sehingga
    penerimaan stok tetap berjalan untuk tenant yang belum memakai keuangan.
    """
    if not _ledger_ready(tenant):
        return None

    payment_type = str(payment_type or "")
    credit_key = {
        "cash": "CASH",
        "credit": "AP",
    }.get(payment_type)
    if credit_key is None:
        raise ValueError("Jenis pembayaran pembelian harus tunai atau kredit.")

    amount = _money(total)
    if amount <= 0:
        return None

    try:
        inventory = mapping_account(tenant, "RAW_MATERIAL_INVENTORY", date_value)
        credit_account = mapping_account(tenant, credit_key, date_value)
        status = JournalEntry.Status.POSTED if _is_owner(tenant, user) else JournalEntry.Status.DRAFT
        memo_credit = "Utang usaha" if credit_key == "AP" else "Kas"
        return create_journal(
            tenant=tenant,
            date_value=date_value,
            description=f"Pembelian bahan {reference or '#' + str(purchase_id)}",
            lines=[
                {"account": inventory, "debit": amount, "memo": "Persediaan bahan"},
                {"account": credit_account, "credit": amount, "memo": memo_credit},
            ],
            entry_type=JournalEntry.EntryType.PURCHASE,
            source_module="tenancy",
            source_type="material_purchase",
            source_id=str(purchase_id),
            source_key=f"purchase:{purchase_id}",
            party_type="supplier" if supplier_id else "",
            party_id=str(supplier_id or ""),
            party_name=supplier_name or "",
            user=user,
            status=status,
        )
    except ValidationError as error:
        raise ValueError(f"Jurnal pembelian gagal dibuat: {_error_text(error)}") from error


def post_material_consumption(
    *,
    tenant,
    movement_id,
    date_value,
    total,
    note="",
    user=None,
):
    """Catat pemakaian bahan ke WIP baglog dan kurangi persediaan.

    Nilai berasal dari biaya rata-rata yang sudah dibekukan pada
    ``MaterialMovement.unit_cost``. Bila keuangan belum siap, mutasi stok tetap
    berjalan tanpa jurnal.
    """
    if not _ledger_ready(tenant):
        return None

    amount = _money(total)
    if amount <= 0:
        return None

    try:
        wip = mapping_account(tenant, "WIP_BAGLOG", date_value)
        inventory = mapping_account(tenant, "RAW_MATERIAL_INVENTORY", date_value)
        status = JournalEntry.Status.POSTED if _is_owner(tenant, user) else JournalEntry.Status.DRAFT
        description = note or f"Pemakaian bahan #{movement_id}"
        return create_journal(
            tenant=tenant,
            date_value=date_value,
            description=description,
            lines=[
                {"account": wip, "debit": amount, "memo": "WIP baglog"},
                {"account": inventory, "credit": amount, "memo": "Persediaan bahan"},
            ],
            entry_type=JournalEntry.EntryType.MATERIAL_USAGE,
            source_module="tenancy",
            source_type="material_consumption",
            source_id=str(movement_id),
            source_key=f"material_usage:{movement_id}",
            user=user,
            status=status,
        )
    except ValidationError as error:
        raise ValueError(f"Jurnal pemakaian bahan gagal dibuat: {_error_text(error)}") from error
