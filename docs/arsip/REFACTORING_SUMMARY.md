# REFORMATING CODEBASE - RINGKASAN PERUBAHAN

Tanggal: 11 November 2026
Proyek: shroomery-main (Aplikasi Budidaya Jamur MP Mushroom)
Versi: 1.0

## 1. RINGKASAN UMUM

Codebase telah direfastruktur dari struktur monolitik menjadi struktur modular per fitur untuk mempermudah pemeliharaan dan pengembangan.

### Struktur Sebelum (Monolitik)
| File | Ukuran | Masalah |
|------|--------|---------|
| `produksi/models.py` | 1,337+ baris | Semua model dalam satu file |
| `produksi/views.py` | 3,198+ baris | Semua view dalam satu file |
| `produksi/forms.py` | 1,222+ baris | Semua form dalam satu file |
| `produksi/urls.py` | 231 baris | Semua URL routing dalam satu file |
| `templates/` | Flat | Semua template tanpa grouping |

### Struktur Sesudah (Modular per Fitur)
```
produksi/
├── models/              (21 file)
├── views/               (16 file)
├── forms/               (14 file)
├── urls/                (13 file)
├── services/            (Sudah modular)
└── templatetags/        (Sudah modular)
```

Catatan status: kerangka paket/langganan dan registry menu sudah tersedia sekarang di `produksi/access.py` dan `produksi/navigation.py`. Komposisi paket diputuskan pemilik pada 2026-11-12: modul inti (selalu aktif) produksi, persediaan, dan pengaturan; Basic = inti + penjualan; Pro = Basic + keuangan + hr + bibit; Premium = semua modul termasuk portal. `Module`/`Plan` tetap katalog per tenant, dan tenant tanpa langganan aktif diperlakukan sebagai Basic. Katalog standar dibuat otomatis saat tenant mendaftar; `python manage.py seed_plans` tersedia untuk tenant lama. Form "Tambah paket" di konsol langganan menyimpan `PlanModule` (pilihan manual atau preset Basic/Pro/Premium). Akses diturunkan dari `PlanModule` di `produksi/models/subscription.py` (hanya `Module`, `Plan`, `PlanModule`, dan `Subscription` — tidak ada `ModuleAccess`).

## 2. STRUKTUR MODELS (`produksi/models/`)

| File | Model |
|------|-------|
| `base.py` | Tenant, User, TenantModel, tenant_logo_path |
| `lots.py` | Lot, LotMaterial, LotMovement, Location |
| `materials.py` | Material, MaterialMovement, Supplier, MaterialPurchase, MaterialPurchaseLine |
| `machines.py` | Machine, MachineRate, MachineUsage, MachineEnergyBill, MachineEnergyReconciliation, MachineUsageAdjustment |
| `overheads.py` | GeneralOverheadMonth, GeneralOverheadLine, LotOverheadAllocation, MachineDepreciation |
| `sterilization.py` | SterilizationRun, SterilizationInput |
| `inoculation.py` | InoculationRun, InoculationBatch, IncubationRecord |
| `recipes.py` | Recipe, RecipeVersion, RecipeLine |
| `varieties.py` | Variety |
| `seeds.py` | SeedLot, SeedMovement, SeedProductionRun, SeedProductionMaterial |
| `buyers.py` | Buyer, CustomerAccess, CustomerPrice |
| `harvests.py` | Harvest |
| `sales.py` | Sale, SaleLine |
| `orders.py` | Order, OrderLine |
| `invoices.py` | Invoice, InvoiceLine |
| `payments.py` | Payment |
| `roles.py` | UserRole, RolePermission (M6) |
| `audit_log.py` | AuditLog (M6) |
| `subscription.py` | Module, Plan, PlanModule, Subscription (M6) |
| `production_phase.py` | ProductionPhase (Fase produksi per tenant) |

## 3. STRUKTUR VIEWS (`produksi/views/`)

