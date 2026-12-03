import re
import unicodedata
import uuid
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone


def rack_code_prefix(location_kind, location_name):
    """Buat prefix konsisten dua huruf jenis + dua huruf nama ruang."""
    kind_prefix = {
        "incubation": "IN",
        "kumbung": "KU",
    }.get(location_kind)
    if not kind_prefix:
        raise ValueError("Jenis ruang tidak valid untuk membuat kode rak.")
    normalized_name = unicodedata.normalize("NFKD", location_name).encode("ascii", "ignore").decode("ascii")
    letters = re.sub(r"[^A-Z0-9]", "", normalized_name.upper())
    if not letters:
        raise ValueError("Nama ruang harus memiliki huruf/angka untuk kode rak.")
    return f"{kind_prefix}-{letters[:2].ljust(2, 'X')}"


def inoculation_lot_number(tenant_id, process_date, allocation_id):
    """Buat kode ringkas lot baglog hasil Inokulasi."""
    return f"BG{tenant_id}-{process_date:%d%m%y}-{allocation_id}"


def next_rack_number(tenant_id, prefix, *, exclude_pk=None):
    """Cari urutan berikutnya untuk satu tenant/prefix dengan format tiga digit."""
    racks = BaglogRack.objects.filter(tenant_id=tenant_id, code__startswith=prefix)
    if exclude_pk:
        racks = racks.exclude(pk=exclude_pk)
    used = [
        int(match.group(1))
        for code in racks.values_list("code", flat=True)
        if (match := re.fullmatch(re.escape(prefix) + r"(\d{3})", code or ""))
    ]
    return max(used, default=0) + 1


class Tenant(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Menunggu"
        ACTIVE = "active", "Aktif"
        SUSPENDED = "suspended", "Ditangguhkan"
        REJECTED = "rejected", "Ditolak"
        ARCHIVED = "archived", "Arsip"

    class SeedSourcing(models.TextChoices):
        OWN = "own", "Produksi sendiri"
        PURCHASED = "purchased", "Membeli dari pemasok"
        BOTH = "both", "Produksi sendiri dan membeli"

    class SetupStep(models.IntegerChoices):
        SEED_SOURCING = 1, "Sumber bibit"
        VARIETIES = 2, "Jenis jamur"
        MATERIALS = 3, "Bahan produksi"
        SUMMARY = 4, "Ringkasan"

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=50, unique=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    seed_sourcing = models.CharField(max_length=12, choices=SeedSourcing.choices, blank=True, default="")
    production_setup_step = models.PositiveSmallIntegerField(choices=SetupStep.choices, default=SetupStep.SEED_SOURCING)
    production_setup_completed_at = models.DateTimeField(null=True, blank=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="tenant_reviews")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def current_subscription(self):
        return self.subscriptions.filter(status__in=[Subscription.Status.ACTIVE, Subscription.Status.TRIALING]).select_related("plan").first()


class AuthEvent(models.Model):
    """Jejak audit peristiwa autentikasi tanpa menyimpan kredensial."""

    class Event(models.TextChoices):
        LOGIN_SUCCESS = "login-success", "Login berhasil"
        LOGIN_FAILED = "login-failed", "Login gagal"
        LOGIN_LOCKED = "login-locked", "Login diblokir throttle"
        LOGOUT = "logout", "Keluar"
        IDLE_LOGOUT = "idle-logout", "Keluar karena tidak aktif"
        TOKEN_ISSUED = "token-issued", "Token API diterbitkan"
        TOKEN_REVOKED = "token-revoked", "Token API dicabut"
        PASSWORD_RESET_REQUESTED = "password-reset-requested", "Reset kata sandi diminta"
        PASSWORD_RESET_COMPLETED = "password-reset-completed", "Reset kata sandi selesai"
        PASSWORD_CHANGED = "password-changed", "Kata sandi berubah"
        EMAIL_VERIFIED = "email-verified", "Email diverifikasi"
        TENANT_REGISTERED = "tenant-registered", "Tenant mendaftar"
        REGISTRATION_FAILED = "registration-failed", "Registrasi gagal"
        REGISTRATION_LOCKED = "registration-locked", "Registrasi diblokir throttle"
        VERIFICATION_RESEND = "verification-resend", "Verifikasi email dikirim ulang"
        VERIFICATION_RESEND_LOCKED = "verification-resend-locked", "Kirim ulang verifikasi diblokir throttle"

    event = models.CharField(max_length=40, choices=Event.choices, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="auth_events",
    )
    tenant = models.ForeignKey(
        Tenant, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="auth_events",
    )
    username = models.CharField(max_length=150, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    detail = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["event", "created_at"], name="auth_event_event_created_idx"),
            models.Index(fields=["username", "created_at"], name="auth_event_user_created_idx"),
        ]

    def __str__(self):
        return f"{self.get_event_display()} · {self.username or 'anonim'} · {self.created_at:%Y-%m-%d %H:%M}"


class TenantPurgeLog(models.Model):
    """Jejak minimal penghapusan permanen, disimpan di luar relasi tenant.

    Sengaja tidak memakai ForeignKey ke Tenant karena tenant sudah dihapus dan
    log ini harus tetap ada untuk audit. Ringkasan jumlah objek disimpan agar
    admin dapat membuktikan apa yang pernah dihapus.
    """

    tenant_id = models.PositiveBigIntegerField(db_index=True)
    tenant_name = models.CharField(max_length=120)
    tenant_slug = models.SlugField(max_length=50)
    purged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="tenant_purges",
    )
    purged_at = models.DateTimeField(default=timezone.now, db_index=True)
    summary = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-purged_at", "-id"]

    def __str__(self):
        return f"{self.tenant_name} ({self.tenant_slug}) dihapus {self.purged_at:%Y-%m-%d %H:%M}"


def _next_daily_process_number(model, *, field_name, prefix, tenant_id, process_date):
    """Buat nomor urut harian per tenant dan jenis proses saat row tenant terkunci."""
    date_suffix = process_date.strftime("%d%m%y")
    stem = f"{prefix}-{date_suffix}-"
    Tenant.objects.select_for_update(of=("self",)).get(pk=tenant_id)
    existing_numbers = model.objects.filter(
        tenant_id=tenant_id,
        process_date=process_date,
        **{f"{field_name}__startswith": stem},
    ).values_list(field_name, flat=True)
    sequence = 1
    for number in existing_numbers:
        suffix = number[len(stem):]
        if suffix.isdigit():
            sequence = max(sequence, int(suffix) + 1)
    return f"{stem}{sequence:02d}"


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Pemilik"
        ADMIN = "admin", "Administrator"
        MANAGER = "manager", "Manajer"
        OPERATOR = "operator", "Operator"
        VIEWER = "viewer", "Pembaca"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tenant_memberships")
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.OPERATOR)
    is_active = models.BooleanField(default=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="tenant_invitations")
    joined_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "tenant"], name="uniq_tenant_membership")]
        indexes = [models.Index(fields=["tenant", "is_active"])]

    def __str__(self):
        return f"{self.user} — {self.tenant} ({self.get_role_display()})"


class Feature(models.Model):
    """A separately addressable module or subfeature in the entitlement catalog."""
    code = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=300, blank=True)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="children")
    is_core = models.BooleanField(default=False, help_text="Always included for every subscription.")
    is_addon = models.BooleanField(default=False, help_text="Can be sold independently from a plan.")
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        constraints = [models.CheckConstraint(condition=~models.Q(is_core=True, is_addon=True), name="feature_core_not_addon")]

    def __str__(self):
        return self.name


class Plan(models.Model):
    class Code(models.TextChoices):
        BASIC = "basic", "Basic"
        PRO = "pro", "Pro"
        PREMIUM = "premium", "Premium"

    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=300, blank=True)
    monthly_price = models.DecimalField(max_digits=15, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    yearly_price = models.DecimalField(max_digits=15, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    max_users = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    features = models.ManyToManyField(Feature, through="PlanFeature", related_name="plans", blank=True)

    class Meta:
        ordering = ["sort_order", "monthly_price"]

    def __str__(self):
        return self.name


class PlanFeature(models.Model):
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    feature = models.ForeignKey(Feature, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["plan", "feature"], name="uniq_plan_feature")]


class Subscription(models.Model):
    class Status(models.TextChoices):
        TRIALING = "trialing", "Uji coba"
        ACTIVE = "active", "Aktif"
        PAST_DUE = "past_due", "Terlambat"
        CANCELLED = "cancelled", "Dibatalkan"
        EXPIRED = "expired", "Kedaluwarsa"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.TRIALING, db_index=True)
    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    auto_renew = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [models.Index(fields=["tenant", "status"])]

    def __str__(self):
        return f"{self.tenant} — {self.plan}"


class Customer(models.Model):
    """Identitas customer global yang dapat berelasi dengan banyak tenant."""

    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name


