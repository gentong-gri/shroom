# Rancangan M3 — Bahan, resep, dan overhead

Status: rancangan dan catatan implementasi bertahap. Mengikuti keputusan
pemilik di `CLAUDE.md` dan `docs/KEPUTUSAN-2026-11-03.md`.

## Tujuan

M3 mengganti stok bahan langsung menjadi ledger, memberi cara input bahan yang
cepat melalui resep, membuat overhead mesin terukur dan dapat direkonsiliasi,
serta mengalokasikan overhead umum bulanan ke lot mixing tanpa mengubah
perhitungan historis secara diam-diam.

M3 dikerjakan sebagai PR kecil. Urutan implementasi: M3.1 ledger + pembelian,
M3.2 resep, M3.3 mesin dan tarif, M3.4 overhead umum dan tutup bulan, M3.5
rekonsiliasi energi dan penyusutan mesin, serta impor Excel stok awal (T4).

## Status implementasi — 2026-11-04

Pada branch `docs/rencana-platform-modular`, fondasi backend M3.1 sudah
ditambahkan:

- `MaterialMovement` menjadi sumber saldo dan nilai stok. Migrasi 0006
  memindahkan saldo lama sebagai mutasi `opening`, lalu menghapus
  `Material.stock_qty`; migrasi dapat dibalik dengan memulihkan saldo kuantitas.
- Saldo dan rata-rata bergerak dihitung dengan `Decimal` di Python, bukan
  agregasi database. Konsumsi Mixing mengunci baris bahan, memvalidasi saldo,
  menyimpan biaya rata-rata ke `LotMaterial`, dan menambahkan mutasi konsumsi
  dalam transaksi yang sama.
- Model pemasok dan pembelian serta `post_purchase()` tersedia. Posting
  mengunci pembelian/baris/bahan, menambah ledger, memperbarui cache harga,
  dan menolak posting ganda.
- `adjust_material_stock()` tersedia untuk koreksi masuk/keluar dengan alasan
  wajib; koreksi keluar dinilai pada rata-rata berjalan dan tidak boleh membuat
  saldo negatif.
- Tes mencakup migrasi saldo awal, hitungan moving average, konsumsi,
  penyesuaian stok, idempotensi posting, validasi append-only, dan isolasi
  tenant.

UI pembelian sudah tersedia di `/purchases/`: draft, baris pembelian, posting,
dan tampilan saldo memakai modal/toast serta preset angka global. Rekonsiliasi
pembelian lanjutan tetap menjadi pekerjaan M3.1 berikutnya.

## Status M3.2 — 2026-11-04

Fondasi backend resep berversi sudah ditambahkan pada branch ini:

- `Recipe`, `RecipeVersion`, dan `RecipeLine` memisahkan identitas resep,
  versi bertanggal, serta takaran bahan per baglog. Nomor versi unik per resep.
- Lot dapat menyimpan FK versi resep yang dipakai. Setelah dipakai, versi,
  baris resep, dan tautan versi pada lot tidak dapat diubah; lot tetap menyimpan
  kuantitas dan harga aktual di `LotMaterial`.
- `create_recipe_version()` mengunci resep saat menentukan nomor versi,
  memvalidasi bahan tenant, dan menyimpan semua baris dalam satu transaksi.
  `recipe_suggestions()` memilih versi efektif untuk tanggal produksi.
- `core.recipes.scale_recipe()` menskalakan takaran `Decimal` dengan tes hitung
  tangan.

UI M3.2 ditambahkan pada 2026-11-08:

- Halaman `/settings/recipes/` menampilkan daftar resep, versi yang berlaku,
  riwayat versi, serta modal tambah resep dan modal versi baru. Hanya admin
  tenant yang dapat mengakses.
- Takaran bahan per baglog memakai preset angka global `takaran` (maksimal 6
  desimal, format Indonesia). Parameter `material_id`/`material_qty` divalidasi
  ulang di server; angka ambigu seperti `12.5` ditolak.
