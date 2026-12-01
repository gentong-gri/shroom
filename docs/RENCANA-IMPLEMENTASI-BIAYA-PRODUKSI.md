# Rencana Implementasi Biaya Produksi dan Overhead

Dibuat: **2026-11-13**  
Status: **Fase 0–8 selesai**  
Acuan: `docs/DESAIN-BIAYA-PRODUKSI.md`

Dokumen ini menerjemahkan desain biaya produksi menjadi urutan pekerjaan teknis
yang aman. Prinsipnya: **jangan big bang**. Setiap fase harus bisa diuji,
migrasi bersifat aditif bila memungkinkan, dan data historis tidak diubah
diam-diam.

---

## 0. Prinsip kerja

1. **Backup dulu.** Direktori ini bukan repo git; sebelum perubahan besar,
   salin `db.sqlite3` dan catat migrasi terakhir.
2. **Satu fase, satu tujuan.** Jangan mencampur redesign form pembelian dengan
   perubahan model biaya.
3. **Migrasi baru, bukan edit migrasi lama.** Migrasi terakhir saat rencana
   dibuat: `0032_remove_bagloglogging_is_plastic_preset_plasticpreset_and_more`.
4. **Tes dengan angka tangan.** Setiap rumus baru wajib punya tes yang bisa
   dihitung manual.
5. **Jangan menghitung biaya di view.** Logika tetap di `core/` dan
   `produksi/services/`.
6. **Jangan menyentuh form pembelian/tab Bahan Baku sampai fase yang
   ditentukan.** Pemilik meminta redesign form pembelian dilakukan nanti.
7. **Jangan mengklaim tes lulus tanpa menjalankannya.**

---

## 1. Ringkasan fase

| Fase | Fokus | Bergantung pada | Hasil |
|---|---|---|---|
| **0** | Baseline dan backup | — | Titik aman, daftar tes gagal yang sudah ada |
| **1** | Fondasi master data | 0 | `Material.cost_role`, `Machine.category`, jenis energi baru, fase fruiting |
| **2** | Model biaya fase dan overhead bahan | 1 | Bahan penunjang tercatat per fase dan mengurangi stok |
| **3** | Mixing/Logging dan `Lot.LOGGED` | 1, 2 | Qty aktual di Logging, HPP final pertama |
| **4** | Sterilisasi sebagian | 3 | Porsi lot, snapshot biaya input, sisa lot |
| **5** | Inokulasi dan Harvest | 4 | Biaya penuh sampai inokulasi, profit panen |
| **6** | Pool overhead dan fruiting | 1, 3 | Overhead produksi/fruiting, tenaga kerja, tab Pembelian |
| **7** | Late cost dan audit | 2–6 | Penyesuaian terpadu, lot final immutable |
| **8** | Pembersihan format Rupiah | — | Sisa tampilan 2 desimal diaudit |

Fase 8 dijalankan terpisah dari perubahan logika biaya agar audit format tidak
mencampur perubahan model atau layanan.

---

## 2. Fase 0 — Baseline dan backup

### 2.1 Pekerjaan

1. Salin database:
   ```bash
   cp db.sqlite3 /tmp/opencode/db-sebelum-biaya-produksi.sqlite3
   ```
2. Catat migrasi terakhir:
   ```bash
   python manage.py showmigrations produksi | tail -20
   ```
3. Jalankan pemeriksaan dasar:
   ```bash
   python manage.py check
   python manage.py makemigrations --check
   ```
4. Jalankan tes fokus yang sudah ada:
   ```bash
   python manage.py test produksi.test_baglog_logging produksi.test_plastic_preset produksi.test_lot_services
   ```
5. Catat tes yang sudah gagal sebelum perubahan. Jangan memperbaiki tes lama
   yang gagal karena format Rupiah 2 desimal dalam fase ini.

### 2.2 Kriteria selesai

- Backup ada.
- Daftar tes gagal baseline tercatat.
- Tidak ada perubahan kode.

---

## 3. Fase 1 — Fondasi master data

### 3.1 Tujuan

Menyiapkan data master yang dibutuhkan semua fase berikutnya, tanpa mengubah
alur HPP.

### 3.2 Perubahan model

| Model | Perubahan |
|---|---|
| `Material` | Tambah `cost_role` dengan pilihan `direct` / `supporting`, default `direct` |
| `ProductionPhase` | Tambah konstanta `FRUITING = "fruiting"` |
| `Machine` | Tambah `category` (mixer, press_baglog, steamer, pump, sprayer, other) |
| `Machine` | Perluas `EnergyType`: listrik, solar, bensin, BBG, kayu bakar, lainnya |
| `MachineRate` | Perluas pilihan `energy_type` agar sama dengan `Machine` |

