# Prosedur: menyaring sebagian Skill pustaka ke satu arsip

Padanan dari `scripts/library_slice.py` untuk agent tanpa eksekusi kode. Semua langkah hanya baca-tulis berkas; berkas Skill asal hanya dibaca, tidak diubah. Bentuk arsip dan manifest ada di [library-pack.md](library-pack.md).

Tujuan: memilih sebagian Skill dari direktori pustaka berdasarkan nama atau pola nama, lalu mengemas hanya yang terpilih ke satu arsip zip beserta manifest yang hanya memuat Skill terpilih — supaya satu kemampuan bisa dikirim ke agent lain tanpa membawa seluruh pustaka.

## Langkah

1. Direktori pustaka yang diberikan harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Harus ada pilihan Skill: minimal satu nama atau satu pola. Tanpa keduanya → sampaikan `[GAGAL] tidak ada Skill yang dipilih: beri nama atau pola` dan berhenti.
3. Kumpulkan nama direktori Skill di pustaka, urut nama: anak direktori yang berisi `SKILL.md`; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati.
4. Tentukan Skill terpilih:
   - tiap nama yang cocok dengan direktori Skill → masukkan ke daftar terpilih (nama kembar dihitung satu);
   - tiap nama yang tidak ada → catat di daftar tidak ditemukan (sekali saja, urut penulisan);
   - tiap pola dicocokkan ke nama direktori Skill tanpa peka huruf besar (`*` cocok apa saja, `?` satu huruf); nama yang cocok → masukkan ke daftar terpilih.
5. Urutkan daftar terpilih. Bila kosong → tulis `tidak ada Skill yang cocok; arsip tidak dibuat` dan berhenti tanpa menulis arsip.
6. Kemas hanya Skill terpilih mengikuti [library-pack.md](library-pack.md): daftar isi dan manifest hanya memuat Skill terpilih, arsip hanya memuat berkas Skill terpilih bersama `manifest.json`. Arsip yang sudah ada tidak ditimpa kecuali user mengizinkan menimpa.
7. Tampilkan hasilnya: daftar yang tidak ditemukan lebih dulu, lalu hasil pengemasan per Skill `- <nama-direktori> (<N> berkas)`, baris `arsip: <lokasi-zip>`, dan ringkasan `Skill: N | berkas: M | manifest: manifest.json`. Bila agent tidak bisa menulis zip, sampaikan bahwa yang dibuat hanya manifest dan daftar berkas terpilih.

## Bentuk laporan

```
== Saring pustaka ~/.claude/skills (4 Skill)
   terpilih: 2 Skill
   tidak ditemukan: tulis-pdf
== Kemas pustaka ~/.claude/skills
   - baca-pdf (3 berkas)
   - kompres-pdf (1 berkas)
   arsip: sebagian.zip
   Skill: 2 | berkas: 4 | manifest: manifest.json
```

Bila tidak ada yang cocok:

```
== Saring pustaka ~/.claude/skills (4 Skill)
   terpilih: 0 Skill
   tidak ditemukan: tulis-pdf
   tidak ada Skill yang cocok; arsip tidak dibuat
```

## Batas

- Jangan memasukkan Skill yang tidak terpilih, dan jangan memasukkan berkas di luar `SKILL.md`, `reference/`, `evals/`.
- Jangan menggagalkan arsip hanya karena ada nama yang tidak ditemukan; cukup laporkan.
- Jangan menimpa arsip yang sudah ada tanpa izin user.
- Jangan mengubah berkas Skill asal, dan jangan mengklaim arsip zip sudah dibuat bila agent tidak bisa menulis zip.
