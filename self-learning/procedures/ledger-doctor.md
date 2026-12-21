# Prosedur: memeriksa keutuhan lalu merencanakan perbaikan ledger dalam satu laporan

Padanan dari `scripts/ledger_doctor.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca, kecuali bila user memakai `--fix`; satu-satunya berkas yang ditulis saat itu adalah ledger itu sendiri. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: memeriksa keutuhan catatan (seperti `ledger_lint.py`) dan merencanakan perbaikan (seperti `ledger_repair.py`) dalam satu laporan per catatan, lalu dengan `--fix` menerapkan perbaikan lalu memeriksa ulang dan melaporkan temuan yang tersisa.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Urutkan catatan dengan temuan atau rencana urut id (id angka dulu, lalu id teks); entri tanpa id ditampilkan `[?]`. Untuk tiap catatan, tulis temuan lebih dulu, lalu rencana:
   - temuan: `   [<id>] <temuan>`;
   - rencana: `   [<id>] rencana: <rencana>`.
3. Temuan (seperti `ledger_lint`): id ganda (`id ganda (dengan [<id-pertama>])`), `gap kosong`, `decision kosong`, `decision tidak sah: <nilai>`, `confidence kosong`, `confidence tidak sah: <nilai>`, `tanggal tidak sah: <nilai>`, dan `target kosong untuk decision <decision>`.
4. Rencana perbaikan (seperti `ledger_repair`): spasi berurutan di `gap`, `target`, dan `note` dirapikan (`<field>: <nilai-lama> -> <nilai-baru>`); `confidence` kosong diisi `U` (`confidence: - -> U`); `decision` kosong diisi `none` (`decision: - -> none`); tanggal yang bukan `YYYY-MM-DD` yang sah dikosongkan (`tanggal: <tanggal> -> -`); `decision` `skill`/`patch`/`memory` dengan `target` kosong diturunkan menjadi `none` (`decision: <keputusan> -> none (target kosong)`); id ganda diberi id baru berurutan setelah id angka tertinggi di seluruh ledger (`id: <lama> -> <baru> (id ganda)`). Nilai `decision` atau `confidence` di luar daftar sah, `gap` kosong, dan id yang tidak berganda dibiarkan apa adanya; jangan menebak.
5. Cetak `== Dokter ledger <lokasi> (<N> catatan)`; bila tidak ada temuan atau rencana → `   tidak ada temuan atau rencana perbaikan`. Tutup dengan `== Ringkasan` dan `   catatan: N | temuan: F | rencana: R`. Tanpa `--fix`, berhenti di situ: hanya memeriksa (rencana dan temuan dilaporkan, seperti mode `--check` di `ledger_repair`), ledger tidak disentuh. Kode keluar 1 bila masih ada temuan, 0 bila tidak.
6. Dengan `--fix`: bila ada rencana, tulis ulang ledger dengan hasil perbaikan; baris lain dan urutannya tetap. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger ditulis. Lalu periksa ulang entri hasil: cetak `== Periksa ulang ledger <lokasi> (<N> catatan)`; tanpa temuan → `   tidak ada temuan tersisa`; tiap temuan `   [<id>] <temuan>`. Tutup dengan `== Ringkasan` dan `   catatan: N | temuan: F | rencana: R | tersisa: K`; bila ledger ditulis → `   ditulis: <lokasi>`; bila tidak ada rencana → `   tidak ada perbaikan yang perlu ditulis; berkas tidak disentuh`. Kode keluar 1 bila masih ada temuan tersisa, 0 bila tidak.

## Bentuk laporan

```
== Dokter ledger .learning/ledger.jsonl (5 catatan)
   [1] rencana: gap: pakai  SDK -> pakai SDK
   [1] id ganda (dengan [1])
   [1] rencana: id: 1 -> 5 (id ganda)
   [2] target kosong untuk decision skill
   [2] rencana: decision: skill -> none (target kosong)
   [3] gap kosong
   [4] confidence tidak sah: Z

== Ringkasan
   catatan: 5 | temuan: 4 | rencana: 3
```

Dengan `--fix`:

```
== Dokter ledger .learning/ledger.jsonl (5 catatan)
   [1] rencana: gap: pakai  SDK -> pakai SDK
   [1] id ganda (dengan [1])
   [1] rencana: id: 1 -> 5 (id ganda)
   [2] target kosong untuk decision skill
   [2] rencana: decision: skill -> none (target kosong)
   [3] gap kosong
   [4] confidence tidak sah: Z

== Ringkasan
   catatan: 5 | temuan: 4 | rencana: 3

== Periksa ulang ledger .learning/ledger.jsonl (5 catatan)
   [3] gap kosong
   [4] confidence tidak sah: Z

== Ringkasan
   catatan: 5 | temuan: 4 | rencana: 3 | tersisa: 2
   ditulis: .learning/ledger.jsonl
```

Tanpa temuan atau rencana:

```
== Dokter ledger .learning/ledger.jsonl (3 catatan)
   tidak ada temuan atau rencana perbaikan

== Ringkasan
   catatan: 3 | temuan: 0 | rencana: 0
```

## Batas

- Jangan menulis ledger tanpa `--fix`; tanpa `--fix` hanya membaca dan melaporkan temuan serta rencana.
- Jangan menerapkan perbaikan di luar daftar rencana: jangan menebak `gap` kosong, nilai `decision` atau `confidence` di luar daftar sah, atau tanggal yang tidak bisa dirapikan.
- Jangan mengubah baris yang tidak rusak atau urutan baris saat menulis ledger; id ganda mendapat id baru setelah id angka tertinggi dan naik satu per id ganda.
- Jangan menganggap rencana sebagai temuan tersisa; setelah `--fix`, temuan tersisa dihitung dari hasil pemeriksaan ulang.
- Jangan menulis ledger bila tidak ada rencana perbaikan; sampaikan `   tidak ada perbaikan yang perlu ditulis; berkas tidak disentuh`.
- Jangan menyembunyikan baris JSON rusak; sebutkan di jawaban.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
- Jangan lupa kode keluar 1 bila masih ada temuan (tanpa `--fix`) atau temuan tersisa (dengan `--fix`), dan 2 bila ledger tidak ada.
