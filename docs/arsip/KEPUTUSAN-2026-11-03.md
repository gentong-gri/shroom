# Keputusan pemilik — 2026-11-03

Ringkasan keputusan yang mengikat. Detail rencana tetap di [RENCANA.md](RENCANA.md);
aturan keras di [CLAUDE.md](../../CLAUDE.md).

## 1. Nama produk **[KEPUTUSAN]**

| Lapisan | Nama |
|---------|------|
| UI (header, judul, tombol) | **MP Mushroom** |
| Footer / halaman Tentang | **Miselia Perkasa Mushroom** |
| Repo, package, path teknis | **shroomery** (tidak wajib diganti sekarang) |

Tagline UI: *Budidaya terkelola* / *Hasil terukur* (dua baris).

## 2. Format angka **[KEPUTUSAN]**

- Semua input angka memakai satu mekanisme global (bukan per halaman).
- Tampilan: titik ribuan, koma desimal (`1.234.567,89`).
- Server/API/tes: `Decimal` kanonik (`1234567.89`).
- Pustaka UI: **cleave-zen** (bukan Cleave.js 1.x yang tidak dirawat).
- Satu pembungkus JS: `static/js/angka.js`. Satu parser Python: `core/angka.py`.
- Rincian preset (`rupiah`, `qty`, `int`, `selisih`) dan aturan elemen input:
  `RENCANA.md` bagian 8.

## 3. Prioritas milestone **[KEPUTUSAN]**

Setelah **M0-minimal** (merge cabang yang sudah ada + infrastruktur format angka):

1. **M3** dulu — bahan (ledger + pembelian), resep, overhead mesin, overhead umum + tutup bulan.
2. **M1 / M2** kemudian — layanan dan UI sterilisasi → inokulasi → inkubasi → transfer/opname.

Alasan: masalah operasional terbesar saat ini adalah pemakaian bahan dan overhead
yang tidak tercatat; jejak baglog ke kumbung tetap penting tetapi menyusul.

## 4. Tenaga kerja dalam HPP **[KEPUTUSAN]**

- Upah rutin/tenaga kerja umum dicatat sebagai bagian dari overhead umum
  bulanan dan dialokasikan per baglog yang diproduksi pada bulan tersebut.
- Upah borongan yang dapat ditelusuri langsung ke satu lot atau proses boleh
  dicatat sebagai biaya langsung pada proses tersebut.
- Payroll, absensi, fingerprint, dan pengelolaan SDM lengkap tetap ditunda;
  keputusan ini hanya menetapkan klasifikasi biaya untuk costing.

## 5. Aturan global UI/UX **[KEPUTUSAN]**

Berlaku untuk seluruh modul, halaman, dan fitur baru maupun refactor.

1. **Semua form transaksi/input data menggunakan modal.** Form tambah, ubah,
   input proses, penyesuaian, dan tindakan yang meminta data dari pengguna
   dibuka dalam modal global. Jangan membuat halaman form terpisah atau form
   inline. Form pencarian/filter sederhana pada daftar boleh tetap inline.
   Pengecualian alur yang tidak layak dimuat dalam modal harus disepakati dulu.
2. **Semua notifikasi hasil tindakan menggunakan toast global.** Berlaku untuk
   sukses, gagal, peringatan, dan informasi. Dilarang memakai `alert()`,
   `confirm()`, `prompt()`, atau pesan notifikasi lokal. Validasi field tetap
   tampil dekat field; konfirmasi tindakan destruktif memakai confirmation modal.
3. **Semua format angka menggunakan mekanisme global cleave-zen.** Browser
   hanya melalui `static/js/angka.js`; semua input angka memakai
   `AngkaInput`/`data-angka`; parser server hanya `core/angka.py` berbasis
   `Decimal`. Tidak boleh ada formatter/parser lokal atau `parseFloat`/
   `parseInt` untuk membaca angka tampilan.
4. Standar implementasi, aksesibilitas modal/toast, lifecycle elemen dinamis,
   dan checklist penerimaan ditetapkan dalam
   [ATURAN-UI-GLOBAL.md](../ATURAN-UI-GLOBAL.md).

