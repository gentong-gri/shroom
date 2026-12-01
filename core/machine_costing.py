"""Kalkulasi estimasi biaya energi mesin per jumlah baglog."""
from decimal import Decimal, ROUND_HALF_UP


COST_SCALE = Decimal("0.0001")
QUANTITY_SCALE = Decimal("0.000001")
HP_TO_KW = Decimal("0.746")


def estimate_electric_machine_cost(
    *, motor_power_hp, efficiency_percent, throughput_baglogs_per_hour,
    baglog_quantity, rate_per_unit, load_factor=Decimal("1"),
):
    """Hitung energi listrik dari daya motor, efisiensi, dan throughput."""
    power_hp = Decimal(motor_power_hp)
    efficiency = Decimal(efficiency_percent)
    throughput = Decimal(throughput_baglogs_per_hour)
    quantity = Decimal(baglog_quantity)
    rate = Decimal(rate_per_unit)
    load = Decimal(load_factor)
    if power_hp < 0 or rate < 0 or throughput <= 0 or quantity <= 0:
        raise ValueError("Daya dan tarif tidak boleh negatif; throughput dan jumlah baglog harus lebih dari nol.")
    if not (Decimal("0") < efficiency <= Decimal("100")):
        raise ValueError("Efisiensi motor harus lebih dari 0 dan maksimal 100%.")
    if not (Decimal("0") < load <= Decimal("1")):
        raise ValueError("Faktor beban harus lebih dari 0 dan maksimal 1.")
    power_kw = power_hp * HP_TO_KW * Decimal("100") / efficiency
    runtime_hours = quantity / throughput
    energy_kwh = power_kw * runtime_hours * load
    total_cost = (energy_kwh * rate).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    cost_per_baglog = (total_cost / quantity).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    return {
        "power_kw": power_kw.quantize(QUANTITY_SCALE, rounding=ROUND_HALF_UP),
        "runtime_hours": runtime_hours.quantize(QUANTITY_SCALE, rounding=ROUND_HALF_UP),
        "energy_quantity": energy_kwh.quantize(QUANTITY_SCALE, rounding=ROUND_HALF_UP),
        "total_cost": total_cost,
        "cost_per_baglog": cost_per_baglog,
    }


def estimate_fuel_machine_cost(
    *, fuel_rate_liters_per_hour, throughput_baglogs_per_hour,
    baglog_quantity, rate_per_liter, load_factor=Decimal("1"),
):
    """Hitung BBM dari laju liter per jam dan throughput mesin."""
    fuel_rate = Decimal(fuel_rate_liters_per_hour)
    throughput = Decimal(throughput_baglogs_per_hour)
    quantity = Decimal(baglog_quantity)
    rate = Decimal(rate_per_liter)
    load = Decimal(load_factor)
    if fuel_rate < 0 or rate < 0 or throughput <= 0 or quantity <= 0:
        raise ValueError("Laju BBM dan harga tidak boleh negatif; throughput dan jumlah baglog harus lebih dari nol.")
    if not (Decimal("0") < load <= Decimal("1")):
        raise ValueError("Faktor beban harus lebih dari 0 dan maksimal 1.")
    runtime_hours = quantity / throughput
    fuel_liters = fuel_rate * runtime_hours * load
    total_cost = (fuel_liters * rate).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    cost_per_baglog = (total_cost / quantity).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    return {
        "runtime_hours": runtime_hours.quantize(QUANTITY_SCALE, rounding=ROUND_HALF_UP),
        "energy_quantity": fuel_liters.quantize(QUANTITY_SCALE, rounding=ROUND_HALF_UP),
        "total_cost": total_cost,
        "cost_per_baglog": cost_per_baglog,
    }


def estimate_machine_cost(*, standard_consumption, basis_baglogs, baglog_quantity, rate_per_unit):
    """Hitung konsumsi dan biaya secara proporsional dari basis standar mesin."""
    consumption = Decimal(standard_consumption)
    basis = Decimal(basis_baglogs)
    quantity = Decimal(baglog_quantity)
    rate = Decimal(rate_per_unit)
    if consumption < 0 or rate < 0 or basis <= 0 or quantity <= 0:
        raise ValueError("Konsumsi dan tarif tidak boleh negatif; basis dan jumlah baglog harus lebih dari nol.")
    estimated_consumption = consumption * quantity / basis
    total_cost = (estimated_consumption * rate).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    cost_per_baglog = (total_cost / quantity).quantize(COST_SCALE, rounding=ROUND_HALF_UP)
    return {
        "estimated_consumption": estimated_consumption,
        "total_cost": total_cost,
        "cost_per_baglog": cost_per_baglog,
    }
