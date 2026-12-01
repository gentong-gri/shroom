# Integrasi Perangkat — Absensi dan IoT

Diperbarui: 2026-12-01. Status: keputusan pemilik 2026-12-01; rincian teknis
masih dapat berubah. Acuan urutan ada di [ROADMAP.md](ROADMAP.md), aturan
umum di [CATATAN-INDUK.md](CATATAN-INDUK.md).

Dokumen ini mengatur dua integrasi perangkat: mesin absensi dan sensor/aktuator
kumbung. Fokus awal tetap HPP dan laporan; integrasi perangkat dikerjakan pada
fase yang tercantum di ROADMAP, bukan sekarang.

## 1. Prinsip

- **BYOD.** Perangkat milik tenant. Platform menyediakan daftar model yang
  didukung dan panduan; tenant memasang, memberi daya, dan merawat perangkat
  serta jaringannya. Platform menanggung dukungan integrasi, bukan perbaikan
  hardware.
- **Tidak ada koneksi masuk dari cloud ke perangkat.** Agen lokal di jaringan
  tenant yang menarik data dan mengirim keluar lewat HTTPS.
- **Data minimum.** Hanya event absensi dan pembacaan sensor yang disimpan;
  template sidik jari dan foto tidak pernah masuk server.
- **Kontrol harus fail-safe.** Penyiraman tidak boleh bergantung pada koneksi
  internet; jadwal lokal tetap berjalan saat cloud tidak tersedia.

## 2. Absensi

### 2.1 Daftar model yang didukung

Daftar ini **belum final** dan hanya boleh berisi model yang sudah diuji pada
unit nyata. Syarat masuk daftar:

- protokol terbaca: ZK TCP/UDP 4370 (pull) atau PUSH/ADMS lewat HTTP;
- firmware dapat dikunci dan tidak berubah sendiri;
- bisa membaca daftar user dan log absensi, serta menyetel waktu;
- kapasitas user/log cukup untuk jumlah pekerja tenant.

Kandidat awal: keluarga ZKTeco (seri F/UA/K) dan Solution (banyak yang OEM).
Keduanya **wajib diuji per model dan firmware**; jangan menjanjikan dukungan
sebelum unit pilot berhasil ditarik datanya. Satu model acuan dipakai untuk
pilot agar matriks uji tetap kecil.

### 2.2 Arsitektur

```text
mesin absensi --LAN--> agen lokal --HTTPS--> API SaaS
```

- Agen lokal (Python) berjalan sebagai service di mini PC/Raspberry Pi tenant.
- Menarik log secara berkala, menyimpan kursor, dan mengirim batch.
- Pengiriman idempoten: kunci unik `(device, device_log_id)`; kirim ulang aman.
- Kredensial perangkat per tenant, dapat dicabut/dirotasi dari konsol platform.
- Agen punya antrean lokal agar data tidak hilang saat internet putus.

### 2.3 Data dan koreksi kehadiran

`AttendanceEvent` minimal berisi: tenant, perangkat, ID user di perangkat,
waktu kejadian, arah (masuk/keluar), mode verifikasi, dan ID log perangkat.

Alur yang wajib ada sebelum payroll:

1. Pendaftaran pekerja dan pemetaan ID perangkat ke pekerja.
2. Pekerja di beberapa mesin/lokasi tetap terdeduplikasi.
3. Koreksi absen (lupa sidik jari, mesin rusak) diajukan dan disetujui.
4. Rekap periode dikunci sebelum payroll dijalankan.

### 2.4 Payroll MVP

Jenis pekerja yang didukung: **harian** dan **borongan**, plus **kasbon**.

- Upah harian dihitung dari kehadiran yang sudah dikoreksi.
- Upah borongan dihitung dari hasil yang tercatat (mis. baglog jadi, panen).
- Kasbon punya saldo, cicilan, dan jadwal potong; tidak boleh minus.
- **PPh 21 dan BPJS opsional per tenant.** Bila fitur dimatikan, sistem
  menghitung upah bruto dan potongan non-statutori saja. Bila dinyalakan,
  parameter tarif disimpan per periode dan wajib ditinjau akuntan.
