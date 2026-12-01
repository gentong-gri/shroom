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


def _allocate(total, weights):
    """Bagi nilai uang proporsional dan berikan sisa pembulatan ke baris terakhir."""
    total = Decimal(total)
    weight_total = sum(weights)
    amounts = []
    running = Decimal("0")
    for index, weight in enumerate(weights):
        if index == len(weights) - 1:
            amount = total - running
        else:
            amount = (total * Decimal(weight) / Decimal(weight_total)).quantize(
                MONEY_PLACES, rounding=ROUND_HALF_UP,
            )
            running += amount
        amounts.append(amount)
    return amounts


def inoculation_costs(
    *, source_unit_cost, allocations, shared_material_cost=Decimal("0"),
    machine_overhead=Decimal("0"), source_total_cost=None,
):
    """Hitung biaya tiap jenis; bahan penunjang dibagi menurut baglog baik.

    allocations berurutan berisi mappings dengan input_count, reject_count,
    dan seed_cost. Bahan penunjang dibagi menurut baglog baik, sedangkan
    overhead mesin dibagi menurut baglog yang diproses. Sisa pembulatan
    dibagikan berurutan agar jumlah alokasi tepat sama dengan biaya sumber.
    """
    source_unit_cost = Decimal(source_unit_cost)
    shared_material_cost = Decimal(shared_material_cost)
    machine_overhead = Decimal(machine_overhead)
    if source_unit_cost < 0 or shared_material_cost < 0 or machine_overhead < 0 or not allocations:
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
    total_input = sum(item["input_count"] for item in normalized)
    if source_total_cost is not None:
        source_total_cost = Decimal(source_total_cost).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        source_allocated = _allocate(source_total_cost, [item["input_count"] for item in normalized])
    else:
        source_allocated = [
            (source_unit_cost * item["input_count"]).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
            for item in normalized
        ]
    shared_allocated = _allocate(shared_material_cost, [item["good_count"] for item in normalized])
    machine_allocated = _allocate(machine_overhead, [item["input_count"] for item in normalized])
    results = []
    for index, (item, shared_cost) in enumerate(zip(normalized, shared_allocated)):
        source_cost = source_allocated[index]
        machine_cost = machine_allocated[index]
        total_cost = source_cost + item["seed_cost"] + shared_cost + machine_cost
        results.append({
            **item,
            "source_cost": source_cost,
            "shared_material_cost": shared_cost,
            "machine_overhead": machine_cost,
            "total_cost": total_cost,
            "reject_memo": (
                total_cost * Decimal(item["reject_count"]) / Decimal(item["input_count"])
            ).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP),
            "cost_per_baglog": (total_cost / Decimal(item["good_count"])).quantize(
                MONEY_PLACES, rounding=ROUND_HALF_UP,
            ),
        })
    return results
