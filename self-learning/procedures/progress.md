# Prosedur: rekap kemajuan belajar per bulan

Padanan dari `scripts/progress.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`, bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menjawab "apa yang sudah saya pelajari bulan ini" dalam satu rekap, tanpa membaca JSONL satu per satu; rekap yang sama bisa ditulis sebagai berkas Markdown lewat `--out <berkas>`.

## Langkah

1. Baca semua entri ledger. Baris yang bukan JSON sah dilewati dan disebut di jawaban. Ledger tidak ada atau kosong → `Belum ada catatan di <lokasi>` dan berhenti.
2. Kelompokkan entri per bulan dari tujuh karakter pertama `date` (`YYYY-MM`). Entri tanpa `date` yang sah masuk kelompok `(tanpa tanggal)`.
3. Untuk setiap bulan, hitung empat hal:
   - **celah yang dipelajari** — setiap `gap` beserta `[<decision> -> <target>]`; target kosong ditulis `-`.
   - **keputusan** — jumlah `skill`, `patch`, `memory`, `none`; keempat kunci selalu muncul walau nol.
   - **sebaran keyakinan** — jumlah `A`, `B`, `C`, `U`; keempat kunci selalu muncul walau nol.
   - **Skill yang targetnya berubah** — target Skill (entri ber-`decision` `skill` atau `patch`) yang `decision`-nya `patch`, atau yang sudah punya catatan Skill sejak bulan sebelumnya. Urutkan entri dari yang paling lama supaya "bulan sebelumnya" dihitung benar. Target memori (`decision` `memory`) tidak masuk daftar ini.
4. Cetak bulan urut dari yang terlama. Bila user meminta satu bulan (`YYYY-MM`), cetak hanya bulan itu; bulan tanpa catatan → `Belum ada catatan untuk bulan <YYYY-MM> di <lokasi>`.
5. Akhiri dengan `Ringkasan: N catatan di M bulan` (N = catatan yang ditampilkan, M = bulan yang ditampilkan).
6. Bila user memberi berkas tujuan (`--out <berkas>`), tulis rekap yang sama sebagai berkas Markdown: judul `# Laporan Kemajuan Belajar`, baris `Ledger: <lokasi>`, satu bagian `## <bulan> (<N> catatan)` per bulan berisi `- celah yang dipelajari:` dengan satu sub-butir per celah, `- keputusan:`, `- keyakinan:`, dan `- Skill yang targetnya berubah:`, lalu `## Ringkasan` berisi `catatan: <N> | bulan: <M>`. Dengan `--month`, hanya bulan itu yang ditulis. Buat direktori induknya bila belum ada. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>`.
7. Keluaran stdout tidak berubah ketika `--out` dipakai: rekap tetap dicetak ke stdout seperti tanpa `--out`, tanpa baris tambahan untuk pemberitahuan berkas ditulis.

## Bentuk laporan

```
== 2026-11 (2 catatan)
   celah yang dipelajari:
      - nama parameter timeout SDK X  [skill -> pakai-sdk-x]
      - versi Python proyek  [memory -> env:python]
   keputusan: skill=1 | patch=0 | memory=1 | none=0
   keyakinan: A=0 | B=1 | C=1 | U=0
   Skill yang targetnya berubah: -

== 2026-12 (3 catatan)
   celah yang dipelajari:
      - endpoint ekspor berubah  [patch -> pakai-sdk-x]
      - membaca PDF hasil scan  [skill -> baca-pdf-scan]
      - sesuatu sekali pakai  [none -> -]
   keputusan: skill=1 | patch=1 | memory=0 | none=1
   keyakinan: A=1 | B=1 | C=0 | U=1
   Skill yang targetnya berubah: pakai-sdk-x

Ringkasan: 5 catatan di 2 bulan
```

Di contoh ini `pakai-sdk-x` dibuat bulan November lalu di-patch bulan Desember, jadi ia yang tercatat sebagai Skill yang targetnya berubah.

Berkas Markdown dari `--out laporan/kemajuan.md`:

```
# Laporan Kemajuan Belajar

Ledger: .learning/ledger.jsonl

## 2026-11 (2 catatan)

- celah yang dipelajari:
  - nama parameter timeout SDK X  [skill -> pakai-sdk-x]
  - versi Python proyek  [memory -> env:python]
- keputusan: skill=1 | patch=0 | memory=1 | none=0
- keyakinan: A=0 | B=1 | C=1 | U=0
- Skill yang targetnya berubah: -

## 2026-12 (3 catatan)

- celah yang dipelajari:
  - endpoint ekspor berubah  [patch -> pakai-sdk-x]
  - membaca PDF hasil scan  [skill -> baca-pdf-scan]
  - sesuatu sekali pakai  [none -> -]
- keputusan: skill=1 | patch=1 | memory=0 | none=1
- keyakinan: A=1 | B=1 | C=0 | U=1
- Skill yang targetnya berubah: pakai-sdk-x

## Ringkasan

catatan: 5 | bulan: 2
```

Keluaran stdout tetap sama persis dengan rekap biasa; `--out` tidak menambah baris apa pun di stdout.

## Batas

- Ledger hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Biarkan keluaran stdout sama persis saat `--out` dipakai; jangan menambah baris pemberitahuan "ditulis" di stdout.
- Jangan menulis berkas `--out` bila ledger kosong atau bulan yang diminta tidak punya catatan; cukup sampaikan pesannya.
- Jangan membuat direktori induk hanya untuk rekap stdout; buat hanya bila `--out` diberi dan belum ada.
- Jangan mengklaim berkas Markdown sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
- Jangan mengarang entri atau angka yang tidak ada di ledger.
- Entri tanpa `confidence` yang sah dihitung di kunci `?`, bukan dianggap `U`.
- "Target berubah" adalah catatan dari ledger, bukan penilaian kualitas Skill; jangan menambahkan saran perbaikan yang tidak diminta.
- Jangan menghitung kasus `none` sebagai Skill yang targetnya berubah.
