# Prosedur: menghapus satu catatan ledger berdasarkan id

Padanan dari `scripts/ledger_delete.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` hanya dibaca, kecuali bila user tidak memakai `--check`; satu-satunya berkas yang ditulis saat itu adalah ledger itu sendiri. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menghapus satu catatan berdasarkan id-nya — hanya baris itu yang dibuang, tanpa mengubah baris lain atau urutannya.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti.
2. Cari catatan yang `id`-nya sama dengan id yang diberikan; tidak ada → `[GAGAL] id <id> tidak ditemukan di <lokasi>` dan berhenti tanpa mengubah apa pun.
3. Keluarkan hanya catatan ber-id itu dari daftar; baris lain dan urutannya tetap.
4. Cetak `== Hapus catatan [<id>] di <lokasi>`, lalu satu baris format ringkas catatan yang dihapus: `   [<id>] <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`; target kosong ditulis `-`.
5. Cetak `== Ringkasan` dan `   catatan: <N> | tersisa: <N-1>` (N = semua catatan sebelum dihapus).
6. Bila user meminta rencana (`--check`) → tulis `   akan ditulis: <lokasi>` dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger — skrip hanya membaca berkas.
7. Tanpa `--check` → tulis ulang ledger tanpa catatan itu, lalu tulis `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Hapus catatan [2] di .learning/ledger.jsonl
   [2] 2026-12-10  gap=membaca PDF  decision=skill  target=baca-pdf  confidence=B

== Ringkasan
   catatan: 3 | tersisa: 2
   ditulis: .learning/ledger.jsonl
```

Rencana tanpa menulis (`--check`):

```
== Hapus catatan [2] di .learning/ledger.jsonl
   [2] 2026-12-10  gap=membaca PDF  decision=skill  target=baca-pdf  confidence=B

== Ringkasan
   catatan: 3 | tersisa: 2
   akan ditulis: .learning/ledger.jsonl
   --check: tidak ada berkas yang ditulis
```

## Batas

- Jangan menghapus baris lain atau mengubah urutannya; hanya catatan ber-id itu yang dibuang.
- Jangan menulis ledger bila `--check` dipakai, dan jangan mengklaim berkas sudah ditulis.
- Jangan memilih catatan pengganti bila id tidak ditemukan; sampaikan `[GAGAL] id <id> tidak ditemukan di <lokasi>`.
- Jangan menulis apa pun bila ledger tidak ada; sampaikan `[GAGAL] ledger tidak ditemukan: <lokasi>`.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
