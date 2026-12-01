"""View mesin dan biaya produksi."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.utils import timezone
from ..machine_forms import MachineCostCalculatorForm, MachineEnergyRateForm, ProductionMachineForm
from ..models import MachineEnergyRate, Membership, ProductionMachine
from core.machine_costing import estimate_machine_cost
from .access import tenant_required


@login_required
@tenant_required
def machine_costing(request):
    tenant = request.tenant
    rates = list(MachineEnergyRate.objects.filter(tenant=tenant).order_by("energy_type", "-effective_from", "-id"))
    machines = list(ProductionMachine.objects.filter(tenant=tenant, is_active=True))
    can_manage = request.user.is_superuser or Membership.objects.filter(
        user=request.user, tenant=tenant, is_active=True,
        role__in=[Membership.Role.OWNER, Membership.Role.ADMIN, Membership.Role.MANAGER],
    ).exists()
    machine_form = ProductionMachineForm(tenant=tenant)
    rate_form = MachineEnergyRateForm(tenant=tenant)
    calculator_form = MachineCostCalculatorForm(tenant=tenant)
    result = None
    open_modal = ""

    if request.method == "POST":
        if not can_manage:
            return HttpResponseForbidden("Peran Anda tidak dapat mengelola mesin atau tarif energi.")
        action = request.POST.get("action")
        if action == "save_machine":
            machine_form = ProductionMachineForm(request.POST, tenant=tenant)
            open_modal = "machine-modal"
            if machine_form.is_valid():
                machine = machine_form.save(commit=False)
                machine.tenant = tenant
                machine.save()
                messages.success(request, f"Mesin {machine.name} berhasil disimpan.")
                return redirect("machine-costing")
        elif action == "save_rate":
            rate_form = MachineEnergyRateForm(request.POST, tenant=tenant)
            open_modal = "rate-modal"
            if rate_form.is_valid():
                rate = rate_form.save(commit=False)
                rate.tenant = tenant
                try:
                    rate.save()
                except IntegrityError:
                    rate_form.add_error("effective_from", "Tarif untuk jenis energi ini sudah tercatat pada tanggal tersebut.")
                else:
                    messages.success(request, "Tarif energi berhasil disimpan.")
                    return redirect("machine-costing")
        elif action == "calculate":
            calculator_form = MachineCostCalculatorForm(request.POST, tenant=tenant)
            open_modal = "calculator-modal"
            if calculator_form.is_valid():
                machine = calculator_form.cleaned_data["machine"]
                baglog_quantity = calculator_form.cleaned_data["baglog_quantity"]
                rate = MachineEnergyRate.objects.filter(
                    tenant=tenant, energy_type=machine.energy_type,
                    effective_from__lte=timezone.localdate(),
                ).order_by("-effective_from", "-id").first()
                if rate is None:
                    calculator_form.add_error("machine", "Belum ada tarif energi tenant yang berlaku untuk mesin ini.")
                else:
                    result = estimate_machine_cost(
                        standard_consumption=machine.standard_consumption,
                        basis_baglogs=machine.basis_baglogs,
                        baglog_quantity=baglog_quantity,
                        rate_per_unit=rate.rate_per_unit,
                    )
                    result.update({"machine": machine, "rate": rate, "baglog_quantity": baglog_quantity})
                    messages.success(request, "Estimasi biaya mesin berhasil dihitung. Ini pratinjau, belum dicatat ke lot.")

    machine_category = (
        machine_form.data.get("category") if machine_form.is_bound
        else machine_form.initial.get("category") or getattr(machine_form.instance, "category", "")
    )
    return render(request, "tenancy/machine_costing.html", {
        "page_title": "Mesin & Kalkulator Biaya", "breadcrumbs": ["Pengaturan", "Mesin"],
        "machines": machines, "rates": rates, "can_manage": can_manage,
        "machine_form": machine_form,
        "steamer_capacity_visible": machine_category == ProductionMachine.Category.STEAMER,
        "machine_is_steamer": machine_category == ProductionMachine.Category.STEAMER,
        "rate_form": rate_form,
        "calculator_form": calculator_form, "result": result, "open_modal": open_modal,
    })
