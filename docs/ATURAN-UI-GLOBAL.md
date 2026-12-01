# Aturan Global UI/UX — Shroomery

Status: **[KEPUTUSAN PEMILIK — 2026-11-03]**
Berlaku untuk seluruh modul, halaman, dan fitur baru maupun refactor yang sudah ada.

Dokumen ini adalah standar global. Implementasi boleh berkembang, tetapi pola
antarhalaman tidak boleh menyimpang tanpa persetujuan pemilik.

## 1. Form menggunakan modal (khusus area setelah login)

1. Aturan modal berlaku untuk **semua form POST pada area aplikasi setelah
   pengguna login**: form operasional dan pengelolaan data—tambah, ubah, input
   proses, penyesuaian, dan tindakan yang membutuhkan data dari pengguna—
   ditampilkan di dalam **modal**. Satu-satunya pengecualian adalah kontrol
   navigasi yang tidak mengubah data seperti pencarian/filter GET, logout, dan
   pergantian tenant. Form konfigurasi yang menyimpan perubahan juga memakai
   modal.
2. **Halaman publik sebelum login dikecualikan** dari kewajiban modal. Ini
   mencakup landing page, halaman informasi/marketing, login, dan pendaftaran.
   Form publik boleh ditampilkan langsung di halaman sesuai kebutuhan UX.
   CTA pada landing page tetap berupa tautan/tombol menuju halaman pendaftaran,
   bukan form modal.
3. Fokus implementasi dan audit aturan modal saat ini adalah halaman setelah
   login. Jangan mengubah pola form halaman publik ketika mengerjakan UI
   operasional.
4. Pada area setelah login, jangan membuat halaman form terpisah atau form
   panjang yang ditanam langsung di halaman daftar/detail. Halaman daftar dan
   detail tetap menjadi konteks; form dibuka sebagai modal.
5. Modal yang sama dapat dipakai untuk mode tambah dan ubah bila struktur
   datanya sama. Judul, tombol aksi, dan nilai awal harus jelas sesuai mode.
6. Modal wajib mendukung aksesibilitas: fokus masuk ke modal saat dibuka,
   fokus tidak berpindah ke belakang modal, tombol tutup yang jelas, dukungan
   Escape bila aman, serta label yang terhubung ke setiap input.
7. **Lebar modal form pada viewport desktop (mulai 1024 px) seragam 900 px**,
   dengan batas maksimum agar tetap muat pada viewport. Ini berlaku untuk
   seluruh form tambah/edit/pengaturan, termasuk modal yang dibuat sebelum
   standar ini. Modal konfirmasi tanpa field input dikecualikan dan boleh lebih
   kecil sesuai panjang kontennya.
8. Setelah validasi server gagal, modal tetap terbuka dan nilai input
   dipertahankan. Error field ditampilkan sebagai **tooltip validasi persisten**
   yang menempel dekat field terkait; tooltip tidak menghilang berdasarkan waktu
   atau hover. Hubungkan field dan pesan dengan `aria-invalid="true"` serta
   `aria-describedby`; untuk error non-field gunakan ringkasan error di bagian
   atas modal. Jangan mengganti detail validasi dengan toast generik.
9. Pada layar kecil, modal boleh menjadi hampir layar penuh atau full-screen
   agar nyaman dipakai, tetapi pola interaksinya tetap modal.
10. Modal form yang isinya lebih tinggi dari ruang tersedia hanya memiliki
    **satu area scroll**, yaitu isi form. Header (judul dan tombol tutup) serta
    footer (aksi batal/simpan) harus tetap terlihat dan tidak ikut bergulir.
    Jangan membuat scrollbar pada dialog, form, dan isi sekaligus; tinggi
    kontainer mengikuti viewport dan `overflow` diatur pada satu body scroll.
    Modal konfirmasi yang pendek tidak perlu area scroll khusus.
11. Form pencarian/filter sederhana yang merupakan kontrol navigasi daftar
   bukan form transaksi dan boleh tetap berada di halaman.
12. Login, pendaftaran, dan seluruh halaman publik sebelum login bukan
   pengecualian kasus per kasus; semuanya memang berada di luar cakupan aturan
   modal. Pengecualian tambahan di area setelah login harus diajukan dan
   disepakati terlebih dahulu.

## 2. Semua notifikasi menggunakan toast

1. Pesan hasil tindakan ditampilkan melalui **satu sistem toast global**:
   sukses, gagal, peringatan, dan informasi.
