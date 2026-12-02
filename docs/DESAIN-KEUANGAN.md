# Desain Modul Keuangan — MP Mushroom / Shroomery

> **Status: rancangan target, belum implementasi.** Dokumen ini mengunci arah
> arsitektur keuangan. Model, nama halaman, dan aturan posting dapat berubah
> setelah keputusan di §15 dijawab. Kode dan tes tetap menjadi acuan.

Dibuat: **2026-12-02**
Status: **rancangan target; double-entry disetujui, rincian lain terbuka**
Dokumen acuan: `docs/CATATAN-INDUK.md`, `docs/DESAIN-BIAYA-PRODUKSI.md`

Label yang dipakai:

- **[KEPUTUSAN]** — sudah disetujui pemilik.
- **[SARAN]** — usulan teknis, perlu konfirmasi sebelum dijadikan kode.
- **[TERBUKA]** — masih menunggu keputusan atau perlu diputuskan saat implementasi.
- **[ILUSTRASI]** — angka contoh, bukan data nyata.

---

## 0. Ringkasan keputusan

| No | Area | Arah | Status |
|---|---|---|---|
| 1 | Dasar pencatatan | Double-entry: setiap jurnal seimbang debit dan kredit | [KEPUTUSAN] |
| 2 | Pusat transaksi | Modul keuangan menjadi pusat jurnal dan laporan formal | [KEPUTUSAN] |
| 3 | Sumber data | Modul lain mengirim event/dokumen sumber, bukan menulis jurnal langsung | [KEPUTUSAN] |
| 4 | Akuntansi biaya | HPP per lot dan alokasi overhead tetap menjadi subledger biaya | [SARAN] |
| 5 | Overhead produksi | Input biaya pindah ke keuangan; periode overhead menjadi alokasi | [SARAN] |
| 6 | Jurnal posted | Tidak dapat diedit/dihapus; koreksi memakai jurnal pembalik | [SARAN] |
| 7 | Periode | Tutup buku mengunci periode; jurnal terlambat masuk periode terbuka | [SARAN] |
| 8 | COA | Template COA per tenant, dapat disesuaikan sebelum dipakai | [SARAN] |
| 9 | Aset | Register aset dan penyusutan bulanan menghasilkan jurnal | [SARAN] |
| 10 | Batas aplikasi | App `finance/` terpisah, atau paket `tenancy/finance/` | [TERBUKA] |

Keputusan double-entry dan finance sebagai pusat sudah disetujui. Keputusan
lain di dokumen ini masih berupa rancangan sampai dijawab pemilik.

---

## 1. Tujuan dan ruang lingkup

### 1.1 Tujuan

1. Menyediakan satu sumber kebenaran untuk transaksi keuangan tenant.
2. Menghubungkan pembelian bahan, biaya overhead, penjualan baglog, aset,
   dan nanti payroll ke jurnal yang seimbang.
3. Menghasilkan buku besar, neraca saldo, laba rugi, dan neraca dari jurnal
   yang sama, bukan angka rekap terpisah.
4. Menjaga jejak audit: dokumen sumber, jurnal, pengguna, waktu, dan periode.
5. Menjaga agar HPP per lot dan laporan keuangan dapat direkonsiliasi.

### 1.2 Termasuk v1

- COA per tenant dan template COA awal.
- Jurnal umum, jurnal harian, buku besar, neraca saldo.
- Laba rugi dan neraca.
- Periode akuntansi dan tutup buku bulanan.
- Saldo awal saat cutover.
- Pemasukan biaya manual: sewa, listrik, air, internet, administrasi.
- Integrasi pembelian/pemakaian bahan baku.
- Integrasi penjualan baglog, pembayaran, HPP, dan late cost.
- Register aset tetap dan penyusutan garis lurus.
- Rekonsiliasi subledger persediaan/piutang/utang terhadap akun kontrol.

### 1.3 Di luar v1

- Pajak PPN/PPh, e-faktur, dan pemotongan pajak.
- Payroll penuh dan BPJS; menunggu modul HR.
- Multi-currency dan konsolidasi antar-tenant.
- Arus kas tidak langsung, budgeting, dan pusat biaya lanjutan.
- Portal pelanggan untuk melihat laporan keuangan.
- Rekonsiliasi bank otomatis.

### 1.4 Kondisi saat ini dan gap

| Area | Kondisi saat ini | Gap |
|---|---|---|
| Pembelian bahan | Purchase, penerimaan, dan stok rata-rata bergerak sudah ada | Belum ada jurnal persediaan, utang, dan kas |
| Pemakaian bahan | Mutasi stok dan biaya per lot sudah ada | Belum ada jurnal WIP dan pengurangan persediaan |
| Overhead produksi | `ProductionOverheadPeriod` dan item masih diinput manual | Biaya tidak berasal dari transaksi keuangan; rawan input ganda |
| Penjualan baglog | Invoice, pembayaran, dan snapshot HPP sedang disiapkan | Belum ada jurnal piutang, pendapatan, dan COGS |
| HR/payroll | Belum ada model HR di kode saat ini | Sumber upah belum ada; integrasi menyusul |
| Aset | Master mesin punya harga perolehan dan umur ekonomis | Belum ada register aset dan jurnal penyusutan |
| Laporan | Laporan HPP per lot sudah ada | Belum ada buku besar, laba rugi, dan neraca |
| COA | Belum ada | Seluruh akun dan mapping harus dibuat |

