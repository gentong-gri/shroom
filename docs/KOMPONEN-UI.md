# Komponen UI reusable — MP Mushroom

Komponen ini menjadi lapisan presentasi bersama untuk seluruh halaman aplikasi
setelah login. Implementasi menggunakan Django Templates, Tailwind CSS,
Alpine.js, dan HTMX yang sudah ada di proyek. Tidak menambahkan framework CSS
atau ketergantungan Node.js.

## Shell aplikasi

- `templates/base.html` adalah satu-satunya shell untuk area publik dan
  autentikasi. Area setelah login memakai sidebar, topbar, area konten lebar,
  toast, dan modal global.
- Halaman autentikasi dapat mengubah judul topbar melalui block
  `appbar_title` dan `appbar_subtitle`.
- `templates/partials/sidebar.html` adalah sidebar responsif, mendukung
  collapse desktop dan drawer mobile.
- Tombol collapse desktop berada di topbar; tombol pembuka drawer hanya tampil
  pada layar mobile.
- Identitas/avatar dan tombol keluar berada bersama di sisi kanan topbar.
- Tema tambahan `garden` disediakan terpisah di
  `static/css/navigation-garden.css` dan dapat diaktifkan dengan
  `data-nav-theme="garden"` pada elemen `<html>`. Saat ini tema mencakup
  sidebar, topbar, kanvas halaman, heading, kartu, tombol, tabel, dan badge
  status, form operasional, modal, dan toast. Perilaku komponen tetap memakai
  mekanisme global yang sama.
- Pengguna memilih tema akun melalui dropdown di Pengaturan Umum: Gelap,
  Terang, atau Kebun.
- `templates/partials/nav_auth.html` hanya menampilkan route yang benar-benar
  tersedia. Jangan menambahkan menu wireframe sebagai tautan aktif.
- Logout memakai POST dan token CSRF Django.

## Partial heading halaman

Gunakan di halaman operasional:

```django
{% include "partials/ui/page_header.html" with page_eyebrow="PRODUKSI" page_title="Daftar lot" page_subtitle="Telusuri riwayat dan status setiap lot." %}
```

Jika perlu tombol aksi di sisi kanan, buat partial aksi kecil lalu teruskan
melalui `page_actions_template`:

```django
{% include "partials/ui/page_header.html" with page_title="Bahan baku" page_subtitle="Master bahan dan saldo saat ini." page_actions_template="partials/actions/material_add.html" %}
```

## Partial tabs

Kirim daftar tab dari view atau susun sebagai context template:

```django
{% include "partials/ui/tabs.html" with tabs=section_tabs tabs_aria_label="Bagian produksi" %}
```

Setiap item `section_tabs` berisi `label`, `url`, dan boolean `active`.
Gunakan URL Django yang sudah di-resolve di view/context; jangan menulis endpoint
Flask atau mengandalkan URL yang belum tersedia.

Untuk beberapa tabel dalam satu halaman, gunakan tab-panel interaktif dengan
`role="tablist"`, partial `partials/ui/table_tab.html`, dan panel yang memiliki
`role="tabpanel"`, `aria-labelledby`, serta `x-show`. Tab navigasi halaman tetap
menggunakan partial `partials/ui/tabs.html` di atas.

## Kerangka halaman daftar

Halaman operasional tenant memakai halaman Bahan Baku sebagai referensi dan
mengikuti urutan visual yang konsisten:

1. Heading halaman.
2. Kartu ringkasan metrik yang relevan.
3. Toolbar aksi/filter yang terbingkai dan sejajar dengan area data.
4. Data inti. Jika satu halaman memiliki lebih dari satu tabel, tampilkan
   masing-masing tabel dalam tab-panel agar tidak memenuhi halaman sekaligus.
   Gunakan partial `partials/ui/table_tab.html` untuk tombol tab dan pertahankan
   aksi yang memerlukan konteks pada panel/tabel terkait.

Gunakan metrik yang berasal dari data tenant dan jelaskan cakupannya, terutama
bila hanya menampilkan catatan terbaru. Jangan menampilkan kontrol pencarian atau
filter yang tidak benar-benar bekerja. Dashboard memakai varian metrik → aksi
cepat → data; halaman detail dan konfigurasi memakai varian sesuai konteksnya,
bukan dipaksa menjadi halaman daftar.

## Kelas visual standar

| Kebutuhan | Kelas |
|---|---|
| Tombol utama | `mp-btn mp-btn-primary` |
| Tombol sekunder | `mp-btn mp-btn-secondary` |
| Tombol tanpa latar | `mp-btn mp-btn-ghost` |
| Tombol destruktif | `mp-btn mp-btn-danger` |
| Kartu | `mp-card` |
| Header kartu | `mp-card-header` |
| Isi kartu | `mp-card-body` |
| Bungkus tabel | `mp-table-wrap` |
| Tabel | `mp-table` |
| Baris kosong tabel | `mp-table-empty` |
| Navigasi tab | `mp-tabs` dan `mp-tab` |

Untuk form operasional, gunakan modal global `MPModal`; jangan membuat dialog
atau modal halaman sendiri. Notifikasi hasil tindakan menggunakan `MPToast`.
Input angka wajib melalui `AngkaInput` / `data-angka` dan wrapper global.

### Form admin platform

Halaman Katalog Fitur, Paket Langganan, dan Admin Tenant membuka form tambah/ubah sebagai modal dari halaman daftar; URL form lama hanya menerima POST dan mengalihkan GET kembali ke daftar. Modal paket menampilkan pilihan fitur per modul induk dan subfitur, bukan daftar checkbox datar.

### Form tambah bahan

Modal tambah bahan di `templates/materials.html` menampilkan field dalam grid
responsif: satu kolom pada layar kecil dan dua kolom mulai breakpoint `sm`
(`grid-cols-1 sm:grid-cols-2`). Grid membungkus pemanggilan partial
`_form.html` hanya di modal bahan; jangan mengubah partial tersebut untuk
mengatur layout karena partial yang sama juga dipakai halaman login dan
pendaftaran.

## Aturan adaptasi template eksternal

1. Konversi seluruh `url_for()`, `session`, `csrf_token()`, filter Jinja,
   dan context Flask menjadi padanan Django.
2. Pertahankan hanya navigasi dan aksi yang memiliki route serta izin backend.
3. Jangan mengganti shell global per halaman.
4. Jangan menyalin ulang sidebar, topbar, tombol, tabel, atau modal pada setiap
   halaman; gunakan partial dan kelas bersama.
5. Halaman publik (landing, informasi, login, pendaftaran) dikecualikan dari
   kewajiban modal. Aturan modal hanya berlaku setelah login.


## Varian Dashboard

Dashboard tenant memakai shell global dengan tiga baris:

1. Metrik saldo baglog di lokasi aktif, lot inkubasi siap pindah, dan baglog
   terkontaminasi bulan ini.
2. Aksi cepat untuk mixing baru, daftar lot, dan bahan baku.
3. Tabel saldo per lokasi dan daftar lot yang masa inkubasinya telah selesai.

Data dashboard harus dibatasi tenant aktif. Saldo bersumber dari ledger
pergerakan lot; status siap pindah berasal dari masa inkubasi yang belum
diselesaikan.
