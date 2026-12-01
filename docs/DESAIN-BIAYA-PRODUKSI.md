# Desain Biaya Produksi dan Overhead — MP Mushroom / Shroomery


> **Status: rancangan target, bukan laporan implementasi.** Sebagian aturan
> sudah berjalan (lihat STATUS.md); model yang belum ada ditandai di
> bagian 20–21. Kode dan tes tetap menjadi acuan.
Dibuat: **2026-11-13**  
Status: **rancangan target; lihat §21**  
Dokumen acuan: `docs/CATATAN-INDUK.md`

Dokumen ini merinci aturan biaya produksi, overhead bahan, overhead mesin,
overhead produksi, overhead fruiting, dan alur HPP dari Mixing sampai Panen.
Dokumen ini adalah hasil diskusi dengan pemilik proyek. Status implementasi
kode dirangkum di §21; bagian desain tetap menjadi acuan aturan bisnis.

Label yang dipakai mengikuti `CATATAN-INDUK.md`:

- **[KEPUTUSAN]** — sudah diputuskan pemilik.
- **[SARAN]** — usulan teknis, perlu konfirmasi sebelum dijadikan dasar kode.
- **[TERBUKA]** — masih menunggu keputusan atau perlu diputuskan saat implementasi.
- **[ILUSTRASI]** — angka contoh, bukan data kebun nyata.

---

## 0. Ringkasan keputusan

| No | Area | Keputusan |
|---|---|---|
| 1 | Overhead bahan | Bahan penunjang/pendukung habis pakai dari master Material, dicatat sebagai pemakaian dan **mengurangi stok** |
| 2 | Mixing | Batch biaya; qty baglog hanya **estimasi dari resep**, belum final |
| 3 | Logging | Qty baglog aktual dicatat di sini; lot yang sama berubah fase menjadi `LOGGED` |
| 4 | Hubungan Mixing–Logging | Satu lot mixing menghasilkan satu batch logging |
| 5 | Sterilisasi | Boleh sebagian; sisa baglog tetap di lot yang sama |
| 6 | SterilizationInput | Menyimpan `qty`, `unit_cost`, dan `total_cost` sebagai snapshot |
| 7 | Satu run sterilisasi | Boleh mencampur beberapa lot; biaya input dirata-ratakan tertimbang |
| 8 | Overhead produksi | Dialokasikan **per baglog** |
| 9 | Overhead fruiting | Dialokasikan **per kg panen per bulan** |
| 10 | Bahan fruiting | Pembelian bulan itu langsung menjadi beban fruiting; **tidak masuk stok** |
| 11 | Pembelian bahan produksi | Tetap menambah stok seperti sekarang |
| 12 | Harga energi | Global per **jenis energi**, bukan per mesin |
| 13 | Jenis energi | Listrik, Solar, Bensin, BBG (Tabung; 1 tabung = 3 kg), Kayu Bakar, Lainnya |
| 14 | Penyusutan mesin | Tetap masuk overhead produksi bulanan, bukan overhead mesin per fase |
| 15 | Tenaga kerja | Level A: biaya bulanan per kategori, belum modul HR penuh |
| 16 | Harvest | Memakai biaya penuh dari Mixing sampai Inokulasi |
| 17 | Late cost | Provisional → final; sesuaikan stok bila masih ada, bebankan ke periode ditemukan bila sudah terjual |
| 18 | Menu Pembelian | Dihapus dari sidebar; menjadi tab di halaman Bahan Baku |
| 19 | Form pembelian | Tidak dibuat sekarang; desain ulang menyusul |
| 20 | Mesin Pompa/Sprayer | Non-produksi; biaya masuk pool fruiting |

---

## 1. Tujuan dan ruang lingkup

### 1.1 Tujuan

1. Menyatukan aturan biaya untuk semua fase produksi.
2. Memisahkan dengan jelas:
   - bahan langsung,
   - overhead bahan,
   - overhead mesin,
   - overhead produksi,
   - overhead fruiting.
3. Membuat HPP per baglog dapat dihitung dari Mixing sampai Inokulasi, lalu
   dibawa ke Panen.
4. Menjaga jejak audit: snapshot biaya tidak ditimpa; koreksi memakai
   penyesuaian tercatat.
5. Menghindari double counting antara biaya mesin, overhead produksi, dan
   overhead fruiting.

### 1.2 Di luar ruang lingkup dokumen ini

- Integrasi payroll/absensi ke HPP dan perluasan modul HR. Modul HR dasar sudah
  ada (`Employee`, `Attendance`, `Payroll`, `Leave`), tetapi belum dipakai
  sebagai sumber biaya produksi.
- Akuntansi umum dan laporan keuangan formal.
- Redesign form pembelian. Form pembelian akan didesain ulang pada pekerjaan
  terpisah.

### 1.3 Kondisi saat ini dan gap

| Area | Kondisi saat ini | Gap terhadap desain |
|---|---|---|
| Mixing | Bahan langsung + input manual `machine_overhead`; `MachineUsage` proses “Mixing” menambah `lot.machine_overhead` | Qty baglog dipaksa final padahal belum ada; input manual dan otomatis bisa double counting |
| Logging | Bahan plastik/bahan logging + snapshot `lot.machine_overhead` dari mixing | Overhead mesin logging tidak dikapitalisasi; snapshot bisa tertinggal saat biaya mixing berubah |
| Sterilisasi | Input manual `cost_per_baglog`; `MachineUsage` sterilisasi tidak masuk HPP | Biaya tidak dipecah menjadi bahan/overhead mesin; pemakaian mesin tidak dikapitalisasi |
| Inokulasi | Input manual `support_materials_total`; `MachineUsage` tidak masuk HPP | Bahan penunjang tidak berbasis pemakaian stok; overhead mesin tidak dikapitalisasi |
| Overhead produksi | Pool bulanan dialokasikan ke lot `MIXED` berdasarkan `qty_in` | Basis qty belum final; alokasi belum memakai qty logging aktual |
| Harvest | `Harvest.hpp_per_kg` memakai `lot.unit_cost` | Biaya logging tidak ikut ke `lot.unit_cost`, sehingga HPP panen bisa kurang |
| Late cost | `MachineUsageAdjustment` dan true-up overhead sudah ada sebagian | `BaglogLogging` tidak ikut diperbarui; lot `final` masih bisa berubah; belum ada penyesuaian terpadu untuk sterilisasi sebagian |
| Format Rupiah | Preset `rupiah` 0 desimal; `rp` satu-satunya formatter uang | Tampilan lama 2 desimal sudah dibersihkan pada Fase 8 |