Catatan: pekerjaan COGS penjualan baglog masih berada di cabang/PR terpisah.
Dokumen ini tidak menganggap pekerjaan itu sudah masuk `master`.

---

## 2. Prinsip arsitektur

### 2.1 Finance adalah buku besar, bukan tempat menghitung HPP

Modul keuangan menyimpan transaksi finansial dan menghasilkan laporan formal.
Perhitungan HPP per lot, alokasi overhead per baglog, dan nilai persediaan
tetap menjadi **subledger biaya**. Setiap posting subledger menghasilkan jurnal
ke buku besar, sehingga angka HPP dan laporan keuangan dapat direkonsiliasi.

| Lapisan | Menjawab pertanyaan | Sumber kebenaran |
|---|---|---|
| Buku besar (GL) | Berapa saldo kas, utang, pendapatan, beban? | Saldo akun dari jurnal posted |
| Subledger biaya | Berapa HPP lot ini, berapa nilai persediaan baglog? | Kuantitas dan biaya per lot |
| Rekonsiliasi | Apakah nilai subledger sama dengan akun kontrol? | Selisih harus nol atau dijelaskan |

### 2.2 Arah dependensi

```text
modul sumber (material, produksi, penjualan, HR)
        |
        | event/dokumen sumber
        v
finance.api  ->  jurnal, buku besar, laporan
        ^
        |
finance hanya bergantung pada tenant/user inti
```

- Modul sumber tidak menulis tabel jurnal langsung.
- Finance tidak mengimpor modul sumber; finance menerima snapshot nilai dan
  metadata dokumen sumber.
- Gunakan pemanggilan eksplisit dari service/transaksi, bukan signal Django.
  Signal mudah terpicu berkali-kali dan sulit dilacak.
- Jika fitur finance belum aktif, modul sumber berjalan seperti sekarang.
  Jika fitur aktif, posting jurnal wajib dan kegagalan jurnal membatalkan
  transaksi sumber.

### 2.3 Jurnal harus seimbang

Setiap `JournalEntry` minimal memiliki dua `JournalLine`, total debit sama
dengan total kredit, dan setiap baris hanya boleh memiliki debit atau kredit
(tidak keduanya). Aturan ini divalidasi di service dan diuji dengan angka
yang bisa dihitung tangan.

### 2.4 Posted bersifat final

- Draft boleh diubah.
- Posted tidak boleh diubah atau dihapus.
- Koreksi memakai jurnal pembalik yang posted di periode terbuka.
- Dokumen sumber yang sudah menghasilkan jurnal tidak boleh diedit diam-diam;
  koreksi harus melalui pembalik atau dokumen koreksi.

### 2.5 Periode dan keterlambatan

- Jurnal hanya boleh masuk periode berstatus `open`.
- Tutup periode mengunci semua tanggal dalam periode itu.
- Biaya yang ditemukan setelah periode ditutup dicatat di periode terbuka
  dengan referensi periode sumber. Laporan manajemen tetap bisa melihat
  periode asal, sedangkan buku besar melihat tanggal posting.

### 2.6 Multi-tenant

- Setiap model induk finance memiliki `tenant`; model anak seperti
  `JournalLine` dan `DepreciationEntry` divalidasi lewat induknya.
- Semua query memakai `tenant=request.tenant` atau `tenant_id` eksplisit.
- Unique constraint selalu menyertakan tenant.
- Akun, jurnal, dan mapping tenant A tidak boleh dipakai tenant B.
- Setiap view baru wajib punya tes isolasi lintas tenant.

### 2.7 Uang dan pembulatan

- Semua nilai uang memakai `Decimal`, bukan float.
- Debit/kredit disimpan dengan presisi yang cukup, misalnya
  `DecimalField(max_digits=19, decimal_places=4)`.
- Pembulatan dilakukan di service dengan aturan yang sama untuk semua modul.
- Selisih pembulatan tidak boleh dibuang; catat sebagai baris penyeimbang
  atau selisih yang terlihat di rekonsiliasi.

---

## 3. Batas modul dan kontrak integrasi

### 3.1 Pilihan batas aplikasi

**[SARAN] App Django baru `finance/`.** Alasannya: model dan laporan keuangan
cukup besar, dan `tenancy/models.py` sudah sangat panjang. `finance` boleh
memakai foreign key string ke `tenancy.Tenant` agar tidak mengimpor model
tenant secara langsung.

Alternatif: paket `tenancy/finance/` di dalam app yang sama. Data model dan
kontrak API tetap sama; yang berbeda hanya lokasi kode dan migrasi. Keputusan
ini masih **[TERBUKA]**.

### 3.2 API posting

Nama fungsi yang diusulkan:

```text
finance.api.post_material_receipt(...)
finance.api.post_material_issue(...)
finance.api.post_overhead_expense(...)
finance.api.post_overhead_allocation(...)
finance.api.post_sales_invoice(...)
finance.api.post_sales_payment(...)
finance.api.post_late_cost(...)
finance.api.post_depreciation(...)
finance.api.post_opening_balance(...)
```

