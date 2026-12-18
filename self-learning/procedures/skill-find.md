# Prosedur: mencari Skill yang cocok untuk satu pertanyaan

Padanan dari `scripts/skill_find.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas. Kata kunci dan kata umum sama persis dengan [skill-index.md](skill-index.md) dan [selection-eval.md](selection-eval.md).

Tujuan: memilih Skill untuk satu tugas dengan bukti kata kunci tertinggi — nama, skor, dan lokasi berkasnya — bukan menebak.

## Langkah

1. Direktori pustaka yang diberikan harus ada; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati. Rapikan spasi query; query kosong → sampaikan dan berhenti.
2. Untuk setiap Skill di pustaka, susun kata kunci dengan aturan di [skill-index.md](skill-index.md): kata `a-z0-9` dari nama (tanda hubung jadi spasi) dan deskripsi, huruf kecil, buang kata kurang dari 3 huruf dan kata umum dari daftar di sana.
3. Susun kata kunci query dengan aturan yang sama.
4. Skor tiap Skill = kemiripan Jaccard = kata kunci bersama ÷ kata kunci gabungan (query dan Skill); 0 bila gabungannya kosong.
5. Urutkan Skill dari skor terbesar; hanya Skill dengan skor di atas nol yang ditampilkan. Ambil paling banyak 5, atau jumlah yang diminta user.
6. Tampilkan tiap kecocokan: nomor urut, skor dua desimal, nama Skill, lalu baris `lokasi: <pustaka>/<direktori-skill>/SKILL.md`.
7. Tidak ada Skill berskor di atas nol → tulis `tidak ada Skill yang cocok dengan kata kunci query`, tanpa daftar kosong.
8. Akhiri dengan ringkasan: `Skill | cocok | ditampilkan`.

## Bentuk laporan

```
== Pustaka ~/.claude/skills (2 Skill)
   query: ekstrak teks tabel PDF

   1. [0.50] baca-pdf
      lokasi: ~/.claude/skills/baca-pdf/SKILL.md
   2. [0.11] olah-pdf
      lokasi: ~/.claude/skills/olah-pdf/SKILL.md

== Ringkasan
   Skill: 2 | cocok: 2 | ditampilkan: 2
```

## Batas

- Ini heuristik kata kunci, bukan simulasi model: skor kecil bukan berarti Skill tidak berguna, dan skor nol berarti tidak ada kata kunci yang sama.
- Jangan mengubah berkas apa pun; pencarian hanya membaca deskripsi dan `SKILL.md`.
- Jangan menampilkan Skill berskor nol, dan jangan mengarang nama atau lokasi berkas.
- Jangan memilih Skill hanya dari namanya bila skor deskripsinya nol; sebutkan bahwa tidak ada kecocokan.
