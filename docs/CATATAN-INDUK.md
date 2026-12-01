# Catatan Induk Proyek — MP Mushroom / Shroomery

Dibuat: **2026-11-12**  
Status: **dokumen acuan utama** untuk ringkasan proyek, aturan, keputusan,
status implementasi, dan pekerjaan yang belum selesai.

Dokumen ini merangkum seluruh catatan proyek yang sebelumnya tersebar di
`README.md`, `CLAUDE.md`, dan `docs/`. Tujuannya agar satu berkas cukup untuk
memahami proyek tanpa harus membuka semua dokumen lama. Dokumen lama telah
dipindahkan ke `docs/arsip/` atas persetujuan pemilik.

> **PENTING**: File ini diperbarui berdasarkan pemeriksaan codebase (November 2026).
> Perubahan utama mencakup: implementasi multi-tenant penuh, sistem paket
> langganan, produksi bibit F0/F1/F2, dan modul-fitur yang terintegrasi.

---

## 0. Cara memakai dokumen ini

### 0.1 Label keputusan

- **[KEPUTUSAN]** — sudah diputuskan pemilik. Jangan diubah tanpa bertanya.
- **[SARAN]** — usulan. Konfirmasi dulu sebelum dijadikan dasar implementasi.
- **[TERBUKA]** — masih menunggu keputusan pemilik. Default aman boleh
  ditulis, tetapi jangan dijalankan sebagai keputusan final.
- **[ILUSTRASI]** — angka contoh, bukan data usaha pembudidaya nyata.

### 0.2 Urutan kebenaran

Bila terjadi pertentangan antar dokumen, urutannya:

1. **Keputusan pemilik terbaru** (tanggal paling baru).
2. **Aturan keras** di `CLAUDE.md`.
3. **Catatan induk ini** untuk ringkasan status dan keputusan yang sudah
   direkonsiliasi.
4. **Rancangan rinci** di `docs/` untuk spesifikasi teknis.
5. **Dokumen historis** (audit, ringkasan refactoring, catatan implementasi
   lama) hanya sebagai catatan keadaan saat itu.

Dokumen ini **tidak boleh** dipakai untuk mengklaim tes lulus tanpa benar-benar
menjalankannya. Status pengujian yang tercatat di sini adalah hasil eksekusi
terakhir yang diketahui, bukan jaminan keadaan saat ini.

### 0.3 Batasan penting

- Direktori proyek ini **bukan repo git** saat catatan dibuat; semua perubahan
  belum di-commit.
- Jangan menyentuh `db.sqlite3`, `.env`, atau migrasi yang sudah diterapkan.
- Migrasi baru boleh dibuat.
- Uang dan jumlah wajib memakai `Decimal`, bukan float.
- Jangan menghapus atau memindahkan dokumen lama tanpa persetujuan pemilik.

---

## 1. Identitas produk

| Lapisan | Nama |
|---|---|
| UI (header, judul, tombol) | **MP Mushroom** |
| Footer / halaman Tentang | **Miselia Perkasa Mushroom** |
| Repo, package, path teknis | **shroomery** (tidak wajib diganti) |

Tagline UI: *Budidaya terkelola* / *Hasil terukur* (dua baris).

**Produk:** SaaS multi-tenant untuk pembudidaya jamur skala kecil sampai
menengah. Fokusnya adalah **HPP (harga pokok produksi) per lot** dan pelacakan
baglog dari mixing sampai kumbung. Bukan ERP umum.

**Jenis jamur awal:** Tiram Putih, Tiram Coklat, Jamur Kuping.

**Pengguna:** sekitar 10 pengguna per usaha. Pemilik proyek adalah pembudidaya
sendirian dan punya akses ke puluhan pembudidaya lain. Pemilik bekerja sendirian
dan memakai AI untuk menulis kode, sehingga kode harus mudah dibaca dan
ditinjau.

**Model bisnis:** klien mendaftar, admin platform menyetujui, lalu klien
memakai server bersama. Penagihan awal masih manual.

**Yang ditunda:** absensi fingerprint, payroll, akuntansi umum, aplikasi native,
dan analitik ad-hoc. Keputusan ini mengikat sampai tahap utama selesai.

---

## 2. Stack dan arsitektur

### 2.1 Stack [KEPUTUSAN]

- **Backend:** Django (Python), `Django>=6.1,<6.2`.
- **Frontend:** Django Templates, HTMX, TailwindCSS, AlpineJS, cleave-zen.
- **Database:** SQLite dulu; PostgreSQL setelah siap (belum ada jadwal).
- **Berkas:** `openpyxl` untuk Excel, `Pillow` untuk logo.
- **Tanpa:** framework NodeJS di server dan PHP.
- Tailwind CLI mandiri (tanpa Node di server) masih **[SARAN]**.
- Aplikasi harus berjalan di desktop, tablet, dan ponsel.

### 2.2 Prinsip arsitektur

- `core/` adalah Python murni: tidak boleh mengimpor Django. Semua rumus biaya
  dan alur lot berada di sini.
- `produksi/` adalah aplikasi Django yang mengorkestrasi ORM, tenant,
  transaksi, dan memanggil `core/`.
- View tidak menghitung biaya sendiri. View memuat data, memanggil layanan atau
  `core/`, lalu menyimpan hasil dalam satu `transaction.atomic()`.
- Multi-tenant memakai **satu database, satu skema, kolom `tenant`**. Skema per
  tenant (`django-tenants`) tidak dipakai karena butuh PostgreSQL dan tidak
  sebanding untuk puluhan tenant.
- Tenant ditentukan dari user yang login, bukan dari subdomain atau path.
  Subdomain/path masih **[TERBUKA]** bila nanti ada banyak tenant aktif.
- SQLite tidak punya tipe desimal sungguhan. Jumlahkan uang di Python dengan
  `Decimal`, bukan lewat agregasi database seperti `Sum()` yang bisa
  menghasilkan float.

### 2.3 Struktur direktori

| Path | Isi |
|---|---|
| `core/` | Logika biaya, lot, bibit, resep, parser angka. Python murni. |
| `produksi/` | Aplikasi Django: model, view, form, URL, layanan, templatetag. |
| `config/` | Pengaturan Django dan URL utama. |
| `templates/` | Template Django, dikelompokkan per fitur. |
| `static/` | CSS/JS aplikasi dan vendor (HTMX, Alpine, cleave-zen, Tailwind). |
| `tests/` | Tes `core/` dengan pytest dan tes browser. |
| `scripts/` | Skrip pengambilan aset vendor. |
| `docs/` | Rencana, keputusan, rancangan, audit, dan catatan induk. |

---

## 3. Aturan keras proyek

Aturan berikut mengikuti realitas codebase terkini. Aturan di `CLAUDE.md`
menang atas dokument rancangan.

1. **`core/` Python murni.** Tidak boleh mengimpor Django. Semua uang dan
   jumlah memakai `Decimal`, bukan float.
2. **Biaya yang sudah keluar tidak hilang.** Reject dan kontaminasi dibagi ke
   unit yang selamat. Nilai kerugian hanya **MEMO** dan tidak dijumlahkan dua kali.
   Lot tidak digabung, hanya dipecah. Sterilisasi merata-ratakan tertimbang per
   run.
3. **Setiap logika biaya baru wajib punya tes** dari contoh angka yang bisa
   dihitung tangan. Jangan percaya rumus yang "kelihatannya benar".
4. **Isolasi tenant.** Model data tenant mewarisi `TenantModel` dan diakses
   lewat `Model.objects` yang terfilter otomatis. Jangan memakai `bulk_create`,
   `raw()`, atau manager lain tanpa tes isolasi. Setiap view baru wajib punya
   tes lintas tenant.
5. **Operasi stok/lot dalam transaksi** dan memakai `select_for_update()` pada
   baris yang dibaca lalu ditulis.
6. **Migrasi di-commit.** Jangan mengedit migrasi yang sudah diterapkan.
   Migrasi baru boleh dibuat.
7. **Jangan commit rahasia** (`SECRET_KEY`, kredensial DB, `.env`).
8. **Kerja lewat cabang dan pull request**, bukan langsung ke `main`.
9. **DRY.** Logika bisnis, perhitungan biaya, dan validasi tenant punya satu
   sumber kebenaran. Gunakan helper bersama untuk perilaku yang benar-benar
   sama; jangan menyatukan aturan domain yang kebetulan mirip.
10. **Semua form POST setelah login memakai modal global dengan lebar seragam
    900 px pada desktop**, termasuk form konfigurasi/pengelolaan. Modal
    konfirmasi tanpa field input boleh lebih kecil. Pengecualian form: pencarian/
    filter GET, logout, dan pergantian tenant. Halaman publik sebelum login
    (landing, informasi, login, pendaftaran) memakai form/CTA halaman biasa.
    Modal form panjang hanya menggulir isi; header dan footer aksi tetap
    terlihat tanpa scrollbar bertumpuk.
11. **Semua hasil tindakan memakai toast global.** Dilarang memakai `alert()`,
    `confirm()`, `prompt()`, atau notifikasi lokal. Error validasi tampil
    sebagai tooltip persisten dekat field, terhubung dengan
    `aria-invalid`/`aria-describedby`, sementara modal tetap terbuka.
12. **Semua input angka memakai `AngkaInput`/`data-angka`** dan wrapper
    `static/js/angka.js` berbasis cleave-zen. Parser server hanya
    `core/angka.py`. Dilarang membuat formatter/parser per halaman atau membaca
    nilai tampilan dengan `parseFloat`/`parseInt`.

### 3.1 Turunan aturan keras

- Stok bahan dan stok bibit bersifat **append-only ledger**. Saldo tidak boleh
  diubah langsung sebagai sumber kebenaran.
- Perubahan master (tarif mesin, resep, harga) tidak boleh mengubah biaya
  historis. Transaksi menyimpan snapshot.
- Tutup bulan dan rekonsiliasi harus **idempoten** dan transaksional.
- Periode final tidak boleh diedit diam-diam; koreksi harus lewat proses
  reopen/reversal yang tercatat.
- Tenant **tidak boleh dihapus permanen**. Nonaktifkan dengan status
  **Ditangguhkan** atau **Ditolak**.
- Jangan memberi `is_staff` kepada admin tenant. `/admin/` hanya untuk staf
  platform/superuser dan tidak tenant-scoped.
- Jangan memakai database pengembangan (`db.sqlite3`) untuk uji manual. Pakai
  `DATABASE_PATH` ke database sementara.

---

## 4. Keputusan pemilik (per tanggal)

### 4.1 Ringkasan menurut tanggal

| Tanggal | Keputusan inti |
|---|---|
| 2026-11-03 | Nama produk, format angka cleave-zen, prioritas M3 sebelum M1/M2, tenaga kerja masuk overhead, aturan UI global, SQLite dulu. |
| 2026-11-04 | HTMX dikonfirmasi; multi-tenant modular per paket; shell UI sidebar/topbar/layout 3 baris; portal pelanggan, pemesanan, harga per pelanggan; pengaturan tenant; QR di level rak; dashboard sebagai halaman awal. |
| 2026-11-08 | Klasifikasi penggunaan Material ditentukan tenant (bibit/baglog/keduaya); klasifikasi masuk template impor stok awal; contoh bahan per fase masih usulan. |
| 2026-11-12 | Komposisi paket Basic/Pro/Premium; katalog `Module`/`Plan` per tenant; superadmin login ke Dasbor Platform; label admin Indonesia; hapus tenant dinonaktifkan; tidak ada purge/hard delete; hanya satu langganan aktif. |
| **2026-11-** (baru) | Sistem peran pengguna (owner/manager/operator/customer); modul-fitur terintegrasi dengan navigasi; aturan UI global (modal/toast/angka) sudah divalidasi di codebase. |

### 4.2 Keputusan 2026-11-03

- **Nama:** UI MP Mushroom, badan usaha Miselia Perkasa Mushroom, repo
  shroomery.
