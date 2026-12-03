# Status Proyek — Miselium / Shroomery

Diperbarui: 2026-12-03. Rencana langkah ada di [ROADMAP.md](ROADMAP.md);
aturan dan keputusan di [CATATAN-INDUK.md](CATATAN-INDUK.md).

## Cara memeriksa

```bash
docker compose up -d db # PostgreSQL lokal, tunggu healthy
python -m pytest                                # 20 tes core, < 1 detik
DJANGO_FAST_HASHER=1 python manage.py test # 333 tes (termasuk 20 tes core)
```

`DJANGO_FAST_HASHER=1` hanya mempercepat hash kata sandi saat tes. Tanpa env
itu Django memakai PBKDF2 dan suite berjalan sekitar 287 detik.

## Hasil verifikasi 2026-12-03

- Buku besar 2026-12-03: pilihan akun kini langsung memuat ulang laporan saat diubah. Sebelumnya pengguna harus menekan Tampilkan; bila terlewat, rincian akun Kas tetap tampil untuk semua pilihan akun. 1 tes UI baru.
- Suite Django penuh 2026-12-03: **333 tes, semua lulus** di SQLite (termasuk 20 tes core, tes emas wrapper `window.Angka`, dan tes ketik/hapus input angka berbasis Node.js). Pemeriksaan migrasi tertinggal dan `manage.py check` juga bersih.
- Pengerasan autentikasi Prioritas 1–2: throttle Django Admin dan `/api/auth/token/` memakai penghitung atomik pada cache bersama; token API dapat dicabut dan otomatis dihapus saat kata sandi berubah/reset; Django Admin dimatikan default di produksi dengan allowlist staf; reset/ubah kata sandi berbasis email; verifikasi email produksi dan penerbitan token API; tautan verifikasi satu kali; rate limit registrasi/kirim ulang/reset; IP klien di belakang proxy memakai `TRUSTED_PROXY_COUNT`; batas IP-wide dipisahkan dari batas IP+username agar NAT tidak terkunci. 19 tes keamanan baru.
- Pengerasan Prioritas 3: sesi web berakhir setelah 30 menit idle, sesi admin 15 menit, dan cookie sesi admin berakhir saat browser ditutup di produksi; peristiwa login/logout/idle/token/reset/verifikasi/registrasi dicatat ke `AuthEvent` tanpa kredensial (gagal catat tidak memblokir autentikasi); konfigurasi produksi gagal tertutup bila `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, host, atau cache bersama tidak eksplisit; balapan email/username/slug registrasi ditangani lewat `IntegrityError` dan indeks unik email case-insensitive; merek UI menjadi **Miselium**. 16 tes baru.
- Form mesin 2026-12-03: `acquisition_year` diganti `acquisition_date` (tanggal perolehan) sebagai dasar awal penyusutan; migrasi `0054` mengisi tanggal 1 Januari dari tahun lama, tanggal wajib di form, dan tanggal masa depan/sebelum 1900 ditolak. Suite SQLite **323 tes lulus**.
- Integrasi jurnal bahan dan mesin 2026-12-03: input material manual, impor Excel, dan mutasi `opening` membuat jurnal persediaan `1300` lawan ekuitas saldo awal `3290`; perolehan mesin membuat jurnal aset tetap `1500` lawan kas `1100`/utang usaha `2100` dengan pilihan pembayaran tunai/kredit. Mapping baru di-backfill untuk tenant lama lewat `finance/0006`; jurnal mengikuti status owner (posted/draft) dan seluruh penyimpanan dibatalkan bila jurnal gagal dibuat. 9 tes baru; suite SQLite **332 tes lulus**.
- Perbaikan total jurnal umum 2026-12-03: `JournalEntry` kini punya properti `total_debit`/`total_credit`; sebelumnya template memanggil atribut yang tidak ada sehingga filter `rupiah` menampilkan `Rp 0` di kartu total, footer rincian, dan kolom total daftar jurnal. Daftar jurnal memuat `prefetch_related("lines")` agar tidak menambah query per baris. 2 tes diperbarui; suite SQLite **332 tes lulus**.
- Suite core via pytest: **20 tes, semua lulus**.
- Format angka: preset `rupiah` kembali ke 0 desimal di form server dan `window.Angka`. Harga per unit material tampil `20.000`, bukan `20.000,0000`; 1 tes UI diperbarui dan suite penuh lulus.
- Konsistensi format angka 2026-12-03: filter `angka_ringkas`/`rupiah` kini mendelegasikan ke `core.angka.format_angka`; input jurnal dan saldo awal memakai preset `uang` 2 desimal agar nilai sen tidak hilang; hitungan dinamis memakai `window.Angka.formatInteger`/`format`; nilai resep/preset yang dimasukkan ke input dinamis diformat Indonesia sebelum ditampilkan; tampilan angka mentah (batas pengguna, hari inkubasi, umur mesin, jumlah baris impor, pagination, tab, dan metrik pencarian) memakai filter global. Verifikasi SQLite: **322 tes Django (termasuk 20 tes core) dan 20 tes pytest core lulus**, termasuk tes emas wrapper `window.Angka`.
- Regresi format input 2026-12-03: mengetik digit kelima pada input `rupiah` (mis. `2.000` + `0`) tidak lagi memotong nilai menjadi digit pertama. `window.Angka.sanitizeInput` membuang titik ribuan sebelum cleave-zen memformat ulang, sehingga `20.000` tampil utuh; backspace juga tidak mengubah grup ribuan menjadi desimal. `trimDecimalZeros` diperbaiki agar tidak membuang koma desimal (`1,50` tetap `1,5`, bukan `15`). 1 tes Node.js baru untuk mengetik/menghapus dan nilai awal kanonik; suite SQLite **322 tes lulus**.
- Regresi UI: modal tinjauan kini tersedia untuk tenant berstatus pending, dan error validasi registrasi tampil sebagai tooltip dekat field; 1 tes baru.
- Admin Tenant: status Arsip kini benar-benar dapat disimpan lewat form Tinjau, status nonaktif tidak lagi memunculkan toast error palsu, form tidak valid membuka kembali modal dengan tooltip, dan aktivasi ulang memperbaiki langganan yang sudah dibatalkan. Dashboard tenant tanpa langganan tidak lagi memicu `VariableDoesNotExist`; 4 tes regresi baru.
- Hapus permanen tenant (migrasi `0052_tenantpurgelog`): hanya status arsip, hanya superuser, konfirmasi ketik nama, ekspor JSON seluruh objek tenant, penghapusan berurutan yang menghormati `PROTECT`, dan `TenantPurgeLog` di luar relasi tenant. Akun anggota tanpa tenant lain ikut dibersihkan agar username/email dapat dipakai lagi saat registrasi, sedangkan akun staf dan anggota yang masih punya tenant lain dipertahankan. 5 tes regresi baru.
- Admin Platform: tambah/ubah fitur, paket, dan tenant kini berupa modal 900 px di halaman daftar; fitur paket dikelompokkan per modul induk. Form tidak valid membuka kembali modal dengan tooltip; 5 tes baru.
- `python -m pytest` sebelumnya gagal di tahap collection karena ikut
  memungut `tenancy/test_*.py`; `pytest.ini` sekarang membatasi ke `core`.
- Git: repo diinisialisasi 2026-12-01, commit baseline `09b8a41`.
  `cookies.txt`, `.env`, `*.sqlite3`, `.venv`, dan `node_modules` ter-ignore.
- CI: `.github/workflows/ci.yml` menjalankan pytest, cek migrasi, dan suite
  Django di PostgreSQL 18 pada push ke `master` dan pull request.
- Remote: `origin` → `github.com/gentong-gri/shroom`. Status push cabang kerja
  dilihat dengan `git status -sb`.

## Status milestone

| Tahap | Keadaan |
|---|---|
| M0 fondasi | selesai; CI dasar ada |
| M1–M2 alur lot & layar produksi | selesai |
| M3 bahan/resep/overhead | selesai, divalidasi dogfooding |
| M4 bibit F0/F1/F2 | backend + UI selesai |
| M5 panen/penjualan/laporan | sebagian; laporan HPP per lot (HTML/PDF/Excel), input draft overhead, tutup bulan, tarif provisional, snapshot true-up HPP, snapshot HPP penjualan baglog, dan late cost selesai; panen jamur segar belum |
| M5b portal & pesanan | sebagian |
| M6 siap pilot | sebagian; throttle login/API, verifikasi email, reset kata sandi, kebijakan admin, dan sesi idle selesai; backup dan monitoring belum |
| M7 aplikasi Android native & QR | belum; API baru sebagian |
| M5c kepegawaian, absensi, payroll | belum; desain & keputusan tercatat |
| M5d fondasi keuangan | COA/jurnal/periode/mapping/audit, saldo awal terkunci, laporan inti, dan UI `/finance/` selesai; integrasi pembelian bahan (tunai/kredit), saldo awal bahan dari input manual/impor Excel, pelunasan utang pembelian, pemakaian bahan ke WIP, transfer baglog ke persediaan siap jual, jurnal penjualan dan pembayaran baglog, serta perolehan mesin sebagai aset tetap selesai; jurnal late cost, overhead, upah, register/kartu aset, dan penyusutan otomatis belum |
| M8 IoT kumbung | belum; desain tercatat |
| M9–M10 PostgreSQL, pilot | PostgreSQL untuk pengembangan/produksi dan CI selesai; pilot belum |

## Audit isolasi tenant (2026-12-01)

- 58 view function dan query pada 27 model ber-FK `tenant` diperiksa: tidak
  ditemukan IDOR langsung; filter `tenant`/`tenant_id` konsisten. Tiga view
  laporan HPP (halaman, PDF, Excel) memakai dekorator role dan filter
  `run__tenant`; view overhead memakai decorator owner/admin dan filter tenant
  eksplisit pada item maupun periode; view tutup bulan hanya owner dan memakai
  tenant dari request.
- View `/platform/...` memang global dan hanya untuk superadmin.
- `Customer` sengaja global; `CustomerForm` menolak perubahan identitas bila
  customer juga dipakai tenant lain, jadi tidak ada pengambilalihan data.
- 42 tes menyebut isolasi lintas tenant; belum ada tes generik per view.
- Celah yang ditutup: throttle login (5 kegagalan / 15 menit per IP+username,
  batas username 20, batas IP-wide 50 agar NAT tidak terkunci), throttle Django
  Admin dan token API, token API kedaluwarsa 30 hari, pencabutan token, dan
  invalidasi token saat kata sandi berubah. Throttle memakai cache bersama
  (Redis) dan penghitung atomik; produksi menolak start tanpa `DJANGO_CACHE_URL`.
- Celah tersisa: MFA staf belum tersedia; peristiwa autentikasi sudah dicatat
  ke `AuthEvent` tetapi belum dikirim ke logging/monitoring terpusat; backup dan
  staging belum ada.

## Risiko terbuka

- PostgreSQL sudah mendukung `select_for_update()` nyata, tetapi belum ada
  tes konkurensi untuk pembayaran, invoice, atau reservasi stok.
- Belum ada backup terjadwal, staging, atau monitoring.
- Isolasi tenant masih eksplisit per query; belum ada audit menyeluruh.
- API baru mencakup tenant dan material; aplikasi Android native di Fase 8
  membutuhkan API produksi, penjualan, dan QR.
- Payroll menyentuh upah, kasbon, PPh 21/BPJS: kesalahan hitung berisiko
  finansial dan kepatuhan; butuh verifikasi akuntan sebelum dipakai.
- Perangkat absensi/IoT adalah BYOD: variasi model, firmware, dan kualitas
  jaringan tenant menambah beban dukungan.

## Langkah terdekat

1. Keuangan lanjutan: jurnal late cost penjualan, lalu dokumen sumber
   overhead dan upah, register aset, dan penyusutan.
2. Fase 3: penilaian persediaan/WIP dan pipeline panen jamur segar. Alur
   pembelian sudah selesai sampai pelunasan utang.
3. Fase 4: tes konkurensi, backup, dan monitoring.
4. Fase 5: kepegawaian, absensi BYOD, dan payroll; uji protokol mesin lebih
   awal agar lead time tidak menahan fase ini.
5. Fase 8: lengkapi REST API untuk aplikasi Android native (Kotlin).

## Riwayat singkat

- 2026-12-02: **Pelunasan utang pembelian bahan**. `MaterialPurchasePayment`
  mencatat pembayaran sebagian/penuh untuk pembelian kredit yang diterima;
  `pay_purchase()` mengunci pembelian, memvalidasi sisa utang dan tanggal, lalu
  memposting jurnal `2100 Utang Usaha`/`1100 Kas` lewat
  `finance.api.post_purchase_payment()`. `source_key` idempoten, owner posted,
  admin/manager draft, dan periode terkunci membatalkan seluruh pembayaran.
  Halaman pembelian menampilkan sisa utang, tombol Bayar, dan modal pembayaran;
  12 tes baru, total 260 tes Django.

- 2026-12-02: **Jurnal penjualan dan pembayaran baglog**. `finance/baglog_sales.py`
  membuat jurnal piutang `1200`/pendapatan `4100` dan HPP `5100`/persediaan
  `1320` saat tagihan terbit, serta kas `1100`/piutang `1200` saat pembayaran.
  `source_key` unik membuat posting idempoten; owner langsung posted,
  admin/manager draft; tenant tanpa `FinanceSetting` tetap bisa menjual tanpa
  jurnal. Late cost belum dijurnal. `kosongkan_produksi` sekarang ikut
  menghapus tagihan, late cost, pembayaran, dan reservasi lot yang dihapus,
  serta menolak jalan bila jurnal penjualannya sudah diposting atau dibalik.
  Halaman penjualan diperbaiki kembali menyebut stok Kumbung. 7 tes baru,
  total 248 tes Django.

- 2026-12-02: **COGS penjualan baglog + late cost**. Sumber baglog siap jual
  tetap **Kumbung**; transfer Inkubasi → Kumbung memindahkan WIP ke `1320`,
  lalu penjualan mengambil stok Kumbung. Baris tagihan menyimpan snapshot HPP
  per baglog dan status provisional/final. Tutup overhead mencatat selisih
  sebagai `BaglogLateCost` bertanda tanpa menimpa snapshot. Halaman penjualan
  menampilkan pendapatan, HPP, margin, late cost periode, serta kolom HPP
  awal/late cost/margin per tagihan. Migrasi `tenancy/0049` menambah skema dan
  `tenancy/0050` mengisi HPP tagihan lama secara idempoten; 2 tes baru, total
  241 tes Django.

- 2026-12-02: **Integrasi transfer baglog ke Kumbung**. Mutasi baglog baik +
reject dari inkubasi ke Kumbung memindahkan biaya WIP ke `1320 Persediaan
Baglog Siap Jual` / `1310 WIP Baglog`, dengan `source_key`
`baglog_transfer:{id}`. Nilai reject ikut ke baglog baik, transfer terakhir
membersihkan sisa WIP, dan draft pemakaian/transfer sebelumnya memblokir
transfer agar urutan biaya benar. Migrasi `finance/0004`; 7 tes baru, total 239
tes Django.

- 2026-12-02: **Integrasi pemakaian bahan ke WIP**. Setiap mutasi stok
pemakaian membuat jurnal `1310 WIP Baglog` / `1300 Persediaan Bahan` memakai
biaya rata-rata yang dibekukan saat mutasi, dengan `source_key`
`material_usage:{id}`. Owner langsung posting, admin/manager menghasilkan draft,
`adjustment_out` tidak dijurnal, dan kegagalan jurnal membatalkan mutasi.
`kosongkan_produksi` menghapus jurnal draft milik mutasi yang dihapus dan
berhenti bila ada jurnal posted. Migrasi `finance/0003`; 8 tes baru, total 232
tes Django.

- 2026-12-02: **Integrasi pembelian bahan tunai/kredit**. Migrasi
`tenancy/0048` menambahkan `MaterialPurchase.payment_type`. Penerimaan bahan
membuat jurnal persediaan dan kas/utang secara atomik dengan `source_key`
idempoten; owner langsung posting, admin/manager menghasilkan draft. Tenant
yang belum menyiapkan keuangan tetap bisa menerima stok tanpa jurnal. Tes baru
9; total 224 tes Django.

- 2026-12-02: **Fondasi ledger keuangan**. App `finance/` berisi COA 38 akun,
  mapping akun, tahun fiskal dan 12 periode, nomor dokumen, jurnal
  double-entry, pembalik, kunci periode, audit append-only, dan seed
  idempoten. Posting/pembalik/tutup periode hanya owner; draft boleh
  admin/manager. Migrasi `finance/0001_initial`; 19 tes baru, total 188 tes
  Django. Saat itu belum ada UI, saldo awal, laporan, dan integrasi dokumen
  sumber.

- 2026-12-02: **Saldo awal, laporan, dan UI keuangan**. Migrasi
  `finance/0002` menambahkan `OpeningBalanceBatch`/`OpeningBalanceLine` dengan
  validasi akun neraca, keseimbangan, referensi pendukung, persetujuan owner,
  dan penguncian otomatis setelah posting. Laporan buku besar, neraca saldo,
  laba rugi, dan neraca memakai jurnal posted. UI `/finance/` mencakup
  dashboard, COA, jurnal, saldo awal, dan laporan; aksi sensitif hanya owner.
  27 tes baru, total 215 tes Django dan 16 tes core. Integrasi dokumen sumber,
  register aset, dan penyusutan belum.

- 2026-12-02: **Rancangan modul keuangan double-entry** di
  [DESAIN-KEUANGAN.md](DESAIN-KEUANGAN.md): COA, jurnal, buku besar, laporan,
  aset, dan integrasi modul sumber. Default arsitektur sudah disetujui; revisi
  menambahkan tahun fiskal, saldo awal terkunci, piutang/utang + aging, alokasi
  pembayaran, kas/bank, audit log, constraint, onboarding, dan kunci dokumen
  sumber. Tahun fiskal Januari–Desember; cutover sekali di akhir bulan; aksi
  sensitif hanya owner. Saat rancangan dibuat belum ada kode; 169 tes
  Django. Bulan/tahun cutover per tenant masih terbuka.

- 2026-12-01: **Tarif provisional dan true-up HPP**. Sebelum tutup bulan,
  HPP memakai tarif final terakhir sebelum bulan (bulan pertama 0). Saat
  tutup, periode menyimpan tarif/total provisional dan true-up; tiap alokasi
  Logging menyimpan nominal provisional dan true-up. HPP final memakai nominal
  aktual, bukan provisional ditambah true-up. Halaman overhead menampilkan
  metrik dan rincian provisional/true-up. Ledger late cost dan penyesuaian
  nilai stok belum ada. Migrasi 0047; 4 tes baru, total 169 tes Django.

- 2026-12-01: **Overhead Produksi** di `/production/overhead/`
  (owner/admin, fitur `production-overhead`) mencakup input item draft per
  bulan dan **tutup bulan** oleh owner. Satu periode berisi kategori sewa,
  listrik/air/internet, penyusutan, tenaga kerja produksi, administrasi, dan
  lain-lain. Tutup bulan memerlukan minimal satu item dan satu Logging,
  membagi pool proporsional ke qty Logging dengan residu deterministik di
  Logging terakhir, lalu mengunci periode dan Logging bulan itu. Snapshot
  alokasi disimpan di `ProductionOverheadAllocation`; laporan HPP menambahkan
  porsi overhead lewat Logging sumber tanpa mengubah snapshot Inokulasi.
  Saat itu true-up dan reopening belum ada. Migrasi 0046; 5 tes baru, total
  165 tes Django.

- 2026-12-01: laporan HPP read-only ditambahkan di `/reports/hpp/` dengan
  filter bulan, rincian biaya per lot, rekap 12 bulan dalam tab aksesibel,
  cetak, PDF WeasyPrint, dan Excel. Angka diambil dari snapshot
  `InoculationAllocation`, bukan harga saat laporan dibuka. Akses dibatasi owner/admin/manager lewat fitur
  `hpp-report`; pada irisan ini overhead bulanan, tenaga kerja, dan late cost
  belum termasuk. Migrasi 0044. Jumlah tes Django menjadi 150.

- 2026-12-01: berkas tes besar `tenancy/tests/test_views.py` (2.834 baris,
  88 tes) dipecah per domain: `test_setup.py`, `test_ui.py`,
  `test_materials.py`, `test_machines.py`, `test_customers.py`,
  `test_baglog.py`, `test_mixing.py`, `test_logging.py`,
  `test_sterilization.py`, dan `test_inoculation.py`. Fixture `setUp`, lima
  helper, dan import umum dipusatkan di `tests/base.py`. Jumlah dan isi tes
  tidak berubah; 142 tes Django dan 16 tes core tetap lulus.
- 2026-12-01: paket Python `tenancy` dirapikan. Form dikelompokkan di
  `tenancy/forms/`, logika alur produksi dan stok di `tenancy/domain/`,
  dan seluruh tes di `tenancy/tests/`. Modul inti tetap di akar aplikasi
  (`models.py`, `services.py`, `views.py`, `urls.py`, dan lain-lain). Isi
  modul tidak diubah selain penyesuaian import; 142 tes Django, 16 tes
  core, `check`, dan cek migrasi tetap lulus.
- 2026-12-01: template `tenancy` dirapikan per domain: `auth`, `public`,
  `platform`, `materials`, `customers`, `machines`, `baglog`, `production`,
  dan `settings`. Nama file dipendekkan sesuai konteks folder, sementara
  `base.html`, `form_page.html`, `dashboard.html`, `global_search.html`, dan
  `partials/` tetap sebagai komponen bersama. Tidak ada perubahan perilaku;
  seluruh 142 tes tetap lulus.
- 2026-12-01: form mesin dan tarif energi digabung dalam satu modal. Mesin
  listrik memakai daya HP, efisiensi (default 85%), throughput pengamatan
  tenant, dan faktor beban 1,0; mesin bensin/solar memakai laju liter/jam.
  Tarif baru bisa dibuat sekaligus, dan mesin lama tetap memakai rumus
  konsumsi standar sebagai fallback. Migrasi 0043. Jumlah tes Django penuh
  menjadi 142 (termasuk 5 tes core mesin) dan pytest core 16.
- 2026-12-01: HPP Inokulasi kini membebankan overhead mesin opsional. Operator
  memilih satu mesin kategori Inokulasi; tarif energi pada tanggal proses dipakai,
  lalu overhead dibagi proporsional menurut baglog yang diproses. Snapshot
  disimpan di `InoculationRun.machine_overhead` dan tiap alokasi, sementara
  biaya bahan pendukung tetap dibagi menurut baglog baik. Ringkasan dan riwayat
  menampilkan bibit, bahan pendukung, overhead mesin, dan HPP per baglog secara
  terpisah. Migrasi 0042. Jumlah tes Django menjadi 135 dan tes core 11.
- 2026-12-01: penyiapan produksi dipecah menjadi wizard empat langkah
  (sumber bibit, jenis jamur, kesiapan bahan, ringkasan). Setiap langkah
  disimpan sendiri, boleh dilewati dan dilanjutkan kapan saja; tidak ada
  redirect paksa dari dashboard. Dashboard menampilkan checklist progres,
  sedangkan `/settings/varieties/` tetap menjadi halaman mandiri untuk
  mengelola jenis jamur. Penyelesaian mensyaratkan sumber bibit dan minimal
  satu jenis aktif; kesiapan bahan ditampilkan tetapi tidak memblokir.
  Jumlah tes Django menjadi 131.
- 2026-12-01: relasi fase material menjadi banyak-ke-banyak
  (`production_phases`). Satu bahan boleh dipakai di beberapa fase; Majun
  (bahan pendukung) kini dapat tercatat di Inokulasi dan Logging. Logging
  menerima bahan baku dan pendukung yang terdaftar pada fase Logging, tetapi
  aturan jumlah per baglog tetap hanya untuk bahan baku. Migrasi 0040 menyalin
  fase lama ke relasi baru. Jumlah tes Django saat itu 128.
- 2026-12-01: aturan pemakaian bahan Logging tidak lagi dikunci ke nama
  "Cincin Baglog". Setiap bahan baku Logging dapat ditandai
  `follows_baglog_count` dengan faktor `quantity_per_baglog` (mis. 1
  cincin/baglog, 0,005 kg majun/baglog, atau 0,25 m tali/baglog); jumlah
  dihitung ulang di server dan inputnya terkunci di UI. Migrasi data menandai
  bahan Cincin Baglog lama secara otomatis. Jumlah tes Django menjadi 124.
- 2026-12-01: Mixing mendukung mode manual tanpa resep dengan field estimasi
  jumlah baglog wajib; mode resep mengunci jumlah bahan non-acuan. Overhead
  mixer/press kini hanya membebankan mesin yang dipilih, dan bahan bakar
  steamer masuk material `energy` Sterilisasi. Jumlah tes Django menjadi 122.
- 2026-12-01: WeasyPrint ditambahkan untuk PDF server-side beserta tes
  render dan pustaka Pango di CI.
- 2026-12-01: keputusan integrasi perangkat dicatat di
  `docs/INTEGRASI-PERANGKAT.md`: absensi BYOD dengan daftar model teruji,
  payroll harian/borongan + kasbon dengan PPh 21/BPJS yang dapat dimatikan,
  serta IoT alert real-time + jadwal penyiraman lokal dengan override.
- 2026-12-01: keputusan UI mobile native Android (Kotlin) dicatat; PWA bukan
  jalur utama, iOS masih terbuka.
- 2026-12-01: throttle login (5 gagal/15 menit per IP dan per IP+username) dan
  token API berumur 30 hari ditambahkan beserta tes; merek template diseragamkan
  menjadi Miselium; pesan error login kini menampilkan pesan sebenarnya.
- 2026-12-01: enam tes yang tertinggal dari refactor UI diselaraskan (ikon
  `+` pada tombol, partial ringkasan biaya, formatter `display`), elemen rumus
  biaya dikembalikan, `pytest.ini` dan hasher tes ditambahkan, dokumen
  dirapikan dan dokumen usang dihapus.