| File | View |
|------|------|
| `base.py` | tenant_required, tenant_admin_required, validation_message, render_error |
| `core.py` | home, dashboard, fitur, cara_kerja, tentang, TenantLoginView, register |
| `materials.py` | materials, material_import_preview, material_import_confirm, material_import_template, material_import_cancel |
| `purchases.py` | purchases, purchase_post |
| `seeds.py` | seeds, seed_f0_create, seed_f1_create, seed_f2_purchase_create, seed_f2_production_create, seed_detail |
| `buyers.py` | buyers, buyer_create, buyer_toggle |
| `harvests.py` | harvests, harvest_create |
| `sales.py` | sales, sale_create, sale_add_line, sale_post |
| `orders.py` | orders, order_create, order_add_line, order_approve, order_reject |
| `customer_accesses.py` | customer_accesses, customer_access_create, customer_access_revoke |
| `customer_prices.py` | customer_prices, customer_price_create |
| `invoices.py` | invoices, invoice_create, invoice_add_line, invoice_post |
| `payments.py` | payments, payment_create |
| `profit_loss.py` | profit_loss |
| `lots.py` | lots, lot_detail, lot_machine_usage, sterilization, sterilization_create, inoculation, lot_movements_view, lot_transfer_create, lot_loss_create, lot_opname_create |
| `multi_tenant/` | M6 fitur multi-tenant |
| `multi_tenant/roles.py` | user_roles, user_role_create, user_role_update, user_role_delete |
| `multi_tenant/audit_log.py` | audit_log_list |
| `multi_tenant/subscription.py` | subscription_list, plan_create, module_create, subscription_create, subscription_cancel |
| `multi_tenant/platform_admin.py` | platform_admin_dashboard, tenant_approve, tenant_reject, tenant_suspend |
| `settings/__init__.py` | Re-export semua view settings |
| `settings/__init__.py` | settings_overview, settings_general |
| `settings/locations.py` | settings_locations, location_create, location_update, location_toggle |
| `settings/varieties.py` | settings_varieties, variety_create, variety_update |
| `settings/recipes.py` | settings_recipes, recipe_create, recipe_version_create |
| `settings/machines.py` | settings_machines, machine_create, machine_update, machine_rate_create, machine_usage |
| `settings/overhead.py` | settings_overhead, settings_overhead_period, overhead_period_create, overhead_line_create, overhead_line_delete, overhead_provisional, overhead_close |
| `settings/energy.py` | energy_bills, energy_bill_reconcile, energy_bill_delete |
| `settings/production_phases.py` | production_phases, production_phase_create, production_phase_update, production_phase_delete |

## 4. STRUKTUR FORMS (`produksi/forms/`)

| File | Form |
|------|------|
| `base.py` | StyledMixin, INPUT_CLASS, BULAN_OVERHEAD, STATUS_MESSAGES, BoundedImageField |
| `lots.py` | LotForm, SterilizationForm, InoculationForm, LotTransferForm, LotLossForm, LotOpnameForm, MachineUsageForm |
| `materials.py` | MaterialForm |
| `purchases.py` | PurchaseHeaderForm |
| `seeds.py` | SeedF0Form, SeedF1Form, SeedF2PurchaseForm, SeedF2ProductionForm |
| `buyers.py` | BuyerForm |
| `harvests.py` | HarvestForm |
| `sales.py` | SaleHeaderForm, SaleLineForm |
| `orders.py` | OrderHeaderForm, OrderLineForm |
| `customer_accesses.py` | CustomerAccessForm |
| `customer_prices.py` | CustomerPriceForm |
| `invoices.py` | InvoiceForm, InvoiceLineForm |
| `payments.py` | PaymentForm |
| `multi_tenant/` | M6 fitur multi-tenant |
| `multi_tenant/roles.py` | UserRoleForm |
| `multi_tenant/subscription.py` | PlanForm, ModuleForm, SubscriptionForm |
| `settings/` | Pengaturan tenant |
| `settings/locations.py` | LocationForm |
| `settings/varieties.py` | VarietyForm |
| `settings/recipes.py` | RecipeForm, RecipeVersionForm |
| `settings/machines.py` | MachineForm, MachineRateForm |
| `settings/overhead.py` | OverheadPeriodForm, OverheadLineForm, OverheadProvisionalForm |
| `settings/energy.py` | EnergyBillForm |
| `settings/general.py` | TenantGeneralSettingsForm, TenantLoginForm, RegisterForm |