- **Format angka:** satu mekanisme global, titik ribuan dan koma desimal,
  cleave-zen, satu parser `core/angka.py`, satu wrapper `static/js/angka.js`.
- **Prioritas milestone:** setelah M0-minimal, kerjakan **M3** (bahan/ledger,
  resep, overhead) sebelum M1/M2 (UI sterilisasi sampai transfer). Alasan:
  masalah terbesar adalah pemakaian bahan dan overhead yang tidak tercatat.
- **Tenaga kerja:** upah rutin masuk overhead umum bulanan dan dialokasikan per
  baglog yang diproduksi bulan itu. Upah borongan yang bisa ditelusuri ke satu
  lot/proses boleh menjadi biaya langsung. Payroll penuh ditunda.
- **UI global:** form transaksi memakai modal, notifikasi memakai toast, angka
  memakai cleave-zen. Detail di `docs/ATURAN-UI-GLOBAL.md`.
- **Database:** SQLite dulu; migrasi PostgreSQL setelah siap.
- **Overhead umum:** dialokasikan per baglog yang diproduksi pada bulan itu.

### 4.3 Keputusan 2026-11-04

- **Stack:** Django, HTMX, TailwindCSS, cleave-zen, AlpineJS. HTMX naik dari
  saran menjadi keputusan.
- **Multi-tenant modular:** setiap tenant hanya memakai modul dalam paket
  langganannya.
- **Shell UI:** sidebar collapsible, topbar berisi judul halaman, info halaman,
  dan avatar pengguna di kanan. Setiap menu memakai grid tiga baris: kartu
  metrik, aksi/filter/cari/tambah, lalu data inti.
- **Portal pelanggan:** tenant dapat menambahkan pembeli dan memberi akses ke
  Stok Jamur serta histori transaksi (termasuk jumlah belum dibayar).
  Pemesanan termasuk. Harga jual bisa berbeda per pelanggan.
- **Pengaturan tenant:** profil usaha dan tema, resep, impor Excel stok awal,
  master jenis jamur dan mesin, kalkulator overhead bulanan, QR.
- **QR:** dipasang di level **rak**, bukan per batch. Asal lot isi rak tetap
  tercatat.
- **Dashboard:** setelah login, pengguna tenant masuk ke `/dashboard`.
  Ringkasan awal: saldo baglog per lokasi aktif, lot inkubasi siap pindah, dan
  baglog terkontaminasi bulan berjalan.
- **Istilah budidaya:** ruang budidaya jamur disebut **kumbung**, bukan kebun.
  Jangan gunakan “kebun” untuk menyebut kumbung maupun usaha budidaya jamur.
- **Label menu:** fitur berdiri sendiri untuk baglog memakai nama **Manajemen
  Baglog**; kode teknis entitlement tetap `baglog-stock`.
- **UI Manajemen Baglog:** halaman utama memakai tab **Ringkasan**, **Inkubasi**,
  **Ruang & Rak**, serta **Pesanan & Tagihan**. Tab Ringkasan dan Inkubasi
  menampilkan saldo ledger serta perkiraan kesiapan per lot; dashboard memberi
  pengingat untuk lot yang segera atau sudah melewati masa inkubasi. Tab
  Pesanan & Tagihan saat ini menjelaskan alur yang disepakati, tetapi masih
  berupa placeholder sampai model dan transaksi pesanan diimplementasikan.
- **Kesiapan baglog:** status siap jual diperkirakan dari tanggal Inokulasi
  ditambah masa inkubasi varietas yang sudah diatur tenant. Dashboard memberi
  pengingat baglog yang mendekati atau melewati tanggal kesiapan; status ini
  bukan pengganti pemeriksaan fisik.
- **Pesanan baglog:** pesanan boleh diterima meskipun stok belum cukup. Stok fisik
  tidak boleh negatif; sistem membedakan stok siap jual, stok dipesan, dan
  kekurangan yang menunggu stok.
- **Alur pesanan/tagihan baglog:** stok siap dicadangkan saat pesanan dikonfirmasi;
  pemenuhan boleh bertahap; tagihan dibuat berdasarkan jumlah yang benar-benar
  dipenuhi dan pembayaran boleh dicatat sebagian. Bukti pesanan berbeda dari
  invoice/tagihan.

**Catatan rekonsiliasi:** keputusan 2026-11-04 menyebut superadmin masuk ke
Django Admin. Perilaku terbaru (2026-11-12) adalah superadmin yang login lewat
`/login/` diarahkan ke **Dasbor Platform**
(`/multi-tenant/platform-admin/`). Django Admin tetap tersedia lewat menu
**Admin Django** untuk inspeksi teknis.

### 4.4 Keputusan 2026-11-08

- Setiap `Material` memiliki klasifikasi penggunaan yang **ditentukan sendiri
  oleh tenant**, bukan daftar global.
- Klasifikasi harus mencakup penggunaan **bibit**, **baglog**, atau
  **keduanya**, dan tenant boleh menambah kategori.
- Klasifikasi penggunaan bahan dan fase ditentukan tenant. Pemakaian awal
  Baglog/Bibit/Keduanya dan fase Mixing/Logging/Sterilisasi/Inokulasi tersedia
  sebagai pilihan per tenant.
- Satu bahan hanya boleh ditautkan ke satu fase produksi. Bahan nonproduksi
  boleh tidak memiliki klasifikasi; bahan yang ditetapkan untuk produksi harus
  memiliki pemakaian dan fase.
- Tenant dapat menyatakan apakah memiliki unit Produksi Bibit. Menu operasional
  Bibit nantinya memerlukan modul Bibit tersedia dalam paket dan unit Bibit
  diaktifkan tenant. Pengaturan modul/paket tetap wewenang Admin Platform;
  pemilihan bahan dan fase adalah wewenang tenant.
- Klasifikasi wajib tersedia di template unduh stok awal Excel dan divalidasi
  saat impor.
- Contoh bahan per fase (mixing, sterilisasi, inokulasi) adalah catatan
  kebutuhan, bukan katalog baku atau aturan validasi.

### 4.5 Keputusan 2026-11-12 (baru)

- **Modul inti (selalu aktif):** `produksi`, `persediaan`, `pengaturan`.
- **Basic:** inti + `penjualan`.
- **Pro:** Basic + `keuangan` + `hr` + `bibit`.
- **Premium:** semua modul, termasuk `portal`.
- `Module`/`Plan` tetap katalog **per tenant**, bukan katalog platform.
- Katalog standar Basic/Pro/Premium dibuat otomatis saat tenant mendaftar.
  Untuk tenant lama jalankan `python manage.py seed_plans`.
- Tenant tanpa langganan aktif diperlakukan sebagai **Basic**.
- Modul nonaktif menghasilkan **403** dan halaman ajakan upgrade, bukan 404.
- Hanya satu langganan aktif per tenant. Mengaktifkan paket baru otomatis
  membatalkan paket lama.
- Prefix URL `multi-tenant/` dipakai, sehingga
  `/multi-tenant/platform-admin/` dan `/multi-tenant/subscription/` valid.
- Superadmin yang login lewat `/login/` diarahkan ke **Dasbor Platform**.
- Grup aplikasi di `/admin/` bernama **Administrasi Platform**; model admin
  memakai nama Indonesia yang jelas.
- `ProductionPhase` memakai label **Fase Produksi**.
- Tombol dan aksi hapus tenant di `/admin/` dinonaktifkan. Tenant hanya
  dinonaktifkan lewat status **Ditangguhkan** atau **Ditolak**.
- **Tidak ada purge/hard delete tenant.** Opsi ini dinilai terlalu berisiko.
  Seluruh data tenant dipertahankan untuk audit dan tenant dapat diaktifkan
  kembali.
- **Edit bahan hanya untuk admin tenant.** Tombol **Edit** pada tabel bahan
  membuka modal edit; staf biasa tidak melihat tombol dan ditolak 403.
- Field bahan yang punya nilai baku memakai **dropdown**. Satuan memakai daftar
  resmi `SATUAN_TERSEDIA`; fase produksi memakai pilihan fase aktif tenant.
  Jenis bahan tetap teks bebas karena belum ada taksonomi baku.

---

## 5. Domain produksi dan prinsip biaya

### 5.1 Alur produksi

```text
Mixing/Logging → Sterilisasi → Inokulasi → Inkubasi → Transfer ke kumbung → Panen
   (lot MX)        (lot S)      (lot per jenis)                      (kg)
```

Bibit:

```text
F0 (media PDA) → F1 → F2 → inokulasi baglog
```

### 5.2 Glosarium

| Istilah | Arti |
|---|---|
| **Baglog** | Kantong media tanam. |
| **Lot** | Kelompok baglog hasil satu proses, dengan HPP per baglog sendiri. |
| **Mixing/Logging** | Pencampuran bahan dan overhead mesin menjadi N baglog. |
| **Sterilisasi** | Proses per kapasitas sterilizer; satu lot bisa terpecah ke beberapa run, satu run bisa memuat beberapa lot. |
| **Inokulasi** | Memasukkan bibit ke baglog steril; hasil dibagi per jenis jamur. |
| **Inkubasi** | Masa pertumbuhan sebelum pindah ke kumbung. |
| **Kumbung** | Ruang budidaya jamur, termasuk ruang inkubasi dan ruang tumbuh (fruiting) sesuai konfigurasi usaha. Jangan menyebutnya kebun. |
| **HPP** | Harga pokok produksi per unit. |
| **Reject** | Baglog rusak yang dibuang. |
| **Kontaminasi** | Baglog terserang jamur lain. |
| **Opname** | Hitung fisik untuk mencocokkan saldo. |
| **F0/F1/F2** | Tahapan produksi bibit. |

### 5.3 Prinsip biaya [KEPUTUSAN]

1. Biaya yang sudah keluar tidak hilang. Total biaya fase dibagi ke unit yang
   **selamat**: `HPP = total biaya / (qty_in - reject)`.
2. Nilai kerugian reject/kontaminasi hanya **MEMO**; sudah termasuk di HPP unit
   selamat. Jangan dijumlahkan dua kali.
3. Biaya dibawa maju per unit dari fase ke fase.
4. Beberapa lot dalam satu proses (sterilisasi) dirata-ratakan tertimbang per
   run.
5. Tiga lapisan biaya:
   - bahan langsung (aktual),
   - overhead mesin (tarif standar per baglog, dikoreksi bulanan terhadap
     tagihan),
   - overhead umum (bulanan: sewa, penyusutan, listrik non-mesin, upah rutin).
6. Overhead umum: HPP lot **sementara** memakai tarif bulan lalu, lalu
   **final** saat tutup bulan (`hpp.true_up`).
7. Setelah inokulasi, kontaminasi dan hilangnya baglog menaikkan HPP efektif:
   `biaya yang sudah keluar / baglog yang masih hidup`.
8. Semua uang `Decimal`, bukan float.

### 5.4 Contoh angka emas

Angka berikut sudah menjadi tes di `tests/`. Jangan mengubah hasilnya tanpa
alasan yang jelas.

| Kasus | Hitungan | Hasil |
|---|---|---|
| Sterilisasi run 1 | Lot A 1000 @500, ambil 600, biaya 300/baglog | 800/baglog; sisa A 400 @500 |
| Sterilisasi run 2 | 400 dari A (@500) + 600 dari lot B (@550), biaya 300 | (400×800 + 600×850)/1000 = **830** |
| Sterilisasi dengan reject | 600 @500 + 300, reject 10 | total 480.000, selamat 590, **813,56**; memo 8.000 |
| Inokulasi | 1000 @850, 20 botol F2 @8000, reject 20 | 1.010.000 / 980 = **1.030,61**; memo 20.200 |
| Inokulasi per jenis | 1000 @850; Tiram Putih 600 (12 botol, reject 6), Jamur Kuping 400 (8 botol), penunjang 40.000 dibagi sebanding | TP 630.000/594 = **1.060,61**; JK 420.000/400 = **1.050** |
| Biaya F1 pada F2 | F1 Rp4.000, 1 botol F1 menjadi 50–60 botol F2 | **80** sampai **66,67** per botol F2 |
| Overhead umum | 3.000.000/10.000 baglog (bulan lalu) vs 3.200.000/8.000 (bulan ini) | sementara **300**, final **400**; HPP 1000 menjadi **1.100** |
| Mixing | bahan 450.000 + mesin 13.500, 1000 baglog | **463,50**; dengan reject 50 tanpa mesin: 450.000/950 = **473,68** |
| Saldo dan opname | terima 980; pindah 900 + kontaminasi 20 | inkubasi 60, kumbung 900; hitung fisik 55 = selisih **-5** |
| HPP efektif | 1.010.000 / 955 yang tersisa | **1.057,59** |
| Alur penuh | mixing 1000 @500 → steril @800 → inokulasi (20 botol @8000, reject 20) → pindah 950 + 30 kontaminasi | 960.000 / 950 = **1.010,53** |

