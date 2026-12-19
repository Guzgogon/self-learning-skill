# Prosedur: mendaftar Skill di arsip beserta alasannya

Padanan dari `scripts/archive_list.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah.

Tujuan: mencetak daftar tiap direktori Skill yang diarsipkan di direktori arsip (default `.learning/archive`), urut nama, beserta tanggal dan alasan pemindahan dari entri ledger terakhir yang `target`-nya sama dengan nama Skill itu — atau `belum tercatat` bila tidak ada.

## Langkah

1. Direktori arsip (default `.learning/archive`) harus ada dan berupa direktori; tidak ada → sampaikan `[GAGAL] direktori arsip tidak ada: <path>`, berupa berkas → `[GAGAL] bukan direktori: <path>`, lalu berhenti.
2. Kumpulkan nama Skill di arsip: anak direktori yang berisi `SKILL.md`, urut nama direktori; anak direktori tanpa `SKILL.md` dan berkas biasa dilewati. Tanpa Skill → tulis `tidak ada direktori Skill di arsip ini` dan berhenti tanpa ringkasan.
3. Untuk tiap nama Skill, cari entri ledger dengan `target` yang sama:
   - lewati entri yang `date` dan `verified`-nya tidak bisa dibaca sebagai tanggal ISO;
   - pilih entri dengan tanggal paling akhir; bila tanggalnya sama, entri yang lebih akhir di berkas ledger yang dipakai;
   - alasan diambil dari `note` entri; bila kosong, pakai teks `gap`; bila keduanya kosong, tulis `(tanpa alasan)`.
4. Tampilkan `   <nama>  <tanggal> — <alasan>` untuk Skill yang tercatat, atau `   <nama>  belum tercatat` bila tidak ada entri yang cocok.
5. Akhiri dengan `Skill: N | tercatat: X | belum tercatat: Y`.

## Bentuk laporan

```
== Daftar arsip ~/.claude/arsip (2 Skill)
   baca-pdf  2026-12-19 — sudah usang
   kompres-pdf  belum tercatat

== Ringkasan
   Skill: 2 | tercatat: 1 | belum tercatat: 1
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pendaftaran ini hanya membaca.
- Jangan memakai entri ledger milik target lain, dan jangan memilih entri lama padahal ada entri yang lebih baru.
- Jangan mengarang alasan bila entri tidak punya `note` maupun `gap`; tulis `(tanpa alasan)`.
- Jangan mengklaim daftar sudah dibuat bila direktori arsip tidak ada atau bukan direktori; sampaikan kegagalannya.