class TenantCustomer(models.Model):
    """Hubungan customer dengan tenant; peran dan status selalu spesifik tenant."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="customer_links")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="tenant_links")
    is_buyer = models.BooleanField(default=False)
    is_supplier = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["customer__name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "customer"], name="uniq_tenant_customer_link"),
            models.CheckConstraint(
                condition=models.Q(is_buyer=True) | models.Q(is_supplier=True),
                name="tenant_customer_has_role",
            ),
        ]
        indexes = [models.Index(fields=["tenant", "is_active"])]

    def __str__(self):
        return f"{self.customer} — {self.tenant}"


class TenantFeatureAddon(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="feature_addons")
    feature = models.ForeignKey(Feature, on_delete=models.PROTECT, related_name="tenant_addons")
    is_enabled = models.BooleanField(default=True)
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=15, decimal_places=2, default=0, validators=[MinValueValidator(0)])

    class Meta:
        constraints = [models.UniqueConstraint(fields=["tenant", "feature"], name="uniq_tenant_feature_addon")]

    def __str__(self):
        return f"{self.tenant}: {self.feature}"


class UnitOfMeasure(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="units")
    code = models.CharField(max_length=16)
    name = models.CharField(max_length=60)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["tenant", "code"], name="uniq_tenant_uom_code")]
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Variety(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="varieties")
    name = models.CharField(max_length=120)
    code = models.SlugField(max_length=40)
    incubation_days = models.PositiveSmallIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], name="uniq_tenant_variety_code"),
            models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_variety_name"),
        ]

    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        self.code = self.code.strip().lower()
        if not self.name or not self.code:
            raise ValueError("Nama dan kode jenis jamur wajib diisi.")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class MaterialUse(models.Model):
    class Kind(models.TextChoices):
        BAGLOG = "baglog", "Baglog"
        SEED = "seed", "Bibit"
        BOTH = "both", "Keduanya"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="material_uses")
    code = models.SlugField(max_length=24)
    name = models.CharField(max_length=60)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["tenant", "code"], name="uniq_tenant_material_use_code")]

    def __str__(self):
        return self.name


class MaterialPhase(models.Model):
    class Code(models.TextChoices):
        MIXING = "mixing", "Mixing"
        LOGGING = "logging", "Logging"
        STERILIZATION = "sterilization", "Sterilisasi"
        INOCULATION = "inoculation", "Inokulasi"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="material_phases")
    code = models.SlugField(max_length=24)
    name = models.CharField(max_length=60)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "code"], name="uniq_tenant_material_phase_code")]

    def __str__(self):
        return self.name


class Material(models.Model):
    class Kind(models.TextChoices):
        RAW = "raw", "Bahan baku"
        PACKAGING = "packaging", "Kemasan"
        SUPPORT = "support", "Bahan pendukung"
        ENERGY = "energy", "Energi/bahan bakar"
        OTHER = "other", "Lainnya"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="materials")
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.RAW)
    unit = models.ForeignKey(UnitOfMeasure, on_delete=models.PROTECT, related_name="materials")
    material_use = models.ForeignKey(MaterialUse, null=True, blank=True, on_delete=models.PROTECT, related_name="materials")
    production_phases = models.ManyToManyField(
        MaterialPhase, blank=True, related_name="materials",
        verbose_name="Fase produksi",
        help_text="Boleh lebih dari satu fase. Contoh: Majun dipakai di Inokulasi dan Logging.",
    )
    seed_variety = models.ForeignKey(Variety, null=True, blank=True, on_delete=models.PROTECT, related_name="seed_materials")
    follows_baglog_count = models.BooleanField(
        default=False,
        verbose_name="Jumlah mengikuti baglog aktual",
        help_text="Hitung pemakaian bahan ini otomatis dari Jumlah Baglog Aktual pada Logging.",
    )
    quantity_per_baglog = models.DecimalField(
        max_digits=15, decimal_places=4, default=1,
        validators=[MinValueValidator(Decimal("0.0001"))],
        verbose_name="Jumlah per baglog",
        help_text="Faktor pemakaian per baglog. Contoh: 1 untuk cincin, 0,005 kg untuk majun, atau 0,25 meter untuk tali.",
    )
    minimum_stock = models.DecimalField(max_digits=15, decimal_places=4, default=0, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(max_digits=19, decimal_places=4, default=0, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_material_name"),
            models.UniqueConstraint(fields=["tenant", "seed_variety"], condition=models.Q(seed_variety__isnull=False), name="uniq_tenant_seed_material_variety"),
        ]
        indexes = [models.Index(fields=["tenant", "is_active"])]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.material_use_id and self.material_use.tenant_id != self.tenant_id:
            raise ValueError("Klasifikasi penggunaan bahan harus dimiliki tenant yang sama.")
        if self.seed_variety_id and self.seed_variety.tenant_id != self.tenant_id:
            raise ValueError("Jenis jamur bibit harus dimiliki tenant yang sama.")
        super().save(*args, **kwargs)

    def validate_phase_rules(self, phases=None):
        """Validasi aturan yang bergantung pada daftar fase material.

        Relasi banyak-ke-banyak tidak dapat dibaca sebelum material disimpan,
        jadi form, impor, dan layanan wajib memanggil metode ini setelah fase
        ditetapkan. Jangan menaruh aturan ini di save() agar tidak memakai
        daftar fase lama saat fase sedang diganti.
        """
        phases = list(phases if phases is not None else self.production_phases.all())
        if any(phase.tenant_id != self.tenant_id for phase in phases):
            raise ValueError("Fase produksi bahan harus dimiliki tenant yang sama.")
        codes = {phase.code for phase in phases}
        if bool(self.material_use_id) != bool(codes):
            raise ValueError("Penggunaan dan fase produksi bahan harus diisi bersama atau dikosongkan bersama.")
        if self.seed_variety_id and (
            self.kind != self.Kind.RAW or not self.material_use_id
            or self.material_use.code not in (MaterialUse.Kind.BAGLOG, MaterialUse.Kind.BOTH)
            or MaterialPhase.Code.INOCULATION not in codes
        ):
            raise ValueError("Jenis jamur hanya dapat ditetapkan pada bahan baku bibit fase Inokulasi.")
        if self.follows_baglog_count:
            if (
                self.kind != self.Kind.RAW or not self.material_use_id
                or self.material_use.code not in (MaterialUse.Kind.BAGLOG, MaterialUse.Kind.BOTH)
                or MaterialPhase.Code.LOGGING not in codes
            ):
                raise ValueError("Aturan jumlah per baglog hanya berlaku untuk bahan baku fase Logging.")
            if self.quantity_per_baglog is None or Decimal(self.quantity_per_baglog) < Decimal("0.0001"):
                raise ValueError("Jumlah per baglog harus minimal 0,0001.")

    @property
    def production_phase_codes(self):
        return {phase.code for phase in self.production_phases.all()}

    @property
    def production_phase_ids(self):
        return {phase.pk for phase in self.production_phases.all()}

    @property
    def quantity(self):
        return getattr(self, "balance", None).on_hand if hasattr(self, "balance") else 0


class MaterialBalance(models.Model):
    material = models.OneToOneField(Material, on_delete=models.CASCADE, related_name="balance")
    on_hand = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    average_unit_cost = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    inventory_value = models.DecimalField(max_digits=42, decimal_places=8, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(on_hand__gte=0), name="material_balance_nonnegative")]


class MaterialMovement(models.Model):
    class Kind(models.TextChoices):
        OPENING = "opening", "Saldo awal"
        PURCHASE = "purchase", "Pembelian"
        ADJUSTMENT_IN = "adjustment_in", "Penyesuaian masuk"
        CONSUMPTION = "consumption", "Pemakaian"
        ADJUSTMENT_OUT = "adjustment_out", "Penyesuaian keluar"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="material_movements")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    quantity_delta = models.DecimalField(max_digits=15, decimal_places=4)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    note = models.CharField(max_length=240, blank=True)
    recorded_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    purchase_line = models.OneToOneField(
        "MaterialPurchaseLine", null=True, blank=True, on_delete=models.PROTECT,
        related_name="movement",
    )

    class Meta:
        ordering = ["-recorded_at", "-id"]
        indexes = [models.Index(fields=["tenant", "recorded_at"])]


class MixingRecipe(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="mixing_recipes")
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="mixing_recipes_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_mixing_recipe_name")]

    def __str__(self):
        return self.name


class MixingRecipeVersion(models.Model):
    recipe = models.ForeignKey(MixingRecipe, on_delete=models.CASCADE, related_name="versions")
    version = models.PositiveIntegerField()
    standard_baglog_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    reference_material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="mixing_recipe_reference_versions")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="mixing_recipe_versions_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(fields=["recipe", "version"], name="uniq_mixing_recipe_version"),
            models.CheckConstraint(condition=models.Q(standard_baglog_count__gt=0), name="mixing_recipe_yield_positive"),
        ]

    def __str__(self):
        return f"{self.recipe} v{self.version}"

    def save(self, *args, **kwargs):
        if self.reference_material.tenant_id != self.recipe.tenant_id:
            raise ValueError("Bahan acuan resep harus berasal dari tenant yang sama.")
        if not self.reference_material.is_active:
            raise ValueError("Bahan acuan resep harus aktif.")
        super().save(*args, **kwargs)


class MixingRecipeLine(models.Model):
    version = models.ForeignKey(MixingRecipeVersion, on_delete=models.CASCADE, related_name="lines")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="mixing_recipe_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["version", "material"], name="uniq_mixing_recipe_line_material"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="mixing_recipe_line_quantity_positive"),
        ]

    def save(self, *args, **kwargs):
        if self.material.tenant_id != self.version.recipe.tenant_id:
            raise ValueError("Bahan resep harus berasal dari tenant yang sama.")
        if not self.material.is_active:
            raise ValueError("Bahan resep harus aktif.")
        super().save(*args, **kwargs)


class MixingBatch(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="mixing_batches")
    batch_number = models.CharField(max_length=32, blank=True, editable=False)
    process_date = models.DateField(default=timezone.localdate)
    recipe_version = models.ForeignKey(MixingRecipeVersion, null=True, blank=True, on_delete=models.PROTECT, related_name="mixing_batches")
    estimated_baglog_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    material_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    machine_overhead = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    labor_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    estimated_cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="mixing_batches_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-process_date", "-id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "batch_number"], name="uniq_tenant_mixing_batch_number")]
        indexes = [models.Index(fields=["tenant", "process_date"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.recipe_version_id and self.recipe_version.recipe.tenant_id != self.tenant_id:
            raise ValueError("Resep batch Mixing harus berasal dari tenant yang sama.")
        if not self.batch_number:
            self.batch_number = _next_daily_process_number(
                type(self), field_name="batch_number", prefix="MX",
                tenant_id=self.tenant_id, process_date=self.process_date,
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.batch_number or f"Batch Mixing #{self.pk}"


class MixingBatchMaterial(models.Model):
    batch = models.ForeignKey(MixingBatch, on_delete=models.CASCADE, related_name="materials")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="mixing_batch_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8)
    line_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["batch", "material"], name="uniq_mixing_batch_material")]

    def save(self, *args, **kwargs):
        if self.material.tenant_id != self.batch.tenant_id:
            raise ValueError("Bahan batch Mixing harus berasal dari tenant yang sama.")
        super().save(*args, **kwargs)


class InoculationPreset(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="inoculation_presets")
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="inoculation_presets_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_inoculation_preset_name")]

    def __str__(self):
        return self.name


class InoculationPresetVersion(models.Model):
    preset = models.ForeignKey(InoculationPreset, on_delete=models.CASCADE, related_name="versions")
    version = models.PositiveIntegerField()
    standard_baglog_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="inoculation_preset_versions_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(fields=["preset", "version"], name="uniq_inoculation_preset_version"),
            models.CheckConstraint(condition=models.Q(standard_baglog_count__gt=0), name="inoculation_preset_yield_positive"),
        ]

    def __str__(self):
        return f"{self.preset} v{self.version}"


class InoculationPresetLine(models.Model):
    version = models.ForeignKey(InoculationPresetVersion, on_delete=models.CASCADE, related_name="lines")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="inoculation_preset_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4, validators=[MinValueValidator(0)])

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["version", "material"], name="uniq_inoculation_preset_line_material"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="inoculation_preset_line_quantity_positive"),
        ]

    def save(self, *args, **kwargs):
        if self.version_id:
            self.version = InoculationPresetVersion.objects.select_related("preset").get(pk=self.version_id)
        if self.material_id:
            self.material = Material.objects.select_related("material_use").get(pk=self.material_id)
        material = self.material
        tenant_id = self.version.preset.tenant_id
        if material.tenant_id != tenant_id or not material.is_active:
            raise ValueError("Bahan preset harus aktif dan berasal dari tenant yang sama.")
        if material.kind != Material.Kind.SUPPORT:
            raise ValueError("Preset Inokulasi hanya boleh memakai bahan pendukung.")
        if not material.material_use_id or material.material_use.tenant_id != tenant_id or material.material_use.code not in (MaterialUse.Kind.BAGLOG, MaterialUse.Kind.BOTH):
            raise ValueError("Penggunaan bahan preset harus Baglog atau Keduanya.")
        if not material.production_phases.filter(tenant_id=tenant_id, code=MaterialPhase.Code.INOCULATION).exists():
            raise ValueError("Fase bahan preset harus Inokulasi.")
        super().save(*args, **kwargs)


class BaglogLogging(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_loggings")
    log_number = models.CharField(max_length=32, blank=True, editable=False)
    process_date = models.DateField(default=timezone.localdate)
    mixing_batch = models.OneToOneField(MixingBatch, on_delete=models.PROTECT, related_name="logging_record")
    baglog_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    material_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    machine_overhead = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="baglog_loggings_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-process_date", "-id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "log_number"], name="uniq_tenant_baglog_log_number")]
        indexes = [models.Index(fields=["tenant", "process_date"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.mixing_batch.tenant_id != self.tenant_id:
            raise ValueError("Batch Mixing harus berasal dari tenant yang sama.")
        closed = ProductionOverheadPeriod.objects.filter(
            tenant_id=self.tenant_id,
            period=self.process_date.replace(day=1),
            status=ProductionOverheadPeriod.Status.FINAL,
        ).exists()
        if closed:
            raise ValueError("Bulan Logging ini sudah ditutup; koreksi dilakukan pada bulan berikutnya.")
        if not self.log_number:
            self.log_number = _next_daily_process_number(
                type(self), field_name="log_number", prefix="LG",
                tenant_id=self.tenant_id, process_date=self.process_date,
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.log_number or f"Logging #{self.pk}"


class BaglogLoggingMaterial(models.Model):
    logging = models.ForeignKey(BaglogLogging, on_delete=models.CASCADE, related_name="materials")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="baglog_logging_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8)
    line_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["logging", "material"], name="uniq_logging_material")]

    def save(self, *args, **kwargs):
        if self.material.tenant_id != self.logging.tenant_id:
            raise ValueError("Bahan Logging harus berasal dari tenant yang sama.")
        super().save(*args, **kwargs)


class MachineEnergyRate(models.Model):
    class EnergyType(models.TextChoices):
        ELECTRICITY = "electricity", "Listrik"
        GASOLINE = "gasoline", "Bensin"
        DIESEL = "diesel", "Solar"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="machine_energy_rates")
    energy_type = models.CharField(max_length=16, choices=EnergyType.choices)
    rate_per_unit = models.DecimalField(max_digits=19, decimal_places=4, validators=[MinValueValidator(0)])
    effective_from = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-effective_from", "energy_type", "-id"]
        indexes = [models.Index(fields=["tenant", "energy_type", "effective_from"])]
        constraints = [models.UniqueConstraint(fields=["tenant", "energy_type", "effective_from"], name="uniq_tenant_energy_rate_date")]

    def __str__(self):
        return f"{self.get_energy_type_display()} — {self.rate_per_unit}"


class ProductionMachine(models.Model):
    class Category(models.TextChoices):
        MIXER = "mixer", "Mixer"
        STEAMER = "steamer", "Steamer"
        BAGLOG_PRESS = "baglog_press", "Press Baglog"
        INOCULATION = "inoculation", "Inokulasi"
        AUTOCLAVE = "autoclave", "Autoclave"
        SPRAYER = "sprayer", "Sprayer"

    class PaymentType(models.TextChoices):
        CASH = "cash", "Tunai"
        CREDIT = "credit", "Kredit"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="production_machines")
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices)
    energy_type = models.CharField(max_length=16, choices=MachineEnergyRate.EnergyType.choices, null=True, blank=True)
    motor_power = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, validators=[MinValueValidator(0)])
    motor_power_hp = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, validators=[MinValueValidator(0)])
    motor_efficiency_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("85.00"), null=True, blank=True,
        validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(Decimal("100"))],
    )
    throughput_baglogs_per_hour = models.DecimalField(
        max_digits=15, decimal_places=4, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0.0001"))],
    )
    fuel_rate_liters_per_hour = models.DecimalField(
        max_digits=12, decimal_places=4, null=True, blank=True,
        validators=[MinValueValidator(0)],
    )
    load_factor = models.DecimalField(
        max_digits=5, decimal_places=4, default=Decimal("1.0000"),
        validators=[MinValueValidator(Decimal("0.0001")), MaxValueValidator(Decimal("1"))],
    )
    energy_unit = models.CharField(max_length=8, blank=True)
    standard_consumption = models.DecimalField(max_digits=15, decimal_places=6, null=True, blank=True, validators=[MinValueValidator(0)])
    basis_baglogs = models.PositiveIntegerField(default=100, null=True, blank=True, validators=[MinValueValidator(1)])
    steamer_capacity = models.PositiveIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    acquisition_date = models.DateField(null=True, blank=True)
    payment_type = models.CharField(max_length=10, choices=PaymentType.choices, default=PaymentType.CASH)
    acquisition_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0, validators=[MinValueValidator(0)])
    useful_life_years = models.PositiveSmallIntegerField(null=True, blank=True)
    residual_value = models.DecimalField(max_digits=19, decimal_places=4, default=0, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_production_machine_name")]

    def __str__(self):
        return self.name

    def clean(self):
        if self.acquisition_cost < 0 or self.residual_value < 0:
            raise ValidationError("Harga perolehan dan nilai residu tidak boleh negatif.")
        if self.residual_value > self.acquisition_cost:
            raise ValidationError({"residual_value": "Nilai residu tidak boleh melebihi harga perolehan."})
        if self.acquisition_date and self.acquisition_date > timezone.localdate():
            raise ValidationError({"acquisition_date": "Tanggal perolehan tidak boleh di masa depan."})
        if self.acquisition_date and self.acquisition_date.year < 1900:
            raise ValidationError({"acquisition_date": "Tanggal perolehan tidak boleh sebelum tahun 1900."})
        if self.motor_power_hp is not None and self.motor_power_hp < 0:
            raise ValidationError({"motor_power_hp": "Daya motor tidak boleh negatif."})
        if self.motor_efficiency_percent is not None and not (Decimal("0") < self.motor_efficiency_percent <= Decimal("100")):
            raise ValidationError({"motor_efficiency_percent": "Efisiensi motor harus lebih dari 0 dan maksimal 100%."})
        if self.throughput_baglogs_per_hour is not None and self.throughput_baglogs_per_hour <= 0:
            raise ValidationError({"throughput_baglogs_per_hour": "Throughput harus lebih besar dari nol."})
        if self.fuel_rate_liters_per_hour is not None and self.fuel_rate_liters_per_hour < 0:
            raise ValidationError({"fuel_rate_liters_per_hour": "Laju BBM tidak boleh negatif."})
        if self.load_factor is not None and not (Decimal("0") < self.load_factor <= Decimal("1")):
            raise ValidationError({"load_factor": "Faktor beban harus lebih dari 0 dan maksimal 1."})

    def save(self, *args, **kwargs):
        if self.energy_type == MachineEnergyRate.EnergyType.ELECTRICITY:
            self.energy_unit = "kWh"
        elif self.energy_type in {MachineEnergyRate.EnergyType.GASOLINE, MachineEnergyRate.EnergyType.DIESEL}:
            self.energy_unit = "liter"
        else:
            self.energy_unit = ""
        if self.category != self.Category.STEAMER:
            self.steamer_capacity = None
        elif not self.steamer_capacity or self.steamer_capacity <= 0:
            raise ValueError("Kapasitas Steamer harus lebih besar dari nol.")
        super().save(*args, **kwargs)


class SterilizationRun(models.Model):
    """Run selesai yang menjadi Lot Sterilisasi dan snapshot HPP."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="sterilization_runs")
    run_number = models.CharField(max_length=32, blank=True, editable=False)
    process_date = models.DateField(default=timezone.localdate)
    machine = models.ForeignKey(ProductionMachine, on_delete=models.PROTECT, related_name="sterilization_runs")
    steamer_capacity = models.PositiveIntegerField()
    effective_capacity = models.PositiveIntegerField()
    loaded_count = models.PositiveIntegerField()
    reject_count = models.PositiveIntegerField(default=0)
    good_count = models.PositiveIntegerField()
    input_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    material_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    direct_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    reject_memo = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="sterilization_runs_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-process_date", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "run_number"], name="uniq_tenant_sterilization_run_number"),
            models.CheckConstraint(condition=models.Q(steamer_capacity__gt=0), name="sterilization_capacity_positive"),
            models.CheckConstraint(condition=models.Q(effective_capacity__gt=0), name="sterilization_effective_positive"),
            models.CheckConstraint(condition=models.Q(loaded_count__gt=0), name="sterilization_loaded_positive"),
            models.CheckConstraint(condition=models.Q(reject_count__lte=models.F("loaded_count")), name="sterilization_reject_lte_loaded"),
            models.CheckConstraint(condition=models.Q(good_count=models.F("loaded_count") - models.F("reject_count")), name="sterilization_good_matches_counts"),
        ]
        indexes = [models.Index(fields=["tenant", "process_date"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Run Sterilisasi yang sudah selesai tidak dapat diedit.")
        if self.machine.tenant_id != self.tenant_id:
            raise ValueError("Steamer harus berasal dari tenant yang sama.")
        if self.machine.category != ProductionMachine.Category.STEAMER:
            raise ValueError("Mesin yang dipakai harus berkategori Steamer.")
        if self.loaded_count > self.effective_capacity or self.effective_capacity > self.steamer_capacity:
            raise ValueError("Jumlah muatan tidak boleh melebihi kapasitas efektif atau acuan Steamer.")
        if self.good_count != self.loaded_count - self.reject_count:
            raise ValueError("Jumlah baglog baik tidak sesuai dengan muatan dikurangi reject.")
        if not self.run_number:
            self.run_number = _next_daily_process_number(
                type(self), field_name="run_number", prefix="ST",
                tenant_id=self.tenant_id, process_date=self.process_date,
            )
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Run Sterilisasi yang sudah selesai tidak dapat dihapus.")


class SterilizationRunMaterial(models.Model):
    run = models.ForeignKey(SterilizationRun, on_delete=models.CASCADE, related_name="materials")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="sterilization_run_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8)
    line_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["run", "material"], name="uniq_sterilization_run_material")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Snapshot bahan run Sterilisasi tidak dapat diedit.")
        if self.material.tenant_id != self.run.tenant_id:
            raise ValueError("Bahan Sterilisasi harus berasal dari tenant yang sama.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Snapshot bahan run Sterilisasi tidak dapat dihapus.")


class SterilizationInput(models.Model):
    run = models.ForeignKey(SterilizationRun, on_delete=models.PROTECT, related_name="inputs")
    logging = models.ForeignKey(BaglogLogging, on_delete=models.PROTECT, related_name="sterilization_inputs")
    loaded_count = models.PositiveIntegerField()
    reject_count = models.PositiveIntegerField(default=0)
    good_count = models.PositiveIntegerField()
    source_cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4)
    input_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["run", "logging"], name="uniq_sterilization_run_logging"),
            models.CheckConstraint(condition=models.Q(loaded_count__gt=0), name="sterilization_input_loaded_positive"),
            models.CheckConstraint(condition=models.Q(reject_count__lte=models.F("loaded_count")), name="sterilization_input_reject_lte_loaded"),
            models.CheckConstraint(condition=models.Q(good_count=models.F("loaded_count") - models.F("reject_count")), name="sterilization_input_good_matches_counts"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Alokasi Lot Sterilisasi yang sudah disimpan tidak dapat diedit.")
        if self.logging.tenant_id != self.run.tenant_id:
            raise ValueError("Lot Logging harus berasal dari tenant yang sama.")
        if self.good_count != self.loaded_count - self.reject_count:
            raise ValueError("Jumlah baglog baik pada alokasi tidak sesuai.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Alokasi Lot Sterilisasi tidak dapat dihapus.")


class InoculationRun(models.Model):
    """Run Inokulasi immutable dengan snapshot satu atau lebih lot sumber."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="inoculation_runs")
    run_number = models.CharField(max_length=32, blank=True, editable=False)
    source_run = models.ForeignKey(SterilizationRun, on_delete=models.PROTECT, related_name="inoculation_runs")
    machine = models.ForeignKey(ProductionMachine, null=True, blank=True, on_delete=models.PROTECT, related_name="inoculation_runs")
    process_date = models.DateField(default=timezone.localdate)
    baglog_count = models.PositiveIntegerField()
    reject_count = models.PositiveIntegerField(default=0)
    good_count = models.PositiveIntegerField()
    shared_material_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    machine_overhead = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    reject_memo = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="inoculation_runs_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-process_date", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "run_number"], name="uniq_tenant_inoculation_run_number"),
            models.CheckConstraint(condition=models.Q(baglog_count__gt=0), name="inoculation_run_baglog_positive"),
            models.CheckConstraint(condition=models.Q(reject_count__lt=models.F("baglog_count")), name="inoculation_run_reject_lt_baglogs"),
            models.CheckConstraint(condition=models.Q(good_count=models.F("baglog_count") - models.F("reject_count")), name="inoculation_run_good_matches_counts"),
        ]
        indexes = [models.Index(fields=["tenant", "process_date"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Run Inokulasi yang sudah selesai tidak dapat diedit.")
        if self.source_run.tenant_id != self.tenant_id:
            raise ValueError("Lot Sterilisasi sumber harus berasal dari tenant yang sama.")
        if self.machine_id:
            if self.machine.tenant_id != self.tenant_id:
                raise ValueError("Mesin Inokulasi harus berasal dari tenant yang sama.")
            if self.machine.category != ProductionMachine.Category.INOCULATION:
                raise ValueError("Mesin yang dipilih bukan mesin Inokulasi.")
        if self.good_count != self.baglog_count - self.reject_count or self.good_count <= 0:
            raise ValueError("Jumlah baglog baik Inokulasi tidak sesuai.")
        if not self.run_number:
            self.run_number = _next_daily_process_number(
                type(self), field_name="run_number", prefix="IN",
                tenant_id=self.tenant_id, process_date=self.process_date,
            )
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Run Inokulasi yang sudah selesai tidak dapat dihapus.")


class InoculationRunSource(models.Model):
    """Snapshot lot Sterilisasi dan jumlah yang dipakai dalam satu run."""

    run = models.ForeignKey(InoculationRun, on_delete=models.PROTECT, related_name="sources")
    sterilization_run = models.ForeignKey(SterilizationRun, on_delete=models.PROTECT, related_name="inoculation_sources")
    baglog_count = models.PositiveIntegerField()
    cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4)
    source_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["run", "sterilization_run"], name="uniq_inoculation_source_per_run"),
            models.CheckConstraint(condition=models.Q(baglog_count__gt=0), name="inoculation_source_baglogs_positive"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Snapshot lot sumber Inokulasi tidak dapat diedit.")
        if self.run.tenant_id != self.sterilization_run.tenant_id:
            raise ValueError("Lot Sterilisasi sumber harus berasal dari tenant yang sama.")
        if self.run.source_run_id != self.sterilization_run_id and not self.run.sources.exists():
            # FK legacy tetap merepresentasikan lot utama run baru.
            raise ValueError("Lot sumber pertama harus sama dengan Lot Sterilisasi utama run.")
        if self.cost_per_baglog < 0 or self.source_cost < 0:
            raise ValueError("Biaya snapshot lot sumber tidak boleh negatif.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Snapshot lot sumber Inokulasi tidak dapat dihapus.")


class InoculationAllocation(models.Model):
    run = models.ForeignKey(InoculationRun, on_delete=models.PROTECT, related_name="allocations")
    variety = models.ForeignKey(Variety, on_delete=models.PROTECT, related_name="inoculation_allocations")
    lot_number = models.CharField(max_length=48, blank=True, null=True, editable=False)
    baglog_count = models.PositiveIntegerField()
    reject_count = models.PositiveIntegerField(default=0)
    good_count = models.PositiveIntegerField()
    seed_material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="inoculation_allocations")
    seed_quantity = models.DecimalField(max_digits=15, decimal_places=4)
    seed_unit_cost = models.DecimalField(max_digits=27, decimal_places=8)
    seed_cost = models.DecimalField(max_digits=19, decimal_places=4)
    source_cost = models.DecimalField(max_digits=19, decimal_places=4)
    shared_material_cost = models.DecimalField(max_digits=19, decimal_places=4)
    machine_overhead = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4)
    reject_memo = models.DecimalField(max_digits=19, decimal_places=4)
    cost_per_baglog = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["run", "variety"], name="uniq_inoculation_run_variety"),
            models.UniqueConstraint(fields=["lot_number"], name="uniq_inoculation_allocation_lot_number"),
            models.CheckConstraint(condition=models.Q(baglog_count__gt=0), name="inoculation_allocation_baglogs_positive"),
            models.CheckConstraint(condition=models.Q(reject_count__lt=models.F("baglog_count")), name="inoculation_allocation_reject_lt_baglogs"),
            models.CheckConstraint(condition=models.Q(good_count=models.F("baglog_count") - models.F("reject_count")), name="inoculation_allocation_good_matches_counts"),
            models.CheckConstraint(condition=models.Q(seed_quantity__gt=0), name="inoculation_seed_quantity_positive"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Alokasi Inokulasi yang sudah disimpan tidak dapat diedit.")
        if self.variety.tenant_id != self.run.tenant_id or self.seed_material.tenant_id != self.run.tenant_id:
            raise ValueError("Jenis jamur dan bahan bibit harus berasal dari tenant yang sama.")
        if self.good_count != self.baglog_count - self.reject_count or self.good_count <= 0:
            raise ValueError("Jumlah baglog baik pada alokasi Inokulasi tidak sesuai.")
        seed = Material.objects.select_related("material_use").get(pk=self.seed_material_id)
        if (
            not seed.is_active or seed.kind != Material.Kind.RAW
            or not seed.material_use_id or seed.material_use.tenant_id != self.run.tenant_id
            or seed.material_use.code not in (MaterialUse.Kind.BAGLOG, MaterialUse.Kind.BOTH)
            or not seed.production_phases.filter(tenant_id=self.run.tenant_id, code=MaterialPhase.Code.INOCULATION).exists()
            or (seed.seed_variety_id and seed.seed_variety_id != self.variety_id)
        ):
            raise ValueError("Bahan bibit harus aktif, sesuai fase Inokulasi, dan dipetakan untuk jenis jamur pada tenant yang sama.")
        super().save(*args, **kwargs)
        if not self.lot_number:
            self.lot_number = inoculation_lot_number(
                self.run.tenant_id, self.run.process_date, self.pk,
            )
            type(self).objects.filter(pk=self.pk).update(lot_number=self.lot_number)
            location, _ = BaglogLocation.objects.get_or_create(
                tenant_id=self.run.tenant_id,
                name="Inkubasi — belum ditempatkan",
                defaults={"kind": BaglogLocation.Kind.INCUBATION},
            )
            BaglogRackStockMovement.objects.create(
                allocation=self,
                location=location,
                quantity_delta=self.good_count,
                note="Hasil Inokulasi masuk ke stok inkubasi belum ditempatkan",
            )

    def delete(self, *args, **kwargs):
        raise ValueError("Alokasi Inokulasi tidak dapat dihapus.")


class BaglogLocation(models.Model):
    class Kind(models.TextChoices):
        INCUBATION = "incubation", "Ruang inkubasi"
        KUMBUNG = "kumbung", "Kumbung"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_locations")
    name = models.CharField(max_length=100)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["kind", "name", "id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_baglog_location_name")]

    def __str__(self):
        return self.name


class BaglogRack(models.Model):
    """Rak fisik varietas-agnostik dengan QR permanen pada level rak."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_racks")
    location = models.ForeignKey(BaglogLocation, null=True, blank=True, on_delete=models.PROTECT, related_name="racks")
    name = models.CharField(max_length=80)
    code = models.CharField(max_length=8, blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    qr_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "name"], name="uniq_tenant_baglog_rack_name"),
            models.UniqueConstraint(fields=["tenant", "code"], condition=~models.Q(code=""), name="uniq_tenant_baglog_rack_code"),
        ]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if not self.location_id:
            raise ValueError("Rak harus ditempatkan pada lokasi tenant.")
        if self.location.tenant_id != self.tenant_id:
            raise ValueError("Lokasi rak harus berasal dari tenant yang sama.")
        if not self.code:
            Tenant.objects.select_for_update(of=("self",)).get(pk=self.tenant_id)
            prefix = rack_code_prefix(self.location.kind, self.location.name)
            next_number = next_rack_number(self.tenant_id, prefix, exclude_pk=self.pk)
            if next_number > 999:
                raise ValueError("Nomor rak untuk kombinasi kode ini sudah mencapai batas 999.")
            self.code = f"{prefix}{next_number:03d}"
        elif self.pk:
            old_code = type(self).objects.filter(pk=self.pk).values_list("code", flat=True).first()
            if old_code and self.code != old_code:
                raise ValueError("Kode rak yang sudah diterbitkan tidak dapat diubah.")
        if self.pk and type(self).objects.filter(pk=self.pk).exclude(location_id=self.location_id).exists():
            if BaglogRackStockMovement.objects.filter(rack_id=self.pk).exists():
                raise ValueError("Lokasi rak tidak dapat diubah setelah ada pergerakan stok.")
        if self.pk and self.capacity is not None:
            balance = sum(BaglogRackStockMovement.objects.filter(rack_id=self.pk).values_list("quantity_delta", flat=True))
            if balance > self.capacity:
                raise ValueError("Kapasitas rak tidak boleh lebih kecil dari stok yang sudah ditempatkan.")
        if self.pk and not self.is_active:
            balance = sum(BaglogRackStockMovement.objects.filter(rack_id=self.pk).values_list("quantity_delta", flat=True))
            if balance:
                raise ValueError("Rak yang masih berisi baglog tidak dapat dinonaktifkan.")
        if self.location.kind == BaglogLocation.Kind.KUMBUNG and self.is_active:
            incubation_balance = sum(BaglogRackStockMovement.objects.filter(
                rack_id=self.pk, location__kind=BaglogLocation.Kind.INCUBATION,
            ).values_list("quantity_delta", flat=True)) if self.pk else 0
            if incubation_balance:
                raise ValueError("Rak Kumbung tidak boleh menampung stok fase Inkubasi.")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code or self.name


