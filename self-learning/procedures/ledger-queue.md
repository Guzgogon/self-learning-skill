# Prosedur: menyusun antrean catatan ledger yang perlu diverifikasi

Padanan dari `scripts/ledger_queue.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas `--out` bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: mencetak antrean catatan yang perlu diverifikasi urut paling lama, lengkap dengan id, tanggal, gap, target, dan saran `ledger.py verify <id>`, atau menulis antrean yang sama sebagai berkas Markdown lewat `--out`.

## Langkah

1. `--days` (default 90) dan `--limit` (default 0 = semua) tidak boleh negatif; negatif → `[GAGAL] --days tidak boleh negatif` atau `[GAGAL] --limit tidak boleh negatif` dan berhenti.
2. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
3. Catatan masuk antrean bila salah satu terpenuhi: `confidence`-nya `U`, belum punya `verified` (kosong atau bukan tanggal `YYYY-MM-DD` yang sah), atau `verified`-nya lebih dari `--days` hari sebelum hari ini. Catatan yang `verified`-nya tepat `--days` hari lalu belum masuk antrean.
4. Urutkan antrean paling lama dulu: catatan tanpa `verified` sah di awal, lalu `verified` paling lama, lalu id (id angka dulu, lalu id teks).
5. Tiap baris antrean: `   [<id>] <tanggal>  gap=<gap>  target=<target>  saran: ledger.py verify <id>` (`tanggal` dari field `date`; nilai kosong ditulis `-`; id kosong ditulis `?`).
6. Cetak `== Antrean verifikasi ledger <lokasi> (hari <days>)`. Bila antrean kosong → tulis `   tidak ada catatan yang perlu diverifikasi`. `--limit N` hanya menampilkan N baris pertama; ringkasan tetap menghitung seluruh antrean.
7. Tanpa `--out`, cetak baris antrean ke stdout lalu tutup dengan `== Ringkasan` dan `   antrean: Q | catatan: N` (Q = jumlah seluruh antrean, N = semua catatan terbaca di ledger).
8. Dengan `--out <berkas>`, tulis antrean yang sama sebagai berkas Markdown (judul, baris `Ledger: <lokasi> (<N> catatan)`, baris `Hari: <days>`, butir `- [<id>] <tanggal>  gap=<gap>  target=<target>  saran: ledger.py verify <id>` untuk tiap baris yang ditampilkan, lalu `## Ringkasan` berisi `antrean: Q | catatan: N`); direktori induknya dibuat bila belum ada. Stdout hanya memuat `Antrean verifikasi: <berkas> (Q antrean | N catatan)`. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>` dan jangan mengklaim berkas sudah ditulis. `--out` tidak mengubah ledger.

## Bentuk laporan

```
== Antrean verifikasi ledger .learning/ledger.jsonl (hari 90)
   [3] 2026-10-01  gap=tiga  target=tiga-target  saran: ledger.py verify 3
   [1] 2026-11-01  gap=satu  target=satu-target  saran: ledger.py verify 1
   [6] 2026-09-01  gap=enam  target=enam-target  saran: ledger.py verify 6
   [2] 2026-12-05  gap=dua  target=dua-target  saran: ledger.py verify 2

== Ringkasan
   antrean: 4 | catatan: 6
```

Antrean kosong:

```
== Antrean verifikasi ledger .learning/ledger.jsonl (hari 90)
   tidak ada catatan yang perlu diverifikasi

== Ringkasan
   antrean: 0 | catatan: 1
```

Berkas Markdown dari `--out laporan/dalam/antrean.md`:

```
# Antrean Verifikasi Ledger

Ledger: .learning/ledger.jsonl (2 catatan)
Hari: 90

- [1] 2026-11-01  gap=satu  target=satu-target  saran: ledger.py verify 1

## Ringkasan

antrean: 1 | catatan: 2
```

## Batas

- Jangan menulis atau mengubah ledger; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan memasukkan catatan yang `verified`-nya masih baru, tepat `--days` hari lalu, dan `confidence`-nya bukan `U`; antrean hanya untuk tiga syarat di Langkah 3.
- Jangan mengurutkan antrean menurut id saja atau menurut tanggal `date`; urutkan menurut `verified` paling lama dengan yang belum punya `verified` di awal.
- Jangan menghitung ringkasan hanya dari baris yang ditampilkan `--limit`; ringkasan selalu memakai seluruh antrean dan semua catatan terbaca.
- Jangan mencetak laporan atau membuat direktori induk bila ledger tidak ada; sampaikan `[GAGAL] ledger tidak ditemukan: <lokasi>`.
- Jangan menyembunyikan baris JSON rusak; sebutkan di jawaban.
- Jangan mengklaim berkas `--out` sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
