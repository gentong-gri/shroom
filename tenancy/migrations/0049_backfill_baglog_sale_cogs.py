"""Backfill idempoten untuk COGS penjualan baglog.

0048 sudah diterapkan di sebagian basis data sebelum backfill data ditambahkan.
Migrasi ini mengulang backfill dengan aman: hanya reservasi Kumbung yang masih
bersaldo dan baris tagihan berstatus unset yang disentuh.
"""

from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations


def backfill_sale_cogs(apps, schema_editor):
    Reservation = apps.get_model("tenancy", "BaglogReservation")
    Movement = apps.get_model("tenancy", "BaglogReservationMovement")
    InvoiceLine = apps.get_model("tenancy", "BaglogInvoiceLine")
    Allocation = apps.get_model("tenancy", "InoculationAllocation")

    for reservation in Reservation.objects.filter(rack__location__kind="kumbung"):
        balance = sum(
            Movement.objects.filter(reservation=reservation).values_list(
                "quantity_delta", flat=True,
            )
        )
        if balance > 0:
            Movement.objects.create(
                reservation=reservation, quantity_delta=-balance,
                note="Dilepas oleh migrasi: stok jual berpindah ke Inkubasi.",
            )

    for line in InvoiceLine.objects.filter(cost_status="unset"):
        allocation = Allocation.objects.filter(pk=line.allocation_id).first()
        if allocation is None:
            continue
        unit_cost = allocation.cost_per_baglog
        cost_total = (unit_cost * Decimal(line.quantity)).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP,
        )
        InvoiceLine.objects.filter(pk=line.pk).update(
            unit_cost=unit_cost, cost_total=cost_total, cost_status="provisional",
        )


class Migration(migrations.Migration):

    dependencies = [
        ("tenancy", "0048_bagloginvoiceline_cost_finalized_at_and_more"),
    ]

    operations = [
        migrations.RunPython(backfill_sale_cogs, migrations.RunPython.noop),
    ]
