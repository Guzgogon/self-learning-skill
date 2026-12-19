# Prosedur: merapikan catatan ledger yang rusak tanpa menebak

Padanan dari `scripts/ledger_repair.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca, kecuali bila user memakai `--fix` tanpa `--check`; satu-satunya berkas yang ditulis saat itu adalah ledger itu sendiri. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: merapikan temuan ledger yang bisa dipulihkan tanpa menebak — spasi berurutan, field kosong, tanggal salah format, target kosong, dan id ganda — lalu menuliskannya hanya dengan `--fix`.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri urut baris; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Periksa tiap entri sesuai urutan baris ledger, dengan urutan perbaikan tetap:
   - `gap`, `target`, lalu `note`: spasi berurutan (termasuk spasi di awal dan akhir) dirapikan menjadi satu spasi; bila berubah → `<field>: <nilai-lama> -> <nilai-baru>`. Nilai lama ditampilkan apa adanya, nilai kosong ditulis `-`.
   - `confidence` kosong atau hanya spasi → isi `U`; catat `confidence: <nilai-lama> -> U` (nilai kosong ditulis `-`).
   - `decision` kosong atau hanya spasi → isi `none`; catat `decision: <nilai-lama> -> none` (nilai kosong ditulis `-`).
   - `date` diisi tetapi bukan tanggal `YYYY-MM-DD` yang sah → kosongkan; catat `tanggal: <tanggal-lama> -> -`. Tanggal kosong bukan temuan; tanggal sah tidak disentuh.
   - `decision` `skill`, `patch`, atau `memory` dengan `target` kosong (setelah dirapikan) → ubah `decision` menjadi `none`; catat `decision: <decision> -> none (target kosong)`.
   - Id yang sama muncul lebih dari sekali: kemunculan pertama dipertahankan; tiap kemunculan berikutnya diberi id baru berurutan setelah id angka tertinggi di seluruh ledger (dihitung dari id sebelum perbaikan, lalu naik satu per id ganda); catat `id: <id-lama> -> <id-baru> (id ganda)`.
3. Jangan menebak nilai lain: `gap` kosong, nilai `decision` atau `confidence` di luar daftar sah, dan id yang tidak berganda dibiarkan apa adanya.
4. Cetak `== Perbaiki ledger <lokasi> (<N> catatan)`; tiap perubahan satu baris `   [<id-asli>] <pesan>` urut baris ledger dan urutan perbaikan di atas, memakai id asli entri sebagai penanda. Tanpa perubahan → `   tidak ada yang perlu diperbaiki`.
5. Cetak `== Ringkasan` dan `   catatan: N | diubah: X | perubahan: Y` (X = catatan yang berubah, Y = jumlah perubahan).
6. Tanpa `--fix`, berhenti di situ; ledger tidak disentuh. `--check` tanpa `--fix` juga hanya rencana.
7. Dengan `--fix` tetapi tanpa perubahan → tulis `   tidak ada yang diperbaiki; berkas tidak disentuh` dan jangan menulis ledger.
8. Dengan `--fix --check` → tulis `   akan ditulis: <lokasi>` dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger.
9. Dengan `--fix` → tulis ulang ledger dengan entri yang sudah dirapikan; baris lain dan urutannya tetap. Setelah berhasil → tulis `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Perbaiki ledger .learning/ledger.jsonl (3 catatan)
   [1] gap: pakai  SDK -> pakai SDK
   [1] confidence: - -> U
   [1] tanggal: 12/05/2026 -> -
   [2] decision: skill -> none (target kosong)
   [2] id: 2 -> 3 (id ganda)

== Ringkasan
   catatan: 3 | diubah: 3 | perubahan: 5
```

Dengan `--fix`:

```
== Perbaiki ledger .learning/ledger.jsonl (3 catatan)
   [1] gap: pakai  SDK -> pakai SDK
   [1] confidence: - -> U
   [1] tanggal: 12/05/2026 -> -
   [2] decision: skill -> none (target kosong)
   [2] id: 2 -> 3 (id ganda)

== Ringkasan
   catatan: 3 | diubah: 3 | perubahan: 5
   ditulis: .learning/ledger.jsonl
```

Tanpa perubahan:

```
== Perbaiki ledger .learning/ledger.jsonl (3 catatan)
   tidak ada yang perlu diperbaiki

== Ringkasan
   catatan: 3 | diubah: 0 | perubahan: 0
   tidak ada yang diperbaiki; berkas tidak disentuh
```

Rencana tanpa menulis (`--fix --check`) memakai `akan ditulis` lalu `--check: tidak ada berkas yang ditulis`.

## Batas

- Jangan menebak isi field kosong: `gap` kosong, `decision` atau `confidence` di luar daftar sah, dan tanggal yang tidak sah tidak diisi nilai karangan.
- Jangan mengisi tanggal yang dikosongkan dengan tanggal hari ini; biarkan kosong.
- Jangan mengubah baris yang tidak rusak atau urutan baris saat menulis ulang ledger.
- Jangan menganggap id yang tidak berganda perlu diganti; hanya kemunculan kedua dan seterusnya.
- Jangan menulis ledger tanpa `--fix`, dan jangan menulis bila `--check` dipakai.
- Jangan menyembunyikan bahwa baris yang bukan JSON sah tidak ikut ditulis ulang; sebutkan itu di jawaban.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
