# Status Proyek — MP Mushroom / Shroomery

Diperbarui: 2026-12-01. Dokumen ini ringkas dan mudah diverifikasi; rincian
lengkap tetap ada di [CATATAN-INDUK.md](CATATAN-INDUK.md).

## Cara memeriksa

```bash
python -m pytest                                # 9 tes core, < 1 detik
DJANGO_FAST_HASHER=1 python manage.py test      # 114 tes Django, ~15 detik
```

`DJANGO_FAST_HASHER=1` hanya mempercepat hash kata sandi saat tes. Tanpa env
itu Django memakai PBKDF2 dan suite berjalan sekitar 287 detik.

## Hasil verifikasi 2026-12-01

- Suite Django: **114 tes, semua lulus** (~15 detik dengan hasher cepat).
- Suite core: **9 tes, semua lulus**.
- `python -m pytest` sebelumnya gagal di tahap collection karena ikut
  memungut `tenancy/test_*.py`; `pytest.ini` sekarang membatasi ke `core`.
- Git: repo diinisialisasi 2026-12-01, commit baseline `09b8a41`, 192 berkas.
  `cookies.txt`, `.env`, `*.sqlite3`, `.venv`, dan `node_modules` ter-ignore.
- **Belum ada CI**: `.github/workflows/` tidak ada, meskipun catatan lama
  menyebut GitHub Actions sudah tersedia.

## Status milestone

- M0–M4: selesai; M3 dan M4 sudah divalidasi lewat dogfooding.
- M5: model dan view dasar ada; laporan PDF/Excel, aturan panen campuran,
  dan validasi dogfooding belum tuntas.
- M5b: portal pelanggan dan pesanan ada; kebijakan stok jamur, bukti transfer,
  dan verifikasi akhir di lingkungan produksi belum.
- M6: sebagian besar ada; sisa pembatasan percobaan login, verifikasi email,
  cookie aman HTTPS, ekspor data, backup terjadwal, notifikasi email, dan
  halaman hukum (Syarat/Privasi).
- M7: shell responsif, HTMX, dan QR level rak ada; build Tailwind untuk
  produksi dan service worker PWA belum dipastikan.
- M8–M10: belum dimulai (PostgreSQL/RLS, IoT, pilot).

## Risiko terbuka

- SQLite belum mendukung `select_for_update()` secara efektif; tes konkurensi
  dilewati dan beberapa penulis bersamaan belum aman.
- Belum ada backup terjadwal, staging, atau monitoring.
- Klaim CI di dokumen lama tidak sesuai kenyataan dan sudah dicatat di atas.

## Keputusan yang menunggu pemilik

1. PostgreSQL sebelum pilot? Saran: ya, setelah suite hijau dan celah M6 inti
   ditutup.
2. Isolasi tenant: tetap `TenantModel` + tes lintas tenant per view. Saran: ya.
3. Fitur yang dijual: bibit, HR, dan portal ditandai “segera” sampai ada
   permintaan nyata.
4. HTMX: tetap dipakai (keputusan pemilik 2026-11-04).
5. Verifikasi email atau approval admin? Saran: approval admin dulu.

## Langkah berikutnya

1. CI minimal: jalankan `pytest` dan suite Django dengan hasher cepat.
2. Audit isolasi tenant per view dan tambahkan tes lintas tenant yang belum ada.
3. Perbaiki bug langganan/cache/seed, lalu throttle login dan siklus token.
4. PostgreSQL + backup + monitoring + feature gating per paket.
5. Fitur berikutnya: selesaikan alur pembelian dan laporan HPP.

## Pembaruan 2026-12-01

- Enam tes yang gagal diselaraskan dengan refactor UI 30 November: label
  tombol kini memakai ikon `+`, ringkasan biaya memakai partial bersama, dan
  formatter rupiah terpusat pada helper `display`.
- `data-cost-summary-value="formula"` dikembalikan ke partial ringkasan biaya
  agar rumus “total ÷ baglog” tampil lagi dan bukan menjadi kode mati.
- `pytest.ini` ditambahkan dan hasher cepat opsional disediakan untuk tes.
