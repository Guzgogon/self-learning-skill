# Prosedur: memperbarui blok katalog di sebuah berkas bila tidak mutakhir

Padanan dari `scripts/catalog_update.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas Skill asal; satu-satunya berkas yang ditulis adalah berkas tujuan, dan hanya bila blok katalognya berubah. Aturan penanda ada di [catalog-insert.md](catalog-insert.md), dan aturan perbandingannya ada di [catalog-check.md](catalog-check.md).

Tujuan: memeriksa blok katalog di berkas tujuan lalu menulis ulang blok itu dengan katalog terbaru hanya bila ada Skill hilang, kelebihan, atau baris berbeda.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Berkas tujuan harus ada dan berupa berkas, bukan direktori; tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`, lalu berhenti.
3. Cari penanda di baris berkas tujuan dengan aturan [catalog-insert.md](catalog-insert.md) langkah 3. Penanda yang tidak sah → `[GAGAL] penanda tidak sah di <path>: <alasan>` dan berhenti tanpa mengubah berkas.
4. Bandingkan blok lama dengan katalog pustaka terbaru dengan aturan [catalog-check.md](catalog-check.md) langkah 4–5, lalu hitung Skill yang `hilang`, `kelebihan`, dan `berbeda`.
5. Bila tidak ada yang hilang, kelebihan, atau berbeda → tulis `katalog sudah mutakhir; berkas tidak disentuh` dan berhenti tanpa menulis apa pun.
6. Bila mode rencana (`--check`) → tulis `hilang: X | kelebihan: Y | berbeda: Z`, lalu `akan ditulis: <path>` dan `--check: tidak ada berkas yang ditulis`; jangan menulis berkas.
7. Selain mode rencana → ganti blok lama dengan katalog terbaru seperti [catalog-insert.md](catalog-insert.md) langkah 6: baris penanda tetap di tempatnya, bagian di luar penanda tidak disentuh, lalu tulis berkasnya dan laporkan `ditulis: <path>`. Bila gagal menulis → `[GAGAL] gagal menulis <path>: <alasan>`.

## Bentuk laporan

```
== Perbarui katalog ~/README.md
   pustaka: ~/.claude/skills (3 Skill)
   hilang: 1 | kelebihan: 1 | berbeda: 1
   ditulis: ~/README.md
```

Katalog sudah mutakhir:

```
== Perbarui katalog ~/README.md
   pustaka: ~/.claude/skills (3 Skill)
   katalog sudah mutakhir; berkas tidak disentuh
```

Mode rencana:

```
== Perbarui katalog ~/README.md
   pustaka: ~/.claude/skills (3 Skill)
   hilang: 1 | kelebihan: 1 | berbeda: 1
   akan ditulis: ~/README.md
   --check: tidak ada berkas yang ditulis
```

## Batas

- Jangan menulis berkas tujuan bila katalog sudah mutakhir, bila penanda tidak sah, atau bila mode rencana (`--check`) dipakai.
- Jangan menyentuh baris di luar kedua penanda, dan jangan mengubah berkas Skill asal.
- Jangan membuat penanda baru bila tidak ada; sampaikan kegagalannya.
- Jangan mengklaim blok sudah ditulis bila berkas gagal ditulis.
- Jangan menulis ulang blok bila tidak ada Skill hilang, kelebihan, atau baris berbeda.
