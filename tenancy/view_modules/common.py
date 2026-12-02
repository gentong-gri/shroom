"""Helper tampilan yang dipakai bersama oleh beberapa modul view."""

from django.contrib import messages
from decimal import Decimal

from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from ..models import Material, MaterialPhase, MaterialUse, UnitOfMeasure, Variety

# Satuan awal mengikuti data produksi lama supaya stok dan laporan tetap gampang
# dibaca budidaya: kilogram bahan baku, liter cairan, dan satuan kemasan nyata.
DEFAULT_UNITS = (
    ("Kg", "Kilogram"),
    ("liter", "Liter"),
    ("pcs", "Pieces"),
    ("Pack", "Pack"),
    ("Karung", "Karung"),
    ("Paket", "Paket"),
    ("Botol", "Botol"),
    ("Tabung", "Tabung"),
    ("Roll", "Roll"),
)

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
    for code, name in DEFAULT_UNITS:
        UnitOfMeasure.objects.get_or_create(tenant=tenant, code=code, defaults={"name": name})


def production_setup_checklist(tenant):
    """Ringkas kesiapan produksi untuk wizard dan dashboard."""
    active_varieties = Variety.objects.filter(tenant=tenant, is_active=True).count()
    materials = Material.objects.filter(tenant=tenant, is_active=True)
    material_count = materials.count()
    classified_count = materials.filter(
        material_use__isnull=False, production_phases__isnull=False,
    ).distinct().count()
    completed = tenant.production_setup_completed_at is not None
    items = [
        {
            "step": 1, "label": "Sumber bibit",
            "detail": tenant.get_seed_sourcing_display() if tenant.seed_sourcing else "Belum dipilih",
            "done": bool(tenant.seed_sourcing),
        },
        {
            "step": 2, "label": "Jenis jamur",
            "detail": f"{active_varieties} jenis aktif" if active_varieties else "Belum dipilih",
            "done": active_varieties > 0,
        },
        {
            "step": 3, "label": "Bahan produksi",
            "detail": f"{classified_count} dari {material_count} bahan siap" if material_count else "Belum ada bahan",
            "done": classified_count > 0,
        },
        {
            "step": 4, "label": "Konfirmasi",
            "detail": "Sudah dikonfirmasi" if completed else "Belum dikonfirmasi",
            "done": completed,
        },
    ]
    return {
        "items": items,
        "completed_count": sum(1 for item in items if item["done"]),
        "total": len(items),
        "completed": completed,
        "active_variety_count": active_varieties,
        "material_count": material_count,
        "classified_material_count": classified_count,
        "next_step": next((item["step"] for item in items if not item["done"]), len(items)),
    }
