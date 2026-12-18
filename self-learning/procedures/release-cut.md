# Prosedur: memotong satu rilis — arsip bertanggal dan catatan rilisnya

Padanan dari `scripts/release_cut.py` untuk agent tanpa eksekusi kode. Semua langkah hanya baca-tulis berkas; berkas Skill asal hanya dibaca. Bentuk arsip dan manifest ada di [library-pack.md](library-pack.md), aturan perbandingan dua sisi ada di [library-diff.md](library-diff.md), dan bentuk catatan rilis ada di [release-notes.md](release-notes.md).

Tujuan: memotong satu rilis dari direktori pustaka — mengemas pustaka ke arsip bertanggal, membandingkannya dengan arsip rilis sebelumnya bila ada, lalu menulis catatan rilis Markdown ke berkas rilis.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Tanggal rilis adalah tanggal hari ini (`YYYY-MM-DD`). Dua berkas rilis ditulis di direktori rilis:
   - `release-<tanggal>.zip` — arsip;
   - `release-<tanggal>.md` — catatan rilis.
3. Bila `release-<tanggal>.zip` sudah ada dan user tidak mengizinkan menimpa → sampaikan `[GAGAL] arsip rilis sudah ada: <path>. Pakai izin menimpa untuk menggantinya.` dan berhenti tanpa menulis apa pun.
4. Cari arsip rilis sebelumnya: berkas `release-<tanggal-lain>.zip` di direktori rilis yang tanggalnya lebih awal dari hari ini; pilih tanggal yang paling akhir.
   - Bila ada → baca sisi kirinya lewat [library-diff.md](library-diff.md) langkah 2. Arsip yang tidak bisa dibaca → sampaikan `[GAGAL] arsip sebelumnya: <alasan>` dan berhenti sebelum menulis rilis baru.
   - Bila tidak ada → sisi kiri kosong dan labelnya `(rilis pertama)`.
5. Bandingkan sisi kiri dengan pustaka sekarang lewat [library-diff.md](library-diff.md) langkah 3, lalu susun catatan rilis Markdown-nya lewat [release-notes.md](release-notes.md) langkah 3 (Skill baru, Skill dihapus, deskripsi berubah, berkas berubah, per Skill). Sisi kanan disebut dengan path arsip rilis hari ini; sisi kiri disebut dengan path arsip sebelumnya atau `(rilis pertama)`.
6. Kemas pustaka ke `release-<tanggal>.zip` lewat [library-pack.md](library-pack.md): daftar isi dan manifest memuat semua Skill seperti biasa. Bila pengemasan gagal, sampaikan alasannya dan berhenti sebelum menulis catatan rilis.
7. Tulis catatan rilis ke `release-<tanggal>.md` (buat direktori induknya bila belum ada). Bila berkas tidak bisa ditulis → sampaikan `[GAGAL] gagal menulis <path>: <alasan>`.
8. Laporkan berurutan: baris `sebelumnya: <path-arsip-sebelumnya>` atau `sebelumnya: tidak ada`, hasil pengemasan (`- <nama-direktori> (<N> berkas)`, `arsip: <path>`, `Skill: N | berkas: M | manifest: manifest.json`), baris `catatan: <path>`, dan ringkasan `Skill: N | baru: X | dihapus: Y | deskripsi: Z | berkas: W`.

## Bentuk laporan

```
== Potong rilis 2026-12-19
   sebelumnya: ~/rilis/release-2026-12-18.zip
== Kemas pustaka ~/.claude/skills
   - baca-pdf (3 berkas)
   - skill-baru (1 berkas)
   arsip: ~/rilis/release-2026-12-19.zip
   Skill: 2 | berkas: 4 | manifest: manifest.json
   catatan: ~/rilis/release-2026-12-19.md
   Skill: 2 | baru: 1 | dihapus: 0 | deskripsi: 1 | berkas: 1
```

Rilis pertama (tanpa arsip sebelumnya), catatannya memuat `Perbandingan: (rilis pertama) -> <path-arsip-hari-ini>`:

```
== Potong rilis 2026-12-19
   sebelumnya: tidak ada
== Kemas pustaka ~/.claude/skills
   - baca-pdf (3 berkas)
   arsip: ~/rilis/release-2026-12-19.zip
   Skill: 1 | berkas: 3 | manifest: manifest.json
   catatan: ~/rilis/release-2026-12-19.md
   Skill: 1 | baru: 1 | dihapus: 0 | deskripsi: 0 | berkas: 0
```

## Batas

- Jangan menimpa arsip rilis yang sudah ada tanpa izin user; tanpa izin, tidak ada berkas yang ditulis.
- Jangan mengubah berkas Skill asal maupun arsip rilis sebelumnya; yang ditulis hanya `release-<tanggal>.zip` dan `release-<tanggal>.md` di direktori rilis.
- Jangan memakai arsip bertanggal sama atau lebih baru sebagai "sebelumnya".
- Jangan mengklaim arsip zip sudah dibuat bila agent tidak bisa menulis zip; sampaikan bahwa yang dibuat hanya manifest, daftar berkas, dan catatan rilis.
- Jangan mengarang deskripsi, jumlah berkas, atau nama Skill; ambil dari isi Skill yang benar-benar ada.