2. Jangan memakai `alert()`, `confirm()`, `prompt()`, pesan flash inline
   sebagai notifikasi, atau implementasi toast berbeda-beda per halaman.
3. Toast harus memakai komponen/helper bersama, konsisten dalam posisi,
   tampilan, ikon/warna, durasi, dan perilaku penutupan.
4. Toast harus dapat ditutup manual, tidak menutupi kontrol penting, dan
   menggunakan atribut/semantik aksesibilitas yang sesuai
   (`role="status"` untuk informasi biasa dan `role="alert"` untuk error
   mendesak).
5. Host toast global berada di lapisan paling atas UI, termasuk di atas dialog
   modal native yang sedang terbuka. Gunakan satu host global berbasis top layer
   (Popover API `popover="manual"` bila tersedia) beserta `z-index` tertinggi
   sebagai fallback; jangan membuat stacking context atau toast lokal per modal.
   Saat modal dibuka, host toast dipastikan tetap di depan.
6. Pesan error validasi ditampilkan sebagai tooltip persisten dekat field di
   dalam modal/form, dengan aksesibilitas keyboard dan pembaca layar. Toast boleh
   memberi ringkasan bahwa penyimpanan gagal, tetapi bukan pengganti detail
   validasi.
7. Konfirmasi tindakan destruktif atau tindakan yang tidak mudah dibatalkan
   menggunakan confirmation modal yang konsisten, bukan `confirm()`.

## 3. Semua format angka memakai mekanisme global

1. Semua input angka—uang, kuantitas, bilangan bulat, selisih, persentase,
   tarif, dan angka dinamis—wajib mengikuti kontrak angka di
   [RENCANA.md bagian 8](arsip/RENCANA.md).
2. Formatter di browser hanya diintegrasikan melalui
   `static/js/angka.js` dengan pustaka **cleave-zen**. Jangan menggunakan
   instance Cleave/Cleave.js langsung dari halaman atau membuat formatter
   lokal.
3. Parser server tunggal adalah `core/angka.py`, menggunakan `Decimal`.
   Nilai yang disimpan dan dikirim sebagai data kanonik menggunakan titik
   desimal (contoh `1234567.89`). Input pengguna menerima koma atau titik
   sebagai desimal (`0,5` dan `0.5` setara); format Indonesia bertitik ribuan
   dan berkoma desimal tetap didukung (`1.234.567,89`). Titik tunggal dengan
   kelompok tiga digit seperti `1.234` tetap ditafsir sebagai ribuan.
4. Gunakan field/widget reusable `AngkaInput` dan atribut/preset
   `data-angka` yang disediakan proyek. Jangan membuat input angka manual
   yang melewati mekanisme tersebut.
5. Jangan memakai `parseFloat()`, `parseInt()`, `Number()` atau operasi
   string lokal untuk membaca nilai tampilan angka pengguna. Gunakan API
   `Angka` dari wrapper global. Jangan menganggap string tampilan sebagai
   angka kanonik.
6. Semua elemen angka yang dibuat dinamis (Alpine, HTMX, baris tabel, modal)
   harus diinisialisasi dan dibersihkan melalui lifecycle wrapper global yang
   sama; tidak boleh membuat instance ganda atau meninggalkan listener.
7. JavaScript hanya untuk pratinjau/interaksi. Server memvalidasi dan
   menghitung ulang nilai resmi sebelum menyimpan.
8. Tambahkan tes parser dan wrapper berdasarkan tabel kasus emas yang sama,
   serta tes browser untuk keyboard titik/koma, elemen dinamis, modal, dan
   submit form.

## 4. Standar implementasi reusable

- Sediakan satu komponen/template modal dan satu mekanisme pemanggilan modal.
- Sediakan satu komponen/layanan toast dan satu API pemanggilan notifikasi.
- Sediakan satu wrapper angka global dan preset angka yang terdokumentasi.
- Halaman hanya mengatur data dan aksi domain; jangan menggandakan markup,
  lifecycle, atau logika global tersebut.
- Komponen global harus konsisten pada desktop, tablet, dan ponsel.
- Perubahan pada komponen global wajib memeriksa seluruh pemakai yang sudah ada.
- Kumpulan tabel/data yang saling terkait dalam satu halaman dikelompokkan ke
  dalam tab, bukan ditumpuk sebagai beberapa tabel terpisah. Tab memakai pola
  aksesibel (`tablist`, `tab`, `tabpanel`, `aria-selected`, `aria-controls`, dan
  `aria-labelledby`) serta indikator aktif yang mengikuti tema.
