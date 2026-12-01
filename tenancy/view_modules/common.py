"""Helper tampilan yang dipakai bersama oleh beberapa modul view."""

from django.contrib import messages
from decimal import Decimal

from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from ..models import Material, MaterialPhase, MaterialUse, UnitOfMeasure

def metrics(tenant):
    materials = Material.objects.filter(tenant=tenant, is_active=True).select_related("balance")
    stock_value = sum((m.balance.inventory_value for m in materials if hasattr(m, "balance")), Decimal("0"))
    low_stock = sum(1 for m in materials if getattr(getattr(m, "balance", None), "on_hand", Decimal("0")) <= m.minimum_stock)
    return {"material_count": materials.count(), "low_stock": low_stock, "stock_value": stock_value}


def paginate(queryset, request, *, page_size=12, parameter="page"):
    return Paginator(queryset, page_size).get_page(request.GET.get(parameter))



def form_page(request, form, page_title, breadcrumbs, submit_label):
    return render(request, "tenancy/form_page.html", {
        "page_title": page_title, "breadcrumbs": breadcrumbs,
        "form": form, "submit_label": submit_label,
    })


def save_form(request, form, *, page_title, breadcrumbs, submit_label, redirect_name, success_message, save=None):
    if request.method == "POST" and form.is_valid():
        instance = save(form) if save else form.save()
        message = success_message(instance) if callable(success_message) else success_message
        messages.success(request, message)
        return redirect(redirect_name)
    return form_page(request, form, page_title, breadcrumbs, submit_label)


def initialize_material_uses(tenant):
    for code, name in MaterialUse.Kind.choices:
        MaterialUse.objects.get_or_create(tenant=tenant, code=code, defaults={"name": name})


def initialize_material_phases(tenant):
    for code, name in MaterialPhase.Code.choices:
        MaterialPhase.objects.get_or_create(tenant=tenant, code=code, defaults={"name": name})


def initialize_tenant_units(tenant):
    for code, name in [("kg", "Kilogram"), ("g", "Gram"), ("liter", "Liter"), ("ml", "Mililiter"), ("pcs", "Pieces"), ("baglog", "Baglog")]:
        UnitOfMeasure.objects.get_or_create(tenant=tenant, code=code, defaults={"name": name})