- Form Mixing memiliki pemilih resep opsional. Tombol "Isi dari resep"
  menskalakan takaran per baglog dengan jumlah baglog hasil, lalu pengguna tetap
  dapat menyesuaikan pemakaian aktual sebelum menyimpan.
- Versi resep yang dipakai disimpan pada `Lot.recipe_version`. Pencarian versi
  dibatasi tenant aktif sehingga versi milik tenant lain menghasilkan 404.
- Pratinjau klien membulatkan usulan ke 3 desimal mengikuti kolom
  `LotMaterial.qty`; server tetap menghitung dan memvalidasi pemakaian aktual.

Tidak ada perubahan skema pada tahap UI ini (`makemigrations --check` bersih).

## Status M3.3 — mesin, tarif, dan pemakaian

UI M3.3 ditambahkan pada 2026-11-08:

- Halaman `/settings/machines/` menampilkan master mesin dan riwayat tarif
  energi. Admin tenant dapat menambah/mengubah mesin dan menambah tarif baru
  melalui modal global.
- Form mesin memakai preset global `takaran` (konsumsi/jam), `qty` (kapasitas),
  `rupiah` (harga perolehan/nilai sisa), dan `int` (umur ekonomis). Form tarif
  memakai preset baru `tarif` (maksimal 4 desimal).
- Nama mesin dan kombinasi jenis energi/satuan/tanggal tarif divalidasi agar
  tidak duplikat. Nilai sisa tidak boleh melebihi harga perolehan; mesin yang
  disusutkan wajib memiliki tanggal mulai dan umur ekonomis.
- Detail lot memiliki modal "Catat pemakaian mesin". Halaman
  `/machines/usage/` menyediakan pencatatan pemakaian umum dengan lot opsional
  dan riwayat pemakaian terbaru. Durasi wajib diisi; konsumsi aktual opsional
  dan menggantikan estimasi konsumsi per jam. Tarif yang dipakai disalin sebagai
  snapshot ke `MachineUsage`.
- Untuk proses Mixing, biaya pemakaian langsung menambah overhead mesin dan HPP
  lot. Proses lain tetap tercatat sebagai riwayat mesin tanpa mengubah HPP lot.
- Tarif yang belum berlaku pada tanggal pakai ditolak dengan pesan yang jelas.
  Mesin, tarif, lot, dan pemakaian dibatasi tenant aktif.

Tidak ada perubahan skema pada tahap UI ini.

## Status M3.4 — overhead umum dan tutup bulan

UI M3.4 ditambahkan pada 2026-11-08:

- Halaman `/settings/overhead/` menampilkan periode berjalan (bulan ini) dan
  riwayat periode. Halaman `/settings/overhead/<tahun>/<bulan>/` menampilkan
  rincian satu periode. Hanya admin tenant yang dapat mengakses.
- Rincian biaya (kategori, catatan, nilai) ditambahkan melalui modal global
  dengan preset `rupiah`. Baris duplikat pada periode yang sama ditolak. Baris
  hanya dapat dihapus selama periode masih sementara.
- Tombol "Terapkan tarif sementara" memakai tarif final bulan sebelumnya bila
  tersedia. Bila belum ada, admin wajib mengisi tarif awal (preset `tarif`).
- Tombol "Tutup bulan" menghitung total biaya, mencatat snapshot penyusutan
  mesin, dan menghitung tarif final. Proses idempoten: menutup ulang tidak
  menggandakan biaya lot. Periode tanpa baglog mixing ditolak dengan pesan
  yang jelas.
- Halaman periode menampilkan rincian biaya, snapshot penyusutan mesin, dan
  alokasi per lot beserta status sementara/final.
- Periode final terkunci: rincian tidak dapat ditambah atau dihapus. Mesin,
  periode, baris, dan alokasi dibatasi tenant aktif sehingga data tenant lain
  menghasilkan 404 atau tidak tampil.
