# Uji Manual — Konsol Admin Platform & Langganan

Dokumen ini adalah checklist uji fungsionalitas untuk halaman:

- **Dasbor Platform** → `/multi-tenant/platform-admin/`
- **Konsol Langganan** → `/multi-tenant/subscription/`

Semua langkah memakai database terpisah. **Jangan memakai `db.sqlite3`** agar
data pengembangan tidak berubah.

---

## 0. Persiapan

Jalankan dari akar repo:

```bash
export DATABASE_PATH=/tmp/opencode/manual-platform.sqlite3
rm -f "$DATABASE_PATH"

.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver 8001
```

Buka `http://127.0.0.1:8001/`.

### Menyiapkan data uji

Daftarkan **4 tenant** lewat `http://127.0.0.1:8001/register/`:

| Nama tenant | Email | Kata sandi |
|---|---|---|
| Kebun Pending | pending@uji.id | rahasia123 |
| Kebun Aktif | aktif@uji.id | rahasia123 |
| Kebun Tolak | tolak@uji.id | rahasia123 |
| Kebun Suspend | suspend@uji.id | rahasia123 |

Setelah keempatnya terdaftar, login sebagai superadmin, buka
`/multi-tenant/platform-admin/`, lalu siapkan status:

1. **Kebun Aktif** → klik **Setujui**.
2. **Kebun Tolak** → klik **Tolak**.
3. **Kebun Suspend** → klik **Setujui**, lalu **Suspend**.
4. **Kebun Pending** → biarkan tetap *Menunggu*.

Hasil akhir: 4 tenant dengan satu tenant per status.

> Catatan: setiap pendaftaran otomatis membuat katalog modul dan paket
> Basic/Pro/Premium. Ini bisa diverifikasi di langkah 7.

---

## 1. Akses dan menu

| # | Langkah | Hasil yang diharapkan |
|---|---|---|
| 1.1 | Buka `/multi-tenant/platform-admin/` tanpa login | Dialihkan ke `/login/?next=...` |
| 1.2 | Login sebagai admin tenant **Kebun Aktif**, lalu buka URL yang sama | **403 Forbidden**; data tenant tidak berubah |
| 1.3 | Login sebagai superadmin dari `/login/` | Dialihkan ke **Dasbor Platform** (`/multi-tenant/platform-admin/`); menu grup **Administrasi platform** berisi **Dasbor Platform** dan **Langganan** |
| 1.4 | Buka Dasbor Platform | Halaman termuat, item **Dasbor Platform** ditandai aktif di sidebar |
| 1.5 | Login sebagai admin tenant | Menu **Dasbor Platform** dan **Langganan** tidak muncul |

---

## 2. Ringkasan kartu

Buka `/multi-tenant/platform-admin/`.

| Kartu | Nilai yang diharapkan |
|---|---|
| Total tenant | 4 |
| Menunggu | 1 |
| Disetujui | 1 |
| Ditangguhkan | 1 |
| Ditolak | 1 |

Periksa juga tabel **Daftar Tenant**:

- [ ] Keempat tenant tampil.
- [ ] Kolom **Jumlah pengguna** bernilai `1` untuk tiap tenant.
- [ ] Badge status berwarna: kuning (Menunggu), hijau (Disetujui), merah (Ditolak), abu-abu (Ditangguhkan).
- [ ] Kolom **Dibuat** menampilkan tanggal hari ini.

---

## 3. Tombol dan transisi status

| Status awal | Tombol yang harus tampil |
|---|---|
| Menunggu | **Setujui** dan **Tolak** |
| Ditolak | **Setujui ulang** |
| Disetujui | **Suspend** |
| Ditangguhkan | **Aktifkan ulang** |

Uji tiap aksi:

1. **Setujui** pada Kebun Pending.
   - Muncul dialog konfirmasi yang menyebut nama tenant.
   - Klik **Batal** → status tetap *Menunggu*.
   - Ulangi, klik **OK** → toast “Tenant Kebun Pending disetujui.”; badge menjadi hijau; tombol berubah menjadi **Suspend**; kartu *Menunggu* berkurang dan *Disetujui* bertambah.
2. **Tolak** pada tenant *Menunggu* (daftarkan satu tenant tambahan bila perlu).
   - Toast “Tenant … ditolak.”; badge merah; tombol menjadi **Setujui ulang**.
3. **Suspend** pada tenant *Disetujui*.
   - Toast “Tenant … ditangguhkan.”; badge abu-abu; tombol menjadi **Aktifkan ulang**; kartu *Ditangguhkan* bertambah.