Setiap fungsi menerima minimal:

- `tenant_id`
- `event_key` unik, misalnya `sales.invoice:123`
- `date` dan `period`
- `source_module`, `source_type`, `source_id`
- nilai snapshot yang sudah dihitung modul sumber
- `user` yang memicu

`event_key` mencegah jurnal ganda saat tombol diklik dua kali atau retry.
Jika event yang sama dikirim ulang, fungsi mengembalikan jurnal yang sudah
ada; payload yang berbeda untuk event key yang sama harus ditolak.

### 3.3 Event sumber

| Event | Modul sumber | Dokumen sumber |
|---|---|---|
| Penerimaan bahan | Stok Material | `MaterialPurchase`, `MaterialPurchaseLine` |
| Pemakaian bahan | Produksi | `MaterialMovement` / pemakaian produksi |
| Beban overhead | Keuangan | `FinanceBill` dengan cost center produksi |
| Alokasi overhead | Produksi | `ProductionOverheadPeriod` final |
| Penjualan baglog | Manajemen Baglog | `BaglogInvoice`, `BaglogInvoiceLine` |
| Pembayaran penjualan | Manajemen Baglog | `BaglogPayment` |
| Late cost | Produksi/Keuangan | `BaglogLateCost` + periode overhead |
| Penyusutan | Keuangan | `DepreciationEntry` |

---

## 4. Model data inti

### 4.1 `Account` (COA)

| Field | Aturan |
|---|---|
| `tenant` | Wajib; akun tidak boleh dipakai tenant lain |
| `code` | Unik per tenant; misalnya `1100` |
| `name` | Nama akun dalam Bahasa Indonesia |
| `account_type` | `asset`, `liability`, `equity`, `revenue`, `cogs`, `expense` |
| `normal_balance` | `debit` atau `credit`; diturunkan dari tipe tetapi disimpan untuk audit |
| `parent` | Header COA; parent harus tenant yang sama |
| `is_postable` | Header tidak boleh diposting; akun detail boleh |
| `is_cash_account` | Untuk kas/bank yang bisa dipilih saat pembayaran |
| `is_active` | Akun lama dinonaktifkan, tidak dihapus jika sudah dipakai |

Akun dengan anak tidak boleh `is_postable=True`. Kode dan tipe akun tidak
boleh diubah setelah ada jurnal yang memakainya.

### 4.2 `AccountingPeriod`

| Field | Aturan |
|---|---|
| `tenant`, `period` | `period` selalu tanggal 1 bulan terkait; unik per tenant |
| `status` | `open`, `closed` |
| `closed_by`, `closed_at` | Jejak audit tutup buku |

Periode yang sudah `closed` tidak boleh dibuka kembali. Koreksi masuk periode
terbuka berikutnya.

### 4.3 `JournalEntry`

| Field | Aturan |
|---|---|
| `tenant`, `number` | Nomor urut per tenant dan tahun; dibuat dengan lock sequence |
| `date` | Tanggal transaksi; harus dalam periode yang sama |
| `period` | FK ke `AccountingPeriod` |
| `description` | Keterangan jurnal |
| `entry_type` | `manual`, `opening`, `sales`, `purchase`, `expense`, `payroll`, `depreciation`, `allocation`, `closing`, `reversal` |
| `source_module`, `source_type`, `source_id` | Metadata dokumen sumber |
| `source_key` | Idempotency; unik per tenant bila tidak kosong |
| `source_period` | Opsional; periode asal untuk koreksi/late cost |
| `party` | Opsional; pelanggan/pemasok untuk piutang/utang |
| `status` | `draft`, `posted`, `reversed` |
| `reversal_of` | Menunjuk jurnal yang dibalik |
| `posted_by`, `posted_at` | Jejak audit |

Jurnal posted tidak boleh diubah. Jurnal pembalik membuat jurnal baru dengan
debit/kredit terbalik dan `reversal_of` terisi.

### 4.4 `JournalLine`

| Field | Aturan |
|---|---|
| `entry` | Wajib; hapus mengikuti entry draft |
| `account` | Harus tenant yang sama, aktif, dan `is_postable` |
| `debit`, `credit` | Tidak negatif; tepat satu sisi lebih dari nol |
| `memo` | Keterangan baris |
| `cost_center` | Opsional: `production`, `fruiting`, `admin`, `sales` |

Total debit dan kredit divalidasi di service, bukan hanya di form.

### 4.5 `AccountMapping`

Mapping akun kontrol per tenant, misalnya:

