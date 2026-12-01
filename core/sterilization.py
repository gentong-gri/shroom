"""Perhitungan reject dan biaya untuk run Sterilisasi."""
from decimal import Decimal, ROUND_HALF_UP


MONEY_PLACES = Decimal("0.0001")


def allocate_reject_proportionally(contributions, reject_count):
    """Bagikan reject proporsional memakai metode sisa terbesar.

    contributions adalah urutan FIFO berisi jumlah baglog per lot asal.
    Hasil integer selalu berjumlah tepat reject_count; seri dibagi FIFO.
    """
    quantities = [int(quantity) for quantity in contributions]
    total = sum(quantities)
    reject_count = int(reject_count)
    if not quantities or any(quantity <= 0 for quantity in quantities):
        raise ValueError("Setiap lot asal harus menyumbang jumlah baglog positif.")
    if reject_count < 0 or reject_count > total:
        raise ValueError("Jumlah reject harus antara nol dan jumlah yang dimuat.")

    shares = []
    remainders = []
    allocated = 0
    for index, quantity in enumerate(quantities):
        base, remainder = divmod(quantity * reject_count, total)
        shares.append(base)
        remainders.append((remainder, index))
        allocated += base
    for _, index in sorted(remainders, key=lambda item: (-item[0], item[1]))[:reject_count - allocated]:
        shares[index] += 1
    return shares


def sterilization_cost(*, contribution_quantities, contribution_unit_costs, direct_cost=Decimal("0"), material_cost=Decimal("0"), reject_count=0):
    """Hitung snapshot biaya input, bahan langsung, memo reject, dan HPP baglog baik."""
    quantities = [int(quantity) for quantity in contribution_quantities]
    unit_costs = [Decimal(value) for value in contribution_unit_costs]
    if len(quantities) != len(unit_costs) or not quantities:
        raise ValueError("Data jumlah dan biaya lot asal tidak cocok.")
    if any(quantity <= 0 for quantity in quantities):
        raise ValueError("Setiap jumlah kontribusi harus lebih besar dari nol.")
    loaded = sum(quantities)
    reject_count = int(reject_count)
    if reject_count < 0 or reject_count > loaded:
        raise ValueError("Jumlah reject harus antara nol dan jumlah yang dimuat.")
    direct_cost = Decimal(direct_cost)
    material_cost = Decimal(material_cost)
    if direct_cost < 0 or material_cost < 0:
        raise ValueError("Biaya Sterilisasi tidak boleh negatif.")

    input_cost = sum(
        (Decimal(quantity) * unit_cost for quantity, unit_cost in zip(quantities, unit_costs)),
        Decimal("0"),
    ).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
    total_cost = (input_cost + direct_cost + material_cost).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
    good_count = loaded - reject_count
    reject_memo = Decimal("0")
    cost_per_good = Decimal("0")
    if reject_count and loaded:
        reject_memo = (total_cost * Decimal(reject_count) / Decimal(loaded)).quantize(
            MONEY_PLACES, rounding=ROUND_HALF_UP,
        )
    if good_count:
        cost_per_good = (total_cost / Decimal(good_count)).quantize(
            MONEY_PLACES, rounding=ROUND_HALF_UP,
        )
    return {
        "loaded_count": loaded,
        "reject_count": reject_count,
        "good_count": good_count,
        "input_cost": input_cost,
        "direct_cost": direct_cost.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
        "material_cost": material_cost.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
        "total_cost": total_cost,
        "reject_memo": reject_memo,
        "cost_per_baglog": cost_per_good,
    }