Catatan:
- Pilihan Django tidak otomatis menjadi constraint database. Perubahan pilihan
  tetap perlu migrasi.
- `fuel` lama jangan langsung dihapus. Simpan sebagai pilihan legacy
  (“BBM lama”) atau petakan lewat migrasi data setelah diputuskan.
- `cost_role` default `direct` agar bahan lama tidak berubah.
- `Machine.category` default `other` agar mesin lama tetap valid.

### 3.3 Perubahan form dan tampilan

| Berkas | Perubahan |
|---|---|
| `produksi/forms/materials.py` | Tambah field `cost_role` |
| `templates/materials/list.html` | Tampilkan kolom/peran bahan |
| `produksi/forms/settings/machines.py` | Tambah `category`; sesuaikan pilihan energi |
| `templates/settings/machines.html` | Tampilkan kategori dan label energi dinamis |
| `templates/partials/forms/machine_fields.html` | Sesuaikan field dan label |
| `produksi/services/material_import.py` | Dukungan opsional kolom `cost_role` |

Form pembelian **tidak disentuh** pada fase ini.

### 3.4 Migrasi

Realisasi:

1. `0033_machine_category_material_cost_role_and_more` — kolom `category`,
   `cost_role`, dan pilihan `energy_type` pada mesin, tarif, serta tagihan.
2. `0034_seed_fruiting_phase` — data migration fase `fruiting` untuk tenant lama.

Jangan mengedit migrasi `0031`/`0032`.

### 3.5 Tes

- `Material.cost_role` default `direct`.
- Form bahan menyimpan `supporting`.
- `Machine.category` tersimpan.
- Pilihan energi baru muncul di form.
- Mesin lama dengan `energy_type=fuel` tetap bisa dibuka.
- Tenant isolation tetap berjalan.

### 3.6 Kriteria selesai

- Migrasi berjalan di database salinan.
- `manage.py check` bersih.
- `makemigrations --check` bersih.
- Tes fokus lulus.
- Tidak ada perubahan pada perhitungan HPP.

### 3.7 Hasil

- Backup: `/tmp/opencode/db-sebelum-biaya-produksi.sqlite3`.
- Migrasi diuji pada salinan `/tmp/opencode/db-migrate-test.sqlite3`; mesin
  lama berjenis `fuel`, tarif lama, dan data bahan tetap utuh.
- Tes fokus lulus:
  ```bash
  python manage.py test produksi.test_cost_foundation \
    produksi.test_material_import produksi.test_machine_ui produksi.test_machines \
    produksi.test_material_edit produksi.test_machine_depreciation \
    produksi.test_energy_ui
  ```
- Perhitungan HPP tidak diubah pada fase ini.
- Sisa ekspektasi Rupiah 2 desimal di tes lama yang tidak termasuk fokus fase
  ini tetap diaudit pada Fase 8.

---

## 4. Fase 2 — Model biaya fase dan overhead bahan

### 4.1 Tujuan

Mencatat bahan penunjang per fase sebagai pemakaian stok dan menghubungkannya
ke objek biaya fase.

### 4.2 Model baru

Keputusan: **Opsi B — FK eksplisit** dipakai pada implementasi Fase 2.

**Opsi A — model generik**
```text
PhaseMaterialUsage
- phase
- cost_object_type / cost_object_id
- material
- quantity
- unit_cost
- total_cost
- is_overhead
```

**Opsi B — FK eksplisit**
```text
PhaseMaterialUsage
- lot (nullable)
- logging (nullable)
- sterilization_run (nullable)
- inoculation_run (nullable)
- material, quantity, unit_cost, total_cost
```

Rekomendasi: **Opsi B** dulu, karena lebih mudah divalidasi dan di-query tanpa
generic foreign key. Model generik bisa dipertimbangkan nanti.

### 4.3 Layanan

- `record_phase_material_usage()`:
  - kunci bahan,
  - cek saldo,
  - ambil harga rata-rata,
  - buat `PhaseMaterialUsage`,
  - buat `MaterialMovement` consumption,
  - kembalikan total biaya.
- Gunakan `prepare_material_consumption()` yang sudah ada.
- Jangan menghitung ulang harga di view.

### 4.4 Form

- Bagian “Bahan penunjang” di form Logging, Sterilisasi, Inokulasi.
- Dropdown difilter `cost_role=supporting` + `production_phase`.
- Qty memakai `AngkaInput` preset `qty`.
- Error stok tampil di dekat field.