| Key | Akun contoh |
|---|---|
| `CASH` | 1100 Kas |
| `BANK` | 1110 Bank |
| `AR` | 1200 Piutang Usaha |
| `AP` | 2100 Utang Usaha |
| `RAW_MATERIAL_INVENTORY` | 1300 Persediaan Bahan Baku |
| `WIP_BAGLOG` | 1310 WIP Baglog |
| `FINISHED_BAGLOG` | 1320 Persediaan Baglog Siap Jual |
| `WIP_KUMBUNG` | 1330 WIP Kumbung |
| `OVERHEAD_CONTROL` | 1340 Kendali Overhead Produksi |
| `SALES_REVENUE_BAGLOG` | 4100 Penjualan Baglog |
| `COGS_BAGLOG` | 5100 HPP Baglog |
| `PAYROLL_EXPENSE` | 6140 Tenaga Kerja Produksi |
| `PAYROLL_PAYABLE` | 2120 Utang Upah |
| `DEPRECIATION_EXPENSE` | 6160 Penyusutan |
| `ACCUMULATED_DEPRECIATION` | 1510 Akumulasi Penyusutan |
| `RETAINED_EARNINGS` | 3200 Laba Ditahan |

Mapping divalidasi terhadap tipe akun. Mapping tidak boleh menunjuk akun
header atau akun tenant lain.

### 4.6 Dokumen biaya: `FinanceBill` dan `FinancePayment`

Untuk biaya yang tidak berasal dari modul lain, misalnya sewa, listrik, air,
internet, dan administrasi:

- `FinanceBill`: tenant, nomor, tanggal, jatuh tempo, pihak opsional, status
  `draft`/`posted`/`paid`/`void`, keterangan.
- `FinanceBillLine`: akun beban/aset, jumlah, `cost_center`, keterangan.
- `FinancePayment`: bill, tanggal, jumlah, akun kas/bank, jurnal.

Biaya produksi memakai `cost_center=production` dan akun pool overhead; biaya
administrasi memakai akun beban langsung. Satu bill boleh memiliki beberapa
baris dengan cost center berbeda.

### 4.7 `Asset` dan `DepreciationEntry`

| Model | Field penting |
|---|---|
| `Asset` | tenant, kode, nama, kategori, tanggal perolehan, harga perolehan, nilai residu, umur bulan, metode, akumulasi penyusutan, status |
| `DepreciationEntry` | aset, periode, jumlah, status, jurnal; unik per aset dan periode |

`Asset` boleh terhubung ke `ProductionMachine` sebagai sumber, tetapi nilai
akuntansi tetap disimpan di register aset agar laporan tidak bergantung pada
data operasional mesin.

### 4.8 Saldo awal

Saldo awal direpresentasikan sebagai `JournalEntry` dengan `entry_type=opening`,
bukan tabel saldo terpisah. Hanya akun neraca yang boleh dipakai; selisih
diseimbangkan ke akun ekuitas saldo awal. Saldo awal tidak boleh menimpa
jurnal operasional.

### 4.9 Nomor jurnal

Nomor jurnal dibuat dengan tabel sequence per tenant dan tahun, lalu
`select_for_update()` saat mengambil nomor. Format yang diusulkan:

```text
JU-2026-000001
```

Nomor tidak boleh dipakai ulang meskipun jurnal dihapus (draft yang dihapus
tetap meninggalkan jejak sequence).

---

## 5. COA dan akun kontrol

### 5.1 Template COA awal

| Kode | Nama | Tipe | Saldo normal |
|---|---|---|---|
| 1000 | Aset | asset | debit |
| 1100 | Kas | asset | debit |
| 1110 | Bank | asset | debit |
| 1200 | Piutang Usaha | asset | debit |
| 1300 | Persediaan Bahan Baku | asset | debit |
| 1310 | WIP Baglog | asset | debit |
| 1320 | Persediaan Baglog Siap Jual | asset | debit |
| 1330 | WIP Kumbung | asset | debit |
| 1340 | Kendali Overhead Produksi | asset | debit |
| 1400 | Beban Dibayar Dimuka | asset | debit |
| 1500 | Aset Tetap | asset | debit |
| 1510 | Akumulasi Penyusutan | asset | kredit |
| 2000 | Liabilitas | liability | kredit |
| 2100 | Utang Usaha | liability | kredit |
| 2110 | Beban Masih Harus Dibayar | liability | kredit |
| 2120 | Utang Upah | liability | kredit |
| 2130 | Utang Pajak | liability | kredit |
| 3000 | Ekuitas | equity | kredit |
| 3100 | Modal Pemilik | equity | kredit |
| 3200 | Laba Ditahan | equity | kredit |
| 3290 | Selisih Saldo Awal | equity | kredit |
| 3300 | Laba Tahun Berjalan | equity | kredit |
| 4000 | Pendapatan | revenue | kredit |
| 4100 | Penjualan Baglog | revenue | kredit |
| 4200 | Penjualan Jamur Segar | revenue | kredit |
| 5000 | Harga Pokok Penjualan | cogs | debit |
| 5100 | HPP Baglog | cogs | debit |
| 5200 | HPP Jamur Segar | cogs | debit |
| 6000 | Beban Usaha | expense | debit |
| 6100 | Sewa | expense | debit |
| 6110 | Listrik | expense | debit |
| 6120 | Air | expense | debit |
| 6130 | Internet | expense | debit |
| 6140 | Tenaga Kerja Produksi | expense | debit |
| 6150 | Gaji Administrasi | expense | debit |
| 6160 | Penyusutan | expense | debit |
| 6170 | Perlengkapan | expense | debit |
| 6180 | Beban Lain-lain | expense | debit |