## 5. STRUKTUR URLS (`produksi/urls/`)

| File | Routing |
|------|---------|
| `__init__.py` | URL utama + include semua sub-modul |
| `core.py` | Halaman publik, auth, dashboard |
| `materials.py` | Bahan baku |
| `purchases.py` | Pembelian |
| `seeds.py` | Bibit |
| `buyers.py` | Pembeli |
| `harvests.py` | Panen |
| `sales.py` | Penjualan |
| `orders.py` | Pesanan |
| `customer_accesses.py` | Akses portal pelanggan |
| `customer_prices.py` | Harga pelanggan |
| `invoices.py` | Invoice |
| `payments.py` | Pembayaran |
| `profit_loss.py` | Laba/rugi |
| `lots.py` | Lot produksi |
| `multi_tenant/` | M6 fitur multi-tenant |
| `settings/` | Pengaturan tenant |
| `settings/locations.py` | Lokasi |
| `settings/varieties.py` | Varietas |
| `settings/recipes.py` | Resep |
| `settings/machines.py` | Mesin |
| `settings/overhead.py` | Overhead |
| `settings/energy.py` | Energi |
| `settings/general.py` | Umum |
| `settings/production_phases.py` | Fase produksi |

## 6. STRUKTUR TEMPLATES

```
templates/
├── base.html              (Template base - di root)
├── core/                  - Halaman publik, auth, dashboard
│   ├── landing.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── fitur.html
│   ├── cara_kerja.html
│   └── tentang.html
├── lots/                  - Lot produksi
│   ├── list.html
│   ├── detail.html
│   ├── sterilization.html
│   ├── inoculation.html
│   └── movements.html
├── materials/             - Bahan baku
│   └── list.html
├── seeds/                 - Bibit
│   ├── list.html
│   └── detail.html
├── buyers/                - Pembeli
│   └── list.html
├── harvests/              - Panen
│   └── list.html
├── sales/                 - Penjualan
│   └── list.html
├── orders/                - Pesanan
│   └── list.html
├── invoices/              - Invoice
│   └── list.html
├── payments/              - Pembayaran
│   └── list.html
├── customer_accesses/     - Akses portal pelanggan
│   └── list.html
├── customer_prices/       - Harga pelanggan
│   └── list.html
├── profit_loss/           - Laba/rugi
│   └── list.html
├── settings/              - Pengaturan tenant
│   ├── index.html         - Overview pengaturan
│   ├── general.html       - Pengaturan umum
│   ├── locations.html     - Lokasi
│   ├── machines.html      - Mesin
│   ├── machine_usage.html - Pemakaian mesin
│   ├── recipes.html       - Resep
│   ├── varieties.html     - Varietas
│   ├── overhead.html      - Overhead bulanan
│   ├── overhead_period.html - Periode overhead
│   ├── energy_bills.html  - Tagihan energi
│   ├── buyers.html        - Pembeli
│   ├── customer_accesses.html - Akses portal
│   └── production_phases/list.html - Fase produksi
├── partials/              - Template partial (tidak berubah)
│   ├── actions/
│   ├── forms/
│   ├── ui/
│   ├── nav_auth.html
│   ├── nav_guest.html
│   └── ...
```

## 7. FITUR BARU: Fase Produksi per Tenant

### Model: `produksi/models/production_phase.py`
```python
class ProductionPhase(TenantModel):
    name = models.CharField(max_length=50)       # Nama fase
    code = models.CharField(max_length=30)       # Kode fase (mis. mixing, sterilization)
    color = models.CharField(max_length=20, default="#2563eb")  # Warna untuk tampilan
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0) # Urutan tampilan
```

