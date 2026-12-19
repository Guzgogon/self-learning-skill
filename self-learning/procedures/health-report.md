# Prosedur: menulis laporan kesehatan pustaka sebagai Markdown

Padanan dari `scripts/health_report.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas Skill asal; satu-satunya berkas yang ditulis adalah laporan di lokasi tujuan bila user memintanya. Aturan temuan tiap Skill ada di [library-health.md](library-health.md).

Tujuan: menulis papan kesehatan pustaka sebagai satu laporan Markdown — satu bagian per Skill berisi temuannya dan aksi berikutnya, ditutup ringkasan di akhir.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti. Nilai `--months` dan `--max-age` tidak boleh negatif.
2. Untuk tiap Skill (anak direktori berisi `SKILL.md`, urut nama direktori), kumpulkan temuan papan kesehatan dengan aturan [library-health.md](library-health.md): validasi, audit baris `## Sumber`, saran arsip, dan pasangan mirip, urut dari yang paling menghambat, dengan aksi berikutnya untuk tiap temuan. Bulan ledger dan umur maksimum sumber mengikuti nilai yang user beri (default 6 bulan dan 90 hari).
3. Susun laporan Markdown:
   - judul `# Laporan Kesehatan Pustaka`, lalu baris `Pustaka: <dir> (<N> Skill)`;
   - bila pustaka kosong, tulis `tidak ada direktori berisi SKILL.md di sini`;
   - satu bagian `## <nama-skill>` per Skill: `- [OK] tidak ada temuan` bila bersih, atau `- [<jenis>] <temuan>` lalu `  - aksi: <aksi>` untuk tiap temuan;
   - bagian terakhir `## Ringkasan` dengan `Skill: N | dengan temuan: X | temuan: Y`.
4. Tanpa lokasi berkas tujuan → cetak laporan ke jawaban. Dengan lokasi berkas tujuan → tulis laporan ke berkas itu (buat direktori induknya bila belum ada), lalu laporkan `Laporan kesehatan: <path> (<N> Skill | <M> temuan)`.
5. Bila berkas tujuan tidak bisa ditulis → sampaikan `[GAGAL] gagal menulis <path>: <alasan>`.

## Bentuk laporan

```
# Laporan Kesehatan Pustaka

Pustaka: ~/.claude/skills (2 Skill)

## baca-pdf

- [OK] tidak ada temuan

## kompres-pdf

- [arsip] draft: belum pernah dipromosikan
  - aksi: python scripts/promote.py ~/.claude/skills/kompres-pdf bila siap, atau arsipkan
- [arsip] catatan lama: tidak ada catatan di ledger untuk target ini
  - aksi: python scripts/stale_skills.py ~/.claude/skills

## Ringkasan

Skill: 2 | dengan temuan: 1 | temuan: 2
```

Bila ditulis ke berkas: `Laporan kesehatan: laporan.md (2 Skill | 2 temuan)`

## Batas

- Jangan mengubah berkas Skill asal; hanya laporan di lokasi tujuan yang ditulis.
- Jangan menulis temuan dengan aturan sendiri; pakai temuan papan kesehatan yang sudah ada.
- Jangan menghilangkan bagian `[OK] tidak ada temuan` atau bagian `## Ringkasan` dari laporan.
- Jangan mengklaim laporan sudah ditulis bila berkas tujuan gagal ditulis; sampaikan kegagalannya.
- Jangan memakai nilai `--months` atau `--max-age` yang negatif; sampaikan kegagalannya.
