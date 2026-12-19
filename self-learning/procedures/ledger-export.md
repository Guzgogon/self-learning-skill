# Prosedur: mengekspor seluruh catatan ledger sebagai halaman Markdown bertabel

Padanan dari `scripts/ledger_export.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`, bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menulis seluruh catatan ledger sebagai satu halaman Markdown bertabel — untuk dibaca, ditempel, atau disimpan sebagai satu berkas; dengan `--from`/`--to` tabel dibatasi ke catatan dalam rentang tanggal.

## Langkah

1. Tanggal batas yang diberikan harus berformat `YYYY-MM-DD`; tidak sah → `[GAGAL] tanggal --from tidak sah: <nilai> (pakai YYYY-MM-DD)` atau `[GAGAL] tanggal --to tidak sah: <nilai> (pakai YYYY-MM-DD)`, lalu berhenti.
2. Bila kedua batas diberi dan `--from` lebih besar dari `--to` → `[GAGAL] batas terbalik: --from <from> lebih dari --to <to>` dan berhenti.
3. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati (disebut sebagai peringatan). Ledger kosong → `Belum ada catatan di <lokasi>` dan jangan menulis berkas.
4. Bila `--from` atau `--to` diberi, ambil hanya entri yang tanggalnya di antara kedua batas (inklusif); tanggal entri diambil dari `date` lalu `verified`, dan entri yang tidak punya tanggal sah tidak masuk rentang. Batas boleh salah satu saja. Tanpa batas, seluruh catatan tetap diambil seperti biasa.
5. Susun halaman Markdown: judul `# Ekspor Ledger`, baris `Ledger: <lokasi> (<N> catatan)`, lalu tabel dengan kolom `id | tanggal | keputusan | target | keyakinan | celah | catatan` dan baris pemisah `|---|---|---|---|---|---|---|`. Rentang tanpa catatan menghasilkan tabel tanpa baris data (`(0 catatan)`).
6. Tiap catatan satu baris tabel dengan urutan kolom itu. Isi sel: spasi berurutan dirapikan jadi satu spasi, tanda pipa `|` di-escape menjadi `\|` agar tabel tetap utuh, dan sel kosong ditulis `-`. Baris tanpa objek JSON dilewati.
7. Tanpa `--out`, cetak halaman Markdown itu ke stdout dan berhenti.
8. Dengan `--out <berkas>`, tulis halaman ke berkas itu; buat direktori induknya bila belum ada. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>` dan jangan mengklaim berkas sudah ditulis.
9. Setelah berhasil menulis, sebutkan hasilnya di layar: `Ekspor ledger: <N> catatan`, `   berkas: <berkas>`, dan `   direktori: <direktori tujuan>` (N = catatan yang masuk tabel).

## Bentuk laporan

Halaman Markdown (juga yang dicetak ke stdout tanpa `--out`):

```
# Ekspor Ledger

Ledger: .learning/ledger.jsonl (2 catatan)

| id | tanggal | keputusan | target | keyakinan | celah | catatan |
|---|---|---|---|---|---|---|
| 1 | 2026-12-05 | skill | pakai-sdk-x | B | pakai SDK X | cek ulang |
| 2 | 2026-12-10 | patch | baca-pdf | A | membaca PDF | - |
```

Di layar setelah `--out laporan/ledger.md`:

```
Ekspor ledger: 2 catatan
   berkas: laporan/ledger.md
   direktori: /path/ke/laporan
```

Rentang tanggal (`--from 2026-12-01 --to 2026-12-31`) hanya memuat baris yang tanggalnya di rentang itu; batas `--from` dan `--to` inklusif. Rentang tanpa catatan menghasilkan halaman dengan `Ledger: <lokasi> (0 catatan)` tanpa baris data, dan `--out` melaporkan `Ekspor ledger: 0 catatan`.

## Batas

- Ledger hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan memotong batas di luar tanggalnya sendiri: `--from` dan `--to` sama-sama inklusif, dan entri tanpa tanggal sah tidak masuk rentang.
- Jangan menulis berkas bila ledger kosong atau tidak ada, atau bila tanggal batas tidak sah atau batas terbalik; sampaikan pesannya lebih dulu.
- Jangan membiarkan tanda pipa di dalam sel memecah tabel; escape menjadi `\|`, dan tulis sel kosong sebagai `-`.
- Jangan menyusun ulang atau menggabungkan catatan; satu catatan satu baris tabel, urut seperti di ledger.
- Jangan membuat direktori induk hanya untuk ekspor ke stdout; buat hanya bila `--out` diberi dan belum ada.
- Jangan mengklaim berkas sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