- Tidak ada preset angka baru; form memakai preset `rupiah` dan `tarif` yang
  sudah ada.

Tidak ada perubahan skema pada tahap UI ini.

## Status M3.5 — rekonsiliasi energi dan penyusutan mesin

Fondasi backend M3.5 ditambahkan pada branch `feat/m3-energy-reconciliation-depreciation`
dan diajukan sebagai PR draft di atas M3.4:

- Tagihan energi menyimpan jenis energi, satuan, rentang tanggal, kuantitas,
  nilai aktual, dan referensi. Tagihan yang telah direkonsiliasi terkunci.
- `reconcile_energy_bill()` membandingkan tagihan dengan snapshot
  `MachineUsage` yang cocok. Selisih nilai dialokasikan proporsional terhadap
  kuantitas konsumsi; sisa pembulatan diberikan ke pemakaian terakhir agar
  jumlah penyesuaian tepat sama dengan selisih tagihan.
- Snapshot `MachineUsage` tidak diubah. Selisih dicatat sebagai
  `MachineUsageAdjustment` append-only. Untuk pemakaian proses Mixing yang
  terhubung ke lot, penyesuaian biaya memperbarui HPP lot dalam transaksi yang
  sama. Satu catatan pemakaian hanya boleh direkonsiliasi satu kali.
- Master mesin menampung harga perolehan, nilai sisa, umur ekonomis dalam bulan,
  dan tanggal mulai digunakan. Penyusutan memakai metode garis lurus:
  (harga perolehan − nilai sisa) / umur ekonomis.
- Penyusutan bulan pertama dihitung prorata harian, termasuk tanggal mulai
  digunakan. Snapshot penyusutan per mesin/periode dibuat saat tutup bulan dan
  masuk sebagai baris overhead umum. Snapshot historis tidak berubah bila
  master mesin kemudian diperbarui.

UI M3.5 ditambahkan pada 2026-11-08:

- Halaman `/machines/energy/` menampilkan seluruh tagihan energi beserta
  periode, jenis energi, kuantitas, nilai tagihan, referensi, dan status
  draft/direkonsiliasi. Hanya admin tenant yang dapat mengakses.
- Modal "Tagihan baru" memakai preset global `takaran` untuk kuantitas dan
  `rupiah` untuk nilai tagihan. Tagihan disimpan sebagai draft; kombinasi jenis
  energi, satuan, dan rentang tanggal yang sama ditolak agar tidak duplikat.
- Tombol "Rekonsiliasi" menjalankan `reconcile_energy_bill()` dan menampilkan
  ringkasan estimasi kuantitas/biaya, selisih kuantitas/biaya, serta rincian
  penyesuaian per catatan pemakaian (tanggal, mesin, proses, konsumsi, biaya
  awal, dan delta).
- Tagihan draft dapat dihapus. Tagihan yang sudah direkonsiliasi terkunci:
  aksi hapus ditolak dan halaman menampilkan status "Terkunci".
- Rekonsiliasi ulang bersifat idempoten: mengembalikan snapshot yang sudah ada
  tanpa membuat penyesuaian baru atau menggandakan HPP lot.
- Detail lot menampilkan penyesuaian biaya per catatan pemakaian mesin di
  samping biaya awalnya, sehingga dampak rekonsiliasi terhadap HPP terlihat.
- Data tagihan, rekonsiliasi, penyesuaian, dan pemakaian dibatasi tenant aktif;
  akses lintas tenant menghasilkan 404 atau tidak tampil.
- Tidak ada preset angka baru pada tahap UI ini.

Tidak ada perubahan skema pada tahap UI ini (`makemigrations --check` bersih).

Berkas utama tahap UI M3.5:

- `produksi/forms.py` — `EnergyBillForm` dengan preset global.
- `produksi/views.py` — halaman tagihan, rekonsiliasi, hapus draft, dan
  penyesuaian pemakaian pada detail lot.