---

## 2. Definisi biaya

| Istilah | Definisi |
|---|---|
| **Bahan langsung** | Bahan yang menjadi bagian produk dan dapat dilacak ke batch/fase, mis. serbuk, bekatul, plastik baglog, bibit F2. |
| **Overhead bahan** | Bahan penunjang habis pakai yang tidak menjadi bagian utama produk, mis. alkohol, sarung tangan, masker, lakban, desinfektan. |
| **Overhead mesin** | Biaya energi mesin dan biaya mesin lain yang dapat dilacak ke fase, mis. listrik mixer, solar steamer. |
| **HPP Produksi** | Akumulasi bahan langsung + overhead bahan + overhead mesin sampai Inokulasi, dibagi baglog selamat. |
| **Overhead Produksi** | Biaya periode yang mendukung produksi baglog: sewa lahan, internet, listrik non-mesin, penyusutan mesin, tenaga kerja produksi. Dialokasikan per baglog. |
| **Overhead Fruiting** | Biaya periode kumbung: insektisida, pestisida, pupuk, energi pompa/sprayer, sewa kumbung, tenaga kerja fruiting. Dialokasikan per kg panen. |
| **HPP Penuh per baglog** | HPP Produksi per baglog + Overhead Produksi per baglog. |
| **HPP Panen per kg** | (baglog dipanen × HPP Penuh per baglog) / kg panen, ditambah Overhead Fruiting per kg. |
| **Late cost** | Biaya yang baru diketahui setelah transaksi produksi selesai, mis. tagihan listrik bulan lalu yang baru datang. |

### 2.1 Rumus pokok

```text
HPP Produksi per baglog
  = total biaya sampai Inokulasi / qty_out Inokulasi

Overhead Produksi per baglog
  = pool overhead produksi bulan itu / qty baglog logging bulan itu

HPP Penuh per baglog
  = HPP Produksi per baglog + Overhead Produksi per baglog

Overhead Fruiting per kg
  = pool overhead fruiting bulan itu / total kg panen bulan itu

HPP Panen per kg
  = (baglog dipanen × HPP Penuh per baglog) / kg panen
    + Overhead Fruiting per kg

Profit per kg
  = harga jual per kg - HPP Panen per kg

Profit per baglog
  = yield (kg/baglog) × profit per kg
```

Contoh pemilik:

```text
Yield = 45.000 kg / 150.000 baglog = 0,3 kg/baglog
Harga jual = Rp20.000/kg
Revenue per baglog = 0,3 × 20.000 = Rp6.000

HPP Produksi per baglog = Rp1.500
Overhead Produksi per baglog = Rp1.000
HPP Penuh per baglog = Rp2.500

Profit per baglog = 6.000 - 2.500 = Rp3.500
```

Catatan: jika `HPP Penuh per baglog` sudah Rp2.500, jangan mengurangi overhead
Rp1.000 lagi. Overhead fruiting dihitung terpisah per kg panen. Contoh di atas
belum memasukkan overhead fruiting; jika ada, profit per baglog dikurangi lagi
sebesar `yield × overhead fruiting per kg`.

Jika angka Rp1.000 pada contoh pemilik sebenarnya sudah mencakup overhead
produksi dan overhead fruiting, maka angka itu adalah total overhead. Dalam
desain ini komponennya tetap dipisah agar bisa dilacak dan dialokasikan ke
dasar yang berbeda (baglog vs kg panen).

---

## 3. Alur produksi target

```text
Mixing (batch biaya, qty estimasi)
   ↓
Logging (qty aktual, lot menjadi LOGGED)
   ↓
Sterilisasi (boleh sebagian, satu run boleh beberapa lot)
   ↓
Inokulasi (dibagi per jenis jamur)
   ↓
Inkubasi
   ↓
Fruiting (non-produksi, pool overhead fruiting)
   ↓
Panen (kg)
```

| Tahap | Objek biaya | Qty | Komponen biaya | Output |
|---|---|---|---|---|
| **Mixing** | Lot `MIXED` / batch mixing | Estimasi resep, belum final | Bahan langsung + overhead mesin | Lot `MIXED` |
| **Logging** | `BaglogLogging` + lot yang sama | Qty aktual + reject | Biaya mixing dibawa + bahan logging + overhead logging | Lot `LOGGED` |
| **Sterilisasi** | `SterilizationRun` | Porsi qty per lot | Porsi biaya logging + bahan/overhead sterilisasi | Lot `STERILIZED` |
| **Inokulasi** | `InoculationRun` / `InoculationBatch` | Porsi qty per lot | Porsi biaya steril + bibit + bahan penunjang + overhead | Lot `INOCULATED` |
| **Fruiting** | Pool overhead fruiting | — | Bahan fruiting + mesin non-produksi + sewa + tenaga kerja | Overhead per kg |
| **Panen** | `Harvest` | Kg | HPP Penuh + overhead fruiting | HPP per kg, profit |

---

## 4. Fase Mixing

### 4.1 Prinsip [KEPUTUSAN]

Mixing adalah **batch biaya**, bukan batch baglog final.

- Yang dicatat: pemakaian bahan langsung dan overhead mesin.
- Qty baglog hanya estimasi dari resep. Angka ini dipakai untuk perencanaan,
  bukan untuk HPP final.
- Belum ada reject baglog di Mixing. Reject baglog baru ada saat Logging
  sampai transfer baglog.
- HPP per baglog belum final. `unit_cost` lot boleh bersifat sementara atau 0
  sampai Logging.

### 4.2 Komponen biaya

```text
Mixing total
  = bahan langsung
  + overhead mesin (pemakaian mesin fase mixing)
```

### 4.3 Data yang dicatat

- `Lot` fase `MIXED`.
- `LotMaterial` untuk bahan langsung dari resep.
- `MachineUsage` fase mixing.
- `MaterialMovement` untuk setiap pemakaian bahan (stok keluar).
- Qty estimasi dari resep disimpan terpisah dari qty aktual, mis.
  `estimated_baglog_qty`.

