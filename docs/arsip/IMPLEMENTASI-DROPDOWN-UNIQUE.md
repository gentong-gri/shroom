# Implementasi Dropdown Unique Filtering - MP Mushroom

## Tanggal Implementasi: 2026-11-08

## Ringkasan
Fitur ini mencegah pengguna memilih bahan baku (atau opsi lainnya) yang sama di dua dropdown berbeda di halaman yang sama. Ketika satu opsi dipilih, opsi tersebut **totalnya disembunyikan** dari dropdown lainnya di grup yang sama.

## Mengapa Fitur Ini Dibutuhkan
- Mencegah duplikasi pemilihan bahan baku di form Mixing/Logging
- Mencegah duplikasi pemilihan material di form Pembelian
- Mencegah duplikasi pemilihan material di form Resep
- Mencegah duplikasi pemilihan material di form Produksi Bibit F0/F1/F2
- Membersihkan UI karena opsi yang "disable tapi masih terlihat" menghilang

## File yang Dimodifikasi

### 1. `static/js/angka.js`
Menambah 3 fungsi global ke `window.Angka` dan memodifikasi `observeDynamicInputs`:

- **`window.Angka.initDropdownUnique(groupId, excludeElement)`**:
  - Mengambil semua nilai yang dipilih dari semua `<select data-unique-group="...">` di halaman
  - Memetakan `option.style.display = "none"` untuk opsi yang sudah dipilih
  - Memetakan `option.style.display = ""` untuk opsi yang belum dipilih
  - Opsi hanya disembunyikan via CSS, tetap ada di DOM (bisa muncul kembali kapan saja)

- **`window.Angka.destroyDropdownUnique(groupId)`**:
  - Mengembalikan semua opsi dengan `style.display = ""`
  - Digunakan saat modal ditutup/dibuka untuk mereset state

- **`window.Angka.initDropdownUniqueDynamic(root)`**:
  - Fungsi untuk element dinamis yang ditambah ke DOM
  - Terintegrasi ke `observeDynamicInputs` sehingga bekerja ketika user klik "+ Tambah bahan" di form mixing

- **`observeDynamicInputs`**:
  - Sudah dimodifikasi untuk memanggil `initDropdownUniqueDynamic(node)` setiap kali node baru ditambah ke DOM

### 2. `static/js/app.js`
Menambah inisialisasi dropdown unique saat modal dibuka:

```javascript
// Setelah window.mpAngka.scan(content), ditambahkan:
if (window.Angka && typeof window.Angka.initDropdownUniqueDynamic === "function") {
  window.Angka.initDropdownUniqueDynamic(content);
}
```

Menumpuk setelah `window.mpAngka.scan(content)` di function `open(templateId)` untuk memastikan dropdown unique bekerja setelah modal dibuka dan konten dinamis dimuat.

### 3. Template HTML - Menambahkan `data-unique-group`
Setiap `<select>` yang memiliki relasi "tidak boleh duplikat" diberi atribut `data-unique-group`:

| Template | Grup Dropdown | Halaman |
|----------|---------------|---------|
| `templates/partials/forms/lot_mixing.html` | `lot_material` | Modal Mixing/Logging di halaman Lot produksi |
| `templates/settings_recipes.html` | `resep_material` | Form Resep |
| `templates/purchases.html` | `pembelian_material` | Form Pembelian |
| `templates/seeds.html` | `bibit_material` | Form Produksi Bibit F0/F1/F2 |

### 4. `templates/base.html`
Menambah script inisialisasi otomatis saat DOM ready:

```html
<script>
  document.addEventListener('DOMContentLoaded', function() {
    const groups = document.querySelectorAll('[data-unique-group]');
    groups.forEach(element => {
      const groupId = element.getAttribute('data-unique-group');
      window.Angka.initDropdownUnique(groupId);
    });
  });
</script>
```

## Cara Kerja

### 1. Inisialisasi Awal
Setelah halaman dimuat, script di `base.html` menemukan semua elemen `[data-unique-group]` dan memanggil `window.Angka.initDropdownUnique(groupId)` untuk setiap grup.

### 2. Saat User Memilih Opsi
- User memilih "Serbuk Kayu" di dropdown pertama
- Fungsi `initDropdownUnique` menjalankan `option.style.display = "none"` untuk opsi "Serbuk Kayu"
- "Serbuk Kayu" **totalnya menghilang** dari dropdown kedua dan seterusnya di grup yang sama
- User tidak bisa memilih bahan yang sama dua kalanya