- `produksi/urls.py` — rute `/machines/energy/`, rekonsiliasi, dan hapus.
- `templates/energy_bills.html` — daftar tagihan, modal draft, ringkasan
  rekonsiliasi, dan aksi terkunci.
- `templates/lot_detail.html` — delta penyesuaian per pemakaian mesin.
- `templates/partials/nav_auth.html` — menu "Tagihan energi".
- `produksi/test_energy_ui.py` — 12 tes UI dan isolasi tenant.

Keputusan operasional M3.5: tagihan aktual direkonsiliasi terhadap total
pemakaian tercatat untuk jenis energi/satuan dan rentang tanggal yang sama.
Selisih biaya dibagi menurut proporsi kuantitas pemakaian, bukan proporsi
estimasi rupiah, sehingga selisih nol maupun negatif tetap dapat ditelusuri
per catatan pemakaian. Penyusutan dihitung per hari kalender pada bulan
pertama; bulan berikutnya memakai satu bulan penuh selama aset telah
digunakan sejak hari pertama periode.

## Status tambahan — impor Excel stok awal (T4)

Diimplementasikan pada 2026-11-08:

- `Material` mendapat field `material_type` (Jenis) dan `min_stock` (Minimal
  Stok, 3 desimal, tidak boleh negatif). Migrasi `0015` menambahkan kedua field
  dan constraint `material_min_stock_nonnegative`.
- Halaman `/materials/` menampilkan jenis, minimal stok, dan penanda "di bawah
  minimal" bila saldo tersedia kurang dari minimal stok. Form tambah bahan
  menyimpan kedua field baru.
- `/materials/import/template/` mengunduh template `.xlsx` berisi kolom
  **Nama Material, Jenis, Satuan, Minimal Stok, Harga, Jumlah Awal** dan lembar
  petunjuk.
- `/materials/import/preview/` menerima `.xlsx` atau `.csv`, lalu menampilkan
  pratinjau dua langkah: baris valid dan baris bermasalah beserta alasan per
  baris. Header wajib lengkap; minimal satu baris data; maksimal 5 MB dan 1.000
  baris.
- `/materials/import/confirm/` menyimpan semua baris dalam satu
  `transaction.atomic()` (semua atau tidak sama sekali). Saldo awal dicatat
  sebagai `MaterialMovement` berjenis `opening`, bukan mengisi stok langsung.
- Nama yang sudah ada ditandai di pratinjau dan dapat dipilih **Lewati** atau
  **Perbarui**. Perbarui mengubah jenis/satuan/minimal stok dan tetap mencatat
  Jumlah Awal sebagai mutasi saldo awal; harga rata-rata dihitung ulang dari
  ledger.
- Angka teks memakai kontrak `core/angka.py` (format Indonesia). Sel numerik
  Excel dikonversi ke `Decimal` dari representasi desimalnya, bukan aritmetika
  float. Satuan divalidasi terhadap daftar resmi di `produksi/units.py`.
- Isolasi tenant tetap berlaku: nama bahan tenant lain tidak dianggap duplikat
  dan tidak dapat diubah.
- Dependensi `openpyxl>=3.1,<4` ditambahkan ke `requirements.txt`. Tidak ada
  preset angka baru.
- Tes: `produksi/test_material_import.py` (18 tes).

## Keputusan domain yang sudah mengikat

1. Setiap mutasi stok adalah catatan append-only; saldo tidak boleh diubah
   langsung sebagai sumber kebenaran.
2. Harga pokok bahan menggunakan rata-rata tertimbang bergerak (moving
   weighted average). Saat bahan keluar untuk mixing, harga rata-rata pada saat
   transaksi disalin ke `LotMaterial.unit_price` sebagai snapshot historis.
3. Koreksi stok dilakukan dengan mutasi penyesuaian yang memiliki alasan, bukan
   mengedit/menghapus transaksi lama.