### 4.4 Yang tidak dilakukan di Mixing

- Tidak mengalokasikan overhead produksi.
- Tidak mencatat bahan penunjang; bahan penunjang dicatat pada fase Inokulasi.
- Tidak menghitung HPP final per baglog.
- Tidak mencatat reject baglog.
- Tidak mengizinkan sterilisasi sebelum Logging.

---

## 5. Fase Logging

### 5.1 Prinsip [KEPUTUSAN]

Logging adalah titik pertama qty baglog aktual diketahui.

- Satu lot mixing menghasilkan **satu** batch logging.
- Qty aktual baglog dicatat di sini, bersama reject.
- Lot yang sama berubah fase dari `MIXED` menjadi `LOGGED`.
- `BaglogLogging` menjadi dokumen yang memfinalkan biaya lot.
- Setelah `LOGGED`, lot tersedia untuk sterilisasi.

### 5.2 Komponen biaya

```text
Logging total
  = Mixing total
  + bahan langsung logging (plastik/preset, bahan tambahan)
  + overhead bahan logging
  + overhead mesin logging
```

### 5.3 Perhitungan

```text
qty_out logging = qty_aktual - reject_logging

HPP per baglog
  = Logging total / qty_out logging
```

### 5.4 Data yang dicatat

- `BaglogLogging`:
  - qty baglog aktual,
  - reject,
  - qty_out,
  - biaya mixing yang dibawa,
  - bahan langsung logging,
  - overhead bahan logging,
  - overhead mesin logging,
  - total biaya,
  - unit cost.
- Update `Lot`:
  - qty aktual,
  - reject,
  - qty_out,
  - fase `LOGGED`,
  - total cost,
  - unit cost,
  - komponen biaya (bila disimpan).
- `MaterialMovement` untuk pemakaian bahan logging.
- `MachineUsage` fase logging.

### 5.5 Reject

- Reject baglog dicatat di Logging sampai transfer baglog.
- Reject harus difinalkan sebelum lot masuk sterilisasi.
- Jika reject ditemukan setelah sebagian lot disterilkan, gunakan penyesuaian
  tercatat, bukan menimpa snapshot lama.

### 5.6 Overhead produksi

Overhead produksi dialokasikan di Logging, karena qty baglog aktual baru ada di
sini. Setelah dialokasikan, biaya dibawa maju lewat `unit_cost`.

---

## 6. Fase Sterilisasi

### 6.1 Prinsip [KEPUTUSAN]

- Sumber sterilisasi adalah lot `LOGGED` yang masih punya saldo.
- Lot boleh diproses sebagian.
- Satu run boleh memuat beberapa lot.
- Sisa lot tetap di lot asal, tidak dipecah menjadi lot anak.
- Biaya input dihitung dari porsi qty × unit cost lot sumber.
- Jika beberapa lot masuk satu run, biaya input dirata-ratakan tertimbang.

### 6.2 Kasus kapasitas steamer

Contoh [ILUSTRASI]:

```text
LOG-001: 300 baglog
Total biaya: Rp4.500.000
Unit cost: Rp15.000/baglog

Steamer capacity: 200 baglog

SR-001 mengambil 200 baglog dari LOG-001:
  biaya input       = 200 × Rp15.000 = Rp3.000.000
  biaya sterilisasi = Rp1.000.000
  total             = Rp4.000.000
  output 200 baglog = Rp20.000/baglog

Sisa LOG-001:
  100 baglog × Rp15.000 = Rp1.500.000

SR-002 mengambil 100 baglog sisa:
  biaya input       = 100 × Rp15.000 = Rp1.500.000
  biaya sterilisasi = Rp500.000
  total             = Rp2.000.000
  output 100 baglog = Rp20.000/baglog
```

Jika satu run mencampur beberapa lot:

```text
SR-003 mengambil:
  100 baglog dari LOG-001 @ Rp15.000 = Rp1.500.000
  100 baglog dari LOG-002 @ Rp16.000 = Rp1.600.000
  total input = Rp3.100.000
  rata-rata tertimbang = Rp15.500/baglog

Tambah biaya sterilisasi, lalu bagi qty_out.
```

### 6.3 Data yang dicatat

- `SterilizationRun`:
  - kapasitas,
  - qty_in,
  - reject,
  - qty_out,
  - total biaya,
  - unit cost,
  - loss memo.
- `SterilizationInput`:
  - lot sumber,
  - qty,
  - **snapshot `unit_cost`**,
  - **snapshot `total_cost`**.
- `Lot` output fase `STERILIZED`.
- `MaterialMovement` untuk bahan sterilisasi.
- `MachineUsage` fase sterilisasi.

### 6.4 Aturan UI

- Dropdown lot menampilkan saldo tersisa.
- Input qty dibatasi:
  ```text
  min(sisa lot, kapasitas steamer - qty yang sudah dipilih)
  ```
- Sisa lot tetap tampil sampai saldo 0.
- Lot dengan saldo 0 ditandai habis atau disaring dari daftar.

### 6.5 Reject

- Reject dicatat per run sterilisasi.
- Reject menaikkan HPP unit yang selamat.
- Nilai reject hanya memo, tidak dijumlahkan dua kali.
- Sisa lot sumber tidak terpengaruh reject run lain.

### 6.6 Late cost pada sterilisasi sebagian

- Porsi yang sudah diproses memiliki snapshot biaya di `SterilizationInput`.
- Jika ada true-up setelah sebagian diproses, jangan menimpa snapshot lama.
- Buat penyesuaian:
  - sisa lot sumber disesuaikan bila masih ada;
  - output lot sterilisasi disesuaikan bila masih di stok;
  - bila sudah diinokulasi/dipanen, ikuti kebijakan late cost.

---

## 7. Fase Inokulasi

### 7.1 Prinsip

- Sumber: lot `STERILIZED` dengan saldo.
- Lot steril boleh dipakai sebagian.
- Output dibagi per jenis jamur.
- Biaya input + bibit + bahan penunjang + overhead inokulasi dibagi ke output.

### 7.2 Komponen biaya