- Scrollbar dokumen dan area gulir mengikuti tema terang/gelap. Gunakan
  `scrollbar-width`/`scrollbar-color` untuk browser standar dan
  `::-webkit-scrollbar` untuk WebKit; track transparan dan thumb cukup kontras.
  Selector mencakup elemen halaman dan turunan di dalam shell.

## 5. Checklist penerimaan setiap fitur

- [ ] Semua form POST setelah login (termasuk konfigurasi) muncul di modal; pencarian/filter GET, logout, dan pergantian tenant dikecualikan.
- [ ] Halaman publik sebelum login mempertahankan pola form/CTA non-modal.
- [ ] Pada viewport desktop (≥1024 px), semua modal form lebarnya 900 px; modal konfirmasi tanpa field boleh lebih kecil.
- [ ] Modal bisa dipakai dengan keyboard dan nyaman di layar kecil pada area setelah login.
- [ ] Modal panjang hanya menggulir area isi; header dan footer tetap terlihat, tanpa scrollbar bertumpuk.
- [ ] Sukses/gagal/peringatan/informasi memakai toast global yang berada di atas modal melalui host global/top layer.
- [ ] Kesalahan validasi tampil sebagai tooltip persisten pada field yang benar, terhubung via `aria-describedby`/`aria-invalid`, dan modal tetap terbuka.
- [ ] Tidak ada `alert()`, `confirm()`, atau `prompt()`.
- [ ] Semua input angka memakai `AngkaInput`/`data-angka` dan wrapper
      `static/js/angka.js`.
- [ ] Tidak ada parser/formatter angka lokal atau `parseFloat`/`parseInt`
      pada nilai tampilan.
- [ ] Server memvalidasi dan menghitung ulang nilai yang disimpan.
- [ ] Tes yang relevan ditambahkan dan benar-benar dijalankan; status tes yang
      belum dijalankan dinyatakan secara jujur.


## 6. Status implementasi fondasi UI (2026-11-03)

Cabang kerja `feat/global-ui-foundation` mulai mengimplementasikan standar ini:
- Host modal native global tersedia di `templates/base.html`, dengan API
  `window.MPModal`; form bahan dan Mixing pada area setelah login menggunakan
  modal. Login dan pendaftaran tetap berupa form halaman biasa karena berada
  di area publik sebelum login.
- Pesan Django dan pesan error view dialirkan ke host toast global
  `window.MPToast`; notifikasi sukses bahan dan lot telah ditambahkan.
- `static/js/angka.js` menyediakan API `window.Angka` dan pemindaian elemen
  dinamis; pratinjau Mixing diarahkan ke API itu, bukan parser lokal.
- **Belum tervalidasi:** file vendor cleave-zen yang sedang terlacak di repo
  masih placeholder. Docker entrypoint mengunduh bundle penuh saat container
  mulai, tetapi alur pengembangan lokal dan tes browser harus diverifikasi.
  Karena itu jangan menganggap format angka global selesai.
- Tes Django untuk host modal/toast ditambahkan, tetapi belum dijalankan.
  Aksesibilitas, perilaku keyboard ponsel, dan lifecycle Alpine/HTMX tetap
  memerlukan tes browser nyata sebelum fondasi dinyatakan selesai.

## 7. Verifikasi gerbang — 2026-11-04

Pembaruan ini menggantikan status validasi pada snapshot bagian 6:

- Form operasional bahan dan Mixing memakai modal global. Tes live-browser
   memeriksa fokus awal, Escape, pengembalian fokus, dan viewport ponsel/tablet.
- Toast global diuji untuk sukses, error validasi, dan penutupan manual. Error
   rinci tetap terlihat di dekat field; toast hanya memberi ringkasan.
- Input angka diuji memakai bundle cleave-zen yang dipatok. POST valid
   `1.234,5` tersimpan sebagai Decimal; POST ambigu `12.5` ditolak, nilai input
   dipertahankan, modal terbuka, error field dan toast tampil, dan tidak ada
   record yang tersimpan.
- Elemen angka dinamis diuji saat ditambahkan ke modal. Isi modal memanggil
   `Angka.destroyTree()` sebelum diganti atau ditutup.
