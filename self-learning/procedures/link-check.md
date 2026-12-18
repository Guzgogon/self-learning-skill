# Prosedur: memeriksa tautan relatif Skill

Padanan dari `scripts/link_check.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah.

Tujuan: menemukan tautan relatif di `SKILL.md` dan `reference/` yang menunjuk berkas yang tidak ada atau keluar dari direktori Skill, lalu menyarankan jalur yang mungkin dimaksud.

## Langkah

1. Untuk setiap Skill di direktori pustaka (anak direktori yang berisi `SKILL.md`), kumpulkan berkas yang diperiksa: `SKILL.md` dan semua berkas di `reference/`.
2. Ambil setiap tautan berbentuk `[teks](tujuan)` per baris, dengan aturan:
   - lewati baris di dalam blok kode berpagar (` ``` ` atau `~~~`) dan baris pagar itu sendiri;
   - lewati tautan yang dimulai `http://`, `https://`, `mailto:`, `tel:`, `#`, atau `/` (path absolut).
3. Untuk tiap tautan relatif yang tersisa:
   - buang bagian anchor (`#...`) dan decode `%xx` di jalurnya;
   - selesaikan path relatif terhadap direktori berkas sumber, lalu rapikan (`..` dihitung);
   - bila hasilnya keluar dari direktori Skill → tandai `[keluar]`;
   - bila berada di dalam direktori Skill tetapi berkasnya tidak ada → tandai `[tidak ada]`;
   - selain itu → tidak dilaporkan.
4. Untuk tiap tautan bermasalah, cari saran jalur:
   - bandingkan nama berkas yang dicari dengan nama berkas yang ada di dalam direktori Skill (nama dasar dan path-nya, tanpa peka huruf besar);
   - pilih yang paling mirip; tulis saran hanya bila kemiripannya cukup tinggi (sekitar ≥ 0.6);
   - tulis saran sebagai path relatif dari direktori berkas sumber.
5. Tampilkan per Skill yang punya masalah: `[<jenis>] <berkas>:<baris> -> <tujuan>`, lalu `usulan: <path>` bila ada. Skill yang bersih tidak perlu ditampilkan.
6. Akhiri dengan ringkasan: `Skill | berkas | tautan | bermasalah | hilang | keluar`.

## Bentuk laporan

```
== Pustaka ~/.claude/skills (2 Skill)

== rusak
   [tidak ada] SKILL.md:3 -> reference/kuirk.md
      usulan: reference/kuirk-csv.md
   [keluar] reference/ada.md:1 -> ../../rahasia.md
      usulan: reference/rahasia.md

== Ringkasan
   Skill: 2 | berkas: 5 | tautan: 4 | bermasalah: 2 | hilang: 1 | keluar: 1
```

Bila tidak ada masalah, tulis `tidak ada tautan bermasalah` setelah baris pustaka.

## Batas

- Jangan mengubah berkas apa pun; pemeriksaan ini hanya membaca.
- Jangan memeriksa tautan eksternal, anchor saja, atau path absolut.
- Jangan mengarang usulan bila tidak ada berkas yang cukup mirip — cukup tampilkan temuan tanpa `usulan:`.
- Jangan melaporkan tautan yang menunjuk berkas di dalam direktori Skill dengan benar, termasuk yang lewat `../` yang masih di dalam Skill.