### Model Material Diperbarui:
- `material.production_phase` diubah dari `CharField` → `ForeignKey(ProductionPhase)`
- Setiap tenant memiliki fase produksi sendiri (multi-tenant)

### View: `produksi/views/settings/production_phases.py`
- `production_phases` - Daftar fase produksi
- `production_phase_create` - Tambah fase baru
- `production_phase_update` - Ubah fase
- `production_phase_delete` - Hapus fase (tidak bisa jika masih digunakan oleh material)

### Template: `templates/settings/production_phases/list.html`
- Tabel daftar fase produksi dengan warna
- Form tambah fase produksi (modal)
- Tombol edit/hapus per fase

### Form: `produksi/forms/materials.py`
- `MaterialForm.production_phase` sekarang `ModelChoiceField` yang di-filter per tenant
- Hanya menampilkan fase produksi yang aktif untuk tenant tersebut

### URL: `produksi/urls/settings/production_phases.py`
```
settings/production-phases/          → production_phases
settings/production-phases/create/   → production_phase_create
settings/production-phases/<pk>/update/ → production_phase_update
settings/production-phases/<pk>/delete/ → production_phase_delete
```

## 8. FILE YANG DIPINDAH / DIHAPUS

| File/File yang Dihapus | Alasan | Lokasi Baru |
|------------------------|--------|-------------|
| `produksi/models.py` | Diganti paket modular | `produksi/models/` |
| `produksi/forms.py` | Diganti paket modular | `produksi/forms/` |
| `produksi/views.py` | Diganti paket modular | `produksi/views/` |
| `produksi/urls.py` | Diganti paket modular | `produksi/urls/` |
| `produksi/machine_models.py` | Dipindah ke models | `produksi/models/machines.py` |
| `produksi/overhead_models.py` | Dipindah ke models | `produksi/models/overheads.py` |
| `produksi/seed_forms.py` | Dipindah ke forms | `produksi/forms/seeds.py` |
| `produksi/views/legacy.py` | Diganti views modular | `produksi/views/` |
| `templates/inoculation.html` | Dipindah ke folder | `templates/lots/inoculation.html` |
| `templates/lot_detail.html` | Dipindah ke folder | `templates/lots/detail.html` |
| `templates/lot_movements.html` | Dipindah ke folder | `templates/lots/movements.html` |
| `templates/lots.html` | Dipindah ke folder | `templates/lots/list.html` |
| `templates/sterilization.html` | Dipindah ke folder | `templates/lots/sterilization.html` |
| `templates/_form.html` | Dipindah ke root | `templates/_form.html` (tetap ada) |
| `templates/buyers/list.html` | Dipindah ke folder | `templates/settings/buyers.html` |
| `templates/customer_accesses/list.html` | Dipindah ke folder | `templates/settings/customer_accesses.html` |
| `produksi/urls/buyers.py` | Dipindah ke settings | `produksi/urls/settings/buyers.py` |
| `produksi/urls/customer_accesses.py` | Dipindah ke settings | `produksi/urls/settings/customer_accesses.py` |

## 9. TEST RESULTS

### Django Tests (status)
Angka lama ("134 lolos, 1 skip, 0 gagal") adalah snapshot sebelum refactoring dan **belum diverifikasi** terhadap codebase saat ini; jangan mengarang angka baru. Suites Django harus dijalankan ulang setelah refactoring.

Hasil tes target yang baru dijalankan:
- `produksi.test_navigation` + `produksi.tests.GlobalUiFoundationTests`: 28 tes lolos, 0 gagal.
- `produksi.test_lot_services` ✅
- `produksi.test_machines` ✅
- `produksi.test_overheads` ✅
- `produksi.test_purchases_ui` ✅
- `produksi.test_seed_ui` ✅
- `produksi.test_energy_reconciliation` ✅
- `produksi.test_inoculation_ui` ✅
- `produksi.test_locations_ui` ✅
- `produksi.test_overhead_ui` ✅
- `produksi.test_machine_ui` ✅
- `produksi.test_sterilization_ui` ✅
- `produksi.test_recipe_ui` ✅
- `produksi.test_material_import` ✅ (termasuk test fase produksi baru)

