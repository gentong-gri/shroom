# Rancangan Platform: paket modular, kerangka UI, portal pelanggan, pengaturan tenant

Dibuat 2026-11-04 dari diskusi dengan pemilik. Melengkapi
[RENCANA.md](RENCANA.md); keputusan yang mengikat ada di
[KEPUTUSAN-2026-11-04.md](KEPUTUSAN-2026-11-04.md). Aturan keras di
[CLAUDE.md](../../CLAUDE.md) menang atas dokumen ini.

## 0. Cara memakai dokumen ini

- **Belum ada kode** untuk isi dokumen ini. Semuanya rancangan. Jangan
  menganggap sesuatu sudah ada hanya karena dibahas di sini.
- Label sama dengan RENCANA.md: **[KEPUTUSAN]** (pemilik sudah memutuskan),
  **[SARAN]** (usulan, konfirmasi dulu), **[TERBUKA]** (butuh keputusan pemilik;
  default aman disebut). Pertanyaan terbuka dikumpulkan di bagian 9.
- Gerbang yang sudah ada tetap berlaku: tidak ada form operasional baru sebelum
  format angka, modal, dan toast tervalidasi (RENCANA.md bagian 6.2 dan 14).
  Bagian backend (model, layanan, tes) boleh dikerjakan lebih dulu.
- Semua form di area setelah login memakai modal, semua notifikasi memakai toast,
  semua input angka lewat `AngkaInput`/`data-angka`. Ini berlaku juga untuk portal
  pelanggan, karena portal berada setelah login ([ATURAN-UI-GLOBAL.md](../ATURAN-UI-GLOBAL.md)).

## 1. Penempatan di roadmap

| Isi | Penempatan | Catatan |
|---|---|---|
| Kerangka paket: `Plan`, `Module`, `Subscription`, `requires_module` | **[SARAN]** awal M3, backend saja | Lebih murah dibangun sebelum banyak view ada. Sekarang RENCANA menaruh "Langganan" di M6/M10; ini usulan memajukan kerangkanya, bukan penagihan. Lihat pertanyaan 1. |
| Shell (sidebar, topbar, avatar) dan layout 3 baris | **[SARAN]** sebelum layar operasional pertama M3 | Setiap halaman daftar memakainya; membangunnya belakangan berarti mengubah semua halaman. |
| Pengaturan tenant: butir 1, 3, 4, 5 dan resep (butir 2) | M3 | Backend dulu, form setelah gerbang. |
| QR level rak | M7 | Butuh master lokasi/rak dari M2. |
| Panen, penjualan, stok jamur | M5 (sudah ada di rencana) | Prasyarat portal. |
| Portal pelanggan, pemesanan, harga per pelanggan | **M5b** baru, setelah M5 | Bergantung pada stok jamur dan penjualan. |
| Peran `pelanggan` dan batas akun pelanggan | M6 | Bersama peran pemilik/manajer/operator. |

## 2. Multi-tenant dan paket modular

### 2.1 Kondisi sekarang

`produksi/tenancy.py` sudah menyediakan `TenantManager` (terfilter otomatis,
melempar error bila tidak ada tenant aktif), `TenantMiddleware` (tenant dari user
yang login, tenant non-approved dikeluarkan), dan guard `TenantModel.save()`.
Setiap user punya satu `tenant_id`. **Rancangan ini mempertahankan pola itu**:
satu database, satu skema, kolom `tenant`. Skema-per-tenant (`django-tenants`)
tidak dipakai: butuh PostgreSQL dan tidak sebanding untuk puluhan tenant.

### 2.2 Model paket **[SARAN]**

- `Module(code, nama, requires)`: `requires` daftar kode modul yang wajib aktif
  lebih dulu (contoh: Portal Pelanggan membutuhkan Penjualan dan Stok Jamur).
- `Plan(nama, harga, aktif)` dan `PlanModule(plan, module)`.
- **[KEPUTUSAN 2026-11-12]** `Module`/`Plan` tetap katalog **per tenant**,
  bukan katalog platform; lihat komposisi paket di bagian 2.3.
