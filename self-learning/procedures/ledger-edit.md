# Prosedur: menyunting satu catatan ledger berdasarkan id

Padanan dari `scripts/ledger_edit.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` hanya dibaca, kecuali bila user meminta perubahan dan tidak memakai `--check`; satu-satunya berkas yang ditulis saat itu adalah ledger itu sendiri. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: mengubah field tertentu pada satu catatan berdasarkan id-nya — `--gap`, `--decision`, `--target`, `--confidence`, atau `--note` — tanpa mengubah baris lain di ledger dan tanpa mengubah urutannya.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti.
2. Cari catatan yang `id`-nya sama dengan id yang diberikan; tidak ada → `[GAGAL] id <id> tidak ditemukan di <lokasi>` dan berhenti.
3. Hanya field yang diberikan (`--gap`, `--decision`, `--target`, `--confidence`, `--note`) yang disiapkan untuk diubah; field yang tidak disebut tetap seperti semula. `gap`, `note`, dan `target` dirapikan spasinya (spasi berurutan jadi satu spasi).
4. Hitung keputusan catatan setelah perubahan: bila `decision`-nya `skill`, `patch`, atau `memory`, `target` harus tidak kosong — dari field yang sudah ada atau dari `--target` baru. Kosong → `[GAGAL] keputusan '<decision>' butuh --target` dan berhenti tanpa mengubah apa pun.
5. Bandingkan nilai lama dengan nilai baru hanya untuk field yang diberikan. Tanpa field yang diberikan (atau tanpa nilai yang berbeda) → tulis `   tidak ada perubahan; berkas tidak disentuh` dan jangan tulis ledger.
6. Cetak `== Sunting catatan [<id>] di <lokasi>`, lalu satu baris per field yang berubah: `   <field>: <nilai lama> -> <nilai baru>`; nilai kosong ditulis `-`.
7. Cetak `== Ringkasan` dan `   id: <id> | field: <N field yang berubah>`.
8. Bila user meminta rencana (`--check`) → tulis `   akan ditulis: <lokasi>` dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger.
9. Tanpa `--check` → tulis ulang ledger dengan catatan ber-id itu saja yang diganti; baris lain dan urutannya tidak berubah. Setelah berhasil → tulis `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Sunting catatan [2] di .learning/ledger.jsonl
   gap: lama sekali -> pakai SDK Y
   confidence: C -> A
   note: - -> dicek ulang

== Ringkasan
   id: 2 | field: 3
   ditulis: .learning/ledger.jsonl
```

Rencana tanpa menulis (`--check`):

```
== Sunting catatan [1] di .learning/ledger.jsonl
   gap: pakai SDK X -> baru

== Ringkasan
   id: 1 | field: 1
   akan ditulis: .learning/ledger.jsonl
   --check: tidak ada berkas yang ditulis
```

Tanpa field yang diberikan:

```
== Sunting catatan [1] di .learning/ledger.jsonl
   tidak ada perubahan; berkas tidak disentuh

== Ringkasan
   id: 1 | field: 0
```

## Batas

- Jangan mengubah field yang tidak disebut user, baris lain di ledger, atau urutan barisnya.
- Jangan menulis ledger bila tidak ada field yang diberikan atau tidak ada nilai yang berbeda; cukup sampaikan `tidak ada perubahan; berkas tidak disentuh`.
- Jangan menulis ledger bila `--check` dipakai, dan jangan mengklaim berkas sudah ditulis.
- Jangan menerima keputusan `skill`, `patch`, atau `memory` tanpa target; sampaikan `[GAGAL] keputusan '<decision>' butuh --target` sebelum menulis apa pun.
- Jangan menebak catatan yang dituju bila id tidak ditemukan; sampaikan `[GAGAL] id <id> tidak ditemukan di <lokasi>`.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
