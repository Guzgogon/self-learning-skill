# Prosedur: memperbaiki tautan rusak lalu memperbarui blok katalog

Padanan dari `scripts/ci_fix.py` untuk agent tanpa eksekusi kode. Langkah ini hanya menulis berkas yang memang perlu diperbaiki, sama seperti [link-fix.md](link-fix.md) dan [catalog-update.md](catalog-update.md); Skill lain tidak disentuh. Aturan penanda ada di [catalog-insert.md](catalog-insert.md).

Tujuan: menjalankan perbaikan yang bisa dilakukan setelah pemeriksaan — mengganti tautan relatif rusak dengan usulan terdekat, lalu memperbarui blok katalog di berkas tujuan bila user memberinya — dan melaporkan satu baris lulus/gagal per langkah beserta ringkasan. Dengan mode rencana (`--check`), tidak ada berkas yang ditulis.

## Langkah

1. Periksa masukan sebelum satu langkah pun dijalankan:
   - direktori pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] bukan direktori: <dir>` dan berhenti;
   - bila user memberi berkas tujuan (mis. README): berkas itu harus ada dan berupa berkas — tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`; lalu cari penanda katalog dengan aturan [catalog-insert.md](catalog-insert.md) langkah 3 — penanda tidak sah → `[GAGAL] penanda tidak sah di <path>: <alasan>`; berhenti sebelum langkah apa pun.
2. Langkah `ganti tautan` — jalankan aturan [link-fix.md](link-fix.md) pada pustaka. Dengan mode rencana (`--check`), jalankan mode rencananya sehingga tidak ada berkas yang ditulis.
3. Langkah `perbarui katalog <berkas>` — hanya bila user memberi berkas tujuan: jalankan aturan [catalog-update.md](catalog-update.md) pada berkas itu; dengan mode rencana, jalankan mode rencananya.
4. Satu langkah dihitung `lulus` bila keluar dengan kode 0 atau 1 dan tidak ada baris `[GAGAL]` di keluarannya; selain itu `gagal`. Satu langkah yang gagal tidak menghentikan langkah lain.
5. Cetak `== Perbaiki <dir-pustaka>`, lalu satu baris per langkah urut: `lulus: ganti tautan`, `lulus: perbarui katalog <berkas>`, atau `gagal: <nama langkah>` bila gagal.
6. Akhiri dengan `== Ringkasan` dan `langkah: N | lulus: X | gagal: Y`. Tanpa berkas tujuan, hanya satu langkah yang dijalankan; pemeriksaan katalog tidak disebut.

## Bentuk laporan

```
== Perbaiki ~/.claude/skills
   lulus: ganti tautan
   lulus: perbarui katalog ~/README.md

== Ringkasan
   langkah: 2 | lulus: 2 | gagal: 0
```

Bila satu langkah gagal:

```
== Perbaiki ~/.claude/skills
   lulus: ganti tautan
   gagal: perbarui katalog ~/README.md

== Ringkasan
   langkah: 2 | lulus: 1 | gagal: 1
```

Dengan mode rencana (`--check`), barisnya sama; tiap langkah hanya melaporkan rencana dan tidak ada berkas yang ditulis.

## Batas

- Jangan menjalankan satu langkah pun bila direktori pustaka, berkas tujuan, atau penanda katalog tidak sah; sampaikan kegagalannya sebelum memulai.
- Jangan menghentikan langkah lain karena satu langkah gagal; jalankan semuanya lalu ringkas.
- Jangan melaporkan `lulus` untuk langkah yang punya baris `[GAGAL]`; laporkan `gagal`.
- Jangan menjalankan atau menyebut pemeriksaan katalog bila user tidak memberi berkas tujuan; jalankan `ganti tautan` saja.
- Jangan menulis berkas apa pun dengan `--check`; tiap langkah hanya melaporkan rencana.
- Jangan mengklaim perbaikan sudah dilakukan bila langkahnya gagal; sampaikan kegagalannya.