- `PlanLimit(plan, kunci, nilai)`: kuota, contoh `max_user`, `max_kumbung`,
  `max_akun_pelanggan`, `max_baglog_per_bulan`.
- `Subscription(tenant, plan, status, mulai, berakhir)`; status: `trial`, `aktif`,
  `masa_tenggang`, `berakhir`, `ditangguhkan`.
- `TenantModuleOverride(tenant, module, aktif)`: add-on atau paket khusus.
- Penagihan di awal manual: admin platform mengubah paket dan periode lewat Django
  admin. Integrasi pembayaran menyusul setelah ada tenant berbayar.

Pembeda yang penting: **fitur (nyala/mati)** dan **kuota (batas jumlah)** adalah dua
hal berbeda. Fitur dicek lewat modul; kuota dicek di lapisan layanan saat membuat
data.

### 2.3 Modul inti dan modul berpaket **[KEPUTUSAN 2026-11-12]**

- **Selalu aktif (inti):** akun, tenant, pengaturan umum dan tema, master data
  (jenis jamur, mesin), stok bahan dan impor stok awal. Di kode: `produksi`,
  `persediaan`, `pengaturan`.
- **Komposisi paket:**

  | Paket | Modul |
  |---|---|
  | **Basic** | inti + `penjualan` (panen dan penjualan) |
  | **Pro** | Basic + `keuangan` (HPP/overhead, laba/rugi) + `hr` + `bibit` |
  | **Premium** | semua modul, termasuk `portal` (pesanan, invoice, pembayaran) |

  Modul `hr` sudah menjadi kode paket, tetapi fitur SDM/payroll masih ditunda
  sesuai `KEPUTUSAN-2026-11-03.md`; karena itu belum ada menu untuk `hr`.
- `Module`/`Plan` tetap katalog **per tenant** (keputusan pemilik). Katalog
  standar dibuat otomatis saat tenant mendaftar; untuk tenant lama jalankan
  `python manage.py seed_plans`.
- Form "Tambah paket" di konsol langganan memilih modul per paket: centang
  manual atau pilih preset Basic/Pro/Premium. Paket tanpa modul hanya membuka
  modul inti, sehingga komposisinya harus diisi.
- Dependensi modul (`Module.requires`) belum diimplementasikan; validasi
  susunan paket masih mengandalkan preset dan pilihan manual.

### 2.4 Penegakan di tiga lapis **[SARAN]**

1. **URL/view:** mixin/dekorator `requires_module("kode")`; bila tidak aktif,
   tampilkan halaman ajakan upgrade atau 403, bukan 404.
2. **Navigasi:** menu sidebar dibangun dari registry menu per modul, disaring oleh
   modul aktif tenant dan izin peran pengguna. Menu modul nonaktif tidak muncul.
3. **Layanan:** `tenant_has_module(kode)` dan `check_limit(kunci)` dipanggil di
   fungsi layanan. Modul lain tidak mengimpor model modul yang bisa nonaktif;
   komunikasi lewat fungsi layanan atau sinyal.

Hasil cek akses dihitung sekali per permintaan (cache pada `request`).

### 2.4.1 Status implementasi — 2026-11-12

Lapis URL dan navigasi sudah terpasang; komposisi paket sudah **[KEPUTUSAN]**
(lihat 2.3).

- `produksi/access.py` mendefinisikan kode modul (`produksi`, `persediaan`,
  `pengaturan` = inti; `penjualan`, `keuangan`, `hr`, `bibit`, `portal` =
  berpaket), `PACKAGE_MODULES`, `active_module_codes()`,
  `tenant_has_module()`, dan dekorator `requires_module()`. Modul nonaktif
  menghasilkan **403** dengan halaman ajakan upgrade, bukan 404.
- Sumber status aktif: `Subscription` aktif → `PlanModule`. Modul inti selalu
  aktif. Tenant tanpa langganan aktif diperlakukan sebagai **Basic**; paket
  Premium membuka semua modul.
