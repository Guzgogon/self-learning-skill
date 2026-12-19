# Prosedur: menyaring catatan ledger per rentang tanggal

Padanan dari `scripts/ledger_window.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`, bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: mengambil catatan yang tanggalnya di antara `--from` dan `--to` — untuk menjawab "apa yang saya catat dalam rentang tanggal ini" tanpa membaca JSONL satu per satu; laporan yang sama bisa ditulis sebagai berkas Markdown lewat `--out <berkas>`.

## Langkah

1. Tanggal yang diberikan harus berformat `YYYY-MM-DD` (tanggal ISO); tidak sah → `[GAGAL] tanggal --from tidak sah: <nilai> (pakai YYYY-MM-DD)` atau `[GAGAL] tanggal --to tidak sah: <nilai> (pakai YYYY-MM-DD)`, lalu berhenti.
2. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban. Ledger kosong → `Belum ada catatan di <lokasi>`.
3. Ambil tanggal tiap entri dari `date`, lalu `verified`. Entri tanpa tanggal yang sah tidak masuk rentang mana pun.
4. Saring: tanggal entri harus ≥ `--from` dan ≤ `--to`, keduanya inklusif. Batas boleh tidak diberi: tanpa `--from`, tidak ada batas awal; tanpa `--to`, tidak ada batas akhir; tanpa keduanya, semua catatan bertanggal diambil.
5. Urutkan hasil urut tanggal, lalu id.
6. Cetak `== Catatan ledger <lokasi> (<rentang>)` — `<rentang>` berisi `<from> s.d. <to>`, `sejak <from>`, `sampai <to>`, atau `semua tanggal`. Tiap catatan satu baris dengan format ringkas ledger: `   [<id>] <tanggal>  gap=<celah>  decision=<keputusan>  target=<target>  confidence=<keyakinan>`; target kosong ditulis `-`. Tanpa catatan → `   tidak ada catatan di rentang ini`.
7. Akhiri dengan `== Ringkasan`, lalu `   catatan: N`, `   keputusan: skill=… | patch=… | memory=… | none=…`, dan `   keyakinan: A=… | B=… | C=… | U=…`; keempat kunci selalu muncul walau nol, nilai lain dihitung apa adanya setelahnya.
8. Bila user memberi berkas tujuan (`--out <berkas>`), tulis laporan yang sama sebagai berkas Markdown: judul `# Catatan Ledger`, baris `Ledger: <lokasi> (<rentang>)`, satu baris `- [<id>] <tanggal>  gap=… decision=… target=… confidence=…` per catatan (atau `tidak ada catatan di rentang ini`), lalu `## Ringkasan` berisi `catatan:`, `keputusan:`, dan `keyakinan:`. Buat direktori induknya bila belum ada. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>`.
9. Keluaran stdout tidak berubah ketika `--out` dipakai: laporan tetap dicetak ke stdout seperti tanpa `--out`, tanpa baris tambahan untuk pemberitahuan berkas ditulis.

## Bentuk laporan

```
== Catatan ledger .learning/ledger.jsonl (2026-12-01 s.d. 2026-12-31)
   [2] 2026-12-02  gap=versi Python proyek  decision=memory  target=env:python  confidence=C
   [3] 2026-12-10  gap=membaca PDF  decision=skill  target=baca-pdf  confidence=A

== Ringkasan
   catatan: 2
   keputusan: skill=1 | patch=0 | memory=1 | none=0
   keyakinan: A=1 | B=0 | C=1 | U=0
```

Satu batas saja (`--from 2026-12-05`) memakai judul `(sejak 2026-12-05)`; tanpa batas memakai `(semua tanggal)`. Rentang tanpa catatan:

```
== Catatan ledger .learning/ledger.jsonl (2025-01-01 s.d. 2025-12-31)
   tidak ada catatan di rentang ini

== Ringkasan
   catatan: 0
   keputusan: skill=0 | patch=0 | memory=0 | none=0
   keyakinan: A=0 | B=0 | C=0 | U=0
```

Berkas Markdown dari `--out laporan/jendela.md`:

```
# Catatan Ledger

Ledger: .learning/ledger.jsonl (2026-12-01 s.d. 2026-12-31)

- [2] 2026-12-02  gap=versi Python proyek  decision=memory  target=env:python  confidence=C
- [3] 2026-12-10  gap=membaca PDF  decision=skill  target=baca-pdf  confidence=A

## Ringkasan

catatan: 2
keputusan: skill=1 | patch=0 | memory=1 | none=0
keyakinan: A=1 | B=0 | C=1 | U=0
```

Rentang tanpa catatan memakai baris `tidak ada catatan di rentang ini` di bawah `Ledger:` lalu `## Ringkasan` dengan angka nol. Keluaran stdout tetap sama persis dengan laporan biasa.

## Batas

- Jangan menulis atau mengubah ledger; ledger hanya dibaca. Satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan mengarang entri, tanggal, atau keyakinan yang tidak ada di ledger.
- Jangan memasukkan entri tanpa tanggal yang sah ke rentang mana pun, dan jangan mengarang tanggal untuknya.
- Jangan memotong batas di luar tanggalnya sendiri: `--from` dan `--to` sama-sama inklusif.
- Jangan mengurutkan hasil menurut urutan baris di berkas; urutkan menurut tanggal lalu id.
- Biarkan keluaran stdout sama persis saat `--out` dipakai; jangan menambah baris pemberitahuan "ditulis" di stdout.
- Jangan menulis berkas `--out` bila tanggal tidak sah atau ledger tidak ada atau kosong; cukup sampaikan kegagalannya.
- Jangan membuat direktori induk hanya untuk laporan stdout; buat hanya bila `--out` diberi dan belum ada.
- Jangan mengklaim berkas Markdown sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
- Jangan mencetak laporan bila tanggal tidak sah atau ledger tidak ada; sampaikan kegagalannya.
