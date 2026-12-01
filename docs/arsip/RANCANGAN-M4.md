# Rancangan M4 — Produksi bibit F0/F1/F2

Status: fondasi backend dan UI operasional F0/F1/F2 sudah tersedia.
Alur inokulasi baglog belum memiliki layar sendiri.

## Catatan usulan perubahan — 2026-11-08 (belum diputuskan)

> Pemilik mengusulkan agar produksi bibit menjadi modul/alur operasional yang
terpisah dari produksi baglog. Form F2 saat ini terlalu sederhana karena
menganggap hasil dan reject diketahui langsung setelah produksi serta hanya
mencatat biaya media dan sterilisasi.

Alur produksi bibit yang perlu dirancang ulang:

1. Mixing media bibit.
2. Sterilisasi.
3. Penyimpanan/inkubasi selama kurang lebih 2–3 minggu.
4. Setelah inkubasi, pemeriksaan hasil dan pencatatan reject.
5. Pemisahan hasil menurut jenis jamur.
6. Bibit yang lolos pemeriksaan masuk ke stok lot siap digunakan untuk
   inokulasi baglog.

Modul ini perlu mendukung tenant yang memproduksi bibit sendiri maupun tenant
yang hanya membeli bibit. Pembelian tetap harus dapat dicatat dengan harga
pembelian dan masuk ke stok siap pakai. Rincian apakah pembelian mengikuti tahap
pemeriksaan atau langsung tersedia belum diputuskan.

Catatan ini adalah usulan untuk diskusi, bukan keputusan domain atau spesifikasi
implementasi final. Bagian aturan dan komponen di bawah masih menggambarkan
implementasi yang sudah ada; jangan memperluas atau mengganti alur produksi F2
berdasarkan catatan ini sebelum pemilik menyepakati rancangan lanjutannya.

Pertanyaan untuk diskusi:

- Apakah F0 dan F1 juga perlu mengikuti tahapan mixing, sterilisasi, dan
  inkubasi, atau pencatatannya tetap berbeda dari F2?
- Pada tahap mana satu hasil produksi dipisahkan menurut jenis jamur, dan
  apakah tiap jenis menjadi lot stok tersendiri?
- Apakah stok yang tersedia untuk inokulasi hanya stok yang sudah lolos
  pemeriksaan setelah inkubasi?
- Bagaimana mencatat reject: jumlah total per jenis, alasan reject, dan/atau
  waktu pemeriksaan?
- Biaya apa yang harus masuk ke HPP bibit selain media dan sterilisasi, misalnya
  overhead mesin, tenaga kerja, atau bahan penunjang?
- Apakah pembelian bibit melewati pemeriksaan yang sama, atau menjadi stok siap
  pakai berdasarkan jumlah dan HPP pada nota pembelian?
- Batas modul terpisah: hanya UI/menu dan hak paket, atau model serta alur
  persediaan juga perlu dipisah dari mesin lot produksi baglog?

## Catatan navigasi dan klasifikasi bahan — 2026-11-08

Pemilik meminta modul bibit dipisah dalam grup sidebar **Produksi Bibit** dengan
menu yang direncanakan: **Mixing Bahan**, **Sterilisasi**, dan **Inokulasi**.
Saat ini yang tersedia hanya halaman lot/stok bibit F0/F1/F2. Ketiga proses
tersebut belum memiliki route dan alur bibit tersendiri; route Sterilisasi dan
Inokulasi yang sudah ada adalah untuk produksi baglog. Karena itu menu proses
ditampilkan nonaktif sampai implementasi bibit dirancang dan dibuat. Jangan
mengarahkannya ke halaman baglog.

### Keputusan: klasifikasi material dikelola tenant

- Setiap Material memiliki klasifikasi penggunaan yang **ditentukan sendiri
  oleh tenant**, bukan daftar global yang dipaksakan platform.
- Tenant dapat menetapkan bahan untuk produksi **bibit**, **baglog**, atau
  **keduanya**. Tenant juga dapat membuat kategori klasifikasi sesuai kebutuhan
  operasionalnya.