`1340 Kendali Overhead Produksi` adalah akun kliring, bukan beban periode.
Biaya produksi masuk ke akun ini, lalu dialokasikan ke WIP/persediaan/COGS.
Saldo yang tersisa menunjukkan overhead belum terserap atau lebih terserap.

### 5.2 Aturan COA

- Template disalin per tenant; tenant tidak memakai baris akun global.
- Tenant boleh mengganti nama/kode sebelum jurnal pertama.
- Akun yang sudah dipakai tidak boleh dihapus; nonaktifkan.
- Akun kontrol tidak boleh dipakai untuk jurnal manual biasa.
- Mapping akun wajib lengkap sebelum fitur finance diaktifkan.

---

## 6. Aturan posting per sumber

### 6.1 Pembelian dan pemakaian bahan

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Beli bahan tunai | 1300 Persediaan Bahan | 1100 Kas/1110 Bank | Nilai termasuk ongkos angkut yang dikapitalisasi |
| Beli bahan kredit | 1300 Persediaan Bahan | 2100 Utang Usaha | Utang diakui saat barang diterima |
| Bayar utang bahan | 2100 Utang Usaha | 1100 Kas/1110 Bank | Pembayaran sebagian diperbolehkan |
| Pemakaian bahan ke produksi | 1310 WIP Baglog | 1300 Persediaan Bahan | Memakai biaya rata-rata saat mutasi |
| Retur pembelian | 2100/1100 | 1300 Persediaan Bahan | Membalik nilai dan kuantitas |

Jangan mencatat pembelian langsung sebagai beban. Pembelian bahan adalah
persediaan sampai bahan dipakai.

### 6.2 Beban overhead dan alokasi produksi

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Tagihan listrik pabrik | 1340 Kendali Overhead | 2100 Utang/1100 Kas | Cost center produksi |
| Tagihan sewa kantor | 6100 Sewa | 2100 Utang/1100 Kas | Biaya periode, bukan produk |
| Alokasi overhead final | 1310/1320/1330/5100 | 1340 Kendali Overhead | Sesuai status lot: WIP, siap jual, kumbung, atau sudah terjual |
| Late cost positif, bill belum dicatat | 5100 HPP Baglog | 2100 Utang/1100 Kas | Hanya untuk baglog yang sudah terjual |
| Late cost positif, bill sudah dicatat | 5100 HPP Baglog | 1340 Kendali Overhead | Hanya selisih alokasi; jangan catat beban dua kali |
| Late cost negatif, bill belum dicatat | 2100 Utang/1100 Kas | 5100 HPP Baglog | Pembalik true-up turun |
| Late cost negatif, bill sudah dicatat | 1340 Kendali Overhead | 5100 HPP Baglog | Pembalik true-up turun |

Jika biaya aktual sudah dicatat lewat bill, late cost hanya memindahkan selisih
alokasi dari `1340` ke COGS atau persediaan. Jika bill belum dicatat, late cost
sekaligus mengakui kewajiban aktualnya. Jangan mencatat keduanya untuk nilai
yang sama.

`ProductionOverheadPeriod` tetap menjadi wadah alokasi. Bedanya, item tidak
lagi diinput manual; item adalah proyeksi/backlink dari baris jurnal biaya
produksi pada periode tersebut.

### 6.3 Penjualan baglog

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Invoice baglog | 1200 Piutang Usaha | 4100 Penjualan Baglog | Nilai jual, bukan HPP |
| Pengakuan HPP saat invoice | 5100 HPP Baglog | 1320 Persediaan Baglog Siap Jual | Memakai snapshot HPP baris tagihan |
| Pembayaran pelanggan | 1100 Kas/1110 Bank | 1200 Piutang Usaha | Pembayaran sebagian diperbolehkan |
| Retur penjualan | 4100 Pendapatan | 1200 Piutang/1100 Kas | Belum masuk v1 |
| Diskon penjualan | 4100 Pendapatan | 1200 Piutang | Belum masuk v1 |

Snapshot `BaglogInvoiceLine.cost_total` tetap menjadi dasar COGS. Jangan
menghitung ulang COGS dari harga jual; harga jual dan HPP adalah dua angka
berbeda.

### 6.4 Payroll (menyusul)

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Akrual upah produksi | 1340 Kendali Overhead/1310 WIP | 2120 Utang Upah | Pilih berdasarkan penelusuran |
| Akrual gaji administrasi | 6150 Gaji Administrasi | 2120 Utang Upah | Biaya periode |
| Pembayaran upah | 2120 Utang Upah | 1100 Kas/1110 Bank | Potongan pajak memakai akun utang pajak |

Payroll belum diimplementasikan karena modul HR belum ada di kode. Desain ini
hanya menetapkan bentuk jurnalnya.

### 6.5 Aset tetap dan penyusutan

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Beli aset tunai | 1500 Aset Tetap | 1100 Kas/1110 Bank | Nilai perolehan |
| Beli aset kredit | 1500 Aset Tetap | 2100 Utang Usaha | Utang diakui |
| Penyusutan aset produksi | 1340 Kendali Overhead | 1510 Akumulasi Penyusutan | Garis lurus; masuk pool produksi |
| Penyusutan aset kantor | 6160 Beban Penyusutan | 1510 Akumulasi Penyusutan | Garis lurus; beban periode |

