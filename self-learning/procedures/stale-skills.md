# Prosedur: saran pengarsipan Skill yang lama

Padanan dari `scripts/stale_skills.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas — tidak memindahkan, mengganti nama, menghapus, atau mengubah apa pun. Format entri ledger ada di [ledger.md](ledger.md); cara membaca tabel `## Sumber` ada di [source-audit.md](source-audit.md); cara membaca frontmatter di [skill-scaffold.md](skill-scaffold.md).

Tujuan: menemukan Skill yang layak dipertimbangkan untuk diarsipkan atau digabungkan, dan menyampaikan usulannya ke user.

## Langkah

1. Direktori pustaka yang diberikan harus ada; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati.
2. Baca `.learning/ledger.jsonl` bila ada (format di [ledger.md](ledger.md)); baris rusak dilewati dan disebut.
3. Untuk setiap Skill, baca `SKILL.md` lalu nilai tiga tanda:
   - **`draft`** — kata pertama baris `Status:` adalah `draft` (belum pernah dipromosikan).
   - **`sumber usang`** — tabel `## Sumber` punya baris data dan **semua** barisnya berlabel `U` atau tanggalnya lebih dari 90 hari (atau ambang `--max-age` yang diminta user). Baris tanpa tanggal yang sah tidak dihitung "lewat 90 hari", jadi membuat syarat ini gagal; tabel tanpa baris data juga tidak memenuhi syarat ini.
   - **`catatan lama`** — tidak ada entri ledger yang `target`-nya sama dengan nama Skill (atau nama direktorinya) dengan `date`/`verified` dalam N bulan terakhir (default 6 bulan). Belum punya entri sama sekali juga termasuk.
4. Tampilkan hanya Skill yang punya sedikitnya satu tanda; tiap tanda ditulis satu baris `[<label>] <detail>`, mis. `[catatan lama] tidak ada catatan baru sejak 6 bulan (terakhir 2026-01-05)`.
5. Untuk setiap Skill yang ditandai, tulis usulan: `arsipkan (setelah persetujuan user) atau gabungkan dengan Skill mirip; belum ada berkas yang dipindahkan`.
6. Akhiri dengan ringkasan: `Skill | ditandai | draft | sumber usang | catatan lama`.

## Bentuk laporan

```
== Pustaka ~/.claude/skills

== skill-lama
   [draft] belum pernah dipromosikan
   [sumber usang] semua 2 klaim berlabel U atau lewat 90 hari
   [catatan lama] tidak ada catatan baru sejak 6 bulan (terakhir 2020-01-01)
   usulan: arsipkan (setelah persetujuan user) atau gabungkan dengan Skill mirip; belum ada berkas yang dipindahkan

== Ringkasan
   Skill: 3 | ditandai: 1 | draft: 1 | sumber usang: 1 | catatan lama: 1
```

## Batas

- Jangan memindahkan, mengganti nama, menghapus, atau mengubah berkas apa pun; skrip ini hanya memberi saran.
- Jangan menandai Skill hanya karena statusnya `trial` atau `stable` tanpa tanda lain.
- Jangan menganggap tanggal yang hilang atau tidak sah sebagai "lewat 90 hari".
- Jangan menyarankan penghapusan permanen; sebut arsip atau gabung, dan tunggu persetujuan user.
