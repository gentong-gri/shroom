# Keputusan pemilik — 2026-11-04

Ringkasan keputusan yang mengikat dari diskusi perancangan platform. Rancangan
rinci ada di [RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md); rencana
keseluruhan di [RENCANA.md](RENCANA.md); aturan keras di [CLAUDE.md](../../CLAUDE.md).
Dokumen ini menambah [KEPUTUSAN-2026-11-03.md](KEPUTUSAN-2026-11-03.md), tidak
menggantikannya.

## Tambahan keputusan — 2026-11-08

- Klasifikasi penggunaan Material ditentukan sendiri oleh tenant. Klasifikasi
  harus mencakup penggunaan bibit, baglog, keduanya, serta memungkinkan tenant
  menambah kategori sesuai kebutuhan. Klasifikasi wajib tersedia di template
  unduh stok awal Excel dan divalidasi pada proses impor.
- Bentuk skema, nilai awal bagi Material lama, serta dampak klasifikasi pada
  pilihan bahan dan layanan belum dirancang; lihat [RANCANGAN-M4.md](RANCANGAN-M4.md).
- Contoh bahan per fase produksi juga dicatat di [RANCANGAN-M4.md](RANCANGAN-M4.md)
  sebagai kebutuhan rancangan. Contoh fase/bahan belum menjadi daftar baku atau
  aturan validasi sampai dibahas lebih lanjut.

## Tambahan keputusan — 2026-11-12

- **Tidak ada penghapusan permanen tenant.** Opsi purge dinilai terlalu berisiko
  dan tidak akan dibuat. Tenant yang berhenti cukup **dinonaktifkan** dengan
  status **Ditolak** atau **Ditangguhkan**; seluruh data dipertahankan untuk
  audit dan tenant dapat diaktifkan kembali.
- Tombol dan aksi hapus tenant di `/admin/` tetap dinonaktifkan. Halaman daftar
  tenant menampilkan panduan untuk memakai status nonaktif lewat **Dasbor
  Platform**.

## 1. Stack **[KEPUTUSAN]**

Django, HTMX, TailwindCSS, cleave-zen, AlpineJS. Aplikasi harus berjalan di
desktop, tablet, dan ponsel.

- HTMX naik dari **[SARAN]** menjadi **[KEPUTUSAN]**.
- Tailwind CLI mandiri (tanpa Node di server) tetap **[SARAN]**.
- Tanpa framework NodeJS dan tanpa PHP (tidak berubah).

## 2. Multi-tenant dengan fitur modular per paket langganan **[KEPUTUSAN]**

Setiap tenant hanya memakai modul yang termasuk dalam paket langganannya.
Kerangka paket, modul, dan penegakan akses dirancang di
[RANCANGAN-PLATFORM.md](RANCANGAN-PLATFORM.md) bagian 2.

## 3. Kerangka halaman dan tata letak global **[KEPUTUSAN]**

- Menu berada di **sidebar yang bisa diciutkan (collapsible)**.
- **Topbar** menampilkan judul halaman dan info halaman; di ujung kanan ada
  **avatar pengguna**.
- Setiap menu memakai grid tiga baris: **baris 1** kartu metrik; **baris 2**
  tombol aksi, filter, pencarian, dan tambah entri; **baris 3** data inti.
  Berlaku global.
- Form di modal, notifikasi di toast, angka lewat cleave-zen: tidak berubah
  (lihat [ATURAN-UI-GLOBAL.md](../ATURAN-UI-GLOBAL.md)).

## 4. Portal pelanggan dan pemesanan **[KEPUTUSAN]**

- Tenant dapat menambahkan **customer/pembeli** dan memberinya hak akses ke menu
  **Stok Jamur** dan **histori transaksi jual-beli** dengan tenant tersebut
  (termasuk jumlah yang belum dibayar).
- **Pemesanan** oleh pelanggan termasuk dalam portal.
- **Harga jual dapat berbeda per pelanggan.**

## 5. Modul pengaturan yang dikonfigurasi sendiri oleh tenant **[KEPUTUSAN]**

1. Pengaturan umum (nama usaha, alamat, telepon, logo untuk invoice) dan tema
   (light/dark, warna aksen).
2. Resep campuran baglog; stok material dipotong otomatis saat produksi.
3. Stok material awal dengan template unduh dan impor Excel berkolom tervalidasi.
4. Master data tenant: jenis jamur, jenis mesin/peralatan.
5. Kalkulator dan manajemen overhead bulanan.
6. Cetak dan pindai QR code (lihat butir 6 di bawah).

## 6. QR code di level rak **[KEPUTUSAN]**

QR dipasang pada **rak** (lokasi di kumbung), bukan per batch. Alasan: baglog dari
satu sterilizer bisa tercampur antar asal mixing, sehingga rak adalah satuan yang
konsisten untuk pelacakan. Asal lot isi rak tetap tercatat.

## 7. Yang tidak berubah

- M3 (bahan, resep, overhead) tetap dikerjakan **sebelum** M1/M2.
- Gerbang M0 dan gerbang sebelum M3.1 UI (RENCANA.md bagian 6.2 dan 14) tetap
  berlaku: belum ada form operasional baru sebelum format angka, modal, dan toast
  tervalidasi.
- SQLite dulu; overhead umum per baglog yang diproduksi pada bulan itu;
  modal/toast/cleave-zen global.

## 8. Dashboard sebagai halaman awal **[KEPUTUSAN]**

- Setelah login, pengguna tenant masuk ke `/dashboard`; superadmin tetap masuk
  ke Django Admin dan pengunjung tetap melihat landing publik.
- Dashboard diprioritaskan sebelum M5. Ringkasan awal menampilkan saldo baglog
  per lokasi aktif, lot inkubasi yang siap pindah, dan baglog terkontaminasi
  pada bulan berjalan.
