# Rencana Proyek Shroomery: dari awal sampai akhir

Dibuat 2026-11-03, berdasarkan `main` (commit `e27405b`) dan cabang remote
`docs/keputusan-sqlite`, `chore/docker`, dan `feat/landing-page`. Ditulis untuk
dikerjakan oleh AI lain (atau pengembang baru) tanpa harus membaca percakapan
asalnya. Baca `CLAUDE.md` lebih dulu: aturan keras di sana menang atas dokumen ini.

## 0. Cara memakai dokumen ini

- Label: **[KEPUTUSAN]** = diputuskan pemilik, jangan diubah tanpa bertanya.
  **[SARAN]** = usulan yang belum dikonfirmasi; konfirmasi sebelum bergantung
  padanya. **[ILUSTRASI]** = angka contoh, bukan data kebun.
- Kerjakan milestone berurutan (bagian 9). Satu pull request kecil per tugas.
  Bagian 7 memuat peta semua modul; bagian 8 memuat konvensi format angka
  (cleave-zen) yang berlaku untuk semua form.
- Kalau ada yang ambigu, tulis pertanyaannya di deskripsi PR dan berikan
  default yang aman, jangan menebak diam-diam.
- Keputusan dan rancangan tambahan 2026-11-04 (paket modular, kerangka UI,
  portal pelanggan, pengaturan tenant, QR rak) ada di
  [KEPUTUSAN-2026-11-04.md](KEPUTUSAN-2026-11-04.md) dan
  [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md); ringkas penempatan di bagian 7.1.
- Jangan menyatakan "tes lulus" kalau tesnya tidak benar-benar dijalankan.

## 1. Produk dan pengguna

Shroomery membantu pembudidaya jamur mengetahui **HPP (harga pokok produksi)
per lot** dan **di mana uangnya bocor**, dengan melacak baglog dari mixing
sampai kumbung. Bukan ERP umum. **[KEPUTUSAN]**

- Pengguna: pembudidaya skala kecil sampai menengah (sekitar 10 pengguna per
  usaha). Pemilik proyek adalah pembudidaya sendiri dan punya akses ke puluhan
  pembudidaya lain. Jenis jamur: Tiram Putih, Tiram Coklat, Jamur Kuping.
- Sekarang pencatatan di buku. Masalah terbesar di kebun pemilik: pemakaian
  bahan baku tidak tercatat, biaya overhead tidak tercatat, kontaminasi, dan
  hilangnya jejak jumlah baglog yang masuk kumbung (terutama yang terkontaminasi).
- Model bisnis: SaaS multi-tenant. Klien mendaftar, admin menyetujui, lalu
  langsung dapat akses; server bersama dulu. **[KEPUTUSAN]**
- Pemilik bekerja sendiri dan memakai AI untuk menulis kode, jadi kode harus
  mudah dibaca dan ditinjau.
- Catatan: kebun pemilik punya listrik dan internet stabil (genset otomatis,
  dua ISP). Jangan menganggap itu berlaku untuk semua pembudidaya.

## 2. Keputusan dan saran

| Hal | Status | Isi |
|---|---|---|
| Backend | **[KEPUTUSAN]** | Django (Python). Tanpa framework NodeJS dan tanpa PHP. |
| Frontend | **[KEPUTUSAN]** | AlpineJS + TailwindCSS. |
| Database | **[KEPUTUSAN]** | SQLite dulu; migrasi ke PostgreSQL setelah siap (belum ada jadwal). |
| Fokus | **[KEPUTUSAN]** | Costing kebun. Absensi, fingerprint, payroll, akuntansi umum ditunda. |
| Alokasi overhead umum | **[KEPUTUSAN]** | Per baglog yang diproduksi pada bulan itu. |
| Format angka di form | **[KEPUTUSAN]** | cleave-zen dipakai global untuk semua input angka; parser Python tunggal memakai Decimal. Rinci di bagian 8. |
| Setelah login | **[KEPUTUSAN]** (2026-11-04) | Pengguna tenant masuk ke `/dashboard`; superadmin masuk ke Django Admin. |
| HTMX untuk interaksi server | **[KEPUTUSAN]** (2026-11-04) | Di atas Alpine/Tailwind. Stack: Django, HTMX, TailwindCSS, cleave-zen, AlpineJS. |
| Multi-tenant, fitur modular per paket | **[KEPUTUSAN]** (2026-11-04) | Rancangan di [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md) bagian 2. |
| Kerangka UI | **[KEPUTUSAN]** (2026-11-04) | Sidebar collapsible, topbar (judul, info, avatar), dan layout 3 baris (metrik, aksi, data) di semua menu. Bagian 3 RANCANGAN-PLATFORM.md. |
| Portal pelanggan, pemesanan, harga per pelanggan | **[KEPUTUSAN]** (2026-11-04) | Bagian 4 RANCANGAN-PLATFORM.md; milestone M5b. |
| QR code | **[KEPUTUSAN]** (2026-11-04) | Di level rak, bukan per batch. |
| Docker untuk dev | [SARAN] | Ada di cabang `chore/docker`: SQLite di volume, migrasi otomatis. Belum di-merge. |
| Nama produk di UI | **[KEPUTUSAN]** | UI **MP Mushroom**; badan usaha/footer **Miselia Perkasa Mushroom**; repo teknis **shroomery**. |
| Tailwind CLI mandiri | [SARAN] | Tanpa Node di server; CDN hanya sementara. |
| PWA, QR label | [SARAN] | Input cepat di HP. |
| PostgreSQL + Row-Level Security | [SARAN] | Lapisan kedua isolasi tenant. |
| IoT ESP32 → MQTT → TimescaleDB | [SARAN] | Layanan terpisah; kontrol aktuator lokal di perangkat. |
| Celery + Redis | [SARAN] | Tugas terjadwal (tutup bulan, alert). |
| WeasyPrint, openpyxl | [SARAN] | Laporan PDF dan Excel. |

## 3. Domain: alur produksi

```
Mixing/Logging → Sterilisasi → Inokulasi → Inkubasi → Transfer ke kumbung → Panen
   (lot MX)        (lot S)      (lot per jenis)                                (kg)
```

- **Baglog**: kantong media tanam. **Lot**: kelompok baglog hasil satu proses,
  dengan HPP per baglog sendiri. Lot tidak digabung, hanya dipecah.
- **Mixing/Logging**: bahan (serbuk gergaji, bekatul, kapur, dll) + overhead
  mesin (mixer berbahan bakar, press listrik) → N baglog. Resep bisa dipilih
  atau bahan diinput manual.
- **Sterilisasi**: kapasitas sterilizer terbatas (mis. 600 per run), sehingga
  satu lot sering terpecah ke beberapa run dan satu run bisa memuat beberapa
  lot. Sisa lot harus tetap membawa HPP asalnya.
- **Inokulasi**: bibit (satuan **botol**) dimasukkan ke baglog steril, plus
  bahan penunjang. Hasilnya dibagi per jenis jamur; tiap jenis punya lot dan
  lot bibit asal sendiri (garis keturunan).
- **Inkubasi**: lama per jenis; sistem memberi tahu kapan lot harus dipindah.
- **Transfer ke kumbung**: titik yang paling sering kehilangan jejak. Saldo per
  lokasi, kontaminasi dan reject dicatat, dan ada **opname** (hitung fisik).
- **Bibit**: F0 (media PDA) → F1 → F2 → baglog. Kadang diproduksi sendiri,
  kadang dibeli. Biaya F0 dan F1 relatif kecil.

Glosarium: HPP = harga pokok produksi per unit; reject = baglog rusak yang
dibuang; kontaminasi = baglog terserang jamur lain; opname = hitung fisik
untuk mencocokkan saldo; kumbung = ruang tumbuh (fruiting).

## 4. Prinsip biaya (wajib dipatuhi)

1. Biaya yang sudah keluar tidak hilang. Total biaya fase dibagi ke unit yang
   **selamat**: `HPP = total biaya / (qty_in - reject)`.
2. Nilai kerugian reject/kontaminasi hanya **MEMO** (sudah termasuk di HPP unit
   selamat). Jangan dijumlahkan dua kali.
3. Biaya dibawa maju per unit dari fase ke fase.
4. Beberapa lot dalam satu proses (sterilisasi) dirata-ratakan tertimbang per run.
5. Tiga lapisan biaya (menyeimbangkan akurasi dan beban input):
   bahan langsung (aktual), overhead mesin (tarif standar per baglog,
   dikoreksi bulanan terhadap tagihan), overhead umum (bulanan: sewa,
   penyusutan, listrik non-mesin).