```text
Inokulasi total
  = porsi biaya lot steril
  + bibit F2 (botol × HPP botol)
  + bahan penunjang inokulasi
  + overhead mesin inokulasi
```

### 7.3 Data yang dicatat

- `InoculationRun`.
- `InoculationBatch` per jenis.
- `MaterialMovement` untuk bahan penunjang.
- `MachineUsage` fase inokulasi.
- `Lot` output fase `INOCULATED`.
- `IncubationRecord`.

### 7.4 Biaya bahan penunjang

- Bahan penunjang dicatat sebagai pemakaian bahan (`PhaseMaterialUsage`),
  bukan satu angka manual `support_materials_total`.
- Jika masih perlu biaya lain yang tidak tercatat sebagai bahan, sediakan field
  “biaya penunjang lainnya” dengan alasan.
- Alokasi ke beberapa output batch sebanding qty.

---

## 8. Fruiting dan Panen

### 8.1 Fruiting adalah non-produksi [KEPUTUSAN]

- Pompa dan Sprayer dipakai saat fruiting sebagai penyemprot.
- Biayanya **tidak masuk HPP Produksi baglog**.
- Biaya fruiting masuk pool **Overhead Fruiting**.
- Bahan fruiting: insektisida, pestisida, pupuk, dan bahan penunjang lain.

### 8.2 Pool overhead fruiting

Isi pool:

- Insektisida.
- Pestisida.
- Pupuk.
- Energi pompa/sprayer.
- Sewa kumbung.
- Tenaga kerja fruiting.

Dasar alokasi [KEPUTUSAN]:

```text
Overhead Fruiting per kg
  = total pool fruiting bulan itu / total kg panen bulan itu
```

### 8.3 Harvest

`Harvest` menyimpan:

- lot,
- tanggal panen,
- kg panen,
- jumlah baglog dipanen,
- lokasi/kumbung,
- snapshot `overhead_fruiting_per_kg`,
- harga jual per kg bila tersedia.

Rumus:

```text
HPP Panen per kg
  = (baglog dipanen × HPP Penuh per baglog) / kg panen
    + overhead fruiting per kg
```

### 8.4 Profit

```text
Profit per kg = harga jual per kg - HPP Panen per kg
Profit per baglog = yield × profit per kg
```

Sumber harga jual masih **[TERBUKA]**:
- harga jual aktual dari transaksi penjualan,
- harga master per jenis jamur,
- input manual di form panen.

---

## 9. Overhead bahan

### 9.1 Klasifikasi bahan [KEPUTUSAN]

Tambahkan field di master Material:

```text
cost_role = direct | supporting
```

- `direct` — bahan langsung.
- `supporting` — bahan penunjang/overhead bahan.
- Default `direct` agar data lama tidak berubah.

Filter bahan penunjang:

```text
cost_role = supporting
production_phase = fase yang sedang dicatat
```

Alternatif `material_type = "Bahan Penunjang"` tidak dipakai karena teks bebas
rawan salah ketik.

### 9.2 Alur pencatatan

1. Form fase menampilkan bagian “Bahan penunjang”.
2. Dropdown hanya berisi bahan `supporting` untuk fase tersebut.
3. User mengisi qty.
4. Sistem memanggil `prepare_material_consumption()`:
   - mengunci baris bahan,
   - mengecek saldo,
   - mengambil harga rata-rata berjalan.
5. Sistem membuat `PhaseMaterialUsage`.
6. Sistem membuat `MaterialMovement` bertipe `consumption` → stok berkurang.
7. Total biaya masuk komponen `material_overhead` fase.
8. Jika satu pemakaian menghasilkan beberapa output, alokasikan proporsional
   qty.

### 9.3 Model data yang diusulkan [SARAN]

```text
PhaseMaterialUsage
- phase
- cost_object (lot / logging / sterilization run / inoculation run)
- material
- quantity
- unit_cost
- total_cost
- is_overhead
- created_at
```

`MaterialMovement` tetap menjadi ledger stok append-only. `PhaseMaterialUsage`
menjadi jembatan audit antara stok dan objek biaya fase.

### 9.4 Bahan fruiting: pengecualian [KEPUTUSAN]

- Bahan fruiting tetap ada di master Material untuk dipilih.
- Pembelian bahan fruiting **tidak menambah stok**.
- Nilai pembelian langsung menjadi baris Overhead Fruiting bulan tersebut.
- Pembelian tetap tercatat sebagai dokumen untuk audit.
- Pembelian bahan produksi tetap menambah stok.

---

## 10. Overhead mesin

### 10.1 Form mesin target

Form dibagi dua bagian.

#### Bagian 1 — Data Mesin & Biaya Overhead Dasar

| Field | Model | Catatan |
|---|---|---|
| Nama Mesin | `Machine.name` | Unik per tenant |
| Kategori Mesin | `Machine.category` | Mixer, Press Baglog, Steamer, Pompa, Sprayer, Lainnya |
| Jenis Energi | `Machine.energy_type` | Listrik, Solar, Bensin, BBG, Kayu Bakar, Lainnya |
| Satuan | `Machine.consumption_unit` | Otomatis dari jenis energi; bebas untuk Lainnya |
| Konsumsi per Jam | `Machine.consumption_per_hour` | Label dinamis |
| Harga Energi | `MachineRate.rate_per_unit` + `effective_from` | Bukan field langsung di `Machine` |

#### Bagian 2 — Data Penyusutan Mesin

| Field | Model |
|---|---|
| Harga Perolehan | `Machine.purchase_cost` |
| Nilai Sisa | `Machine.residual_value` |
| Umur Ekonomis (Bulan) | `Machine.useful_life_months` |
| Mulai Digunakan | `Machine.in_service_date` |

### 10.2 Kategori mesin

| Kategori | Fase default |
|---|---|
| Mixer | Mixing |
| Press Baglog | Logging |
| Steamer | Sterilisasi |
| Pompa | Fruiting (non-produksi) |
| Sprayer | Fruiting (non-produksi) |
| Lainnya | Tidak ada default; pilih saat pemakaian |

Kategori menentukan default, bukan mengunci fase. `MachineUsage` tetap menyimpan
fase secara eksplisit.

### 10.3 Jenis energi dan satuan

