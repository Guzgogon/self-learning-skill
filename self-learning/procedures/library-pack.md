# Prosedur: mencatat isi arsip pustaka Skill dan manifest-nya

Padanan dari `scripts/library_pack.py` untuk agent tanpa eksekusi kode. Semua langkah hanya baca-tulis berkas. Cara membaca frontmatter ada di [skill-scaffold.md](skill-scaffold.md).

Tujuan: mencatat isi arsip pustaka Skill — daftar Skill beserta berkas masing-masing — dan menyusun `manifest.json`, supaya pustaka bisa dipindahkan ke agent lain tanpa menyalin folder satu per satu. Bila agent bisa membuat arsip terkompresi, langkah ini memberi daftar berkas dan manifest-nya; bila tidak, sampaikan bahwa yang dibuat hanya manifest dan daftar berkas, bukan berkas zip.

## Langkah

1. Direktori pustaka yang diberikan harus ada; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati. Tidak ada Skill → tulis `tidak ada direktori berisi SKILL.md di sini` dan berhenti.
2. Untuk setiap Skill, urut nama direktori:
   - baca frontmatter: nama = `name`, atau nama direktori bila tidak ada; deskripsi = `description` dengan spasi berurutan dirapikan;
   - kumpulkan berkas yang masuk arsip: `SKILL.md`, semua berkas di `reference/`, dan semua berkas di `evals/`; berkas lain di direktori Skill tidak ikut;
   - path di dalam arsip: `<nama-direktori>/<path-relatif>`;
   - hitung jumlah berkasnya.
3. Susun `manifest.json`:
   - `v`: 1
   - `date`: tanggal kemas, `YYYY-MM-DD`
   - `skills`: daftar urut nama direktori; tiap entri `{"name": ..., "description": ..., "files": <jumlah berkas>}`
4. Tampilkan daftar per Skill `- <nama-direktori> (<N> berkas)`, lalu ringkasan `Skill: N | berkas: M | manifest: manifest.json`.
5. Bila agent bisa menulis berkas zip dan diberi tahu lokasinya: sertakan tiap berkas dengan path di langkah 2 dan `manifest.json` di akar arsip. Arsip yang sudah ada tidak ditimpa kecuali user setuju.
6. Berkas asal hanya dibaca: tidak ada yang dipindah, diubah, atau dihapus.

## Bentuk manifest

```json
{
  "v": 1,
  "date": "2026-12-18",
  "skills": [
    {"name": "baca-pdf", "description": "Mengekstrak teks dan tabel dari PDF.", "files": 3},
    {"name": "kompres-pdf", "description": "Mengompres PDF ke ukuran kecil.", "files": 1}
  ]
}
```

Di contoh ini `baca-pdf` mencakup `SKILL.md`, `reference/kuirk.md`, dan `evals/evals.json` (3 berkas).

## Batas

- Berkas di luar `SKILL.md`, `reference/`, `evals/` tidak dicantumkan di manifest.
- Jangan mengklaim arsip zip sudah dibuat bila tidak ada berkas zip yang benar-benar ditulis; katakan bahwa yang dibuat hanya manifest dan daftar berkas.
- Jangan mengubah berkas asal, dan jangan menimpa arsip lama tanpa persetujuan user.
- Jangan mengarang nama, deskripsi, atau jumlah berkas; hitung dari berkas yang benar-benar ada.
