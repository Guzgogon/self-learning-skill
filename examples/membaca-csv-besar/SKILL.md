---
name: membaca-csv-besar
description: Membaca dan menulis CSV besar per baris dengan modul csv Python, termasuk baris yang kolomnya kurang atau berlebih dan field di atas batas default. Gunakan saat menangani CSV besar, ekspor spreadsheet, atau error _csv.Error field larger than field limit.
---

# Membaca CSV Besar

## Ringkas

Membaca dan menulis CSV sebagai aliran baris dengan modul `csv` standar: hemat memori untuk berkas besar, dan tetap benar pada baris yang kolomnya kurang, berlebih, atau memuat koma dan kutip di dalam sel.

## Kapan dipakai

- Berkas CSV berukuran besar atau jumlah barisnya tidak diketahui.
- CSV hasil ekspor spreadsheet yang memuat koma, kutip, atau baris baru di dalam sel.
- Error `_csv.Error: field larger than field limit` saat membaca kolom panjang (misalnya HTML atau JSON di satu sel).

## Prasyarat

Python 3.8+ dengan modul `csv` bawaan; tanpa paket tambahan.

## Langkah

1. Buka berkas dengan `newline=""`; ini wajib untuk `csv` dan berlaku juga saat menulis. Sebutkan `encoding` bila berkas bukan UTF-8.

```python
import csv

with open("data.csv", newline="", encoding="utf-8") as fh:
    reader = csv.reader(fh)
    header = next(reader, None)
    if not header:
        raise SystemExit("data.csv kosong")
    for row in reader:
        ...
```

2. Olah per baris dan langsung buang; jangan `fh.read()` atau `list(reader)` untuk berkas besar.
3. Bila kolom dicari berdasarkan nama, pakai `csv.DictReader`. Baris yang kolomnya kurang diisi `None` (`restval`); kolom berlebih disimpan di bawah `None` (`restkey`). Periksa keduanya, jangan berasumsi panjang baris selalu sama dengan header.
4. Saat menulis, `csv.DictWriter` mewajibkan `fieldnames`; key di luar daftar itu memicu `ValueError` kecuali `extrasaction="ignore"`. Pembungkusan kutip untuk sel yang memuat koma sudah otomatis pada `QUOTE_MINIMAL`.
5. Bila ada field sangat panjang, naikkan batas sebelum membaca: `csv.field_size_limit(10**8)`. Nilai batas saat ini dapat diperiksa dengan `csv.field_size_limit()`.
6. Untuk berkas yang delimiter-nya tidak jelas (misalnya titik koma), `csv.Sniffer().sniff(sample)` hanya petunjuk: ia heuristik dan bisa salah, jadi konfirmasi dengan beberapa baris pertama.

Detail kuirk dan tabel lengkap: [reference/kuirk-csv.md](reference/kuirk-csv.md).

## Verifikasi

Jalankan dari shell; keluaran yang diharapkan tertulis di komentar.

```
python -c "import csv; print(csv.field_size_limit())"                      # 131072 (batas default)
python -c "import csv, io; print(type(list(csv.reader(io.StringIO('a,b\n1,2\n')))[1][1]).__name__)"   # str
python -c "import csv, io; rows=list(csv.DictReader(io.StringIO('a,b\n1\n'))); print(rows[0]['b'])"  # None
```

Atau jalankan check mesin yang sama dengan `python self-learning/scripts/run_evals.py examples`.

## Gagal dan penanganannya

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `_csv.Error: field larger than field limit` | satu sel lebih panjang dari batas default | panggil `csv.field_size_limit(10**8)` sebelum membaca |
| Baris kosong di antara record setelah ditulis | berkas keluaran dibuka tanpa `newline=""` | buka dengan `newline=""` |
| `ValueError: dict contains fields not in fieldnames` | `DictWriter` menerima key di luar `fieldnames` | tambahkan key ke `fieldnames` atau pakai `extrasaction="ignore"` |
| `UnicodeDecodeError` | berkas bukan UTF-8 | sebutkan `encoding="latin-1"` atau encoding aslinya pada `open` |
| `StopIteration` pada `next(reader)` | berkas kosong | pakai `next(reader, None)` dan berhenti dengan pesan sendiri |
| Delimiter salah terdeteksi | `Sniffer` hanya heuristik | periksa beberapa baris pertama dan tetapkan `delimiter` secara eksplisit |

## Sumber

| Klaim | Sumber | Tanggal | Versi | Keyakinan |
|---|---|---|---|---|
| `csv.reader` dan `csv.writer` meminta berkas dibuka dengan `newline=''` | docs.python.org/3/library/csv.html | 2026-12-18 | Python 3.15.3 docs | B |
| `reader` mengembalikan daftar string tanpa konversi tipe kecuali `QUOTE_NONNUMERIC` | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `DictReader` mengisi kolom kurang dengan `restval` (default `None`) dan menaruh kolom lebih di `restkey` | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `DictWriter` mewajibkan `fieldnames`; key berlebih memicu `ValueError` kecuali `extrasaction='ignore'` | idem | 2026-12-18 | Python 3.15.3 docs | B |
| `csv.field_size_limit()` mengembalikan dan mengubah batas ukuran field; `Sniffer` adalah heuristik | idem | 2026-12-18 | Python 3.15.3 docs | B |
| Default `csv.field_size_limit()` adalah 131072 | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| `reader` mengembalikan nilai sel bertipe `str` | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| Baris `DictReader` dengan kolom kurang memberi `None` untuk kolom yang hilang | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |
| `csv.writer` dengan `QUOTE_MINIMAL` mengutip field yang memuat delimiter | probe di `evals/evals.json`, dijalankan CI | 2026-12-18 | Python 3.8 & 3.12 | A |

Status: trial — lolos validasi dan check mesin di `evals/`; belum dipakai pada tugas nyata di luar contoh.