| Jenis Energi | Satuan | Catatan |
|---|---|---|
| Listrik | kWh | Harga global |
| Solar | Liter | Harga global per jenis |
| Bensin | Liter | Harga global per jenis |
| BBG | Tabung | 1 tabung = 3 kg; harga per tabung |
| Kayu Bakar | Paket | Harga per paket |
| Lainnya | Bebas | User menentukan satuan |

### 10.4 Harga energi [KEPUTUSAN]

- Harga global per **jenis energi + satuan + berlaku mulai**.
- Tidak ada harga berbeda per mesin untuk jenis energi yang sama.
- Harga disimpan di `MachineRate`.
- Saat harga berubah, buat baris baru; jangan menimpa harga lama.
- `MachineUsage` menyimpan snapshot `rate_per_unit`.

### 10.5 Pencatatan pemakaian mesin

Alur:

1. User memilih mesin.
2. Fase otomatis dari kategori, bisa diubah.
3. User memilih objek biaya: lot mixing, batch logging, run sterilisasi, atau
   run inokulasi.
4. User mengisi tanggal, durasi jam, dan konsumsi aktual (opsional).
5. Sistem menghitung:

```text
konsumsi = konsumsi aktual (jika diisi)
           atau consumption_per_hour × durasi

biaya = konsumsi × tarif
```

6. Biaya masuk komponen `machine_overhead` fase.
7. Untuk Pompa/Sprayer, biaya masuk pool Overhead Fruiting, bukan HPP Produksi.

### 10.6 Field `MachineUsage`

Tambahan yang diusulkan:

- `phase` — mixing, logging, sterilization, inoculation, fruiting.
- `energy_type` — snapshot jenis energi.
- `is_production` — true untuk fase produksi, false untuk fruiting.
- `cost_object` — tautan ke objek biaya fase.
- `rate_per_unit`, `consumption_quantity`, `consumption_unit` — sudah ada.
- `total_cost`, `cost_per_baglog` — sudah ada.

Sifat append-only dipertahankan.

### 10.7 Input manual overhead mesin

- Input manual “Overhead mesin” di form Mixing dan Logging **dihapus**.
- Jika ada mesin yang tidak tercatat, sediakan “Overhead mesin lainnya” dengan
  alasan, agar tidak double counting.

### 10.8 Penyusutan

- Penyusutan tetap masuk Overhead Produksi bulanan.
- Snapshot `MachineDepreciation` dibuat saat tutup bulan.
- Rumus: `(harga perolehan - nilai sisa) / umur ekonomis`.
- Bulan pertama dihitung prorata harian.

### 10.9 Rekonsiliasi tagihan energi

- Tagihan aktual direkonsiliasi terhadap total pemakaian tercatat untuk jenis
  energi/satuan dan rentang tanggal yang sama.
- Selisih biaya dibagi menurut proporsi kuantitas pemakaian.
- Selisih disimpan sebagai `MachineUsageAdjustment` append-only.
- Lot yang masih ada disesuaikan; lot yang sudah final mengikuti kebijakan late
  cost.

---

## 11. Overhead produksi (umum)

### 11.1 Isi pool

- Sewa lahan.
- Internet.
- Listrik non-mesin.
- Penyusutan mesin.
- Tenaga kerja produksi.
- Biaya administrasi produksi.

### 11.2 Dasar alokasi [KEPUTUSAN]

```text
Overhead Produksi per baglog
  = total pool produksi bulan itu / qty baglog logging bulan itu
```

- Dasar qty: `qty_in` baglog logging (bukan `qty_out`), supaya reject ikut
  menanggung overhead dan HPP unit tetap dibagi `qty_out`.
- Alokasi dilakukan sekali di Logging, lalu dibawa maju lewat `unit_cost`.
- Tidak dialokasikan ulang di Sterilisasi/Inokulasi untuk menghindari double
  counting.

### 11.3 Provisional dan final

1. **Provisional** — pakai tarif final bulan sebelumnya.
2. **Final** — saat tutup bulan, hitung pool aktual dan tarif final.
3. **True-up** — selisih diterapkan ke lot.
4. Jika lot masih di stok, nilai disesuaikan.
5. Jika lot sudah terjual/dipanen, selisih masuk kebijakan late cost.

### 11.4 Listrik non-mesin

Rumus konsep:

```text
Listrik non-mesin = tagihan listrik - biaya listrik mesin
```

Agar tidak mencampur selisih kuantitas dan tarif, pisahkan dua langkah:

**Langkah 1 — rekonsiliasi biaya mesin.**

```text
biaya mesin seharusnya = kWh mesin × tarif aktual
selisih mesin = biaya mesin seharusnya - biaya mesin tercatat
```

Selisih mesin menjadi penyesuaian `MachineUsage`.

**Langkah 2 — hitung listrik non-mesin.**

```text
kWh non-mesin = kWh tagihan - kWh mesin
biaya non-mesin = kWh non-mesin × tarif rata-rata aktual
```

Contoh [ILUSTRASI]:

```text
Tagihan Januari   : 12.000 kWh, Rp18.000.000 → Rp1.500/kWh
Mesin tercatat    : 8.000 kWh
Listrik non-mesin : 4.000 kWh × Rp1.500 = Rp6.000.000

Jika tarif aktual Rp1.600/kWh:
  biaya mesin seharusnya = 8.000 × Rp1.600 = Rp12.800.000
  selisih mesin          = Rp800.000
  listrik non-mesin      = 4.000 × Rp1.600 = Rp6.400.000
```

Jika hasil non-mesin negatif, itu indikasi data salah. Jangan membuat overhead
negatif; tandai error dan minta koreksi pemakaian mesin.

### 11.5 Tenaga kerja [KEPUTUSAN: Level A]

- Input total biaya tenaga kerja per bulan per kategori.
- Kategori:
  - Tenaga kerja produksi → Overhead Produksi.
  - Tenaga kerja fruiting → Overhead Fruiting.
  - Tenaga kerja administrasi → Overhead Produksi atau pool administrasi.
- Modul HR dasar sudah ada (`Employee`, `Attendance`, `Payroll`, `Leave`),
  tetapi desain ini belum mengaitkan payroll ke overhead.
