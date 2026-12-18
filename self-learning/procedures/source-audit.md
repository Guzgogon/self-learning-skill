# Prosedur: audit baris sumber Skill

Padanan dari `scripts/source_audit.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas. Aturan tabel sumber ada di [../reference/skill-authoring.md](../reference/skill-authoring.md); cara membaca frontmatter ada di [skill-scaffold.md](skill-scaffold.md).

Tujuan: menemukan klaim di tabel `## Sumber` yang belum terbukti, tanpa sumber, tanpa tanggal, atau sudah lewat 90 hari, lalu mengusulkan cara memeriksa ulangnya.

## Langkah

1. Direktori pustaka yang diberikan harus ada; bukan direktori → sampaikan dan berhenti. Anak direktori tanpa `SKILL.md` dan berkas biasa dilewati.
2. Untuk setiap Skill, baca `SKILL.md` dan cari bagian dengan judul `## Sumber` (atau `Sources` / `Provenance`).
   - Bagian tidak ada → tulis `(bagian '## Sumber' tidak ada)`.
   - Tabel tanpa baris data → tulis `(tabel '## Sumber' kosong)`.
3. Baca header tabel untuk memetakan kolom: klaim/claim, sumber/source, tanggal/date, keyakinan/confidence. Bila header tak terbaca, pakai urutan kolom cadangan: 0 klaim, 1 sumber, 2 tanggal, 4 keyakinan.
4. Untuk setiap baris data, tandai bila memenuhi salah satu:
   - keyakinan `U` (huruf besar, setelah membuang backtick/garis miring);
   - sumber kosong, `-`, `—`, atau masih placeholder `<...>`;
   - tanggal kosong, `-`, placeholder `<...>`, atau bukan tanggal `YYYY-MM-DD` yang sah;
   - tanggal lebih dari 90 hari sebelum hari ini (atau ambang yang diminta user).
5. Untuk setiap baris yang ditandai, cetak alasannya, sumber/tanggal/keyakinan apa adanya, lalu satu usulan:
   - sumber berupa URL (`http://` / `https://`) → `buka ulang <url> lalu perbarui tanggal dan versi`;
   - sumber berupa perintah/probe → `jalankan ulang probe: <sumber>`;
   - sumber belum ada → `belum ada sumber: cari URL sumber primer untuk klaim "<klaim>" atau tulis perintah probe yang membuktikannya`.
6. Akhiri dengan ringkasan: `Skill: N | baris: M | ditandai: F | U: | tanpa sumber: | tanpa tanggal: | kedaluwarsa:`. Satu baris bisa dihitung di lebih dari satu kategori.

## Bentuk laporan

```
== Pustaka ~/.claude/skills

== contoh-skill
   [U] Klaim U
      sumber: https://docs.example/u | tanggal: 2026-12-18 | keyakinan: U
      usulan: buka ulang https://docs.example/u lalu perbarui tanggal dan versi
   [tanpa sumber, tanpa tanggal] <klaim>
      sumber: <URL/sumber primer> | tanggal: <YYYY-MM-DD> | keyakinan: <A/B/C/U>
      usulan: belum ada sumber: cari URL sumber primer untuk klaim "<klaim>" atau tulis perintah probe yang membuktikannya
   [kedaluwarsa (200 hari)] Klaim lama
      sumber: python -c 'print(1)' | tanggal: 2026-06-01 | keyakinan: A
      usulan: jalankan ulang probe: python -c 'print(1)'

== Ringkasan
   Skill: 1 | baris: 3 | ditandai: 3 | U: 1 | tanpa sumber: 1 | tanpa tanggal: 1 | kedaluwarsa: 1
```

## Batas

- Jangan mengubah `SKILL.md` saat mengaudit; usulan adalah bahan untuk user.
- Jangan menandai baris yang tanggalnya masih dalam ambang, kecuali keyakinannya `U` atau ada bagian lain yang kurang.
- Jangan mengaku sudah menjalankan probe atau membuka URL hanya karena mengusulkannya.
- Baris yang lolos tidak perlu ditampilkan; jangan memotong daftar yang ditandai agar terlihat lebih baik.