- Katalog `Module` dan paket Basic/Pro/Premium dibuat otomatis saat tenant
  mendaftar (`produksi/services/subscriptions.py`). Perintah
  `python manage.py seed_plans` tetap idempoten untuk tenant lama; ia juga
  mengisi `PlanModule` yang hilang pada paket bernama Basic/Pro/Premium. Flag
  `--assign-basic` membuat langganan Basic bagi tenant yang belum punya
  langganan aktif.
- Form "Tambah paket" menyimpan `PlanModule` dari pilihan modul (atau preset
  Basic/Pro/Premium). Daftar paket menampilkan modulnya sehingga paket kosong
  langsung terlihat.
- `produksi/navigation.py` menjadi registry menu satu-satunya (grup, label,
  ikon, rute, modul, peran). `templates/partials/nav_auth.html` hanya merender
  hasilnya lewat context processor `nav_menu`. Item yang rutenya tidak ada
  dilewati agar menu dan rute tidak menyimpang lagi; item alur bibit yang belum
  dibuat tetap tampil nonaktif.
- Penegakan sudah dipasang pada view bibit, panen/penjualan, keuangan
  (laba/rugi, tagihan energi, overhead bulanan), dan portal pelanggan
  (pesanan, harga, invoice, pembayaran, pembeli, akses portal).
- `Tenant` dan `User` dikembalikan ke Django admin (aksi "Setujui"/"Tolak"),
  karena menu "Pendaftar" sebelumnya menunjuk rute yang hilang.