Pelepasan aset belum masuk v1. Saat nanti dibuat, jurnalnya memakai akun
keuntungan/kerugian pelepasan tersendiri, bukan mencampur nilai jual dengan
harga perolehan.

### 6.6 Saldo awal dan modal

| Peristiwa | Debit | Kredit | Catatan |
|---|---|---|---|
| Setoran modal | 1100 Kas/1110 Bank | 3100 Modal Pemilik | Uang masuk ke ekuitas |
| Saldo awal kas/bank | 1100 Kas/1110 Bank | 3200 Laba Ditahan | Saldo rekening saat cutover |
| Saldo awal persediaan | 1300/1310/1320 | 3200 Laba Ditahan | Nilai persediaan saat cutover |
| Saldo awal aset | 1500 Aset Tetap | 3200 Laba Ditahan/3100 Modal | Sesuai berita acara cutover |
| Saldo awal utang | 3200 Laba Ditahan | 2100 Utang Usaha | Utang yang belum dibayar |
| Saldo awal piutang | 1200 Piutang Usaha | 3200 Laba Ditahan | Piutang yang belum dibayar |

Saldo awal aset tetap disajikan bersama akumulasi penyusutannya; jangan
mencampur harga perolehan dengan nilai buku. Saldo awal harus seimbang. Jika
ada selisih, jangan disembunyikan; buat akun selisih saldo awal dan jelaskan
di berita acara cutover.

---

## 7. Laporan

| Laporan | Isi | Sumber |
|---|---|---|
| Jurnal harian | Daftar jurnal posted per tanggal | `JournalEntry` + lines |
| Buku besar | Mutasi per akun, saldo awal, saldo akhir | `JournalLine` posted |
| Neraca saldo | Saldo akhir semua akun; total debit = total kredit | Buku besar |
| Laba rugi | Pendapatan - HPP - beban periode | Akun revenue/cogs/expense |
| Neraca | Aset = liabilitas + ekuitas | Akun asset/liability/equity |
| Arus kas | Belum v1 | Jurnal kas/bank |
| Kartu aset | Harga perolehan, akumulasi, nilai buku | Register aset |

### 7.1 Rekonsiliasi wajib

| Subledger | Akun kontrol |
|---|---|
| Nilai persediaan bahan | 1300 Persediaan Bahan Baku |
| Nilai WIP baglog | 1310 WIP Baglog |
| Nilai baglog siap jual | 1320 Persediaan Baglog Siap Jual |
| Nilai WIP kumbung | 1330 WIP Kumbung |
| Piutang penjualan | 1200 Piutang Usaha |
| Utang pembelian/biaya | 2100 Utang Usaha |
| Aset tetap | 1500 Aset Tetap - 1510 Akumulasi |

Rekonsiliasi bukan laporan opsional. Jika selisih, tampilkan selisih dan
sumbernya; jangan menyesuaikan angka GL agar terlihat cocok.

### 7.2 Aturan laporan

- Hanya jurnal `posted` yang masuk laporan; draft tidak.
- Jurnal pembalik tetap ditampilkan, tetapi efek nettonya nol.
- Laporan per tanggal memakai tanggal jurnal, bukan tanggal input.
- Laba tahun berjalan dihitung dari pendapatan - beban sejak awal tahun.
- Tutup tahun memindahkan laba tahun berjalan ke laba ditahan.

---

## 8. Tutup buku dan late cost

Urutan tutup bulan:

1. Pastikan semua dokumen sumber bulan itu sudah posted.
2. Jalankan alokasi overhead produksi dan posting jurnal alokasinya.
3. Rekonsiliasi subledger dengan akun kontrol.
4. Tutup `AccountingPeriod`.

Aturan:

- Periode `closed` tidak menerima jurnal baru, termasuk jurnal manual.
- Koreksi setelah tutup masuk periode terbuka berikutnya.
- Jurnal koreksi menyimpan `source_period` agar laporan manajemen bisa
  mengaitkan biaya ke periode asal.
- Late cost penjualan hanya untuk baglog yang sudah terjual.
- Late cost yang belum terjual masuk nilai persediaan/WIP, bukan COGS.
- Jangan membuka kembali periode lama; buat jurnal pembalik.

`ProductionOverheadPeriod` dan `AccountingPeriod` adalah dua hal berbeda:

| Periode | Fungsi |
|---|---|
| `ProductionOverheadPeriod` | Mengalokasikan pool overhead ke lot/baglog |
| `AccountingPeriod` | Mengunci jurnal dan laporan keuangan |

Keduanya boleh memiliki tanggal yang sama, tetapi status dan kewenangannya
terpisah.

---

## 9. Aset tetap dan penyusutan

- Metode v1: garis lurus.
- `Asset` menyimpan harga perolehan, nilai residu, umur manfaat dalam bulan,
  tanggal perolehan, dan akumulasi penyusutan.
- Penyusutan bulanan dijalankan sekali per periode; `DepreciationEntry` unik
  per aset dan periode.
