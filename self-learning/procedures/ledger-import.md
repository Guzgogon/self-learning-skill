# Prosedur: mengimpor catatan dari halaman Markdown bertabel

Padanan dari `scripts/ledger_import.py` untuk agent tanpa eksekusi kode. Berkas halaman hanya dibaca; ledger `.learning/ledger.jsonl` hanya ditulis bila ada baris yang ditambahkan dan tidak memakai `--check`. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: membaca satu halaman Markdown bertabel hasil [ledger-export.md](ledger-export.md) lalu menambahkan barisnya ke ledger sebagai catatan baru dengan id berikutnya — supaya catatan dari halaman lain bisa digabungkan tanpa mengetik ulang.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti.
2. Berkas halaman harus ada dan berupa berkas; tidak ada → `[GAGAL] berkas tidak ditemukan: <berkas>`. Gagal membaca berkas → `[GAGAL] gagal membaca <berkas>: <alasan>`.
3. Cari tabel: baris kolom yang selnya persis `id | tanggal | keputusan | target | keyakinan | celah | catatan` (huruf besar/kecil bebas), lalu baris pemisah berisi `---` (boleh berawalan atau berakhiran `:`). Tidak ada baris kolom → `[GAGAL] tabel tidak sah di <berkas>: baris kolom tidak ditemukan`; baris pemisah tidak ada → `...: baris pemisah tidak ada`; baris pemisah tidak sah → `...: baris pemisah tidak sah`.
4. Baris data adalah baris berawalan `|` sesudah baris pemisah sampai baris kosong atau bukan tabel. Tiap baris data harus punya tujuh kolom: kurang → `[GAGAL] baris <nomor-baris> kolomnya kurang: <k> kolom`, lebih → `[GAGAL] baris <nomor-baris> kolomnya lebih: <k> kolom`. Pipa di-escape `\|` dibaca sebagai tanda pipa dalam satu sel; sel `-` dibaca kosong.
5. Id yang sudah ada di ledger dilewati: `   lewati: [<id>] sudah ada di ledger (baris <nomor-baris>)`. Baris tanpa id dianggap baris baru.
6. Baris lain ditambahkan sebagai catatan baru dengan id berikutnya (mulai dari id terbesar yang ada di ledger ditambah satu, naik satu tiap baris): `v` = 1, `date` dan `verified` dari kolom tanggal, `gap` dari kolom celah, `decision` dari kolom keputusan, `target` dari kolom target, `confidence` dari kolom keyakinan, `note` dari kolom catatan, `sources` = `[]`. Tiap catatan baru dilaporkan `   tambah: <format ringkas ledger>`.
7. Cetak `== Impor ledger <lokasi> dari <berkas> (<N baris)`, lalu baris `tambah:` dan `lewati:` di atas, lalu `== Ringkasan` dan `   baris: N | ditambahkan: X | dilewati: Y`.
8. Tanpa baris yang ditambahkan → tulis `   tidak ada yang ditambahkan; berkas tidak disentuh` dan jangan menulis ledger.
9. Dengan `--check` → tulis `   akan ditulis: <lokasi>` dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger.
10. Tanpa `--check` → tambahkan catatan baru di akhir ledger, baris lama dan urutannya tidak berubah; setelah berhasil → `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Impor ledger .learning/ledger.jsonl dari laporan/ledger.md (3 baris)
   tambah: [2] 2026-12-10  gap=endpoint | cepat  decision=patch  target=baca-pdf  confidence=A
   lewati: [1] sudah ada di ledger (baris 7)

== Ringkasan
   baris: 3 | ditambahkan: 2 | dilewati: 1
   ditulis: .learning/ledger.jsonl
```

Rencana tanpa menulis (`--check`) memakai baris `akan ditulis` lalu `--check: tidak ada berkas yang ditulis`. Tanpa baris baru memakai `tidak ada yang ditambahkan; berkas tidak disentuh`.

## Batas

- Jangan menulis berkas halaman; hanya ledger yang ditulis, dan jangan menulis ledger bila `--check` dipakai atau tidak ada baris baru.
- Jangan menambah catatan yang id-nya sudah ada di ledger; lewati dan laporkan.
- Jangan menebak id catatan baru; pakai id berikutnya dari id terbesar yang ada di ledger.
- Jangan membaca sel `-` sebagai teks `-`; itu sel kosong, dan `\|` dibaca sebagai tanda pipa.
- Jangan menulis satu baris pun bila tabel tidak sah atau ada baris yang kolomnya bukan tujuh; sampaikan kegagalannya lebih dulu.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