- Grup aplikasi di `/admin/` dinamai **Administrasi Platform**, bukan
  "Produksi", dan seluruh model yang terdaftar memakai nama Indonesia yang
  jelas (mis. "Mesin Produksi", "Mutasi Stok Bibit", "Rekonsiliasi Tagihan
  Energi"). Tujuannya agar admin platform tidak salah mengira tabel teknis
  sebagai data produksi tenant.
- Penghapusan tenant lewat `/admin/` sengaja dinonaktifkan agar admin platform
  tidak mencoba alur yang pasti gagal karena relasi `PROTECT`. Halaman daftar
  tenant menampilkan panduan untuk memakai status **Ditangguhkan** atau
  **Ditolak**. Label relasi pada pesan proteksi juga memakai nama Indonesia
  (**Fase Produksi**), bukan "Production phase". Keputusan pemilik 2026-11-12:
  **tidak ada purge/hard delete**; tenant hanya dinonaktifkan dan datanya
  dipertahankan.
- Konsol langganan (`/multi-tenant/subscription/`) hanya untuk **superadmin
  platform** dan memilih tenant lewat parameter `?tenant=<id>`. Admin tenant
  tidak lagi melihat menu maupun bisa membuat paket/mengaktifkan langganan
  sendiri.
- Alur aktivasi: Dasbor Platform menampilkan paket aktif dan tombol **Atur
  langganan** per tenant. Halaman tenant punya tabel **Pilih Paket** dengan
  tombol **Aktifkan** per baris; paket lama otomatis dibatalkan sehingga hanya
  ada satu langganan aktif. Detail kadaluarsa/perpanjangan diatur lewat
  **Atur manual**.
- Superadmin yang login lewat `/login/` langsung diarahkan ke **Dasbor
  Platform**, bukan ke `/admin/`. Django admin tetap tersedia lewat menu
  **Admin Django** untuk inspeksi data teknis.
- Belum: `Module.requires`, `TenantModuleOverride`, kuota `PlanLimit`, masa
  tenggang, serta fitur SDM untuk modul `hr`.

### 2.5 Perilaku saat langganan berakhir **[TERBUKA]**

Usulan: `masa_tenggang` = mode baca-saja dengan pesan jelas; setelah itu `berakhir`
= login tetap bisa, data dapat diekspor, tidak bisa menulis. Data tidak dihapus.

### 2.6 Satu user, banyak tenant? **[TERBUKA]**

Sekarang satu user = satu tenant. `Membership(user, tenant, peran)` memungkinkan satu
orang mengelola lebih dari satu kebun, tetapi mengubah `user.tenant_id` yang sudah
dipakai middleware. Default aman: tetap satu user = satu tenant sampai ada
kebutuhan nyata; bila diubah, lakukan sebelum ada data produksi (pertanyaan 3).

### 2.7 Tes wajib

Tenant tanpa modul X tidak bisa membuka URL X maupun memanggil layanannya; menu
tidak muncul; kuota ditolak tepat pada batas; paket yang melanggar dependensi
ditolak di admin; semua tes isolasi lintas tenant yang sudah ada tetap lulus.

## 3. Kerangka UI dan layout tiga baris

### 3.1 Shell **[KEPUTUSAN: pola; SARAN: rincian]**

Satu `base.html` berisi sidebar, topbar, `#main`, host modal, host toast.

- **Sidebar collapsible:** status buka/tutup disimpan di Alpine store dan
  `localStorage` (dibungkus try/catch). Desktop: lebar penuh atau hanya ikon.
  Tablet: ikon saja secara default. Ponsel: drawer dari kiri dengan overlay,
  dibuka dari tombol di topbar. Mode ikon wajib punya tooltip.
- **Topbar:** kiri = tombol sidebar, **judul halaman**, **info halaman**
  (subjudul atau tooltip penjelas); kanan = **avatar pengguna** dengan menu
  (profil, keluar). Nama tenant aktif terlihat di topbar atau kepala sidebar.
- Judul dan info diisi dari atribut halaman (`page_title`, `page_info`) pada base
  view, bukan ditulis ulang di tiap template.
- **Navigasi HTMX:** `hx-boost` pada tautan sidebar mengganti `#main` saja;
  judul topbar dan `<title>` diperbarui lewat `hx-swap-oob`. Sidebar tidak
  dirender ulang sehingga status collapse bertahan.
- Daftar menu berasal dari **registry menu per modul** (satu tempat), disaring
  oleh bagian 2.4.

### 3.2 Layout halaman daftar **[KEPUTUSAN]**

Satu template induk (`layouts/list_page.html`) dengan tiga baris tetap:

1. **Baris 1, kartu metrik:** partial sendiri, dimuat `hx-get` saat load dan saat
   event `refresh-metrics`.
2. **Baris 2, action bar:** tombol aksi, filter, pencarian, tombol Tambah. Pencarian
   dan filter memperbarui baris 3 saja (`hx-trigger="input changed delay:300ms"`).
   Tombol Tambah hanya muncul bila pengguna berizin dan kuota belum habis.
3. **Baris 3, data inti:** partial sendiri, dimuat saat load dan saat event
   `refresh-data`. Di ponsel tabel berubah menjadi daftar kartu.

Halaman yang tidak cocok (dashboard, detail lot/batch, pengaturan, IoT real-time)
memakai **layout varian resmi** (mis. detail dengan tab), bukan membuat pola
sendiri-sendiri. Varian didokumentasikan di `KOMPONEN-UI.md` saat dibuat.

### 3.3 Pola respons server untuk semua aksi **[SARAN]**

- Form dibuka dengan `hx-get` ke host modal.
- **Sukses:** respons `204` dengan header `HX-Trigger` berisi toast, penutupan
  modal, dan event `refresh-data` / `refresh-metrics`.
- **Validasi gagal:** respons `422` berisi form yang dirender ulang di modal yang
  sama, nilai input dipertahankan, kesalahan dekat field (sesuai
  ATURAN-UI-GLOBAL.md bagian 1 butir 7). HTMX perlu dikonfigurasi agar menukar
  respons 422.
- Satu helper (mis. `htmx_ok(request, pesan, refresh=[...])`) membungkus ini agar
  tidak ada view yang menulis header sendiri.
- Redirect non-HTMX (mis. setelah login) mengubah `django.contrib.messages`
  menjadi toast yang sama.

### 3.4 Base class halaman **[SARAN]**

`TenantListPage` menggabungkan: tenant wajib, cek modul (`requires_module`), izin
peran, deklarasi `metrics`, `search_fields`, `filter_form`, `form_class`, dan
`page_title`/`page_info`. Halaman baru hanya mengisi deklarasi; perilaku global
tidak ditulis ulang.

## 4. Portal pelanggan dan pemesanan

Pelanggan **bukan staf tenant**. Mereka orang luar yang hanya melihat sebagian data
milik satu tenant. Bagian ini membutuhkan M5 (panen, penjualan, stok jamur) dan
karena itu menjadi **M5b**.

### 4.1 Data pelanggan **[SARAN]**

- Pakai modul **Kontak** yang sudah ada di peta modul (RENCANA.md #17), dengan
  penanda peran `pembeli` dan `pemasok`. Satu kontak bisa keduanya; modul Pembelian
  tidak membuat data ganda. Tidak membuat model `Customer` terpisah.
- Pelanggan **boleh tanpa login** (pembeli langsung, pengepul tanpa aplikasi).
- `AksesPortal(kontak, user, status)` dibuat hanya bila tenant memberi akses.
  Satu kontak terhubung ke satu akun. Tenant dapat mencabut akses tanpa
  menghapus kontak.
- Peran `pelanggan` terpisah dari peran staf (pemilik, manajer, operator), dan
  tidak pernah mendapat menu internal.

### 4.2 Isolasi dua lapis **[SARAN]**

Semua query portal dibatasi `tenant` **dan** `kontak`. Pelanggan A tidak boleh
melihat transaksi pelanggan B dari tenant yang sama. Portal punya namespace URL
sendiri (`/portal/…`) dan base view sendiri yang menolak user non-pelanggan;
sebaliknya pelanggan tidak bisa membuka URL staf. Tes lintas pelanggan dan lintas
tenant wajib ada untuk setiap view portal.

### 4.3 Menu portal

Shell, modal, toast, dan layout 3 baris sama dengan aplikasi utama; sidebar hanya
berisi menu pelanggan.

- **Stok Jamur (baca-saja):** jenis jamur, grade/kemasan, jumlah tersedia, harga
  untuk pelanggan itu. Stok tersedia = stok fisik jamur − stok dicadangkan.
  Tenant mengontrol apa yang terlihat lewat penanda "tersedia untuk dijual".
  **Jangan pernah menampilkan HPP, lot internal, reject, atau overhead.** Portal
  memakai template dan field yang di-whitelist, bukan menyembunyikan kolom pada
  view internal.
- **Pesanan:** daftar pesanan pelanggan; tombol "Buat pesanan" membuka modal.
- **Transaksi:** baris 1 = total pembelian, sudah dibayar, **belum dibayar**,
  jatuh tempo/terlambat. Baris 3 = daftar invoice dengan status (lunas, sebagian,
  belum bayar, terlambat); klik membuka modal detail berisi item dan riwayat
  pembayaran. Sisa tagihan = total invoice − total pembayaran, **dihitung dari
  data pembayaran** (jangan disimpan sebagai angka manual), dijumlahkan dengan
  `Decimal` di Python (aturan SQLite di CLAUDE.md). Umur piutang dihitung dari
  tanggal jatuh tempo.
- Pembayaran dicatat oleh tenant; pelanggan hanya melihat. Unggah bukti transfer
  oleh pelanggan: lanjutan, bukan bagian awal.

### 4.4 Stok jamur **[TERBUKA]**

RENCANA.md M5 mencatat panen per lot (kg, grade) tetapi belum mendefinisikan
"stok jamur" sebagai persediaan yang bisa dijual. Usulan: ledger mutasi stok
jamur per (jenis, grade): masuk dari panen, keluar dari penjualan, cadangan dari
pesanan disetujui. Satuan awal: kg. Pertanyaan 4.

### 4.5 Pemesanan **[KEPUTUSAN: termasuk; SARAN: rincian]**

- **Pesanan dan Penjualan adalah dua hal.** Pesanan = permintaan; Penjualan
  (invoice) = transaksi. Pesanan yang dipenuhi menghasilkan invoice dan boleh
  dipenuhi sebagian.
- Status: `diajukan` → `disetujui` | `ditolak` → `dipenuhi_sebagian` → `dipenuhi`;
  `dibatalkan` oleh pelanggan hanya selama `diajukan`.
- Saat `disetujui`, stok **dicadangkan** (transaksi + `select_for_update()` pada
  baris stok, sesuai aturan keras 5), supaya tidak terjual ganda.
- Pesanan baru memicu toast dan badge di sidebar staf; notifikasi email/WhatsApp
  menyusul di M6/M9.
- Harga pesanan dan invoice **dibekukan** pada saat baris dibuat; perubahan daftar
  harga tidak mengubah pesanan atau invoice lama.

### 4.6 Harga jual per pelanggan **[KEPUTUSAN: berbeda per pelanggan; SARAN: model]**

- `HargaJual(tenant, jenis, grade, harga, berlaku_mulai)`: harga dasar tenant.
- `HargaPelanggan(tenant, kontak, jenis, grade, harga, berlaku_mulai)`: penimpaan
  per pelanggan.
- Harga yang berlaku = penimpaan pelanggan terbaru yang sudah berlaku, bila tidak
  ada maka harga dasar. Satu fungsi layanan menentukannya; portal dan penjualan
  internal memakai fungsi yang sama (DRY, aturan keras 9).
- Semua uang `Decimal`, input lewat `AngkaInput`.

### 4.7 Undangan akses **[SARAN]**

Tenant menekan "Beri akses portal" pada kontak; sistem membuat tautan undangan
sekali pakai (token acak, ada masa berlaku) yang bisa dibagikan lewat WhatsApp.
Pelanggan membuka tautan dan mengatur kata sandi. Login OTP nomor telepon:
lanjutan.

### 4.8 Paket dan kuota

Portal Pelanggan adalah **modul berpaket** (bagian 2.3) dengan kuota
`max_akun_pelanggan`. Dependensi: Penjualan dan Stok Jamur.

## 5. Modul pengaturan yang dikonfigurasi tenant

Semua halaman pengaturan hanya dapat diakses peran pemilik/admin tenant, bukan staf
biasa. Setiap butir mengacu pada isi M3 di RENCANA.md bila sudah ada.

### 5.1 Pengaturan umum dan tema **[KEPUTUSAN]**

- Profil usaha: nama, alamat, telepon, **logo**. Logo dipakai di invoice dan
  portal. Simpan per tenant (mis. `media/tenant-<id>/`), batasi tipe dan ukuran
  berkas, perkecil otomatis, dan validasi isi berkas (bukan hanya ekstensi).
- Tema **[SARAN]**: variabel CSS (`--accent` dan turunannya) dipetakan ke Tailwind,
  sehingga warna aksen per tenant tidak perlu membangun ulang CSS. Mode gelap
  dengan strategi `class`, disimpan per pengguna; warna aksen per tenant. Warna
  teks di atas aksen dihitung otomatis agar kontrasnya aman.
- Invoice cetak/PDF **[TERBUKA]**: WeasyPrint sudah disebut di RENCANA.md; waktu
  pengerjaannya mengikuti M5.

Status implementasi awal — 2026-11-05:
- Halaman `/settings/general/` mengelola nama, alamat, telepon, logo, warna
  aksen tenant, dan mode gelap/terang per pengguna. Hanya admin tenant yang
  dapat membuka halaman ini; pendaftar pertama menjadi admin tenant dan akun
  pertama pada tenant lama ditetapkan lewat migrasi.
- Logo dibatasi 2 MB, PNG/JPEG, divalidasi dari isi berkas, diorientasikan dan
  diperkecil maksimal 1200×600, lalu disimpan di direktori media tenant.
- Warna aksen diterapkan ke komponen utama dan warna teks dipilih untuk kontras.
  Logo siap dipakai halaman berikutnya; integrasi invoice/PDF belum termasuk.
- Tes mencakup validasi upload, resize, penyimpanan profil/tema, akses admin,
  dan isolasi tenant.

### 5.2 Resep campuran **[KEPUTUSAN]**

Sejalan dengan M3 (resep berversi). Penegasan:

- Takaran dinyatakan untuk basis tertentu (mis. per 100 baglog) dan diskalakan.
- **Versi resep dibekukan (snapshot) saat lot dibuat**: mengubah resep tidak
  mengubah HPP lot lama.
- Stok bahan **dipotong saat form Mixing dikonfirmasi**, bukan saat resep dibuat;
  pemakaian aktual boleh berbeda dari resep (preset atau input manual).
- Kebijakan stok minus **[TERBUKA]**: usulan peringatan dengan konfirmasi.

### 5.3 Stok material awal dan impor Excel **[KEPUTUSAN]**

- Template unduh `.xlsx` (dibuat dengan `openpyxl`, yang sudah disebut di
  RENCANA.md) dan penerimaan `.csv`. Kolom: Nama Material, Jenis, Satuan, Minimal
  Stok, Harga, **Jumlah Awal**. Kolom Jumlah Awal ditambahkan karena saldo awal
  tidak bisa dibuat tanpanya.
- Alur dua langkah di modal: unggah → **pratinjau validasi** (baris valid dan baris
  bermasalah beserta alasan per baris) → konfirmasi → simpan dalam satu
  `transaction.atomic()` (semua atau tidak sama sekali).
- Saldo awal dicatat sebagai **mutasi ledger** berjenis "saldo awal", bukan
  mengisi `stock_qty` langsung. Ini bagian dari pekerjaan ledger M3.
- Angka memakai kontrak `core/angka.py`: format Indonesia (`1.250,50`) harus
  ditangani atau ditolak jelas; jangan membaca sel dengan `float`.
- Satuan divalidasi terhadap daftar satuan resmi; nama duplikat: pilih lewati atau
  perbarui di langkah pratinjau.

### 5.4 Master data tenant **[KEPUTUSAN]**

- **Jenis jamur:** master per tenant (sejalan dengan `Variety` di M1), diisi
  data awal Tiram Putih, Tiram Coklat, Jamur Kuping; tenant bebas menambah atau
  mengubah.
- **Mesin/peralatan:** selain nama, simpan daya (kW), harga perolehan, nilai sisa,
  umur ekonomis (penyusutan garis lurus), dan jam kerja. Data ini menjadi bahan
  overhead mesin dan penyusutan di M3. Jadwal pemeliharaan menyusul.

### 5.5 Overhead bulanan **[KEPUTUSAN: fitur; pembagi mengikuti keputusan lama]**

- Kategori overhead didefinisikan tenant (listrik, air, bahan bakar, sewa
  kumbung, perawatan alat, dst.). Penyusutan dari master mesin masuk otomatis
  sebagai komponen bulanan.
- Pembagi: **baglog yang diproduksi pada bulan itu** (keputusan pemilik yang sudah
  ada). Kalkulator tidak membagi ke "jamur" sebagai alternatif tanpa keputusan baru.
- Total overhead baru diketahui di akhir bulan; tetap berlaku mekanisme M3:
  HPP lot **sementara** memakai tarif bulan lalu, **final** saat **Tutup Bulan**
  (`hpp.true_up`).
- Kalkulator harga jual (HPP + margin) menjadi bagian halaman yang sama
  **[SARAN]**; harga hasilnya bisa mengisi daftar harga bagian 4.6.

### 5.6 Cetak dan pindai QR di level rak **[KEPUTUSAN]**

- QR berisi **URL dengan token acak** (bukan ID berurutan, bukan data). Saat
  dipindai, pengguna harus login sebagai staf yang berhak; lalu muncul modal aksi
  sesuai konteks rak: pindah dari inkubasi ke kumbung, input panen harian, tandai
  baglog afkir.
- Mulai dengan **kamera bawaan ponsel** yang membuka URL. Scanner di dalam
  aplikasi menyusul bila perlu (butuh HTTPS).
- QR dibuat di server dengan pustaka Python murni (mis. `segno`) **[SARAN]**, dicetak
  dengan CSS print sebagai lembar label.
- Unit pelacakan adalah rak, bukan baglog atau batch. Isi rak membawa daftar lot
  asal (garis keturunan, RENCANA.md #25), sehingga kontaminasi di satu rak tetap
  bisa ditelusuri ke asal mixing dan lot bibit.
- Penempatan: M7, setelah master lokasi/rak (M2).

## 6. Dampak pada peta modul RENCANA.md

Lihat bagian 7.1 di RENCANA.md: modul baru dan modul yang berubah cakupannya.

## 7. Risiko tambahan

1. **Paket dan kuota terbangun terlambat:** semua view sudah ada tanpa
   `requires_module`, lalu harus disisipi satu per satu. Mitigasi: kerangka paket
   lebih awal (bagian 1).
2. **Kebocoran antar pelanggan** dalam satu tenant, yang tidak tertangkap tes
   isolasi tenant biasa. Mitigasi: isolasi dua lapis dan tes lintas pelanggan.
3. **HPP bocor ke portal** karena view internal dipakai ulang. Mitigasi:
   whitelist field dan template portal terpisah.
4. **Stok dijanjikan dua kali** pada pesanan bersamaan. Mitigasi: cadangan di
   dalam transaksi dengan `select_for_update()`; tes konkurensi.
5. **Impor Excel merusak stok** (sel berformat, desimal koma). Mitigasi: pratinjau
   wajib, parser tunggal, transaksi atomik.
6. **Cakupan melebar sebelum M0 selesai.** Mitigasi: gerbang M0 tetap berlaku;
   bagian ini tidak mengubah urutan M3 sebelum M1/M2.

## 8. Tes penerimaan yang perlu dari angka tangan

Mengikuti aturan keras 3 (tes dari contoh yang bisa dihitung tangan):

- **Sisa tagihan:** invoice 1.000.000, pembayaran 400.000 dan 250.000 → sisa
  **350.000**; status "sebagian". Invoice jatuh tempo kemarin dan belum dibayar →
  "terlambat".
- **Harga per pelanggan:** harga dasar 25.000/kg; penimpaan pelanggan A 23.000
  berlaku 1 Desember → pelanggan A bayar 25.000 sebelum 1 Desember dan 23.000
  sesudahnya; pelanggan B selalu 25.000; invoice lama tidak berubah.
- **Cadangan stok:** stok fisik 100 kg; dua pesanan disetujui 60 dan 50 kg →
  yang kedua ditolak atau hanya 40 kg sesuai aturan yang dipilih; stok tersedia
  tidak pernah negatif.
- **Impor stok awal:** 5 baris, 1 baris satuan tidak dikenal → pratinjau menandai
  baris itu; konfirmasi tidak menyimpan apa pun sebelum semua baris valid atau
  baris bermasalah dilewati secara eksplisit.
- Angka di atas **[ILUSTRASI]**, bukan data kebun.

## 9. Pertanyaan terbuka untuk pemilik

Berikan default yang disarankan; AI jangan menjalankan opsi yang belum disetujui.

1. Majukan **kerangka paket** (bagian 2) ke awal M3, backend saja? *Saran: ya.*
2. Komposisi paket — **[KEPUTUSAN 2026-11-12]**, lihat 2.3: Basic = inti +
   penjualan; Pro = Basic + keuangan + hr + bibit; Premium = semua modul
   termasuk portal. Sisa yang belum ditetapkan: **kuota per paket**
   (`max_locations`, `max_machines`, `max_users`).
3. Satu user boleh tergabung di lebih dari satu tenant (`Membership`)?
   *Saran: belum; tetap satu user = satu tenant.*
4. Definisi **stok jamur**: per (jenis, grade) dalam kg, dengan penanda "tersedia
   untuk dijual"? Ada kemasan/ukuran lain?
5. Aturan cadangan stok saat pesanan melebihi stok: tolak seluruhnya atau
   setujui sebagian?
6. Perilaku saat langganan berakhir: baca-saja selama masa tenggang?
   *Saran: ya.*
7. Kebijakan stok bahan minus saat Mixing: blokir atau peringatan dengan
   konfirmasi? *Saran: peringatan dengan konfirmasi.*
8. Penentuan tenant dari URL: subdomain (`kebun.contoh.id`) atau path? Hanya
   penting bila nanti ada banyak tenant aktif; sekarang tenant ditentukan dari user.
9. Invoice PDF dan logo di invoice: dikerjakan di M5 bersama laporan?
   *Saran: ya.*
10. Pelanggan boleh membatalkan pesanan yang sudah `disetujui`, atau hanya
    tenant? *Saran: hanya tenant.*
