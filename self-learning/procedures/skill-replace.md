# Prosedur: mengganti satu teks di seluruh berkas Skill

Padanan dari `scripts/skill_replace.py` untuk agent tanpa eksekusi kode. Langkah ini hanya menulis berkas di `SKILL.md`, `reference/`, dan `evals/`; berkas lain tidak disentuh.

Tujuan: mengganti semua kemunculan satu teks dengan teks lain di `SKILL.md`, `reference/`, dan `evals/` semua Skill dalam satu direktori pustaka, lalu melaporkan berkas dan jumlah penggantian per Skill.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] bukan direktori: <dir>` dan berhenti. Teks yang dicari tidak boleh kosong → `[GAGAL] teks yang dicari tidak boleh kosong`.
2. Untuk tiap Skill (anak direktori berisi `SKILL.md`, urut nama direktori), periksa hanya `SKILL.md`, semua berkas di `reference/`, dan semua berkas di `evals/`, urut path relatif; berkas lain di direktori Skill tidak disentuh.
3. Untuk tiap berkas, hitung kemunculan teks yang dicari. Tidak ada kemunculan → berkas dilewati. Ada kemunculan → ganti semua kemunculannya dengan teks pengganti; bila hasilnya sama dengan isi lama (mis. teks pengganti sama dengan teks yang dicari), berkas tidak ditulis ulang dan tidak dilaporkan.
4. Mode biasa: tulis tiap berkas yang berubah, lalu laporkan per Skill `diganti: <path-relatif> (<N> penggantian)`. Mode rencana (`--check`): jangan menulis apa pun, pakai `akan diganti: <path-relatif> (<N> penggantian)` dan tambahkan `--check: tidak ada berkas yang ditulis` di bawah ringkasan bila ada yang akan diganti.
5. Skill tanpa berkas yang berubah tidak ditampilkan. Bila tidak ada yang diganti di seluruh pustaka → tulis `tidak ada teks yang diganti`.
6. Akhiri dengan `Skill: N | berkas: M | penggantian: K | ditulis: W`; dalam mode rencana, `ditulis` menjadi `akan ditulis`.

## Bentuk laporan

```
== Ganti teks ~/.claude/skills (2 Skill)

== baca-pdf
   diganti: SKILL.md (2 penggantian)
   diganti: reference/kuirk.md (1 penggantian)

== Ringkasan
   Skill: 2 | berkas: 2 | penggantian: 3 | ditulis: 2
```

Mode rencana:

```
== Ganti teks ~/.claude/skills (1 Skill)

== baca-pdf
   akan diganti: SKILL.md (1 penggantian)

== Ringkasan
   Skill: 1 | berkas: 1 | penggantian: 1 | akan ditulis: 1
   --check: tidak ada berkas yang ditulis
```

## Batas

- Jangan menyentuh berkas di luar `SKILL.md`, `reference/`, dan `evals/`, dan jangan menulis ulang berkas yang isinya sama.
- Jangan menulis berkas apa pun saat mode rencana (`--check`); laporkan rencananya saja.
- Jangan menampilkan Skill yang tidak punya berkas berubah, dan jangan mengklaim ada penggantian bila teksnya tidak ditemukan.
- Jangan mengklaim penggantian selesai bila berkasnya gagal ditulis; sampaikan kegagalannya.
- Jangan memakai teks yang dicari kosong; sampaikan kegagalannya.