### 4.5 Tes

- Bahan penunjang mengurangi stok.
- Harga rata-rata dipakai.
- Total biaya masuk komponen fase.
- Stok kurang ditolak.
- Bahan `direct` tidak muncul di dropdown penunjang.
- Tenant isolation.

### 4.6 Risiko

- Model biaya fase bisa bentrok dengan `LotMaterial` yang sudah ada.
- Jangan memigrasikan bahan langsung lama ke model baru tanpa rencana.
- Pastikan `MaterialMovement` tetap append-only.

### 4.7 Status implementasi

**Selesai — 2026-11-13.**

- Model: `PhaseMaterialUsage` (`produksi/models/phase_material_usage.py`) dengan
  FK eksplisit ke `lot`, `logging`, `sterilization_run`, `inoculation_run`;
  constraint tepat satu objek biaya; `save()`/`delete()` append-only; validasi
  tenant.
- Field snapshot overhead bahan ditambahkan ke `Lot.material_overhead`,
  `BaglogLogging.material_overhead`, dan `SterilizationRun.material_overhead`.
- Layanan: `materials_for_phase(..., cost_role=...)`,
  `supporting_materials_for_phase()`,
  `prepare_phase_material_consumption()`, dan
  `record_phase_material_usage()` di `produksi/services/materials.py`.
- `core/hpp.py` (`mixing`, `sterilize`) dan `core/lots.py`
  (`sterilize_run`) menerima `material_overhead_total`.
- Alur Logging, Sterilisasi, dan Inokulasi mencatat bahan penunjang,
  mengurangi stok lewat `MaterialMovement`, dan memasukkan totalnya ke
  komponen overhead bahan fase. Inokulasi mengalokasikan overhead run ke tiap
  lot hasil secara proporsional qty.
- UI: bagian “Bahan penunjang” pada keempat form, partial
  `templates/partials/forms/support_materials.html`, dan pengelola baris di
  `static/js/app.js`. `support_materials_total` lama tetap diterima service
  tetapi tidak lagi ditampilkan pada modal Inokulasi.
- Migrasi: `0035_phasematerialusage_and_more` diterapkan pada `db.sqlite3`.
  `python manage.py makemigrations --check --dry-run` → *No changes detected*.
  `python manage.py check` → bersih.
- Tes fokus: `produksi.test_phase_material_usage` — 11 tes, **OK**.
- Regresi fokus Mixing/Logging/Lot/Sterilisasi/Inokulasi/Plastik dijalankan:
  59 tes, 7 gagal, 1 dilewati. Ketujuh kegagalan adalah ekspektasi lama Rupiah
  2 desimal (`"300,00"`, `"1.000,00"`, `"12.5"`) yang sudah tercatat untuk
  audit Fase 8, bukan regresi Fase 2.

---

## 5. Fase 3 — Mixing/Logging dan `Lot.LOGGED`

### 5.1 Tujuan

Memindahkan qty baglog aktual dari Mixing ke Logging, dan menjadikan Logging
titik HPP final pertama.

### 5.2 Perubahan model

| Model | Perubahan |
|---|---|
| `Lot` | Tambah fase `LOGGED` |
| `Lot` | Tambah `estimated_baglog_qty` (opsional) dan penanda qty final |
| `Lot` | Qty aktual diisi saat Logging |
| `BaglogLogging` | Rincian biaya mixing/logging/overhead; finalisasi lot |
| `LotOverheadAllocation` | Menempel ke lot `LOGGED`, bukan `MIXED` |

Catatan:
- Jangan mengubah constraint qty secara destruktif tanpa migrasi data.
- Lot `MIXED` lama yang sudah punya logging perlu di-backfill.
- Lot `STERILIZED`/`INOCULATED` lama tidak dihitung ulang.

### 5.3 Layanan

- `create_mixing_lot()`:
  - qty dari resep sebagai estimasi,
  - biaya mixing diakumulasi,
  - belum menghitung HPP final.
- `record_baglog_logging()`:
  - qty aktual + reject,
  - biaya logging,
  - update lot yang sama menjadi `LOGGED`,
  - hitung total dan unit cost,
  - alokasikan overhead produksi.
- `available_sterilization_sources()`:
  - filter `LOGGED`, bukan `MIXED`.
- `run_sterilization()`:
  - sumber `LOGGED`.

### 5.4 Migrasi/backfill

1. Lot `MIXED` yang punya `BaglogLogging`:
   - set qty aktual dari logging,
   - pindahkan biaya logging ke kolom baru,
   - set fase `LOGGED`.
