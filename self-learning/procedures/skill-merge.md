# Prosedur: menggabungkan dua Skill yang tumpang tindih

Padanan dari `scripts/skill_merge.py` untuk agent tanpa eksekusi kode. Semua langkah hanya baca-tulis berkas. Aturan format dan validasi ada di [skill-scaffold.md](skill-scaffold.md); aturan deskripsi di [../reference/skill-authoring.md](../reference/skill-authoring.md); daftar kata kunci dan kata umum di [skill-index.md](skill-index.md).

Tujuan: dua Skill yang ditandai tumpang tindih oleh [skill-index.md](skill-index.md) digabung menjadi satu **draf** Skill baru, tanpa mengubah kedua Skill asal.

## Langkah

1. Pastikan dua direktori Skill ada, berisi `SKILL.md`, dan bukan direktori yang sama; kalau tidak, sampaikan dan berhenti.
2. Baca frontmatter keduanya dengan cara di [skill-scaffold.md](skill-scaffold.md): ambil `name` (atau nama direktori bila tidak ada) dan `description` (spasi berurutan dirapikan). Kedua deskripsi kosong → sampaikan dan berhenti.
3. Susun deskripsi gabungan:
   - tulis deskripsi A lalu B; yang kembar ditulis sekali;
   - susun kata kunci kedua Skill dengan cara di [skill-index.md](skill-index.md) (kata isi nama + deskripsi, tanpa kata umum);
   - ambil kata kunci yang ada di satu Skill tetapi tidak di yang lain, urut abjad, maksimal 6, lalu tambahkan kalimat `Gunakan saat menangani <kata-kata itu>.`;
   - bila tidak ada kata kunci khas, kalimatnya: `Gunakan saat menangani kasus yang sebelumnya ditangani <nama-a> dan <nama-b>.`;
   - deskripsi gabungan lebih dari 1.024 karakter → sampaikan dan berhenti; jangan memotong sendiri.
4. Tentukan nama Skill gabungan: normalkan seperti di [skill-scaffold.md](skill-scaffold.md). Direktori tujuan tidak boleh sama dengan direktori salah satu Skill asal; bila sudah ada dan user tidak minta menimpa, berhenti.
5. Buat kerangka di direktori tujuan lewat prosedur scaffold di [skill-scaffold.md](skill-scaffold.md) dengan deskripsi gabungan; status kerangka tetap `draft`.
6. Isi bagian yang digabung, tanpa menyentuh bagian lain:
   - `## Langkah` — langkah bernomor Skill A lalu Skill B, dinomori ulang 1..N berurutan; langkah tidak dibuang walau mirip. Bila keduanya tidak punya langkah, placeholder dibiarkan.
   - `## Gagal dan penanganannya` — baris data tabel A lalu B, tanpa baris kembar; header pakai yang ada di A, lalu B, lalu `| Gejala | Penyebab | Tindakan |`.
   - `## Sumber` — baris data tabel A lalu B, tanpa baris kembar; header pakai yang ada di A, lalu B, lalu `| Klaim | Sumber | Tanggal | Versi | Keyakinan |`.
   - `## Ringkas`, `## Kapan dipakai`, `## Prasyarat`, `## Verifikasi` — biarkan placeholder kerangka; jangan mengarang isinya.
   - Baris `Status:` harus tetap ada setelah bagian terakhir diganti.
7. Salin `reference/` kedua Skill ke `reference/` Skill gabungan:
   - nama sama dan isi sama → disalin sekali;
   - nama sama tetapi isi berbeda → versi A disimpan apa adanya, versi B disimpan sebagai `<nama-tanpa-ekstensi>-<nama-skill-b>.<ekstensi>`, dan bentroknya disebut di jawaban;
   - jangan menyalin berkas di luar `SKILL.md`, `reference/`, `evals/`.
8. Jangan mengubah kedua direktori Skill asal sama sekali (tidak ada berkas ditulis, dipindah, atau dihapus di sana).
9. Jalankan prosedur validasi di [skill-scaffold.md](skill-scaffold.md) pada Skill gabungan; ERROR wajib diperbaiki, WARNING disebut satu per satu.
10. Balas ringkasan: nama Skill gabungan, jumlah langkah (A + B), jumlah baris Gagal dan Sumber, jumlah berkas `reference/` yang disalin, bentrok bila ada, dan hasil validasi.

## Bentuk laporan

```
Draf gabungan: memproses-pdf + mengolah-pdf -> pdf-terpadu
   langkah: 4 (2 + 2)
   gagal: 3 baris | sumber: 2 baris
   reference: 3 berkas disalin

== pdf-terpadu
   name: pdf-terpadu
   [OK]
```

## Batas

- Jangan mengubah, memindah, atau menghapus berkas di kedua Skill asal.
- Jangan melompati validasi; draf yang belum lolos belum boleh dipakai.
- Jangan mengarang isi bagian yang tidak diminta digabung.
- Jangan menyalin `evals/` Skill asal; kerangka hanya menyediakan `evals/evals.json` placeholder.