- Klasifikasi menjadi bagian dari template unduh stok awal Excel dan divalidasi
  saat impor. Nilai pada file harus dapat dipetakan ke klasifikasi yang berlaku
  untuk tenant tersebut; template/pratinjau perlu menjelaskan bila klasifikasi
  belum dikenal atau belum dibuat.
- Keputusan ini belum menentukan implementasi field, relasi data, nilai bawaan
  untuk Material lama, maupun aturan perubahan/penghapusan klasifikasi yang
  sudah dipakai. Rancang sebelum migrasi; jangan mengasumsikan klasifikasi bebas
  teks bila struktur master tenant diperlukan.

## Catatan penggunaan bahan per fase produksi — 2026-11-08 (perlu dirancang)

Pemilik meminta bahan dapat ditandai atau dibatasi menurut fase pemakaiannya.
Contoh penggunaan saat ini:

| Fase | Contoh bahan |
|---|---|
| Mixing baglog | Serbuk kayu, dedak, EM-4, molase, kapur, plastik baglog |
| Sterilisasi baglog | Gas LPG atau kayu bakar |
| Inokulasi baglog | Alkohol, spirtus, kertas koran, karet gelang, bibit F2, majun |

Contoh ini adalah catatan kebutuhan, bukan katalog baku dan belum menjadi
keputusan pembatasan input. Bahan yang sama mungkin dipakai di lebih dari satu
fase, sedangkan material tenant-defined juga perlu tetap bisa dipilih sesuai
proses kebun.

Hal yang perlu dirancang: apakah fase disimpan sebagai klasifikasi kedua yang
tenant-defined, relasi banyak-ke-banyak Material–fase, atau aturan lain; apakah
pembatasan hanya menyaring pilihan form atau juga divalidasi di service; dan
bagaimana mengakomodasi bahan dengan penggunaan lintas fase. Jangan mengubah
model, form, atau ledger penggunaan bahan per fase sebelum desain ini dibahas.

Catatan biaya tambahan: pada fase inokulasi, bahan berkategori **Penunjang**
dengan klasifikasi penggunaan **Bibit** menimbulkan biaya overhead bahan.
Perlakuan ini perlu dirancang agar biaya tercatat dan terbawa ke HPP bibit tanpa
dihitung ganda sebagai bahan langsung atau biaya media. Rumus alokasi, basis
alokasi antar jenis/lot, pencatatan pada ledger, serta hubungan dengan biaya
bahan penunjang inokulasi baglog yang sudah ada belum ditentukan. Catatan ini
belum menjadi aturan implementasi.

## Tujuan

Mencatat asal dan HPP bibit dari F0, F1, sampai F2, menjaga saldo botol
F1/F2 dengan ledger, lalu menghubungkan pemakaian F2 ke batch inokulasi
baglog agar biaya dan garis keturunan dapat ditelusuri.

## Aturan domain yang diterapkan

1. **F0 — pencatatan sumber.** F0 dicatat sebagai lot asal, tanpa saldo stok
   atau mutasi persediaan. Ini mengikuti keputusan "F0: catat saja".
2. **F1 — dibeli atau dibuat.** Lot F1 menyimpan tanggal, kuantitas, HPP per
   botol, pemasok/referensi pembelian bila dibeli, dan lot F0 induk bila dibuat.
   Default HPP F1 adalah Rp4.000/botol dan dapat ditimpa saat pencatatan.
3. **F2 — dibeli atau diproduksi.** Pembelian F2 dicatat sebagai lot dengan
   HPP pembelian aktual. F2 produksi harus berasal dari lot F1 dan menyimpan
   jumlah F1 terpakai, biaya media, biaya sterilisasi, hasil botol, dan reject.
4. **HPP F2.** Total biaya = (F1 terpakai × HPP F1) + biaya bahan media +
   biaya sterilisasi. HPP per botol selamat = total biaya / (hasil botol −
   reject). Biaya reject menjadi memo dan tidak ditambahkan dua kali.
5. **Saldo F1/F2.** Sumber kebenaran saldo adalah `SeedMovement`, bukan
   angka saldo yang diedit. Mutasi bersifat append-only; pemakaian F1 untuk
   produksi F2 dan pemakaian F2 saat inokulasi terjadi dalam transaksi.