2. Lot `MIXED` tanpa logging:
   - biarkan sebagai estimasi.
3. Lot `STERILIZED`/`INOCULATED`:
   - biarkan.
4. Overhead produksi lama:
   - jangan hitung ulang; pertahankan snapshot.

### 5.5 Tes

- Mixing dengan qty estimasi belum punya HPP final.
- Logging mengisi qty aktual dan mengubah fase.
- Satu lot mixing hanya boleh satu logging.
- Logging menambah biaya plastik dan overhead.
- Sterilisasi tidak bisa mengambil lot `MIXED`.
- Overhead produksi memakai qty logging.
- Data lama tetap terbaca.

### 5.6 Risiko

- Backfill qty bisa salah jika data logging lama tidak lengkap.
- Jangan menimpa lot `final`.
- Pastikan laporan lama tidak pecah karena fase baru.

### 5.7 Status implementasi

**Selesai — 2026-11-13.**

- Model: `Lot.Phase.LOGGED` dan `Lot.estimated_baglog_qty` ditambahkan
  (`produksi/models/lots.py`).
- `BaglogLogging`: `reject`, `qty_out`, `mixing_total_cost` ditambahkan;
  constraint qty valid dan biaya non-negatif diperketat
  (`produksi/models/baglog_logging.py`).
- `record_baglog_logging()` menerima `reject`, finalisasi lot yang sama menjadi
  `LOGGED`, menyimpan `mixing_total_cost` dari `lot.total_cost`, dan membagi
  HPP dengan `qty_out` (aktual − reject)
  (`produksi/services/logging.py`).
- `calculate_logging_cost()` mendukung `mixing_total_cost` dan `reject` dengan
  jalur kompatibilitas lama bila `mixing_total_cost` tidak disertakan.
- Sumber sterilisasi difilter ke `Lot.Phase.LOGGED` (`_logged_source_balances`);
  `SterilizationInput` validasi sumber wajib `LOGGED`
  (`produksi/services/lots.py`, `produksi/models/sterilization.py`).
- Overhead produksi periode mencakup lot `MIXED` dan `LOGGED` dengan `qty_in`
  aktual logging (`produksi/services/overheads.py`,
  `produksi/views/settings/overhead.py`).
- Rekomputasi mixing di `services/machines.py` mencakup `lot.material_overhead`.
- Form logging tambah `reject`; template/JS logging menampilkan qty_out, reject,
  estimasi, dan biaya mixing bawa.
- Migrasi: `0036_remove_bagloglogging_baglog_logging_nonnegative_costs_and_more`
  (skema + data backfill lot MIXED lama yang sudah punya logging) diterapkan
  pada `db.sqlite3`. Backup di `/tmp/opencode/db-sebelum-fase3.sqlite3`.
- `python manage.py check` → bersih.
- `python manage.py makemigrations --check --dry-run` → *No changes detected*.
- Tes fokus Fase 3 (`produksi.test_lot_logged`) — 12 tes, **OK**.
- Regresi fokus: `test_phase_material_usage`, `test_baglog_logging`,
  `test_plastic_preset`, `test_lot_services`, `test_sterilization_ui`,
  `test_overheads`, `test_lot_logged` — 73 tes, 4 gagal, 1 dilewati. Keempat
  kegagalan adalah ekspektasi lama `test_sterilization_ui` yang sudah tercatat
  untuk audit Fase 8, bukan regresi Fase 3.

---

## 6. Fase 4 — Sterilisasi sebagian

### 6.1 Tujuan

Mendukung pemrosesan sebagian lot dan mencatat snapshot biaya per porsi.

### 6.2 Perubahan model

- `SterilizationInput`:
  - `unit_cost`,
  - `total_cost`.
- `SterilizationRun`:
  - tetap menyimpan kapasitas, qty_in, reject, qty_out.
- Sisa lot dihitung dari `qty_out - total input`, bukan dengan mengurangi
  `total_cost` lot sumber.

### 6.3 Layanan

- `run_sterilization(pick=...)`:
  - validasi qty ≤ sisa lot,
  - validasi total ≤ kapasitas,
  - snapshot unit cost per input,
  - rata-rata tertimbang,
  - buat output lot.
- Lot sumber tetap `LOGGED` sampai saldo 0.
- Reject per run.

### 6.4 UI

- Tampilkan sisa qty per lot.
- Batasi input qty.
- Tampilkan biaya input per lot dan total.
- Boleh memilih beberapa lot.

### 6.5 Tes