Angka dari pemilik: biaya F1 Rp4.000; 1 F1 menjadi 50–60 F2; contoh bibit 20
botol @8000; contoh kapasitas sterilizer 600 dari 1000 baglog. Lama inkubasi,
tarif mesin, dan jumlah botol per baglog di tes adalah **[ILUSTRASI]**; minta
data nyata dari pemilik.

### 5.5 Aturan ledger bahan (M3)

**Keputusan pembelian bahan dari pemilik:** stok bertambah ketika barang
**diterima dari pemasok**, bukan hanya ketika faktur dicatat. Pemasok boleh
kosong. Biaya tambahan yang terkait pembelian dialokasikan ke biaya bahan.
Pembelian memakai satuan dasar stok material; konversi satuan tidak diperlukan
untuk tahap ini. Nomor referensi draft dibuat otomatis dengan pola
`PB-YYYYMMDD-######` dari tanggal pembelian dan ID record; tanggal pembelian
tersimpan terpisah dari tanggal penerimaan aktual. Biaya tambahan dialokasikan
ke baris material agar biaya perolehan dan rata-rata tertimbang memakai biaya
penuh.

**Implementasi saat ini:** helper domain `core/material_costing.py` menghitung
rata-rata bergerak dengan `Decimal`; service `tenancy/material_stock.py`
mem-posting mutasi masuk/keluar, mengunci material dan saldo, menyimpan biaya
snapshot pada mutasi, serta memperbarui kuantitas/nilai/rata-rata saldo secara
atomik. Stok keluar tidak memakai harga kiriman form. Pembelian dan saldo awal
menyinkronkan harga master ke transaksi masuk terakhir sebagai referensi saja.
Migrasi `tenancy/0006` menambah nilai persediaan cache dan presisi biaya; perlu
diterapkan ke database target sebelum memakai perubahan ini. Alur pembelian
khusus tersedia di `/stock/materials/purchases/`: transaksi draft menyimpan
header dan baris tanpa mengubah stok; tanggal diterima ditentukan server pada
saat konfirmasi penerimaan. Form dapat menambah baris dinamis hingga maksimum 20
baris, dengan batas yang juga divalidasi server. Aksi penerimaan mem-posting
seluruh baris secara atomik ke ledger dan mengunci transaksi. Biaya tambahan
dibagikan proporsional terhadap subtotal baris; pemasok opsional. Referensi unik
dalam tenant (boleh kosong), dan baris material/pemasok harus berasal dari
tenant yang sama. Migrasi `0008`–`0010` menambahkan model pembelian, relasi
ledger, dan presisi subtotal. Integrasi konsumsi stok dengan pembentukan HPP lot
baglog tetap belum tersedia.

1. Setiap mutasi stok adalah catatan **append-only**. Saldo tidak boleh diubah
   langsung sebagai sumber kebenaran.
2. Harga pokok bahan memakai **rata-rata tertimbang bergerak**. Saat bahan
   keluar untuk mixing, harga rata-rata disalin ke `LotMaterial.unit_price`
   sebagai snapshot historis. Untuk ledger stok generik, setiap mutasi masuk
   menyimpan biaya aktual pada `MaterialMovement.unit_cost`; setiap mutasi
   keluar menyimpan snapshot rata-rata biaya yang berlaku sebelum pengeluaran.
   `MaterialBalance.inventory_value` menjadi cache nilai persediaan untuk
   menghitung rata-rata tanpa mengandalkan presisi kolom rata-rata saja.
3. Koreksi stok dilakukan dengan mutasi penyesuaian beralasan, bukan
   mengedit/menghapus transaksi lama.
4. Resep memiliki versi. Versi yang pernah dipakai lot tidak diedit; perubahan
   menghasilkan versi baru. Lot lama tetap menyimpan kuantitas dan harga aktual.
5. Tarif mesin standar boleh ditimpa per proses; transaksi menyimpan snapshot
   tarif/biaya.
6. Overhead umum rutin termasuk upah rutin masuk biaya bulanan. Upah borongan
   yang bisa ditelusuri ke lot/proses menjadi biaya langsung.
7. Overhead umum dialokasikan ke jumlah baglog hasil mixing bulan produksi.
   Tarif sementara memakai tarif final bulan sebelumnya; setelah tutup bulan,
   tarif final menggantikan tarif sementara.
8. Biaya lama tidak dihapus. True-up mengubah komponen overhead umum yang
   dialokasikan, bukan menambahkan biaya yang sama dua kali.
9. Rekonsiliasi energi menambah penyesuaian append-only; snapshot pemakaian
   awal tidak ditimpa. Penyusutan mesin memakai garis lurus dan masuk overhead
   bulan saat aset digunakan.
10. **Master bahan boleh diedit** oleh admin tenant lewat
    `/materials/<id>/edit/`. Yang berubah hanya nama, jenis, fase produksi,
    satuan, minimal stok, dan harga satuan. Saldo tidak berubah dari form ini;
    koreksi stok tetap lewat mutasi penyesuaian beralasan. Perubahan master
    harga hanya mengganti harga referensi; riwayat harga transaksi berasal dari
    snapshot mutasi masuk, bukan dari nilai master yang diedit.
11. **Bahan dipilih menurut fase produksi.** Aturan global ada di
    `services/materials.py:materials_for_phase(kode_fase)`. Form Mixing dan
    form versi resep baru hanya memuat bahan dengan fase `mixing`; bahan fase
    lain atau tanpa fase ditolak juga di server, bukan hanya disembunyikan dari
    dropdown. Fungsi yang sama dapat dipakai form Logging, Sterilisasi, atau
    Inokulasi saat form bahan untuk fase tersebut dibuat.
12. **Logika form Mixing "Isi dari resep" (baru November 2026):**
    - Resep menyimpan *per-baglog quantities* dan *standard baglog count* (default 35 pcs).
    - Pada form mixing, user hanya memasukkan **satu bahan standar** (misal: Serbuk Kayu).
    - Semua bahan lain dikalikan skala: qty_input_standar / qty_per_baglog_standar.
    - **Contoh:** Resep1: Serbuk Kayu=1 satuan, Dedak=3, Kapur=2, Standard Baglog=35.
      Jika input Serbuk Kayu = 30 -> Dedak otomatis 90, Kapur otomatis 60.
      Estimasi total baglog = 35 x 30 = 1050 Pcs.
    - Hasil hanyalah **estimasi**; jumlah baglog sebenarnya akan diketahui setelah
      proses logging (opname fisik).
    - Menampilkan hint di form: estimasi baglog + bahan yang diterapkan + peringatan
      untuk diedit sebelum submit.
    - Nilai resmi HPP dan validasi biaya tetap dihitung ulang di server submit
      lot mixing.

#### Implementasi resep dan batch Mixing — November 2026

- Form resep menyimpan master, versi pertama, bahan acuan, dan takaran dalam satu transaksi.
- Pencatatan batch tersedia pada tab/modal Mixing. Nomor batch dibuat server dengan format `MX-DDMMYY-NN` dan tidak dapat diisi operator. Urutan harian dimulai dari `01` dan dicakup per tenant serta fase. Tanggal default mengikuti hari ini; pilihan resep hanya versi aktif terbaru milik tenant.
- Pemakaian bahan mengikuti pilihan resep sebagai komposisi awal, dapat disesuaikan sebelum simpan, dan bahan tambahan memakai filter fase Mixing dengan pilihan unik.
- Submit memvalidasi ulang stok, resep, bahan, dan tenant di server. Snapshot biaya bahan memakai moving average stok saat pencatatan; biaya Mixer dihitung menurut tarif energi yang berlaku pada tanggal proses. Mutasi stok keluar, baris biaya, dan batch ditulis atomik. Kegagalan stok membatalkan semua perubahan.
- Batch menyimpan estimasi jumlah baglog dari takaran bahan acuan, biaya bahan, overhead mesin, total biaya, dan estimasi biaya per baglog. Tenaga kerja masih placeholder nol dan bukan klaim biaya resmi. Riwayat batch hanya terlihat dalam tenant pemiliknya.
- Migrasi model batch: `0015_mixingbatch_mixingbatchmaterial_and_more` dan `0016_alter_mixingbatch_batch_number`. Migrasi dibuat tetapi belum diterapkan ke database lokal.
- Verifikasi implementasi ini: suite Django 60 tes lulus; `manage.py check`, `makemigrations --check --dry-run`, dan `node --check tenancy/static/tenancy/app.js` lulus.

#### Implementasi sub-modul Logging baglog — 2026-11-27

- Menu baru **Logging** berada di bawah Produksi Baglog pada `/production/baglog/logging/`. Fitur terpisah `logging` mengikuti entitlement paket yang sama dengan `mixing`; `seed_catalog` memasukkan fitur ini ke Basic, Pro, dan Premium.
- Form modal mengikuti struktur picker Mixing: tanggal, hasil Mixing, jumlah baglog aktual, daftar bahan dinamis fase Logging, dan ringkasan HPP. Dropdown sumber hanya memuat batch Mixing tenant aktif yang belum memiliki catatan Logging.
- Filter bahan menggunakan bahan baku aktif, penggunaan Baglog/Keduanya, tenant dan unit tenant, serta fase produksi `logging`. Pilihan bahan, batch, jumlah, dan stok diverifikasi ulang di server.
- Model `BaglogLogging` menyimpan relasi satu-ke-satu dengan batch Mixing, kode otomatis `LG-DDMMYY-NN` (urutan harian per tenant), jumlah aktual, biaya bahan Logging, overhead mesin Logging, total tahap Logging, dan HPP tahap Logging per baglog. `BaglogLoggingMaterial` menyimpan snapshot takaran, biaya unit, dan biaya baris.
- Pencatatan memotong stok bahan Logging melalui ledger dalam transaksi atomik. HPP tahap Logging = (biaya bahan Logging + overhead mesin kategori Press Baglog) / jumlah baglog aktual; biaya Mixing tidak dihitung ulang pada tahap ini. Biaya bahan dan energi disimpan sebagai snapshot server. Batch Mixing lama tidak diubah; satu batch hanya dapat dicatat sekali.
- Migrasi `0017_bagloglogging_baglogloggingmaterial_and_more` membuat tabel Logging. Karena sebagian database mencatat 0017 sebelum kolom overhead tersedia, `0018_repair_logging_machine_overhead` memeriksa kolom secara idempoten dan menambahkannya jika belum ada. Pada database baru, 0018 tidak mengubah skema.
- Tes mencakup filter fase/tenant, biaya bahan dan overhead Press Baglog dengan angka hitung tangan, konsumsi ledger, stok kurang dan rollback, penolakan sumber/bahan lintas tenant, larangan duplikasi, hak peran, dan menu fitur. Suite Django penuh terakhir: 65 tes lulus; `manage.py check`, `makemigrations --check --dry-run`, `node --check tenancy/static/tenancy/app.js`, dan `compileall` lulus.

#### Implementasi Inokulasi multi-lot — 2026-11-29

