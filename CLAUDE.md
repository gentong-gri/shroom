# Shroomery: panduan untuk Claude

Produk SaaS multi-tenant untuk pembudidaya jamur (Tiram Putih, Tiram Coklat,
Jamur Kuping), skala kecil sampai menengah. Fokus: costing HPP per lot dan
pelacakan baglog dari mixing sampai kumbung. Pemilik proyek bekerja sendirian
dan memakai AI untuk menulis kode, jadi kode harus mudah DIBACA dan DITINJAU.
Berkomunikasi dalam Bahasa Indonesia; UI dan pesan error juga Bahasa Indonesia.

**Merek di UI:** MP Mushroom (footer / Tentang: Miselia Perkasa Mushroom).
**Nama teknis/repo:** shroomery.

Rencana dari awal sampai akhir, peta semua modul, dan urutan tugas ada di
[docs/arsip/RENCANA.md](docs/arsip/RENCANA.md). Baca itu sebelum mengerjakan
fitur baru. **Acuan utama yang merangkum seluruh catatan proyek ada di
[docs/CATATAN-INDUK.md](docs/CATATAN-INDUK.md)**; gunakan dokumen itu untuk
status implementasi terbaru dan pekerjaan yang belum selesai.
Keputusan ringkas 2026-11-03:
[docs/arsip/KEPUTUSAN-2026-11-03.md](docs/arsip/KEPUTUSAN-2026-11-03.md).
Standar global UI/UX: [docs/ATURAN-UI-GLOBAL.md](docs/ATURAN-UI-GLOBAL.md).
Keputusan 2026-11-04 (paket modular, kerangka UI, portal pelanggan, pengaturan
tenant): [docs/arsip/KEPUTUSAN-2026-11-04.md](docs/arsip/KEPUTUSAN-2026-11-04.md);
rancangan: [docs/arsip/RANCANGAN-PLATFORM.md](docs/arsip/RANCANGAN-PLATFORM.md).

## Keputusan pemilik (jangan diubah tanpa diskusi)

- Backend: Django, Python. Tanpa framework NodeJS dan tanpa PHP.
- Frontend: AlpineJS + TailwindCSS + HTMX (HTMX dikonfirmasi 2026-11-04).
- Multi-tenant dengan fitur modular per paket langganan: tenant hanya melihat dan
  memakai modul dalam paketnya. Kerangka akses sudah ada di
  `produksi/access.py` (kode modul, komposisi paket, `requires_module`) dan menu
  dibangun dari registry `produksi/navigation.py`, yang merakit grup dari paket
  `produksi/menus/` (satu file per folder sidebar). Ikuti pola itu sebelum
  membuat view atau menu baru.
- Kerangka halaman: menu di sidebar collapsible; topbar berisi judul halaman,
  info halaman, dan avatar pengguna di kanan; setiap menu memakai grid tiga
  baris (kartu metrik, aksi/filter/cari/tambah, data inti). Berlaku global.
- Pelanggan/pembeli dapat diberi akses portal (Stok Jamur, Pesanan, histori
  transaksi, harga per pelanggan). Portal tidak boleh menampilkan HPP, lot
  internal, reject, atau overhead, dan isolasinya dua lapis (tenant dan
  pelanggan).
- QR code dipasang di level rak, bukan per batch.
- Istilah domain: gunakan **kumbung** untuk ruang budidaya jamur; jangan gunakan
  “kebun” untuk menyebut kumbung atau usaha budidaya jamur.
- Modul mandiri baglog ditampilkan sebagai **Manajemen Baglog**, bukan “Stok
  Baglog”, karena cakupannya meliputi stok, inkubasi, ruang/rak, pesanan, dan tagihan.
- Nama produk: UI **MP Mushroom**; badan usaha di footer **Miselia Perkasa
  Mushroom**; repo/kode **shroomery** (tidak wajib diganti).
- Format angka di form: pemformat global untuk semua input angka (titik ribuan,
  koma desimal). Pustaka **cleave-zen** (bukan Cleave.js 1.x). Satu parser di
  server (`core/angka.py`), satu pembungkus JS (`static/js/angka.js`). Rincian:
  `docs/arsip/RENCANA.md` bagian 8.
- **UI global:** semua form POST setelah login menggunakan modal lebar seragam
  900 px pada desktop (viewport minimal 1024 px; modal konfirmasi tanpa field
  dikecualikan); form konfigurasi termasuk di dalamnya. Pencarian/filter GET,
  logout, dan ganti tenant dikecualikan. Halaman publik sebelum login (landing,
  informasi, login, pendaftaran) memakai form/CTA halaman biasa. Modal panjang
  hanya menggulir area isi; header dan footer aksi tetap terlihat tanpa
  scrollbar bertumpuk. Hasil tindakan menggunakan toast global dan error
  validasi berupa tooltip persisten dekat field yang terhubung secara aksesibel.
  Semua input angka memakai wrapper cleave-zen global dan parser
  `core/angka.py`. Detail ada di `docs/ATURAN-UI-GLOBAL.md`.
- Fokus produk: manajemen usaha budidaya jamur dengan costing, BUKAN ERP umum. Absensi,
  fingerprint, payroll, dan akuntansi umum ditunda sampai tahap utama selesai.
- Prioritas domain (2026-11-03): setelah M0-minimal (merge + format angka),
  kerjakan **M3** (bahan/ledger, resep, overhead) **sebelum** M1/M2 (UI alur
  sterilisasi–transfer).
