# Prosedur: menggabungkan dua ledger jadi satu berkas tujuan

Padanan dari `scripts/ledger_merge.py` untuk agent tanpa eksekusi kode. Kedua ledger asal (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah ledger tujuan, kecuali bila user memakai `--check`. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menggabungkan dua ledger ke satu ledger tujuan tanpa menyalin manual: catatan ledger kedua masuk dengan id berikutnya, catatan kembar dilewati, dan id yang bentrok dilaporkan.

## Langkah

1. Kedua ledger asal harus ada dan berupa berkas; salah satu tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti.
2. Bila ledger tujuan sudah ada dan user tidak memakai `--force` → `[GAGAL] ledger tujuan sudah ada: <tujuan>. Pakai --force untuk menimpa.` dan berhenti. Dengan `--force`, tujuan lama ditimpa hasil penggabungan; isinya tidak ikut digabung.
3. Baca kedua ledger urut baris; baris yang bukan JSON sah dilewati dan disebut di jawaban.
4. Mulai hasil dengan seluruh catatan ledger pertama, urut dan dengan id apa adanya (catatan kembar di dalam ledger pertama tidak disaring). Simpan id yang sudah dipakai dan kunci kembar tiap catatan: `gap` (spasi berurutan dirapikan), `decision`, `target` (spasi berurutan dirapikan), `date`, dan `confidence`.
5. Proses catatan ledger kedua urut baris:
   - Bila kuncinya sama dengan catatan yang sudah ada di hasil (dari ledger pertama atau catatan ledger kedua yang sudah masuk) → lewati; catat `   lewati: [<id-ledger-kedua>] kembar dengan [<id-yang-dipertahankan>]`.
   - Selain itu, catatan masuk dengan id berikutnya: id angka dihitung satu di atas id angka tertinggi hasil sementara (mulai dari id tertinggi ledger pertama) dan naik satu untuk tiap catatan yang masuk, mengikuti urutan di ledger kedua. Bila id asli catatan itu sudah dipakai di hasil (bentrok) → catat `   bentrok: [<id-asli>] -> [<id-baru>] <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`. Selain itu → catat `   tambah: [<id-baru>] <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`.
   - Cantumkan id baru ke daftar id terpakai dan kunci kembar ke hasil.
6. Cetak `== Gabung ledger <tujuan> dari <ledger-a> dan <ledger-b> (<na> + <nb> catatan)` (na, nb = jumlah catatan terbaca di tiap ledger asal).
7. Cetak `== Ringkasan` dan `   catatan: <na> + <nb> | ditambahkan: <X> | bentrok: <Y> | dilewati: <Z> | hasil: <total>` (X = semua catatan yang masuk, termasuk yang bentrok; Y = yang bentrok; Z = yang dilewati).
8. Dengan `--check` → tulis `   akan ditulis: <tujuan>` dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger tujuan.
9. Tanpa `--check` → tulis ledger tujuan (direktori induk dibuat bila belum ada), lalu tulis `   ditulis: <tujuan>`. Gagal menulis → `[GAGAL] gagal menulis <tujuan>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Gabung ledger gabung/hasil.jsonl dari a.jsonl dan b.jsonl (2 + 3 catatan)
   bentrok: [1] -> [3] 2026-12-05  gap=belajar hal baru  decision=skill  target=baca-pdf  confidence=B
   lewati: [2] kembar dengan [2]
   tambah: [4] 2026-12-05  gap=pakai SDK Z  decision=skill  target=pakai-sdk-z  confidence=B

== Ringkasan
   catatan: 2 + 3 | ditambahkan: 2 | bentrok: 1 | dilewati: 1 | hasil: 4
   ditulis: gabung/hasil.jsonl
```

Rencana tanpa menulis (`--check`) memakai `akan ditulis` lalu `--check: tidak ada berkas yang ditulis`.

## Batas

- Jangan mengubah kedua ledger asal; satu-satunya berkas yang ditulis adalah ledger tujuan, dan jangan menulis bila `--check` dipakai.
- Jangan menimpa ledger tujuan yang sudah ada tanpa `--force`, dan jangan menggabungkan isi ledger tujuan lama dengan ledger asal; dengan `--force` tujuan ditimpa hasil penggabungan.
- Jangan menyaring catatan kembar di dalam ledger pertama; hanya catatan ledger kedua yang dilewati bila kembar dengan yang sudah ada di hasil.
- Jangan memberi id baru yang sudah dipakai; id baru selalu setelah id angka tertinggi hasil sementara.
- Jangan mempertahankan id asli catatan ledger kedua yang masuk; semua catatan yang masuk memakai id berikutnya, dan id bentrok hanya dilaporkan.
- Jangan menyembunyikan bahwa baris yang bukan JSON sah tidak ikut ditulis; sebutkan itu di jawaban.
- Jangan menulis ledger tujuan bila kedua ledger asal tidak ada atau tujuan sudah ada tanpa `--force`.
- Jangan mengklaim ledger tujuan sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <tujuan>: <alasan>`.
