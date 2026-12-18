# Prosedur: menjalankan eval

Padanan dari `scripts/run_evals.py` untuk agent tanpa eksekusi kode. Agent membaca `evals/evals.json` dan menilai sendiri check yang bisa dinilai tanpa menjalankan proses; perintah yang butuh shell dilaporkan sebagai tidak dapat dijalankan, bukan dianggap lulus.

Format check dan arti tiap field ada di [../reference/eval-format.md](../reference/eval-format.md).

## Langkah

1. Kumpulkan direktori Skill: path yang diberikan (bila berisi `evals/evals.json`), atau anak-anaknya satu tingkat yang berisi `evals/evals.json`.
2. Baca setiap `evals.json`. Bila bukan JSON yang sah atau bukan daftar, laporkan sebagai GAGAL dan lanjut ke Skill berikutnya.
3. Untuk setiap kasus, jalankan semua `checks`. Kasus tanpa `checks` berstatus **MANUAL** — bukan lulus.
4. Laporkan per kasus, lalu ringkasan.

## Menilai tiap jenis check

| `type` | Cara menilai tanpa shell |
|---|---|
| `file_exists` | `path` relatif terhadap direktori kerja; ada atau tidak |
| `file_contains` | baca berkasnya, cari `text` sebagai substring persis |
| `not_contains` | kebalikannya: substring tidak boleh ada |
| `structure` tanpa `command` | jalankan prosedur validasi di [skill-scaffold.md](skill-scaffold.md) |
| `structure` dengan `command` | **tidak dapat dijalankan** di sini |
| `probe` | **tidak dapat dijalankan** di sini |

Untuk `probe` dan `structure` ber-`command`: jangan menebak hasilnya. Tandai kasusnya `TIDAK DIJALANKAN`, salin perintahnya, dan sarankan user menjalankannya. Agent tanpa shell yang mengaku "lulus" di sini merusak seluruh gunanya eval.

## Bentuk laporan

```
== memproses-pdf  (3 kasus)
   [LULUS] Ambil semua tabel dari laporan.pdf lalu simpan ke CSV.
   [GAGAL] laporan.pdf ini hasil scan, teksnya tidak bisa dikopi.
      file_contains: catatan.md tidak memuat 'OCR'
   [MANUAL] Gabungkan dua tabel Excel ini.
      tanpa checks mesin: nilai 'expected_behavior'-nya secara manual

== Ringkasan
   kasus: 3 | lulus: 1 | gagal: 1 | manual: 1 | tidak dijalankan: 0
   check: 2 dijalankan | 1 gagal
```

Sebutkan satu baris per check yang gagal, dengan alasannya. Yang lulus cukup ditandai di baris kasus.

## Laporan pemilihan

Untuk kasus yang punya `should_trigger`, laporkan terpisah saat diminta:

```
== Pemilihan Skill (kasus ber- should_trigger)
   [TERUJI] memproses-pdf  should_trigger=true   1 check  Ambil semua tabel dari laporan.pdf
   [BELUM]  memproses-pdf  should_trigger=false  tanpa checks  Gabungkan dua tabel Excel

== Ringkasan
   ber- should_trigger: 2 | teruji mesin: 1 | belum teruji: 1
```

Kasus `BELUM` hanya bisa dinilai manusia. Catat hasilnya sebelum status Skill dinaikkan.

## Batas

- Jangan mengubah `evals.json` saat menjalankan eval. Kalau kasusnya salah, itu temuan untuk user, bukan izin memperbaiki di tengah jalan.
- Jangan menambah kasus baru untuk membuat ringkasan tampak lebih baik.
- Satu kasus MANUAL tidak boleh dihitung sebagai lulus dalam ringkasan.
