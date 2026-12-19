# Prosedur: memeriksa keutuhan catatan ledger

Padanan dari `scripts/ledger_lint.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas: ledger `.learning/ledger.jsonl` (satu objek JSON per baris). Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: memeriksa keutuhan catatan ledger sebelum dipakai — menemukan id ganda, field wajib kosong, nilai di luar daftar sah, tanggal yang bukan `YYYY-MM-DD`, dan target yang hilang — tanpa mengubah berkas.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Urutkan entri urut id (id angka dulu, lalu id teks). Entri tanpa id ditampilkan `[?]`.
3. Untuk id yang sama muncul lebih dari sekali, catatan pertama dipertahankan dan tiap kemunculan berikutnya ditandai `id ganda (dengan [<id-pertama>])`.
4. Untuk tiap entri, periksa dengan urutan tetap:
   - `gap` kosong → `gap kosong`;
   - `decision` kosong → `decision kosong`; di luar `skill`, `patch`, `memory`, `none` → `decision tidak sah: <nilai>`;
   - `confidence` kosong → `confidence kosong`; di luar `A`, `B`, `C`, `U` → `confidence tidak sah: <nilai>`;
   - `date` yang diisi tetapi bukan tanggal `YYYY-MM-DD` yang sah → `tanggal tidak sah: <nilai>` (tanggal kosong dilewati, bukan temuan);
   - `decision` `skill`, `patch`, atau `memory` tanpa `target` → `target kosong untuk decision <decision>`.
5. Cetak `== Periksa ledger <lokasi> (<N> catatan)`, lalu satu baris per temuan: `   [<id>] <pesan>`; tanpa temuan → `   tidak ada temuan`.
6. Akhiri dengan `== Ringkasan` dan `   catatan: N | temuan: M`.

## Bentuk laporan

```
== Periksa ledger .learning/ledger.jsonl (6 catatan)
   [1] id ganda (dengan [1])
   [2] target kosong untuk decision skill
   [3] confidence tidak sah: Z
   [4] tanggal tidak sah: 12/05/2026
   [5] gap kosong

== Ringkasan
   catatan: 6 | temuan: 5
```

Tanpa temuan:

```
== Periksa ledger .learning/ledger.jsonl (3 catatan)
   tidak ada temuan

== Ringkasan
   catatan: 3 | temuan: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pemeriksaan ini hanya membaca.
- Jangan menganggap tanggal kosong sebagai temuan; hanya tanggal yang diisi tetapi bukan `YYYY-MM-DD` yang sah yang ditandai.
- Jangan menganggap dua catatan ber-id sama saling menggantikan; id pertama dipertahankan dan kemunculan berikutnya dianggap id ganda.
- Jangan memeriksa `target` untuk `decision` `none`; target hanya wajib untuk `skill`, `patch`, dan `memory`.
- Jangan melewati beberapa temuan pada satu catatan; semua temuan untuk catatan itu dilaporkan.
- Jangan mencetak laporan bila ledger tidak ada; sampaikan `[GAGAL] ledger tidak ditemukan: <lokasi>`.
