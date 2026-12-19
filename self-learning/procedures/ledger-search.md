# Prosedur: mencari catatan ledger dengan pola regex atau kata

Padanan dari `scripts/ledger_search.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`, bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: mencari satu pola regex di catatan ledger — untuk menemukan kembali catatan yang menyebut topik tertentu di `gap`, `note`, atau `target` tanpa membaca JSONL satu per satu; laporan yang sama bisa ditulis sebagai berkas Markdown lewat `--out <berkas>`.

## Langkah

1. Pola harus berupa regex Python yang sah (tanpa peka baris baru, peka huruf besar/kecil); pola kosong → `[GAGAL] pola tidak boleh kosong`, pola tidak sah → `[GAGAL] pola tidak sah: <pola> (<alasan>)`, lalu berhenti.
2. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban. Ledger kosong → `Belum ada catatan di <lokasi>`.
3. Untuk tiap entri, cari pola di gabungan teks `gap`, `note`, dan `target`; entri adalah objek JSON dan pola cocok di salah satu field itu berarti catatan masuk.
4. Urutkan catatan yang cocok: tanggal dulu (dari `date`, lalu `verified`) urut dari terlama, lalu id; entri tanpa tanggal yang sah diletakkan di akhir.
5. Cetak `== Cari catatan ledger <lokasi> (<pola>) (<N> cocok)`. Tiap catatan cocok satu baris dengan format ringkas ledger: `   [<id>] <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`; target kosong ditulis `-`. Tanpa catatan cocok → `   tidak ada catatan yang cocok`.
6. Akhiri dengan `== Ringkasan` dan `   catatan: T | cocok: N` (T = semua catatan di ledger, N = catatan yang cocok).
7. Bila user memberi berkas tujuan (`--out <berkas>`), tulis laporan yang sama sebagai berkas Markdown: judul `# Pencarian Ledger`, baris `Cari: <pola>` dan `Ledger: <lokasi>`, satu baris `- [<id>] <tanggal>  gap=… decision=… target=… confidence=…` per catatan yang cocok (atau baris `tidak ada catatan yang cocok`), lalu `## Ringkasan` berisi `catatan: T | cocok: N`. Buat direktori induknya bila belum ada. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>`.
8. Keluaran stdout tidak berubah ketika `--out` dipakai: laporan tetap dicetak ke stdout seperti tanpa `--out`, tanpa baris tambahan untuk pemberitahuan berkas ditulis.

## Bentuk laporan

```
== Cari catatan ledger .learning/ledger.jsonl (pdf) (1 cocok)
   [1] 2026-12-10  gap=membaca PDF hasil scan  decision=skill  target=baca-pdf  confidence=B

== Ringkasan
   catatan: 4 | cocok: 1
```

Tanpa catatan cocok:

```
== Cari catatan ledger .learning/ledger.jsonl (tidak-ada-kata-ini) (0 cocok)
   tidak ada catatan yang cocok

== Ringkasan
   catatan: 1 | cocok: 0
```

Berkas Markdown dari `--out laporan/cari.md`:

```
# Pencarian Ledger

Cari: pdf
Ledger: .learning/ledger.jsonl

- [1] 2026-12-10  gap=membaca PDF hasil scan  decision=skill  target=baca-pdf  confidence=B

## Ringkasan

catatan: 4 | cocok: 1
```

Tanpa catatan cocok, berkas memakai baris `tidak ada catatan yang cocok` di bawah `Ledger:` lalu `## Ringkasan` dengan angka nol. Keluaran stdout tetap sama persis dengan laporan biasa; `--out` tidak menambah baris apa pun di stdout.

## Batas

- Ledger hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan menganggap pola sebagai teks biasa: pola adalah regex, jadi karakter khusus seperti `|`, `.*`, dan `(` punya arti; minta pola di-escape bila user mencari kata yang memuatnya.
- Jangan mencari di field lain selain `gap`, `note`, dan `target`.
- Jangan mengurutkan catatan cocok menurut urutan baris di berkas; urutkan menurut tanggal lalu id, dan entri tanpa tanggal di akhir.
- Jangan menganggap pola kosong cocok dengan semua catatan; pola kosong adalah masukan tidak sah.
- Biarkan keluaran stdout sama persis saat `--out` dipakai; jangan menambah baris pemberitahuan "ditulis" di stdout.
- Jangan menulis berkas `--out` bila pola tidak sah atau ledger tidak ada atau kosong; cukup sampaikan kegagalannya.
- Jangan membuat direktori induk hanya untuk laporan stdout; buat hanya bila `--out` diberi dan belum ada.
- Jangan mengklaim berkas Markdown sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
- Jangan mencetak laporan bila pola tidak sah atau ledger tidak ada; sampaikan kegagalannya.