### Browser Tests: 17/17 lulus
- `produksi.test_material_import.MaterialMasterUITests.test_form_bahan_menyimpan_jenis_dan_minimal_stok` ✅ (baru)

## 10. CARA MENJALANKAN TEST

```bash
# Django tests
cd /mnt/Data/Dataku/Coding/Python/shroomery-main
.venv/bin/python -m django test produksi --settings=config.settings

# Browser tests (butuh Chrome/Chromium/Brave)
RUN_BROWSER_TESTS=1 BRAVE_BINARY=/usr/bin/brave DJANGO_SETTINGS_MODULE=config.settings .venv/bin/python -m pytest tests/browser/test_landing_functional.py -v

# Browser test lama (lot details)
RUN_BROWSER_TESTS=1 BRAVE_BINARY=/usr/bin/brave DJANGO_SETTINGS_MODULE=config.settings .venv/bin/python -m pytest tests/browser/test_landing_browser.py -v
```

## 11. CATATAN PENTING UNTUK AI SELANGGNYA

1. **Import relatif**: Semua file di `produksi/views/settings/`, `produksi/urls/settings/`, `produksi/forms/settings/` menggunakan impor relatif `..` (dua level ke atas) karena berada dalam sub-package.

2. **Tenant isolation**: Semua model menggunakan `TenantManager` yang otomatis filter berdasarkan `tenant_id`. Pastikan selalu menggunakan `with use_tenant(tenant.pk):` saat mengakses data dalam test.

3. **ProductionPhase adalah ForeignKey**: Saat membuat Material, `production_phase` harus berupa objek `ProductionPhase` atau PK-nya (integer), bukan string kode.

4. **URL naming**: Semua URL name di `produksi/urls/__init__.py` harus unik di seluruh aplikasi.

5. **Template path**: Semua template sekarang ada di subfolder (misal `templates/lots/list.html`, `templates/settings/general.html`). Pastikan referensi template di view sudah diupdate.

6. **Migration**: Setiap perubahan model harus diikuti dengan `makemigrations` dan `migrate`. Perhatikan urutan migrasi jika ada dependensi antar model.

7. **Tenant isolation pada form**: Form `MaterialForm` menerima parameter `tenant` untuk filter queryset `production_phase`. Pastikan selalu mengirim `tenant=request.user.tenant` saat inisialisasi form.

## 12. CARA MENGGUNAKAN FASE PRODUKSI

### Membuat bahan dengan fase produksi:
```python
from produksi.models import Material, ProductionPhase

with use_tenant(tenant.pk):
    phase = ProductionPhase.objects.get(code="mixing", tenant=tenant)
    material = Material.objects.create(
        name="Serbuk Kayu",
        material_type="Bahan baku",
        unit="kg",
        production_phase=phase,  # Gunakan objek ProductionPhase
        unit_price=Decimal("2500"),
        min_stock=Decimal("10"),
    )
```

### Mengakses fase produksi dari material:
```python
material.production_phase.name    # "Mixing"
material.production_phase.code    # "mixing"
material.production_phase.color   # "#2563eb"
```

### Filter bahan berdasarkan fase:
```python
Material.objects.filter(production_phase__code="mixing")
```

## 13. CARA MENJALANKAN MIGRASI

```bash
cd /mnt/Data/Dataku/Coding/Python/shroomery-main
.venv/bin/python -m django makemigrations produksi --name <nama_migrasi> --settings=config.settings
.venv/bin/python -m django migrate --settings=config.settings
```

---

**Dokumentasi ini disimpan di: `docs/REFACTORING_SUMMARY.md`**