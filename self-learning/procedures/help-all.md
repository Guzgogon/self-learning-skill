# Prosedur: mendaftar semua skrip dan kegunaannya

Padanan dari `scripts/help_all.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah.

Tujuan: mencetak daftar semua skrip `.py` di satu direktori scripts, urut nama berkas, beserta ringkasan satu baris dari baris pertama docstring-nya — supaya skrip yang tepat bisa dipilih tanpa membuka tiap berkas.

## Langkah

1. Direktori scripts yang diberikan (default: direktori `scripts/` tempat prosedur ini dipakai) harus ada dan berupa direktori; tidak ada → `[GAGAL] direktori scripts tidak ada: <dir>`, berupa berkas → `[GAGAL] bukan direktori: <dir>`, lalu berhenti.
2. Kumpulkan berkas `.py` di direktori itu, urut nama berkas; berkas selain `.py` dan subdirektori dilewati. Tanpa skrip → tulis `tidak ada skrip .py di sini` dan berhenti tanpa ringkasan.
3. Untuk tiap berkas, ambil deskripsi docstring modulnya tanpa menjalankan berkasnya:
   - docstring dibaca dari teks berkas, bukan dari hasil impor;
   - ambil baris pertama yang tidak kosong, spasi berurutan dirapikan;
   - tanpa docstring, docstring kosong, atau berkas rusak sintaks → tulis `(tanpa deskripsi)`.
4. Tampilkan `   <nama-berkas>  <ringkasan>` dengan nama berkas dirapikan lebarnya, lalu akhiri dengan `skrip: N | berdeskripsi: X | tanpa deskripsi: Y`.

## Bentuk laporan

```
== Skrip ~/.claude/skills/self-learning/scripts (3 skrip)
   help_all.py         Daftar semua skrip .py di satu direktori scripts dan kegunaannya.
   memory.py           Penyimpanan memori jangka panjang: remember, recall, export.
   validate_skill.py   Validasi struktur Skill (Agent Skills).

== Ringkasan
   skrip: 3 | berdeskripsi: 3 | tanpa deskripsi: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pendaftaran ini hanya membaca.
- Jangan menjalankan berkas skrip untuk membaca docstring-nya; baca dari teks berkasnya.
- Jangan mengarang ringkasan bila docstring tidak ada; tulis `(tanpa deskripsi)`.
- Jangan mencantumkan berkas selain `.py` atau isi subdirektori.
- Jangan mengklaim daftar sudah dibuat bila direktori scripts tidak ada atau bukan direktori; sampaikan kegagalannya.