- Integrasi payroll/absensi ke HPP ditunda sampai alur biaya stabil.
- Modul HR penuh tidak termasuk ruang lingkup dokumen ini.

### 11.6 Bulan tanpa baglog logging [TERBUKA]

Jika tidak ada baglog logging dalam satu bulan, pool tidak bisa dibagi per
baglog. Pilihan:
- bawa pool ke bulan berikutnya;
- bebankan sebagai biaya periode;
- gunakan estimasi/resep.

Perlu keputusan saat implementasi.

### 11.7 Mixing dan Logging beda bulan [TERBUKA]

Jika mixing terjadi bulan A dan logging bulan B:
- biaya mixing tetap dibawa ke lot;
- overhead produksi dialokasikan di bulan B (bulan logging);
- perlu aturan eksplisit untuk laporan per bulan.

---

## 12. Overhead fruiting

### 12.1 Isi pool

- Insektisida.
- Pestisida.
- Pupuk.
- Energi pompa/sprayer.
- Sewa kumbung.
- Tenaga kerja fruiting.

### 12.2 Alokasi [KEPUTUSAN]

```text
Overhead Fruiting per kg
  = total pool fruiting bulan itu / total kg panen bulan itu
```

- `Harvest` menyimpan snapshot `overhead_fruiting_per_kg`.
- Jika pool final berubah setelah panen, gunakan kebijakan late cost.
- Alokasi per kg, bukan per baglog, karena biaya fruiting lebih terkait hasil
  panen.

### 12.3 Bahan fruiting

- Pembelian bulan itu langsung menjadi beban.
- Tidak menambah stok.
- Tetap tercatat sebagai dokumen pembelian.
- Bahan produksi tetap menambah stok.

---

## 13. Late cost

### 13.1 Definisi

Late cost adalah biaya yang baru diketahui setelah transaksi produksi selesai.
Contoh:

- Tagihan listrik Januari baru datang Februari.
- Harga BBM berubah dan invoice baru diterima bulan berikutnya.
- Biaya perbaikan mesin.
- Tagihan sewa terlambat.
- Koreksi penyusutan.

### 13.2 Kebijakan [KEPUTUSAN]

1. Snapshot biaya tidak pernah ditimpa.
2. Selisih dibuat sebagai penyesuaian dengan alasan dan tanggal.
3. Jika lot masih di stok → nilai lot disesuaikan.
4. Jika lot sudah dipanen/dijual → selisih dicatat sebagai “selisih HPP” di
   periode saat ditemukan.
5. Lot `final` tidak boleh diubah diam-diam.
6. Untuk sterilisasi sebagian, snapshot `SterilizationInput` melindungi porsi
   yang sudah diproses.

### 13.3 Contoh

```text
Januari:
  1.000 baglog, estimasi listrik Rp1.500/baglog

Februari:
  aktual Rp1.700/baglog
  selisih Rp200/baglog

Jika 400 baglog masih di stok:
  400 × Rp200 = Rp80.000 → tambah nilai persediaan

Jika 600 baglog sudah dijual:
  600 × Rp200 = Rp120.000 → beban "selisih HPP" Februari
```

### 13.4 Mekanisme yang sudah ada

- `MachineUsageAdjustment` untuk selisih tagihan energi.
- `close_overhead_month()` untuk true-up overhead produksi.
- `Lot.cost_status` untuk status provisional/final.

Kekurangan sebelum Fase 7 (sudah diperbaiki):
- `BaglogLogging` snapshot bisa tertinggal setelah biaya mixing berubah.
- Lot `final` masih bisa berubah.
- Harvest memakai `lot.unit_cost`, sedangkan `BaglogLogging.unit_cost` bisa
  berbeda.
- Belum ada penyesuaian terpadu untuk sterilisasi sebagian.

### 13.5 Implementasi Fase 7

- `CostAdjustment` adalah catatan append-only dengan tepat satu target: lot,
  logging baglog, input sterilisasi, panen, atau periode overhead. Baris ini
  menyimpan nilai bertanda, nilai yang dikapitalisasi, nilai yang dibebankan,
  qty stok/terproses, alasan, tanggal biaya, tanggal pengakuan, referensi, dan
  pengguna pencatat.
- Porsi lot yang masih stok menambah nilai persediaan. Porsi yang sudah
  diproses ke sterilisasi/inokulasi atau sudah dipanen tidak menimpa snapshot
  historis; selisihnya menjadi beban pada periode ditemukan.
- `Harvest.cost_per_baglog` membekukan HPP per baglog saat panen sehingga
  penyesuaian lot berikutnya tidak mengubah HPP/laba historis.
- `Lot.save()` menolak perubahan biaya pada lot final kecuali melalui jalur
  resmi yang tercatat (penyesuaian biaya, logging, true-up overhead,
  rekonsiliasi energi, pemakaian mesin).
- Migrasi `produksi.0041_phase7_late_cost` membuat model tersebut, menambah
  snapshot panen, dan mem-backfill data panen lama.

---

## 14. Perubahan model data yang diusulkan

Tabel ini adalah ringkasan konsep, bukan instruksi migrasi final.

| Model | Perubahan | Alasan |
|---|---|---|
| `Material` | Tambah `cost_role` (`direct`/`supporting`) | Membedakan bahan langsung dan overhead bahan |
| `ProductionPhase` | Tambah `FRUITING` | Fase non-produksi untuk bahan/mesin fruiting |
| `Machine` | Tambah `category`; perluas `energy_type` | Kategori mesin dan jenis energi |
| `MachineRate` | Tetap global per jenis energi/satuan/berlaku mulai | Harga energi per jenis |
| `MachineUsage` | Tambah `phase`, `energy_type`, `is_production`, tautan objek biaya | Kapitalisasi per fase dan routing fruiting |
| `Lot` | Tambah fase `LOGGED`; qty estimasi vs aktual; komponen biaya | Mixing belum punya qty final |
| `BaglogLogging` | Rincian biaya mixing/logging/overhead; finalisasi lot | Logging menjadi titik HPP final |
| `SterilizationInput` | Tambah `unit_cost`, `total_cost` | Snapshot porsi biaya |
| `PhaseMaterialUsage` (baru) | Bahan per fase + objek biaya | Overhead bahan dan audit stok |
| Pool overhead | Pisahkan produksi dan fruiting, atau tambah `scope` | Mencegah double counting |
| `Harvest` | Snapshot overhead fruiting per kg; snapshot HPP per baglog; harga jual | Profit panen dan HPP historis |
| `CostAdjustment` (baru) | Target lot/logging/input sterilisasi/panen/periode overhead; nilai, pembagian, alasan, tanggal, pengguna | Late cost dan audit tanpa menimpa snapshot |
| `MaterialPurchase` | Penanda pembelian langsung beban untuk bahan fruiting | Bahan fruiting tidak masuk stok |