- 300 baglog, kapasitas 200 → 200 diproses, 100 sisa.
- Run berikutnya mengambil 100.
- Dua lot dalam satu run → rata-rata tertimbang.
- Reject mengurangi qty_out, bukan sisa lot sumber.
- Snapshot biaya tidak berubah saat harga master berubah.
- Tenant isolation.

### 6.6 Late cost hook

- Sediakan tempat untuk penyesuaian porsi yang sudah diproses.
- Jangan menimpa `SterilizationInput`.
- Penyesuaian penuh bisa menyusul di Fase 7.

### 6.7 Status implementasi

**Selesai — 2026-11-13.**

- Model: `SterilizationInput.unit_cost` dan `SterilizationInput.total_cost` ditambahkan sebagai snapshot biaya per porsi; constraint non-negatif diperketat (`produksi/models/sterilization.py`).
- `run_sterilization()` mencatat snapshot `unit_cost` (HPP lot sumber) dan `total_cost` (`unit_cost × qty`) untuk setiap `SterilizationInput` (`produksi/services/lots.py`).
- Sisa lot sumber dihitung dari `qty_out − total input`, bukan dengan mengurangi `total_cost` lot sumber.
- Migrasi: `0037_sterilization_input_snapshot_costs` (skema + data backfill input lama) diterapkan pada `db.sqlite3`. Backup di `/tmp/opencode/db-sebelum-fase4.sqlite3`.
- `python manage.py check` → bersih.
- `python manage.py makemigrations --check --dry-run` → *No changes detected*.
- Tes fokus Fase 4 (`produksi.test_sterilization_partial`) — 5 tes, **OK**.
- Regresi fokus: `test_sterilization_partial`, `test_phase_material_usage`, `test_baglog_logging`, `test_plastic_preset`, `test_lot_services`, `test_overheads`, `test_lot_logged` — 72 tes, 0 gagal, 1 dilewati. Keempat kegagalan `test_sterilization_ui` adalah ekspektasi lama untuk audit Fase 8, bukan regresi Fase 4.

---

## 7. Fase 5 — Inokulasi dan Harvest

### 7.1 Tujuan

Menghitung biaya penuh sampai inokulasi dan memakainya di Harvest.

### 7.2 Perubahan

- `InoculationRun`/`InoculationBatch`:
  - biaya bahan penunjang dari `PhaseMaterialUsage`,
  - overhead mesin inokulasi,
  - tetap mendukung beberapa output per jenis.
- `Harvest`:
  - `hpp_per_kg` memakai `lot.unit_cost` yang sudah berisi biaya logging,
  - tambah snapshot `overhead_fruiting_per_kg` (bisa di Fase 6),
  - tambah sumber harga jual.
- Hapus ketergantungan pada `support_materials_total` manual sebagai satu-satunya
  sumber biaya penunjang.

### 7.3 Tes

- Biaya logging ikut ke `lot.unit_cost` inokulasi.
- Harvest memakai biaya penuh.
- Beberapa batch inokulasi membagi bahan penunjang proporsional qty.
- Reject inokulasi menaikkan HPP unit selamat.
- Harga jual dan profit bisa dihitung.

---

## 8. Fase 6 — Pool overhead dan fruiting

### 8.1 Tujuan

Memisahkan overhead produksi dan overhead fruiting, serta menambahkan tenaga
kerja Level A.

### 8.2 Perubahan

- Pool overhead produksi:
  - sewa lahan,
  - internet,
  - listrik non-mesin,
  - penyusutan mesin,
  - tenaga kerja produksi.
- Pool overhead fruiting:
  - insektisida,
  - pestisida,
  - pupuk,
  - energi pompa/sprayer,
  - sewa kumbung,
  - tenaga kerja fruiting.
- Tenaga kerja Level A:
  - input bulanan per kategori,
  - belum integrasi payroll.
- Bahan fruiting:
  - pembelian langsung beban,
  - tidak menambah stok.
- Tab Pembelian:
  - menu sidebar dihapus,
  - tab “Pembelian” di halaman Bahan Baku,
  - form pembelian tidak didesain ulang sekarang.

### 8.3 Model

Pilihan **[TERBUKA]**:
- tambah `scope` (`production`/`fruiting`) di model overhead yang ada, atau
- buat model pool terpisah.

Rekomendasi: tambah `scope` agar kode tidak duplikat, dengan unique constraint
per tenant + scope + tahun + bulan.

### 8.4 Tes

- Overhead produksi per baglog.
- Overhead fruiting per kg panen.
- Listrik non-mesin = tagihan - listrik mesin, dengan pemisahan selisih tarif.
- Tenaga kerja masuk pool yang benar.
- Bahan fruiting tidak menambah stok.
- Tab Pembelian menampilkan data yang sama dengan modul lama.
- Menu lama tidak lagi muncul.

