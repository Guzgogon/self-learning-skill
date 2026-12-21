# Prosedur: membandingkan dua ledger catatan belajar

Padanan dari `scripts/ledger_diff.py` untuk agent tanpa eksekusi kode. Kedua ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; tidak ada berkas yang ditulis atau diubah. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: membandingkan dua ledger per id — menampilkan catatan yang hanya ada di ledger kiri, hanya di kanan, dan field yang berubah (`gap`, `decision`, `target`, `confidence`, `date`, `note`) beserta nilai lama dan baru — lalu menutup dengan ringkasan jumlahnya.

## Langkah

1. Kedua ledger asal harus ada dan berupa berkas; salah satu tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri kedua berkas; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Petakan catatan menurut id; hanya catatan objek JSON ber-id tidak kosong yang dibandingkan. Entri tanpa id dilewati; id ganda hanya dianggap kemunculan pertamanya.
3. Urutkan id (id angka dulu, lalu id teks). Untuk tiap id:
   - hanya ada di ledger kiri → tulis `   [<id>] hanya di kiri: <tanggal>  gap=<gap>  decision=<decision>  target=<target>  confidence=<keyakinan>  note=<catatan>`;
   - hanya ada di ledger kanan → tulis `   [<id>] hanya di kanan: <tanggal>  gap=<gap>  decision=<decision>  target=<target>  confidence=<keyakinan>  note=<catatan>`;
   - ada di keduanya → bandingkan hanya keenam field `gap`, `decision`, `target`, `confidence`, `date`, `note` dengan urutan itu; tiap field yang berbeda ditulis `   [<id>] <field>: <nilai-lama> -> <nilai-baru>`.
4. Nilai ditampilkan dengan spasi berurutan dirapikan; nilai kosong ditulis `-`. Field lain seperti `sources` dan `verified` tidak dibandingkan.
5. Cetak `== Bandingkan ledger <kiri> vs <kanan> (<N> + <M> catatan)` (N dan M = jumlah catatan terbaca di tiap ledger). Bila tidak ada yang hanya di satu sisi dan tidak ada field berubah → tulis `   tidak ada perbedaan`.
6. Tutup dengan `== Ringkasan` dan `   catatan: N + M | hanya kiri: L | hanya kanan: R | berubah: C | field: F` (C = catatan berubah, F = jumlah field berubah).
7. Kode keluar 1 bila ada perbedaan (hanya kiri, hanya kanan, atau field berubah), 0 bila kedua ledger sama, 2 bila ledger tidak ada.

## Bentuk laporan

```
== Bandingkan ledger a.jsonl vs b.jsonl (4 + 4 catatan)
   [2] gap: pakai SDK X -> pakai SDK Y
   [2] decision: skill -> patch
   [2] target: pakai-sdk-x -> pakai-sdk-y
   [2] confidence: B -> A
   [2] date: 2026-12-05 -> 2026-12-06
   [2] note: - -> baru
   [6] hanya di kiri: 2026-12-05  gap=hanya kiri  decision=skill  target=kiri  confidence=B  note=-
   [7] hanya di kanan: 2026-12-05  gap=hanya kanan  decision=skill  target=kanan  confidence=B  note=-

== Ringkasan
   catatan: 4 + 4 | hanya kiri: 1 | hanya kanan: 1 | berubah: 1 | field: 6
```

Kedua ledger sama:

```
== Bandingkan ledger a.jsonl vs b.jsonl (2 + 2 catatan)
   tidak ada perbedaan

== Ringkasan
   catatan: 2 + 2 | hanya kiri: 0 | hanya kanan: 0 | berubah: 0 | field: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; perbandingan ini hanya membaca kedua ledger.
- Jangan membandingkan field di luar `gap`, `decision`, `target`, `confidence`, `date`, dan `note`; perubahan `sources`, `verified`, atau `v` bukan perbedaan.
- Jangan mengurutkan laporan menurut urutan baris di berkas; urutkan menurut id, id angka dulu lalu id teks.
- Jangan menampilkan entri tanpa id atau kemunculan id ganda selain yang pertama; entri itu tidak dibandingkan.
- Jangan menyembunyikan baris JSON rusak; sebutkan di jawaban.
- Jangan lupa kode keluar 1 bila ada perbedaan, 0 bila sama, dan 2 bila ledger tidak ada.
