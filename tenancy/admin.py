from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm
from .forms import FeatureForm
from .security import LoginThrottleMixin
from .models import AuthEvent, BaglogInvoice, BaglogInvoiceLine, BaglogLogging, BaglogLoggingMaterial, BaglogOrder, BaglogOrderLine, BaglogPayment, BaglogReservation, BaglogReservationMovement, BaglogSalePrice, Customer, Feature, InoculationAllocation, InoculationPreset, InoculationPresetLine, InoculationPresetVersion, InoculationRun, InoculationRunMaterial, MachineEnergyRate, Material, MaterialBalance, MaterialMovement, MaterialPhase, MaterialPurchase, MaterialPurchaseLine, MaterialUse, Membership, MixingRecipe, MixingRecipeLine, MixingRecipeVersion, Plan, PlanFeature, ProductionMachine, Subscription, Tenant, TenantCustomer, TenantFeatureAddon, TenantPurgeLog, UnitOfMeasure, Variety


class ThrottledAdminAuthenticationForm(LoginThrottleMixin, AdminAuthenticationForm):
    """Form login Django Admin dengan pembatas percobaan bersama."""

    throttle_scope = "admin"


admin.site.login_form = ThrottledAdminAuthenticationForm


class PlanFeatureInline(admin.TabularInline):
    model = PlanFeature
    extra = 0


@admin.register(AuthEvent)
class AuthEventAdmin(admin.ModelAdmin):
    """Audit hanya-baca; peristiwa tidak boleh diubah dari Django Admin."""

    list_display = ("created_at", "event", "username", "ip_address", "tenant", "detail")
    list_filter = ("event", "created_at")
    search_fields = ("username", "ip_address", "detail")
    date_hierarchy = "created_at"
    readonly_fields = (
        "event", "user", "tenant", "username", "ip_address", "user_agent", "detail", "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "monthly_price", "max_users", "is_active")
    list_filter = ("is_active",)
    inlines = (PlanFeatureInline,)


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "slug", "email")


@admin.register(TenantPurgeLog)
class TenantPurgeLogAdmin(admin.ModelAdmin):
    list_display = ("tenant_name", "tenant_slug", "purged_by", "purged_at")
    list_filter = ("purged_at",)
    search_fields = ("tenant_name", "tenant_slug")
    readonly_fields = ("tenant_id", "tenant_name", "tenant_slug", "purged_by", "purged_at", "summary")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    form = FeatureForm
    list_display = ("name", "code", "parent", "is_core", "is_addon", "is_active")
    list_filter = ("is_core", "is_addon", "is_active")
    search_fields = ("name", "code")


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email", "phone")


@admin.register(TenantCustomer)
class TenantCustomerAdmin(admin.ModelAdmin):
    list_display = ("customer", "tenant", "is_buyer", "is_supplier", "is_active")
    list_filter = ("tenant", "is_buyer", "is_supplier", "is_active")
    search_fields = ("customer__name", "customer__email", "customer__phone")


class MaterialPurchaseLineInline(admin.TabularInline):
    model = MaterialPurchaseLine
    extra = 0
    can_delete = False
    readonly_fields = ("material", "quantity", "unit_cost", "line_subtotal", "allocated_extra_cost", "effective_unit_cost")


@admin.register(MaterialPurchase)
class MaterialPurchaseAdmin(admin.ModelAdmin):
    list_display = ("reference", "tenant", "received_date", "supplier", "status", "received_at")
    list_filter = ("tenant", "status", "received_date")
    search_fields = ("reference", "supplier__customer__name", "note")
    readonly_fields = ("status", "created_by", "received_by", "created_at", "received_at")
    inlines = (MaterialPurchaseLineInline,)


@admin.register(ProductionMachine)
class ProductionMachineAdmin(admin.ModelAdmin):
    list_display = ("name", "tenant", "category", "energy_type", "is_active")
    list_filter = ("tenant", "category", "energy_type", "is_active")
    search_fields = ("name", "tenant__name")


@admin.register(MachineEnergyRate)
class MachineEnergyRateAdmin(admin.ModelAdmin):
    list_display = ("tenant", "energy_type", "rate_per_unit", "effective_from")
    list_filter = ("tenant", "energy_type")


@admin.register(Variety)
class VarietyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "tenant", "incubation_days", "is_active")
    list_filter = ("tenant", "is_active")
    search_fields = ("name", "code", "tenant__name")


admin.site.register([Membership, Subscription, TenantFeatureAddon, UnitOfMeasure, MaterialUse, MaterialPhase, Material, MaterialBalance, MaterialMovement, MixingRecipe, MixingRecipeVersion, MixingRecipeLine, InoculationPreset, InoculationPresetVersion, InoculationPresetLine, InoculationRun, InoculationAllocation, InoculationRunMaterial, BaglogLogging, BaglogLoggingMaterial, BaglogSalePrice, BaglogOrder, BaglogOrderLine, BaglogReservation, BaglogReservationMovement, BaglogInvoice, BaglogInvoiceLine, BaglogPayment])
