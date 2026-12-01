# Catatan: Simulator Mesin Fingerprint & Sensor IoT

**Tanggal:** 2026-11-16  
**Proyek:** Shroomery (MP Mushroom)  
**Status:** Implementasi selesai, siap digunakan untuk pengembangan lokal  
**Tujuan:** Menguji fitur absensi sidik jari (fingerprint) dan sensor IoT tanpa hardware nyata (ZKTeco / ESP32).

---

## 1. Latar belakang

Modul `iot` (IoT dan Sensor) dan fitur absensi fingerprint masih dalam status **rencana / ditunda** (M9 / backlog) menurut `docs/CATATAN-INDUK.md` bagian 11. Namun, model dan layanan untuk keduanya sudah tersedia di codebase:

- `produksi/models/fingerprint.py` — `FingerprintDevice`, `FingerprintLog`
- `produksi/models/iot.py` — `Device`, `Sensor`, `SensorReading`
- `produksi/services/fingerprint.py` — sinkronisasi absensi via `pyzk`/`zk` (ZKTeco)
- `produksi/urls/fingerprint.py`, `produksi/urls/iot.py` — routing
- `produksi/views/fingerprint.py`, `produksi/views/iot.py` — tampilan

Belum ada simulator untuk mengujinya tanpa perangkat fisik. Paket `simulator/` di bawah ini melengkapi kekurangan tersebut.

---

## 2. Isi paket simulator

| Berkas | Fungsi |
|--------|--------|
| `simulator/__init__.py` | Inisialisasi paket |
| `simulator/config.py` | Konfigurasi default, data pengguna & sensor palsu |
| `simulator/fingerprint_machine.py` | Server TCP protokol **ZKTeco (ZK)** kompatibel `pyzk`/`zk` |
| `simulator/iot_sensor.py` | Publisher **MQTT** sensor (fallback berkas JSON jika broker tidak tersedia) |
| `simulator/run_simulator.py` | CLI untuk menjalankan keduanya secara bersamaan |
| `simulator/README.md` | Panduan penggunaan singkat |
| `produksi/management/commands/seed_simulator_devices.py` | Daftarkan device simulator ke database Django |

### File yang diubah

| Berkas | Perubahan |
|--------|-----------|
| `produksi/services/fingerprint.py` | Impor `pyzk` diperbaiki: mencoba `from zk import ZK` (pyzk 0.9+), fallback ke `from pyzk import ZK` (versi lama). Sebelumnya impor gagal saat pyzk 0.9 terpasang sebagai paket `zk`. |

---

## 3. Arsitektur simulasi

### 3.1 Mesin fingerprint (ZKTeco over TCP)

Server TCP meniru protokol ZKTeco yang digunakan pustaka `pyzk`/`zk`. Paket yang dikirim sesuai spesifikasi pyzk:

- **TCP top header** 8 byte: `0x5050 0x7d82 <length uint32>`
- **ZK header** 8 byte: `<command uint16> <checksum uint16> <session_id uint16> <reply_id uint16>`
- **Data**: variabel (command string)
- Checksum = one's complement dari jumlah kata 16-bit (header dengan checksum=0 + data)

Perintah yang ditangani:
- `CMD_CONNECT` / `CMD_AUTH` / `CMD_EXIT`
- `CMD_DISABLEDEVICE` / `CMD_ENABLEDEVICE`
- `CMD_GET_VERSION`, `CMD_GET_TIME`, `CMD_GET_FREE_SIZES`
- `CMD_OPTIONS_RRQ` (serial number, platform, device name, MAC, IP, dll.)
- `0x5DF` (1503 read-with-buffer) untuk `get_users()` dan `get_attendance()`
- `CMD_FREE_DATA`, `CMD_REFRESHDATA`

Data palsu:
- 5 pegawai (uid 1–5) dengan nama, privilege, dan user_id
- Log absensi check-in/check-out untuk beberapa hari ke belakang (via `generate_demo_logs`)

### 3.2 Sensor IoT (MQTT)

Menerbitkan bacaaan sensor secara berkala ke topik MQTT:
```
shroomery/iot/<device_id>/sensor/<sensor_type>/reading
```

Sensor yang disimulasikan: suhu, kelembaban, CO2, cahaya, kelembaban tanah, tinggi air. Nilai dihasilkan dengan **random walk** dalam rentang realistis.

Jika broker MQTT tidak tersedia, bacaaan ditulis berulang ke berkas JSON lokal:
```
simulator_data/iot_readings.json
```

---

## 4. Cara penggunaan

### 4.1 Jalankan simulator

