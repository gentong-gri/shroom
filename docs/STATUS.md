# Status Proyek — MP Mushroom / Shroomery

Diperbarui: 2026-12-01. Rencana langkah ada di [ROADMAP.md](ROADMAP.md);
aturan dan keputusan di [CATATAN-INDUK.md](CATATAN-INDUK.md).

## Cara memeriksa

```bash
python -m pytest                                # 9 tes core, < 1 detik
DJANGO_FAST_HASHER=1 python manage.py test      # 114 tes Django, 15–25 detik
```

`DJANGO_FAST_HASHER=1` hanya mempercepat hash kata sandi saat tes. Tanpa env
itu Django memakai PBKDF2 dan suite berjalan sekitar 287 detik.

## Hasil verifikasi 2026-12-01

- Suite Django: **114 tes, semua lulus** (25 detik dengan hasher cepat pada mesin ini).
- Suite core: **9 tes, semua lulus**.
- `python -m pytest` sebelumnya gagal di tahap collection karena ikut
  memungut `tenancy/test_*.py`; `pytest.ini` sekarang membatasi ke `core`.
- Git: repo diinisialisasi 2026-12-01, commit baseline `09b8a41`.
  `cookies.txt`, `.env`, `*.sqlite3`, `.venv`, dan `node_modules` ter-ignore.
- **Belum ada CI**: `.github/workflows/` tidak ada.
- Remote: `origin` → `github.com/gentong-gri/shroom`. Cabang kerja 2 commit
  di depan `origin/master` dan belum di-push.

## Status milestone

| Tahap | Keadaan |
|---|---|
| M0 fondasi | praktis selesai; CI belum ada |
| M1–M2 alur lot & layar produksi | selesai |
| M3 bahan/resep/overhead | selesai, divalidasi dogfooding |
| M4 bibit F0/F1/F2 | backend + UI selesai |
| M5 panen/penjualan/laporan | sebagian; laporan PDF/Excel belum |
| M5b portal & pesanan | sebagian |
| M6 siap pilot | sebagian; rate limit, email, backup belum |
| M7 UI/PWA/QR | sebagian |
| M8–M10 | belum (PostgreSQL, IoT, pilot) |

## Audit isolasi tenant (2026-12-01)

- 53 view function dan query pada 24 model ber-FK `tenant` diperiksa: tidak
  ditemukan IDOR langsung; filter `tenant`/`tenant_id` konsisten.
- View `/platform/...` memang global dan hanya untuk superadmin.
- `Customer` sengaja global; `CustomerForm` menolak perubahan identitas bila
  customer juga dipakai tenant lain, jadi tidak ada pengambilalihan data.
- 39 tes menyebut isolasi lintas tenant; belum ada tes generik per view.
- Sisa celah: `select_for_update()` tidak efektif di SQLite; belum ada throttle
  login; token API tidak kedaluwarsa.

## Risiko terbuka

- SQLite belum mendukung `select_for_update()` secara efektif; tes konkurensi
  dilewati dan penulisan bersamaan belum aman.
- Belum ada backup terjadwal, staging, atau monitoring.
- Isolasi tenant masih eksplisit per query; belum ada audit menyeluruh.

## Langkah terdekat

1. Fase 1: CI minimal + remote repo (lihat ROADMAP).
2. Fase 2: audit isolasi tenant per view, throttle login, perbaikan cache/seed.
3. Fase 3: selesaikan pembelian dan laporan HPP.

## Riwayat singkat

- 2026-12-01: enam tes yang tertinggal dari refactor UI diselaraskan (ikon
  `+` pada tombol, partial ringkasan biaya, formatter `display`), elemen rumus
  biaya dikembalikan, `pytest.ini` dan hasher tes ditambahkan, dokumen
  dirapikan dan dokumen usang dihapus.