### 3. Saat User Klik "+ Tambah Bahan" (Form Dinamis)
- Alpine.js menambah `<select>` baru ke DOM
- MutationObserver di `angka.js` mendeteksi node baru
- `initDropdownUniqueDynamic(node)` langsung menerapkan filtering ke row baru
- Fitur unique bekerja pada row baru sama seperti row awal

### 4. Saat Modal Ditutup dan Dibuka Kembali
- `destroyDropdownUnique(groupId)` menjalankan `option.style.display = ""` untuk semua opsi
- Semua pilihan muncul kembali seperti semula
- Ini memungkinkan modal "tambah" baru memiliki semua opsi aktif
- Untuk modal "ubah", state bisa diatur ulang sesuai kebutuhan

### 5. Validasi Server
- Selalu ada validasi Django `clean_method` sebagai safety net
- Meskipun client-side filtering menghilangkan opsi, server tetap memastikan tidak ada duplikasi

## Contoh Penggunaan

### HTML di `partials/forms/lot_mixing.html`:
```html
<select
  name="material_id"
  x-model="row.id"
  required
  class="col-span-5 rounded-lg border border-slate-700 bg-night-950 p-2 text-slate-100"
  data-unique-group="lot_material"
>
  <option value="">Pilih bahan</option>
  <template x-for="m in materials" :key="m.id">
    <option :value="m.id" :selected="String(m.id) === String(row.id)">
      {{ m.name }} (stok {{ m.stock_qty }} {{ m.unit }})
    </option>
  </template>
</select>
```

### Saat Bekerja
1. User memilih "Serbuk Gergaji" di baris bahan pertama
2. "Serbuk Gergaji" menghilang total dari dropdown baris bahan kedua
3. User harus memilih bahan lain di baris kedua (mis. "Bekatul")
4. Jika user klik "+ Tambah bahan", row ketiga juga akan memiliki filtering unik

## Catatan Penting

1. **Hanya area setelah login**: Aturan ini hanya berlaku untuk halaman setelah login (area operasional), bukan halaman publik (landing, login, pendaftaran).

2. **Opsi tersimpan di DOM**: Hanya disembunyikan via `style.display`, tidak dihapus total. Ini memungkinkan opsi muncul kembali kapan saja (seperti saat modal ditutup/buka).

3. **Tidak ada `aria-grabbed` tracking**: Implementasi lebih bersih karena hanya menggunakan `style.display` toggle.

4. **HTMX/Alpine compatible**: Fitur bekerja dengan baik karena terintegrasi dengan MutationObserver yang sudah ada untuk element dinamis.

5. **Validasi server tetap**: Selalu ada Django form validation sebagai safety net meski client-side sudah mencegah duplikasi.

## Checklist Penerimaan (disarankan untuk dokumentasi)

```markdown
- [ ] Setiap form dengan dropdown yang mencegah duplikasi memakai atribut `data-unique-group`
- [ ] Dropdown unik diinisialisasi melalui `window.Angka.initDropdownUnique()` saat DOM ready
- [ ] Saat modal dibuka, `window.Angka.initDropdownUniqueDynamic()` dipanggil untuk konten dinamis
- [ ] Saat modal ditutup, `window.Angka.destroyDropdownUnique()` dipanggil untuk menampilkan kembali semua opsi
- [ ] Validasi server (Django form `clean_method`) juga memeriksa duplikasi sebagai safety net
- [ ] Tes browser: pilih opsi di dropdown pertama, pastikan opsi tersebut total hilang dari dropdown kedua
- [ ] Tes browser: klik "+ Tambah bahan", pastikan row baru punya filtering unik yang bekerja
- [ ] Tes browser: tutup dan buka modal, pastikan opsi muncul kembali untuk modal "tambah" baru
- [ ] Tes HTMX/Alpine: setelah konten dinamis dimuat, dropdown unique tetap bekerja dengan benar
```

## Hubungan dengan Dokumentasi Lain
- **ATURAN-UI-GLOBAL.md**: Fitur ini sesuai dengan prinsip "Semua input angka memakai mekanisme global" dan dapat diperluas menjadi bagian dari checklist penerimaan fitur
- **RENCANA.md**: Tidak mengganggu roadmap M0-M10, justru membantu melengkapi fitur produksi yang sudah ada
- **KEPUTUSAN-2026-11-04.md**: Tidak bertentangan dengan keputusan pemilik tentang stack teknologi dan UI pattern