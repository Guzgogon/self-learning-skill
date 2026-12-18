# Memilih API tempfile

Detail yang tidak terlihat dari contoh singkat di dokumentasi. Ringkasan alur ada di [../SKILL.md](../SKILL.md).

## Perbandingan

| API | Nama terlihat di disk | Pembersihan | Catatan |
|---|---|---|---|
| `TemporaryFile()` | tidak (POSIX) atau ya (platform lain) | saat ditutup | "your code should not rely on a temporary file created using this function having or not having a visible name" |
| `NamedTemporaryFile()` | ya, selalu | `delete` (default `True`) | nama bisa diambil dari atribut `name` |
| `mkstemp()` | ya, absolut | manual | kembalian `(fd, path)`; `fd` Anda yang menutup |
| `mkdtemp()` | ya, absolut | manual | mengembalikan path direktori |
| `TemporaryDirectory()` | ya, absolut | otomatis | context manager atau `cleanup()` |
| `SpooledTemporaryFile(max_size)` | tidak | saat ditutup | di memori sampai melewati `max_size`, lalu pindah ke disk |
| `mktemp()` | tidak ada | - | deprecated sejak 2.3, tidak aman |

## NamedTemporaryFile: delete dan delete_on_close

- `delete=True` (default) dan `delete_on_close=True` (default): berkas dihapus begitu ditutup.
- `delete=True` dan `delete_on_close=False` (sejak 3.12): berkas tetap ada setelah `close()`, dihapus saat keluar blok `with` atau saat objek di-finalisasi.
- `delete=False`: berkas tidak dihapus; `delete_on_close` diabaikan. Cocok untuk Python 3.8–3.11 yang belum punya `delete_on_close`.
- Membuka ulang berkas lewat namanya setelah ditutup: di POSIX selalu bisa. Di Windows aman bila salah satu terpenuhi: `delete=False`; handle tambahan dibuka dengan akses delete (mis. `os.open(... O_TEMPORARY)`); atau `delete=True`, `delete_on_close=False`, dan semua handle tambahan sudah ditutup sebelum keluar blok.
- Di Windows dengan `delete_on_close=False`, bila direktori tidak memberi hak hapus, `os.unlink()` saat keluar blok gagal dengan `PermissionError`.
- Pada POSIX, proses yang dihentikan paksa dengan `SIGKILL` tidak bisa menghapus `NamedTemporaryFile` yang dibuatnya.

## Keamanan nama

Membuka ulang berkas sementara lewat namanya hanya aman bila direktori berkas itu tidak bisa diubah pengguna tak tepercaya (dokumen merujuk CWE 377). Karena itu `mktemp()` dianggap tidak aman: pemilihan nama dan pembuatan berkas terjadi terpisah, sehingga proses lain bisa menyelip.

## mkstemp dan mkdtemp

- `mkstemp()` membuat berkas dengan aman dan mengembalikan `(fd, path)`; `fd` tidak diwariskan ke proses anak. Pemanggil wajib menutup `fd` (`os.close`) lalu menghapus berkasnya.
- `mkdtemp()` mengembalikan path direktori sementara; sejak Python 3.12 hasilnya selalu absolut, bahkan bila `dir` diberikan sebagai path relatif. Pemanggil wajib menghapus direktori dan isinya.
- Keduanya menerima `suffix`, `prefix`, dan `dir`. `mkstemp()` tidak menaruh titik antara nama dan suffix; taruh titik di awal `suffix` bila perlu.
- `mkdtemp()` dan `mkstemp()` melempar auditing event `tempfile.mkstemp` / `tempfile.mkdtemp` dengan argumen `fullpath`.

## Di mana berkas dibuat

Default mengikuti `tempfile.gettempdir()`: `TMPDIR`, `TEMP`, `TMP`, lalu lokasi bawaan platform, dan sebagai upaya terakhir direktori kerja saat ini. Pakai argumen `dir=` untuk menaruh berkas sementara di direktori lain (misalnya di direktori yang sama dengan berkas keluaran); jangan mengubah `tempfile.tempdir` global kecuali terpaksa.
