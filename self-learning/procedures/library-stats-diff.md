# Prosedur: membandingkan statistik dua pustaka Skill

Padanan dari `scripts/library_stats_diff.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah. Aturan penghitungan statistik tiap sisi ada di [library-stats.md](library-stats.md).

Tujuan: menampilkan statistik dua direktori pustaka berdampingan dan menandai angka yang berbeda, supaya perubahan antar versi pustaka terlihat tanpa menjalankan skrip.

## Langkah

1. Kedua direktori pustaka (kiri dan kanan) harus ada dan berupa direktori; yang tidak ada → `[GAGAL] kiri bukan direktori: <dir>` atau `[GAGAL] kanan bukan direktori: <dir>` dan berhenti.
2. Hitung statistik tiap sisi memakai aturan [library-stats.md](library-stats.md) langkah 2–3: jumlah Skill; berkas dan baris per bagian (`SKILL.md`, `reference/`, `evals/`); sebaran status; rata-rata panjang deskripsi; klaim Sumber per keyakinan.
3. Tampilkan satu baris per ukuran berbentuk `<ukuran>: <nilai-kiri> <-> <nilai-kanan>`:
   - `Skill` — jumlah Skill;
   - `berkas` — jumlah berkas dan baris keseluruhan (`<N> berkas | <M> baris`);
   - `SKILL.md`, `reference/`, `evals/` — berkas dan baris bagian itu;
   - `status` — hanya label status yang muncul di salah satu sisi, urut nama, dengan 0 untuk sisi yang tidak punya; `-` bila tidak ada status di kedua sisi;
   - `deskripsi` — `rata-rata <N> karakter`;
   - `keyakinan` — kelima label (`A`, `B`, `C`, `U`, `tanpa label`) dengan jumlahnya di tiap sisi.
4. Tandai `[beda]` di ujung baris yang angka atau nilainya berbeda di kedua sisi. Rata-rata deskripsi dibandingkan setelah dibulatkan dengan format `%.0f`.

## Bentuk laporan

```
== Bandingkan statistik ~/.claude/skills-lama <-> ~/.claude/skills
   Skill: 1 <-> 2 [beda]
   berkas: 3 berkas | 30 baris <-> 5 berkas | 40 baris [beda]
   SKILL.md: 1 berkas | 14 baris <-> 2 berkas | 28 baris [beda]
   reference/: 1 berkas | 10 baris <-> 1 berkas | 12 baris [beda]
   evals/: 0 berkas | 0 baris <-> 1 berkas | 1 baris [beda]
   status: stable 0 | trial 1 <-> stable 1 | trial 1 [beda]
   deskripsi: rata-rata 5 karakter <-> rata-rata 7 karakter [beda]
   keyakinan: A 1 | B 0 | C 0 | U 0 | tanpa label 0 <-> A 1 | B 1 | C 0 | U 0 | tanpa label 0 [beda]
```

Bila kedua sisi sama, tidak ada baris yang bertanda `[beda]`.

## Batas

- Jangan menulis atau mengubah berkas apa pun; pembandingan ini hanya membaca.
- Jangan menghitung statistik dengan aturan sendiri; pakai aturan prosedur statistik.
- Jangan menandai baris yang angkanya sama, dan jangan menghilangkan tanda `[beda]` dari baris yang angkanya berbeda.
- Jangan membandingkan label status yang tidak muncul di kedua sisi.
- Jangan mengklaim kedua sisi sudah dibandingkan bila salah satu direktori tidak ada; sampaikan kegagalannya.
