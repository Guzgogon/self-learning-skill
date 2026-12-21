# Prosedur: menyusun laporan belajar lengkap sebagai Markdown dari ledger

Padanan dari `scripts/ledger_report.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas laporan lewat `--out` (direktori induk dibuat bila belum ada). Tanpa `--out`, laporan yang sama dicetak ke stdout. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menyusun satu laporan Markdown belajar berisi empat bagian: `## Temuan` (temuan keutuhan catatan), `## Kemajuan` (rekap kemajuan per bulan), `## Perbaikan` (rencana perbaikan yang bisa dirapikan), dan `## Ringkasan`.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban.
2. Bagian `## Temuan`: tulis semua temuan keutuhan catatan urut id seperti di [ledger-lint.md](ledger-lint.md), tiap temuan satu butir `- [<id>] <pesan>`; tanpa temuan tulis `tidak ada temuan`.
3. Bagian `## Kemajuan`: untuk tiap bulan urut dari terlama, tulis subbagian `### <bulan> (<N> catatan)` lalu:
   - `- celah yang dipelajari:` dengan satu baris `  - <celah>  [<keputusan> -> <target>]` per catatan (celah kosong ditulis `-`, target kosong `-`);
   - `- keputusan: skill=<n> | patch=<n> | memory=<n> | none=<n>`;
   - `- keyakinan: A=<n> | B=<n> | C=<n> | U=<n>`;
   - `- Skill yang targetnya berubah: <daftar dipisah koma atau ->` (target Skill yang decision-nya `patch`, atau target Skill yang sudah punya catatan sejak bulan sebelumnya).
   Tanpa catatan sama sekali → `belum ada catatan`.
4. Bagian `## Perbaikan`: tulis rencana perbaikan yang bisa dirapikan urut id seperti di [ledger-repair.md](ledger-repair.md), tiap rencana satu butir `- [<id>] <rencana>`; tanpa rencana tulis `tidak ada rencana perbaikan`.
5. Bagian `## Ringkasan`: tulis `catatan: N | temuan: F | rencana: R | bulan: M` (N = semua catatan terbaca, F = temuan, R = rencana, M = jumlah bulan di bagian Kemajuan).
6. Tanpa `--out`, cetak laporan lengkap ke stdout. Dengan `--out <berkas>`, tulis laporan yang sama ke berkas itu (direktori induk dibuat bila belum ada) lalu cetak `Laporan belajar: <berkas> (<N> catatan | <F> temuan | <R> rencana)`; stdout tidak memuat isi laporan. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>` dan jangan mengklaim berkas ditulis. `--out` tidak mengubah ledger asal.

## Bentuk laporan

```
# Laporan Belajar Ledger

Ledger: .learning/ledger.jsonl (2 catatan)

## Temuan

- [2] target kosong untuk decision skill

## Kemajuan

### 2026-12 (2 catatan)

- celah yang dipelajari:
  - pakai  SDK  [skill -> pakai-sdk-x]
  - pakai SDK X  [skill -> -]
- keputusan: skill=2 | patch=0 | memory=0 | none=0
- keyakinan: A=0 | B=2 | C=0 | U=0
- Skill yang targetnya berubah: -

## Perbaikan

- [1] gap: pakai  SDK -> pakai SDK
- [2] decision: skill -> none (target kosong)

## Ringkasan

catatan: 2 | temuan: 1 | rencana: 2 | bulan: 1
```

Ledger kosong:

```
# Laporan Belajar Ledger

Ledger: .learning/ledger.jsonl (0 catatan)

## Temuan

tidak ada temuan

## Kemajuan

belum ada catatan

## Perbaikan

tidak ada rencana perbaikan

## Ringkasan

catatan: 0 | temuan: 0 | rencana: 0 | bulan: 0
```

Dengan `--out`, stdout hanya memuat `Laporan belajar: <berkas> (<N> catatan | <F> temuan | <R> rencana)`.

## Batas

- Jangan menulis ledger asal; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan mencetak laporan lengkap ke stdout saat `--out` dipakai; stdout hanya memuat baris `Laporan belajar: ...`.
- Jangan mengisi bagian `Perbaikan` dengan temuan yang tidak bisa dirapikan (mis. `gap` kosong atau nilai `decision`/`confidence` di luar daftar sah) atau menebak nilainya.
- Jangan mengubah atau mengosongkan bagian `Temuan` selain memakai aturan `ledger_lint`.
- Jangan menyembunyikan baris JSON rusak; sebutkan di jawaban.
- Jangan mengklaim berkas laporan sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
- Jangan mencetak laporan atau membuat direktori induk bila ledger tidak ada; sampaikan `[GAGAL] ledger tidak ditemukan: <lokasi>`.
