"""Perhitungan overhead mesin yang dipakai beberapa tahap produksi."""

from decimal import Decimal

from core.machine_costing import (
    estimate_electric_machine_cost,
    estimate_fuel_machine_cost,
    estimate_machine_cost,
)

from ..models import MachineEnergyRate, ProductionMachine


def _new_cost_config(machine):
    """True bila mesin sudah punya data daya/throughput untuk rumus baru."""
    if machine.throughput_baglogs_per_hour is None:
        return False
    if machine.energy_type == MachineEnergyRate.EnergyType.ELECTRICITY:
        return machine.motor_power_hp is not None and machine.motor_efficiency_percent is not None
    if machine.energy_type in {MachineEnergyRate.EnergyType.GASOLINE, MachineEnergyRate.EnergyType.DIESEL}:
        return machine.fuel_rate_liters_per_hour is not None
    return False


def machine_cost_preview(*, tenant, machine, process_date, baglog_quantity, lock=False):
    """Hitung rincian biaya mesin; None bila tarif atau data mesin belum lengkap."""
    if machine is None or machine.tenant_id != tenant.pk or machine.category == ProductionMachine.Category.STEAMER:
        return None
    rates = MachineEnergyRate.objects.select_for_update(of=("self",)) if lock else MachineEnergyRate.objects
    rate = rates.filter(
        tenant=tenant,
        energy_type=machine.energy_type,
        effective_from__lte=process_date,
    ).order_by("-effective_from", "-id").first()
    if rate is None:
        return None

    if _new_cost_config(machine):
        if machine.energy_type == MachineEnergyRate.EnergyType.ELECTRICITY:
            result = estimate_electric_machine_cost(
                motor_power_hp=machine.motor_power_hp,
                efficiency_percent=machine.motor_efficiency_percent,
                throughput_baglogs_per_hour=machine.throughput_baglogs_per_hour,
                baglog_quantity=baglog_quantity,
                rate_per_unit=rate.rate_per_unit,
                load_factor=machine.load_factor,
            )
            basis = "electric"
        else:
            result = estimate_fuel_machine_cost(
                fuel_rate_liters_per_hour=machine.fuel_rate_liters_per_hour,
                throughput_baglogs_per_hour=machine.throughput_baglogs_per_hour,
                baglog_quantity=baglog_quantity,
                rate_per_liter=rate.rate_per_unit,
                load_factor=machine.load_factor,
            )
            basis = "fuel"
    elif machine.standard_consumption is not None and machine.basis_baglogs:
        legacy = estimate_machine_cost(
            standard_consumption=machine.standard_consumption,
            basis_baglogs=machine.basis_baglogs,
            baglog_quantity=baglog_quantity,
            rate_per_unit=rate.rate_per_unit,
        )
        result = {
            "energy_quantity": legacy["estimated_consumption"],
            "runtime_hours": None,
            "total_cost": legacy["total_cost"],
            "cost_per_baglog": legacy["cost_per_baglog"],
        }
        basis = "legacy"
    else:
        return None

    result.update({
        "machine": machine,
        "rate": rate,
        "baglog_quantity": baglog_quantity,
        "basis": basis,
    })
    return result


def machine_overhead_for(*, tenant, machine, process_date, baglog_quantity, lock=False):
    """Hitung overhead satu mesin dari tarif energi yang berlaku pada tanggal proses."""
    result = machine_cost_preview(
        tenant=tenant, machine=machine, process_date=process_date,
        baglog_quantity=baglog_quantity, lock=lock,
    )
    return result["total_cost"] if result else Decimal("0.0000")