4. **Aktifkan ulang** pada tenant *Ditangguhkan*.
   - Status kembali *Disetujui*; tombol kembali **Suspend**.
5. **Setujui ulang** pada tenant *Ditolak*.
   - Status kembali *Disetujui*.

---

## 4. Efek status terhadap login tenant

Gunakan browser berbeda / jendela incognito agar sesi superadmin tidak bercampur.

| # | Langkah | Hasil yang diharapkan |
|---|---|---|
| 4.1 | Login `pending@uji.id` | Ditolak dengan pesan **“Akun belum aktif.”** |
| 4.2 | Login `tolak@uji.id` | Ditolak dengan pesan **“Akun belum aktif.”** |
| 4.3 | Login `aktif@uji.id` | Berhasil masuk ke dasbor tenant |
| 4.4 | Saat tenant masih login, superadmin menekan **Suspend** pada Kebun Aktif | — |
| 4.5 | Di browser tenant, klik menu apa pun | Tenant langsung diarahkan ke halaman login |
| 4.6 | Login lagi sebagai `aktif@uji.id` | Ditolak “Akun belum aktif.” |
| 4.7 | Superadmin menekan **Aktifkan ulang** | Tenant bisa login kembali |

---

## 5. Keamanan aksi

| # | Langkah | Hasil yang diharapkan |
|---|---|---|
| 5.1 | Buka URL aksi dengan GET, mis. `/multi-tenant/platform-admin/tenant/<id>/approve/` | **405 Method Not Allowed** |
| 5.2 | Login admin tenant, lalu POST ke URL aksi (mis. lewat DevTools/curl dengan sesi tenant) | **403**; status tenant tidak berubah |
| 5.3 | Kirim POST tanpa token CSRF | **403**; status tidak berubah |
| 5.4 | Akses ID tenant yang tidak ada, mis. `/tenant/999999/approve/` | **404** |

---

## 6. Pagination

Jika tenant lebih dari 20:

- [ ] Muncul “Halaman 1 dari N”, tombol **Sebelumnya** dan **Selanjutnya**.
- [ ] Pindah halaman menampilkan tenant berikutnya.
- [ ] Kartu ringkasan tetap menghitung **semua** tenant, bukan hanya halaman aktif.
- [ ] Setelah aksi status, halaman kembali ke halaman 1 (perilaku saat ini).

---

## 7. Alur aktivasi langganan

Dari **Dasbor Platform**, gunakan tombol **Atur langganan** di kanan atas tabel atau pada baris tenant.

| # | Langkah | Hasil yang diharapkan |
|---|---|---|
| 7.1 | Klik **Atur langganan** pada baris tenant | Halaman **Atur Langganan Tenant** terbuka; URL `…/multi-tenant/subscription/?tenant=<id>`; nama tenant dan tombol **Ganti tenant** tampil |
| 7.2 | Periksa kartu **Langganan Aktif** | Menampilkan paket/status/tanggal, atau “Belum ada langganan aktif — Basic (default)” |
| 7.3 | Periksa tabel **Pilih Paket** | Basic, Pro, Premium ada (otomatis saat pendaftaran) dengan kolom Modul dan Kuota |
| 7.4 | Periksa kolom **Modul** | Basic = Panen dan penjualan; Pro = + Keuangan dan HPP, SDM, Produksi bibit; Premium = semua termasuk Portal pelanggan |
| 7.5 | **Tambah paket** dengan preset **Pro** | Paket tersimpan; kolom Modul menampilkan 4 modul Pro |
| 7.6 | **Tambah paket** tanpa modul dan tanpa preset | Tersimpan, tetapi kolom Modul memberi peringatan kuning **“Belum ada modul — hanya modul inti yang aktif”** |
| 7.7 | Klik **Aktifkan** pada baris paket **Pro** | Toast “Langganan Pro diaktifkan…”; kartu **Langganan Aktif** menampilkan Pro/Aktif; baris Pro berubah menjadi **Sedang aktif** |
| 7.8 | Login tenant tersebut, buka sidebar | Grup **Keuangan** dan **Produksi Bibit** muncul; **Portal Pelanggan** tidak muncul |
| 7.9 | Klik **Aktifkan** pada paket **Premium** | Paket Pro otomatis dibatalkan (hanya satu langganan aktif); menu **Portal Pelanggan** muncul |
| 7.10 | Klik **Aktifkan** pada paket **Basic** | Paket Premium otomatis dibatalkan; menu Keuangan/Bibit/Portal hilang; tenant kembali ke Basic |
| 7.11 | **Batalkan langganan** | Dialog konfirmasi; setelah OK, langganan berstatus *Dibatalkan*; tenant kembali ke Basic |
| 7.12 | Superadmin membuka tenant A, lalu memaksa URL pembatalan langganan milik tenant B | **404**; langganan tenant B tetap aktif |
| 7.13 | Login admin tenant, buka `/multi-tenant/subscription/` | **403**; menu **Langganan** tidak tampil |
| 7.14 | Klik **Atur manual** | Modal muncul dengan paket/status saat ini; dapat mengubah tanggal kadaluarsa dan perpanjangan otomatis |

