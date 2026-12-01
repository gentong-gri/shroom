# MP Mushroom (shroomery) — manajemen budidaya jamur

Aplikasi multi-tenant dengan Django 5.2: UI web server-rendered, endpoint REST untuk aplikasi Android, TailwindCSS, AlpineJS, HTMX, dan Cleave-Zen untuk pemformatan angka. Badan usaha: Miselia Perkasa Mushroom.

Dokumen proyek ada di [`docs/`](docs/README.md): status di [docs/STATUS.md](docs/STATUS.md), roadmap di [docs/ROADMAP.md](docs/ROADMAP.md), aturan dan keputusan di [docs/CATATAN-INDUK.md](docs/CATATAN-INDUK.md).

## Jalankan lokal (SQLite)

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py createsuperuser
python manage.py runserver
```

Pembuatan PDF server-side memakai WeasyPrint dan membutuhkan Pango. Di
Debian/Ubuntu: `sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0
libgdk-pixbuf-2.0-0 fonts-dejavu-core`.

UI tersedia di `http://127.0.0.1:8000/`; registrasi publik di `/register/`, login di `/accounts/login/`, dan tinjauan registrasi oleh Admin Platform di `/platform/tenants/`. Registrant menentukan password sendiri; akun pemilik menjadi anggota tenant berstatus Menunggu dan tidak mendapat akses workspace/API sampai admin menyetujui serta memilih paket. Admin dapat menyetujui, menangguhkan, menolak, atau mengarsipkan tenant. Django Admin untuk konfigurasi katalog dan paket tersedia di `/django-admin/`.

### Verifikasi email registrant

Untuk mode saat ini, persetujuan admin menjadi gerbang utama dan `REGISTRATION_EMAIL_VERIFICATION_REQUIRED=0` (default). Dukungan verifikasi email telah disiapkan melalui tautan bertanda tangan yang kedaluwarsa, endpoint verifikasi, dan kirim ulang tautan. Sebelum produksi, putuskan apakah verifikasi email akan diwajibkan (`REGISTRATION_EMAIL_VERIFICATION_REQUIRED=1`), pilih dan konfigurasi provider/SMTP tepercaya (`DJANGO_EMAIL_BACKEND`, `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_USER`, `DJANGO_EMAIL_PASSWORD`, `DJANGO_EMAIL_USE_TLS`, `DJANGO_DEFAULT_FROM_EMAIL`), masa berlaku tautan (`REGISTRATION_EMAIL_VERIFICATION_MAX_AGE`, default 86400 detik), serta kebijakan pemulihan dan pengiriman ulang. Jangan mewajibkan verifikasi di produksi sebelum pengiriman email keluar benar-benar dikonfigurasi dan diuji; ketika diwajibkan, backend email default produksi adalah SMTP dan approval ditolak sampai email pemilik terverifikasi. Pengaturan tersebut adalah catatan keputusan produksi dan belum terhubung ke provider email eksternal tertentu.

## Produksi MariaDB

Instal dependensi yang sama, lalu set environment:

```bash
DB_ENGINE=mariadb
DB_NAME=shroom
DB_USER=shroom
DB_PASSWORD='...'
DB_HOST=127.0.0.1
DB_PORT=3306
DJANGO_SECRET_KEY='...'
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=app.example.com
DJANGO_SECURE_SSL_REDIRECT=1
DJANGO_SECURE_HSTS_SECONDS=31536000
```

Jika TLS diterminasi di reverse proxy, set `DJANGO_SECURE_PROXY_SSL_HEADER=1` hanya bila proxy tepercaya menghapus nilai `X-Forwarded-Proto` dari request masuk dan menetapkannya sendiri. Jalankan `python manage.py migrate` sebelum start server. Jangan memakai SQLite untuk multi-process produksi.

## API Android

Klien yang dituju adalah aplikasi Android native (Kotlin); cakupan endpoint
masih bertambah mengikuti Fase 8 [ROADMAP](docs/ROADMAP.md).

- `POST /api/auth/token/` — memperoleh DRF token dari kredensial Django.
- `GET /api/tenant/` — tenant dan role aktif.
- `GET/POST /api/materials/` — daftar / tambah material tenant.
- `GET/PUT/PATCH/DELETE /api/materials/{id}/` — pengelolaan material; delete bersifat soft-disable.

Sertakan `Authorization: Token <token>` untuk token auth dan `X-Tenant-ID: <id>` untuk memilih tenant secara eksplisit. Server tetap memeriksa membership; header tenant bukan bukti akses.

## Batas skema saat ini

Berkas `db/` adalah SQL kanonik PostgreSQL 16+, memuat RLS dan fitur PostgreSQL lain. Implementasi Django ini menggunakan ORM lintas SQLite/MariaDB untuk fondasi tenant, paket, fitur/add-on, membership, serta stok material. Domain budidaya lain dari skema kanonik belum dipindahkan dan harus diport bertahap; SQL PostgreSQL tersebut tidak dieksekusi oleh migrasi Django.

CSS dimuat dari hasil build Tailwind di `tenancy/static/tenancy/app.css`; HTMX 2.0.11 di-*vendor* di `tenancy/static/tenancy/vendor/`. AlpineJS dan Cleave-Zen masih dimuat dari CDN. Untuk deployment produksi, pin versi CDN atau self-host sesuai kebijakan deployment.
