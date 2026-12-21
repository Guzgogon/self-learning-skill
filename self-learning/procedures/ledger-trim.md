# Prosedur: memindahkan catatan ledger lama ke berkas arsip

Padanan dari `scripts/ledger_trim.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` hanya dibaca untuk menentukan catatan; berkas yang ditulis adalah arsip di direktori arsip dan ledger yang sama setelah catatan lama dipindahkan. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: memindahkan catatan ledger yang tanggalnya sah dan sebelum `--before` ke `ledger-<tanggal>.jsonl` di direktori arsip (default `.learning/archive`; atau `--out-dir`), lalu menyisakan catatan lain dengan urutan semula.

## Langkah

1. Tanggal `--before` harus tanggal `YYYY-MM-DD` yang sah; tidak sah → `[GAGAL] tanggal --before tidak sah: <nilai> (pakai YYYY-MM-DD)` dan berhenti.
2. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
3. Direktori arsip (default `.learning/archive`; atau `--out-dir`) harus sudah ada dan berupa direktori; tidak ada → `[GAGAL] direktori arsip tidak ada: <dir>`; bukan direktori → `[GAGAL] bukan direktori: <dir>`. Jangan membuat direktori arsip di sini.
4. Nama berkas arsip adalah `ledger-<tanggal>.jsonl` dengan `<tanggal>` dari `--before`. Bila arsip sudah ada dan user tidak memakai `--force` → `[GAGAL] arsip sudah ada: <berkas-arsip>. Pakai --force untuk menimpa.` dan berhenti. Dengan `--force`, arsip lama ditimpa.
5. Pindahkan catatan objek JSON yang `date`-nya tanggal `YYYY-MM-DD` yang sah dan lebih awal dari `--before`; catatan bertanggal sama, kosong, atau tidak sah tetap di ledger. Urutan catatan pindah dan catatan tersisa tidak berubah.
6. Cetak `== Pindah ledger <lokasi> (<N> catatan)`, `   sebelum: <tanggal>`, `   arsip: <berkas-arsip>`, dan `   dipindahkan: M | tersisa: K`. Bila tidak ada catatan dipindahkan → tulis `   tidak ada catatan yang dipindahkan; berkas tidak disentuh` dan berhenti tanpa menulis apa pun.
7. Rencana tanpa menulis (`--check`) → tulis `   akan ditulis: <berkas-arsip>`, `   akan ditulis: <lokasi>`, dan `   --check: tidak ada berkas yang ditulis`; jangan menulis.
8. Tanpa `--check` → tulis arsip berisi catatan pindah, lalu tulis ulang ledger tanpa catatan itu (baris lain dan urutannya tetap). Setelah keduanya berhasil → tulis `   ditulis: <berkas-arsip>` dan `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>` dan jangan mengklaim berkas sudah ditulis.

## Bentuk laporan

```
== Pindah ledger .learning/ledger.jsonl (8 catatan)
   sebelum: 2026-12-01
   arsip: .learning/archive/ledger-2026-12-01.jsonl
   dipindahkan: 2 | tersisa: 6
   ditulis: .learning/archive/ledger-2026-12-01.jsonl
   ditulis: .learning/ledger.jsonl
```

Rencana tanpa menulis (`--check`):

```
== Pindah ledger .learning/ledger.jsonl (8 catatan)
   sebelum: 2026-12-01
   arsip: .learning/archive/ledger-2026-12-01.jsonl
   dipindahkan: 2 | tersisa: 6
   akan ditulis: .learning/archive/ledger-2026-12-01.jsonl
   akan ditulis: .learning/ledger.jsonl
   --check: tidak ada berkas yang ditulis
```

Tanpa catatan sebelum `--before`:

```
== Pindah ledger .learning/ledger.jsonl (2 catatan)
   sebelum: 2026-12-01
   arsip: .learning/archive/ledger-2026-12-01.jsonl
   dipindahkan: 0 | tersisa: 2
   tidak ada catatan yang dipindahkan; berkas tidak disentuh
```

## Batas

- Jangan menyentuh berkas lain selain arsip tujuan dan ledger yang dipindahkan catatannya; `--check` tidak menulis berkas apa pun.
- Jangan memindahkan catatan yang tanggalnya sama dengan `--before`, kosong, atau tidak sah; catatan itu tetap di ledger.
- Jangan mengubah urutan catatan pindah maupun catatan tersisa.
- Jangan menganggap arsip boleh ditimpa tanpa `--force`, dan jangan membuat direktori arsip yang belum ada.
- Jangan menulis arsip atau ledger bila tidak ada catatan dipindahkan; sampaikan `   tidak ada catatan yang dipindahkan; berkas tidak disentuh`.
- Jangan menyembunyikan baris JSON rusak; sebutkan di jawaban.
- Jangan mengklaim berkas sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