Dari root proyek, dengan venv aktif:

```bash
# Jalankan keduanya (disarankan)
.venv/bin/python -m simulator.run_simulator --all --demo-logs

# Hanya mesin fingerprint (port 4370)
.venv/bin/python -m simulator.run_simulator --fingerprint

# Hanya sensor IoT (interval 5 detik; tanpa broker MQTT -> file fallback)
.venv/bin/python -m simulator.run_simulator --iot --interval 5

# Berhenti otomatis setelah 60 detik
.venv/bin/python -m simulator.run_simulator --all --duration 60
```

Tekan `Ctrl+C` untuk berhenti.

### 4.2 Daftarkan device ke database Django

```bash
.venv/bin/python manage.py seed_simulator_devices --create-tenant
```

Perintah ini membuat:
- `FingerprintDevice` bernama "Mesin Absensi Simulator" di `127.0.0.1:4370`
- 5 pegawai (`Employee`) dengan `device_uid` 1–5 (cocok dengan pengguna simulator)
- `Device` IoT tipe Sensor Hub + 6 sensor (suhu, kelembaban, CO2, cahaya, kelembaban tanah, tinggi air)
- Data uji awal: 50 `FingerprintLog` dan 30 `SensorReading`

Flag tambahan:
- `--clear` — hapus device simulator lama sebelum membuat baru
- `--fp-port <port>` — sesuaikan port simulator fingerprint
- `--device-id <id>` — ID perangkat IoT simulator

### 4.3 Uji sinkronisasi fingerprint dari Django

Pastikan simulator fingerprint berjalan, lalu:

```python
from produksi.services.fingerprint import sync_device
from produksi.models import FingerprintDevice

device = FingerprintDevice.objects.get(nama="Mesin Absensi Simulator")
hasil = sync_device(device)
print(hasil)
# Contoh output:
# {'device': 'Mesin Absensi Simulator', 'logs_fetched': 52, 'logs_created': 52,
#  'logs_skipped': 0, 'attendance_created': 102}
```

Atau lewat management command yang sudah ada:
```bash
.venv/bin/python manage.py sync_fingerprint --device <id>
```

### 4.4 Uji sensor IoT

Jalankan simulator sensor, lalu lihat hasil di berkas fallback atau subscribe ke topik MQTT:

```bash
# Lihat bacaaan dari file fallback (jika tidak ada broker MQTT)
cat simulator_data/iot_readings.json

# Atau subscribe ke broker MQTT (jika tersedia)
mosquitto_sub -h 127.0.0.1 -t 'shroomery/iot/sensor-hub-gudang-1/sensor/+/reading'
```

Setiap payload berisi: `device_id`, `device_name`, `sensor_type`, `value`, `unit`, `recorded_at`, `tenant_id`.

---

## 5. Integrasi dengan aplikasi Django

Simulator dirancang agar layanan yang sudah ada dapat digunakan tanpa modifikasi besar:

1. `FingerprintDevice.ip_address` dan `port` diatur ke `127.0.0.1:4370` (sesuai simulator default).
2. `Employee.device_uid` diatur ke uid pengguna simulator (1–5), sehingga pemetaan `FingerprintLog` → `Employee` → `Attendance` bekerja secara otomatis.
3. `Device` dan `Sensor` IoT siap digunakan oleh view/modul `iot` untuk menyimpan `SensorReading`.

---

## 6. Batasan

- Simulator hanya untuk **pengembangan dan pengujian lokal**, bukan produksi.
- Data yang dihasilkan adalah **ilustrasi** (acak dalam rentang realistis), bukan data kebun nyata.
- Modul `iot` dan fitur absensi fingerprint masih dalam status ditunda (M9 / backlog) menurut `docs/CATATAN-INDUK.md`; simulator ini mempersiapkan pengujian saat fitur tersebut diimplementasikan.
- Tidak ada enkripsi/TLS pada koneksi simulator (hanya untuk pengembangan lokal).

---

## 7. Langkah berikutnya (usulan)

Saat modul `iot` dan fitur fingerprint akan diimplementasikan secara penuh:

1. Buat view/API untuk menerima bacaaan sensor IoT dari topik MQTT (mis. lewat consumer MQTT di Django).
2. Buat dashboard monitoring sensor IoT (`/iot/`) dengan kartu metrik dan grafik nilai sensor.
3. Buat halaman manajemen mesin absensi fingerprint (`/hr/fingerprint/`) dengan sinkronisasi otomatis dan jadwal.
4. Tambahkan tes otomatis yang memakai simulator ini sebagai fixture (tidak perlu hardware).

---
