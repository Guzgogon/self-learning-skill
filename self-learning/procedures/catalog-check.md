# Prosedur: memeriksa blok katalog di sebuah berkas sudah mutakhir

Padanan dari `scripts/catalog_check.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas Skill dan berkas tujuan; tidak ada yang ditulis atau diubah. Cara menyusun katalog dan aturan penandanya ada di [library-catalog.md](library-catalog.md) dan [catalog-insert.md](catalog-insert.md).

Tujuan: membandingkan blok katalog di antara `<!-- katalog:mulai -->` dan `<!-- katalog:selesai -->` pada sebuah berkas (mis. README) dengan katalog yang dihasilkan dari direktori pustaka saat ini, lalu melaporkan Skill yang hilang, kelebihan, atau baris yang berbeda.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Berkas tujuan harus ada dan berupa berkas, bukan direktori; tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`, lalu berhenti.
3. Cari penanda di baris berkas tujuan dengan aturan [catalog-insert.md](catalog-insert.md) langkah 3: penanda mulai dan selesai harus ada masing-masing tepat satu dan selesai tidak boleh muncul lebih dulu. Penanda yang tidak sah → sampaikan `[GAGAL] penanda tidak sah di <path>: <alasan>` dan berhenti.
4. Susun katalog pustaka lewat [library-catalog.md](library-catalog.md) langkah 2 dan 4. Dari katalog itu dan dari blok lama, ambil baris tabel per Skill dengan kunci sel pertama (Nama): lewati baris header `Nama` dan baris pemisah, dan baca pipa ter-escape `\|` sebagai bagian sel, bukan pemisah kolom.
5. Bandingkan per Skill:
   - ada di katalog pustaka, tidak ada di blok → `hilang`;
   - ada di blok, tidak ada di katalog pustaka → `kelebihan`;
   - ada di keduanya, barisnya berbeda → `berbeda`.
6. Tampilkan per jenis yang ditemukan: `hilang: N` lalu `- <nama>`, `kelebihan: N` lalu `- <nama>`, dan `berbeda: N` lalu `- <nama>` dengan baris `katalog: ...` dan `pustaka: ...`. Bila tidak ada temuan, tulis `katalog sudah mutakhir`.
7. Akhiri dengan `Skill: N | hilang: X | kelebihan: Y | berbeda: Z`.

## Bentuk laporan

```
== Periksa katalog ~/README.md
   pustaka: ~/.claude/skills (2 Skill)
   katalog sudah mutakhir
   Skill: 2 | hilang: 0 | kelebihan: 0 | berbeda: 0
```

```
== Periksa katalog ~/README.md
   pustaka: ~/.claude/skills (2 Skill)
   hilang: 1
      - skill-baru
   kelebihan: 1
      - skill-lama
   berbeda: 1
      - baca-pdf
         katalog: | baca-pdf | Versi lama. | - | 0 |
         pustaka: | baca-pdf | Versi baru. | - | 0 |
   Skill: 2 | hilang: 1 | kelebihan: 1 | berbeda: 1
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pemeriksaan ini hanya membaca.
- Jangan menyebut katalog mutakhir bila masih ada Skill hilang, kelebihan, atau baris berbeda.
- Jangan membuat penanda baru bila tidak ada, dan jangan memeriksa blok bila penanda tidak sah; sampaikan kegagalannya.
- Jangan melaporkan Skill yang barisnya sama persis, dan jangan menyembunyikan baris yang berbeda.
- Jangan menganggap baris berbeda sebagai sama hanya karena nama Skill-nya sama.
