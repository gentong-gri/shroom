"""Agregasi laporan HPP dari snapshot alokasi Inokulasi."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from django.utils import timezone

from ..models import InoculationAllocation

COST_QUANTUM = Decimal("0.0001")
ZERO = Decimal("0")
MONTH_NAMES = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


@dataclass(frozen=True)
class HppLot:
    process_date: date
    lot_number: str
    variety_name: str
    baglog_count: int
    reject_count: int
    good_count: int
    source_cost: Decimal
    seed_cost: Decimal
    shared_material_cost: Decimal
    machine_overhead: Decimal
    total_cost: Decimal
    cost_per_baglog: Decimal
    reject_memo: Decimal

    @classmethod
    def from_allocation(cls, allocation):
        return cls(
            process_date=allocation.run.process_date,
            lot_number=allocation.lot_number or f"Lot #{allocation.pk}",
            variety_name=allocation.variety.name,
            baglog_count=allocation.baglog_count,
            reject_count=allocation.reject_count,
            good_count=allocation.good_count,
            source_cost=allocation.source_cost,
            seed_cost=allocation.seed_cost,
            shared_material_cost=allocation.shared_material_cost,
            machine_overhead=allocation.machine_overhead,
            total_cost=allocation.total_cost,
            cost_per_baglog=allocation.cost_per_baglog,
            reject_memo=allocation.reject_memo,
        )


@dataclass(frozen=True)
class HppTotals:
    baglog_count: int = 0
    reject_count: int = 0
    good_count: int = 0
    source_cost: Decimal = ZERO
    seed_cost: Decimal = ZERO
    shared_material_cost: Decimal = ZERO
    machine_overhead: Decimal = ZERO
    total_cost: Decimal = ZERO
    reject_memo: Decimal = ZERO

    @property
    def cost_per_baglog(self):
        if not self.good_count:
            return ZERO
        return (self.total_cost / Decimal(self.good_count)).quantize(
            COST_QUANTUM, rounding=ROUND_HALF_UP,
        )


@dataclass(frozen=True)
class HppMonth:
    month_start: date
    label: str
    totals: HppTotals


@dataclass(frozen=True)
class HppReport:
    month_start: date
    month_label: str
    rows: list[HppLot]
    totals: HppTotals
    months: list[HppMonth]


def parse_month(value, *, today=None):
    """Kembalikan awal bulan dari string YYYY-MM; default bulan berjalan."""
    today = today or timezone.localdate()
    if value:
        try:
            year, month = (int(part) for part in value.split("-", 1))
            return date(year, month, 1)
        except (TypeError, ValueError):
            pass
    return today.replace(day=1)


def shift_month(month_start, offset):
    index = month_start.year * 12 + month_start.month - 1 + offset
    year, month = divmod(index, 12)
    return date(year, month + 1, 1)


def month_value(month_start):
    return f"{month_start.year:04d}-{month_start.month:02d}"


def month_label(month_start):
    return f"{MONTH_NAMES[month_start.month - 1]} {month_start.year}"


def hpp_lots(tenant, month_start):
    """Ambil snapshot HPP lot yang selesai pada bulan tertentu."""
    next_month = shift_month(month_start, 1)
    allocations = (
        InoculationAllocation.objects.filter(
            run__tenant=tenant,
            run__process_date__gte=month_start,
            run__process_date__lt=next_month,
        )
        .select_related("run", "variety")
        .order_by("run__process_date", "lot_number", "id")
    )
    return [HppLot.from_allocation(allocation) for allocation in allocations]


def summarize_lots(rows):
    totals = HppTotals()
    if not rows:
        return totals
    return HppTotals(
        baglog_count=sum(row.baglog_count for row in rows),
        reject_count=sum(row.reject_count for row in rows),
        good_count=sum(row.good_count for row in rows),
        source_cost=sum((row.source_cost for row in rows), ZERO),
        seed_cost=sum((row.seed_cost for row in rows), ZERO),
        shared_material_cost=sum((row.shared_material_cost for row in rows), ZERO),
        machine_overhead=sum((row.machine_overhead for row in rows), ZERO),
        total_cost=sum((row.total_cost for row in rows), ZERO),
        reject_memo=sum((row.reject_memo for row in rows), ZERO),
    )


def build_report(tenant, month_start, *, month_count=12):
    rows = hpp_lots(tenant, month_start)
    months = []
    for offset in range(month_count):
        start = shift_month(month_start, -offset)
        month_rows = rows if offset == 0 else hpp_lots(tenant, start)
        months.append(HppMonth(
            month_start=start,
            label=month_label(start),
            totals=summarize_lots(month_rows),
        ))
    return HppReport(
        month_start=month_start,
        month_label=month_label(month_start),
        rows=rows,
        totals=summarize_lots(rows),
        months=months,
    )
