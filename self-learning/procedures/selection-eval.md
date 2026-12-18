# Prosedur: menilai pemilihan Skill dari deskripsinya

Padanan dari `scripts/selection_eval.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas. Kata kunci dan daftar kata umum sama persis dengan [skill-index.md](skill-index.md); format kasus ada di [../reference/eval-format.md](../reference/eval-format.md).

Tujuan: menguji pemilihan Skill tanpa model, murni dari kata kunci query dan kata kunci deskripsi — menemukan kasus `should_trigger=true` yang dimenangkan Skill lain, dan kasus `should_trigger=false` yang ikut terpicu.

## Langkah

1. Kumpulkan Skill di direktori pustaka: anak direktori yang berisi `SKILL.md` (lainnya dilewati). Untuk setiap Skill:
   - nama = `name` di frontmatter atau nama direktori;
   - deskripsi = `description` dengan spasi berurutan dirapikan;
   - kata kunci = kata `a-z0-9` dari nama (tanda hubung jadi spasi) dan deskripsi, huruf kecil, buang kata kurang dari 3 huruf dan kata umum persis seperti daftar di [skill-index.md](skill-index.md).
2. Kumpulkan kasus: baca `evals/evals.json` setiap Skill. Hanya kasus yang punya `should_trigger` (`true` atau `false`) yang dinilai; kasus tanpa `should_trigger` dilewati. Evals yang tidak bisa dibaca dilaporkan `[GAGAL]` dan tidak dihitung.
3. Untuk setiap kasus:
   - susun kata kunci query dari teks `query` dengan aturan langkah 1;
   - skor tiap Skill = kemiripan Jaccard = kata kunci bersama ÷ kata kunci gabungan (query dan Skill); 0 bila gabungannya kosong;
   - urutkan Skill dari skor terbesar; skor di atas 0 dianggap terpicu.
4. Kasus `should_trigger=true`; Skill yang diharapkan = entri pertama `skills` (atau nama pemilik evals bila kosong):
   - ada Skill lain dengan skor lebih tinggi dari Skill yang diharapkan → `[SALAH PILIH]`, sebut nama dan skor keduanya;
   - tidak ada satu pun Skill berskor di atas 0 → `[TIDAK TERPICU]`;
   - selain itu → `[BENAR]`, sebut Skill yang diharapkan dan skornya.
5. Kasus `should_trigger=false`:
   - ada Skill berskor di atas 0 → `[IKUT TERPICU]`, sebut sampai tiga nama teratas dengan skornya;
   - tidak ada → `[BENAR]`.
6. Akhiri dengan ringkasan: `Skill | kasus ber- should_trigger | benar | salah pilih | ikut terpicu | tidak terpicu`.

## Bentuk laporan

```
== Pustaka ~/.claude/skills (2 Skill)

== baca-pdf
   [SALAH PILIH] Tolong kompres gambar PNG ini agar kecil.  should_trigger=true -> kompres-gambar (0.38) lebih tinggi dari baca-pdf (0.00)
   [IKUT TERPICU] Gabungkan dua tabel Excel ini jadi satu.  should_trigger=false -> baca-pdf (0.11)

== Ringkasan
   Skill: 2 | kasus ber- should_trigger: 2 | benar: 0 | salah pilih: 1 | ikut terpicu: 1 | tidak terpicu: 0
```

## Batas

- Ini heuristik kata kunci, bukan simulasi model: skor 0 berarti tidak ada kata kunci yang sama, bukan vonis bahwa Skill tidak berguna.
- Jangan mengubah deskripsi atau `evals/evals.json` saat menilai; temuan adalah bahan untuk user.
- Jangan mengaku sudah menjalankan model atau eval probe; yang dijalankan hanya perbandingan kata kunci.
- Kasus tanpa `should_trigger` tidak dinilai di sini; jangan menambahkannya ke ringkasan.
