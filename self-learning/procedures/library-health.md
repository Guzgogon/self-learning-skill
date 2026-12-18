# Prosedur: papan kesehatan pustaka Skill

Padanan dari `scripts/library_health.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas. Rujukan tiap pemeriksaan: validasi di [skill-scaffold.md](skill-scaffold.md), audit sumber di [source-audit.md](source-audit.md), saran arsip di [stale-skills.md](stale-skills.md), pasangan mirip di [skill-index.md](skill-index.md).

Tujuan: satu papan per Skill berisi semua temuan dari keempat pemeriksaan, diurutkan dari yang paling menghambat, dan tiap temuan menyebut aksi yang bisa dijalankan berikutnya.

## Urutan temuan (paling menghambat dulu)

1. validasi ERROR
2. validasi WARNING
3. sumber: tanpa sumber
4. sumber: keyakinan U
5. sumber: tanpa tanggal
6. sumber: kedaluwarsa
7. arsip: draft
8. arsip: sumber usang atau catatan lama
9. mirip: GABUNG
10. mirip: SEMPIT

## Langkah

1. Direktori pustaka yang diberikan harus ada; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati.
2. Baca `.learning/ledger.jsonl` bila ada; baris rusak dilewati.
3. Susun daftar Skill pustaka beserta nama, deskripsi, dan kata kuncinya, lalu hitung pasangan mirip dengan aturan di [skill-index.md](skill-index.md) (Jaccard ≥ 0.35 ditandai, ≥ 0.60 GABUNG, di antaranya SEMPIT).
4. Untuk setiap Skill, kumpulkan temuan dari keempat pemeriksaan:
   - **validasi** — satu temuan untuk tiap ERROR dan tiap WARNING, dengan pesan apa adanya dari [skill-scaffold.md](skill-scaffold.md);
   - **sumber** — untuk tiap baris `## Sumber` yang ditandai menurut [source-audit.md](source-audit.md), satu temuan; detailnya memuat klaim, daftar alasan, dan usulan pemeriksaan baris itu;
   - **arsip** — tiap tanda menurut [stale-skills.md](stale-skills.md) (draft, sumber usang, catatan lama) menjadi satu temuan;
   - **mirip** — untuk tiap pasangan yang melibatkan Skill ini, satu temuan GABUNG atau SEMPIT, dengan nama Skill pasangannya dan skornya.
5. Urutkan temuan tiap Skill menurut urutan di atas; di dalam tingkat yang sama urut abjad detail.
6. Cetak satu papan per Skill:
   - ada temuan → tiap temuan ditulis `[<jenis>] <detail>` lalu baris `aksi: <aksi berikutnya>`;
   - tidak ada temuan → `[OK] tidak ada temuan`.
7. Aksi berikutnya per jenis temuan:
   - validasi → `python scripts/validate_skill.py <dir-skill>`
   - sumber → `python scripts/source_audit.py <dir-skill>`
   - arsip draft → `python scripts/promote.py <dir-skill> bila siap, atau arsipkan`
   - arsip lain → `python scripts/stale_skills.py <pustaka>`
   - mirip GABUNG → `python scripts/skill_merge.py <dir-a> <dir-b> --name <nama-baru>`
   - mirip SEMPIT → `python scripts/skill_index.py <pustaka>` (persempit salah satu deskripsi)
8. Akhiri dengan ringkasan: `Skill | dengan temuan | temuan`.

## Bentuk laporan

```
== Pustaka ~/.claude/skills (2 Skill)

== skill-rusak
   [validasi] ERROR frontmatter.description mengandung tag mirip XML
      aksi: python scripts/validate_skill.py ~/.claude/skills/skill-rusak
   [sumber] Klaim U [U] — buka ulang https://docs.example/u lalu perbarui tanggal dan versi
      aksi: python scripts/source_audit.py ~/.claude/skills/skill-rusak
   [arsip] draft: belum pernah dipromosikan
      aksi: python scripts/promote.py ~/.claude/skills/skill-rusak bila siap, atau arsipkan

== skill-sehat
   [OK] tidak ada temuan

== Ringkasan
   Skill: 2 | dengan temuan: 1 | temuan: 3
```

## Batas

- Jangan mengubah berkas apa pun saat menyusun papan; semua temuan adalah bahan untuk user.
- Jangan menyembunyikan temuan urutan atas; urutan harus tetap dari yang paling menghambat.
- Jangan mengaku sudah menjalankan aksi yang tertulis di baris `aksi:`; itu usulan langkah berikutnya.
- Jangan menggabungkan temuan dari Skill lain ke papan sebuah Skill.
