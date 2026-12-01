"""Layanan input overhead produksi bulanan."""

from decimal import Decimal

from django.db import transaction

from ..models import ProductionOverheadItem, ProductionOverheadPeriod

ZERO = Decimal("0")


def overhead_items(tenant, month_start):
    """Ambil item overhead satu tenant dan satu bulan."""
    return ProductionOverheadItem.objects.filter(
        tenant=tenant, period__period=month_start,
    ).select_related("period", "created_by")


def overhead_summary(tenant, month_start):
    """Ringkas total overhead draft/final untuk kartu metrik."""
    items = list(overhead_items(tenant, month_start))
    total = sum((item.amount for item in items), ZERO)
    labor_items = (
        item.amount for item in items
        if item.category == ProductionOverheadItem.Category.LABOR
    )
    labor_total = sum(labor_items, ZERO)
    period = ProductionOverheadPeriod.objects.filter(
        tenant=tenant, period=month_start,
    ).first()
    return {
        "total": total,
        "count": len(items),
        "labor_total": labor_total,
        "period": period,
        "status": period.get_status_display() if period else "Belum ada data",
    }


def save_overhead_item(*, tenant, user, month_start, category, description, amount, item=None):
    """Simpan item draft; periode dibuat otomatis dan item final ditolak."""
    month_start = month_start.replace(day=1)
    with transaction.atomic():
        overhead_period, _ = ProductionOverheadPeriod.objects.get_or_create(
            tenant=tenant, period=month_start,
            defaults={"created_by": user},
        )
        overhead_period = ProductionOverheadPeriod.objects.select_for_update().get(
            pk=overhead_period.pk,
        )
        if overhead_period.status == ProductionOverheadPeriod.Status.FINAL:
            raise ValueError("Periode ini sudah final dan tidak dapat diubah.")
        old_period = None
        if item is None:
            item = ProductionOverheadItem(tenant=tenant, created_by=user)
        else:
            item = ProductionOverheadItem.objects.select_for_update().select_related(
                "period",
            ).get(pk=item.pk, tenant=tenant)
            old_period = item.period
            if old_period.status == ProductionOverheadPeriod.Status.FINAL:
                raise ValueError("Periode ini sudah final dan tidak dapat diubah.")
        item.tenant = tenant
        item.period = overhead_period
        item.category = category
        item.description = description
        item.amount = amount
        item.save()
        if old_period is not None and old_period.pk != overhead_period.pk:
            _delete_empty_period(old_period)
    return item


def delete_overhead_item(*, tenant, item_id):
    """Hapus item draft dan bersihkan periode yang menjadi kosong."""
    with transaction.atomic():
        item = ProductionOverheadItem.objects.select_for_update().select_related(
            "period",
        ).get(pk=item_id, tenant=tenant)
        if item.period.status == ProductionOverheadPeriod.Status.FINAL:
            raise ValueError("Periode ini sudah final dan tidak dapat diubah.")
        period = item.period
        item.delete()
        _delete_empty_period(period)


def _delete_empty_period(period):
    if period.status == ProductionOverheadPeriod.Status.DRAFT and not period.items.exists():
        period.delete()


def category_totals(tenant, month_start):
    """Total per kategori; uang dijumlahkan di Python dengan Decimal."""
    totals = {}
    for item in overhead_items(tenant, month_start):
        totals[item.category] = totals.get(item.category, ZERO) + item.amount
    labels = dict(ProductionOverheadItem.Category.choices)
    order = {
        value: index
        for index, (value, _label) in enumerate(ProductionOverheadItem.Category.choices)
    }
    return [
        {"category": category, "label": labels.get(category, category), "total": totals[category]}
        for category in sorted(totals, key=lambda value: order.get(value, 999))
    ]
