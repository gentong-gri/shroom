# Dokumen proyek

Semua dokumen proyek ada di folder ini. Tidak ada catatan implementasi
historis; riwayat perubahan cukup lewat Git.

| Berkas | Isi | Perbarui saat |
|---|---|---|
| [STATUS.md](STATUS.md) | Status tes, milestone, risiko, langkah dekat | Setiap selesai satu pekerjaan |
| [ROADMAP.md](ROADMAP.md) | Urutan fase dari keadaan sekarang sampai pilot | Saat prioritas berubah |
| [CATATAN-INDUK.md](CATATAN-INDUK.md) | Aturan, keputusan, domain, tenancy, peta URL | Saat ada keputusan/aturan baru |
| [DESAIN-BIAYA-PRODUKSI.md](DESAIN-BIAYA-PRODUKSI.md) | Desain biaya per fase dan overhead | Saat aturan biaya berubah |
| [DESAIN-KEUANGAN.md](DESAIN-KEUANGAN.md) | Desain buku besar, COA, jurnal, laporan, dan aset | Saat arah arsitektur keuangan berubah |
| [INTEGRASI-PERANGKAT.md](INTEGRASI-PERANGKAT.md) | Absensi BYOD, payroll, dan IoT kumbung | Saat keputusan/desain perangkat berubah |
| [ATURAN-UI-GLOBAL.md](ATURAN-UI-GLOBAL.md) | Standar modal, toast, angka, warna, aksesibilitas | Saat standar UI berubah |
| [KOMPONEN-UI.md](KOMPONEN-UI.md) | Katalog kelas dan komponen | Saat komponen baru ditambahkan |
| [UJI-MANUAL-ADMIN-PLATFORM.md](UJI-MANUAL-ADMIN-PLATFORM.md) | Checklist uji konsol admin platform | Sebelum rilis/pilot |

## Urutan baca

1. `CLAUDE.md` di akar repo — aturan kerja untuk siapa pun yang menulis kode.
2. STATUS.md — keadaan sekarang.
3. CATATAN-INDUK.md — aturan dan keputusan yang mengikat.
4. ROADMAP.md — urutan pekerjaan berikutnya.
5. Dokumen rinci sesuai kebutuhan (biaya atau UI).

## Aturan pemeliharaan

- Satu fakta, satu tempat. Jangan menyalin daftar URL, aturan modal, atau
  prinsip biaya ke beberapa dokumen; tautkan saja.
- Jangan menulis status "selesai" tanpa tes yang dijalankan; angka tes masuk
  STATUS.md.
- Dokumen harus cocok dengan kode. Jika ragu, periksa `tenancy/urls.py`,
  `tenancy/models.py`, dan `tenancy/management/commands/seed_catalog.py`.
- Jangan menyimpan dokumen usang di folder ini. Hapus lewat Git, bukan
  menumpuk arsip baru.
- Bahasa Indonesia untuk dokumen dan UI.