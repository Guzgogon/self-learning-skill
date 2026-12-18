# Prosedur: memperbaiki tautan relatif rusak sesuai usulan

Padanan dari `scripts/link_fix.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas dan mengganti jalur tautan di `SKILL.md` dan `reference/`; berkas Skill lain tidak disentuh. Pemeriksaan tautan dan usulan jalurnya ada di [link-check.md](link-check.md).

Tujuan: mengganti tautan relatif yang menunjuk berkas tidak ada atau keluar dari direktori Skill dengan jalur usulan terdekat, lalu melaporkan tautan yang tetap dibiarkan karena tidak punya usulan.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Untuk tiap Skill (anak direktori berisi `SKILL.md`, urut nama direktori), cari tautan relatif yang bermasalah di `SKILL.md` dan `reference/` dengan aturan [link-check.md](link-check.md) langkah 1–4: blok kode berpagar dilewati, dan tautan http(s), mailto, tel, anchor `#`, serta path absolut tidak diperiksa.
3. Untuk tiap tautan bermasalah:
   - ada usulan jalur → siapkan penggantian jalurnya menjadi usulan itu, hanya bagian di dalam `(...)` pada `[teks](tujuan)`; teks tautan, anchor, dan sisa baris lainnya tidak diubah;
   - tanpa usulan → biarkan tautannya apa adanya dan catat sebagai dibiarkan.
4. Bila satu berkas punya beberapa tautan yang diganti, ganti semuanya sekaligus; tulis berkasnya hanya bila ada jalur yang benar-benar berubah. Tanpa perubahan, jangan menulis berkas.
5. Laporkan per Skill: `diganti: <berkas>:<baris> -> <usulan> (dulu <lama>)` untuk tiap penggantian, dan `dibiarkan: <berkas>:<baris> -> <tujuan> (tanpa usulan)` untuk tiap yang dibiarkan.
6. Akhiri dengan ringkasan `Skill: N | diganti: X | dibiarkan: Y | berkas: Z`, dengan Z jumlah berkas yang berubah. Bila tidak ada tautan bermasalah, tulis `tidak ada tautan bermasalah`.
7. Bila user hanya meminta rencana (`--check`), jangan menulis berkas apa pun: ganti `diganti` menjadi `akan diganti` di baris temuan dan di ringkasan, lalu tambahkan `--check: tidak ada berkas yang ditulis` bila ada yang akan diganti.

## Bentuk laporan

```
== Perbaiki tautan ~/.claude/skills (2 Skill)

== baca-pdf
   diganti: SKILL.md:7 -> reference/kuirk-csv.md (dulu reference/kuirk.md)
   dibiarkan: SKILL.md:8 -> docs/xyz.md (tanpa usulan)

== Ringkasan
   Skill: 2 | diganti: 1 | dibiarkan: 1 | berkas: 1
```

Rencana tanpa menulis:

```
== Perbaiki tautan ~/.claude/skills (2 Skill)

== baca-pdf
   akan diganti: SKILL.md:7 -> reference/kuirk-csv.md (dulu reference/kuirk.md)

== Ringkasan
   Skill: 2 | akan diganti: 1 | dibiarkan: 0 | berkas: 1
   --check: tidak ada berkas yang ditulis
```

## Batas

- Jangan mengganti tautan yang tidak punya usulan; biarkan dan laporkan saja.
- Jangan mengganti teks tautan atau baris lain; hanya jalur di dalam `(...)`.
- Jangan mengubah `SKILL.md` Skill yang tidak punya tautan rusak, dan jangan menyentuh berkas di luar `SKILL.md` dan `reference/`.
- Jangan menulis berkas bila tidak ada jalur yang berubah, dan jangan menulis berkas sama sekali dengan `--check`.
- Jangan mengklaim tautan sudah diperbaiki bila berkasnya gagal ditulis; sampaikan kegagalannya.
