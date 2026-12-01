"""Perhitungan overhead mesin yang dipakai beberapa tahap produksi."""

from decimal import Decimal

from core.machine_costing import estimate_machine_cost

from .models import MachineEnergyRate


def machine_overhead_for(*, tenant, machine, process_date, baglog_quantity, lock=False):
    """Hitung overhead satu mesin dari tarif energi yang berlaku pada tanggal proses."""
    if machine is None or machine.standard_consumption is None or not machine.basis_baglogs:
        return Decimal("0.0000")
    rates = MachineEnergyRate.objects.select_for_update() if lock else MachineEnergyRate.objects
    rate = rates.filter(
        tenant=tenant,
        energy_type=machine.energy_type,
        effective_from__lte=process_date,
    ).order_by("-effective_from", "-id").first()
    if rate is None:
        return Decimal("0.0000")
    return estimate_machine_cost(
        standard_consumption=machine.standard_consumption,
        basis_baglogs=machine.basis_baglogs,
        baglog_quantity=baglog_quantity,
        rate_per_unit=rate.rate_per_unit,
    )["total_cost"]
