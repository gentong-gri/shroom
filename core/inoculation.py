"""Perhitungan HPP Inokulasi per jenis baglog."""
from decimal import Decimal, ROUND_HALF_UP

MONEY_PLACES = Decimal("0.0001")
SOURCE_UNIT_PLACES = Decimal("0.00000001")


def weighted_source_unit_cost(sources):
    """Hitung biaya per baglog rata-rata tertimbang dari beberapa lot sumber.

    Setiap sumber berisi `quantity` dan `unit_cost`. Presisi unit disimpan
    delapan desimal agar biaya tertimbang tidak dibulatkan terlalu dini.
    """
    total_quantity = 0
    total_cost = Decimal("0")
    for source in sources:
        quantity = int(source["quantity"])
        unit_cost = Decimal(source["unit_cost"])
        if quantity <= 0 or unit_cost < 0:
            raise ValueError("Jumlah dan biaya lot sumber Inokulasi tidak valid.")
        total_quantity += quantity
        total_cost += unit_cost * quantity
    if total_quantity <= 0:
        raise ValueError("Pilih minimal satu lot sumber Inokulasi.")
    return {
        "quantity": total_quantity,
        "total_cost": total_cost.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
        "unit_cost": (total_cost / Decimal(total_quantity)).quantize(
            SOURCE_UNIT_PLACES, rounding=ROUND_HALF_UP,
        ),
    }


def inoculation_costs(*, source_unit_cost, allocations, shared_material_cost=Decimal("0"), source_total_cost=None):
    """Hitung biaya tiap jenis; biaya penunjang dibagi menurut baglog baik.

    allocations berurutan berisi mappings dengan input_count, reject_count,
    dan seed_cost. Sisa pembulatan biaya bersama dibagikan berurutan agar
    jumlah alokasi tepat sama dengan biaya sumber.
    """
    source_unit_cost = Decimal(source_unit_cost)
    shared_material_cost = Decimal(shared_material_cost)
    if source_unit_cost < 0 or shared_material_cost < 0 or not allocations:
        raise ValueError("Data biaya Inokulasi tidak valid.")
    normalized = []
    for item in allocations:
        input_count = int(item["input_count"])
        reject_count = int(item["reject_count"])
        seed_cost = Decimal(item.get("seed_cost", 0))
        if input_count <= 0 or reject_count < 0 or reject_count >= input_count or seed_cost < 0:
            raise ValueError("Alokasi harus memiliki baglog baik dan biaya nonnegatif.")
        normalized.append({
            "input_count": input_count,
            "reject_count": reject_count,
            "good_count": input_count - reject_count,
            "seed_cost": seed_cost.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
        })
    total_good = sum(item["good_count"] for item in normalized)
    source_allocated = []
    if source_total_cost is not None:
        source_total_cost = Decimal(source_total_cost).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        total_input = sum(item["input_count"] for item in normalized)
        running_source = Decimal("0")
        for index, item in enumerate(normalized):
            if index == len(normalized) - 1:
                amount = source_total_cost - running_source
            else:
                amount = (source_total_cost * Decimal(item["input_count"]) / Decimal(total_input)).quantize(
                    MONEY_PLACES, rounding=ROUND_HALF_UP,
                )
                running_source += amount
            source_allocated.append(amount)
    shared_allocated = []
    running = Decimal("0")
    for index, item in enumerate(normalized):
        if index == len(normalized) - 1:
            share = shared_material_cost - running
        else:
            share = (shared_material_cost * Decimal(item["good_count"]) / Decimal(total_good)).quantize(
                MONEY_PLACES, rounding=ROUND_HALF_UP,
            )
            running += share
        shared_allocated.append(share)
    results = []
    for index, (item, shared_cost) in enumerate(zip(normalized, shared_allocated)):
        source_cost = (
            source_allocated[index] if source_total_cost is not None else
            (source_unit_cost * item["input_count"]).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        )
        total_cost = source_cost + item["seed_cost"] + shared_cost
        results.append({
            **item,
            "source_cost": source_cost,
            "shared_material_cost": shared_cost,
            "total_cost": total_cost,
            "reject_memo": (total_cost * Decimal(item["reject_count"]) / Decimal(item["input_count"])).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
            "cost_per_baglog": (total_cost / Decimal(item["good_count"])).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
        })
    return results