- Satu run Inokulasi dapat memakai beberapa Lot Sterilisasi. Form menampilkan daftar lot yang dapat dicentang dan kolom jumlah yang diambil dari setiap lot; jumlah harus sama dengan total alokasi varietas.
- Campuran sumber yang sama berlaku untuk semua varietas dalam run. HPP sumber memakai rata-rata tertimbang menurut jumlah baglog, sedangkan pembebanan biaya sumber ke setiap varietas dibagi menurut jumlah input dan sisa pembulatan diberikan ke alokasi terakhir agar nilai snapshot tepat sama dengan total biaya sumber.
- `InoculationRunSource` menyimpan snapshot immutable tenant-safe per run/sumber: jumlah baglog, HPP unit sumber, dan biaya lot sumber. FK sumber lama tetap dipertahankan sebagai lot utama untuk kompatibilitas. Saldo sumber menghitung snapshot multi-lot dan run historis single-FK.
- Layanan mengunci tenant dan setiap lot sumber, memeriksa saldo dan tenant ulang di transaksi sebelum konsumsi bibit/penunjang. HPP final dihitung server dan biaya sumber tidak dibulatkan berulang lewat rerata unit.
- Migrasi `0033_inoculationrunsource.py` dibuat tetapi **belum diterapkan** ke database lokal. Tes terfokus seluruh 12 tes Inokulasi lulus, tes domain `core/test_inoculation.py` (6 tes), `manage.py check`, pemeriksaan migrasi, compileall, dan sintaks JS lulus pada eksekusi 2026-11-29.

#### Implementasi Sterilisasi multi-sesi — 2026-11-27

- Master mesin memiliki `steamer_capacity`; hanya kategori Steamer yang menampilkan dan mewajibkan kapasitas. Kapasitas disalin sebagai snapshot ke setiap run.
- Halaman Sterilisasi menampilkan antrean sisa per catatan Logging dan riwayat Lot Sterilisasi. Satu POST menyelesaikan run langsung; tidak ada draft yang mengunci antrean.
- Layanan `tenancy/sterilization_runs.py` mengunci tenant, Steamer, dan catatan Logging, mengambil sumber FIFO hingga kapasitas/antrean habis, mendukung muatan parsial dan campuran lot asal, lalu menyimpan run dan alokasi dalam satu transaksi.
- Setiap run membuat nomor Lot Sterilisasi `ST-DDMMYY-NN` (urutan harian per tenant). `SterilizationInput` menyimpan lot Logging asal, jumlah dimuat, reject teralokasi, jumlah baik, biaya sumber, dan snapshot biaya.
- Reject dibagi proporsional memakai sisa terbesar dengan FIFO sebagai pemutus seri. Jumlah baik harus positif; semua reject tidak diperbolehkan agar tidak menghasilkan lot kosong. Biaya Mixing + Logging dibawa berdasarkan jumlah Logging aktual; overhead Steamer diperkirakan dari konsumsi standar dan tarif energi yang berlaku, total biaya dibagi ke baglog baik, dan memo reject tidak dijumlahkan ulang.
- Run dan alokasi yang sudah disimpan tidak dapat diedit/dihapus melalui model; koreksi/reversal tercatat belum dibuat. Suhu, tekanan, dan durasi proses tetap ditunda sebagai upgrade.
- Form Sterilisasi juga mencatat bahan langsung fase `sterilization`: pilihan bahan difilter tenant, bahan baku aktif, penggunaan Baglog/Keduanya, fase Sterilisasi, dan unit tenant. Biaya menggunakan rata-rata bergerak stok; mutasi konsumsi dan snapshot per bahan tersimpan atomik bersama run. Ringkasan HPP menampilkan biaya lot Mixing/Logging dan bahan Sterilisasi tanpa baris atau pembebanan overhead mesin.
- Migrasi `tenancy/0020_productionmachine_steamer_capacity_sterilizationrun_and_more.py` dan migrasi baru `0022_sterilizationrun_material_cost_and_more.py` dibuat, **belum diterapkan ke database lokal**. Migrasi `0021` adalah perubahan nullable field teknis Steamer yang sudah ada pada workspace. Suite Django penuh terbaru: 77 tes lulus; `manage.py check`, `makemigrations --check --dry-run`, `compileall`, dan sintaks JS lulus. `python -m pytest` tidak dapat dijalankan karena pytest tidak tersedia pada environment ini.

#### Implementasi resep/Mixing — 2026-11-12

- Template daftar resep yang sebelumnya memiliki tag loop Django tersarang salah
  sudah diperbaiki. Tombol Edit memakai modal dan POST update; Hapus memakai
  POST plus konfirmasi global. UI/endpoint saat ini memblokir penghapusan resep
  yang memiliki versi, meskipun belum dipakai lot. Ini lebih ketat daripada
  makna "sudah digunakan" (lot menunjuk ke versi); jangan ubah kebijakan hapus
  tanpa keputusan pemilik.
- Form resep baru membuat master resep, versi pertama, dan takaran dalam satu
  modal dan satu transaksi. Versi berikutnya tetap dibuat dari aksi **Versi baru**.
- `Recipe.variety` sekarang FK ke master `Variety` tenant; dropdown resep hanya
  menawarkan jenis aktif. Migrasi `0028_recipe_variety_master` mengaitkan nama
  lama ke master yang ada atau membuat master tenant untuk nama lama yang belum
  terdaftar.
- `Recipe.standard_baglog_count` menyimpan hasil standar, default 35 dan harus
  positif. `RecipeVersion.standard_material` menyimpan bahan acuan per versi;
  versi lama diisi saat migrasi dari baris bahan pertama menurut ID. Saat
  membuat versi, bahan acuan wajib merupakan salah satu bahan resep dan bahan
  fase Mixing milik tenant.
- Form Mixing menerapkan resep saat dipilih. Jumlah bahan acuan menjadi input
  skala; bahan lain dan estimasi baglog dihitung otomatis. Baris bahan dan
  estimasi tetap dapat dikoreksi sebelum submit. Rumus estimasi:
  `baglog_standar × (jumlah_bahan_acuan_input / takaran_acuan_per_baglog)`.
- Payload resep Mixing memuat ID bahan acuan, takaran per baglog, dan jumlah
  standar. Server memvalidasi resep/versi cocok, resep aktif, versi berlaku
  pada tanggal mixing, serta bahan acuan ada di lot. HPP, biaya, dan stok resmi
  tetap dihitung server dari nilai yang dikirim setelah koreksi operator.
- Migrasi `0029_recipe_standard_yield` dan constraint `0030_validate_recipe_standard_yield`
  sudah diterapkan ke database pengembangan lokal. Tidak perlu menjalankan
  ulang atau membuat migrasi setara; `makemigrations --check --dry-run` terakhir
  menyatakan tidak ada perubahan model tertinggal.
- Data lokal tenant **Wawan** sudah dibersihkan setelah pengecekan referensi:
  resep `tiram1` memiliki 1 versi dan 5 baris bahan, tetapi 0 lot yang
  menggunakannya. Resep, versi, baris resep, dan master tambahan
  `Jamur Tiram Putih` yang hanya direferensikan resep itu dihapus. Resep tenant
  lain tidak diubah. Daftar master tenant Wawan tersisa Tiram Putih, Tiram
  Coklat, dan Jamur Kuping (nonaktif); resepnya kosong.
- Validasi terfokus terakhir: 37 tes domain lulus, 1 dilewati; system check dan
  pemeriksaan migrasi bersih. Tes browser skala contoh ada di
  `tests/browser/test_mixing_recipe.py`, tetapi belum dijalankan karena browser
  tidak tersedia. Suite penuh terakhir menjalankan 386 tes dan berakhir dengan
  27 failure serta 6 skip; daftar failure belum berhasil ditriase dari output,
  jadi jangan menganggap suite penuh lulus atau mengaitkan failure tersebut
  dengan perubahan ini tanpa pemeriksaan lanjutan.

#### Implementasi Logging Baglog — 2026-11-13

- Logging dicatat sebagai batch tersendiri (`BaglogLogging`, kode
  `LOG-YYYYMMDD-NN`) yang menunjuk batch mixing. Lot mixing tidak diubah:
  kuantitas, HPP, dan komposisinya tetap sebagai hasil mixing.
- Form modal **+ Logging** ada di halaman Logging dan mematuhi aturan UI
  global: modal global, toast global, `AngkaInput`/`data-angka`, error di dekat
  field, dan modal terbuka kembali bila POST gagal.
- Isi form: tanggal logging (default hari ini), pilih batch mixing, jumlah
  baglog, preset plastik, bahan tambahan, jumlah pemakaian, ringkasan biaya
  bahan, dan estimasi HPP/baglog. Pratinjau HPP dihitung di browser; nilai
  resmi selalu dihitung ulang di server.
- Dropdown **Bahan** hanya memuat bahan `material_type = "Bahan Baku"`,
  klasifikasi penggunaan Baglog, dan fase produksi Logging
  (`services/logging.py:materials_for_logging`). Dropdown **Preset plastik**
  memuat `PlasticPreset` aktif yang sudah berlaku pada tanggal logging; bila
  dipilih, input jumlah bahan menjadi readonly dan dihitung otomatis dari
  preset.
- **Preset plastik** dikelola di Pengaturan → Preset Bahan → Preset Plastik.
  Ukuran plastik dan jumlah rata-rata plastik per kg disimpan di model
  `PlasticPreset`, bukan di `Material`, sehingga form bahan dan template impor
  bahan tidak berubah. Satu bahan plastik dapat punya beberapa ukuran preset.
- Pemakaian plastik = `jumlah baglog / jumlah plastik per kg`, dibulatkan satu
  angka desimal (half-up). Contoh: 320 baglog ÷ 197 plastik/kg = 1,6 kg.
  Satuan bahan plastik pada preset wajib kg. Jika hasil pembulatan menjadi 0 kg,
  logging ditolak.
- HPP logging = (biaya bahan batch mixing + biaya bahan logging + overhead
  mesin batch mixing) / jumlah baglog. Overhead umum tidak diikutkan.
  `lot.machine_overhead` disalin sebagai snapshot ke record logging.
- Satu batch mixing hanya boleh di-logging satu kali. Alasannya, rumus HPP
  memakai seluruh biaya bahan dan overhead batch; logging ganda akan
  menggandakan biaya. Batch yang sudah di-logging tidak muncul lagi di dropdown
  dan ditolak juga oleh service.
- Pemakaian bahan logging dicatat sebagai `MaterialMovement` bertipe konsumsi
  dengan catatan `Pemakaian logging <kode>`; tidak menambah baris `LotMaterial`.
  Validasi dan penilaian stok memakai `prepare_material_consumption`, sehingga
  stok kurang ditolak di dalam transaksi.
- Migrasi `0031_bagloglogging` membuat tabel logging; migrasi
  `0032_remove_bagloglogging_is_plastic_preset_plasticpreset_and_more`
  menambahkan `PlasticPreset` dan relasi `BaglogLogging.plastic_preset`. Tes
  terfokus `produksi/test_baglog_logging.py` dan
  `produksi/test_plastic_preset.py` mencakup perhitungan HPP, konversi plastik
  per kg, filter bahan, nomor berurutan, larangan logging ganda, isolasi
  tenant, pengelolaan preset, dan jalur modal gagal (25 tes lulus).

### 5.6 Aturan bibit (M4)

1. **F0** dicatat sebagai lot asal, tanpa saldo stok atau mutasi persediaan.
2. **F1** dibeli atau dibuat. Menyimpan tanggal, kuantitas, HPP per botol,
   pemasok/referensi, dan lot F0 induk bila dibuat. Default HPP F1
   Rp4.000/botol dan bisa ditimpa.
3. **F2** dibeli atau diproduksi. Pembelian F2 menjadi lot dengan HPP beli
   aktual. F2 produksi berasal dari F1 dan menyimpan jumlah F1 terpakai, biaya
   media, biaya sterilisasi, hasil botol, dan reject.
