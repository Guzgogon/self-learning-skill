---
name: berkas-sementara-aman
description: Membuat berkas dan direktori sementara dengan modul tempfile lalu membersihkannya tanpa sisa: TemporaryFile, NamedTemporaryFile, mkstemp, mkdtemp, dan TemporaryDirectory. Gunakan saat menulis berkas antara, butuh nama berkas nyata untuk dibuka ulang, atau membersihkan direktori kerja pengujian.
---

# Berkas Sementara Aman

## Ringkas

Memilih API `tempfile` yang tepat untuk berkas atau direktori antara, membacanya ulang bila perlu, dan tidak meninggalkan sisa di disk setelah selesai.

## Kapan dipakai

- Menulis berkas antara (unduhan, ekspor, cache sementara) yang tidak boleh tertinggal.
- Butuh nama berkas nyata untuk dibuka ulang atau diteruskan ke proses lain.
- Menyiapkan direktori kerja sementara untuk pengujian.

## Prasyarat

Python 3.8+ dengan modul `tempfile` bawaan; tanpa paket tambahan.

## Langkah

1. Pilih API sesuai kebutuhan memakai tabel ini:

| Kebutuhan | API | Siapa yang menghapus |
|---|---|---|
| Berkas tanpa nama, dibaca dan ditulis di dalam satu blok | `TemporaryFile()` | hilang saat ditutup |
| Berkas bernama, nama tetap dipakai setelah ditutup | `NamedTemporaryFile(delete=False)` atau `delete_on_close=False` (3.12+) | kode Anda, atau keluar blok `with` |
| Butuh file descriptor dan path sekaligus | `mkstemp()` | kode Anda (`os.close(fd)` lalu `os.remove(path)`) |
| Direktori kerja sementara | `TemporaryDirectory()` | otomatis saat keluar blok `with` atau `cleanup()` |
| Direktori sementara tanpa context manager | `mkdtemp()` | kode Anda (hapus isinya lalu direktorinya) |

2. Selalu pakai `with` bila bisa, supaya pembersihan tetap terjadi meski ada exception.
3. Untuk `NamedTemporaryFile` yang namanya perlu dibuka ulang setelah ditutup: di Python 3.8–3.11 pakai `delete=False` lalu hapus sendiri; di Python 3.12+ `delete_on_close=False` di dalam `with` membuat berkas dihapus saat keluar blok.
4. Untuk `mkstemp()`: kembaliannya `(fd, path)`; tutup `fd` dengan `os.close(fd)` dan hapus `path` dengan `os.remove(path)` sendiri.
5. Untuk `mkdtemp()`: kembaliannya path absolut; hapus direktorinya sendiri setelah selesai.
6. Jangan pakai `tempfile.mktemp()`; ia deprecated sejak Python 2.3 dan tidak aman karena berkas bisa dibuat proses lain di antara pemilihan nama dan pembuatan.
7. Bila berkas sementara dibuka ulang lewat namanya, pastikan direktorinya tidak bisa diubah pengguna tak tepercaya.

Detail dan perbedaan antar-platform: [reference/tempfile.md](reference/tempfile.md).

## Verifikasi

Jalankan dari shell; keluaran yang diharapkan `ada`, lalu `hilang`.

```
python -c "import tempfile, os; f=tempfile.NamedTemporaryFile(delete=False); f.close(); print('ada' if os.path.exists(f.name) else 'hilang'); os.unlink(f.name)"
python -c "import tempfile, os; d=tempfile.TemporaryDirectory(); p=d.name; d.cleanup(); print('hilang' if not os.path.exists(p) else 'ada')"
```

Atau jalankan check mesin yang sama dengan `python self-learning/scripts/run_evals.py examples`.

## Gagal dan penanganannya

| Gejala | Penyebab | Tindakan |
|---|---|---|
| Berkas hilang saat dibuka ulang lewat `f.name` | `NamedTemporaryFile` default `delete=True` menghapus berkas saat ditutup | pakai `delete=False`, atau `delete_on_close=False` di Python 3.12+ |
| `TypeError` menyebut `delete_on_close` | parameter itu baru ada di Python 3.12 | pakai `delete=False` untuk Python 3.8–3.11 |
| Sisa berkas `tmp*` di direktori sementara | `mkstemp()` tidak menghapus apa pun; pemanggil yang wajib | tutup `fd` dan `os.remove(path)` di blok `finally` |
| Direktori sementara masih ada setelah tes | `mkdtemp()` tidak punya pembersihan otomatis | pakai `TemporaryDirectory()` atau hapus isi lalu direktorinya sendiri |
| `PermissionError` saat keluar blok `with` di Windows | berkas dibuka lagi lewat handle lain yang belum ditutup, dengan `delete_on_close=False` | tutup semua handle tambahan sebelum keluar blok |

## Sumber

| Klaim | Sumber | Tanggal | Versi | Keyakinan |
|---|---|---|---|---|
| `NamedTemporaryFile` default `delete=True` menghapus berkas saat ditutup; `delete_on_close` ditambahkan di 3.12 dan `delete=False` membuat pemanggil menghapus sendiri | docs.python.org/3/library/tempfile.html | 2026-12-18 | Python 3.15.3 docs | B |
| `mkstemp()` mengembalikan `(fd, path)` dan pemanggil wajib menutup `fd` serta menghapus berkas | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `mkdtemp()` mengembalikan path absolut dan pemanggil wajib menghapus direktorinya | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `mktemp()` deprecated sejak 2.3 karena rawan serangan; gantinya `NamedTemporaryFile(delete=False)` atau `mkstemp()` | idem | 2026-12-18 | Python 3.15.3 docs | B |
| Membuka ulang berkas sementara lewat nama hanya aman bila direktorinya tepercaya (CWE-377) | idem | 2026-12-18 | Python 3.15.3 docs | B |
| Di Windows, handle tambahan yang masih terbuka membuat `os.unlink()` gagal dengan `PermissionError` saat keluar blok `NamedTemporaryFile(delete_on_close=False)` | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `NamedTemporaryFile(delete=False)` membiarkan berkas tetap ada setelah `close()` | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| `mkstemp()` membuat berkas nyata yang harus dihapus pemanggil | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| `TemporaryDirectory().cleanup()` menghapus direktorinya | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| `mkdtemp()` mengembalikan path absolut | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |

Status: trial — lolos validasi dan check mesin di `evals/`; belum dipakai pada tugas nyata di luar contoh.