- Penyusutan aset produksi: `Dr 1340 / Cr 1510`.
- Penyusutan aset kantor: `Dr 6160 / Cr 1510`.
- Pelepasan aset belum masuk v1; jurnal gain/loss dan UI pelepasan menyusul.

Kebijakan yang masih terbuka: penyusutan dimulai bulan perolehan atau bulan
berikutnya, dan apakah satu bulan penuh atau prorata hari.

---

## 10. UI dan navigasi

Menu `Keuangan` dibangun dari tabel `Feature`, bukan hardcoded. Feature code
yang diusulkan: `finance`.

| Halaman | Isi |
|---|---|
| `/finance/` | Ringkasan kas, piutang, utang, pendapatan, beban, laba |
| `/finance/accounts/` | COA dan mapping akun |
| `/finance/journal/` | Jurnal harian, filter tanggal/sumber |
| `/finance/journal/new/` | Jurnal manual (modal) |
| `/finance/ledger/` | Buku besar per akun |
| `/finance/bills/` | Tagihan/biaya dan pembayaran |
| `/finance/assets/` | Register aset dan penyusutan |
| `/finance/reports/trial-balance/` | Neraca saldo |
| `/finance/reports/income/` | Laba rugi |
| `/finance/reports/balance-sheet/` | Neraca |
| `/finance/periods/` | Buka/tutup periode |

Aturan UI tetap: metrik dulu, aksi setelah metrik, modal 900 px, toast global,
`AngkaInput`/`data-angka`, dan label Bahasa Indonesia. Halaman overhead
produksi tetap ada, tetapi menaut ke jurnal finance dan tidak lagi menjadi
tempat input biaya.

---

## 11. Hubungan dengan HPP dan COGS yang sudah ada

Alur target:

```text
FinanceBill (biaya produksi)
   -> 1340 Kendali Overhead Produksi
   -> alokasi ProductionOverheadPeriod
   -> 1310 WIP / 1320 Siap Jual / 1330 Kumbung / 5100 COGS
   -> BaglogInvoiceLine (snapshot HPP)
   -> jurnal penjualan
```

Yang dipertahankan:

- `ProductionOverheadPeriod` tetap menjadi snapshot alokasi per bulan.
- `BaglogInvoiceLine.cost_total` tetap menjadi snapshot HPP per baris.
- `BaglogLateCost` tetap menjadi penyesuaian bertanda untuk baglog terjual.

Yang berubah:

- `ProductionOverheadItem` tidak lagi diinput manual. Tambahkan relasi ke
  `JournalLine`/`FinanceBillLine`; input baru hanya lewat finance.
- `BaglogInvoiceLine` mendapat relasi opsional ke jurnal penjualan/COGS.
- `BaglogLateCost` mendapat relasi opsional ke jurnal late cost.
- `close_overhead_month()` memposting jurnal alokasi setelah menghitung
  alokasi lot.
- Laporan HPP dan laporan keuangan harus punya tes rekonsiliasi.

Jika COGS penjualan yang sedang dikerjakan belum masuk `master`, desain ini
menjadi target integrasinya. Jangan membuat dua ledger COGS yang terpisah.

---

## 12. Migrasi dan cutover

### 12.1 Tenant baru

- Saat fitur finance diaktifkan, salin template COA dan mapping default.
- Belum ada saldo awal; semua akun nol.
- Dokumen sumber setelah aktivasi wajib menghasilkan jurnal.

### 12.2 Tenant yang sudah berjalan

- Tetapkan tanggal cutover.
- Susun saldo awal: kas/bank, persediaan bahan, WIP/baglog, piutang,
  utang, aset tetap, dan ekuitas penyeimbang.
- Jangan memutar ulang seluruh histori transaksi lama ke jurnal.
- Invoice/pembelian sebelum cutover cukup menjadi saldo awal agregat.
- Data uji boleh direset; data produksi tidak boleh dihapus tanpa persetujuan.

### 12.3 Urutan teknis

1. Tambah model dan migrasi skema.
2. Seed COA dan mapping untuk tenant yang diaktifkan.
3. Buat saldo awal dan kunci periode cutover.
4. Aktifkan integrasi modul sumber satu per satu.
5. Jalankan rekonsiliasi sebelum tutup bulan pertama.

Tidak ada migrasi destruktif ke data produksi. Data lama yang tidak bisa
dipetakan otomatis harus masuk daftar selisih cutover.

---

## 13. Rencana implementasi bertahap

| Tahap | Isi | Hasil yang bisa diuji |
|---|---|---|
| 0 | Dokumen desain dan keputusan | Rancangan disetujui |
| 1 | Fondasi: COA, periode, jurnal, mapping, saldo awal | Jurnal seimbang, buku besar, neraca saldo |
| 2 | Dokumen biaya dan laporan | Bill/payment, laba rugi, neraca |
| 3 | Integrasi material, penjualan, overhead | Jurnal sumber, COGS, late cost, rekonsiliasi |
| 4 | Aset tetap dan penyusutan | Register aset dan jurnal penyusutan |
| 5 | Payroll/HR, pajak, kas/bank lanjutan | Integrasi upah dan pajak |
| 6 | Pengerasan | Uji beban, audit, dokumentasi |

