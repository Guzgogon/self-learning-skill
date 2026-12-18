# Prosedur: menghitung ringkasan statistik pustaka Skill

Padanan dari `scripts/library_stats.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah. Aturan frontmatter dan status ada di [skill-scaffold.md](skill-scaffold.md), dan cara membaca tabel `## Sumber` ada di [source-audit.md](source-audit.md).

Tujuan: mencetak satu ringkasan tentang direktori pustaka — jumlah Skill, jumlah berkas dan baris per bagian, sebaran status, jumlah klaim Sumber per keyakinan, dan rata-rata panjang deskripsi.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Kumpulkan Skill: anak direktori yang berisi `SKILL.md`, urut nama direktori; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati. Tanpa Skill → tulis `tidak ada direktori berisi SKILL.md di sini` dan berhenti.
3. Hitung per Skill:
   - berkas dan baris per bagian: `SKILL.md`, semua berkas di `reference/`, dan semua berkas di `evals/`; berkas lain di direktori Skill tidak dihitung; baris dihitung dari isi berkas (baris kosong ikut dihitung, akhir baris di akhir berkas tidak menambah baris);
   - status: kata pertama baris `Status:` tanpa `*`, `_`, atau backtick, huruf kecil; Skill tanpa baris `Status:` masuk `(tanpa status)`;
   - klaim Sumber: tiap baris data tabel `## Sumber` dihitung satu dan masuk label `A`, `B`, `C`, atau `U`; label lain atau kosong masuk `tanpa label`; Skill tanpa tabel `## Sumber` tidak menambah klaim;
   - deskripsi: `description` di frontmatter dengan spasi berurutan dirapikan, lalu panjangnya dihitung dalam karakter; Skill tanpa deskripsi dihitung 0.
4. Tampilkan ringkasan berurutan: jumlah Skill; `berkas` dan `baris` keseluruhan; satu baris per bagian (`SKILL.md`, `reference/`, `evals/`); `status`; `deskripsi`; `keyakinan`.
5. Rata-rata panjang deskripsi dibulatkan dengan format `%.0f`. Sebaran keyakinan selalu menampilkan kelima label (`A`, `B`, `C`, `U`, `tanpa label`), termasuk yang jumlahnya 0. Status yang sama digabung satu baris, urut nama status.

## Bentuk laporan

```
== Statistik pustaka ~/.claude/skills
   Skill: 2
   berkas: 4 | baris: 25
   SKILL.md: 2 berkas | 21 baris
   reference/: 1 berkas | 3 baris
   evals/: 1 berkas | 1 baris
   status: (tanpa status) 1 | trial 1
   deskripsi: rata-rata 24 karakter
   keyakinan: A 1 | B 1 | C 0 | U 0 | tanpa label 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; perhitungan ini hanya membaca.
- Jangan menghitung berkas di luar `SKILL.md`, `reference/`, dan `evals/`, dan jangan menghitung direktori tanpa `SKILL.md`.
- Jangan mengarang angka; hitung dari berkas dan isi yang benar-benar ada.
- Jangan menghitung baris header `## Sumber` atau baris pemisahnya sebagai klaim.
- Jangan mengklaim ringkasan sudah dihitung bila direktori pustaka tidak sah; sampaikan kegagalannya.