4. Resep memiliki versi. Versi yang pernah dipakai lot tidak diedit; perubahan
   menghasilkan versi baru. Lot lama tetap menyimpan kuantitas dan harga
   bahan aktualnya.
5. Tarif mesin standar dapat ditimpa pada proses tertentu; transaksi menyimpan
   snapshot tarif/biaya aktual yang dipakai.
6. Overhead umum rutin termasuk upah rutin masuk ke biaya bulanan. Upah borongan
   yang dapat ditelusuri ke satu lot/proses menjadi biaya langsung.
7. Overhead umum dialokasikan ke jumlah baglog hasil mixing pada bulan
   produksi. Tarif sementara memakai tarif final bulan sebelumnya; setelah
   tutup bulan, tarif bulan berjalan menggantikan tarif sementara.
8. Biaya lama tidak dihapus. True-up mengubah komponen overhead umum yang
   dialokasikan, bukan menambahkan biaya yang sama untuk kedua kalinya.
9. Rekonsiliasi energi menambahkan penyesuaian append-only; snapshot pemakaian
   mesin awal tidak ditimpa. Penyusutan mesin menggunakan metode garis lurus
   dan masuk ke overhead bulan saat aset telah digunakan.

## Model data yang dituju

Nama di bawah adalah rancangan; finalisasi field dilakukan bersama migrasi
pertama setelah tes layanan disepakati.

### Persediaan dan pembelian

- `Material`: master bahan, satuan, status aktif. Harga terakhir/rata-rata
  hanya cache tampilan bila diperlukan; bukan sumber saldo.
- `Supplier`: kontak pemasok tenant.
- `MaterialPurchase`: header pembelian (tanggal, nomor, pemasok, catatan,
  status posted/void).
- `MaterialPurchaseLine`: bahan, kuantitas, harga satuan, nilai baris.
- `MaterialMovement`: tenant, bahan, tanggal, jenis (opening, purchase,
  consumption, adjustment_in, adjustment_out, reversal), kuantitas bertanda,
  harga satuan snapshot, nilai, referensi pembelian/lot, catatan, pembuat.
- Saldo kuantitas = jumlah delta mutasi. Nilai persediaan = jumlah nilai
  mutasi. Harga rata-rata berjalan = nilai persediaan / saldo kuantitas.
  Perhitungan dilakukan di Python dengan `Decimal`, bukan `Sum()` database.

Pembelian yang diposting membuat satu mutasi masuk per baris. Mixing membuat
mutasi keluar dan `LotMaterial` dengan harga rata-rata yang berlaku saat itu.
Transaksi posting/consumption memakai `transaction.atomic()` dan mengunci
baris bahan yang akan berubah. Bila stok tidak cukup, seluruh transaksi batal.

Saldo awal dari `Material.stock_qty` lama dipindahkan oleh migrasi data menjadi
mutasi `opening` menggunakan harga satuan yang tersedia. Setelah migrasi,
kolom stok langsung dihapus dari model; jangan ada dua sumber kebenaran.

### Resep

- `Recipe`: identitas resep (nama, jenis jamur opsional, aktif).
- `RecipeVersion`: nomor versi, tanggal berlaku, status, catatan; unik per
  resep dan nomor versi.
- `RecipeLine`: versi resep, bahan, kuantitas per target baglog (atau basis
  produksi yang eksplisit).

Versi yang telah direferensikan lot tidak boleh diubah. Saat Mixing memilih
resep, sistem menghitung kebutuhan bahan dari target produksi dan menampilkan
angka usulan. Pengguna tetap dapat menyesuaikan pemakaian aktual; lot menyimpan
baris aktual, bukan hanya salinan resep.

### Mesin dan overhead mesin

- `Machine`: nama, jenis energi (listrik/BBM/lainnya), satuan konsumsi,
  konsumsi per jam, kapasitas/parameter default, aktif.