6. **FIFO inokulasi.** Bila pengguna tidak memilih lot F2 secara eksplisit,
   layanan memilih lot F2 tertua yang masih memiliki saldo.
7. **Garis keturunan.** F1 produksi menyimpan induk F0; F2 produksi menyimpan
   induk F1; `InoculationBatch.seed_lot` menyimpan FK ke lot F2 yang dipakai.
   Kode dan HPP bibit tetap disimpan sebagai snapshot pada batch inokulasi.
8. **Isolasi tenant.** Lot, mutasi, run, dan pemakaian harus berada pada tenant
   yang sama. Semua biaya dihitung dengan `Decimal` di `core/` atau service.

## Komponen backend

- `core/seeds.py`: helper murni untuk HPP F1 standar dan costing F2.
- `SeedLot`: identitas lot bibit F0/F1/F2, sumber, kuantitas, biaya, dan
  referensi lot induk.
- `SeedMovement`: ledger stok F1/F2.
- `SeedProductionRun` dan `SeedProductionMaterial`: snapshot produksi F2
  beserta bahan media.
- `produksi/services/seeds.py`: pencatatan lot, saldo/FIFO, produksi F2,
  dan konsumsi F2 pada inokulasi.
- `produksi/services/seed_reports.py`: perbandingan HPP bibit produksi/beli
  dan tingkat kontaminasi baglog per lot bibit.
- Migrasi `0012` menambahkan model bibit dan FK lot bibit pada
  `InoculationBatch`.

## Komponen UI

- `produksi/seed_forms.py`: form F0, F1, pembelian F2, dan produksi F2 dengan
  `AngkaField`.
- `templates/seeds.html`: daftar lot bibit, saldo F1/F2, snapshot produksi F2,
  dan empat modal pencatatan.
- `templates/seed_detail.html`: identitas lot, mutasi ledger, garis keturunan,
  snapshot biaya produksi, dan pemakaian pada inokulasi.
- Rute `/seeds/`, `/seeds/f0/new/`, `/seeds/f1/new/`,
  `/seeds/f2/purchase/new/`, `/seeds/f2/production/new/`, dan `/seeds/<pk>/`.
- Menu **Bibit** pada grup Produksi untuk semua staf tenant.

## Batasan tahap ini

- UI belum mencakup pembuatan run inokulasi; layar inokulasi tetap menunggu
  milestone alur lot.
- Biaya sterilisasi F2 saat ini diterima sebagai nilai total eksplisit pada
  layanan produksi. Integrasi otomatis dengan pemakaian mesin perlu tahap
  lanjutan karena model pemakaian mesin M3 saat ini berelasi ke lot baglog.
- Layanan inokulasi menyambungkan lot F2 dan memperbarui HPP batch/lot yang
  sudah dibuat; orkestrasi penuh M1 untuk membuat seluruh run inokulasi tetap
  berada pada milestone alur lot.
- Laporan layanan untuk perbandingan HPP F2 produksi sendiri vs pembelian
  serta kontaminasi per lot bibit sudah tersedia; layar laporan belum dibuat.

## Tes penerimaan yang ditambahkan

- Tarif default dan tarif khusus F1.
- F0 hanya dicatat dan tidak memiliki mutasi stok.
- HPP F2 dari biaya F1, bahan, sterilisasi, dan jumlah botol selamat.
- Reject menaikkan HPP botol selamat tanpa menggandakan biaya.
- Pemakaian F1 dan bahan mengurangi ledger dalam transaksi produksi F2.
- FIFO memilih lot F2 tertua.
- Inokulasi menyimpan FK dan snapshot HPP serta mengurangi saldo F2 secara
  idempotent.
- Isolasi tenant untuk lot bibit.
- Laporan membandingkan HPP rata-rata per botol dan kontaminasi baglog per
  lot serta agregat sumber bibit (produksi sendiri vs pembelian).
- UI bibit: empat modal pencatatan, saldo dari ledger, detail mutasi, validasi
  angka Indonesia, isolasi tenant, dan akses staf non-admin.