### 8.5 Status implementasi

Selesai pada 2026-11-14:

- **Model** — `GeneralOverheadMonth` mendapat `scope`
  (`production`/`fruiting`), `harvest_kg`, dan `rate_per_kg`; unique constraint
  menjadi `(tenant, scope, year, month)`. `HarvestOverheadAllocation`
  menyimpan snapshot alokasi pool fruiting per panen. Migrasi
  `0040_harvestoverheadallocation_and_more`.
- **Layanan** — `apply_provisional_overhead()` dan `close_overhead_month()`
  menerima `scope`; tarif fruiting dihitung dari total pool dibagi total kg
  panen dan ditulis ke `Harvest.overhead_fruiting_per_kg`. Ditambahkan
  `add_labor_cost()` (Level A, kategori menentukan pool),
  `add_fruiting_expense()`, dan `add_production_expense()`.
- **Energi** — `compute_non_machine_electricity()` dan
  `record_non_machine_electricity()` menghitung kWh non-mesin
  (tagihan − pemakaian mesin) dengan tarif aktual; hasil negatif ditolak dan
  biaya masuk pool produksi secara idempotent.
- **Pembelian** — bahan dengan fase `fruiting` tidak membuat
  `MaterialMovement` dan tidak mengubah harga rata-rata; nilainya langsung
  menjadi baris pool fruiting. Bahan produksi tetap menambah stok.
- **Mesin** — pemakaian Pompa/Sprayer masuk baris “Energi pompa/sprayer” di
  pool fruiting dan tidak pernah dikapitalisasi ke lot.
- **UI** — menu sidebar “Pembelian” dihapus; halaman Bahan Baku memiliki tab
  “Pembelian” yang memakai ulang panel modul lama. Halaman overhead pengaturan
  dipatok ke scope produksi agar pool fruiting tidak bocor.
- **Tes** — `produksi/test_phase6_overhead.py` (17 tes) mencakup pemisahan
  pool, alokasi fruiting per kg, tenaga kerja, listrik non-mesin, pembelian
  fruiting, routing Pompa/Sprayer, tab Pembelian, dan menu lama.
- **Verifikasi** — `manage.py check` bersih; `makemigrations --check
  --dry-run` → “No changes detected”. Kegagalan Rupiah 2 desimal yang tersisa
  di `test_overhead_ui` termasuk audit Fase 8.

---

## 9. Fase 7 — Late cost dan audit

### 9.1 Tujuan

Menyatukan kebijakan late cost dan memastikan snapshot historis tidak berubah
diam-diam.

### 9.2 Pekerjaan

- Model penyesuaian biaya yang generik atau per objek.
- `BaglogLogging` ikut disesuaikan saat biaya mixing berubah.
- Lot `final` tidak bisa diubah biasa.
- Penyesuaian untuk sterilisasi sebagian.
- Penyesuaian untuk Harvest yang sudah terjual.
- Audit trail: siapa, kapan, alasan, nilai.

### 9.3 Tes

- Tambah biaya mixing setelah logging → snapshot logging tertangani.
- Lot final tidak berubah tanpa penyesuaian.
- Barang masih stok → nilai persediaan naik.
- Barang sudah terjual → beban periode ditemukan.
- Penyesuaian tidak double counting.

### 9.4 Status implementasi

- **Model** — `CostAdjustment` (append-only) menunjuk tepat satu objek biaya:
  lot, logging baglog, input sterilisasi, panen, atau periode overhead. Setiap
  baris menyimpan nilai, pembagian kapitalisasi/beban, qty stok/terproses,
  alasan, tanggal biaya, tanggal pengakuan, referensi, dan pencatat.
- **Kebijakan pembagian** — porsi lot yang masih stok menambah nilai
  persediaan; porsi yang sudah diproses ke sterilisasi/inokulasi atau sudah
  dipanen tidak mengubah snapshot historis dan diakui sebagai beban pada
  tanggal pengakuan. `kapitalisasi + beban = nilai penyesuaian`.
- **Snapshot logging** — penyesuaian biaya mixing ikut memperbarui
  `BaglogLogging.mixing_total_cost`, `total_cost`, dan `unit_cost`.
- **Lot final** — `Lot.save()` menolak perubahan field biaya pada lot final
  kecuali lewat jalur resmi (`CostAdjustment`, logging, true-up overhead,
  rekonsiliasi energi, atau pemakaian mesin). Jalur resmi tetap mencatat jejak
  masing-masing.