6. Overhead umum: HPP lot **sementara** memakai tarif bulan lalu, lalu
   **final** saat tutup bulan.
7. Setelah inokulasi, kontaminasi dan hilangnya baglog menaikkan HPP efektif:
   `biaya yang sudah keluar / baglog yang masih hidup`.
8. Semua uang `Decimal`, bukan float.

## 5. Contoh angka (jadikan tes penerimaan)

Semuanya sudah ada sebagai tes di `tests/`. Jangan mengubah hasilnya tanpa
alasan yang jelas.

| Kasus | Hitungan | Hasil |
|---|---|---|
| Sterilisasi run 1 | Lot A 1000 @500, ambil 600, biaya 300/baglog | 800/baglog; sisa A 400 @500 |
| Sterilisasi run 2 | 400 dari A (@500) + 600 dari lot B (@550), biaya 300 | (400×800 + 600×850)/1000 = **830** |
| Sterilisasi dengan reject | 600 @500 + 300, reject 10 | total 480.000, selamat 590, **813,56**; memo 8.000 |
| Inokulasi | 1000 @850, 20 botol F2 @8000, reject 20 | 1.010.000 / 980 = **1.030,61**; memo 20.200 |
| Inokulasi per jenis | 1000 @850; Tiram Putih 600 (12 botol, reject 6), Jamur Kuping 400 (8 botol), penunjang 40.000 dibagi sebanding | TP 630.000/594 = **1.060,61**; JK 420.000/400 = **1.050** |
| Biaya F1 pada F2 | F1 Rp4.000, 1 botol F1 menjadi 50 sampai 60 botol F2 | **80** sampai **66,67** per botol F2 |
| Overhead umum | 3.000.000/10.000 baglog (bulan lalu) vs 3.200.000/8.000 (bulan ini) | sementara **300**, final **400**; HPP 1000 menjadi **1.100** |
| Mixing | bahan 450.000 + mesin 13.500 (**[ILUSTRASI]**), 1000 baglog | **463,50**; dengan reject 50 tanpa mesin: 450.000/950 = **473,68** |
| Saldo dan opname | terima 980; pindah 900 + kontaminasi 20 | inkubasi 60, kumbung 900; hitung fisik 55 = selisih **-5** |
| HPP efektif | 1.010.000 / 955 yang tersisa | **1.057,59** |
| Alur penuh | mixing 1000 @500 → steril @800 → inokulasi (20 botol @8000, reject 20) → pindah 950 + 30 kontaminasi | 960.000 / 950 = **1.010,53** |

Angka dari pemilik: biaya F1 Rp4.000; 1 F1 menjadi 50 sampai 60 F2; contoh bibit
20 botol @8000; contoh kapasitas sterilizer 600 dari 1000 baglog. Lama
inkubasi, tarif mesin, dan jumlah botol per baglog di tes adalah **[ILUSTRASI]**;
minta data nyata dari pemilik.

## 6. Status repo saat ini

Status berikut diperbarui setelah integrasi ke `main` pada 2026-11-03.
Jangan memakai catatan branch/PR historis di versi dokumen sebelumnya sebagai
status terkini.

### 6.1 Integrasi Git

- Pekerjaan `feat/landing-page`, `chore/docker`, `docs/keputusan-sqlite`,
  `docs/rencana`, dan `feat/angka-cleave-zen` sudah terintegrasi ke `main`.
- PR #1 sampai #4 sudah ditutup/merged pada saat verifikasi integrasi.
- Branch kerja lama dipertahankan sebagai arsip; tidak ada yang dihapus.
- `main` adalah acuan pengembangan. Perubahan selanjutnya melalui branch dan PR.

### 6.2 Audit M0 — pemeriksaan statis repository

Audit ini membaca file di `main`; perintah tes dan browser tidak dijalankan
dalam audit ini. Rincian: [AUDIT-M0-2026-11-03.md](AUDIT-M0-2026-11-03.md).
Rancangan implementasi M3: [RANCANGAN-M3.md](RANCANGAN-M3.md).

| Kriteria | Hasil pemeriksaan | Status |
|---|---|---|
| Integrasi branch fondasi | Sudah masuk `main` | selesai |
| Versi Django | `Django>=6.1,<6.2`, sesuai migrasi 6.1.x | selesai secara konfigurasi |
| Docker pengembangan | Dockerfile, Compose, entrypoint tersedia | tersedia; belum diuji |
| Parser angka Python | `core/angka.py` masih menerima titik tunggal sebagai desimal dan menghapus titik berulang tanpa validasi kelompok ribuan; bertentangan dengan kontrak ketat bagian 8 | perlu perbaikan |
| Field angka Django | `produksi/fields.py` tersedia dan form Bahan/Mixing menggunakannya | sebagian; verifikasi cakupan dan konsistensi API masih perlu |
| JavaScript angka | `angka.js` belum menyediakan `Angka.parse`/`Angka.format`; tidak mengelola lifecycle elemen dinamis secara lengkap | perlu perbaikan |
| Pratinjau Mixing | `mixing.js` masih memakai `parseFloat`/`parseInt` pada nilai input | belum sesuai |
| Vendor cleave-zen | Versi unduhan dipatok, tetapi skrip belum memverifikasi SHA-256; file vendor perlu dipastikan tersedia/terlacak | belum selesai |
| Keamanan konfigurasi | `SECRET_KEY` memiliki nilai bawaan dan `DEBUG` aktif secara bawaan | belum aman |
| Tes model alur lot | Belum ditemukan tes khusus yang memadai untuk seluruh guard, constraint, saldo, dan isolasi model alur lot | belum selesai |
| Tes halaman publik | Belum ditemukan tes khusus untuk empat halaman publik dan redirect pengguna | belum selesai |
| CI GitHub Actions | Workflow tes belum ditemukan pada lokasi workflow yang diperiksa | belum selesai |
| Tes otomatis | File tes tersedia, tetapi tidak dijalankan dalam audit ini | belum diverifikasi |
| Tes browser angka | Belum ada bukti pengujian keyboard titik, Alpine/HTMX, dan baris dinamis di browser nyata | belum diverifikasi |

**Kesimpulan M0:** integrasi kode sudah dilakukan, tetapi M0 belum selesai.
Jangan memulai layar M2 atau mengklaim format angka global tervalidasi sebelum
perbaikan parser, JavaScript, keamanan, tes model, CI, dan verifikasi browser
dituntaskan. Pekerjaan M3 boleh dimulai pada lapisan domain/backend, tetapi
form UI baru harus menunggu kontrak angka global stabil.

### 6.3 Kondisi domain yang sudah ada

- Butir berikut adalah baseline `main` saat audit 2026-11-03. Pembaruan
  implementasi branch per 2026-11-04 dicatat pada
  [RANCANGAN-M3.md](RANCANGAN-M3.md).
- `core/hpp.py` dan `core/lots.py` menyediakan logika inti HPP dan alur lot.
- `produksi/models.py` sudah memiliki model bahan, lot, lokasi, sterilisasi,
  inokulasi, inkubasi, dan pergerakan lot; sebagian besar masih berupa skema.
- Pada baseline audit, `Material.stock_qty` masih merupakan saldo langsung.
  Pada branch M3.1, saldo itu sudah dipindahkan ke ledger melalui migrasi data;
  `Material` tidak lagi menyimpan kuantitas stok.
- Pada baseline audit, Mixing memotong stok langsung. Pada branch M3.1, Mixing
  mengunci bahan, menghitung biaya dari rata-rata ledger, dan mencatat mutasi
  konsumsi serta snapshot LotMaterial dalam transaksi yang sama.
- Pembelian bahan, resep, overhead mesin terkonfigurasi, dan overhead umum
  bulanan belum menjadi alur operasional lengkap. Backend model dan layanan
  posting pembelian sudah ada pada branch M3.1; form operasional pembelian
  belum dibuat.

## 7. Peta modul lengkap

Semua modul yang dibutuhkan produk, termasuk yang belum ada. Status: **ada**
(di `main`), **cabang** (sudah dikerjakan, belum di-merge), **model** (hanya
skema), **core** (rumus sudah ada dan teruji), **rencana**, **ditunda**
(keputusan pemilik). Kolom MS = milestone di bagian 9.