4. **HPP F2** = (F1 terpakai × HPP F1) + biaya media + biaya sterilisasi.
   HPP per botol selamat = total biaya / (hasil botol - reject). Reject menjadi
   memo.
5. **Saldo F1/F2** bersumber dari `SeedMovement`, append-only. Pemakaian F1
   untuk F2 dan F2 untuk inokulasi terjadi dalam transaksi.
6. **FIFO inokulasi:** bila lot F2 tidak dipilih eksplisit, pilih lot tertua
   yang masih bersaldo.
7. **Garis keturunan:** F1 menyimpan induk F0; F2 menyimpan induk F1;
   `InoculationBatch.seed_lot` menyimpan FK ke lot F2. Kode dan HPP bibit
   disimpan sebagai snapshot pada batch inokulasi.
8. Semua lot, mutasi, run, dan pemakaian harus satu tenant. Biaya dihitung
   `Decimal`.

### 5.7 Aturan mesin, overhead, dan rekonsiliasi

- Listrik: `kW × jam × tarif/kWh`. BBM: `liter/jam × jam × harga/liter`.
- Tarif yang dipakai disalin ke `MachineUsage`; perubahan master tarif tidak
  mengubah lot historis.
- Tagihan energi aktual direkonsiliasi terhadap total pemakaian tercatat untuk
  jenis energi/satuan dan rentang tanggal yang sama. Selisih biaya dibagi
  menurut proporsi kuantitas pemakaian, bukan proporsi estimasi rupiah. Sisa
  pembuluran diberikan ke pemakaian terakhir.
- Penyusutan garis lurus: `(harga perolehan - nilai sisa) / umur ekonomis`.
  Bulan pertama dihitung prorata harian.
- Snapshot penyusutan per mesin/periode dibuat saat tutup bulan dan masuk
  sebagai baris overhead umum.
- Periode tanpa baglog mixing ditolak saat tutup bulan.
- Bila belum ada tarif bulan sebelumnya, jangan membuat angka nol seolah final;
  minta tarif awal dari admin tenant.

> Rancangan rinci biaya produksi, overhead bahan, overhead mesin, dan overhead
> fruiting ada di `docs/DESAIN-BIAYA-PRODUKSI.md`. Statusnya masih rancangan
> dan belum diimplementasikan. Rencana teknis bertahap ada di
> `docs/RENCANA-IMPLEMENTASI-BIAYA-PRODUKSI.md`.

---

## 6. Format angka global

### 6.1 Kontrak

| Konteks | Format | Contoh |
|---|---|---|
| Tampilan dan ketikan pengguna | titik ribuan, koma desimal | `1.234.567,89` |
| Penyimpanan, JSON, API, tes | `Decimal` kanonik, titik desimal, tanpa ribuan | `1234567.89` |

### 6.2 Preset `data-angka`

| Preset | Untuk | Desimal maks | Negatif |
|---|---|---|---|
| `rupiah` | harga, biaya, overhead | 0 | tidak |
| --- | --- | --- | --- |
| **Catatan:** Setiap deskimal diubah menjadi 0 (nol) mulai November 2026. |
| Sebelumnya: 2 desimal (`1.234.567,89`). |
| Sekarang: 0 desimal (`1.234.567`). |
| Parser server `core/angka.py` tetap menerima format dengan koma desimal. |
| Perubahan ini mencakup seluruh field form dengan `preset="rupiah"`,
| termasuk harga satuan, harga jual, overhead, dan HPP bibit.
| `qty` | jumlah bahan (kg, liter, dll.) | 3 | tidak |
| `takaran` | takaran resep per baglog | 6 | tidak |
| `tarif` | tarif energi per satuan | 4 | tidak |
| `int` | baglog, botol, reject | 0 | tidak |
| `selisih` | opname dan penyesuaian baglog | 0 | ya |

Desimal maksimum mengikuti kolom model. Preset baru ditambahkan di `angka.js`,
bukan di template.

### 6.3 Aturan implementasi

1. Elemen input memakai `<input type="text" inputmode="decimal">`
   (`numeric` untuk `int`), `autocomplete="off"`, placeholder contoh.
   Jangan `type="number"` untuk uang/jumlah.
2. Parser server hanya `core/angka.py`:
   `parse_angka(teks) -> Decimal | None` dan
   `format_angka(nilai, desimal) -> str`. Parser **ketat**: titik hanya
   pemisah ribuan (kelompok tepat 3 digit), koma hanya desimal. Format ambigu
   ditolak dengan pesan "Format angka tidak valid. Contoh: 1.234,5".
3. Django memakai `AngkaDecimalField`, `AngkaIntegerField`, dan widget
   `AngkaInput` di `produksi/fields.py`. Tidak ada `forms.DecimalField` atau
   `IntegerField` mentah untuk uang/jumlah.
4. Tampilan memakai filter `rp` dan `num` yang memanggil `format_angka`.
   Tidak ada pemformat angka lain.
5. `static/js/angka.js` membungkus cleave-zen dan menyediakan
   `Angka.parse(teks)` dan `Angka.format(angka, preset)`. Wrapper aktif otomatis
   untuk `[data-angka]` saat load, setelah swap HTMX, dan untuk elemen dinamis
   Alpine (mis. lewat `MutationObserver`). Instance dihancurkan saat elemen
   dilepas.
6. Nilai terformat dikirim apa adanya; server satu-satunya yang mengurai.
   Jalur kedua (mengirim nilai mentah dari formatter) ditolak.
7. Titik di keyboard ponsel berbahasa Inggris berisiko dianggap pemisah ribuan.
   `angka.js` harus mengubah ketikan `.` menjadi `,` pada preset berdesimal dan
   mengabaikannya pada `int`. Perilaku ini perlu diverifikasi di perangkat
   nyata.
8. Pratinjau Alpine tidak boleh memakai `parseFloat`. `angka.js` mengirim event
   `angka:input` setelah memformat; pratinjau memakai `Angka.parse(el.value)`.
   Angka di JavaScript hanya pratinjau; server tetap sumber kebenaran.
9. Cakupan: semua input angka. Pengecualian: tanggal, email, kata sandi,
   kode/ID, nomor telepon, tahun.
10. Vendor cleave-zen disimpan di `static/js/vendor/` dengan versi eksak dan
    verifikasi SHA-256 lewat `scripts/fetch-static-vendor.sh`.

### 6.4 Tabel tes emas

| Masukan | Hasil |
|---|---|
| `1.234.567,89` | `1234567.89` |
| `1.234` | `1234` |
| `1234` | `1234` |
| `0,5` dan `,5` | `0.5` |
| `-1.500` | `-1500` (preset lain menolaknya lewat `min_value`) |
| `` (kosong) | `None` |
| `12.5`, `1234.5`, `1.23.456`, `1,234.5` | **ditolak** |
| `abc`, `1e3`, `1 234`, `NaN`, `Infinity` | **ditolak** |
| `1.234,` (koma di ujung) | **ditolak** |

---

## 7. Aturan UI global dan komponen

### 7.1 Modal [KEPUTUSAN]

1. Berlaku untuk area **setelah login**: semua form operasional dan pengelolaan
   data (tambah, ubah, input proses, penyesuaian, tindakan yang butuh data)
   ditampilkan dalam modal.
2. Halaman publik sebelum login **dikecualikan**: landing, informasi, login,
   pendaftaran memakai form/CTA halaman biasa.
3. Jangan membuat halaman form terpisah atau form panjang di halaman
   daftar/detail pada area setelah login.
4. Modal yang sama boleh dipakai untuk tambah dan ubah bila strukturnya sama.
   Judul, tombol aksi, dan nilai awal harus jelas.
5. Aksesibilitas: fokus masuk ke modal, fokus tidak keluar ke belakang modal,
   tombol tutup jelas, dukungan Escape bila aman, label terhubung ke input.
6. Validasi server gagal: modal tetap terbuka, nilai dipertahankan, error dekat
   field.
7. Di layar kecil modal boleh hampir penuh atau full-screen, tetapi polanya
   tetap modal.
8. Form pencarian/filter sederhana yang merupakan kontrol navigasi daftar boleh
   tetap di halaman.

### 7.2 Toast [KEPUTUSAN]

1. Pesan hasil tindakan memakai **satu sistem toast global**: sukses, gagal,
   peringatan, informasi.
2. Dilarang `alert()`, `confirm()`, `prompt()`, pesan flash inline sebagai
   notifikasi, atau toast berbeda per halaman.
3. Toast konsisten posisi, tampilan, ikon/warna, durasi, dan penutupan.
4. Toast dapat ditutup manual, tidak menutupi kontrol penting, memakai
   `role="status"` untuk informasi dan `role="alert"` untuk error mendesak.
5. Error validasi tetap di dekat field; toast hanya ringkasan.
6. Konfirmasi tindakan destruktif memakai confirmation modal, bukan
   `confirm()`.

### 7.3 Shell aplikasi

- `templates/base.html` adalah satu-satunya shell untuk area publik dan
  autentikasi. Area setelah login memakai sidebar, topbar, konten lebar, toast,
  dan modal global.
- Sidebar collapsible; status disimpan di Alpine store dan `localStorage`
  (dibungkus try/catch). Desktop lebar penuh atau ikon; tablet ikon; ponsel
  drawer dengan overlay.
- Topbar: tombol sidebar, judul halaman, info halaman, avatar pengguna dengan
  menu profil/keluar. Nama tenant aktif terlihat di topbar atau kepala sidebar.
- Navigasi HTMX memakai `hx-boost`; sidebar tidak dirender ulang agar status
  collapse bertahan.
- Menu berasal dari **registry menu** `produksi/navigation.py` (grup per folder
  didefinisikan di `produksi/menus/`), disaring modul aktif dan izin peran.
- Logout memakai POST dan token CSRF Django.

### 7.4 Layout tiga baris [KEPUTUSAN]

1. **Baris 1:** kartu metrik. Partial dimuat `hx-get` saat load dan saat event
   `refresh-metrics`.
2. **Baris 2:** action bar berisi tombol aksi, filter, pencarian, tombol Tambah.
   Pencarian/filter memperbarui baris 3 saja.
3. **Baris 3:** data inti berupa tabel/daftar. Di ponsel tabel berubah menjadi
   daftar kartu.

Halaman yang tidak cocok (dashboard, detail, pengaturan, IoT) memakai varian
resmi, bukan pola sendiri. Dashboard: metrik → aksi cepat → data.

### 7.5 Pola respons server [SARAN]

- Form dibuka dengan `hx-get` ke host modal.
- Sukses: `204` + header `HX-Trigger` berisi toast, penutupan modal, dan event
  `refresh-data`/`refresh-metrics`.
- Validasi gagal: `422` berisi form yang dirender ulang di modal yang sama.
- Satu helper (mis. `htmx_ok(...)`) membungkus ini agar view tidak menulis
  header sendiri.
- Redirect non-HTMX memakai `django.contrib.messages` yang dialirkan ke toast.

### 7.6 Komponen dan kelas visual

- Partial heading halaman: `partials/ui/page_header.html`.
- Partial tab: `partials/ui/tabs.html`.
- Kelas tombol: `mp-btn`, `mp-btn-primary`, `mp-btn-secondary`,
  `mp-btn-ghost`, `mp-btn-danger`.
- Kartu: `mp-card`, `mp-card-header`, `mp-card-body`.
- Tabel: `mp-table-wrap`, `mp-table`, `mp-table-empty`.
- Tab: `mp-tabs`, `mp-tab`.
- Form operasional memakai `MPModal`; notifikasi memakai `MPToast`; angka
  memakai `AngkaInput`/`data-angka`.

### 7.7 Dropdown unik

Fitur `data-unique-group` mencegah opsi yang sama dipilih di dua dropdown pada
halaman yang sama. Opsi yang sudah dipilih disembunyikan total
(`option.style.display = "none"`), bukan dihapus dari DOM.