Setiap tahap harus menjadi PR terpisah dengan tes dan pembaruan STATUS.

---

## 14. Rencana pengujian

### 14.1 Fondasi

- Jurnal dengan total debit != kredit ditolak.
- Baris dengan debit dan kredit sekaligus ditolak.
- Akun header, akun nonaktif, dan akun tenant lain ditolak.
- Jurnal posted tidak bisa diedit/dihapus.
- Jurnal pembalik menghasilkan saldo nol.
- Periode closed menolak jurnal.
- Idempotency key yang sama tidak membuat jurnal ganda.
- Nomor jurnal unik dan tidak dipakai ulang.

### 14.2 Laporan

- Neraca saldo selalu seimbang.
- Laba rugi = pendapatan - HPP - beban.
- Neraca: aset = liabilitas + ekuitas.
- Laba tahun berjalan masuk ekuitas.
- Jurnal draft tidak muncul di laporan.

### 14.3 Integrasi

- Beli bahan Rp1.000.000: persediaan +1.000.000, kas/utang -1.000.000.
- Pakai bahan Rp400.000: WIP +400.000, persediaan -400.000.
- Jual baglog Rp2.000.000 dengan HPP Rp1.200.000: piutang +2.000.000,
  pendapatan +2.000.000, COGS +1.200.000, persediaan -1.200.000.
- Bayar pelanggan Rp2.000.000: kas +2.000.000, piutang -2.000.000.
- Alokasi overhead Rp500.000: WIP/persediaan/COGS +500.000, kontrol -500.000.
- Late cost positif/negatif menyesuaikan COGS tanpa menimpa snapshot.
- Penyusutan aset kantor Rp200.000: beban +200.000, akumulasi +200.000.
- Penyusutan aset produksi Rp200.000: kontrol overhead +200.000, akumulasi +200.000.

### 14.4 Isolasi dan UI

- Tenant B tidak bisa membaca/mengubah akun, jurnal, bill, aset tenant A.
- Halaman finance menolak pengguna tanpa fitur.
- Form memakai modal, toast, dan `AngkaInput`.

---

## 15. Keputusan yang masih terbuka

| No | Keputusan | Saran | Dampak |
|---|---|---|---|
| 1 | Full absorption atau direct costing | Full absorption, agar HPP dan persediaan konsisten | Menentukan akun 1340 dan alokasi |
| 2 | Porsi produksi vs administrasi untuk sewa/listrik/air/internet | Tag per baris bill dengan `cost_center` | Menentukan nilai persediaan dan beban |
| 3 | App `finance/` terpisah atau di dalam `tenancy/` | App terpisah | Struktur migrasi dan dependensi |
| 4 | Tanggal cutover dan saldo awal | Data uji direset; tenant nyata mulai tanggal cutover | Menentukan saldo awal |
| 5 | Penyusutan mulai bulan perolehan atau bulan berikutnya | Bulan berikutnya, satu bulan penuh | Menentukan jadwal penyusutan |
| 6 | Pajak, payroll, dan kas/bank lanjutan | Di luar v1 | Menentukan ruang lingkup |
| 7 | Siapa yang boleh posting/tutup buku | Owner/admin/manager; operator hanya baca | Hak akses |
| 8 | COGS penjualan PR #7 | Tahan sampai fondasi finance disepakati | Urutan merge |

---

## 16. Referensi kode

Kode saat ini yang akan terhubung:

- `tenancy/models.py` — `ProductionOverheadPeriod`, `ProductionOverheadItem`,
  `BaglogInvoiceLine`, `BaglogLateCost`, `MaterialPurchase`, `ProductionMachine`.
- `tenancy/domain/overhead.py` — tutup overhead dan alokasi.
- `tenancy/domain/baglog_sales.py` — pesanan, invoice, pembayaran.
- `tenancy/domain/baglog_cogs.py` — snapshot HPP dan late cost (bila sudah ada).
- `tenancy/domain/material_stock.py` — mutasi dan nilai persediaan bahan.
- `tenancy/view_modules/` — halaman produksi, material, penjualan, laporan.
- `core/` — fungsi murni untuk validasi jurnal, pembulatan, dan penyusutan.

Target kode baru:

- `finance/` atau `tenancy/finance/` — model, service, view, template.
- `finance/api.py` — kontrak posting untuk modul sumber.
- `finance/domain/posting.py` — aturan jurnal per event.
- `finance/domain/reports.py` — buku besar, laba rugi, neraca.
- `core/accounting.py` — validasi double-entry dan jadwal penyusutan murni.

---

## 17. Ringkasan satu paragraf

Modul keuangan menjadi buku besar double-entry milik tenant. Modul material,
produksi, penjualan, dan HR mengirim event/dokumen sumber; finance memposting
jurnal yang seimbang. HPP per lot tetap dihitung di subledger biaya dan
dijembatani ke akun kontrol persediaan/WIP/COGS. Overhead produksi tidak lagi
diinput manual di halaman produksi; biaya masuk lewat finance, lalu periode
overhead hanya mengalokasikan pool ke lot. Semua laporan formal dibangun dari
jurnal posted, dan setiap subledger wajib direkonsiliasi dengan akun kontrolnya.