| # | Modul | Isi | Status | MS |
|---|---|---|---|---|
| | **Platform dan akun** | | | |
| 1 | Akun, tenant, registrasi | Daftar → menunggu → disetujui lewat `/admin/`; tenant ditangguhkan kehilangan akses | ada | M6 (poles) |
| 2 | Situs publik | Landing, fitur, cara kerja, tentang | cabang | M0 |
| 3 | Peran dan izin | Pemilik, manajer, operator lapangan | rencana | M6 |
| 4 | Konsol admin platform | Daftar tenant, setujui/tolak/tangguhkan, pemakaian | sebagian (Django admin) | M6 |
| 5 | Pengaturan tenant | Lama inkubasi per jenis, kapasitas sterilizer, tarif standar, harga F1 bawaan | rencana | M3 |
| 6 | Notifikasi | Email (pendaftaran, lot jatuh tempo pindah); WhatsApp/Telegram untuk alert IoT | rencana | M6, M9 |
| 7 | Audit log | Siapa mengubah apa, terutama koreksi dan opname | rencana | M6 |
| 8 | Langganan | Paket dan batas pemakaian (belum aktif) | rencana | M6, M10 |
| 9 | Backup, ekspor, impor | Backup terjadwal ke luar server; ekspor data per tenant; impor CSV saldo awal | rencana | M3 (impor), M6 |
| 10 | Syarat, privasi, bantuan | Halaman hukum (UU PDP), dokumentasi pengguna | rencana | M6, M10 |
| 11 | Observabilitas | Log terstruktur, pelacakan error, pemantauan dari luar | rencana | M8 |
| | **Master data** | | | |
| 12 | Bahan baku | Nama, satuan, harga, stok (stok masih diubah langsung) | ada | M3 |
| 13 | Jenis jamur | Master: nama, kode, lama inkubasi (sekarang `Lot.variety` berupa teks) | rencana | M1 |
| 14 | Lokasi | Ruang inkubasi, kumbung, rak | model | M2 |
| 15 | Mesin dan tarif | Mixer, press, sterilizer; tarif standar per baglog | rencana | M3 |
| 16 | Peralatan dan penyusutan | Sumber nilai overhead umum; daftar sederhana, bukan akuntansi aset **[SARAN]** | rencana | M3 |
| 17 | Kontak | Pemasok (M3), pembeli (M5) | rencana | M3, M5 |
| 18 | Resep | Bahan dan jumlah per baglog, berversi | backend di branch; UI pending | M3 |
| 19 | Penyebab reject/kontaminasi | Daftar penyebab untuk laporan | rencana | M2 |
| | **Produksi baglog** | | | |
| 20 | Mixing/Logging | Bahan + overhead mesin → lot; stok dipotong | ada | M0 (angka), M3 (resep) |
| 21 | Sterilisasi | Per kapasitas, FIFO atau manual, rata-rata tertimbang | model + core | M1, M2 |
| 22 | Inokulasi | Per jenis jamur, bibit dan bahan penunjang | model + core | M1, M2 |
| 23 | Inkubasi | Sisa hari, peringatan pindah | model + core | M1, M2 |
| 24 | Transfer, saldo, opname | Saldo per lokasi, kontaminasi, selisih | model + core | M1, M2 |
| 25 | Garis keturunan lot | Telusur lot baglog ke lot asal dan lot bibit | rencana | M2, M4 |
| 26 | Label dan QR | Label lot/rak, pindai dari HP | rencana | M7 |
| | **Bibit** | | | |
| 27 | Produksi bibit F0/F1/F2 | Modul sendiri, bisa dimatikan per tenant | backend + UI; gating modul pending | M4 |
| 28 | Pembelian bibit | Lot bibit dengan HPP beli | backend + UI | M4 |
| | **Biaya** | | | |
| 29 | Stok bahan (ledger) dan pembelian | Mutasi masuk/keluar, harga rata-rata tertimbang | rencana | M3 |
| 30 | Overhead mesin | Tarif standar + rekonsiliasi bulanan | rencana | M3 |
| 31 | Overhead umum dan tutup bulan | Tarif per baglog; HPP sementara → final | core, layar rencana | M3 |
| 32 | Tenaga kerja | Upah belum punya tempat di model biaya. Default sementara: bagian overhead umum bulanan; payroll penuh ditunda | **celah** | M3 (pertanyaan 11) |
| | **Hasil dan niaga** | | | |
| 33 | Panen dan grade | Per lot di kumbung | rencana | M5 |
| 34 | Penjualan | Pembeli, kg, harga | rencana | M5 |
| 35 | Laba/rugi | Per lot, jenis, bulan; HPP per kg | rencana | M5 |
| | **Laporan** | | | |
| 36 | Dashboard | Saldo per lokasi, lot inkubasi siap pindah, kontaminasi bulan ini; menjadi halaman awal tenant | dashboard awal | sebelum M5; perluasan M5 |
| 37 | Laporan dan ekspor | PDF (WeasyPrint), Excel (openpyxl) | rencana | M5 |
| | **Monitoring** | | | |
| 38 | IoT kumbung | ESP32, MQTT, TimescaleDB, dashboard, alert | rencana | M9 |
| | **Teknis lintas modul** | | | |
| 39 | CI | GitHub Actions: `pytest` + `manage.py test` | rencana | M0 |
| 40 | Docker (dev) | Compose, SQLite di volume | cabang | M0 |
| 41 | Format angka (cleave-zen) | Bagian 8 | ada di cabang integrasi | M0 |
| 42 | Tailwind CLI, HTMX, PWA | CDN diganti CLI; HTMX sudah di cabang; PWA | sebagian cabang | M7 |
| 43 | PostgreSQL, RLS, Celery/Redis, deployment | Bagian M8 | rencana | M8 |
| | **Ditunda (keputusan pemilik)** | | | |
| 44 | Absensi fingerprint (`pyzk`), payroll, akuntansi umum, aplikasi native, analitik ad-hoc | Backlog | ditunda | - |

### 7.1 Tambahan dan perubahan cakupan (2026-11-04)

Rincian: [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md). Keputusan:
[KEPUTUSAN-2026-11-04.md](KEPUTUSAN-2026-11-04.md). Nomor memakai awalan **T**
agar nomor 1 sampai 44 di atas tidak bergeser. Semua status **rencana**.

