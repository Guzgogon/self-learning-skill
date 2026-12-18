# Menulis Skill: format dan keputusan

Ringkas dari spesifikasi Agent Skills plus yang paling sering salah dalam praktik. Batas keras format ada di bagian akhir.

## Anatomi

```
nama-skill/
├── SKILL.md            # wajib: frontmatter + instruksi (dimuat saat terpicu)
├── reference/          # opsional: detail yang dimuat hanya bila dirujuk
├── scripts/            # opsional: dijalankan, kodenya tidak masuk konteks
└── evals/              # opsional tapi dianjurkan: kasus uji
```

Frontmatter:

```yaml
---
name: memproses-pdf
description: Mengekstrak teks dan tabel dari PDF, mengisi formulir, menggabungkan dokumen. Gunakan saat menangani berkas PDF atau saat user menyebut PDF, formulir, atau ekstraksi dokumen.
---
```

## Deskripsi menentukan segalanya

Deskripsi adalah satu-satunya bagian yang selalu berada di konteks. Ia menentukan apakah Skill terpanggil. Aturan:

- **Orang ketiga.** "Mengekstrak teks dari PDF" — bukan "Saya bisa membantu mengekstrak".
- **Apa + kapan.** Apa yang dilakukan, lalu pemicu konkret: nama berkas, nama tool, kata yang dipakai user, gejala kesalahan.
- **Kata kunci yang benar-benar diucapkan user**, bukan istilah internal. User menulis "PDF", bukan "portable document format".
- **Batasan bila perlu.** Bila ada Skill lain yang mirip, sebutkan pembedanya.
- Maksimum 1.024 karakter; ~150–350 karakter biasanya paling baik. Deskripsi panjang mengurangi ketajaman.

Contoh buruk: `description: Membantu dengan dokumen` — tidak memberi tahu apa pun yang bisa dicocokkan.
Contoh buruk: `description: Alat lengkap untuk semua kebutuhan PDF, gambar, OCR, formulir, dan konversi ke semua format` — terlalu luas, akan terpanggil untuk hal yang tidak relevan.

## Isi: tulis selisihnya saja

Uji setiap paragraf dengan pertanyaan: **"Apakah model sudah tahu ini?"** Kalau ya, hapus.

| Jangan tulis | Tulis |
|---|---|
| Penjelasan apa itu PDF, HTTP, JSON | — |
| Cara umum membuat fungsi Python | — |
| `pdfplumber` mengekstrak teks; PyPDF2 gagal pada scan | `pdfplumber` untuk teks; hasil scan butuh OCR |
| Daftar semua parameter library | tiga parameter yang sering salah + nilai default-nya |
| "Perhatikan error handling" | perintah persis yang menangani `FileNotFoundError` dan apa yang dicetak |

Yang wajib ada justru yang tidak akan pernah ditebak model: nama parameter yang tidak intuitif, urutan pemanggilan yang wajib, kuirk versi, nilai default yang mengejutkan, dan langkah yang harus dilewati.

## Derajat kebebasan

Sesuaikan dengan kerapuhan tugas.

- **Tinggi** — banyak jalan benar, keputusan tergantung konteks (misalnya meninjau kode). Tulis arahan dan kriteria, bukan langkah.
- **Sedang** — ada pola yang disukai tetapi variasinya boleh (misalnya menghasilkan laporan). Beri template atau pseudokode + parameter.
- **Rendah** — urutan rapuh, kesalahan mahal (migrasi basis data, pembayaran, penghapusan). Tulis perintah persis, termasuk flag, dan larangan menambah flag.

Kesalahan umum: memberi kebebasan tinggi pada langkah yang rapuh ("sesuaikan perintah sesuai kebutuhan") sehingga agent mengarang variasi yang gagal.

## Progresif