- Keluaran: slip gaji PDF, rekap per periode, ekspor Excel.
- Koreksi setelah payroll dikunci menjadi penyesuaian periode berikutnya.

Payroll bukan pengganti akuntan. Perhitungan statutory harus diverifikasi
sebelum dipakai membayar orang; kesalahan upah dan pajak adalah risiko nyata.

### 2.5 Keamanan dan privasi

- Persetujuan pekerja untuk sidik jari; kebijakan retensi dan penghapusan.
- Hanya owner/admin tenant yang dapat melihat data upah; akses dicatat.
- Data payroll tidak pernah lintas tenant, termasuk di laporan platform.

## 3. IoT kumbung

### 3.1 Lingkup

- Sensor suhu dan kelembapan per kumbung/zona.
- Alert real-time saat di luar rentang.
- Jadwal penyiraman berjalan lokal, dapat diubah/di-override dari cloud.
- Otomasi berbasis sensor (closed-loop) **ditunda** sampai ada data satu musim.

### 3.2 Arsitektur

```text
sensor/aktuator --WiFi/MQTT--> broker --> layanan ingest --> database
        ^                          |
        +---- perintah jadwal/override (dengan ack) ----+
```

- ESP32 + sensor (SHT31) + relay/katup; firmware menyimpan jadwal lokal.
- Perintah cloud punya masa berlaku dan idempotensi; perangkat mengirim ack.
- Broker MQTT (TLS, kredensial per perangkat) dipisahkan dari aplikasi web.

### 3.3 Fail-safe wajib

- Internet putus: jadwal lokal tetap berjalan.
- Batas keras durasi penyiraman dan jeda minimum antarpenyiraman.
- Katup default tertutup saat listrik mati atau firmware error.
- Tombol override fisik di perangkat.
- Sensor tidak valid/rusak: alarm, jangan mengambil keputusan otomatis.
- Semua perubahan jadwal dan override tercatat (siapa, kapan, dari mana).

### 3.4 Alert

- Ambang dengan histeresis, deduplikasi, dan status acknowledged.
- Kanal awal: Telegram atau WhatsApp gateway; eskalasi bila tidak direspons.
- Target pilot: alert terkirim kurang dari satu menit dari kejadian.

### 3.5 Data

- Pembacaan disimpan per 1–5 menit; agregasi harian untuk laporan.
- Retensi awal 90 hari untuk data mentah, lalu agregat.
- Kalibrasi per perangkat disimpan agar pembacaan dapat dikoreksi.

## 4. Dampak roadmap

| Fase | Isi |
|---|---|
| 5 | Kepegawaian, absensi, payroll |
| 6 | Portal pelanggan |
| 7 | Produksi bibit lanjutan |
| 8 | Aplikasi Android native |
| 9 | IoT kumbung |
| 10 | Peluncuran |

Pengadaan unit uji (satu mesin absensi dan satu kit IoT) dimulai lebih awal
karena lead time dan kebutuhan uji protokol, tanpa menunda HPP.

## 5. Kriteria pilot

**Absensi/payroll:** satu tenant, 50+ pekerja, satu model mesin, sinkronisasi
stabil 7 hari, payroll berjalan paralel dengan hitungan manual satu periode
dengan selisih nol, koreksi absen dan kasbon teruji.

**IoT:** satu sampai dua kumbung, data stabil dua minggu, alert terkirim
sesuai target, jadwal tetap berjalan saat internet diputus, override manual
dan fisik terbukti, tidak ada penyiraman ganda.

## 6. Keputusan terbuka

- Daftar model mesin absensi final dan cara pengujiannya.
- Sumber parameter PPh 21/BPJS dan siapa yang meninjau tiap perubahan.
- Satuan borongan (per baglog, per kilogram, atau per tugas) dan rumusnya.
- Batas kasbon, cicilan, dan alur persetujuannya.
- Kanal alert (Telegram/WhatsApp), penerima, dan aturan eskalasi.
- Batas durasi/jadwal penyiraman per kumbung dan siapa yang berwenang
  mengubahnya.
- Siapa yang memasang perangkat di lokasi tenant dan berapa biayanya.