---

## 8. Kasus tepi

- [ ] Nama tenant mengandung apostrof, mis. `Kebun 'A`: dialog konfirmasi tetap muncul dan tidak error.
- [ ] Nama tenant sangat panjang: tabel tidak rusak.
- [ ] Menolak tenant yang sudah *Disetujui* tidak tersedia lewat UI (hanya **Suspend**), sesuai alur saat ini.
- [ ] Refresh halaman setelah aksi: status tetap tersimpan.
- [ ] Dua tab superadmin: aksi di tab A, refresh tab B → status terbaru tampil.

---

## 9. Yang belum tersedia (bukan bug)

Catat sebagai keterbatasan yang sudah diketahui:

- Tidak ada pencarian/filter tenant.
- Aksi status selalu kembali ke halaman 1.
- Perubahan status tenant belum tercatat di `AuditLog` (audit platform-level belum dirancang).
- Tidak ada tombol **Tolak** untuk tenant yang sudah disetujui; gunakan **Suspend**.
- Paket dengan nama di luar Basic/Pro/Premium yang sudah terlanjur kosong tidak diperbaiki otomatis oleh `seed_plans`; buat paket baru atau isi modulnya lewat form tambah paket.

---

## 10. Format laporan hasil

Isi tabel ini saat pengujian:

| No | Skenario | Hasil diharapkan | Hasil aktual | Status | Catatan |
|---|---|---|---|---|---|
| 1.1 | Akses anonim | Redirect login | | ⬜ | |
| 1.2 | Admin tenant | 403 | | ⬜ | |
| 2 | Ringkasan kartu | 4/1/1/1/1 | | ⬜ | |
| 3.1 | Setujui | Status hijau + toast | | ⬜ | |
| 3.2 | Tolak | Status merah + toast | | ⬜ | |
| 3.3 | Suspend | Status abu-abu + toast | | ⬜ | |
| 3.4 | Aktifkan ulang | Status hijau | | ⬜ | |
| 4.5 | Tenant disuspend saat login | Terlempar ke login | | ⬜ | |
| 5.1 | GET aksi | 405 | | ⬜ | |
| 6 | Pagination | Halaman berpindah | | ⬜ | |
| 7.4 | Paket preset Pro | 4 modul tersimpan | | ⬜ | |
| 7.7 | Aktivasi Pro | Pro aktif, tombol jadi “Sedang aktif” | | ⬜ | |
| 7.8 | Menu Pro | Keuangan + Bibit, tanpa Portal | | ⬜ | |
| 7.10 | Ganti ke Basic | Paket lama batal, menu kembali Basic | | ⬜ | |
| 7.11 | Batal langganan | Kembali ke Basic | | ⬜ | |

Setelah selesai, hentikan server dan hapus database uji:

```bash
rm -f /tmp/opencode/manual-platform.sqlite3
```

---

## 11. Padanan tes otomatis

Seluruh skenario pada checklist ini juga dijalankan otomatis lewat Django test
client di `produksi/test_functional_platform_admin.py`:

```bash
python manage.py test produksi.test_functional_platform_admin
```

| Tes otomatis | Cakupan checklist |
|---|---|
| `test_checklist_1_akses_dan_menu` | 1.1–1.5 |
| `test_checklist_2_dan_3_ringkasan_dan_transisi_status` | 2 dan 3 |
| `test_checklist_4_efek_status_terhadap_login_tenant` | 4.1–4.7 |
| `test_checklist_5_keamanan_aksi` | 5.1–5.4 |
| `test_checklist_6_pagination` | 6 |
| `test_checklist_7_konsol_langganan` | 7.1–7.14 |
| `test_checklist_8_kasus_tepi` | 8 |

Hasil terakhir: **7/7 tes OK**. Uji manual di browser tetap berguna untuk
memeriksa tampilan, warna badge, dan dialog konfirmasi secara visual.
