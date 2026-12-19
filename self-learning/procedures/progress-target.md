# Prosedur: riwayat catatan per target Skill dari ledger

Padanan dari `scripts/progress_target.py` untuk agent tanpa eksekusi kode. Ledger `.learning/ledger.jsonl` (satu objek JSON per baris) hanya dibaca; satu-satunya berkas yang ditulis adalah berkas tujuan `--out`, bila user memberinya. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menampilkan riwayat per target Skill urut nama — jumlah catatan, tanggal terakhir, keputusan terakhir, dan sebaran keyakinan — atau tanda `belum tercatat` bila target tidak punya catatan; laporan yang sama bisa ditulis sebagai berkas Markdown lewat `--out <berkas>`.

## Langkah

1. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti. Baca semua entri; baris yang bukan JSON sah dilewati dan disebut di jawaban. Ledger kosong → `Belum ada catatan di <lokasi>` dan berhenti.
2. Kelompokkan entri per `target`; entri tanpa `target` masuk kelompok `(tanpa target)`. Urutkan kelompok urut nama target.
3. Untuk tiap kelompok, urutkan entri dari yang paling lama: tanggal ISO dari `date`, lalu `verified`, lalu `id`. Entri terakhir adalah entri paling akhir setelah diurutkan, bukan baris terakhir di berkas.
4. Untuk tiap target, hitung empat hal:
   - **jumlah catatan** — banyaknya entri untuk target itu;
   - **tanggal terakhir** — tanggal ISO entri terakhir; entri tanpa tanggal → `(tanpa tanggal)`;
   - **keputusan terakhir** — `decision` entri terakhir, atau `?` bila tidak ada;
   - **sebaran keyakinan** — jumlah `A`, `B`, `C`, `U`; keempat kunci selalu muncul walau nol, dan nilai lain dihitung apa adanya (mis. `?=1`).
5. Cetak satu bagian per target: `== <nama-target> (<N> catatan)`, lalu `tanggal terakhir:`, `keputusan terakhir:`, dan `keyakinan:`.
6. Bila user menyebut satu target (`--target <nama>`), cetak hanya target itu. Target tanpa catatan → `   <nama>  belum tercatat`.
7. Akhiri dengan `== Ringkasan` dan `target: N | tercatat: X | belum tercatat: Y`; dengan `--target`, N = 1 dan X/Y menunjukkan apakah target itu punya catatan.
8. Bila user memberi berkas tujuan (`--out <berkas>`), tulis laporan yang sama sebagai berkas Markdown: judul `# Riwayat Target Skill`, baris `Ledger: <lokasi> (<N> target)`, satu bagian `## <nama-target>` berisi `- catatan:`, `- tanggal terakhir:`, `- keputusan terakhir:`, dan `- keyakinan:` (atau `- belum tercatat` untuk target tanpa catatan), lalu bagian `## Ringkasan`. Buat direktori induknya bila belum ada. Gagal menulis → `[GAGAL] gagal menulis <berkas>: <alasan>`.
9. Keluaran stdout tidak berubah ketika `--out` dipakai: laporan tetap dicetak ke stdout seperti tanpa `--out`, dan tidak ada baris tambahan di stdout untuk pemberitahuan berkas ditulis.

## Bentuk laporan

```
== Riwayat target .learning/ledger.jsonl (2 target)

== baca-pdf-scan (1 catatan)
   tanggal terakhir: 2026-12-10
   keputusan terakhir: skill
   keyakinan: A=0 | B=0 | C=1 | U=0

== pakai-sdk-x (2 catatan)
   tanggal terakhir: 2026-12-02
   keputusan terakhir: patch
   keyakinan: A=1 | B=1 | C=0 | U=0

== Ringkasan
   target: 2 | tercatat: 2 | belum tercatat: 0
```

Satu target yang belum punya catatan (`--target tidak-tercatat`):

```
== Riwayat target .learning/ledger.jsonl (1 target)
   tidak-tercatat  belum tercatat

== Ringkasan
   target: 1 | tercatat: 0 | belum tercatat: 1
```

Berkas Markdown dari `--out laporan/riwayat.md`:

```
# Riwayat Target Skill

Ledger: .learning/ledger.jsonl (2 target)

## baca-pdf-scan

- catatan: 1
- tanggal terakhir: 2026-12-10
- keputusan terakhir: skill
- keyakinan: A=0 | B=0 | C=1 | U=0

## pakai-sdk-x

- catatan: 2
- tanggal terakhir: 2026-12-02
- keputusan terakhir: patch
- keyakinan: A=1 | B=1 | C=0 | U=0

## Ringkasan

target: 2 | tercatat: 2 | belum tercatat: 0
```

Untuk target tanpa catatan, bagiannya hanya berisi `- belum tercatat`. Keluaran stdout tetap sama persis dengan laporan biasa; `--out` tidak menambah baris apa pun di stdout.

## Batas

- Jangan menulis atau mengubah ledger; ledger hanya dibaca. Satu-satunya berkas yang ditulis adalah berkas tujuan `--out`.
- Jangan mengarang entri, tanggal, atau keyakinan yang tidak ada di ledger.
- Jangan menghitung entri tanpa `confidence` yang sah sebagai `U`; sebaran mengikuti nilainya apa adanya.
- Jangan menandai target `belum tercatat` bila ledger punya catatan untuk nama itu; cocokkan nama target persis.
- Jangan mengambil entri terakhir dari urutan baris di berkas; pakai tanggal lalu id.
- Biarkan keluaran stdout sama persis saat `--out` dipakai; jangan menambah baris pemberitahuan "ditulis" di stdout.
- Jangan menulis berkas `--out` bila ledger tidak ada atau kosong; sampaikan kegagalannya lebih dulu.
- Jangan membuat direktori induk hanya untuk laporan stdout; buat hanya bila `--out` diberi dan belum ada.
- Jangan mengklaim berkas Markdown sudah ditulis bila gagal menulis; sampaikan `[GAGAL] gagal menulis <berkas>: <alasan>`.
- Jangan mencetak laporan bila ledger tidak ada atau bukan berkas; sampaikan kegagalannya.
