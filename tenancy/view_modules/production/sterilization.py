"""View fase Sterilization Produksi Baglog."""

from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.utils import timezone
from ...forms.sterilization import SterilizationRunForm
from ...models import Membership, BaglogLogging, MixingBatch, SterilizationRun
from ...services import feature_enabled
from ...domain.material_filters import sterilization_materials
from ...domain.sterilization_runs import create_sterilization_run, source_cost_per_baglog
from ..access import tenant_required


@login_required
@tenant_required
def sterilization_home(request):
    tenant = request.tenant
    if not feature_enabled(tenant, "production-baglog") or not feature_enabled(tenant, "sterilization"):
        return HttpResponseForbidden("Fitur Sterilisasi Produksi Baglog belum aktif untuk tenant ini.")

    can_record = request.user.is_superuser or Membership.objects.filter(
        user=request.user, tenant=tenant, is_active=True,
        role__in=[Membership.Role.OWNER, Membership.Role.ADMIN, Membership.Role.MANAGER, Membership.Role.OPERATOR],
    ).exists()
    form = SterilizationRunForm(tenant=tenant, initial={"process_date": timezone.localdate(), "reject_count": 0})
    modal_open = False
    initial_rows = []
    if request.method == "POST":
        if not can_record:
            return HttpResponseForbidden("Peran Anda tidak dapat mencatat Sterilisasi.")
        if request.POST.get("action") != "save_sterilization":
            return HttpResponseForbidden("Aksi Sterilisasi tidak dikenal.")
        form = SterilizationRunForm(request.POST, tenant=tenant)
        if form.is_valid():
            try:
                run = create_sterilization_run(
                    tenant=tenant, user=request.user,
                    process_date=form.cleaned_data["process_date"],
                    machine_id=form.cleaned_data["machine"].pk,
                    reject_count=form.cleaned_data["reject_count"],
                    material_lines=form.material_lines,
                )
            except ValueError as error:
                form.add_error(None, str(error))
            else:
                messages.success(request, f"Lot Sterilisasi {run.run_number} selesai dicatat ({run.good_count} baglog baik).")
                return redirect("sterilization-home")
        modal_open = True
        for key in request.POST:
            if not key.startswith("material_id_"):
                continue
            index = key.removeprefix("material_id_")
            initial_rows.append({
                "materialId": request.POST.get(key, ""),
                "quantity": request.POST.get(f"material_qty_{index}", ""),
                "materialError": " ".join(form.errors.get(key, [])),
                "quantityError": " ".join(form.errors.get(f"material_qty_{index}", [])),
            })

    loggings = list(
        BaglogLogging.objects.filter(tenant=tenant).select_related("mixing_batch")
        .prefetch_related("sterilization_inputs").order_by("process_date", "id")
    )
    queue = []
    for logging in loggings:
        used = sum(item.loaded_count for item in logging.sterilization_inputs.all())
        remaining = logging.baglog_count - used
        if remaining > 0:
            queue.append({"logging": logging, "remaining": remaining})
    runs = list(
        SterilizationRun.objects.filter(tenant=tenant).select_related("machine", "created_by")
        .prefetch_related("inputs__logging__mixing_batch", "materials__material__unit").order_by("-process_date", "-id")[:100]
    )
    machines = list(form.fields["machine"].queryset)
    show_sterilization_form = can_record and bool(queue) and bool(machines)
    sterilization_material_list = list(sterilization_materials(tenant).select_related("balance", "unit"))
    material_picker_options = [
        {
            "id": material.pk,
            "name": material.name,
            "unit_code": material.unit.code,
            "unit_name": material.unit.name,
            "unit_cost": str(material.balance.average_unit_cost if hasattr(material, "balance") and material.balance.on_hand > 0 else material.unit_price),
        }
        for material in sterilization_material_list
    ]
    available_by_logging = {item["logging"].pk: item["remaining"] for item in queue}
    source_cost_by_logging = {
        record.pk: source_cost_per_baglog(record)
        for record in loggings
    }
    sterilization_preview_data = {}
    for machine in machines:
        loaded_count = min(machine.steamer_capacity, sum(available_by_logging.values()))
        remaining_capacity = loaded_count
        input_cost = Decimal("0")
        for record in loggings:
            amount = min(available_by_logging.get(record.pk, 0), remaining_capacity)
            input_cost += Decimal(amount) * source_cost_by_logging[record.pk]
            remaining_capacity -= amount
            if remaining_capacity <= 0:
                break
        sterilization_preview_data[str(machine.pk)] = {
            "capacity": machine.steamer_capacity,
            "loaded_count": loaded_count,
            "input_cost": str(input_cost),
        }
    return render(request, "tenancy/production/sterilization.html", {
        "page_title": "Sterilisasi",
        "breadcrumbs": ["Produksi", "Produksi Baglog", "Sterilisasi"],
        "mixing_batch_count": MixingBatch.objects.filter(tenant=tenant).count(),
        "logging_record_count": BaglogLogging.objects.filter(tenant=tenant).count(),
        "form": form,
        "can_record": can_record,
        "show_sterilization_form": show_sterilization_form or modal_open,
        "modal_open": modal_open,
        "queue": queue,
        "queue_total": sum(item["remaining"] for item in queue),
        "runs": runs,
        "machines": machines,
        "material_picker_options": material_picker_options,
        "initial_picker_rows": initial_rows,
        "sterilization_preview_data": sterilization_preview_data,
    })