- `SKILL.md` di bawah 500 baris. Melewati itu: pindahkan ke `reference/`.
- Rujukan **satu tingkat** dari `SKILL.md`. Rantai `SKILL.md → a.md → b.md` membuat berkas di ujung jarang terbaca utuh.
- Beri nama berkas yang menjelaskan isi: `reference/form-validation.md`, bukan `reference/doc2.md`.
- Berkas referensi lebih dari 100 baris: taruh daftar isi di atas, sehingga pembacaan sebagian pun tetap menunjukkan cakupan.
- Bedakan tegas: **"Jalankan `skrip.py`"** (eksekusi, kodenya tidak masuk konteks) versus **"Lihat `skrip.py` untuk algoritmanya"** (dibaca sebagai rujukan).

## Alur kerja

Untuk tugas berurutan yang tidak boleh dilewati, tulis checklist yang bisa disalin dan dicentang:

```
Progres:
- [ ] 1. Analisis input (jalankan analyze.py)
- [ ] 2. Susun rencana di plan.json
- [ ] 3. Validasi rencana (validate.py) — jangan lanjut bila gagal
- [ ] 4. Eksekusi
- [ ] 5. Verifikasi hasil
```

Pola yang paling menaikkan mutu: **loop umpan balik** — jalankan validator, perbaiki, ulangi, dan hanya lanjut bila lulus. Sertakan juga apa yang harus dilakukan bila validasi tetap gagal setelah beberapa putaran.

## Skrip

- Skrip lebih andal daripada kode yang dikarang saat itu juga. Untuk operasi deterministik, sertakan skrip.
- Tangani error di dalam skrip; jangan menyerahkan penafsiran ke agent.
- Beri pesan error yang informatif: sebut apa yang salah dan nilai apa yang tersedia.
- Tidak ada konstanta mistis. Setiap angka diberi komentar alasannya.
- Sebutkan paket yang dibutuhkan dan cara memasangnya; jangan berasumsi sudah terpasang.
- Path selalu garis miring depan (`scripts/x.py`), juga di Windows.

## Sumber di dalam Skill

Sertakan tabel seperti ini, supaya nanti bisa diaudit tanpa meriset ulang:

```markdown
## Sumber

| Klaim | Sumber | Tanggal | Versi | Keyakinan |
|---|---|---|---|---|
| Parameter `timeout` dalam detik | signature SDK (probe `inspect.signature`) | 2026-12-18 | sdk 2.4.1 | A |
| Batas 100 permintaan/menit | docs.example.com/limits | 2026-12-18 | - | B |
```

## Batas keras format

- `name`: maksimum 64 karakter, hanya huruf kecil, angka, tanda hubung. Tidak boleh memuat `anthropic` atau `claude`. Tidak boleh berisi tag XML.
- `description`: wajib, maksimum 1.024 karakter, tidak boleh kosong, tidak boleh berisi tag XML.
- `name` sebaiknya sama dengan nama direktori (Claude Code memakai nama direktori).
- Nama: gunakan bentuk gerund atau nomina yang spesifik (`memproses-pdf`, `analisis-spreadsheet`), bukan `helper`, `utils`, `tools`.

Periksa dengan `python scripts/validate_skill.py <dir>`.

## Daftar periksa akhir

```
- [ ] Deskripsi menyebut apa + kapan, memuat kata kunci yang diucapkan user
- [ ] Badan < 500 baris; detail ada di reference/ satu tingkat
- [ ] Tidak ada penjelasan hal umum yang sudah diketahui model
- [ ] Bagian rapuh ditulis sebagai perintah persis
- [ ] Ada cara memverifikasi hasil
- [ ] Ada bagian Gagal/penanganan untuk error yang realistis
- [ ] Ada tabel Sumber dengan tanggal, versi, keyakinan
- [ ] Tidak ada informasi waktu-sensitif di badan utama
- [ ] Path garis miring depan, nama berkas deskriptif
- [ ] evals/ berisi minimal satu positif, satu negatif
- [ ] validate_skill.py lulus
```
