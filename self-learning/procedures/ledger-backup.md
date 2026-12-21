# Prosedur: mencadangkan ledger ke berkas bertanggal, atau mendaftar cadangan

Padanan dari `scripts/ledger_backup.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas cadangan di direktori cadangan (default `.learning/backups`, atau `--out-dir` bila diberi) saat mode cadangan. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menyalin satu ledger ke berkas cadangan bertanggal `ledger-<YYYYMMDD-HHMMSS>.jsonl` beserta jumlah catatannya, atau mendaftar cadangan yang ada urut waktu lewat `--list`, tanpa mengubah ledger.

## Langkah

Mode cadangan (tanpa `--list`):

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Buat direktori cadangan (default `.learning/backups`; atau `--out-dir`) bila belum ada.
3. Salin isi mentah ledger apa adanya ke `ledger-<YYYYMMDD-HHMMSS>.jsonl` (waktu saat itu) di direktori cadangan; baris rusak ikut tersalin. Ledger asal tidak diubah.
4. Cetak `== Cadangkan ledger <lokasi> (<N> catatan)` lalu `   cadangan: <berkas-cadangan>` (N = entri sah). Gagal membuat direktori atau menulis → `[GAGAL] gagal menulis <berkas-cadangan>: <alasan>` dan jangan mengklaim berkas cadangan dibuat.

Mode daftar (`--list`):

1. Direktori cadangan harus ada dan berupa direktori; tidak ada → `[GAGAL] direktori cadangan tidak ada: <dir>` dan berhenti; bukan direktori → `[GAGAL] bukan direktori: <dir>`.
2. Hanya berkas bernama `ledger-<YYYYMMDD-HHMMSS>.jsonl` yang dibaca; berkas lain dan subdirektori dilewati. Urutkan berkas menurut waktu, paling lama dulu.
3. Untuk tiap berkas, hitung entri sahnya; baris yang bukan JSON sah dilewati dan disebut di jawaban. Cetak `== Daftar cadangan <dir> (<N> berkas)`; tiap berkas satu baris `   <YYYY-MM-DD HH:MM:SS>  <nama-berkas>  <M> catatan` (waktu diambil dari nama berkas; nama yang tanggalnya tidak sah ditampilkan apa adanya). Tidak ada berkas → `   tidak ada berkas cadangan di sini` dan berhenti tanpa `== Ringkasan`.
4. Tutup dengan `== Ringkasan` dan `   berkas: N | catatan: T` (T = semua catatan sah di semua berkas cadangan).

## Bentuk laporan

```
== Cadangkan ledger .learning/ledger.jsonl (5 catatan)
   cadangan: .learning/backups/ledger-20261219-101500.jsonl
```

Dengan `--list`:

```
== Daftar cadangan .learning/backups (2 berkas)
   2026-12-18 09:00:00  ledger-20261218-090000.jsonl  1 catatan
   2026-12-19 10:15:00  ledger-20261219-101500.jsonl  3 catatan

== Ringkasan
   berkas: 2 | catatan: 4
```

Direktori cadangan tanpa berkas:

```
== Daftar cadangan .learning/backups (0 berkas)
   tidak ada berkas cadangan di sini
```

## Batas

- Jangan menulis atau mengubah ledger asal; satu-satunya berkas yang ditulis adalah berkas cadangan di direktori cadangan.
- Jangan menyalin hanya entri sah; salin isi mentah ledger apa adanya, biarkan baris rusak ikut tersalin, dan hanya lewati saat menghitung catatan.
- Jangan memakai nama berkas selain `ledger-<YYYYMMDD-HHMMSS>.jsonl`; `--list` hanya membaca pola itu dan melewati berkas atau direktori lain.
- Jangan membuat direktori cadangan saat `--list`; buat hanya saat menyalin cadangan.
- Jangan mencetak `== Ringkasan` saat `--list` tidak menemukan berkas cadangan.
- Jangan mengklaim berkas cadangan sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