- **Sterilisasi sebagian** — `SterilizationInput` tetap menjadi snapshot yang
  tidak ditimpa; selisih porsi yang sudah diproses menjadi beban periode.
- **Panen** — `Harvest.cost_per_baglog` menyimpan HPP per baglog saat panen.
  Penyesuaian lot setelah panen tidak mengubah HPP historis; laporan laba/rugi
  memakai snapshot ini.
- **Audit** — `CostAdjustment` menyimpan siapa/kapan/alasan/nilai dan juga
  menulis `AuditLog` dengan aksi koreksi. `adjustments_for_period()` dan
  `period_late_cost_expense()` menyediakan rekap beban per periode pengakuan.
- **Migrasi** — `0041_phase7_late_cost` membuat `CostAdjustment`, menambah
  `Harvest.cost_per_baglog`, dan mem-backfill snapshot panen lama dari
  `Lot.unit_cost`.
- **Tes** — `produksi/test_phase7_late_cost.py` (12 tes) mencakup snapshot
  logging, lot final, stok naik, sterilisasi sebagian, panen terjual,
  target input sterilisasi, periode overhead, append-only, tanda negatif, dan
  anti-double counting.
- **Verifikasi** — `manage.py check` bersih; `makemigrations --check
  --dry-run` → “No changes detected”. Regresi fokus dan regresi luas lulus;
  kegagalan yang tersisa saat itu adalah ekspektasi format Rupiah lama dan tes
  UI lama yang kemudian dibereskan pada Fase 8.

---

## 10. Fase 8 — Pembersihan format Rupiah dan presisi angka

### 10.1 Tujuan

Menghilangkan sisa tampilan 2 desimal agar konsisten dengan preset `rupiah`
0 desimal, sekaligus merapikan presisi angka non-uang agar tidak menampilkan
digit berlebihan.

### 10.2 Pekerjaan

- Audit template, view, pesan, dan tes yang masih memakai `1.500,00`.
- Ganti tampilan uang ke filter `rp` (satu-satunya formatter uang).
- Perbarui ekspektasi tes lama dan tambah regresi Fase 8.
- Jangan mengubah nilai `Decimal` yang tersimpan; ini hanya format tampilan.
- Angka non-uang memakai `num` dengan presisi sesuai satuan (maks. 6 desimal
  untuk takaran); nol di belakang dibuang.
- Jumlah botol/unit utuh memakai preset `int`, bukan `qty`.
- Jalur input uang di luar `AngkaField` (impor bahan dan pembelian) memakai
  `core.angka.decimal_places()` dengan batas 0 desimal, sehingga
  `1.500,00` diterima dan `1.500,50` ditolak.

### 10.3 Kebijakan presisi tampilan vs input

- **Tampilan uang/HPP** — 0 desimal: `Rp 1.500`, `Rp 488`, `Rp 0`.
- **Tampilan non-uang** — presisi sesuai satuan, nol di belakang dibuang:
  `100,5` kg, `0,123456` kg takaran.
- **Input uang** — semantik 0 desimal. `1.500` dan `1.500,00` setara dan
  diterima; desimal bernilai seperti `1.500,50` ditolak dengan pesan
  “Maksimal 0 digit desimal.”
- **Form edit** — mempertahankan presisi nilai tersimpan agar tidak ada
  pembulatan diam-diam; hanya nol di belakang yang dibuang.

### 10.4 Tes

- `Rp 1.500`, bukan `Rp 1.500,00`.
- Input `1.500` dan `1.500,00` diterima.
- Input `1.500,50` ditolak.
- `num` tidak dipakai untuk uang dan membuang nol di belakang.
- Tidak ada formatter lokal baru.
- Regresi: `produksi/test_phase8_rupiah_format.py`, `tests/test_angka.py`,
  suite UI seed/inokulasi/sterilisasi/overhead/mesin/energi/impor bahan.

### 10.5 Status implementasi

- `core.angka.money()` dihapus karena sudah tidak dipakai.
- `rp` memakai `PRESETS["rupiah"]`; `num` menjadi filter non-uang.
- Widget input memakai placeholder `0` dan `inputmode` sesuai presisi.
- Nilai `Decimal` di database tidak dimigrasi; tidak ada migrasi baru.
- `manage.py check` bersih dan `makemigrations --check --dry-run` →
  “No changes detected”.
- Suite penuh: 3 gagal (aset CSS/menu lama), 1 error katalog paket lama,
  6 dilewati; seluruh regresi Fase 8 dan regresi material/biaya lulus.
  Kegagalan tersebut sudah ada sebelum Fase 8 dan bukan regresi format angka.

