# Prosedur: indeks pustaka Skill dan pasangan yang mirip

Padanan dari `scripts/skill_index.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis kecuali user meminta perbaikan deskripsi.

Tujuan: melihat semua Skill dalam satu direktori pustaka, dan menemukan pasangan yang kata kuncinya terlalu mirip — kandidat digabung atau kandidat deskripsinya dipersempit — beserta usulan kalimat pembeda.

## Langkah

1. Ambil direktori pustaka yang diberikan user (mis. `~/.claude/skills`). Bukan direktori → sampaikan dan berhenti.
2. Untuk setiap anak direktori yang berisi `SKILL.md` (anak tanpa `SKILL.md` dan berkas biasa dilewati):
   - baca frontmatter dengan cara di [skill-scaffold.md](skill-scaffold.md);
   - nama = `name` di frontmatter, atau nama direktori bila `name` tidak ada;
   - deskripsi = `description`, spasi berurutan dirapikan menjadi satu; tanpa frontmatter → nama direktori dan deskripsi kosong.
3. Tampilkan tabel `NAMA` + `DESKRIPSI`, urut nama. Deskripsi dipotong 90 karakter dengan `...`; deskripsi kosong ditulis `(deskripsi kosong)`.
4. Susun kata kunci tiap Skill:
   - ambil kata `a-z0-9` dari nama (tanda hubung dianggap spasi) dan dari deskripsi, huruf kecil;
   - buang kata yang kurang dari 3 huruf;
   - buang kata umum yang muncul di hampir semua deskripsi: `ada adalah agar akan atau bagi bahwa beberapa belum berisi bisa boleh bukan cara contoh dalam dan dapat dari demikian dengan di dia digunakan jika juga hanya harus hal ini itu kalau karena kata ke ketika kita lain lalu lebih membuat melakukan melalui mereka meski menjadi mengapa misalnya oleh pada para per perlu saat saja sama sampai sangat satu sebagai sebelum secara sedang sehingga sejak semua seperti serta setelah setiap supaya tanpa telah tentang tersebut tetapi tidak untuk yang user pengguna menyebut menyebutkan menangani berkas file lewat pakai dipakai menggunakan gunakan`.
5. Untuk setiap pasangan Skill, hitung kemiripan = jumlah kata kunci bersama ÷ jumlah kata kunci gabungan (Jaccard):

| Kemiripan | Tanda | Arti |
|---|---|---|
| kurang dari 0.35 | (tidak ditandai) | kata kuncinya cukup berbeda |
| 0.35 sampai 0.59 | `[SEMPIT]` | pemicunya bertabrakan, kandidat deskripsi dipersempit |
| 0.60 ke atas | `[GABUNG]` | kata kuncinya nyaris sama, kandidat digabung |

6. Tampilkan pasangan terurut dari kemiripan terbesar: label, kedua nama, kemiripan dua desimal, lalu daftar kata kunci yang sama (maksimal 8, sisanya ditulis `(+N)`).
7. Untuk setiap Skill di pasangan, tulis usulan kalimat pembeda:
   - ada kata kunci unik → `"Gunakan saat menangani <kata unik, maks 3, urut abjad>."`
   - tidak ada kata kunci unik → `sebut pemicu khas yang tidak disebut "<nama pasangannya>" (nama berkas, tool, atau gejala)`
8. Akhiri dengan ringkasan: `Skill: N | pasangan mirip: M | kandidat gabung: X | kandidat sempit: Y`.
9. Jangan mengubah berkas apa pun kecuali user memintanya. Usulan pembeda adalah bahan untuk user, bukan izin menulis ulang deskripsi.

## Contoh hitungan

Dua Skill dengan deskripsi yang hampir sama:

```
Skill A "memproses-pdf": kata kunci {dokumen, ekstraksi, formulir, mengisi, mengekstrak, menggabungkan, pdf, tabel, teks} + nama {memproses, pdf} = 10 kata
Skill B "mengolah-pdf": kata kunci {dokumen, ekstraksi, formulir, halaman, mengisi, mengekstrak, menggabungkan, mengolah, pdf, tabel, teks} = 11 kata
Kata kunci sama: 9     Gabungan: 10 + 11 - 9 = 12
Kemiripan: 9 / 12 = 0.75  → [GABUNG]
Usulan pembeda: "memproses-pdf": "Gunakan saat menangani memproses."
                 "mengolah-pdf": "Gunakan saat menangani halaman, mengolah."
```

## Contoh laporan

```
== Pustaka ~/.claude/skills (5 Skill)

NAMA               DESKRIPSI
kompres-pdf        Mengompres PDF ke ukuran kecil. Gunakan saat berkas terlalu...
memproses-pdf      Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabun...

== Pasangan mirip (1)
- [GABUNG] memproses-pdf <-> mengolah-pdf (kemiripan 0.75)
  kata kunci sama: dokumen, ekstraksi, formulir, mengisi, mengekstrak, menggabungkan, pdf, tabel (+1)
  usulan pembeda:
    memproses-pdf: "Gunakan saat menangani memproses."
    mengolah-pdf: "Gunakan saat menangani halaman, mengolah."

== Ringkasan
   Skill: 5 | pasangan mirip: 1 | kandidat gabung: 1 | kandidat sempit: 0
```

## Batas

- Pasangan yang ditandai adalah kandidat, bukan vonis: deskripsi yang sudah menyebut pembedanya dengan benar boleh tetap mirip.
- Jangan menggabungkan atau menulis ulang Skill tanpa persetujuan user.
- Jangan menyebut angka kemiripan yang tidak dihitung sendiri dari kata kunci di langkah 4.