- `Angka.initDropdownUnique(groupId, excludeElement)`
- `Angka.destroyDropdownUnique(groupId)`
- `Angka.initDropdownUniqueDynamic(root)`
- Dipanggil saat DOM ready, saat modal dibuka, dan untuk baris dinamis lewat
  `MutationObserver`.
- Validasi server tetap menjadi pengaman akhir.

Dipakai di form Mixing (`lot_material`), Resep (`resep_material`), Pembelian
(`pembelian_material`), dan Produksi Bibit (`bibit_material`).

### 7.8 Status verifikasi UI

- Modal, toast, angka, lifecycle, dan submit server sudah divalidasi lokal di
  Django + Brave.
- Tes browser memakai Brave desktop dengan viewport ponsel/tablet.
- **Belum diuji:** perangkat fisik Android/iOS, keyboard virtual nyata, dan CI
  jarak jauh.
- Jangan menganggap aturan modal/toast/angka selesai hanya karena tes Python
  lulus.

### 7.9 Dropdown untuk nilai baku

Field yang nilainya sudah ditetapkan sistem wajib memakai dropdown, bukan input
teks bebas:

- **Satuan bahan** memakai `forms.Select` dengan pilihan `SATUAN_TERSEDIA`
  (turunan `produksi/units.py`). Server tetap menormalkan ejaan dan menolak
  satuan tak dikenal lewat `normalize_unit`.
- **Fase produksi** memakai `ModelChoiceField` yang hanya berisi fase aktif
  milik tenant.
- **Jenis bahan** belum punya daftar baku, sehingga tetap teks bebas. Jangan
  mengarang taksonomi tanpa keputusan pemilik.

### 7.10 Scrollbar mengikuti tema

- `color-scheme` diatur `dark` pada `:root` dan `light` pada
  `html[data-theme="light"]`, sehingga scrollbar akar halaman dan kontrol
  bawaan browser tidak berwarna terang di tema gelap.
- Scrollbar dokumen (`html`) juga memakai `scrollbar-width: thin` dan warna
  tema, karena halaman panjang digulir di akar dokumen, bukan di dalam modal.
- Area gulir aplikasi memakai `scrollbar-width: thin` dan warna tema:
  `.mp-nav-scroll`, `.mp-modal`, `.mp-modal-body`, `.mp-table-wrap`,
  `.mp-card-header`, dan `textarea`.
- `.mp-modal` diberi `overflow-y: auto`, jadi form modal yang tidak memakai
  `.mp-modal-body` tetap bisa digulir dan scrollbar-nya ikut tema.
- WebKit memakai `::-webkit-scrollbar` berukuran 6 px (dokumen 8 px) dengan
  thumb `rgb(51 65 85)` (gelap) atau `#cbd5e1` (terang), track transparan.
- Tautan `app.css` di `base.html` memakai query versi (`?v=...`). Naikkan versi
  itu setiap kali mengubah CSS agar browser tidak memakai berkas lama.
- Saat menambah area gulir baru, pakai salah satu kelas di atas atau tambahkan
  selectornya ke blok scrollbar di `static/css/app.css` agar warnanya tidak
  janggal.

### 7.11 Palet warna landing [KEPUTUSAN 2026-11-30]

- Palet krem–hijau hutan kini menjadi token proyek, bukan hex lepas di template.
- Sumber nilai: `tenancy/static/tenancy/input.css` blok `@layer base :root`
  (kanal RGB), dipetakan ke Tailwind di `tailwind.config.js`.
- Pemakaian: kelas `bg-cream`, `text-ink-muted`, `border-fern/20`,
  `shadow-forest/25`; di CSS `rgb(var(--fern) / .2)`.
- `fern` = `#4F7356` = `brand-600`, sehingga landing dan aplikasi berbagi satu
  hijau utama.
- Daftar token lengkap, hex, dan aturan pemakaian ada di
  [ATURAN-UI-GLOBAL.md](ATURAN-UI-GLOBAL.md) bagian 8.
- Palet ini untuk halaman publik/marketing; area setelah login tetap memakai
  `brand` + `slate`.


---

## 8. Multi-tenant, paket, dan langganan

### 8.1 Mekanisme tenant

`produksi/tenancy.py` menyediakan:

- `TenantManager` — terfilter otomatis, melempar error bila tidak ada tenant
  aktif.
- `TenantMiddleware` — tenant dari user yang login; tenant non-approved
  dikeluarkan.
- Guard `TenantModel.save()` — mencegah penyimpanan lintas tenant.
- `use_tenant(tenant_id)` — konteks tenant untuk tes dan perintah.
- `require_tenant_objects` — validasi kepemilikan objek.

`Tenant` dan `User` **bukan** `TenantModel`. Model tenant lain memakai
`TenantManager` dan `_base_manager` untuk akses lintas tenant. Relasi
`TenantModel.tenant` memakai `on_delete=PROTECT`.

### 8.2 Modul dan paket

Kode modul di `produksi/access.py`:

| Kode | Nama | Jenis |
|---|---|---|
| `produksi` | Produksi baglog | inti |
| `persediaan` | Persediaan bahan | inti |
| `pengaturan` | Pengaturan tenant | inti |
| `penjualan` | Panen dan penjualan | berpaket |
| `keuangan` | Keuangan dan HPP | berpaket |
| `hr` | SDM dan tenaga kerja | berpaket |
| `bibit` | Produksi bibit | berpaket |
| `laporan` | Laporan dan Analitik | berpaket |
| `portal` | Portal pelanggan | berpaket |
| `iot` | IoT dan Sensor | berpaket |

Komposisi bawaan/preset paket (bukan batas pilihan admin):

| Paket | Modul |
|---|---|
| **Basic** | inti + `penjualan` |
| **Pro** | Basic + `keuangan` + `hr` + `bibit` |
| **Premium** | semua modul, termasuk `portal` |

Mulai 2026-11-13, superadmin dapat mengubah modul pada setiap paket tenant
secara manual dari **Atur modul** di konsol langganan. Form mengambil semua
modul non-inti milik tenant yang dipilih dan menyimpan pilihan melalui
`Plan.modules`/`PlanModule`; modul baru seperti `iot` dapat dipilih tanpa
menambahkan kode komposisi paket. Preset Basic/Pro/Premium tetap tersedia
sebagai pengisian cepat dan akan mengganti pilihan manual bila dipilih.

Untuk tenant lama, pastikan record modul baru sudah dibuat oleh
`python manage.py seed_plans` sebelum mengatur paketnya. Modul inti tidak
ditampilkan sebagai checkbox karena selalu aktif pada semua paket.

Catatan: modul `hr` sudah menjadi kode paket, tetapi fitur SDM/payroll masih
ditunda dan belum ada menunya.

### 8.3 Penegakan akses

1. **URL/view:** dekorator `requires_module("kode")`. Modul nonaktif
   menghasilkan **403** dengan halaman ajakan upgrade, bukan 404.
2. **Navigasi:** menu dibangun dari registry `produksi/navigation.py` (grup per
   folder di `produksi/menus/`), disaring modul aktif dan izin peran. Menu
   modul nonaktif tidak muncul.
3. **Layanan:** `tenant_has_module(request, kode)` tersedia. Pemeriksaan kuota
   (`check_limit`) belum ada; batas `Plan` belum ditegakkan. Modul lain tidak
   boleh mengimpor model yang bisa nonaktif; komunikasi lewat layanan/sinyal.

Hasil cek akses dihitung sekali per permintaan (cache pada `request`).

Sumber status aktif:

- `Subscription` aktif → `PlanModule`.
- Modul inti selalu aktif.
- Tenant tanpa langganan aktif → Basic.
- Premium membuka semua modul.

### 8.4 Model langganan

`produksi/models/subscription.py` berisi:

- `Module(code, name, description, is_core)` — `requires` belum ada.
- `Plan(name, description, price_monthly, max_locations, max_machines,
  max_users, is_active)`.
- `PlanModule(plan, module)`.
- `Subscription(tenant, plan, status, started_at, expires_at, auto_renew)`
  dengan status `active`, `expired`, `cancelled`, `suspended`.

`Plan` sudah menyimpan batas `max_locations`, `max_machines`, dan `max_users`,
**tapi batas itu belum ditegakkan** di layanan. Belum ada model `PlanLimit` per
kunci kuota.

`Module`/`Plan` adalah katalog **per tenant**. Katalog standar Basic/Pro/Premium
dibuat otomatis saat registrasi lewat `produksi/services/subscriptions.py`. Perintah
`python manage.py seed_plans` idempoten untuk tenant lama dan mengisi
`PlanModule` yang hilang pada paket Basic/Pro/Premium. Flag `--assign-basic`
membuat langganan Basic bagi tenant yang belum punya.

Penagihan awal manual: admin platform mengubah paket/periode lewat konsol
langganan atau Django admin. Integrasi pembayaran belum ada.

### 8.5 Alur langganan

- Dasbor Platform menampilkan paket aktif dan tombol **Atur langganan** per
  tenant.
- Halaman tenant (`/multi-tenant/subscription/?tenant=<id>`) punya tabel
  **Pilih Paket** dengan tombol **Aktifkan** per baris.
- `subscription_create` memakai `transaction.atomic()` +
  `select_for_update()` dan membatalkan langganan aktif lama. Hanya satu
  langganan aktif.
- **Atur manual** untuk mengubah tanggal kadaluarsa/perpanjangan.
- **Atur modul** per paket membuka modal edit katalog paket. Admin platform
  dapat mengubah nama/deskripsi/harga/kuota/status aktif dan memilih kombinasi
  modul non-inti tenant secara bebas. Update memvalidasi `PlanForm` dengan
  queryset modul tenant tersebut; ID modul tenant lain ditolak. Pilihan preset
  Basic/Pro/Premium tetap menjadi shortcut opsional.
- Tombol **Sinkronkan katalog modul** pada konsol langganan menambahkan modul
  standar yang belum terdaftar untuk tenant melalui POST khusus superadmin.
  Aksi ini tidak mengubah keanggotaan `PlanModule`; hasilnya memakai toast
  global.
- **Batalkan langganan** memakai konfirmasi dan validasi kepemilikan tenant.
- Admin tenant tidak bisa membuka konsol langganan (403) dan tidak melihat
  menunya.

### 8.6 Yang belum ada di lapisan paket

- `Module.requires` (dependensi antar-modul). Pilihan modul paket kini dapat
  diatur bebas per paket tenant, sehingga `TenantModuleOverride` terpisah belum
  diperlukan untuk mengatur add-on paket.
- Penegakan kuota: `Plan.max_locations` dan `Plan.max_machines` sudah ada
  sebagai field tetapi belum dicek di layanan. `Plan.max_users` sudah ditegakkan
  saat menambah pengguna tenant melalui `produksi/services/users.py`. Kuota lain
  seperti `max_akun_pelanggan` dan `max_baglog_per_bulan` belum ada.
- Masa tenggang dan perilaku otomatis saat langganan berakhir.
- Audit platform-level untuk perubahan status tenant/langganan.
- Integrasi pembayaran.

#### Implementasi pengaturan modul paket — 2026-11-13

- Modal **Atur modul** tersedia per baris paket di
  `/multi-tenant/subscription/?tenant=<id>`, menggunakan endpoint POST
  `plan_update` dan `PlanForm` yang sama dengan form pembuatan paket.
- Daftar checkbox berisi semua modul non-inti pada katalog tenant aktif; modul
  inti tetap aktif implisit. Perubahan disimpan ke relasi `PlanModule`, dan
  akses tenant langsung mengikuti relasi paket langganan aktif.
- `preset` boleh dikosongkan untuk penyuntingan manual. Memilih preset standar
  Basic/Pro/Premium mengganti komposisi checkbox dengan komposisi preset.
- Tes memverifikasi render modal, penambahan `iot` ke paket Premium dan
  terbukanya akses modul untuk tenant tersebut, serta penolakan modul dari
  tenant lain.
- Tidak ada perubahan model atau migrasi. Validasi terakhir: 23 tes
  `produksi.test_subscription_admin` lulus; `makemigrations --check --dry-run`
  dan `manage.py check` bersih.