- Tes dijalankan pada Brave desktop dengan ukuran viewport ponsel dan tablet;
   belum dilakukan pada perangkat fisik Android/iOS atau keyboard virtual nyata.
- Parser/formatter, browser, tes submit, dan lifecycle diuji lokal. Hasil CI
   jarak jauh belum diverifikasi.

Jalankan tes browser gerbang dengan `RUN_BROWSER_TESTS=1` dan
`BRAVE_BINARY=/usr/bin/brave`; suite Django LiveServer yang sama juga mencakup
submit form hingga database. Viewport ponsel/tablet bukan pengganti pengujian
keyboard virtual pada perangkat Android/iOS fisik.

## 8. Palet warna landing [KEPUTUSAN — 2026-11-30]

Palet krem–hijau hutan dipakai landing page dan boleh dipakai ulang untuk
halaman publik/marketing lain. Satu sumber nilai:

- Token CSS: `tenancy/static/tenancy/input.css`, blok `@layer base :root`
  (kanal RGB terpisah).
- Pemetaan Tailwind: `tailwind.config.js`, kunci warna di `theme.extend.colors`.
- Nilai lampau yang sempat ditulis langsung sebagai `[#hex]` di
  `tenancy/templates/tenancy/landing.html` sudah dimigrasikan ke token ini.

Jangan menulis hex langsung di template atau CSS landing baru. Gunakan kelas
(`bg-cream`, `text-ink-muted`, `border-fern/20`, `shadow-forest/25`) atau, di
dalam CSS, `rgb(var(--fern) / .2)`.

### 8.1 Daftar token

| Token | Hex | Kegunaan |
| --- | --- | --- |
| `cream` | `#F7F5EC` | latar halaman |
| `linen` | `#FBFAF4` | panel dan nav terang |
| `shell` | `#F7F3E4` | krem hangat untuk ilustrasi |
| `sand` | `#F1F4EA` | seksi bernuansa lembut |
| `haze` | `#E8ECDF` | garis dan pemisah halus |
| `mist` | `#DCE5C6` | wash aksen |
| `ink` | `#16281D` | teks utama |
| `ink-soft` | `#43584A` | teks sekunder |
| `ink-muted` | `#5C6B5F` | label dan teks kecil |
| `ink-faint` | `#8A998C` | keterangan |
| `ink-ghost` | `#9AA89C` | petunjuk paling samar |
| `night` | `#08120D` | latar mode gelap |
| `night-soft` | `#0A1710` | gradien gelap |
| `shade` | `#0D1A12` | kartu/panel di mode gelap |
| `forest-ink` | `#14281B` | bayangan hijau tua |
| `forest-deep` | `#13291C` | aksen hijau pekat |
| `forest` | `#1D3A27` | tombol utama dan panel gelap |
| `pine` | `#2E4A35` | hijau tua sekunder |
| `moss` | `#3C5B43` | hijau sedang |
| `fern` | `#4F7356` | hijau utama (sama dengan `brand-600`) |
| `leaf` | `#7AB081` | hijau terang |
| `sage` | `#A3C4A8` | hijau pucat |
| `pale` | `#CBDCCF` | hijau paling pucat |
| `lime-soft` | `#A9C18D` | aksen limau |
| `straw` | `#D2CCB0` | netral hangat |
| `glow` | `#D6F0AA` | cahaya limau |
| `porcelain` | `#E7EFE9` | teks terang di atas latar gelap |

### 8.2 Aturan pemakaian

1. `fern` sengaja disamakan dengan `brand-600` agar landing dan aplikasi tidak
   memakai dua hijau utama yang berbeda.
2. Modifier opasitas mengikuti skala Tailwind (5, 10, 15, 20, 25, 30, ...).
   Nilai di luar skala, mis. `/12`, tidak menghasilkan CSS; tulis `/[0.12]`
   bila nada 12% benar-benar diperlukan.
3. Palet ini untuk permukaan publik/marketing. Area setelah login tetap memakai
   `brand` + `slate` supaya identitas operasional tidak ikut berubah tanpa
   keputusan pemilik.
4. Saat migrasi 2026-11-30, beberapa shade yang hampir sama digabung ke token
   terdekat (selisih tiap kanal ≤ 7, mis. `#17291D` → `ink`, `#63725C` →
   `ink-muted`). Jangan menambah token baru hanya untuk selisih sekecil itu.

