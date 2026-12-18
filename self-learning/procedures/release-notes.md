# Prosedur: menulis catatan rilis dari dua arsip atau pustaka

Padanan dari `scripts/release_notes.py` untuk agent tanpa eksekusi kode. Langkah ini hanya membaca kedua sisi; satu-satunya berkas yang ditulis adalah catatan rilis di lokasi tujuan bila user memintanya. Cara menyusun daftar Skill tiap sisi dan membandingkannya ada di [library-diff.md](library-diff.md).

Tujuan: menjelaskan apa yang berubah antara dua versi pustaka — Skill baru, Skill dihapus, deskripsi berubah, berkas berubah — dalam satu halaman Markdown yang bisa dilampirkan ke rilis atau dikirim ke user.

## Langkah

1. Sisi kiri adalah versi lama dan sisi kanan versi baru; masing-masing boleh direktori pustaka Skill atau arsip zip. Kedua sisi harus ada; berkas yang ada tetapi bukan salah satunya → sampaikan `[GAGAL] kiri: <alasan>` atau `[GAGAL] kanan: <alasan>` dan berhenti.
2. Susun daftar Skill tiap sisi dan bandingkan seperti [library-diff.md](library-diff.md) langkah 2–3: Skill hanya di kiri, Skill hanya di kanan, deskripsi berbeda (spasi dirapikan dulu), dan berkas ditambah, dihapus, atau berubah isinya.
3. Susun halaman berurutan:
   - judul `# Catatan Rilis`, lalu baris `Perbandingan: <kiri> -> <kanan>`;
   - `## Skill baru` — tiap Skill `- \`<nama-direktori>\` — <deskripsi>` (deskripsi dari sisi kanan, spasi dirapikan, dipotong 120 karakter dan diakhiri `...` bila lebih; tanpa deskripsi → hanya namanya); `- tidak ada` bila kosong;
   - `## Skill dihapus` — `- \`<nama-direktori>\``; `- tidak ada` bila kosong;
   - `## Deskripsi berubah` — per Skill `### \`<nama-direktori>\``, lalu `- Sebelum: <lama>` dan `- Sesudah: <baru>` (deskripsi dipotong 120 karakter; kosong ditulis `-`); `- tidak ada` bila kosong;
   - `## Berkas berubah` — per Skill `### \`<nama-direktori>\``, lalu baris `- ditambah: ...`, `- dihapus: ...`, `- berubah: ...` hanya untuk yang ada isinya (tiap path di dalam backtick, dipisah koma); `- tidak ada` bila kosong.
4. Tanpa lokasi berkas tujuan → cetak halaman ke jawaban. Dengan lokasi berkas tujuan → tulis berkas itu (buat direktori induknya bila belum ada), lalu laporkan `Catatan rilis: <lokasi> (<N> Skill baru | <N> dihapus | <N> deskripsi | <N> berkas)`.
5. Bila berkas tujuan tidak bisa ditulis → sampaikan `[GAGAL] gagal menulis <lokasi>: <alasan>`.

## Bentuk laporan

```
# Catatan Rilis

Perbandingan: lama.zip -> baru.zip

## Skill baru

- `skill-baru` — Mengompres PDF ke ukuran kecil.

## Skill dihapus

- tidak ada

## Deskripsi berubah

### `skill-ubah`

- Sebelum: Versi satu.
- Sesudah: Versi dua.

## Berkas berubah

### `skill-ubah`

- ditambah: `reference/tambahan.md`
- dihapus: `reference/lama.md`
- berubah: `SKILL.md`
```

Bila ditulis ke berkas: `Catatan rilis: rilis.md (1 Skill baru | 0 dihapus | 1 deskripsi | 3 berkas)`

## Batas

- Jangan mengubah arsip maupun direktori pustaka; catatan rilis satu-satunya berkas yang ditulis.
- Jangan memotong nama Skill; hanya deskripsi yang dipotong 120 karakter.
- Jangan menyebut Skill sebagai "lebih baru" atau "lebih baik"; sebut hanya selisih dan arahnya (kiri lama, kanan baru).
- Jangan menghilangkan bagian yang kosong; tulis `- tidak ada` agar bentuknya tetap sama di tiap rilis.