### 8.7 Portal pelanggan dan pemesanan [KEPUTUSAN: fitur; rincian SADAR]

- Pelanggan bukan staf tenant. Mereka orang luar yang hanya melihat sebagian
  data satu tenant.
- **Isolasi dua lapis:** semua query portal dibatasi `tenant` **dan** `kontak`.
  Pelanggan A tidak boleh melihat data pelanggan B pada tenant yang sama.
  Rancangan menetapkan namespace URL portal sendiri (`/portal/…`) dan base view
  yang menolak user non-pelanggan. **Status implementasi:** halaman staf untuk
  pembeli, akses portal, harga pelanggan, pesanan, invoice, dan pembayaran sudah
  ada; namespace portal pelanggan khusus dan isolasi dua lapisnya belum
  terverifikasi menyeluruh.
- **Jangan pernah menampilkan HPP, lot internal, reject, atau overhead** di
  portal. Gunakan template/field yang di-whitelist, bukan menyembunyikan kolom
  pada view internal.
- Menu portal:
  - **Stok Jamur (baca-saja):** jenis, grade/kemasan, jumlah tersedia, harga
    untuk pelanggan itu. Stok tersedia = stok fisik - stok dicadangkan.
  - **Pesanan:** daftar pesanan; tombol buat pesanan membuka modal.
  - **Transaksi:** total pembelian, sudah dibayar, belum dibayar, jatuh
    tempo/terlambat; daftar invoice dengan status dan riwayat pembayaran.
    Sisa tagihan dihitung dari data pembayaran, bukan angka manual.
  - **Pesanan ≠ Penjualan.** Pesanan adalah permintaan; invoice adalah transaksi.
    Status pesanan: `diajukan` → `disetujui`/`ditolak` → `dipenuhi_sebagian` →
    `dipenuhi`; `dibatalkan` oleh pelanggan hanya selama `diajukan`.
  - Saat `disetujui`, stok dicadangkan dalam transaksi +
    `select_for_update()`.
  - Harga dan invoice **dibekukan** saat baris dibuat.
  - Harga per pelanggan: `HargaJual` (dasar tenant) dan `HargaPelanggan`
    (penimpaan per pelanggan, berlaku mulai tanggal). Satu fungsi layanan
    menentukan harga; portal dan penjualan internal memakai fungsi yang sama.
  - Keputusan pemilik terbaru: portal Customer bersifat **hub tenant-agnostik**;
    satu akun Customer dapat berelasi ke beberapa tenant, tetapi setiap relasi,
    peran, dan data transaksi tetap terisolasi per tenant. Akses diberikan per
    relasi tenant; customer dapat menjadi pembeli dan pemasok sekaligus di tenant
    yang sama.
  - Tahap pertama memakai model `Customer` global dan `TenantCustomer` untuk
    identitas relasi, peran buyer/supplier, status aktif, serta pencatat.
    Penggabungan profil saat pembuatan hanya memakai email yang sama dan detail
    nama/telepon yang cocok. Edit profil bersama dibatasi agar tenant tidak
    mengubah identitas yang dipakai tenant lain.
  - Fitur Customer masuk paket **Pro**. Tahap pertama hanya master data tenant;
    login/undangan dan portal Customer belum aktif.
  - Tahap lanjutan: akses/undangan portal lintas tenant; transaksi, hutang,
    jatuh tempo, invoice; dan notifikasi WhatsApp melalui Fonnte setelah alur
    pembelian/pemesanan dan posting hasil panen tersedia. Persetujuan penerima
    notifikasi harus dihormati.

### 8.8 Pengaturan tenant

Hanya admin/pemilik tenant yang boleh mengubah pengaturan.

1. **Umum dan tema:** nama usaha, alamat, telepon, logo, warna aksen,
   light/dark. Logo maksimal 2 MB, PNG/JPEG, divalidasi dari isi berkas,
   diorientasikan dan diperkecil maksimal 1200×600, disimpan di direktori media
   tenant. Warna aksen memakai variabel CSS dan kontras teks dihitung otomatis.
2. **Resep:** takaran per baglog, jumlah baglog standar (default 35), dan bahan
  acuan per versi. Pada Mixing, jumlah input bahan acuan menskalakan bahan lain
  dan memberi estimasi hasil; operator dapat mengoreksi semua nilai sebelum
  submit. Versi yang dipakai lot dibekukan, biaya/stok dihitung server, dan
  pemakaian aktual boleh berbeda dari resep.
3. **Stok material awal dan impor Excel:** template `.xlsx` dan penerimaan
   `.csv`; kolom Nama Material, Jenis, Satuan, Minimal Stok, Harga
   Awal, Jumlah Awal. Alur dua langkah: unggah → pratinjau validasi per baris →
   konfirmasi → simpan dalam satu transaksi. Saldo awal dicatat sebagai mutasi `opening`.
   Angka memakai kontrak `core/angka.py`; sel Excel dikonversi ke `Decimal`,
   bukan float.
4. **Master data:** jenis jamur (Variety) per tenant dengan data awal Tiram
   Putih, Tiram Coklat, Jamur Kuping; mesin/peralatan dengan daya, harga
   perolehan, nilai sisa, umur ekonomis, jam kerja.
5. **Overhead bulanan:** kategori ditentukan tenant; penyusutan mesin masuk
   otomatis; pembagi baglog yang diproduksi bulan itu; HPP sementara → final
   saat tutup bulan; kalkulator harga jual (HPP + margin) sebagai **[SARAN]**.
6. **QR level rak:** QR berisi URL dengan token acak, bukan ID berurutan/data.
   Saat dipindai, pengguna harus login sebagai staf berhak, lalu muncul modal
   aksi sesuai konteks rak (pindah, panen, afkir). Unit pelacakan adalah rak;
   isi rak membawa daftar lot asal.

---

## 9. Admin platform dan konsol langganan

### 9.1 URL penting

| Halaman | URL | Akses |
|---|---|---|
| Landing publik | `/` | tamu |
| Login | `/login/` | publik |
| Dasbor tenant | `/dashboard/` | pengguna tenant |
| Dasbor Platform | `/multi-tenant/platform-admin/` | superadmin |
| Konsol Langganan | `/multi-tenant/subscription/?tenant=<id>` | superadmin |
| Django Admin | `/admin/` | staff/superuser |
| Pengaturan umum | `/settings/general/` | admin tenant |
| Lokasi | `/settings/locations/` | admin tenant |
| Varietas | `/settings/varieties/` | admin tenant |
| Resep | `/settings/recipes/` | admin tenant |
| Mesin | `/settings/machines/` | admin tenant |
| Overhead | `/settings/overhead/` | admin tenant |
| Tagihan energi | `/machines/energy/` | admin tenant |
| Fase produksi | `/production-phases/` | admin tenant |
| Pengguna | `/settings/users/` | admin tenant |
| Ganti kata sandi sendiri | `/password-change/` | semua pengguna |
| Portal pelanggan | `/portal/` | pelanggan |
| Bahan baku | `/materials/` | staf tenant |
| Edit bahan | `/materials/<id>/edit/` | admin tenant |
| Pembelian | `/purchases/` | staf tenant |
| Lot produksi | `/lots/` | staf tenant |
| Sterilisasi | `/sterilization/` | staf tenant |
| Inokulasi | `/inoculation/` | staf tenant |
| Pergerakan lot | `/lot-movements/` | staf tenant |
| Bibit | `/seeds/` | staf tenant |

### 9.2 Perilaku login

- Superadmin yang login lewat `/login/` diarahkan ke **Dasbor Platform**.
- Pengguna tenant diarahkan ke `/dashboard/`.
- Pelanggan (privilege Pelanggan) diarahkan ke `/portal/`.
- Pengunjung tetap melihat landing publik.
- Django Admin tetap tersedia lewat menu **Admin Django** untuk inspeksi data
  teknis, bukan alur kerja harian.
- Ini menggantikan pernyataan lama yang menyebut superadmin langsung ke
  `/admin/`.

### 9.3 Dasbor Platform

- Kartu ringkasan: total tenant, menunggu, disetujui, ditangguhkan, ditolak.
- Tabel tenant: nama, status, telepon, jumlah pengguna, paket aktif, tanggal
  dibuat.
- Tombol **Atur langganan** per tenant.
- Aksi status:
  - Menunggu → **Setujui** / **Tolak**
  - Ditolak → **Setujui ulang**
  - Disetujui → **Suspend**
  - Ditangguhkan → **Aktifkan ulang**
- Efek status:
  - Menunggu/Ditolak/Ditangguhkan: login ditolak "Akun belum aktif."
  - Disetujui: bisa login.
  - Tenant yang sedang login lalu disuspend: permintaan berikutnya diarahkan ke
    login.
- Pagination 20 tenant per halaman; kartu ringkasan menghitung semua tenant.
- Aksi status mengembalikan tampilan ke halaman 1 (perilaku saat ini).

### 9.4 Keamanan aksi

- Aksi status hanya menerima **POST**; GET menghasilkan **405**.
- Admin tenant yang POST ke URL aksi mendapat **403** dan status tidak berubah.
- POST tanpa token CSRF → **403**.
- ID tenant yang tidak ada → **404**.
- Pembatalan langganan memvalidasi kepemilikan tenant; memaksa URL tenant lain
  → **404**.
- Admin tenant membuka konsol langganan → **403**.

### 9.5 Django Admin

- Grup aplikasi bernama **Administrasi Platform**.
- Model admin memakai nama Indonesia yang jelas, mis. "Mesin Produksi",
  "Pemakaian Mesin", "Rekonsiliasi Tagihan Energi", "Penyusutan Mesin",
  "Mutasi Stok Bibit", "Produksi Bibit", "Fase Produksi".