Catatan implementasi:
- `core/material_costing.py` dan `core/machine_costing.py` tetap menjadi
  tempat rumus murni.
- `tenancy/services.py` mengorkestrasi transaksi dan snapshot.
- Jangan menghitung biaya di view.
- Jangan mengedit migrasi yang sudah diterapkan.

---

## 15. Perubahan UI dan navigasi

### 15.1 Menu Pembelian [KEPUTUSAN]

- Menu “Pembelian” di sidebar dihapus.
- Halaman Bahan Baku punya dua tab:
  - **Daftar Bahan**
  - **Pembelian**
- Tombol “Buat Pembelian” tetap ada di halaman Bahan Baku.
- Form pembelian **tidak** didesain ulang sekarang. Desain ulang menyusul.

### 15.2 Form mesin

- Dua bagian: Data Mesin & Biaya Overhead Dasar; Data Penyusutan.
- Harga energi + berlaku mulai.
- Satuan otomatis dari jenis energi.
- Label dinamis: “Harga Solar”, “Konsumsi Solar/jam”, dst.
- Info BBG: 1 tabung = 3 kg.

### 15.3 Form logging

- Qty baglog aktual.
- Reject.
- Preset plastik.
- Bahan penunjang logging.
- Ringkasan biaya: mixing dibawa + bahan logging + overhead.

### 15.4 Form sterilisasi

- Pilih lot `LOGGED` dan qty porsi.
- Tampilkan sisa saldo.
- Batasi qty dengan kapasitas steamer.
- Boleh mencampur beberapa lot.
- Tampilkan biaya input per lot dan total.

### 15.5 Form overhead

- Overhead Produksi: baris kategori (sewa, internet, listrik non-mesin,
  penyusutan, tenaga kerja produksi).
- Overhead Fruiting: baris kategori (insektisida, pestisida, pupuk, energi
  pompa/sprayer, sewa kumbung, tenaga kerja fruiting).
- Status provisional/final.
- Aksi tutup bulan.

### 15.6 Format angka

Semua input uang memakai `AngkaInput`/`data-angka` dengan `preset="rupiah"`.
Tampilan memakai filter `rp`. Tidak ada formatter lokal.

---

## 16. Migrasi dan kompatibilitas data

### 16.1 Prinsip

- Migrasi baru boleh dibuat; migrasi yang sudah diterapkan jangan diedit.
- Perubahan harus aditif bila memungkinkan.
- Data historis tidak boleh berubah diam-diam.
- Lot `final` dipertahankan.
- Backup database sebelum migrasi.

### 16.2 Data lama

- Lot `MIXED` yang sudah punya `BaglogLogging`:
  - qty aktual diambil dari logging;
  - biaya logging dipetakan ke kolom baru;
  - fase menjadi `LOGGED`.
- Lot `MIXED` tanpa logging:
  - qty tetap dianggap estimasi;
  - fase tetap `MIXED`.
- Lot `STERILIZED` dan `INOCULATED`:
  - tetap seperti sekarang;
  - biaya historis tidak dihitung ulang.
- `Machine.energy_type = fuel`:
  - perlu dipetakan ke `solar` atau `bensin`; default saran `solar`.
- `MachineRate` lama:
  - tetap dipertahankan;
  - tambah jenis energi baru bila perlu.
- `BaglogLogging` lama:
  - `base_material_cost` dan `machine_overhead` dipetakan ke komponen baru;
  - jangan mengubah total historis tanpa penyesuaian tercatat.

### 16.3 Data yang belum bisa dipetakan otomatis

- Kategori mesin lama (belum ada).
- Bahan penunjang lama (belum ada `cost_role`).
- Overhead fruiting historis (belum ada pool).
- Harga jual panen historis.

Untuk data ini, sediakan default atau biarkan kosong, lalu minta input manual
bila diperlukan.

---

## 17. Rencana pengujian

Setiap logika biaya baru wajib punya tes dengan angka yang bisa dihitung tangan.

### 17.1 Kasus wajib

1. **Sterilisasi sebagian 300/200**
   - Lot 300 baglog @ Rp15.000.
   - Run 200, biaya sterilisasi Rp1.000.000.
   - Output 200 @ Rp20.000.
   - Sisa 100 @ Rp15.000.
   - Run berikutnya 100, biaya Rp500.000.
   - Output 100 @ Rp20.000.

2. **Satu run beberapa lot**
   - 100 @ Rp15.000 + 100 @ Rp16.000.
   - Rata-rata tertimbang Rp15.500.
   - Tambah biaya sterilisasi.

3. **Reject sterilisasi**
   - 200 masuk, 10 reject, 190 keluar.
   - Total biaya / 190.
   - Loss memo 10 × biaya per input.

4. **Overhead bahan**
   - Bahan penunjang 2 kg @ Rp50.000.
   - Stok berkurang 2 kg.
   - Biaya fase bertambah Rp100.000.

5. **Harga energi per jenis**
   - Solar Rp12.000/L vs Bensin Rp13.500/L.
   - Mesin 2 jam, konsumsi 1 L/jam.
   - Biaya solar Rp24.000; bensin Rp27.000.
   - Perubahan harga tidak mengubah usage lama.

6. **Overhead produksi per baglog**
   - Pool Rp150.000.000 / 150.000 baglog = Rp1.000.
   - True-up pool Rp180.000.000 / 150.000 = Rp1.200.
   - Selisih Rp200/baglog.

7. **Overhead fruiting per kg**
   - Pool Rp30.000.000 / 15.000 kg = Rp2.000/kg.
   - Panen 45.000 kg / 150.000 baglog = 0,3 kg/baglog.
   - Overhead fruiting per baglog = 0,3 × Rp2.000 = Rp600.

