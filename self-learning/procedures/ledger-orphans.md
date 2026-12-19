# Prosedur: target di ledger yang tidak punya Skill di pustaka

Padanan dari `scripts/ledger_orphans.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas: ledger `.learning/ledger.jsonl` dan direktori pustaka Skill. Format entri ledger ada di [ledger.md](ledger.md).

Tujuan: menemukan target di ledger yang tidak punya direktori Skill berisi `SKILL.md` di pustaka — supaya catatan yang menunjuk Skill yang sudah pindah atau tidak ada bisa dibersihkan atau ditindaklanjuti.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; tidak ada → `[GAGAL] direktori pustaka tidak ada: <dir>`, berupa berkas → `[GAGAL] bukan direktori: <dir>`, lalu berhenti. Ledger harus ada dan berupa berkas; tidak ada → `[GAGAL] ledger tidak ditemukan: <lokasi>` dan berhenti.
2. Baca semua entri ledger; baris yang bukan JSON sah dilewati dan disebut di jawaban. Kelompokkan entri per `target`; entri tanpa `target` dilewati.
3. Daftar Skill pustaka: anak direktori langsung di pustaka yang berisi `SKILL.md`. Direktori yang ada tanpa `SKILL.md` tidak dihitung sebagai Skill.
4. Bagi target urut nama:
   - **kunci memori** — target yang memuat titik dua (mis. `env:python`, `project:toolchain`); bukan nama Skill, jadi dilewati dan dicatat terpisah;
   - **ada di pustaka** — nama target sama persis dengan direktori Skill di pustaka;
   - **tanpa Skill** — selain keduanya; ini yang dilaporkan.
5. Cetak `== Target tanpa Skill <dir-pustaka> (<N> target)`, lalu satu baris per target tanpa Skill urut nama: `   <nama>  <N> catatan  tanggal terakhir: <YYYY-MM-DD>`. Tanggal terakhir adalah tanggal ISO terbaru dari `date` lalu `verified`; tanpa tanggal → `(tanpa tanggal)`. Tanpa target tanpa Skill → `   tidak ada target tanpa Skill di ledger`.
6. Bila ada kunci memori, cetak bagian terpisah `== Kunci memori (dilewati, <M>)` dengan satu baris `   <kunci>  <N> catatan` per kunci urut nama; tanpa kunci memori, bagian ini tidak dicetak.
7. Akhiri dengan `== Ringkasan` dan `   target: T | di pustaka: X | tanpa Skill: Y | kunci memori: Z`: T semua target di ledger, X target yang ada di pustaka, Y target tanpa Skill, Z kunci memori yang dilewati.

## Bentuk laporan

```
== Target tanpa Skill ~/.claude/skills (2 target)
   pakai-sdk-lama  2 catatan  tanggal terakhir: 2026-12-02
   skill-hilang  1 catatan  tanggal terakhir: 2026-12-10

== Kunci memori (dilewati, 1)
   env:python  2 catatan

== Ringkasan
   target: 4 | di pustaka: 1 | tanpa Skill: 2 | kunci memori: 1
```

Tanpa target tanpa Skill:

```
== Target tanpa Skill ~/.claude/skills (0 target)
   tidak ada target tanpa Skill di ledger

== Ringkasan
   target: 1 | di pustaka: 1 | tanpa Skill: 0 | kunci memori: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pemeriksaan ini hanya membaca.
- Jangan menghapus atau memindahkan catatan ledger, dan jangan menyentuh direktori Skill.
- Jangan melaporkan direktori yang ada tanpa `SKILL.md` sebagai Skill ada di pustaka; itu tetap target tanpa Skill.
- Jangan memasukkan target berkunci memori (memuat titik dua) ke daftar target tanpa Skill; laporkan di bagian terpisah.
- Jangan menganggap target cocok dengan Skill karena namanya mirip; cocokkan nama target persis dengan nama direktori Skill.
- Jangan mencetak laporan bila direktori pustaka atau ledger tidak ada atau tidak sah; sampaikan kegagalannya.