class BaglogRackStockMovement(models.Model):
    """Ledger append-only stok lot baglog pada lokasi dan rak."""

    allocation = models.ForeignKey(InoculationAllocation, on_delete=models.PROTECT, related_name="rack_movements")
    location = models.ForeignKey(BaglogLocation, null=True, blank=True, on_delete=models.PROTECT, related_name="stock_movements")
    rack = models.ForeignKey(BaglogRack, null=True, blank=True, on_delete=models.PROTECT, related_name="stock_movements")
    quantity_delta = models.IntegerField()
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [models.CheckConstraint(condition=~models.Q(quantity_delta=0), name="baglog_rack_movement_nonzero")]
        indexes = [models.Index(fields=["rack", "allocation"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Mutasi stok baglog tidak dapat diedit.")
        if not self.quantity_delta:
            raise ValueError("Jumlah mutasi stok baglog tidak boleh nol.")
        allocation = InoculationAllocation.objects.select_for_update(of=("self",)).select_related("run").get(pk=self.allocation_id)
        if self.rack_id:
            rack = BaglogRack.objects.select_for_update(of=("self",)).get(pk=self.rack_id)
            if rack.tenant_id != allocation.run.tenant_id:
                raise ValueError("Rak dan lot harus berasal dari tenant yang sama.")
            if self.location_id and self.location_id != rack.location_id:
                raise ValueError("Lokasi mutasi harus sama dengan lokasi rak.")
            self.location_id = rack.location_id
        if self.location_id:
            location = BaglogLocation.objects.select_for_update(of=("self",)).get(pk=self.location_id)
            if location.tenant_id != allocation.run.tenant_id:
                raise ValueError("Lokasi dan lot harus berasal dari tenant yang sama.")
            if location.kind != BaglogLocation.Kind.INCUBATION and location.kind != BaglogLocation.Kind.KUMBUNG:
                raise ValueError("Jenis lokasi baglog tidak valid.")
        if not self.rack_id and self.location_id and self.location.kind == BaglogLocation.Kind.KUMBUNG:
            raise ValueError("Stok di Kumbung harus ditempatkan pada rak.")
        location_balance = sum(
            type(self).objects.filter(allocation=allocation, rack_id=self.rack_id, location_id=self.location_id)
            .values_list("quantity_delta", flat=True)
        )
        if location_balance + self.quantity_delta < 0:
            raise ValueError("Stok lot pada lokasi sumber tidak mencukupi.")
        if self.rack_id and self.quantity_delta > 0:
            rack = BaglogRack.objects.select_for_update(of=("self",)).get(pk=self.rack_id)
            rack_balance = sum(
                type(self).objects.select_for_update(of=("self",)).filter(rack_id=rack.pk).values_list("quantity_delta", flat=True)
            )
            if rack.capacity is not None and rack_balance + self.quantity_delta > rack.capacity:
                raise ValueError(f"Kapasitas rak {rack.code or rack.name} tidak mencukupi.")
        total_balance = sum(
            type(self).objects.filter(allocation=allocation).values_list("quantity_delta", flat=True)
        )
        if total_balance + self.quantity_delta > allocation.good_count:
            raise ValueError("Jumlah stok lot tidak boleh melebihi baglog baik hasil Inokulasi.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Mutasi stok baglog tidak dapat dihapus.")


class BaglogSalePrice(models.Model):
    """Harga jual per baglog yang berlaku untuk tenant atau pelanggan tertentu."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_sale_prices")
    variety = models.ForeignKey(Variety, on_delete=models.PROTECT, related_name="baglog_sale_prices")
    customer = models.ForeignKey(TenantCustomer, null=True, blank=True, on_delete=models.PROTECT, related_name="baglog_sale_prices")
    price_per_baglog = models.DecimalField(max_digits=15, decimal_places=0, validators=[MinValueValidator(0)])
    effective_from = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["effective_from", "id"]
        indexes = [models.Index(fields=["tenant", "variety", "effective_from"])]

    def save(self, *args, **kwargs):
        if self.variety.tenant_id != self.tenant_id:
            raise ValueError("Jenis jamur harus berasal dari tenant yang sama.")
        if self.customer_id and (
            self.customer.tenant_id != self.tenant_id
            or not self.customer.is_buyer or not self.customer.is_active
        ):
            raise ValueError("Pelanggan harga khusus harus merupakan pembeli aktif pada tenant yang sama.")
        if self.pk:
            raise ValueError("Riwayat harga tidak dapat diedit; buat harga baru dengan tanggal berlaku.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Riwayat harga tidak dapat dihapus.")


class BaglogOrder(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Diajukan"
        APPROVED = "approved", "Disetujui"
        PARTIAL = "partial", "Dipenuhi sebagian"
        FULFILLED = "fulfilled", "Dipenuhi"
        REJECTED = "rejected", "Ditolak"
        CANCELLED = "cancelled", "Dibatalkan"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_orders")
    customer = models.ForeignKey(TenantCustomer, on_delete=models.PROTECT, related_name="baglog_orders")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.SUBMITTED)
    order_number = models.CharField(max_length=32, blank=True, editable=False)
    order_date = models.DateField(default=timezone.localdate)
    note = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="baglog_orders_created")
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="baglog_orders_confirmed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-order_date", "-id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "order_number"], name="uniq_tenant_baglog_order_number")]
        indexes = [models.Index(fields=["tenant", "status", "order_date"])]

    def save(self, *args, **kwargs):
        if self.customer.tenant_id != self.tenant_id or not self.customer.is_buyer or not self.customer.is_active:
            raise ValueError("Pelanggan pembeli harus aktif dan berasal dari tenant yang sama.")
        if not self.order_number:
            Tenant.objects.select_for_update(of=("self",)).get(pk=self.tenant_id)
            day = self.order_date
            count_today = type(self).objects.filter(tenant_id=self.tenant_id, order_date=day).count()
            self.order_number = f"PB-{self.tenant_id}-{day:%y%m%d}-{count_today + 1:04d}"
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Pesanan baglog tidak dapat dihapus.")


class BaglogOrderLine(models.Model):
    order = models.ForeignKey(BaglogOrder, on_delete=models.PROTECT, related_name="lines")
    variety = models.ForeignKey(Variety, on_delete=models.PROTECT, related_name="baglog_order_lines")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=15, decimal_places=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gt=0), name="baglog_order_line_quantity_positive")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Baris pesanan tidak dapat diedit.")
        if self.variety.tenant_id != self.order.tenant_id:
            raise ValueError("Jenis jamur harus berasal dari tenant yang sama dengan pesanan.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Baris pesanan tidak dapat dihapus.")


class BaglogReservation(models.Model):
    """Alokasi stok rak untuk pesanan; saldo reservasi diturunkan dari ledger."""

    order_line = models.ForeignKey(BaglogOrderLine, on_delete=models.PROTECT, related_name="reservations")
    allocation = models.ForeignKey(InoculationAllocation, on_delete=models.PROTECT, related_name="sales_reservations")
    rack = models.ForeignKey(BaglogRack, on_delete=models.PROTECT, related_name="sales_reservations")
    quantity = models.PositiveIntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gt=0), name="baglog_reservation_quantity_positive")]
        indexes = [models.Index(fields=["allocation", "rack"])]

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Reservasi stok baglog tidak dapat diedit.")
        order = BaglogOrder.objects.select_related("tenant").get(pk=self.order_line.order_id)
        Tenant.objects.select_for_update(of=("self",)).get(pk=order.tenant_id)
        allocation = InoculationAllocation.objects.select_for_update(of=("self",)).select_related("run", "variety").get(pk=self.allocation_id)
        rack = BaglogRack.objects.select_for_update(of=("self",)).select_related("location").get(pk=self.rack_id)
        if order.tenant_id != allocation.run.tenant_id or rack.tenant_id != order.tenant_id:
            raise ValueError("Pesanan, lot, dan rak harus berasal dari tenant yang sama.")
        if allocation.variety_id != self.order_line.variety_id or rack.location.kind != BaglogLocation.Kind.KUMBUNG:
            raise ValueError("Reservasi harus memakai lot dengan jenis yang diminta pada rak Kumbung.")
        from .domain.baglog_racks import baglog_readiness
        if baglog_readiness(allocation)["readiness_status"] != "ready":
            raise ValueError("Hanya baglog yang diperkirakan siap di Kumbung dapat dicadangkan.")
        physical = sum(BaglogRackStockMovement.objects.filter(
            allocation=allocation, rack=rack,
        ).values_list("quantity_delta", flat=True))
        reserved = sum(BaglogReservationMovement.objects.filter(
            reservation__allocation=allocation, reservation__rack=rack,
        ).values_list("quantity_delta", flat=True))
        if physical - reserved < self.quantity:
            raise ValueError("Stok Kumbung yang belum dicadangkan tidak mencukupi.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Reservasi stok baglog tidak dapat dihapus.")


class BaglogReservationMovement(models.Model):
    """Ledger append-only reservasi, pemenuhan, dan pelepasan alokasi rak."""

    reservation = models.ForeignKey(BaglogReservation, on_delete=models.PROTECT, related_name="movements")
    quantity_delta = models.IntegerField()
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [models.CheckConstraint(condition=~models.Q(quantity_delta=0), name="baglog_reservation_movement_nonzero")]
        indexes = [models.Index(fields=["reservation", "created_at"])]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Mutasi reservasi tidak dapat diedit.")
        reservation = BaglogReservation.objects.select_for_update(of=("self",)).select_related("order_line__order").get(pk=self.reservation_id)
        if not self.quantity_delta:
            raise ValueError("Jumlah mutasi reservasi tidak boleh nol.")
        balance = sum(type(self).objects.filter(reservation=reservation).values_list("quantity_delta", flat=True))
        if balance + self.quantity_delta < 0:
            raise ValueError("Jumlah reservasi yang dilepas melebihi saldo pesanan.")
        if balance + self.quantity_delta > reservation.quantity:
            raise ValueError("Saldo reservasi tidak boleh melebihi jumlah awal.")
        line = BaglogOrderLine.objects.select_for_update(of=("self",)).get(pk=reservation.order_line_id)
        order_reserved = sum(BaglogReservationMovement.objects.filter(
            reservation__order_line=line,
        ).values_list("quantity_delta", flat=True))
        fulfilled = sum(BaglogInvoiceLine.objects.filter(order_line=line).values_list("quantity", flat=True))
        if order_reserved + self.quantity_delta > line.quantity - fulfilled:
            raise ValueError("Total reservasi tidak boleh melebihi sisa pesanan.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Mutasi reservasi tidak dapat dihapus.")


class BaglogInvoice(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_invoices")
    order = models.ForeignKey(BaglogOrder, on_delete=models.PROTECT, related_name="invoices")
    invoice_number = models.CharField(max_length=36, unique=True, editable=False)
    invoice_date = models.DateField(default=timezone.localdate)
    total = models.DecimalField(max_digits=19, decimal_places=0, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]

    def save(self, *args, **kwargs):
        if self.order.tenant_id != self.tenant_id:
            raise ValueError("Pesanan invoice harus berasal dari tenant yang sama.")
        if self.pk:
            raise ValueError("Tagihan yang sudah dibuat tidak dapat diedit.")
        Tenant.objects.select_for_update(of=("self",)).get(pk=self.tenant_id)
        if not self.invoice_number:
            self.invoice_number = f"INV-BG-{self.tenant_id}-{self.invoice_date:%y%m%d}-{(type(self).objects.filter(tenant_id=self.tenant_id, invoice_date=self.invoice_date).count() + 1):04d}"
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Tagihan baglog tidak dapat dihapus.")


class BaglogInvoiceLine(models.Model):
    class CostStatus(models.TextChoices):
        UNSET = "unset", "Belum dihitung"
        PROVISIONAL = "provisional", "Provisional"
        FINAL = "final", "Final"

    invoice = models.ForeignKey(BaglogInvoice, on_delete=models.PROTECT, related_name="lines")
    order_line = models.ForeignKey(BaglogOrderLine, on_delete=models.PROTECT, related_name="invoice_lines")
    allocation = models.ForeignKey(InoculationAllocation, on_delete=models.PROTECT, related_name="sales_invoice_lines")
    rack = models.ForeignKey(BaglogRack, on_delete=models.PROTECT, related_name="sales_invoice_lines")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=15, decimal_places=0)
    line_total = models.DecimalField(max_digits=19, decimal_places=0)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    cost_total = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    cost_status = models.CharField(
        max_length=12, choices=CostStatus.choices, default=CostStatus.UNSET,
    )
    cost_finalized_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gt=0), name="baglog_invoice_line_quantity_positive")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Baris tagihan tidak dapat diedit.")
        if self.order_line.order_id != self.invoice.order_id or self.allocation.variety_id != self.order_line.variety_id:
            raise ValueError("Baris tagihan tidak sesuai dengan pesanan.")
        if self.rack.tenant_id != self.invoice.tenant_id or self.allocation.run.tenant_id != self.invoice.tenant_id:
            raise ValueError("Lot dan rak harus berasal dari tenant yang sama.")
        if self.unit_price != self.order_line.unit_price or self.line_total != self.unit_price * self.quantity:
            raise ValueError("Harga dan total baris tagihan harus sesuai snapshot pesanan.")
        expected_cost = (self.unit_cost * Decimal(self.quantity)).quantize(
            Decimal("0.0001"), rounding=ROUND_HALF_UP,
        )
        if self.cost_total != expected_cost:
            raise ValueError("Total HPP baris tagihan harus sesuai biaya per baglog.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Baris tagihan tidak dapat dihapus.")


class BaglogLateCost(models.Model):
    """Penyesuaian HPP setelah tagihan terbit; tidak mengubah snapshot awal."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="baglog_late_costs")
    invoice_line = models.ForeignKey(BaglogInvoiceLine, on_delete=models.PROTECT, related_name="late_costs")
    overhead_period = models.ForeignKey(
        "ProductionOverheadPeriod", null=True, blank=True, on_delete=models.PROTECT,
        related_name="baglog_late_costs",
    )
    amount = models.DecimalField(max_digits=19, decimal_places=4)
    unit_cost_before = models.DecimalField(max_digits=27, decimal_places=8)
    unit_cost_after = models.DecimalField(max_digits=27, decimal_places=8)
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        constraints = [
            models.CheckConstraint(condition=~models.Q(amount=0), name="baglog_late_cost_nonzero"),
        ]
        indexes = [models.Index(fields=["tenant", "overhead_period"])]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Penyesuaian HPP tidak dapat diedit.")
        if self.invoice_line.invoice.tenant_id != self.tenant_id:
            raise ValueError("Baris tagihan harus berasal dari tenant yang sama.")
        if self.overhead_period_id and self.overhead_period.tenant_id != self.tenant_id:
            raise ValueError("Periode overhead harus berasal dari tenant yang sama.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Penyesuaian HPP tidak dapat dihapus.")


class BaglogPayment(models.Model):
    invoice = models.ForeignKey(BaglogInvoice, on_delete=models.PROTECT, related_name="payments")
    payment_date = models.DateField(default=timezone.localdate)
    amount = models.DecimalField(max_digits=19, decimal_places=0, validators=[MinValueValidator(0)])
    reference = models.CharField(max_length=100, blank=True)
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["payment_date", "id"]
        constraints = [models.CheckConstraint(condition=models.Q(amount__gt=0), name="baglog_payment_amount_positive")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Pembayaran yang sudah dicatat tidak dapat diedit.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Pembayaran tidak dapat dihapus; koreksi pembayaran belum tersedia.")


class InoculationRunMaterial(models.Model):
    run = models.ForeignKey(InoculationRun, on_delete=models.PROTECT, related_name="materials")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="inoculation_run_materials")
    quantity = models.DecimalField(max_digits=15, decimal_places=4)
    unit_cost = models.DecimalField(max_digits=27, decimal_places=8)
    line_cost = models.DecimalField(max_digits=19, decimal_places=4)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["run", "material"], name="uniq_inoculation_run_material")]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Snapshot bahan run Inokulasi tidak dapat diedit.")
        if self.material.tenant_id != self.run.tenant_id:
            raise ValueError("Bahan pendukung harus berasal dari tenant yang sama.")
        material = Material.objects.select_related("material_use").get(pk=self.material_id)
        if (
            not material.is_active or material.kind != Material.Kind.SUPPORT
            or not material.material_use_id or material.material_use.tenant_id != self.run.tenant_id
            or material.material_use.code not in (MaterialUse.Kind.BAGLOG, MaterialUse.Kind.BOTH)
            or not material.production_phases.filter(tenant_id=self.run.tenant_id, code=MaterialPhase.Code.INOCULATION).exists()
        ):
            raise ValueError("Bahan pendukung harus aktif dan sesuai fase Inokulasi tenant ini.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Snapshot bahan run Inokulasi tidak dapat dihapus.")


class MaterialPurchase(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        RECEIVED = "received", "Diterima"

    class PaymentType(models.TextChoices):
        CASH = "cash", "Tunai"
        CREDIT = "credit", "Kredit"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="material_purchases")
    supplier = models.ForeignKey(TenantCustomer, null=True, blank=True, on_delete=models.PROTECT, related_name="material_purchases")
    payment_type = models.CharField(max_length=10, choices=PaymentType.choices, default=PaymentType.CASH)
    reference = models.CharField(max_length=80, blank=True, null=True)
    purchase_date = models.DateField(default=timezone.localdate)
    received_date = models.DateField(null=True, blank=True)
    extra_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0, validators=[MinValueValidator(0)])
    note = models.CharField(max_length=240, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="material_purchases_created")
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="material_purchases_received")
    created_at = models.DateTimeField(auto_now_add=True)
    received_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-received_date", "-id"]
        constraints = [models.UniqueConstraint(fields=["tenant", "reference"], name="uniq_tenant_purchase_reference")]
        indexes = [models.Index(fields=["tenant", "status", "received_date"])]

    def __str__(self):
        return self.reference or f"Pembelian #{self.pk}"

    def clean(self):
        if self.supplier_id:
            supplier = self.supplier
            if supplier.tenant_id != self.tenant_id:
                raise ValueError("Pemasok pembelian harus berasal dari tenant yang sama.")
            if not supplier.is_supplier or not supplier.is_active:
                raise ValueError("Pemasok pembelian harus berstatus pemasok aktif.")

    def save(self, *args, **kwargs):
        if self.supplier_id and self.supplier.tenant_id != self.tenant_id:
            raise ValueError("Pemasok pembelian harus berasal dari tenant yang sama.")
        if self.supplier_id and not self.supplier.is_supplier:
            raise ValueError("Customer ini belum ditandai sebagai pemasok.")
        if self.pk:
            previous = MaterialPurchase.objects.get(pk=self.pk)
            if previous.status == self.Status.RECEIVED:
                raise ValueError("Pembelian yang sudah diterima tidak dapat diubah.")
            if previous.status != self.status and self.status == self.Status.RECEIVED:
                raise ValueError("Status diterima hanya dapat ditetapkan melalui layanan penerimaan stok.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.status == self.Status.RECEIVED:
            raise ValueError("Pembelian yang sudah diterima tidak dapat dihapus.")
        return super().delete(*args, **kwargs)


class MaterialPurchaseLine(models.Model):
    purchase = models.ForeignKey(MaterialPurchase, on_delete=models.PROTECT, related_name="lines")
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="purchase_lines")
    quantity = models.DecimalField(max_digits=15, decimal_places=4, validators=[MinValueValidator(0)])
    unit_cost = models.DecimalField(max_digits=19, decimal_places=4, validators=[MinValueValidator(0)])
    line_subtotal = models.DecimalField(max_digits=34, decimal_places=8, default=0)
    allocated_extra_cost = models.DecimalField(max_digits=19, decimal_places=8, default=0)
    effective_unit_cost = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="purchase_line_quantity_positive"),
            models.CheckConstraint(condition=models.Q(unit_cost__gte=0), name="purchase_line_unit_cost_nonnegative"),
        ]

    def save(self, *args, **kwargs):
        if self.material.tenant_id != self.purchase.tenant_id:
            raise ValueError("Material pembelian harus berasal dari tenant yang sama.")
        if self.purchase.status == MaterialPurchase.Status.RECEIVED:
            raise ValueError("Baris pembelian yang sudah diterima tidak dapat diubah.")
        if self.pk:
            previous = MaterialPurchaseLine.objects.select_related("purchase").get(pk=self.pk)
            if previous.purchase.status == MaterialPurchase.Status.RECEIVED:
                raise ValueError("Baris pembelian yang sudah diterima tidak dapat diubah.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.purchase.status == MaterialPurchase.Status.RECEIVED:
            raise ValueError("Baris pembelian yang sudah diterima tidak dapat dihapus.")
        return super().delete(*args, **kwargs)


class MaterialPurchasePayment(models.Model):
    """Pelunasan utang pembelian bahan secara tunai.

    Hanya berlaku untuk pembelian ``kredit`` yang sudah diterima. Pembayaran
    sebagian diperbolehkan; baris ini append-only agar jejak audit utang utuh
    dan nilai total pembayaran selalu dapat direkonstruksi.
    """

    purchase = models.ForeignKey(MaterialPurchase, on_delete=models.PROTECT, related_name="payments")
    payment_date = models.DateField(default=timezone.localdate)
    amount = models.DecimalField(max_digits=19, decimal_places=2, validators=[MinValueValidator(0)])
    reference = models.CharField(max_length=80, blank=True)
    note = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="material_purchase_payments_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["payment_date", "id"]
        constraints = [
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="purchase_payment_amount_positive"),
        ]

    def __str__(self):
        return f"Pembayaran {self.purchase_id} · {self.amount}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Pembayaran pembelian yang sudah dicatat tidak dapat diedit.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Pembayaran pembelian tidak dapat dihapus; koreksi pembayaran belum tersedia.")