8. **Late cost**
   - 1.000 baglog, selisih Rp200/baglog.
   - 400 masih stok → tambah Rp80.000.
   - 600 sudah terjual → beban Rp120.000.

9. **Tenant isolation**
   - Lot, mesin, bahan, dan overhead tenant lain tidak boleh terpilih.

10. **Format Rupiah 0 desimal**
    - Tampilan `Rp 1.500`, bukan `Rp 1.500,00`.
    - Input `1.500` diterima; `1.500,00` setara dan diterima.
    - Input `1.500,50` ditolak karena uang 0 desimal.

### 17.2 Tes yang sudah ada

Tes terkait yang sudah ada antara lain:
- `tenancy/tests.py` — alur web, format angka, isolasi tenant.
- `tenancy/test_reconstructed_regressions.py` — regresi UI dan biaya.
- `core/test_inoculation.py`, `core/test_sterilization.py` — rumus murni.

Jangan mengklaim tes lulus tanpa menjalankannya.

---

## 18. Catatan konteks: format Rupiah 0 desimal

Ini **bukan bagian dari desain biaya**, tetapi penting dicatat agar tidak
menimbulkan kebingungan saat implementasi.

### 18.1 Keadaan yang diinginkan

- Preset `rupiah` sekarang **0 desimal**.
- Contoh tampilan: `Rp 1.500`, bukan `Rp 1.500,00`.
- Parser server menerima input dengan koma desimal. Nol di belakang
  (`1.500,00`) setara dengan `1.500`; desimal bernilai (`1.500,50`) ditolak
  untuk input uang.

### 18.2 Keadaan yang masih ada

- Sisa tampilan 2 desimal sudah diaudit dan diperbaiki pada Fase 8.
- Beberapa tes UI lama masih gagal karena aset CSS/menu, bukan karena format
  angka; kegagalan itu tidak terkait Fase 8.
- Angka non-uang memakai `num` dengan presisi sesuai satuan (maks. 6 desimal
  untuk takaran) dan membuang nol di belakang.

### 18.3 Aturan untuk pekerjaan baru

- Gunakan filter `rp` dan `AngkaField` dengan `preset="rupiah"` untuk uang.
- Gunakan `num` hanya untuk angka non-uang; jangan memakainya untuk uang.
- Jangan membuat formatter lokal.
- Jangan mengubah preset `rupiah` kembali ke 2 desimal.
- Jangan mengubah nilai `Decimal` hanya demi tampilan.
- Saat mengerjakan fitur baru, jangan menambah contoh format 2 desimal baru.

### 18.4 Status

- Perubahan preset ke 0 desimal sudah dilakukan.
- Audit dan perbaikan sisa tampilan 2 desimal **selesai** pada Fase 8.
- `rp` adalah satu-satunya formatter uang; `num` untuk non-uang.
- Tidak ada migrasi data; presisi tersimpan tidak diubah.

---

## 19. Pertanyaan teknis yang masih terbuka

Ini bukan keputusan bisnis yang belum dijawab, tetapi hal teknis yang perlu
diputuskan saat implementasi.

1. **Bulan overhead saat Mixing dan Logging beda bulan.** Pakai bulan logging
   atau bulan mixing?
2. **Bulan tanpa baglog logging.** Pool dibawa ke bulan berikutnya, dibebankan
   sebagai biaya periode, atau pakai estimasi?
3. **Cost locking sterilisasi sebagian.** Apakah lot dikunci saat porsi pertama
   disterilkan, atau semua penyesuaian lewat adjustment?
4. **Model `PhaseCost`.** Satu model generik dengan relasi objek biaya, atau
   field komponen di tiap model fase?
5. **Pool overhead.** Tambah `scope` di model overhead yang ada, atau buat model
   terpisah untuk produksi dan fruiting?
6. **`MachineUsage` cost object.** Generic foreign key atau FK eksplisit ke lot,
   logging, sterilization run, dan inoculation run?
7. **Harga jual panen.** Diambil dari penjualan, master harga, atau input manual?
8. **Bahan fruiting tanpa stok.** Apakah purchase record tetap dibuat tanpa
   `MaterialMovement`, atau ada model “pembelian langsung beban” terpisah?
9. **Data lama `energy_type = fuel`.** Default ke solar atau harus dipetakan
   manual per mesin?
10. **`BaglogLogging` lama.** Apakah biaya historis dihitung ulang atau
    dipertahankan sebagai snapshot?

---

## 20. Referensi kode

Seluruh model dan view berada di satu aplikasi `tenancy`:

- `core/material_costing.py`, `core/machine_costing.py`,
  `core/sterilization.py`, `core/inoculation.py` — rumus murni.
- `tenancy/models.py` — model yang ada: Material, MaterialMovement,
  MaterialBalance, MaterialPurchase, MixingBatch, BaglogLogging,
  ProductionMachine, MachineEnergyRate, SterilizationRun/Input,
  InoculationRun/Allocation, BaglogLocation/Rack, BaglogOrder/Invoice/Payment.
- `tenancy/material_stock.py`, `tenancy/purchases.py` — stok dan pembelian;
  `tenancy/view_modules/materials.py` — tampilan.
- `tenancy/mixing_batches.py`, `tenancy/logging_batches.py`,
  `tenancy/sterilization_runs.py`, `tenancy/inoculation_runs.py` — alur batch.
- `tenancy/services.py` — layanan bersama (fitur, cache).
- Model `CostAdjustment`, `Harvest`, `MachineUsage`, dan `OverheadPool` yang
  disebut di atas **belum ada**; itu target rancangan.

## 21. Status implementasi

| Bagian | Status |
|---|---|
| Desain aturan bisnis | sebagian berjalan, sebagian target |
| Perubahan model/migrasi | sebagian; migrasi terakhir `0035` |
| Perubahan layanan | sebagian (core costing, sterilisasi, inokulasi) |
| Perubahan UI | sebagian; form penyesuaian biaya belum dibuat |
| Tes | ada untuk rumus inti; lihat STATUS.md |
| Model late cost, panen, overhead pool | belum ada |

Jangan menandai bagian mana pun "selesai" tanpa perubahan kode dan tes yang
benar-benar dijalankan.
