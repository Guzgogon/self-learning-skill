# Prosedur: menyisipkan katalog Markdown pustaka ke sebuah berkas

Padanan dari `scripts/catalog_insert.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas Skill asal; satu-satunya berkas yang ditulis adalah berkas tujuan (mis. README) bila blok katalognya berubah. Bentuk katalog dan cara membaca tiap barisnya ada di [library-catalog.md](library-catalog.md).

Tujuan: menaruh katalog pustaka Skill di antara dua penanda pada sebuah berkas dan mengganti blok lama bila sudah ada — atau membiarkan berkas sama sekali bila isinya sudah sama persis.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Berkas tujuan harus ada dan berupa berkas, bukan direktori; tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`, lalu berhenti.
3. Cari penanda di baris-baris berkas tujuan; baris dianggap penanda bila isinya persis sama setelah spasi tepi dibuang:
   - `<!-- katalog:mulai -->` harus ada tepat satu — tidak ada → `[GAGAL] penanda mulai tidak ditemukan: <!-- katalog:mulai -->`;
   - `<!-- katalog:selesai -->` harus ada tepat satu — tidak ada → `[GAGAL] penanda selesai tidak ditemukan: <!-- katalog:selesai -->`;
   - penanda yang sama lebih dari satu → `[GAGAL] penanda mulai lebih dari satu: ...` (atau selesai);
   - penanda selesai muncul sebelum penanda mulai → `[GAGAL] penanda selesai muncul sebelum penanda mulai`.
   Semua kegagalan penanda ini berhenti tanpa mengubah berkas tujuan; jangan menambah penanda yang hilang.
4. Susun katalog pustaka lewat [library-catalog.md](library-catalog.md) langkah 2 dan 4: tabel `| Nama | Deskripsi | Status | Klaim Sumber |` dengan pipa di dalam sel di-escape dan Status kosong ditulis `-`.
5. Bandingkan katalog baru dengan isi blok lama, yaitu semua baris di antara kedua penanda:
   - sama persis → sampaikan `Katalog sudah sama: <path>; berkas tidak diubah` dan berhenti tanpa menulis apa pun.
6. Ganti blok lama dengan katalog baru: baris penanda tetap di tempatnya, semua baris di antara keduanya diganti, dan bagian berkas sebelum penanda mulai serta sesudah penanda selesai tidak disentuh.
7. Laporkan `Katalog disisipkan: <path> (<N> Skill)` bila blok lama kosong, atau `Katalog diganti: <path> (<N> Skill)` bila blok lama berisi. Bila berkas tujuan tidak bisa ditulis → sampaikan `[GAGAL] gagal menulis <path>: <alasan>`.

## Bentuk laporan

Berkas tujuan sebelum dan sesudah:

```
# Proyek

Teks atas.
<!-- katalog:mulai -->
# Katalog Skill

| Nama | Deskripsi | Status | Klaim Sumber |
|---|---|---|---|
| baca-pdf | Mengekstrak teks dari PDF. | trial | 4 |
| kompres-pdf | Mengompres PDF ke ukuran kecil. | - | 0 |
<!-- katalog:selesai -->
## Bagian lain
```

Keluarannya:

```
Katalog disisipkan: README.md (2 Skill)
```

Bila dijalankan lagi tanpa perubahan pustaka:

```
Katalog sudah sama: README.md; berkas tidak diubah
```

## Batas

- Jangan menulis berkas tujuan bila penanda tidak sah atau katalog sama persis.
- Jangan mengubah berkas Skill asal maupun baris di luar kedua penanda; hanya blok di antara penanda yang ditulis ulang.
- Jangan menghapus, menggeser, atau menggandakan baris penanda.
- Jangan membuat penanda baru bila tidak ada; sampaikan kegagalannya.
- Jangan mengklaim katalog sudah disisipkan bila berkas tujuan gagal ditulis.
- Jangan mengarang nama, deskripsi, status, atau jumlah klaim; ambil dari isi `SKILL.md` yang benar-benar ada.
