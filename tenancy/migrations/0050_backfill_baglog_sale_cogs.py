"""Backfill idempoten untuk HPP awal tagihan baglog lama.

0049 sudah diterapkan di sebagian basis data sebelum backfill data ditambahkan.
Migrasi ini mengulang backfill dengan aman: hanya baris tagihan berstatus unset
yang diisi HPP lot saat itu sebagai provisional.
"""

from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations


def backfill_sale_cogs(apps, schema_editor):
    InvoiceLine = apps.get_model("tenancy", "BaglogInvoiceLine")
    Allocation = apps.get_model("tenancy", "InoculationAllocation")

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
        ("tenancy", "0049_bagloginvoiceline_cost_finalized_at_and_more"),
    ]

    operations = [
        migrations.RunPython(backfill_sale_cogs, migrations.RunPython.noop),
    ]