- Overhead umum dialokasikan per baglog yang diproduksi pada bulan itu.
- Tenaga kerja rutin masuk overhead umum bulanan; upah borongan yang dapat
  ditelusuri ke lot/proses boleh menjadi biaya langsung. Payroll penuh tetap ditunda.
- Model bisnis: klien mendaftar, disetujui admin, memakai server bersama dulu.
- Setelah login: pengguna tenant masuk ke `/dashboard`; superadmin yang login
  lewat `/login/` masuk ke **Dasbor Platform**
  (`/multi-tenant/platform-admin/`), bukan langsung ke `/admin/`. Django Admin
  tetap tersedia lewat menu untuk inspeksi data teknis.
- Tenant tidak dihapus permanen. Untuk menghentikan tenant, gunakan status
  **Ditangguhkan** atau **Ditolak**; seluruh data dipertahankan untuk audit.
- Database: SQLite dulu; migrasi ke PostgreSQL setelah siap (belum ada jadwal).
  Selama di SQLite: jangan bergantung pada perilaku khasnya. SQLite tidak punya
  tipe desimal sungguhan, jadi jumlahkan uang di Python dengan `Decimal`, bukan
  lewat agregasi database (`Sum`) yang bisa menghasilkan float. Jangan pakai
  fitur khusus PostgreSQL sebelum migrasi, dan jangan commit data uji ke repo.

## Arah yang disarankan (belum dikonfirmasi; konfirmasi sebelum bergantung padanya)

- Django >= 6.1 (samakan dengan migrasi; pin di requirements). Migrasi yang ada
  dibuat dengan Django 6.1.2.
- Template Django + HTMX di atas Alpine/Tailwind; Tailwind CLI mandiri (tanpa
  Node di server) masih saran. Pratinjau di browser boleh, angka resmi selalu dari server.
- IoT (ESP32 → MQTT → TimescaleDB) sebagai layanan terpisah, belum dibangun.
  Kontrol aktuator berjalan lokal di perangkat, bukan bergantung pada cloud.

## Aturan keras

1. `core/` Python murni: tidak boleh mengimpor Django. Semua uang dan jumlah
   pakai `Decimal`, bukan float. View memuat data → memanggil `core` →
   menyimpan hasil dalam satu `transaction.atomic()`.
2. Prinsip biaya: biaya yang sudah keluar tidak hilang. Reject dan kontaminasi
   dibagi ke unit yang selamat; nilai kerugian hanya MEMO (jangan dijumlahkan
   dua kali). Lot tidak digabung, hanya dipecah; sterilisasi merata-ratakan
   tertimbang per run.
3. Setiap logika biaya baru wajib punya tes dari contoh angka yang bisa dihitung
   tangan. Jangan percaya rumus yang "kelihatannya benar".
4. Isolasi tenant: model data tenant mewarisi `TenantModel` dan diakses lewat
   `Model.objects` (terfilter otomatis). Jangan memakai `bulk_create`, `raw()`,
   atau manager lain tanpa tes isolasi. Setiap view baru punya tes lintas
   tenant (tenant B tidak bisa membaca/mengubah data tenant A).
5. Operasi yang mengubah stok atau lot: dalam transaksi dan `select_for_update()`
   pada baris yang dibaca lalu ditulis.
6. Migrasi di-commit. Jangan mengedit migrasi yang sudah diterapkan.
7. Jangan commit rahasia (`SECRET_KEY`, kredensial DB, `.env`).
8. Kerja lewat cabang dan pull request, bukan langsung ke `main`.
9. Prinsip DRY: logika bisnis, perhitungan biaya, dan validasi tenant punya satu
   sumber kebenaran. Gunakan helper bersama untuk perilaku yang benar-benar sama;
   jangan menyatukan aturan domain yang kebetulan terlihat mirip.
10. Semua form operasional pada halaman setelah login harus memakai modal
    global. Halaman publik sebelum login—landing, halaman informasi, login,
    dan pendaftaran—dikecualikan dan menggunakan pola halaman biasa. Jangan
    membuat form inline pada halaman operasional tanpa persetujuan; detail ada
    di `docs/ATURAN-UI-GLOBAL.md`.
11. Semua notifikasi hasil tindakan harus memakai toast global. Dilarang
    memakai `alert()`, `confirm()`, `prompt()`, atau pola notifikasi lokal.
    Kesalahan validasi tetap ditampilkan di dekat field.
12. Semua input angka wajib melalui `AngkaInput`/`data-angka` dan wrapper
    `static/js/angka.js` berbasis cleave-zen; parser server hanya
    `core/angka.py`. Dilarang membuat formatter/parser angka per halaman atau
    membaca tampilan angka dengan `parseFloat`/`parseInt`.

## Perintah

```bash
python -m pytest             # tes core/
python manage.py test        # tes Django
python manage.py makemigrations && python manage.py migrate
python manage.py seed_plans  # katalog paket tenant lama (idempoten)
```

## Keputusan yang masih terbuka

- Overhead umum bulanan: HPP lot "sementara" dengan tarif bulan lalu, lalu
  final saat tutup bulan; cara menyimpan dan menampilkan statusnya (bagian M3).
- Row-Level Security PostgreSQL sebagai lapisan kedua isolasi tenant
  (Django tidak punya foreign key komposit).
- Satuan "batch": saat ini = lot hasil mixing. Produksi bibit F0/F1/F2 akan
  menjadi modul sendiri yang berbagi mesin lot yang sama.
- Login berbasis email (saat ini `username` diisi email; ubah sebelum ada
  data produksi).
- Konkurensi, antrean tugas (Celery/Redis), dan hosting server bersama.