- `MachineRate`: tarif energi per satuan (mis. Rp/kWh atau Rp/liter), tanggal
  berlaku, dan catatan sumber tarif.
- `MachineUsage`: mesin, lot/proses, durasi atau konsumsi aktual, snapshot
  tarif, total biaya, biaya per baglog.
- `MachineEnergyBill` dan `MachineEnergyReconciliation`: tagihan aktual,
  kuantitas/biaya tercatat, dan selisih per periode.
- `MachineUsageAdjustment`: alokasi selisih ke pemakaian mesin tanpa mengubah
  snapshot transaksi awal.
- Master `Machine` juga menyimpan harga perolehan, nilai sisa, umur ekonomis
  dalam bulan, dan tanggal mulai digunakan.

Listrik dihitung sebagai kW × jam × tarif/kWh. BBM dihitung sebagai
liter/jam × jam × harga/liter. Tarif/angka aktual yang dipakai disalin ke
transaksi sehingga perubahan master tarif tidak mengubah lot historis.
Nilai hasilnya masuk ke biaya mixing dan dapat direkonsiliasi terhadap tagihan.

### Overhead umum dan tutup bulan

- `GeneralOverheadMonth`: periode tahun/bulan, total biaya, jumlah baglog
  produksi, tarif per baglog, status provisional/final, tanggal tutup, pembuat.
- `GeneralOverheadLine`: kategori dan nilai biaya bulanan, misalnya sewa,
  penyusutan, listrik non-mesin, upah rutin, serta catatan.
- `LotOverheadAllocation`: lot mixing, periode, tarif, jumlah baglog dasar,
  nilai alokasi, status provisional/final.
- `MachineDepreciation`: snapshot penyusutan per mesin dan periode; nilainya
  otomatis ditambahkan sebagai `GeneralOverheadLine` saat tutup bulan.

Tarif provisional bulan berjalan mengambil tarif final bulan sebelumnya.
Bila belum ada bulan sebelumnya, jangan membuat angka nol seolah-olah final:
tandai tarif belum tersedia dan minta tarif awal dari pemilik/admin tenant.
Pada tutup bulan, jumlahkan biaya bulan itu dan jumlah baglog hasil mixing bulan
itu, hitung tarif final, lalu hitung ulang alokasi untuk lot bulan tersebut
menggunakan `core.hpp.true_up`. Tutup bulan harus idempotent dan transaksional.
Periode final tidak boleh diedit diam-diam; koreksi dilakukan dengan proses
reopen/reversal yang tercatat.

## Layanan aplikasi

Layanan di `produksi/services/` hanya mengorkestrasi ORM, tenant, transaksi,
dan `core/`; rumus uang tetap berada di `core/`.

- `post_purchase(purchase_id)`: validasi pemasok/baris/tenant, lock bahan,
  buat mutasi masuk, ubah status menjadi posted.
- `adjust_material_stock(...)`: buat mutasi penyesuaian beralasan.
- `consume_materials_for_mixing(...)`: lock bahan berurutan berdasarkan PK,
  cek saldo, hitung moving average di Python, buat mutasi keluar dan snapshot
  `LotMaterial` dalam transaksi yang sama.
- `create_recipe_version(...)`: buat versi baru; versi yang sudah dipakai
  tidak dapat diedit.
- `calculate_machine_cost(...)`: panggil helper `core.hpp.energy_cost` atau
  `fuel_cost`, simpan snapshot pemakaian.
- `apply_provisional_overhead(month)` dan `close_overhead_month(month)`:
  buat alokasi sementara/final dan true-up secara idempotent; tutup bulan juga
  membuat snapshot penyusutan mesin.
- `reconcile_energy_bill(bill_id)`: cocokkan tagihan aktual dengan pemakaian,
  catat penyesuaian append-only, dan perbarui HPP lot Mixing terkait.

