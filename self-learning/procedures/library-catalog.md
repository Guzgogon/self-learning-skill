# Prosedur: menulis katalog Markdown semua Skill

Padanan dari `scripts/library_catalog.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca berkas Skill asal; satu-satunya berkas yang ditulis adalah katalog di lokasi tujuan bila user memintanya. Cara membaca frontmatter dan olah `description` ada di [skill-scaffold.md](skill-scaffold.md); cara mengenali tabel `## Sumber` ada di [source-audit.md](source-audit.md).

Tujuan: membuat satu halaman katalog berisi semua Skill di direktori pustaka — nama, deskripsi, status, dan jumlah klaim sumber — supaya isi pustaka bisa dilihat sekilas tanpa membuka tiap `SKILL.md`.

## Langkah

1. Direktori pustaka yang diberikan harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Untuk tiap anak direktori yang berisi `SKILL.md`, urut nama direktori, susun satu baris:
   - Nama: `name` di frontmatter; nama direktori bila tidak ada;
   - Deskripsi: `description` dengan spasi ganda dan tab dirapikan jadi satu spasi; `-` bila kosong atau tidak ada;
   - Status: kata pertama baris `Status:` (sebelum spasi atau tanda pisah), tanpa `*`, `_`, atau backtick, huruf kecil; `-` bila tidak ada;
   - Klaim Sumber: jumlah baris data tabel `## Sumber`, tanpa baris header dan baris pemisah; 0 bila tidak ada tabel.
   - Bila `SKILL.md` tidak bisa dibaca, lewati Skill itu dan catat `[PERINGATAN] tidak bisa membaca <path>`; jangan berhenti.
3. Bila tidak ada anak direktori berisi `SKILL.md`, sampaikan `tidak ada direktori berisi SKILL.md di sini` dan tetap tulis katalog dengan tabel kosong.
4. Susun halaman:
   - judul `# Katalog Skill`;
   - tabel dengan header `| Nama | Deskripsi | Status | Klaim Sumber |` dan baris pemisah `|---|---|---|---|`;
   - pipa `|` di dalam nama dan deskripsi di-escape jadi `\|`, supaya kolom tidak bergeser.
5. Tanpa lokasi berkas tujuan → cetak halaman ke jawaban. Dengan lokasi berkas tujuan → tulis halaman ke berkas itu (buat direktori induknya bila belum ada), lalu laporkan `Katalog: <lokasi> (<N> Skill)`.
6. Bila berkas tujuan tidak bisa ditulis → sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.

## Bentuk laporan

```
# Katalog Skill

| Nama | Deskripsi | Status | Klaim Sumber |
|---|---|---|---|
| baca-pdf | Mengekstrak teks dan tabel dari PDF. | trial | 4 |
| kompres-pdf | Mengompres PDF ke ukuran kecil. | - | 0 |
```

Bila ditulis ke berkas: `Katalog: katalog.md (2 Skill)`

## Batas

- Jangan mengubah `SKILL.md` atau berkas Skill lain; hanya katalog yang ditulis.
- Jangan mengarang nama, deskripsi, status, atau jumlah klaim; ambil dari isi `SKILL.md` yang benar-benar ada.
- Jangan menulis jumlah klaim selain 0 bila tabel `## Sumber` tidak ada.
- Jangan mengklaim katalog sudah ditulis bila berkas tujuan tidak berhasil ditulis.
