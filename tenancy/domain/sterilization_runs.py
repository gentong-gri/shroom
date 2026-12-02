"""Pencatatan run Sterilisasi, FIFO, reject, dan snapshot biaya atomik."""
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction

from core.sterilization import allocate_reject_proportionally, sterilization_cost

from .material_stock import post_material_movement
from ..models import BaglogLogging, Material, MaterialBalance, MaterialMovement, ProductionMachine, SterilizationInput, SterilizationRun, SterilizationRunMaterial, Tenant


MONEY_PLACES = Decimal("0.0001")


def source_cost_per_baglog(logging):
    """Biaya kumulatif Mixing+Logging per jumlah baglog aktual Logging.

    Komponen menjadi fallback untuk catatan lama yang belum memiliki total_cost
    terisi, tanpa menggandakan biaya pada catatan yang sudah punya total.
    """
    mixing = logging.mixing_batch
    mixing_total = Decimal(mixing.total_cost)
    if mixing_total == 0:
        mixing_total = sum((Decimal(mixing.material_cost), Decimal(mixing.machine_overhead), Decimal(mixing.labor_cost)), Decimal("0"))
    logging_total = Decimal(logging.total_cost)
    if logging_total == 0:
        logging_total = Decimal(logging.material_cost) + Decimal(logging.machine_overhead)
    total_source_cost = mixing_total + logging_total
    return (total_source_cost / Decimal(logging.baglog_count)).quantize(
        MONEY_PLACES, rounding=ROUND_HALF_UP,
    )


def _fifo_contributions(tenant, *, limit):
    records = list(
        BaglogLogging.objects.select_for_update(of=("self",))
        .filter(tenant=tenant)
        .select_related("mixing_batch")
        .prefetch_related("sterilization_inputs")
        .order_by("process_date", "id")
    )
    contributions = []
    remaining_capacity = limit
    for record in records:
        consumed = sum(item.loaded_count for item in record.sterilization_inputs.all())
        available = record.baglog_count - consumed
        if available <= 0:
            continue
        amount = min(available, remaining_capacity)
        contributions.append((record, amount, source_cost_per_baglog(record)))
        remaining_capacity -= amount
        if remaining_capacity == 0:
            break
    return contributions


@transaction.atomic
def create_sterilization_run(*, tenant, user, process_date, machine_id, reject_count, material_lines=()):
    """Buat run selesai dari antrean Logging FIFO dan lot Sterilisasi baru."""
    machine = ProductionMachine.objects.select_for_update(of=("self",)).filter(
        tenant=tenant,
        pk=machine_id,
        category=ProductionMachine.Category.STEAMER,
        is_active=True,
        steamer_capacity__gt=0,
    ).first()
    if machine is None:
        raise ValueError("Steamer tidak tersedia atau belum memiliki kapasitas untuk tenant ini.")

    Tenant.objects.select_for_update(of=("self",)).get(pk=tenant.pk)
    capacity = machine.steamer_capacity
    contributions = _fifo_contributions(tenant, limit=capacity)
    if not contributions:
        raise ValueError("Belum ada baglog Logging yang tersedia di antrean Sterilisasi.")

    quantities = [amount for _, amount, _ in contributions]
    source_costs = [cost for _, _, cost in contributions]
    loaded_count = sum(quantities)
    if int(reject_count) >= loaded_count:
        raise ValueError("Jumlah reject harus lebih kecil dari jumlah yang dimuat agar Lot Sterilisasi memiliki baglog baik.")
    reject_allocations = allocate_reject_proportionally(quantities, reject_count)
    material_cost = Decimal("0")
    material_snapshots = []
    lines = list(material_lines)
    material_ids = [material.pk for material, _ in lines]
    if len(material_ids) != len(set(material_ids)):
        raise ValueError("Setiap bahan Sterilisasi hanya boleh dipilih satu kali.")
    for material, quantity in lines:
        locked_material = Material.objects.select_for_update(of=("self",)).filter(
            pk=material.pk,
            tenant=tenant,
            is_active=True,
            kind__in=[Material.Kind.RAW, Material.Kind.ENERGY],
            production_phases__tenant=tenant,
            production_phases__code="sterilization",
            material_use__tenant=tenant,
            material_use__code__in=["baglog", "both"],
            unit__tenant=tenant,
        ).first()
        if locked_material is None:
            raise ValueError("Bahan tidak tersedia untuk Sterilisasi tenant ini.")
        balance, _ = MaterialBalance.objects.select_for_update(of=("self",)).get_or_create(material=locked_material)
        quantity = Decimal(quantity)
        if quantity <= 0:
            raise ValueError("Jumlah bahan Sterilisasi harus lebih besar dari nol.")
        if balance.on_hand < quantity:
            raise ValueError(f"Stok {locked_material.name} tidak mencukupi. Tersedia {balance.on_hand} {locked_material.unit.code}.")
        unit_cost = balance.average_unit_cost if balance.on_hand > 0 else Decimal("0")
        line_cost = (quantity * unit_cost).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        material_cost += line_cost
        material_snapshots.append((locked_material, quantity, unit_cost, line_cost))

    machine_cost = Decimal("0")
    totals = sterilization_cost(
        contribution_quantities=quantities,
        contribution_unit_costs=source_costs,
        direct_cost=machine_cost,
        material_cost=material_cost,
        reject_count=reject_count,
    )
    input_costs = [
        (Decimal(amount) * source_cost).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        for amount, source_cost in zip(quantities, source_costs)
    ]
    input_costs[-1] += totals["input_cost"] - sum(input_costs, Decimal("0"))

    run = SterilizationRun.objects.create(
        tenant=tenant,
        process_date=process_date,
        machine=machine,
        steamer_capacity=capacity,
        effective_capacity=min(capacity, loaded_count),
        loaded_count=loaded_count,
        reject_count=totals["reject_count"],
        good_count=totals["good_count"],
        input_cost=totals["input_cost"],
        material_cost=totals["material_cost"],
        direct_cost=totals["direct_cost"],
        total_cost=totals["total_cost"],
        reject_memo=totals["reject_memo"],
        cost_per_baglog=totals["cost_per_baglog"],
        created_by=user,
    )
    for material, quantity, unit_cost, line_cost in material_snapshots:
        SterilizationRunMaterial.objects.create(
            run=run, material=material, quantity=quantity, unit_cost=unit_cost, line_cost=line_cost,
        )
        post_material_movement(
            tenant=tenant,
            material_id=material.pk,
            kind=MaterialMovement.Kind.CONSUMPTION,
            quantity=quantity,
            note=f"Pemakaian Sterilisasi {run.run_number}",
            user=user,
        )

    for (logging, amount, source_cost), reject_for_source, input_cost in zip(contributions, reject_allocations, input_costs):
        SterilizationInput.objects.create(
            run=run,
            logging=logging,
            loaded_count=amount,
            reject_count=reject_for_source,
            good_count=amount - reject_for_source,
            source_cost_per_baglog=source_cost,
            input_cost=input_cost,
        )
    return run
