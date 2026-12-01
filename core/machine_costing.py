"""Kalkulasi estimasi biaya energi mesin per jumlah baglog."""
from decimal import Decimal, ROUND_HALF_UP


COST_SCALE = Decimal("0.0001")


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