class ProductionOverheadPeriod(models.Model):
    """Wadah biaya overhead produksi untuk satu bulan.

    Periode dibuat otomatis saat item pertama disimpan. Status ``final``
    disiapkan untuk alur tutup bulan; selama masih ``draft`` item boleh diubah.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Draf"
        FINAL = "final", "Final"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="production_overhead_periods")
    period = models.DateField(help_text="Selalu tanggal 1 bulan terkait.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    baglog_count = models.PositiveIntegerField(default=0)
    total_cost = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    rate_per_baglog = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    provisional_rate_per_baglog = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    provisional_total = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    true_up_total = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="production_overhead_periods_created")
    finalized_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="production_overhead_periods_finalized")
    finalized_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-period"]
        constraints = [models.UniqueConstraint(fields=["tenant", "period"], name="uniq_tenant_overhead_period")]
        indexes = [models.Index(fields=["tenant", "status", "period"])]

    def __str__(self):
        return f"Overhead {self.period:%m/%Y} — {self.get_status_display()}"

    def save(self, *args, **kwargs):
        if self.period and self.period.day != 1:
            self.period = self.period.replace(day=1)
        if self.pk:
            previous = ProductionOverheadPeriod.objects.filter(pk=self.pk).values_list("status", flat=True).first()
            if previous == self.Status.FINAL and self.status != self.Status.FINAL:
                raise ValueError("Periode overhead yang sudah final tidak dapat dibuka kembali.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.status == self.Status.FINAL:
            raise ValueError("Periode overhead yang sudah final tidak dapat dihapus.")
        return super().delete(*args, **kwargs)


class ProductionOverheadItem(models.Model):
    """Satu baris biaya overhead produksi pada bulan tertentu."""

    class Category(models.TextChoices):
        RENT = "rent", "Sewa"
        UTILITIES = "utilities", "Listrik, air & internet"
        DEPRECIATION = "depreciation", "Penyusutan"
        LABOR = "labor", "Tenaga kerja produksi"
        ADMIN = "admin", "Administrasi"
        OTHER = "other", "Lain-lain"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="production_overhead_items")
    period = models.ForeignKey(ProductionOverheadPeriod, on_delete=models.CASCADE, related_name="items")
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.CharField(max_length=180)
    amount = models.DecimalField(max_digits=19, decimal_places=4, validators=[MinValueValidator(Decimal("0.01"))])
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="production_overhead_items_created")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "id"]
        indexes = [models.Index(fields=["tenant", "period"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="overhead_item_amount_positive"),
        ]

    def __str__(self):
        return f"{self.get_category_display()} — {self.amount}"

    def save(self, *args, **kwargs):
        if self.period.tenant_id != self.tenant_id:
            raise ValueError("Periode overhead harus berasal dari tenant yang sama.")
        if self.period.status == ProductionOverheadPeriod.Status.FINAL:
            raise ValueError("Overhead pada periode final tidak dapat diubah.")
        if self.pk:
            previous = ProductionOverheadItem.objects.select_related("period").get(pk=self.pk)
            if previous.period.status == ProductionOverheadPeriod.Status.FINAL:
                raise ValueError("Overhead pada periode final tidak dapat diubah.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.period.status == ProductionOverheadPeriod.Status.FINAL:
            raise ValueError("Overhead pada periode final tidak dapat dihapus.")
        return super().delete(*args, **kwargs)


class ProductionOverheadAllocation(models.Model):
    """Snapshot alokasi pool overhead ke satu catatan Logging."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="production_overhead_allocations")
    period = models.ForeignKey(ProductionOverheadPeriod, on_delete=models.PROTECT, related_name="allocations")
    logging = models.OneToOneField(BaglogLogging, on_delete=models.PROTECT, related_name="overhead_allocation")
    baglog_count = models.PositiveIntegerField()
    rate_per_baglog = models.DecimalField(max_digits=27, decimal_places=8)
    amount = models.DecimalField(max_digits=19, decimal_places=4)
    provisional_rate_per_baglog = models.DecimalField(max_digits=27, decimal_places=8, default=0)
    provisional_amount = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    true_up_amount = models.DecimalField(max_digits=19, decimal_places=4, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="production_overhead_allocations_created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["logging__process_date", "logging_id"]
        indexes = [models.Index(fields=["tenant", "period"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(baglog_count__gt=0), name="overhead_allocation_baglogs_positive"),
            models.CheckConstraint(condition=models.Q(rate_per_baglog__gte=0), name="overhead_allocation_rate_nonnegative"),
            models.CheckConstraint(condition=models.Q(amount__gte=0), name="overhead_allocation_amount_nonnegative"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Alokasi overhead yang sudah disimpan tidak dapat diedit.")
        if self.tenant_id != self.period.tenant_id or self.tenant_id != self.logging.tenant_id:
            raise ValueError("Periode dan Logging harus berasal dari tenant yang sama.")
        if self.period.status != ProductionOverheadPeriod.Status.FINAL:
            raise ValueError("Alokasi hanya boleh dibuat untuk periode final.")
        if self.logging.process_date.replace(day=1) != self.period.period:
            raise ValueError("Logging harus berada pada bulan periode overhead.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Alokasi overhead tidak dapat dihapus.")