| # | Modul | Isi | MS |
|---|---|---|---|
| T1 | Paket modular | `Plan`, `Module`, `Subscription`, kuota, `requires_module`, menu per paket | awal M3 (kerangka, **[SARAN]**), M6 (poles) |
| T2 | Shell UI | Sidebar collapsible, topbar (judul, info, avatar), registry menu, layout 3 baris | sebelum layar operasional M3 **[SARAN]** |
| T3 | Pengaturan umum dan tema | Profil usaha, logo untuk invoice, tema light/dark dan warna aksen | M3 |
| T4 | Impor Excel stok awal | Template `.xlsx`, pratinjau validasi, saldo awal sebagai mutasi ledger | M3 (memperluas #9) |
| T5 | Stok jamur | Ledger per (jenis, grade); masuk dari panen, keluar dari penjualan, cadangan dari pesanan | M5 |
| T6 | Portal pelanggan | Akses pelanggan ke Stok Jamur, Pesanan, Transaksi (termasuk belum dibayar) | M5b |
| T7 | Pemesanan | Pesanan → disetujui → dipenuhi menjadi invoice; cadangan stok | M5b |
| T8 | Harga per pelanggan | Harga dasar tenant dan penimpaan per pelanggan, berlaku mulai tanggal | M5b |
| T9 | Piutang dan pembayaran | Invoice, pembayaran, sisa tagihan, umur piutang | M5, M5b |
| T10 | QR level rak | Token URL per rak, aksi pindah/panen/afkir dari ponsel | M7 (menggantikan "label per lot/rak" di #26) |

Perubahan pada modul yang sudah ada: #3 Peran dan izin bertambah peran
`pelanggan` (M6); #8 Langganan menjadi kerangka T1; #15 Mesin dan tarif menyimpan
daya, harga perolehan, nilai sisa, umur ekonomis; #17 Kontak memakai penanda peran
pembeli/pemasok; #26 Label dan QR menjadi level rak; #13 Jenis jamur diisi data
awal tiga jenis dan dapat diubah tenant.

### 7.2 Milestone M5b (baru, setelah M5)

Portal pelanggan, pemesanan, dan harga per pelanggan (T5 sampai T9). **Selesai
bila:** pelanggan yang diundang melihat stok jamur dan transaksinya sendiri (tidak
bisa melihat data pelanggan lain, tenant lain, maupun HPP), membuat pesanan yang
disetujui tenant, dan sisa tagihan tampil benar dari data pembayaran; tes lintas
pelanggan dan lintas tenant lulus untuk semua view portal.

## 8. Konvensi format angka (cleave-zen, global)

**[KEPUTUSAN PEMILIK, 2026-11-03]** Semua input angka di form memakai
**cleave-zen** secara global, bukan Cleave.js 1.x. Tampilan Indonesia:
titik sebagai pemisah ribuan dan koma sebagai desimal
(`1.234.567,89`). Nilai kanonik server/API/tes adalah `Decimal`
(`1234567.89`).

Implementasi pada cabang fitur yang sedang diintegrasikan:
`static/js/angka.js` menjadi satu-satunya pembungkus formatter browser;
`core/angka.py` menjadi satu-satunya parser dan pemformat Python.
Vendor browser disimpan di `static/js/vendor/cleave-zen.umd.js` dan
skrip pengambilannya ada di `scripts/fetch-static-vendor.sh`. Tidak
memerlukan Node.js di server.

- Jangan menambahkan pemanggilan formatter angka langsung di halaman lain.
  Semua integrasi UI harus melalui `static/js/angka.js`.
- Jangan menggunakan `parseFloat` untuk nilai uang/jumlah; gunakan
  `Angka.parse` untuk pratinjau dan `Decimal` di server sebagai sumber
  kebenaran.
- Format input yang ditampilkan adalah `1.234,56`; nilai yang disimpan
  harus kanonik `1234.56`. Format ambigu atau tidak valid harus ditolak.
- Perilaku pada keyboard titik/desimal dan sinkronisasi Alpine/HTMX tetap
  perlu diverifikasi di browser nyata; jangan menganggap tes Python saja
  membuktikan perilaku UI.


### Format

| Konteks | Format | Contoh |
|---|---|---|
| Tampilan dan ketikan pengguna | titik = ribuan, koma = desimal | `1.234.567,89` |
| Penyimpanan, JSON, API, tes | `Decimal` kanonik: titik desimal, tanpa ribuan | `1234567.89` |

Format tampilan sama dengan filter `rp` yang sudah ada (`Rp 1.234,56`).

### Preset (dipilih lewat atribut `data-angka`)

| Preset | Untuk | Desimal maks | Negatif |
|---|---|---|---|
| `rupiah` | harga, biaya, overhead | 2 | tidak |
| `qty` | jumlah bahan (kg, liter, dst.) | 3 | tidak |
| `takaran` | takaran resep per baglog | 6 | tidak |
| `tarif` | tarif energi per satuan | 4 | tidak |
| `int` | baglog, botol, reject | 0 | tidak |
| `selisih` | opname dan penyesuaian baglog | 0 | ya |

Desimal maksimum mengikuti kolom model (mis. `Material.unit_price` 2 desimal,
`LotMaterial.qty` 3 desimal, `MachineRate.rate_per_unit` 4 desimal). Preset baru
ditambahkan di `angka.js`, bukan di template. Bila penyesuaian stok bahan perlu
desimal bertanda, tambahkan preset.

### Aturan

1. **Elemen input:** `<input type="text" inputmode="decimal">` (`numeric` untuk
   `int`), `autocomplete="off"`, placeholder contoh. Jangan `type="number"`:
   pemisah ribuan membuat nilainya ditolak browser.
2. **Satu parser, di server.** `core/angka.py` (Python murni, tanpa Django):
   `parse_angka(teks) -> Decimal | None` dan `format_angka(nilai, desimal) -> str`.
   Parser **ketat**: titik hanya boleh sebagai pemisah ribuan (kelompok tepat 3
   digit), koma hanya sebagai desimal. Format ambigu **ditolak** dengan pesan
   "Format angka tidak valid. Contoh: 1.234,5". Alasannya: bila JavaScript mati
   atau gagal, `12.5` tidak boleh diam-diam menjadi `125`. Gagal keras lebih
   baik daripada uang yang salah 10 kali. Batas digit dan jumlah desimal
   diperiksa oleh field form (`max_digits`, `decimal_places`), bukan parser.
3. **Django:** `AngkaDecimalField`, `AngkaIntegerField`, dan widget `AngkaInput`
   dalam satu modul (`produksi/fields.py`). Widget menambah `type="text"`,
   `inputmode`, dan `data-angka`. Semua form uang/jumlah memakainya; tidak ada
   `forms.DecimalField` atau `IntegerField` mentah untuk uang dan jumlah. Input
  yang ditulis tangan di template (mis. baris bahan pada modal Mixing di
  `partials/forms/lot_mixing.html`) memakai partial bersama, bukan atribut
  yang disalin-tempel.
4. **Tampilan:** filter `rp` dan `num` memanggil `format_angka`. Tidak ada
   pemformat angka lain di template atau JavaScript.
5. **JavaScript:** `angka.js` (a) membungkus cleave-zen dan menyediakan
   `Angka.parse(teks)` dan `Angka.format(angka, preset)` untuk pratinjau;
   (b) aktif otomatis untuk `[data-angka]` saat halaman dimuat, setelah swap
   HTMX, dan untuk elemen yang ditambahkan Alpine (mis. `x-for` baris bahan),
   misalnya lewat `MutationObserver`; (c) memanggil `destroy()` saat elemen
   dilepas. Tidak ada inisialisasi formatter vendor di file lain.
6. **Submit:** nilai terformat dikirim apa adanya; server satu-satunya yang
   mengurai. Jalur kedua (mengirim nilai mentah dari formatter) ditolak karena
   berarti dua sumber kebenaran, dan perilakunya belum terverifikasi.
7. **Titik di keyboard.** Keyboard berbahasa Inggris di HP menampilkan titik
   sebagai pemisah desimal, sedangkan formatter dengan pemisah `.` bisa
   menganggapnya pemisah ribuan sehingga `12.5` berubah menjadi `125`
   **[RISIKO, PERLU DIVERIFIKASI di Android dan iOS]**. Bila terbukti,
   `angka.js` mengubah ketikan `.` menjadi `,` pada preset yang punya desimal
   dan mengabaikannya pada `int`, sebelum formatter memprosesnya.
8. **Pratinjau Alpine:** `x-model` pada input yang diformat cleave-zen bisa
   membaca nilai sebelum atau sesudah pemformatan, tergantung urutan pendengar
   event **[PERLU DIVERIFIKASI di browser]**. Aturan yang tidak bergantung pada
   hasilnya: `angka.js` mengirim event kustom `angka:input` setelah memformat,
   dan pratinjau memakai `Angka.parse(el.value)`. `mixing.js` tidak boleh lagi
   memakai `parseFloat` pada nilai input. Angka di JavaScript hanya pratinjau;
   yang tersimpan dihitung server.
9. **Cakupan dan penegakan:** semua input angka di semua form. Pengecualian:
   tanggal, email, kata sandi, kode/ID, nomor telepon, tahun. Tes penegak:
   (a) tidak ada field uang/jumlah di `produksi/forms.py` yang tidak memakai
   `AngkaInput`; (b) tidak ada `type="number"` untuk uang/jumlah di `templates/`.
10. **Vendor:** file cleave-zen di `static/js/` (pola yang sama dengan HTMX dan
    Alpine), versi eksak, diunduh skrip dengan verifikasi SHA-256. Bila
    reproduksibilitas lebih penting daripada repo ringan, commit saja file vendor
    (ukurannya kecil) **[SARAN]**.

### Tabel tes emas (Python dan JavaScript harus sama)

| Masukan | Hasil |
|---|---|
| `1.234.567,89` | `1234567.89` |
| `1.234` | `1234` |
| `1234` | `1234` |
| `0,5`, `0.5`, `,5`, `.5` | `0.5` |
| `12.5`, `1234.5` | nilai desimal `12.5`, `1234.5` |
| `-1.500` | `-1500` (titik ribuan tiga digit tetap mengikuti konteks Indonesia) |
| `` (kosong) | `None` (field `required` yang menolak) |
| `1.23.456`, `1,234.5` | **ditolak** |
| `abc`, `1e3`, `1 234`, `NaN`, `Infinity` | **ditolak** |
| `1.234,` (koma di ujung) | **ditolak**; periksa apakah formatter meninggalkannya saat blur, bila ya normalkan di `angka.js` |

### Rencana kerja (M0 bagian B), satu PR per butir

- **B1** `core/angka.py` + tes dari tabel di atas; parser menerima titik desimal dan koma desimal, sedangkan angka ambigu tiga digit seperti `1.234` tetap dianggap ribuan.
- **B2** `produksi/fields.py`; pindahkan `MaterialForm` dan `LotForm`; filter
  `rp`/`num` memakai `format_angka`; tes Django (POST `1.234,5` tersimpan
  `1234.5`; POST `12.5` menghasilkan error form, bukan 500).
- **B3** `static/js/angka.js`, vendor cleave-zen (skrip unduh + SHA-256),
  `base.html`, partial input angka, dan `mixing.js` memakai `Angka.parse`.
- **B4** Tes JS untuk `Angka.parse/format` dengan tabel yang sama (`node --test`
  di CI saja; Node tidak dipakai di server) **[SARAN]**; tes browser (mis.
  Playwright): mengetik `1234567,5` tampil `1.234.567,5`; baris bahan yang
  ditambah otomatis terformat; titik di keyboard (aturan 7); pratinjau HPP sama
  dengan hitungan server untuk masukan yang sama; submit tersimpan benar.
- **B5** Tes penegak (aturan 9).

**Selesai bila:** semua form uang/jumlah yang ada (Bahan, Mixing) memakai Cleave
lewat `data-angka`; hanya ada satu parser dan satu pemformat; tabel tes emas
lulus di Python dan JavaScript; risiko aturan 7 dan 8 sudah diuji dan hasilnya
dicatat di PR; tidak ada inisialisasi formatter vendor di luar `angka.js`.

## 9. Roadmap

Urutan = prioritas. Tiap milestone menyebut **Selesai bila** (kriteria
penerimaan). Tandai MVP: M0 sampai M5 adalah inti produk; M6 sampai M10
membuatnya siap dipakai orang lain.

### M0. Fondasi stabil

- Tinjau dan gabungkan pekerjaan yang sudah ada di cabang, satu PR per cabang:
  PR #1 (`docs/keputusan-sqlite`, hanya `CLAUDE.md`), lalu `feat/landing-page`
  (sudah memuat commit `chore/docker`; atau gabungkan `chore/docker` lebih dulu).
  Cek konflik di `CLAUDE.md` dan `README.md` antar cabang.
- Tes untuk halaman publik (`/`, `/fitur/`, `/cara-kerja/`, `/tentang/`): 200
  untuk tamu; pengguna masuk diarahkan ke `/lots`, superuser ke `/admin/`.
- Konfigurasi aman: `SECRET_KEY` wajib dari lingkungan dan `DEBUG` mati secara
  bawaan (celah 10). `docker-compose.yml` boleh tetap berisi nilai dev.
- Tambah CI GitHub Actions yang menjalankan `python -m pytest` dan
  `python manage.py test` pada tiap push/PR. **[SARAN]** Ini menyelesaikan
  masalah AI di sandbox yang tidak bisa memasang Django: hasil tes tetap
  terverifikasi otomatis.
- Versi Django: `feat/landing-page` sudah menetapkan `Django>=6.1,<6.2`;
  pastikan itu ikut masuk ke `main`.
- Tes untuk model alur lot: guard `save()` (tenant lain, fase lot salah),
  constraint database (`qty_out = qty_in - reject`, tanda `delta` per jenis,
  `transfer_id`), `Location.saldo_lot`, keunikan per tenant, isolasi lintas tenant.
- Putuskan **login berbasis email sekarang** (selagi belum ada data produksi);
  menggantinya belakangan menyakitkan. Perlu persetujuan pemilik.
**Bagian B. Format angka global (Cleave).** Kerjakan sebelum layar baru di M2,
supaya semua form baru langsung memakainya. Rincian dan butir B1 sampai B5 ada
di bagian 8.

- **Selesai bila:** CI hijau di `main`; semua model baru punya tes; tidak ada
  celah nomor 1, 4, 9, 10, dan 11; kriteria "Selesai bila" di bagian 8 terpenuhi.

### M1. Layanan alur lot (tanpa UI)

Lapisan layanan (mis. `produksi/services/`), tipis, memanggil `core/` untuk semua
rumus. View tidak menghitung biaya sendiri.

Status implementasi — 2026-11-08, M1 selesai:

- `produksi/services/lots.py` menyediakan `create_mixing_lot()` untuk membuat
  lot Mixing, mengambil biaya dari ledger, dan mencatat konsumsi bahan dalam
  satu transaksi. View Mixing hanya memvalidasi input lalu memanggil layanan.
- `run_sterilization()` mengunci lot sumber, memilih FIFO atau pilihan manual,
  menghitung sisa dari `SterilizationInput`, lalu menyimpan lot output, run,
  dan snapshot input secara atomik. Tes mencakup hitungan tangan, sisa sumber,
  reject invalid, dan isolasi tenant.
- `run_inoculation()` membagi lot steril per jenis melalui `core.lots`, memilih
  F2 FIFO atau manual, menyimpan batch dan HPP, mencatat konsumsi bibit melalui
  layanan ledger yang ada, membuat jadwal inkubasi, dan menambah saldo awal di
  lokasi inkubasi dalam satu transaksi.
- `transfer_lot()`, `record_lot_loss()`, dan `opname_lot()` membangun saldo dari
  `LotMovement`, memvalidasi operasi melalui `core.Ledger`, lalu menulis mutasi
  dalam transaksi dengan penguncian lot/lokasi.
- Model `Variety` tenant-scoped menyimpan nama, kode, lama inkubasi opsional,
  dan status aktif. Migrasi `0016` membuat tiga jenis default untuk tenant yang
  sudah ada, mempertahankan nama lama (termasuk nama yang tidak ada di daftar
  default) saat mengubah `Lot.variety` dari teks menjadi FK, serta dapat
  dibalik. Registrasi tenant baru juga membuat tiga jenis default tanpa
  mengarang durasi inkubasi.
- Inokulasi menerima ID master Variety; kode dan lama inkubasi dibaca dari
  master. Jenis yang tidak aktif, lintas tenant, atau belum memiliki lama
  inkubasi ditolak. Kode master dipakai pada kode lot hasil.
- Tes service baru mencakup contoh hitung inokulasi per jenis, konsumsi F2,
  inkubasi, saldo lokasi, FIFO yang tidak melompati lot tertua yang kurang,
  penolakan saldo negatif, rollback, isolasi tenant, serta backfill dan rollback
  migrasi. Tes konkurensi dua run yang berebut lot tersedia untuk backend yang
  mendukung `select_for_update`; tes ini dilewati pada SQLite karena backend
  tersebut tidak menyediakan row lock. Tes terfokus lokal dijalankan pada
  2026-11-08.
- M1 tidak mencakup UI operasi; layar master lokasi dan alur produksi tetap
  menjadi pekerjaan M2.

- `create_mixing_lot` (pindahkan dari `views._create_lot`).
- `run_sterilization`: muat lot MIXED berurutan tertua dengan sisa > 0 dengan
  `select_for_update()`, bangun `hpp.Lot`, panggil `core.lots.sterilize_run`,
  simpan `Lot` STERILIZED + `SterilizationRun` + `SterilizationInput` dalam
  satu `transaction.atomic()`.
- `run_inoculation`: `core.lots.inoculate_by_variety` → satu `Lot` INOCULATED per
  jenis + `InoculationRun/Batch` + `IncubationRecord` + `LotMovement` masuk ke
  lokasi inkubasi.
- `transfer_lot`, `record_loss`, `opname`: tulis `LotMovement` mengikuti aturan
  `core.Ledger` (saldo tidak negatif; validasi di bawah kunci).
- Sisa baglog per lot: diturunkan dari data (bukan kolom yang diubah), dengan kunci.
- Master jenis jamur (`Variety`: nama, kode, lama inkubasi) menggantikan
  `Lot.variety` yang berupa teks. Migrasi baru (jangan edit migrasi lama) beserta
  pemindahan data yang ada; selaraskan dengan `core.lots.variety_code`.
- **Selesai bila:** setiap fungsi punya tes dengan angka di bagian 5; tes
  konkurensi (dua run berebut lot yang sama); tes isolasi tenant; rumus tidak
  ada di luar `core/`.

### M2. Layar produksi

Status implementasi — 2026-11-08, M2 dimulai:

- Halaman `/settings/locations/` menyediakan daftar lokasi, metrik total/aktif/
  inkubasi, modal tambah dan ubah, serta aksi aktif/nonaktif melalui konfirmasi
  global. Akses hanya untuk admin tenant; nama duplikat case-insensitive dan
  akses silang tenant ditolak.
- Lokasi dengan saldo LotMovement nonnol tidak dapat dinonaktifkan. Tindakan
  memakai POST dan hasilnya menggunakan toast global. Tes UI mencakup alur
  tambah/ubah, validasi, isolasi, hak admin, serta larangan menonaktifkan saldo.

Pembaruan lanjutan — 2026-11-08:

- Halaman `/sterilization/` menampilkan saldo lot mixing yang tersedia, riwayat
  100 run terbaru, sumber lot, reject, total biaya, dan HPP. Modal mendukung
  FIFO default serta pemilihan manual; jumlah memakai `data-angka="int"`, biaya
  memakai `data-angka="rupiah"`, dan server memakai parser angka global.
- POST memanggil `run_sterilization()` yang mengunci dan menghitung ulang sisa
  sumber sebelum menyimpan. Tes mencakup FIFO/manual, HPP hitung tangan,
  reject invalid, angka manual ambigu, dan isolasi tenant.
- Validasi lokal: 20 tes UI/service lulus; satu tes konkurensi dilewati di
  SQLite karena backend tidak menyediakan row lock. `manage.py check` dan
  `makemigrations --check --dry-run` bersih.

Pembaruan lanjutan — 2026-11-08:

- Halaman `/settings/varieties/` menyediakan modal tambah/ubah master Variety,
  kode, status aktif, dan lama inkubasi melalui field angka global. Durasi yang
  belum dikonfigurasi terlihat jelas dan jenis tersebut tidak dapat dipilih
  untuk inokulasi.
- Halaman `/inoculation/` menyediakan modal inokulasi per jenis: lot steril,
  lokasi inkubasi, jumlah baglog, botol F2, reject, pilihan lot bibit manual
  atau FIFO, serta biaya penunjang. Hasil menampilkan HPP per jenis dan lot
  keluaran.
- Halaman yang sama menampilkan jadwal dan sisa hari inkubasi, termasuk lot siap
  pindah atau terlambat. Durasi disalin ke `IncubationRecord` saat run dibuat.
- Validasi lokal gabungan: 31 tes UI inokulasi, layanan lot, bibit, dan laporan
  lulus; satu tes konkurensi dilewati di SQLite. `manage.py check` dan
  `makemigrations --check --dry-run` bersih.
- Halaman `/lot-movements/` menampilkan saldo per lot/lokasi dan 100 mutasi
  terbaru. Modal menyediakan transfer ke kumbung aktif, pencatatan kontaminasi
  atau reject, serta opname dengan selisih ledger dan catatan.
- Tes UI mencakup transfer berpasangan, kehilangan, opname, input angka ambigu,
  dan isolasi tenant. Validasi 2026-11-08 melalui `.venv`: seluruh 235 tes
  Django lulus (6 dilewati), seluruh 123 tes pytest lulus (6 dilewati),
  `manage.py check` bersih, dan `makemigrations --check --dry-run` tidak
  menemukan perubahan skema.

- Master lokasi (kumbung, rak): tambah, ubah, nonaktifkan.
- Sterilisasi: lot sumber (default tertua dulu, bisa dipilih manual), kapasitas,
  biaya/baglog, reject, ringkasan HPP, dan asal lot ditampilkan.
- Inokulasi: lot steril, satu baris per jenis (baglog, botol bibit, harga per
  botol, reject), bahan penunjang, ringkasan HPP per jenis.
- Inkubasi: daftar lot dan sisa hari; peringatan lot yang harus dipindah
  (`core.lots.due_for_transfer`); lama inkubasi per jenis di pengaturan.
- Transfer ke kumbung: jumlah pindah, kontaminasi saat pindah, tujuan; saldo per
  lokasi; opname dengan tampilan selisih.
- Kontaminasi/reject di kumbung dengan penyebab dari master penyebab (dipakai
  laporan di M5).
- Tampilan garis keturunan lot: dari lot ini ke lot asalnya (dan lot bibit di M4).
- Semua input angka memakai `data-angka` (bagian 8).
- Angka di JavaScript hanya pratinjau; yang tersimpan selalu dihitung server.
- **Selesai bila:** pemilik bisa mencatat satu siklus penuh di kebunnya sendiri
  (dogfooding) dan angkanya cocok dengan hitungan tangan.

### M3. Bahan, resep, dan overhead

- Stok bahan sebagai ledger mutasi (masuk, keluar, penyesuaian) dengan harga
  rata-rata tertimbang; peringatan stok tidak cukup.
- Pembelian bahan sederhana (tanggal, pemasok, jumlah, harga).
- Resep dengan versi (bahan dan jumlah per baglog): form Mixing memilih resep
  (preset) atau input manual; perubahan resep tidak mengubah biaya lot lama;
  "simpan sebagai resep baru".
- Overhead mesin: master mesin dan tarif standar per baglog (kW × jam × tarif
  listrik / baglog; liter/jam × harga BBM / baglog), bisa ditimpa per proses;
  rekonsiliasi bulanan terhadap tagihan aktual.
- Overhead umum bulanan: input bulanan → tarif per baglog diproduksi bulan itu
  → HPP lot sementara menjadi final saat tutup bulan (`hpp.true_up`); status
  tampil jelas di layar dan laporan.
- Pengaturan tenant: lama inkubasi per jenis, kapasitas sterilizer, tarif
  standar, harga F1 bawaan. Tambahan 2026-11-04 (RANCANGAN-PLATFORM.md bagian 5):
  profil usaha, logo, dan tema; jenis jamur dan mesin sebagai master tenant
  (mesin dengan daya dan data penyusutan); impor Excel stok awal dengan pratinjau
  validasi dan kolom Jumlah Awal. Hanya pemilik/admin tenant yang dapat mengubah
  pengaturan. Form baru menunggu gerbang bagian 14.
- Kerangka paket modular (T1) dan shell UI dengan layout 3 baris (T2) disarankan
  dibangun di awal M3, sebelum layar operasional pertama (**[SARAN]**, menunggu
  persetujuan pemilik: RANCANGAN-PLATFORM.md bagian 9 nomor 1).
- Peralatan dan penyusutan sebagai sumber nilai overhead umum bulanan
  **[SARAN]**: daftar sederhana, bukan akuntansi aset. Kontak pemasok untuk
  pembelian bahan.
- Tenaga kerja: upah rutin masuk overhead umum bulanan; upah borongan yang dapat
  ditelusuri ke lot/proses menjadi biaya langsung. Payroll penuh tetap ditunda
  (keputusan pemilik, 2026-11-03).
- Impor CSV untuk saldo awal (bahan, lot yang sedang berjalan) supaya
  pembudidaya bisa pindah dari buku tanpa mengetik ulang **[SARAN]**.
- **Selesai bila:** input mixing lebih cepat dari buku (hitung ketukan/waktu),
  dan tutup bulan memperbarui HPP lot dengan benar (tes dari contoh bagian 5).

### M4. Produksi bibit (F0/F1/F2)

Rancangan implementasi dan status backend: [RANCANGAN-M4.md](RANCANGAN-M4.md).

Catatan usulan perubahan 2026-11-08 di RANCANGAN-M4.md mengusulkan alur bibit
terpisah dengan inkubasi sebelum reject dan stok siap pakai ditetapkan. Usulan
ini belum diputuskan; spesifikasi dan implementasi M4 saat ini belum mengikuti
alur tersebut. Bahas dan sepakati dulu sebelum mengubah model, layanan, atau UI.

Catatan navigasi M4 tanggal 2026-11-08 meminta grup **Produksi Bibit** dengan
menu Mixing Bahan, Sterilisasi, dan Inokulasi, serta klasifikasi penggunaan
bahan tenant-defined yang masuk ke template impor stok awal. Keputusan dan
catatan penggunaan bahan per fase ada di RANCANGAN-M4.md. Halaman proses bibit,
kolom/relasi klasifikasi Material, dan pembatasan bahan per fase belum
diimplementasikan; lihat rancangan tersebut sebelum mengerjakan karena route
proses yang ada sekarang milik baglog dan desain fase masih perlu dibahas.
Catatan itu juga memuat kebutuhan overhead bahan penunjang berklasifikasi Bibit
pada inokulasi; cara alokasi dan kaitannya dengan HPP belum diputuskan.

Modul sendiri yang berbagi mesin lot yang sama; fitur bisa diaktifkan per tenant
(sebagian pembudidaya hanya membeli bibit).

- F0: catat saja. F1: biaya standar (default Rp4.000/botol, bisa diedit), dibeli
  atau dibuat. F2: lot produksi (bahan media, sterilisasi, hasil botol, reject);
  biaya F1 per F2 = biaya F1 / jumlah F2 per F1.
- Pembelian bibit sebagai lot dengan HPP beli. Pada inokulasi pilih lot bibit
  (default tertua).
- Garis keturunan: `InoculationBatch.seed_lot_code` menjadi FK ke lot bibit; lot
  baglog mencatat lot bibit asalnya.
- Laporan: HPP F2 buatan sendiri vs harga beli; kontaminasi per lot bibit.
- **Selesai bila:** bisa menjawab "apakah bibit sendiri lebih murah dan lebih
  jarang terkontaminasi?" dan menelusuri lonjakan kontaminasi ke lot bibit.

### M5. Panen, penjualan, laba/rugi, laporan

- Panen per lot di kumbung (tanggal, kg, grade); hasil per baglog.
- Penjualan sederhana (tanggal, pembeli, kg, harga). Penjualan sering campuran
  lintas lot: nilai panen per lot = kg × harga rata-rata hari itu **[SARAN,
  pemilik harus memutuskan aturannya]**.
- Kontak pembeli.
- Laba/rugi per lot, per jenis, per bulan; HPP per kg panen.
- Dashboard operasional awal dikerjakan sebelum M5; M5 melanjutkan panen,
  penjualan, laba/rugi, dan laporan berbasis data tersebut.
- Laporan: kontaminasi (per fase, kumbung, lot bibit, nilai Rupiah), HPP, saldo
  baglog per lokasi, pemakaian bahan. Ekspor PDF (WeasyPrint) dan Excel (openpyxl).
- **Selesai bila:** pemilik melihat laba per lot dan per jenis jamur, dan
  laporan kontaminasi menunjukkan sumber kerugian terbesar.

### M5b. Portal pelanggan dan pemesanan

Setelah M5, karena butuh stok jamur, penjualan, dan piutang. Isi dan kriteria:
bagian 7.2 dan [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md) bagian 4.

### M6. Produk multi-tenant siap pilot

- Peran per tenant: pemilik, manajer, operator lapangan (izin per peran).
- Registrasi: pemberitahuan ke admin (email), onboarding awal (lokasi, bahan,
  resep contoh per jenis jamur).
- Keamanan: pembatasan percobaan login, reset kata sandi, verifikasi email,
  cookie aman di HTTPS, `SECRET_KEY` dan kredensial dari variabel lingkungan.
- Ekspor data per tenant, backup terjadwal dengan salinan di luar server, audit
  log (terutama koreksi dan opname).
- Batas pemakaian (jumlah kumbung/sensor) dan kerangka langganan (belum aktif).
- Konsol admin platform sederhana (daftar tenant, setujui/tolak/tangguhkan,
  pemakaian) bila penyetujuan lewat `/admin/` mulai merepotkan; notifikasi email
  (pendaftaran, lot jatuh tempo pindah); halaman Syarat dan Privasi.
- Kepatuhan UU Pelindungan Data Pribadi: konsultasikan ke ahli hukum sebelum
  menyimpan data pribadi (apalagi biometrik). Dokumen ini bukan nasihat hukum.
- **Selesai bila:** tenant tidak bisa melihat atau mengubah data tenant lain
  (tes dari seluruh view), dan alur daftar → setuju → pakai berjalan mulus.

### M7. UI interaktif, mobile, PWA

- Tailwind CLI mandiri (tanpa Node di server) menggantikan CDN; HTMX (sudah
  dipasang di `feat/landing-page`) untuk tabel, filter, dan form dinamis; Alpine
  untuk interaksi lokal.
- Responsif desktop, tablet, HP; input cepat di HP (angka besar, sedikit ketukan).
- QR label per lot/rak (pindai lewat kamera web) untuk panen, kontaminasi, transfer.
- PWA bisa dipasang. Input offline (service worker + IndexedDB) hanya bila pilot
  menunjukkan perlunya; tanyakan kondisi internet kebun pembudidaya lain.
- **Selesai bila:** pembudidaya non-teknis menyelesaikan tugas harian di HP tanpa
  bantuan (uji dengan 2 sampai 3 orang).

### M8. PostgreSQL, isolasi data, dan deployment

Dilakukan atas keputusan pemilik, paling lambat sebelum data pilot dan sebelum M9.

- Migrasi SQLite → PostgreSQL: tambahkan layanan PostgreSQL ke Docker Compose
  yang ada, `DATABASES` dari lingkungan (sekarang `DATABASE_PATH`), CI menguji di PostgreSQL, konversi data, uji ulang semua HPP
  (SQLite tidak punya tipe desimal sungguhan).
- Row-Level Security: kebijakan per tabel tenant lewat migrasi SQL dan
  `app.current_tenant` per transaksi (di middleware); tes yang sengaja
  menembus tenant.
- `select_for_update()` menjadi efektif; tinjau ulang penguncian di M1.
- Deployment server bersama: Docker Compose (gunicorn, PostgreSQL, Redis, Caddy),
  staging, backup, log terstruktur, pelacakan error, pemantauan dari luar (ping).
- Celery + Redis untuk tutup bulan, alert, dan laporan terjadwal.
- **Selesai bila:** semua tes hijau di PostgreSQL, tes RLS membuktikan isolasi
  walau kode aplikasi sengaja dibuat salah, dan pemulihan backup sudah dicoba.

### M9. IoT kumbung (suhu dan kelembapan)

Bergantung pada M8 (PostgreSQL/TimescaleDB).

- Firmware ESP32 (DHT22/SHT31 atau sensor industri): kirim MQTT (TLS,
  kredensial per perangkat), **buffer offline** saat internet putus, waktu NTP.
  **Aturan keras:** kontrol aktuator (humidifier, kipas) berjalan **lokal di
  perangkat** dengan ambang yang disinkronkan; cloud hanya untuk monitoring,
  konfigurasi, dan alert.
- Broker MQTT (Mosquitto atau EMQX) dengan ACL per tenant
  (`tenant/{id}/kumbung/{id}/#`).
- Layanan ingest Python terpisah (mis. `aiomqtt`) → hypertable TimescaleDB
  dengan kompresi dan retensi.
- Hubungkan ke lot: lot berada di kumbung X pada rentang waktu tertentu
  (`LotMovement` ke lokasi bertipe kumbung), sehingga suhu/kelembapan terlihat
  per lot.
- Dashboard per kumbung (ECharts atau uPlot, real-time via SSE) dan alert
  (WhatsApp/Telegram/email): di luar ambang, **sensor berhenti mengirim data**
  (dideteksi di sisi server), baterai rendah.
- **Selesai bila:** sensor mati atau internet putus memicu alert, data
  tertunda masuk setelah koneksi pulih, dan tiap lot menampilkan kondisi kumbungnya.

### M10. Pilot dan peluncuran

- Wawancara 5 sampai 8 pembudidaya (skala dan jenis berbeda); minta lihat
  catatan yang mereka pakai sekarang dan tanyakan kerugian terbesar mereka.
- Pilot dengan 3 sampai 5 pembudidaya (gratis atau murah). Ukur: waktu input
  vs buku, persentase lot tercatat lengkap, kontaminasi yang bisa ditelusuri.
- Model langganan, janji uptime yang realistis (jangan menjanjikan yang tidak
  bisa dipenuhi), dokumentasi pengguna berbahasa Indonesia, dukungan.
- Buka pendaftaran umum setelah pilot stabil.
- **Selesai bila:** pilot memakai produk rutin dan hasil pilot mengubah
  prioritas backlog dengan data nyata.

### Backlog (ditunda sesuai keputusan pemilik)

Absensi fingerprint (mesin ZKTeco lewat `pyzk`, butuh gateway lokal bila aplikasi
di cloud), payroll (kemungkinan besar harian atau borongan per kg/baglog),
akuntansi umum dan ekspor ke software akuntansi, aplikasi native, analitik
ad-hoc (mis. Metabase).

## 10. Aturan kerja untuk AI lain

- Baca `CLAUDE.md` dahulu. Kerja di cabang dari `main` (`fitur/…`, `perbaikan/…`,
  `docs/…`) dan buka pull request. Satu PR = satu tugas kecil.
- Deskripsi PR: apa yang berubah, kenapa, cara mengujinya, dan **apa yang belum
  teruji**.
- Tes dulu dari angka yang bisa dihitung tangan. Jalankan `python -m pytest` dan
  `python manage.py test`. Kalau Django tidak bisa dipasang di lingkunganmu,
  tulis "belum dijalankan" dan serahkan ke CI atau pemilik; jangan mengklaim lulus.
- Rumus biaya hanya di `core/`. View/layanan memuat data → memanggil `core` →
  menyimpan dalam satu transaksi. Jangan menduplikasi rumus.
- Setiap view baru punya tes lintas tenant. Input tidak valid menghasilkan 400,
  bukan 500. Semua keluaran template di-escape.
- Pesan commit singkat berbahasa Indonesia, diakhiri atribusi yang diminta
  lingkunganmu. Jangan commit rahasia, `.env`, atau database. Migrasi di-commit;
  jangan mengedit migrasi yang sudah diterapkan.
- Bahasa UI dan pesan error: Indonesia; uang berformat `Rp 1.234,56` (titik
  ribuan, koma desimal) lewat filter `rp`. Input angka di form wajib lewat
  `AngkaInput` dan `data-angka` (cleave-zen, bagian 8); jangan menulis parser atau
  pemformat angka lain, di Python maupun JavaScript.
- Teks halaman publik (`landing.html`, `fitur.html`, `cara_kerja.html`) harus
  sesuai status nyata; perbarui saat fitur selesai.
- Jangan mengubah **[KEPUTUSAN]**. Kalau menurutmu keliru, ajukan pertanyaan di PR.
- Catatan lingkungan (bisa berbeda): di sesi Claude Code, `gh pr create`
  gagal karena GraphQL diblokir; gunakan `gh api repos/{pemilik}/{repo}/pulls`
  dengan `-f title=... -f head=... -f base=...`. Pasang Django mungkin diblokir
  di sandbox; itu alasan CI di M0.

## 11. Risiko utama

1. **Beban input lebih berat dari buku** sehingga tidak dipakai. Mitigasi: nilai
   bawaan cerdas (FIFO, tarif standar, resep), QR, minim ketukan; ukur di pilot.
2. **Rumus biaya yang tampak benar tetapi salah.** Mitigasi: tes dari angka tangan
   dan tinjauan pemilik atas setiap perubahan `core/`.
3. **Kebocoran data antar tenant.** Mitigasi: manager terfilter, guard `save()`,
   Row-Level Security (M8), dan tes lintas tenant di setiap view.
4. **Kode tidak terbaca oleh pemilik tunggal.** Mitigasi: PR kecil, tes jelas,
   `CLAUDE.md`, tanpa kecerdasan berlebihan.
5. **Uang di SQLite** (tanpa desimal sungguhan): jumlahkan di Python dengan
   `Decimal`; migrasi ke PostgreSQL sebelum data nyata.
6. **Alert IoT yang tidak pernah datang** karena server atau sensor mati diam-diam:
   deteksi "tidak ada data" di sisi server, pemantauan eksternal, dan buffer
   offline di perangkat.
7. **Pasar:** validasi dengan pembudidaya nyata sebelum investasi besar (M10, dan
   wawancara lebih awal bila memungkinkan).
8. **Salah baca angka (titik vs koma)** yang membuat uang salah 10 atau 1000
   kali. Mitigasi: satu parser ketat yang menolak format ambigu, titik di
   keyboard diubah menjadi koma, tabel tes emas di Python dan JavaScript, tes
   browser (bagian 8).
9. **Perilaku cleave-zen di browser** (keyboard titik/desimal dan integrasi Alpine/HTMX) perlu diverifikasi di browser nyata; pembungkus tunggal menjaga agar perubahan tetap terlokalisasi.
10. **Aset vendor JS diunduh tanpa verifikasi** (rantai pasok, build tidak
    reprodusibel). Mitigasi: versi eksak + SHA-256, atau commit file vendor.
11. **Teks pemasaran mendahului kenyataan** di halaman publik. Mitigasi: bagian
    "Sudah bisa dipakai" hanya berisi yang ada di `main`.

## 12. Pertanyaan terbuka untuk pemilik

Berikan default yang disarankan; AI jangan menjalankan opsi yang belum disetujui.

1. Login berbasis email sekarang (sebelum ada data produksi)? *Saran: ya, di M0.*
2. Kapan migrasi ke PostgreSQL? *Saran: sebelum data pilot dan sebelum M9.*
3. "Batch" = lot hasil mixing (seperti sekarang)? *Saran: ya.*
4. Aturan nilai panen untuk penjualan campuran lintas lot? *Saran: kg × harga rata-rata hari itu.*
5. Data nyata untuk ilustrasi: lama inkubasi per jenis, kapasitas sterilizer,
   tarif mesin, jumlah botol bibit per baglog.
6. Siapa calon pilot, dan di mana server bersama dihosting (penyedia, domain,
   anggaran)?
7. Setuju HTMX (sudah ada di `feat/landing-page`), Tailwind CLI mandiri, dan CI
   GitHub Actions?
8. Satu migrasi 0003 hanya memperbaiki constraint `LotMovement`; boleh digabung
   (squash) dengan 0002 sebelum ada data bersama?
9. **Diputuskan:** gunakan cleave-zen, dibungkus melalui `static/js/angka.js`; jangan kembali ke Cleave.js 1.x tanpa persetujuan.
10. **Diputuskan:** nama UI "MP Mushroom", nama badan usaha/footer "Miselia Perkasa Mushroom", nama teknis/repo "shroomery".
11. Tenaga kerja: upah masuk ke mana dalam HPP? *Saran: bagian overhead umum
    bulanan; upah borongan per proses menyusul bila perlu.*
12. Format `1.234,56` untuk semua tenant? *Saran: ya; jadikan pengaturan hanya
    bila ada tenant yang membutuhkan format lain.*
13. Pertanyaan baru dari rancangan platform (kerangka paket lebih awal, komposisi
    paket, satu user banyak tenant, definisi stok jamur, aturan cadangan stok, dan
    lainnya): daftar lengkap di [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md)
    bagian 9.

## 13. Peta file

| Path | Isi |
|---|---|
| `core/hpp.py` | Rumus HPP per fase (Python murni). |
| `core/lots.py` | Alur lot, ledger, HPP efektif (Python murni). |
| `produksi/models.py` | Akun, tenant, bahan, lot, dan model alur lot. |
| `produksi/tenancy.py` | Isolasi tenant (manager, middleware, `require_tenant_objects`). |
| `produksi/views.py`, `forms.py`, `urls.py` | Akun, bahan, Mixing. |
| `produksi/templatetags/rupiah.py` | Filter `rp` dan `num`. |
| `produksi/tests.py` | Tes Django. |
| `tests/` | Tes `core/` (pytest). |
| `templates/` | Template Django (Tailwind dan Alpine dari CDN sementara). |
| `CLAUDE.md` | Aturan keras dan keputusan pemilik. |
| `docs/RENCANA.md` | Dokumen ini. |
| `Dockerfile`, `docker-compose.yml`, `docker/` | Setup dev (cabang `chore/docker`). |
| `static/`, `scripts/` | CSS dan JS terpisah, skrip unduh vendor (cabang `feat/landing-page`). |
| `core/angka.py` | Parser/pemformat Python ada, tetapi validasi format ketat masih perlu diperbaiki. |
| `produksi/fields.py` | Field dan widget angka tersedia; audit cakupan masih perlu. |
| `static/js/angka.js` | Wrapper cleave-zen tersedia, tetapi API dan lifecycle belum memenuhi kontrak bagian 8. |


## 14. Implementasi aturan UI global (pembaruan 2026-11-04)

Keputusan global dan checklist ada di [ATURAN-UI-GLOBAL.md](../ATURAN-UI-GLOBAL.md).
Implementasi awal dikerjakan pada cabang `feat/global-ui-foundation`:
- Host modal dan toast global telah ditambahkan ke `templates/base.html` dan
  `static/js/app.js`.
- Form bahan, Mixing, login, dan pendaftaran telah dipindahkan ke modal.
  Validasi bahan tetap tampil di field; kesalahan Mixing juga memberi toast
  ringkas dan modal dibuka kembali.
- Notifikasi Django messages tidak lagi dirender sebagai pesan inline; sistem
  global menampilkannya sebagai toast.
- `static/js/angka.js` kini menyediakan API `window.Angka.parse/format`,
  binding elemen dinamis, dan preset global. Pratinjau Mixing memakai API itu.
- `scripts/fetch-static-vendor.sh` memverifikasi SHA-256 vendor. Bundle
  cleave-zen 0.0.17 tersedia; jalankan skrip tersebut pada checkout bersih
  sebelum menjalankan aplikasi bila aset vendor belum ada.
- Tes LiveServer di Brave memeriksa modal, fokus, Escape, toast, viewport ponsel
  dan tablet, input dinamis, serta submit valid/invalid sampai database.
- Server mempertahankan teks invalid persis, menampilkan error dekat field,
  membuka kembali modal, dan mengirim toast ringkasan tanpa menyimpan data.
- Lifecycle modal membersihkan binding input angka sebelum konten diganti atau
  ditutup; elemen angka dinamis diinisialisasi oleh wrapper global.

**Status gerbang:** modal, toast, angka, lifecycle, dan submit server tervalidasi
secara lokal di Django/Brave. Belum diuji pada perangkat fisik Android/iOS atau
keyboard virtual; CI jarak jauh juga belum diperiksa. Form operasional M3.1
tetap harus memakai modal/toast/angka global dan membawa tes tenant sendiri.