---

## 11. Dampak berkas

| Lapisan | Berkas utama |
|---|---|
| Model | `produksi/models/materials.py`, `machines.py`, `production_phase.py`, `lots.py`, `baglog_logging.py`, `sterilization.py`, `inoculation.py`, `overheads.py`, `harvests.py`, `cost_adjustments.py` |
| Form | `produksi/forms/materials.py`, `settings/machines.py`, `lots.py`, `logging.py`, `purchases.py` |
| Layanan | `produksi/services/materials.py`, `machines.py`, `lots.py`, `logging.py`, `overheads.py`, `energy_reconciliation.py`, `cost_adjustments.py` |
| View | `produksi/views/materials.py`, `settings/machines.py`, `lots.py`, `logging.py`, `settings/overhead.py` |
| Template | `templates/materials/list.html`, `templates/settings/machines.html`, `templates/partials/forms/machine_fields.html`, `lot_mixing.html`, `baglog_logging.html` |
| Tes | `produksi/test_*.py`, `tests/` untuk `core/hpp.py` |
| Migrasi | `produksi/migrations/0033+` |

---

## 12. Urutan migrasi yang disarankan

```text
0033_machine_category_material_cost_role_and_more
0034_seed_fruiting_phase
0035_phasematerialusage_and_more
0036_remove_bagloglogging_baglog_logging_nonnegative_costs_and_more
0037_sterilization_input_snapshot_costs
0038_inoculation_machine_overhead_harvest_selling_price
0039_harvest_overhead_fruiting_snapshot
0040_harvestoverheadallocation_and_more
0041_phase7_late_cost
```

Nomor pasti mengikuti hasil `makemigrations`. Jangan mengedit migrasi lama.

---

## 13. Risiko dan mitigasi

| Risiko | Mitigasi |
|---|---|
| Data lama qty mixing tidak akurat | Backfill dari logging; sisanya tandai estimasi |
| `energy_type=fuel` lama ambigu | Simpan sebagai legacy atau migrasi manual per mesin |
| Lot `final` berubah | Enforcement di model + tes |
| Overhead cross-month | Putuskan bulan logging; dokumentasikan |
| Sterilisasi sebagian | Snapshot `SterilizationInput`; adjustment terpisah |
| Bahan fruiting tanpa stok | Model pembelian langsung beban; jangan buat `MaterialMovement` |
| Tes Rupiah lama gagal | Pisahkan fase 8; jangan campur dengan logika biaya |
| Tidak ada git | Backup database dan salinan berkas sebelum fase besar |

---

## 14. Keputusan teknis yang masih terbuka

1. `energy_type=fuel` lama dipetakan ke solar, bensin, atau dibiarkan legacy?
2. `PhaseMaterialUsage` generik atau FK eksplisit?
3. Pool overhead memakai `scope` atau model terpisah?
4. Overhead produksi dialokasikan di bulan logging atau bulan mixing?
5. Bulan tanpa baglog logging: bawa pool, bebankan, atau estimasi?
6. Lot dikunci saat porsi pertama disterilkan, atau semua lewat adjustment?
7. Harga jual panen dari penjualan, master harga, atau input manual?
8. Pembelian bahan fruiting tetap membuat dokumen pembelian tanpa stok, atau
   model “pembelian langsung beban” terpisah?

---

## 15. Langkah pertama yang disarankan

Mulai dari **Fase 1** karena:

- tidak mengubah perhitungan HPP,
- migrasi aditif,
- menjadi fondasi untuk semua fase berikutnya,
- bisa diuji tanpa menyentuh alur lot.

Urutan kerja Fase 1:

1. Tambah `Material.cost_role`.
2. Tambah `Machine.category`.
3. Perluas jenis energi.
4. Tambah fase `FRUITING`.
5. Sesuaikan form dan tampilan.
6. Buat migrasi.
7. Jalankan tes fokus.
8. Laporkan hasil sebelum lanjut Fase 2.

---

## 16. Status

| Fase | Status |
|---|---|
| 0 — Baseline | Selesai |
| 1 — Fondasi master data | Selesai |
| 2 — Overhead bahan | Selesai |
| 3 — Mixing/Logging | Selesai |
| 4 — Sterilisasi sebagian | Selesai |
| 5 — Inokulasi/Harvest | Selesai |
| 6 — Pool overhead/fruiting | Selesai |
| 7 — Late cost | Selesai |
| 8 — Format Rupiah | Selesai |

Jangan menandai fase “selesai” tanpa migrasi, tes, dan pemeriksaan manual yang
benar-benar dijalankan.
