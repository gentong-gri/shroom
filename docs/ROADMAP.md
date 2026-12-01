# Roadmap — MP Mushroom / Shroomery

Diperbarui: 2026-12-01. Urutan langkah dari keadaan sekarang sampai pilot.
Status pengujian ada di [STATUS.md](STATUS.md); aturan dan keputusan di
[CATATAN-INDUK.md](CATATAN-INDUK.md).

Prinsip: satu fase dianggap selesai hanya jika kriteria keluarnya terpenuhi
dan tes hijau. Jangan mulai fitur besar sebelum fondasi dan keamanan beres.

## Fase 0 — Titik pulih dan dokumen (selesai)

- Backup `db.sqlite3`, hapus/rotasi cookie sesi lama, git init + commit baseline.
- Dokumen dirapikan: satu sumber kebenaran, dokumen usang dihapus.
- Suite tes hijau (118 Django + 9 core), `pytest.ini`, hasher cepat untuk tes.

**Kriteria keluar:** suite hijau < 30 detik; dokumen cocok dengan kode;
working tree bersih di cabang.

## Fase 1 — CI dan disiplin rilis (1–2 hari)

- Workflow CI: `pytest` + `manage.py test` dengan `DJANGO_FAST_HASHER=1`.
- Cek migrasi tertinggal (`makemigrations --check`).
- Remote GitHub sudah ada; aktifkan branch protection dan aturan PR.

**Kriteria keluar:** setiap PR menjalankan tes otomatis; merge hanya saat hijau.

## Fase 2 — Keamanan dan isolasi tenant (minggu 1–2)

- Audit isolasi per view: pastikan setiap query menyertakan `tenant`.
- Tambah tes lintas tenant untuk view yang belum punya.
- Throttle percobaan login, siklus/kedaluwarsa token API, cookie aman + HTTPS.
- Audit log untuk aksi admin platform (setujui/tangguh/ubah paket).
- Perbaiki bug langganan, cache menu, dan seed katalog.

**Kriteria keluar:** tidak ada kebocoran lintas tenant yang diketahui; login
dibatasi; perubahan status tenant tercatat.

## Fase 3 — Fitur inti: pembelian dan laporan HPP (minggu 2–3)

- Selesaikan alur pembelian: faktur → penerimaan → stok → pembayaran.
- Laporan HPP per lot dan per bulan, siap dicetak/ekspor PDF–Excel.
- Tutup bulan menampilkan HPP sementara vs final.

**Kriteria keluar:** pemilik bisa menutup satu bulan dan mencetak HPP tanpa
hitung manual; tes memakai angka hitung tangan.

## Fase 4 — PostgreSQL dan operasi (minggu 3–4, sebelum pilot)

- Migrasi SQLite → PostgreSQL; tes konkurensi dengan row lock nyata.
- Backup harian + uji restore, monitoring error, logging terpusat.
- Penegakan paket di semua rute (feature gating) dan SMTP untuk email.

**Kriteria keluar:** restore teruji; beberapa pengguna bisa menulis bersamaan;
tidak ada rute yang lolos dari gating.

## Fase 5 — Portal pelanggan dan pesanan (setelah ada permintaan nyata)

- Stok jamur, pesanan, invoice, bukti transfer, harga per pelanggan.
- Isolasi dua lapis (tenant dan pelanggan); tanpa HPP/lot/reject/overhead.

**Kriteria keluar:** pelanggan bisa memesan dan melihat riwayat tanpa data
internal; 3–5 calon pengguna memintanya.

## Fase 6 — Produksi bibit lanjutan

- Alur bibit terpisah (mixing media → sterilisasi → inkubasi → pemeriakan)
  bila keputusan pemilik menghendaki, memakai mesin lot yang sama.

**Kriteria keluar:** keputusan pemilik tertulis; HPP bibit vs beli terbanding.

## Fase 7 — Aplikasi Android native dan QR rak

- Lengkapi REST API untuk kebutuhan aplikasi: auth, tenant, material,
  produksi, penjualan, dan QR rak.
- Aplikasi Android native (Kotlin): login, pilih tenant, alur rak (pindah,
  panen, afkir), dan layar operasional lapangan.
- Scan QR rak dengan kamera; validasi dan aturan tetap di server.

**Kriteria keluar:** staf menyelesaikan alur rak di Android tanpa membuka web;
endpoint yang dipakai punya tes lintas tenant. PWA bukan jalur utama.

## Fase 8 — IoT kumbung

- ESP32 → MQTT → TimescaleDB sebagai layanan terpisah; sensor suhu/kelembapan.
- Kontrol aktuator tetap lokal di perangkat, tidak bergantung cloud.

**Kriteria keluar:** satu kumbung pilot mengirim data stabil ≥ 2 minggu.

## Fase 9 — Peluncuran

- Halaman hukum (Syarat/Privasi), harga dan penagihan, onboarding mandiri.
- Dukungan pengguna dan dokumentasi bantuan.

**Kriteria keluar:** pilot terbatas berjalan tanpa intervensi harian pemilik.

## Keputusan yang dibutuhkan

| Sebelum fase | Keputusan |
|---|---|
| 1 | Remote repo dan alur PR dipakai atau tidak |
| 2 | Verifikasi email wajib atau cukup approval admin |
| 4 | Tanggal migrasi PostgreSQL dan penyedia hosting |
| 5 | Portal dijual di paket mana |
| 6 | Produksi bibit dijadwalkan atau ditunda |
| 7 | Platform iOS menyusul atau Android saja; strategi token native |
| 8 | Anggaran dan vendor perangkat IoT |

## Tidak dikerjakan sekarang

Absensi fingerprint, payroll penuh, akuntansi umum, dan analitik ad-hoc.
Aplikasi Android native direncanakan di Fase 7, bukan dikerjakan sekarang.
