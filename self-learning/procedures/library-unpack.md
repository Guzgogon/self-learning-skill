# Prosedur: memulihkan Skill dari arsip pustaka

Padanan dari `scripts/library_unpack.py` untuk agent tanpa eksekusi kode. Semua langkah hanya baca-tulis berkas; arsip hanya dibaca, tidak diubah. Bentuk arsip dan manifest ada di [library-pack.md](library-pack.md).

Tujuan: memeriksa manifest arsip sebelum memulihkan Skill-nya, lalu menyalin `SKILL.md`, `reference/`, dan `evals/` setiap Skill ke direktori tujuan tanpa menimpa direktori Skill yang sudah ada kecuali user mengizinkan.

## Langkah

1. Arsip zip yang diberikan harus ada dan bisa dibaca; berkas yang bukan zip → sampaikan dan berhenti. Direktori tujuan boleh belum ada; bila ada tetapi berupa berkas (bukan direktori) → sampaikan dan berhenti.
2. Baca `manifest.json` dari arsip. Sampaikan dan berhenti tanpa menulis apa pun bila:
   - `manifest.json` tidak ada di arsip;
   - isinya bukan JSON yang sah;
   - bukan objek dengan daftar `skills`;
   - ada entri Skill tanpa `name`;
   - ada `files` yang bukan bilangan bulat.
3. Periksa daftar Skill di manifest terhadap isi arsip. Sampaikan dan berhenti tanpa menulis apa pun bila:
   - ada entri arsip dengan `..` di path atau path absolut (tidak aman);
   - ada berkas di luar direktori Skill;
   - ada direktori Skill di arsip yang tidak punya `SKILL.md`;
   - jumlah direktori Skill di arsip tidak sama dengan jumlah entri `skills` di manifest;
   - jumlah berkas tiap direktori Skill (urut) tidak sama dengan daftar `files` di manifest.
4. Sebelum menulis, cek direktori Skill mana yang namanya sudah ada di direktori tujuan. Bila ada dan user tidak memberi izin menimpa → sampaikan `[GAGAL] direktori Skill sudah ada: <nama>`, tulis "Tidak ada yang diubah.", lalu berhenti. Jangan membuat direktori tujuan atau menulis berkas apa pun.
5. Tulis berkas: untuk tiap direktori Skill (urut nama), bila direktori tujuan sudah ada dan menimpa diizinkan, ganti seluruhnya; tulis berkas sesuai path relatif di arsip (`SKILL.md`, `reference/...`, `evals/...`). `manifest.json` tidak disalin ke direktori tujuan.
6. Laporkan `- <nama-direktori> (<N> berkas)` per Skill, lalu `Skill: N | berkas: M`, dengan `manifest: <N> Skill | dikemas <tanggal>` dan `tujuan: <dir-tujuan>` di awal.
7. Akhiri dengan ringkasan; bila ada satu direktori yang menolak ditimpa, jangan lanjut ke Skill berikutnya.

## Bentuk laporan

```
== Buka arsip pustaka.zip
   manifest: 2 Skill | dikemas 2026-12-18
   tujuan: ~/.claude/skills-baru
   - baca-pdf (3 berkas)
   - kompres-pdf (1 berkas)
   Skill: 2 | berkas: 4
```

```
== Buka arsip pustaka.zip
   manifest: 2 Skill | dikemas 2026-12-18
   tujuan: ~/.claude/skills
   [GAGAL] direktori Skill sudah ada: kompres-pdf
Tidak ada yang diubah. Pakai izin menimpa untuk mengganti.
```

## Batas

- Jangan mengekstrak bila manifest tidak ada, tidak sah, atau tidak cocok dengan isi arsip.
- Jangan menimpa direktori Skill yang sudah ada tanpa izin user; tanpa izin, tidak ada berkas yang ditulis.
- Jangan menyalin `manifest.json` ke direktori tujuan dan jangan menyentuh direktori Skill lain di tujuan.
- Jangan mengubah berkas arsip.