Tidak boleh ada perubahan saldo lewat `QuerySet.update()`, `bulk_create()`,
atau manager yang melewati isolasi tenant. Setiap view baru harus memiliki tes
lintas tenant.

## Aturan presisi dan pembulatan

- Semua kuantitas biaya dan uang dihitung dengan `Decimal`.
- Jangan membulatkan harga rata-rata per unit sebelum perkalian; simpan
  presisi internal yang cukup, lalu bulatkan nilai tampilan sesuai aturan uang.
- Pembulatan rupiah menggunakan `ROUND_HALF_UP` di batas yang ditetapkan
  `core/`; jangan membiarkan database SQLite mengagregasi nilai Decimal.
- Nilai biaya pada `LotMaterial` dan `MachineUsage` adalah snapshot, bukan
  lookup dinamis ke harga master terkini.

## Tes penerimaan wajib

1. Pembelian 10 kg @ Rp2.000 dan 10 kg @ Rp3.000 menghasilkan saldo 20 kg,
   nilai Rp50.000, rata-rata Rp2.500/kg.
2. Konsumsi 4 kg pada rata-rata Rp2.500 menghasilkan biaya bahan Rp10.000;
   saldo sesudahnya 16 kg dengan nilai Rp40.000.
3. Pembelian/consumption yang gagal tidak meninggalkan mutasi parsial.
4. Dua transaksi bersamaan tidak dapat mengonsumsi stok yang sama dua kali;
   lock dilakukan pada bahan dalam urutan PK yang konsisten.
5. Tenant B tidak dapat membaca, mem-posting, atau mengubah pembelian, bahan,
   resep, atau overhead tenant A.
6. Resep versi 1 yang dipakai lot tetap tidak berubah setelah versi 2 dibuat.
7. Tarif mesin listrik dan BBM cocok dengan hitungan manual; snapshot lama tidak
   berubah setelah tarif master diganti.
8. Tarif provisional bulan ini sama dengan tarif final bulan sebelumnya.
9. Tutup bulan mengganti tarif provisional menjadi tarif final tanpa
   menggandakan biaya; menjalankan close dua kali memberi hasil yang sama.
10. Tes seluruh rumus memakai contoh angka yang dapat dihitung tangan.
11. Tagihan energi Rp36.000 dibanding pemakaian 10 kWh + 20 kWh dengan biaya
    Rp30.000 menghasilkan selisih Rp6.000; alokasi berbobot konsumsi menjadi
    Rp2.000 dan Rp4.000 tanpa mengubah snapshot biaya awal.
12. Mesin Rp1.200.000, nilai sisa Rp120.000, umur 12 bulan menghasilkan
    penyusutan Rp90.000/bulan; mulai digunakan tanggal 16 pada bulan 30 hari
    menghasilkan prorata Rp45.000 pada bulan pertama.

## Batas lingkup

- Tidak membangun payroll, absensi, fingerprint, akuntansi umum, atau modul aset
  penuh.
- Tidak membuat UI produksi lengkap sebelum M0 format angka tervalidasi.
- Tidak memigrasikan ke PostgreSQL pada M3.
- Impor CSV saldo awal dapat menjadi PR opsional setelah ledger stabil.

## Pertanyaan operasional yang perlu data nyata, bukan penghalang rancangan

- Satuan pembelian bahan dan konversi satuan (mis. karung ke kg) per bahan.
- Tarif listrik/BBM aktual dan cara pemilik mencatat jam mesin.
- Apakah bulan pertama tenant diberi tarif overhead awal manual, atau lot
  ditandai belum memiliki alokasi sampai periode pertama ditutup.

Default aman: satuan stok mengikuti satuan dasar bahan; konversi pembelian
dilakukan eksplisit sebelum posting; tarif mesin bisa diisi manual bila
pengukuran aktual belum tersedia; bulan pertama memerlukan tarif awal yang
dimasukkan pemilik atau status overhead belum dialokasikan.
