# Prosedur: memotong rilis lalu memperbarui katalog di berkas tujuan

Padanan dari `scripts/release_publish.py` untuk agent tanpa eksekusi kode. Langkah ini memakai aturan [release-cut.md](release-cut.md) untuk memotong rilis dan aturan [catalog-update.md](catalog-update.md) untuk memperbarui blok katalog; berkas Skill asal tidak diubah.

Tujuan: memotong satu rilis (arsip bertanggal + catatan rilis) lalu memperbarui blok katalog di berkas tujuan (mis. README) bila user memberi berkas itu, dan melaporkan satu baris lulus/gagal per langkah.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Bila user memberi berkas tujuan: berkas harus ada dan berupa berkas (tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`), dan penandanya harus sah (aturan [catalog-insert.md](catalog-insert.md) langkah 3; tidak sah → `[GAGAL] penanda tidak sah di <path>: <alasan>`). Semua kegagalan ini berhenti sebelum arsip ditulis.
3. Arsip rilis hari ini, `release-<tanggal>.zip` di direktori rilis, ditolak bila sudah ada dan user tidak mengizinkan menimpa: `[GAGAL] arsip rilis sudah ada: <path>. Pakai izin menimpa untuk menggantinya.`
4. Langkah 1 — `potong rilis`: jalankan aturan [release-cut.md](release-cut.md) dengan izin menimpa bila user memberikannya. Langkah lulus bila arsip dan catatan rilis tertulis tanpa galat.
5. Langkah 2 — `perbarui katalog <berkas>`: hanya bila langkah 1 lulus dan user memberi berkas tujuan; jalankan aturan [catalog-update.md](catalog-update.md) pada berkas itu. Langkah lulus bila katalog sudah mutakhir atau bloknya berhasil ditulis ulang.
6. Tampilkan satu baris per langkah: `lulus: <nama-langkah>` atau `gagal: <nama-langkah>`; bila langkah 1 gagal, langkah 2 tidak dijalankan. Akhiri dengan `langkah: N | lulus: X | gagal: Y`.

## Bentuk laporan

```
== Potong rilis ~/.claude/skills (2026-12-19)
   lulus: potong rilis
   lulus: perbarui katalog ~/README.md
== Ringkasan
   langkah: 2 | lulus: 2 | gagal: 0
```

Tanpa berkas tujuan, hanya satu langkah:

```
== Potong rilis ~/.claude/skills (2026-12-19)
   lulus: potong rilis
== Ringkasan
   langkah: 1 | lulus: 1 | gagal: 0
```

## Batas

- Jangan menulis arsip rilis sebelum semua masukan diperiksa: pustaka, berkas tujuan, penanda katalog, dan arsip rilis hari ini.
- Jangan menjalankan langkah katalog bila langkah potong rilis gagal, dan jangan mengklaim langkah itu lulus.
- Jangan menimpa arsip rilis yang sudah ada tanpa izin user, dan jangan membuat penanda katalog baru bila tidak ada.
- Jangan mengubah berkas Skill asal; hanya arsip rilis, catatan rilis, dan blok katalog di berkas tujuan.
- Jangan mengklaim rilis sudah dipotong bila langkahnya gagal; sampaikan kegagalannya.
