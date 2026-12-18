# Kuirk modul csv

Detail yang tidak terlihat dari contoh singkat di dokumentasi. Ringkasan alur ada di [../SKILL.md](../SKILL.md).

## Membuka berkas

`csv.reader` dan `csv.writer` meminta berkas dibuka dengan `newline=''`. Kalau tidak:

- pada Windows, setiap baris yang ditulis mendapat baris kosong tambahan karena `lineterminator` default adalah `\r\n` lalu diterjemahkan lagi oleh mode teks;
- pada pembacaan, baris baru di dalam sel yang dikutip dapat terbelah karena penerjemahan baris baru bawaan.

`open(..., encoding=...)` tetap berlaku seperti biasa; `csv` tidak mendeteksi encoding.

## Nilai sel

- `reader` mengembalikan daftar string; tidak ada konversi angka atau boolean otomatis.
- Pengecualian: dengan `quoting=csv.QUOTE_NONNUMERIC`, field yang tidak dikutip diubah menjadi `float` saat dibaca. Tipe seperti `bool`, `Fraction`, atau `IntEnum` punya bentuk string yang tidak bisa diubah ke `float`, sehingga tidak bisa dibaca pada mode `QUOTE_NONNUMERIC` dan `QUOTE_STRINGS`.
- `csv.writer` menulis `None` sebagai string kosong. Ini bukan transformasi yang bisa dibalik; saat dibaca kembali, sel kosong menjadi `""`, bukan `None`.
- Semua nilai non-string lain diubah dengan `str()` sebelum ditulis.

## DictReader dan DictWriter

- `DictReader` tanpa `fieldnames` memakai baris pertama sebagai nama kolom dan tidak mengembalikannya sebagai data. Bila `fieldnames` diberikan, baris pertama ikut dikembalikan sebagai data.
- Baris dengan kolom lebih: sisanya masuk daftar di `row[restkey]` (`restkey` default `None`).
- Baris dengan kolom kurang: nilai yang hilang diisi `restval` (default `None`).
- Sejak Python 3.8 baris `DictReader` bertipe `dict`; sebelumnya `OrderedDict` (3.6–3.7).
- `DictWriter` mewajibkan `fieldnames`. Key di luar daftar memicu `ValueError` dengan `extrasaction='raise'` (default); `extrasaction='ignore'` membuangnya diam-diam. `restval` default `''`.

## Batas ukuran field

`csv.field_size_limit()` mengembalikan batas ukuran satu field dan `csv.field_size_limit(n)` mengubahnya untuk seluruh proses. Bila satu field melebihi batas, parser melempar `csv.Error: field larger than field limit`. Naikkan sebelum membaca berkas yang selnya panjang, misalnya `csv.field_size_limit(10**8)`. Ini pengaturan global; pulihkan nilainya bila pustaka lain memakai batas sempit.

## Dialek dan Sniffer

- `lineterminator` writer default `'\r\n'`; `reader` mengabaikannya dan mengenali `'\r'` maupun `'\n'` sebagai akhir baris.
- `skipinitialspace` default `False`; spacer setelah delimiter ikut masuk field kecuali diaktifkan.
- `strict` default `False`; dengan `True`, input CSV yang buruk melempar `csv.Error`, bukan diterima apa adanya.
- `Sniffer.sniff()` memilih delimiter dari contoh; bila beberapa cocok, urutan `preferred` (`[',', '\t', ';', ' ', ':']`) yang menentukan. `Sniffer.has_header()` hanya heuristik dengan positif dan negatif palsu, jadi jangan dijadikan satu-satunya dasar.
- `csv.Error` adalah exception modul; tangkap bersama `reader.line_num` untuk menyebut baris yang rusak.