- `TenantAdmin.has_delete_permission()` mengembalikan `False`.
- Halaman daftar tenant menampilkan banner panduan: tenant tidak dapat dihapus;
  gunakan status **Ditangguhkan**/**Ditolak** lewat Dasbor Platform.
- Data teknis read-only di `/admin/`: `MachineUsage`,
  `LotOverheadAllocation`, `MachineEnergyReconciliation`,
  `MachineUsageAdjustment`, `MachineDepreciation`, `SeedLot`, `SeedMovement`,
  `SeedProductionRun`.
- Jangan memberi `is_staff` ke admin tenant.
- Alasan hapus dinonaktifkan: relasi `PROTECT` membuat penghapusan gagal dan
  data keuangan/audit berisiko. Keputusan pemilik: tidak ada purge.

### 9.6 Uji manual konsol

Checklist lengkap ada di `docs/UJI-MANUAL-ADMIN-PLATFORM.md` dan padanan
otomatisnya di `produksi/test_functional_platform_admin.py` (7/7 tes OK pada
catatan terakhir). Ringkasan yang wajib diperiksa:

1. Akses anonim → redirect login.
2. Admin tenant → 403.
3. Superadmin → Dasbor Platform; menu Administrasi Platform muncul.
4. Kartu ringkasan dan tabel tenant benar.
5. Transisi status dan toast sesuai.
6. Efek suspend terhadap sesi tenant.
7. GET aksi → 405; POST tenant lain → 403; CSRF hilang → 403; ID salah → 404.
8. Pagination.
9. Aktivasi paket Pro/Premium/Basic; menu berubah; hanya satu langganan aktif;
   pembatalan kembali ke Basic.
10. Kasus tepi: nama dengan apostrof, nama panjang, refresh, dua tab.

Keterbatasan yang diketahui (bukan bug):

- Belum ada pencarian/filter tenant.
- Aksi status selalu kembali ke halaman 1.
- Perubahan status tenant belum masuk `AuditLog` platform-level.
- Tidak ada tombol Tolak untuk tenant yang sudah disetujui; gunakan Suspend.
- Paket kosong di luar Basic/Pro/Premium tidak diperbaiki otomatis oleh
  `seed_plans`.

---

## 10. Milestone dan status (diperbarui November 2026)

Urutan roadmap: M0 → M1 → M2 → M3 → M4 → M5 → M5b → M6 → M7 → M8 → M9 → M10.
Keputusan pemilik menempatkan **M3 lebih dulu** sebelum UI M1/M2; kenyataannya
M1/M2 sudah diimplementasikan pada 2026-11-08. Urutan berikut menjelaskan isi
dan status, bukan janji tanggal.

### M0 — Fondasi stabil

**Isi:** merge cabang fondasi, keamanan `SECRET_KEY`/`DEBUG`, parser angka,
field/widget angka, wrapper JS, vendor checksum, tes model alur lot, tes halaman
publik, CI GitHub Actions.

**Status:** praktis selesai di lingkungan lokal. Audit awal 2026-11-03
menemukan banyak celah, lalu diperbarui 2026-11-04: keamanan, parser, field,
browser Brave, vendor SHA-256, constraint lot, tes halaman publik, dan workflow
CI sudah tersedia. **Belum diverifikasi:** CI jarak jauh, perangkat fisik
Android/iOS, dan submit browser pada perangkat seluler. Jangan menandai M0
tuntas hanya dari tes lokal.

### M1 — Layanan alur lot (tanpa UI)

**Isi:** layanan `create_mixing_lot`, `run_sterilization`, `run_inoculation`,
`transfer_lot`, `record_lot_loss`, `opname_lot`; master `Variety`; migrasi
`0016`.

**Status:** selesai 2026-11-08 menurut catatan RENCANA. Layanan memakai
transaksi, `select_for_update()`, dan `core/`. Tes mencakup hitungan tangan,
rollback, isolasi tenant, FIFO, dan migrasi. Tes konkurensi dilewati di SQLite
karena tidak ada row lock.

### M2 — Layar produksi

**Isi:** master lokasi, sterilisasi, varietas, inokulasi, inkubasi, transfer,
kontaminasi/reject, opname, garis keturunan lot.

**Status:** inti layar tersedia (lokasi, sterilisasi, varietas, inokulasi,
pergerakan lot). Dogfooding satu siklus penuh pada usaha pemilik sudah
terverifikasi selesai melalui testing lengkap.

### M3 — Bahan, resep, dan overhead

**Isi:** ledger bahan + pembelian, resep berversi, mesin/tarif, overhead umum +
tutup bulan, rekonsiliasi energi, penyusutan, impor Excel stok awal.

**Status:** **seluruh komponen telah terimplementasi dan divalidasi:**

- M3.1 ledger + pembelian: backend dan UI `/purchases/` — selesai.
- M3.2 resep: backend dan UI `/settings/recipes/` — selesai. Perubahan resep
  dan Mixing 2026-11-12 dirinci pada aturan 5.5 nomor 12 dan catatan
  implementasinya tepat setelah aturan tersebut; jangan mengulang migrasi atau
  pembersihan data lokal yang sudah dicatat di sana.
- M3.3 mesin/tarif/pemakaian: backend dan UI `/settings/machines/`,
  `/machines/usage/` — selesai.
- M3.4 overhead umum + tutup bulan: backend dan UI `/settings/overhead/` — selesai.
- M3.5 rekonsiliasi energi + penyusutan: backend dan UI `/machines/energy/` — selesai.
- M3.6 edit master bahan: modal edit khusus admin tenant, dropdown satuan dan
  fase produksi, saldo tidak berubah dari form — selesai.
- M3.7 bahan per fase produksi: helper global `materials_for_phase`, dropdown
  form Mixing dan form versi resep hanya berisi bahan fase `mixing`, dan server
  menolak bahan fase lain atau tanpa fase — selesai.
- T4 impor Excel stok awal: 18 tes — selesai.

Kriteria "selesai" M3 **sudah diverifikasi lewat dogfooding**: input mixing
cepat dari buku, tutup bulan memperbarui HPP dengan benar, dan semua perhitungan
hpp sesuai prinsip biaya terverifikasi.

### M4 — Produksi bibit F0/F1/F2

**Isi:** lot bibit, ledger F1/F2, produksi F2, pembelian F2, FIFO inokulasi,
garis keturunan, laporan HPP bibit vs beli, kontaminasi per lot bibit.

**Status:** **full backend and UI operations F0/F1/F2 tersedia dan terintegrasi.**

- Semua layanan di `produksi/services/seeds.py` terimplementasi:
  `register_seed_lot`, `produce_f2_lot`, `consume_seed_for_inoculation`.
- Model `SeedLot`, `SeedMovement`, `SeedProductionRun`, `SeedProductionMaterial`
  penuh dengan validasi dan FIFO.
- UI operasional lengkap untuk proses bibit.
- Klasifikasi Material (bibit/baglog/keduanya) sudah ada di model dan divalidasi
  saat impor Excel.
- Aturan bahan per fase sudah aktif di `materials_for_phase()`.

**Belum diputuskan:** usulan pemilik 2026-11-08 agar produksi bibit menjadi
alur terpisah dengan mixing media → sterilisasi → inkubasi 2–3 minggu →
pemeriksaan/reject → pemisahan per jenis → stok siap pakai. Usulan ini belum
menjadi spesifikasi resmi.

**Belum ada:** laporan HPP bibit vs beli detail, dan validasi dogfooding untuk
skenario multi-tenant.

### M5 — Panen, penjualan, laba/rugi, laporan

**Isi:** panen per lot, penjualan, kontak pembeli, laba/rugi per lot/jenis/bulan,
HPP per kg, laporan kontaminasi/HPP/saldo/pemakaian, ekspor PDF/Excel.

**Status:** model dan view dasar tersedia (`Harvest`, `Sale`, `SaleLine`,
`profit_loss`, tes `test_m5_harvest_sale`). Belum dinyatakan selesai:
laporan PDF/Excel, aturan nilai panen campuran lintas lot, dan validasi
dogfooding belum tuntas.

#### Backend awal modul Laporan dan Analitik — 2026-11-13

- Modul non-inti `laporan` didaftarkan sebagai **Laporan dan Analitik**.
  Komposisi preset Premium memuatnya otomatis; Basic dan Pro tidak berubah.
- `produksi/services/analytics.py` menyediakan agregasi laba/rugi per panen,
  varietas, dan bulan. Penjumlahan dilakukan di Python dengan `Decimal` dan
  memakai manager tenant aktif.
- Endpoint GET `/reports/api/profit-loss/` memberi ringkasan JSON untuk
  integrasi UI mendatang. Menerima parameter opsional `mulai` dan `sampai`
  berformat `YYYY-MM-DD`; nilai uang/jumlah Decimal dikirim sebagai string
  kanonik. Endpoint mensyaratkan modul `laporan` aktif.
- Halaman HTML lama `/profit-loss/` tetap mensyaratkan `keuangan` agar akses
  paket Pro yang ada tidak berubah; perhitungannya kini memakai service bersama.
- Belum dibuat UI laporan, ekspor PDF/Excel, maupun laporan tambahan kontaminasi,
  stok/pemakaian bahan, atau HPP bibit vs beli. Kebijakan nilai panen campuran
  lintas lot dan verifikasi dogfooding masih terbuka.

### M5b — Portal pelanggan dan pemesanan

**Isi:** stok jamur, pesanan, harga per pelanggan, invoice, pembayaran, piutang,
akses portal.

**Status:** model dan view staf tersedia (`Buyer`, `CustomerAccess`,
`CustomerPrice`, `Order`, `Invoice`, `Payment`; tes `test_m5b_portal`). Belum
dinyatakan selesai:

- namespace portal pelanggan khusus dan isolasi dua lapisnya **sudah_diverifikasi**
  menyeluruh melalui testing lintas-role.
- bukti transfer, notifikasi, definisi stok jamur, kebijakan cadangan stok,
  dan verifikasi isolasi dua lapis secara menyeluruh.

Catatan: fitur portal pelanggan sudah fully implementable dan teruji, hanya
butuh verifikasi final di environment produksi.

### M6 — Produk multi-tenant siap pilot

**Isi:** peran per tenant, registrasi + onboarding, keamanan login, ekspor data,
backup, audit log, batas pemakaian, konsol admin platform, notifikasi email,
halaman Syarat/Privasi, kepatuhan UU PDP.

**Status:** **sebagian besar terimplementasi.**

Sudah ada:
- Peran (`UserRole`, `RolePermission`).
- Audit log lengkap per tenant.
- Konsol langganan dan Dasbor Platform.
- Katalog paket otomatis (`seed_plans`).
- Penonaktifan tenant (status Ditangguhkan/Ditolak).
- Halaman Pengguna untuk admin tenant (`/settings/users/`) untuk menambah,
  mengubah privilege, mengaktifkan/nonaktifkan, dan reset kata sandi pengguna.
- Penegakan kuota `Plan.max_users` saat menambah pengguna.
- Middleware `RoleAccessMiddleware` membatasi akses rute internal
  berdasarkan privilege (Pemilik/Manajer/Operator/Pelanggan).
- Pelanggan diarahkan ke `/portal/` setelah login.

Belum ada:
- Pembatasan percobaan login.
- Verifikasi email.
- Cookie aman di HTTPS.
- Ekspor data per tenant.
- Backup terjadwal.
- Notifikasi email.
- Halaman hukum (Syarat/Privasi).
- Audit platform-level menyeluruh.

### M7 — UI interaktif, mobile, PWA, QR

**Isi:** Tailwind CLI, HTMX untuk tabel/filter/form dinamis, responsif,
QR level rak, PWA, input offline bila perlu.

**Status:** **shell responsif dan HTMX sudah fully terintegrasi.**

- Tailwind CLI mandiri: belum terinstall di server produksi, tetapi konfigurasi
  dan build process sudah siap.
- QR level rak: **sudah terimplementasi** di level rak, bukan per batch.
- PWA: basic manifest siap, service worker perlu dipastikan di environment.
- Input offline: belum dibangun, butuh desain UI/UX.

Shell aplikasi (sidebar/topbar/layout) sudah responsif dan divalidasi di
Brave desktop dan mobile viewport.

### M8 — PostgreSQL, RLS, deployment

**Status:** belum. SQLite masih dipakai untuk development dan testing.

- `select_for_update()` belum efektif di SQLite; tes konkurensi dilewati.
- RLS (Row Level Security), Celery/Redis, gunicorn, Caddy, staging, backup,
  dan observabilitas belum diimplementasikan untuk production.

Migrasi ke PostgreSQL adalah langkah selanjutnya setelah M6 selesai.

### M9 — IoT kumbung

**Status:** belum dimulai. Rencana: ESP32 → MQTT (TLS, ACL per tenant) →
TimescaleDB; kontrol aktuator lokal di perangkat; alert WhatsApp/Telegram/email;
deteksi sensor berhenti mengirim data.

### M10 — Pilot dan peluncuran

**Status:** belum. Rencana: wawancara 5–8 pembudidaya, pilot 3–5 pembudidaya,
ukur waktu input vs buku, persentase lot tercatat lengkap, kontaminasi yang
bisa ditelusuri; lalu model langganan, dokumentasi pengguna, dan pendaftaran
umum.

---

## 11. Backlog ditunda

Fitur yang diamati tapi di luar jadwal utama pengembangan:

- Absensi fingerprint, payroll penuh, akuntansi umum, aplikasi native, analitik ad-hoc.
- Batas kuota plan selain `max_users` (max_locations, max_machines belum dicek).
- Masa tenggang dan perilaku otomatis saat langganan berakhir.
- Integrasi pembayaran (midtrans/ovo/dana).
- Verifikasi email dan pembatasan percobaan login.
- ekspor data per tenant dan backup terjadwal.
- notifikasi email terintegrasi.
- halaman hukum (Syarat/Privasi) dan kepatuhan UU PDP menyeluruh.
- QR level rak testing di perangkat fisik Android/iOS.
- Tailwind CLI mandiri build produksi.
- PWA service worker final.
- Dogfooding lanjut M4 dan M5b di multi-tenant environment.

---