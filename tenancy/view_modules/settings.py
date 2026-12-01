"""View pengaturan tenant dan pengguna."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from ..forms import MemberCreateForm, ProductionSetupForm, ProductionSetupVarietyFormSet, SeedProductionSettingsForm
from ..models import Material, MaterialPhase, MaterialUse, Membership, Tenant, Variety
from ..services import feature_enabled
from .access import tenant_required, tenant_role_required
from .common import (
    form_page as _form_page,
    initialize_material_phases as _initialize_material_phases,
    initialize_material_uses as _initialize_material_uses,
    paginate as _paginate,
    production_setup_checklist as _production_setup_checklist,
    save_form as _save_form,
)


@login_required
@tenant_role_required(Membership.Role.OWNER, Membership.Role.ADMIN)
def member_create(request):
    tenant = request.tenant
    subscription = tenant.current_subscription
    form = MemberCreateForm(request.POST or None)

    def save_member(valid_form):
        with transaction.atomic():
            user = valid_form.save()
            Membership.objects.create(user=user, tenant=tenant, role=valid_form.cleaned_data["role"], invited_by=request.user)
        return user

    if request.method == "POST":
        if form.is_valid():
            max_users = subscription.plan.max_users if subscription else 0
            active_count = tenant.memberships.filter(is_active=True).count()
            if max_users and active_count >= max_users:
                form.add_error(None, "Batas pengguna pada paket tenant telah tercapai.")
            else:
                return _save_form(
                    request, form, page_title="Tambah Pengguna Tenant", breadcrumbs=["Pengguna", "Tambah"],
                    submit_label="Buat pengguna", redirect_name="member-list",
                    success_message=lambda user: f"Akun {user.username} ditambahkan ke tenant.", save=save_member,
                )
        return _form_page(request, form, "Tambah Pengguna Tenant", ["Pengguna", "Tambah"], "Buat pengguna")
    return _form_page(request, form, "Tambah Pengguna Tenant", ["Pengguna", "Tambah"], "Buat pengguna")


SETUP_STEPS = [
    {
        "number": Tenant.SetupStep.SEED_SOURCING,
        "label": "Sumber bibit",
        "title": "Dari mana bibit diperoleh?",
        "description": "Pilih cara usaha mendapatkan bibit. Ini menentukan alur pembelian atau produksi bibit.",
    },
    {
        "number": Tenant.SetupStep.VARIETIES,
        "label": "Jenis jamur",
        "title": "Jenis jamur yang dibudidayakan",
        "description": "Pilih minimal satu jenis. Saran tidak dipilih otomatis.",
    },
    {
        "number": Tenant.SetupStep.MATERIALS,
        "label": "Bahan produksi",
        "title": "Siapkan bahan produksi",
        "description": "Periksa bahan yang sudah diklasifikasikan. Bahan boleh ditambahkan nanti.",
    },
    {
        "number": Tenant.SetupStep.SUMMARY,
        "label": "Ringkasan",
        "title": "Ringkasan penyiapan",
        "description": "Periksa hasil penyiapan sebelum menyelesaikan wizard.",
    },
]


def _setup_step_url(step):
    return f"{reverse('production-setup')}?step={step}"


def _normalize_setup_step(value):
    try:
        step = int(value)
    except (TypeError, ValueError):
        step = Tenant.SetupStep.SEED_SOURCING
    return min(max(step, Tenant.SetupStep.SEED_SOURCING), Tenant.SetupStep.SUMMARY)


def _save_setup_varieties(tenant, formset):
    for form in formset.forms:
        data = form.cleaned_data
        variety = data.get("existing_variety")
        if data.get("selected"):
            values = {
                "name": data["name"].strip(),
                "code": data["code"].strip().lower(),
                "incubation_days": data.get("incubation_days"),
                "is_active": True,
            }
            if variety:
                for field, value in values.items():
                    setattr(variety, field, value)
                variety.save(update_fields=[*values.keys(), "updated_at"])
            else:
                Variety.objects.create(tenant=tenant, **values)
        elif variety and variety.is_active:
            variety.is_active = False
            variety.save(update_fields=["is_active", "updated_at"])


@login_required
@tenant_role_required(Membership.Role.OWNER, Membership.Role.ADMIN)
def production_setup(request):
    tenant = request.tenant
    seed_module_available = feature_enabled(tenant, "seed-production")
    editing_varieties = request.resolver_match.url_name == "variety-settings"
    requested_step = request.POST.get("step") if request.method == "POST" else request.GET.get("step")
    step = (
        Tenant.SetupStep.VARIETIES
        if editing_varieties
        else _normalize_setup_step(requested_step if requested_step is not None else tenant.production_setup_step)
    )
    first_setup = tenant.production_setup_completed_at is None

    existing = list(Variety.objects.filter(tenant=tenant).order_by("name", "id"))
    initial_varieties = [
        {"variety_id": item.pk, "selected": item.is_active, "name": item.name,
         "code": item.code, "incubation_days": item.incubation_days}
        for item in existing
    ]
    existing_codes = {item.code for item in existing}
    initial_varieties.extend(
        {"selected": False, "is_suggestion": True, "suggestion": "1", **suggestion}
        for suggestion in [
            {"name": "Tiram Putih", "code": "tiram-putih"},
            {"name": "Tiram Coklat", "code": "tiram-coklat"},
            {"name": "Jamur Kuping", "code": "jamur-kuping"},
        ] if suggestion["code"] not in existing_codes
    )
    initial_varieties.extend({"selected": False, "is_custom_slot": True} for _ in range(5))

    source_form = ProductionSetupForm(
        request.POST if request.method == "POST" and step == Tenant.SetupStep.SEED_SOURCING and not editing_varieties else None,
        initial={"seed_sourcing": tenant.seed_sourcing or (
            Tenant.SeedSourcing.PURCHASED if not seed_module_available else ""
        )},
        seed_module_available=seed_module_available,
    )
    variety_formset = ProductionSetupVarietyFormSet(
        request.POST if request.method == "POST" and step == Tenant.SetupStep.VARIETIES else None,
        initial=initial_varieties, tenant=tenant, prefix="varieties",
    )

    setup_errors = False
    setup_error_message = ""
    if request.method == "POST":
        action = request.POST.get("action", "save")
        if editing_varieties:
            if variety_formset.is_valid():
                try:
                    with transaction.atomic():
                        _save_setup_varieties(tenant, variety_formset)
                except IntegrityError:
                    setup_error_message = "Perubahan tidak tersimpan karena nama atau kode jenis jamur duplikat."
                else:
                    messages.success(request, "Jenis jamur berhasil disimpan.")
                    return redirect("variety-settings")
            setup_errors = True
        elif step == Tenant.SetupStep.SUMMARY:
            if not tenant.seed_sourcing:
                messages.error(request, "Pilih cara memperoleh bibit sebelum menyelesaikan penyiapan.")
                return redirect(_setup_step_url(Tenant.SetupStep.SEED_SOURCING))
            if not Variety.objects.filter(tenant=tenant, is_active=True).exists():
                messages.error(request, "Pilih setidaknya satu jenis jamur sebelum menyelesaikan penyiapan.")
                return redirect(_setup_step_url(Tenant.SetupStep.VARIETIES))
            tenant.production_setup_completed_at = timezone.now()
            tenant.production_setup_step = Tenant.SetupStep.SUMMARY
            tenant.save(update_fields=["production_setup_completed_at", "production_setup_step", "updated_at"])
            messages.success(request, "Penyiapan produksi berhasil diselesaikan.")
            return redirect("dashboard")
        elif action == "skip":
            next_step = min(step + 1, Tenant.SetupStep.SUMMARY)
            tenant.production_setup_step = max(tenant.production_setup_step, next_step)
            tenant.save(update_fields=["production_setup_step", "updated_at"])
            messages.info(request, "Langkah ini dilewati. Anda dapat melengkapinya nanti.")
            return redirect(_setup_step_url(next_step))
        elif step == Tenant.SetupStep.SEED_SOURCING:
            if source_form.is_valid():
                with transaction.atomic():
                    tenant.seed_sourcing = source_form.cleaned_data["seed_sourcing"]
                    if tenant.production_setup_completed_at is None:
                        tenant.production_setup_step = max(tenant.production_setup_step, Tenant.SetupStep.VARIETIES)
                    tenant.save(update_fields=["seed_sourcing", "production_setup_step", "updated_at"])
                messages.success(request, "Sumber bibit berhasil disimpan.")
                return redirect(_setup_step_url(Tenant.SetupStep.VARIETIES))
            setup_errors = True
        elif step == Tenant.SetupStep.VARIETIES:
            if variety_formset.is_valid():
                try:
                    with transaction.atomic():
                        _save_setup_varieties(tenant, variety_formset)
                        if tenant.production_setup_completed_at is None:
                            tenant.production_setup_step = max(tenant.production_setup_step, Tenant.SetupStep.MATERIALS)
                            tenant.save(update_fields=["production_setup_step", "updated_at"])
                except IntegrityError:
                    setup_error_message = "Perubahan tidak tersimpan karena nama atau kode jenis jamur duplikat."
                else:
                    messages.success(request, "Jenis jamur berhasil disimpan.")
                    return redirect(_setup_step_url(Tenant.SetupStep.MATERIALS))
            setup_errors = True
        else:
            tenant.production_setup_step = max(tenant.production_setup_step, Tenant.SetupStep.SUMMARY)
            tenant.save(update_fields=["production_setup_step", "updated_at"])
            return redirect(_setup_step_url(Tenant.SetupStep.SUMMARY))

    setup_checklist = _production_setup_checklist(tenant)
    materials = Material.objects.filter(tenant=tenant, is_active=True).select_related("unit", "material_use").prefetch_related("production_phases").order_by("name")
    unclassified_materials = materials.filter(
        Q(material_use__isnull=True) | Q(production_phases__isnull=True)
    ).distinct()[:5]
    active_varieties = list(Variety.objects.filter(tenant=tenant, is_active=True).order_by("name", "id"))
    current_step = SETUP_STEPS[step - 1]
    setup_steps = [
        {**item, "done": setup_checklist["items"][item["number"] - 1]["done"]}
        for item in SETUP_STEPS
    ]
    return render(request, "tenancy/production/varieties.html" if editing_varieties else "tenancy/production/setup.html", {
        "page_title": "Jenis Jamur" if editing_varieties else "Penyiapan Produksi",
        "breadcrumbs": ["Pengaturan", "Jenis Jamur"] if editing_varieties else ["Penyiapan Produksi"],
        "source_form": source_form,
        "variety_formset": variety_formset,
        "seed_module_available": seed_module_available,
        "is_first_setup": first_setup,
        "editing_varieties": editing_varieties,
        "setup_steps": setup_steps,
        "current_step": current_step,
        "setup_step": step,
        "back_step": step - 1 if step > Tenant.SetupStep.SEED_SOURCING else None,
        "setup_checklist": setup_checklist,
        "active_varieties": active_varieties,
        "active_variety_count": setup_checklist["active_variety_count"],
        "material_count": setup_checklist["material_count"],
        "classified_material_count": setup_checklist["classified_material_count"],
        "unclassified_material_count": max(setup_checklist["material_count"] - setup_checklist["classified_material_count"], 0),
        "unclassified_materials": unclassified_materials,
        "can_complete": bool(tenant.seed_sourcing) and setup_checklist["active_variety_count"] > 0,
        "open_modal": first_setup or editing_varieties or setup_errors or bool(setup_error_message) or request.GET.get("step") is not None,
        "setup_errors": setup_errors,
        "setup_error_message": setup_error_message,
    })


@login_required
@tenant_role_required(Membership.Role.OWNER, Membership.Role.ADMIN)
def seed_production_settings(request):
    tenant = request.tenant
    _initialize_material_uses(tenant)
    _initialize_material_phases(tenant)
    seed_module_available = feature_enabled(tenant, "seed-production")
    form = SeedProductionSettingsForm(
        request.POST if request.method == "POST" and request.POST.get("save_seed_sourcing") == "1" else None,
        instance=tenant, tenant=tenant,
    )
    if request.method == "POST" and request.POST.get("save_material_uses") == "1":
        materials = Material.objects.filter(tenant=tenant)
        choices = {str(use.pk): use for use in MaterialUse.objects.filter(tenant=tenant)}
        phases = {str(phase.pk): phase for phase in MaterialPhase.objects.filter(tenant=tenant)}
        updates = []
        for material in materials:
            selected_id = request.POST.get(f"material_use_{material.pk}", "")
            if selected_id and selected_id not in choices:
                messages.error(request, "Klasifikasi bahan tidak valid.")
                return redirect("seed-production-settings")
            selected_phase_ids = request.POST.getlist(f"production_phases_{material.pk}")
            if any(phase_id not in phases for phase_id in selected_phase_ids):
                messages.error(request, "Fase produksi bahan tidak valid.")
                return redirect("seed-production-settings")
            selected_phases = [phases[phase_id] for phase_id in selected_phase_ids]
            if bool(selected_id) != bool(selected_phases):
                messages.error(request, f"Lengkapi penggunaan dan fase produksi untuk bahan {material.name}, atau kosongkan keduanya.")
                return redirect("seed-production-settings")
            updates.append((material, choices.get(selected_id), selected_phases))
        try:
            with transaction.atomic():
                for material, material_use, selected_phases in updates:
                    material.material_use = material_use
                    material.save(update_fields=["material_use", "updated_at"])
                    material.production_phases.set(selected_phases)
                    material.validate_phase_rules(selected_phases)
        except ValueError as error:
            messages.error(request, str(error))
            return redirect("seed-production-settings")
        messages.success(request, "Penggunaan bahan produksi berhasil disimpan.")
        return redirect("seed-production-settings")
    if request.method == "POST" and request.POST.get("save_seed_sourcing") == "1":
        if form.is_valid():
            sourcing = form.cleaned_data["seed_sourcing"]
            if sourcing in [Tenant.SeedSourcing.OWN, Tenant.SeedSourcing.BOTH] and not seed_module_available:
                form.add_error("seed_sourcing", "Produksi bibit sendiri belum tersedia dalam paket tenant. Pilih paket yang mencakup Produksi Bibit untuk menggunakan alur tersebut.")
            else:
                tenant.seed_sourcing = sourcing
                tenant.save(update_fields=["seed_sourcing", "updated_at"])
                messages.success(request, "Cara memperoleh bibit berhasil disimpan.")
                return redirect("seed-production-settings")
    return render(request, "tenancy/production/seed_settings.html", {
        "page_title": "Pengaturan Usaha",
        "breadcrumbs": ["Pengaturan", "Pengaturan Usaha"],
        "form": form,
        "varieties": Variety.objects.filter(tenant=tenant).order_by("name", "id"),
        "seed_module_available": seed_module_available,
        "materials": Material.objects.filter(tenant=tenant).select_related("material_use", "unit").prefetch_related("production_phases"),
        "material_use_options": MaterialUse.objects.filter(tenant=tenant),
        "material_phase_options": MaterialPhase.objects.filter(tenant=tenant),
    })


@login_required
@tenant_required
def member_list(request):
    members = Membership.objects.filter(tenant=request.tenant).select_related("user").order_by("user__username")
    page_obj = _paginate(members, request)
    return render(request, "tenancy/settings/members.html", {"page_title": "Pengguna Tenant", "breadcrumbs": ["Pengaturan", "Pengguna"], "members": page_obj.object_list, "page_obj": page_obj, "metrics": {"total": members.count(), "active": members.filter(is_active=True).count()}, "role_choices": Membership.Role.choices})


@login_required
@tenant_role_required(Membership.Role.OWNER, Membership.Role.ADMIN)
@require_POST
def member_update(request, membership_id):
    membership = get_object_or_404(Membership, pk=membership_id, tenant=request.tenant)
    role = request.POST.get("role")
    active = request.POST.get("is_active") == "1"
    if role not in Membership.Role.values:
        messages.error(request, "Hak akses tidak valid.")
    elif membership.role == Membership.Role.OWNER and (role != Membership.Role.OWNER or not active) and not Membership.objects.filter(tenant=request.tenant, role=Membership.Role.OWNER, is_active=True).exclude(pk=membership.pk).exists():
        messages.error(request, "Tenant harus memiliki minimal satu pemilik aktif.")
    else:
        membership.role = role
        membership.is_active = active
        membership.save(update_fields=["role", "is_active"])
        messages.success(request, "Hak akses pengguna diperbarui.")
    return redirect("member-list")


@login_required
@require_POST
def select_tenant(request):
    tenant_id = request.POST.get("tenant_id")
    membership = get_object_or_404(Membership, user=request.user, tenant_id=tenant_id, is_active=True, tenant__status=Tenant.Status.ACTIVE)
    request.session["tenant_id"] = membership.tenant_id
    return redirect("dashboard")
