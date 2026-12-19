# Prosedur: menemukan (dan menghapus) catatan ledger yang kembar

Padanan dari `scripts/ledger_dedupe.py` untuk agent tanpa eksekusi kode. Ledger hanya dibaca, kecuali bila user meminta `--remove` dan tidak memakai `--check`; satu-satunya berkas yang ditulis saat itu adalah ledger itu sendiri. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menemukan catatan kembar di ledger — supaya catatan yang tercatat dua kali bisa dibersihkan tanpa menghapus catatan pertama atau mengubah urutan baris lain.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban. Ledger kosong → `Belum ada catatan di <lokasi>` dan berhenti.
2. Dua catatan dianggap kembar bila kelima field ini sama persis: `gap` (spasi berurutan dirapikan), `decision`, `target` (spasi berurutan dirapikan), `date`, dan `confidence`. Field yang berbeda walau hanya satu membuat catatan bukan kembar.
3. Untuk tiap kelompok kembar, pertahankan catatan pertama (yang lebih dulu muncul di ledger) dan tandai sisanya sebagai duplikat.
4. Cetak `== Catatan kembar <lokasi> (<N> kembar)`; tiap duplikat satu baris urut id: `   [<id-duplikat>] duplikat dari [<id-pertama>]  <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`. Tanpa kembar → `   tidak ada catatan kembar`.
5. Cetak `== Ringkasan` dan `   catatan: N | kembar: D | tersisa: S` (N = semua catatan, D = duplikat, S = catatan yang tersisa bila duplikat dibuang).
6. Tanpa `--remove`, berhenti di situ; ledger tidak disentuh.
7. Dengan `--remove` tetapi tanpa kembar → tulis `   tidak ada yang dihapus; berkas tidak disentuh` dan jangan tulis ledger.
8. Dengan `--remove --check` → tulis `   akan dihapus: <D> catatan`, `   akan ditulis: <lokasi>`, dan `   --check: tidak ada berkas yang ditulis`; jangan menulis ledger.
9. Dengan `--remove` → tulis ulang ledger tanpa baris kembar: id pertama tiap kelompok dipertahankan, id kembarnya dibuang, dan urutan baris lain tidak berubah. Setelah berhasil → tulis `   dihapus: <D> catatan` dan `   ditulis: <lokasi>`. Gagal menulis → `[GAGAL] gagal menulis <lokasi>: <alasan>` dan jangan mengklaim ledger sudah ditulis.

## Bentuk laporan

```
== Catatan kembar .learning/ledger.jsonl (2 kembar)
   [3] duplikat dari [1]  2026-12-05  gap=pakai SDK X  decision=skill  target=pakai-sdk-x  confidence=B
   [5] duplikat dari [1]  2026-12-05  gap=pakai SDK X  decision=skill  target=pakai-sdk-x  confidence=B

== Ringkasan
   catatan: 5 | kembar: 2 | tersisa: 3
```

Dengan `--remove`:

```
== Catatan kembar .learning/ledger.jsonl (2 kembar)
   [3] duplikat dari [1]  2026-12-05  gap=pakai SDK X  decision=skill  target=pakai-sdk-x  confidence=B
   [5] duplikat dari [1]  2026-12-05  gap=pakai SDK X  decision=skill  target=pakai-sdk-x  confidence=B

== Ringkasan
   catatan: 5 | kembar: 2 | tersisa: 3
   dihapus: 2 catatan
   ditulis: .learning/ledger.jsonl
```

Rencana tanpa menulis (`--remove --check`) memakai `akan dihapus` / `akan ditulis` lalu `--check: tidak ada berkas yang ditulis`.

## Batas

- Jangan menghapus catatan bila user tidak meminta `--remove`, dan jangan menulis ledger bila `--check` dipakai.
- Jangan menghapus catatan pertama tiap kelompok; yang dibuang hanya duplikatnya.
- Jangan mengubah urutan atau isi baris lain saat menulis ulang ledger.
- Jangan menganggap dua catatan kembar bila satu field berbeda, termasuk `date` atau `confidence`.
- Jangan menyembunyikan bahwa baris yang bukan JSON sah tidak ikut ditulis ulang; sebutkan itu di jawaban.
- Jangan mengklaim ledger sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.
