# Prosedur: menjalankan semua pemeriksaan pustaka dalam satu laporan

Padanan dari `scripts/ci_check.py` untuk agent tanpa eksekusi kode. Semua pemeriksaan hanya membaca berkas; tidak ada yang ditulis atau diubah. Aturan tiap pemeriksaan ada di [skill-scaffold.md](skill-scaffold.md), [eval-checks.md](eval-checks.md), [link-check.md](link-check.md), dan [catalog-check.md](catalog-check.md).

Tujuan: menjalankan semua pemeriksaan pustaka — validasi ketat tiap Skill, check eval, pemeriksaan tautan relatif, dan pemeriksaan katalog bila user memberi berkas tujuan — lalu melaporkan satu baris lulus/gagal per pemeriksaan beserta ringkasan akhir. Bila user menyebut satu nama Skill (`--only <nama>`), validasi ketat, check eval, dan pemeriksaan tautan hanya dijalankan untuk Skill itu saja; pemeriksaan katalog tetap berlaku untuk seluruh pustaka bila berkas tujuan diberi.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] bukan direktori: <dir>` dan berhenti. Bila user memberi berkas tujuan (mis. README), berkas itu harus ada dan berupa berkas; tidak ada → `[GAGAL] berkas tidak ditemukan: <path>`, direktori → `[GAGAL] berkas tidak boleh berupa direktori: <path>`, lalu berhenti.
2. Kumpulkan Skill: anak direktori berisi `SKILL.md`, urut nama direktori. Tanpa Skill → tulis `tidak ada direktori berisi SKILL.md di sini` dan berhenti tanpa ringkasan. Bila user menyebut satu nama Skill (`--only <nama>`), nama itu harus ada di daftar Skill; tidak ada → `[GAGAL] Skill tidak ditemukan: <nama> di <dir-pustaka>` dan berhenti tanpa mencetak laporan.
3. Jalankan tiap pemeriksaan dengan aturan prosedurnya sendiri, tanpa mengubah berkas apa pun:
   - `validasi ketat` — validasi ketat tiap Skill; warning dihitung gagal; dengan `--only`, hanya Skill itu;
   - `eval` — check eval pustaka lewat [eval-checks.md](eval-checks.md); dengan `--only`, hanya kasus untuk Skill itu;
   - `tautan` — tautan relatif tiap Skill lewat [link-check.md](link-check.md); dengan `--only`, hanya Skill itu;
   - `katalog <berkas>` — hanya bila user memberi berkas tujuan: blok katalog di berkas itu lewat [catalog-check.md](catalog-check.md), berlaku untuk seluruh pustaka meskipun `--only` dipakai.
4. Cetak satu baris per pemeriksaan: `lulus: <nama>` atau `gagal: <nama>`. Untuk `validasi ketat` dan `tautan` yang gagal, sebut nama Skill yang gagal di dalam kurung, urut nama, mis. `gagal: tautan (baca-pdf)` — tanpa tanda kurung lain di ujungnya.
5. Akhiri dengan `pemeriksaan: N | lulus: X | gagal: Y`. Tanpa berkas tujuan, hanya tiga pemeriksaan yang dijalankan; pemeriksaan katalog tidak disebut.

## Bentuk laporan

```
== Periksa CI ~/.claude/skills (2 Skill)
   lulus: validasi ketat
   lulus: eval
   gagal: tautan (baca-pdf)
   lulus: katalog ~/README.md
== Ringkasan
   pemeriksaan: 4 | lulus: 3 | gagal: 1
```

Hanya satu Skill (`--only baca-pdf`):

```
== Periksa CI ~/.claude/skills (1 Skill)
   lulus: validasi ketat
   lulus: eval
   lulus: tautan
== Ringkasan
   pemeriksaan: 3 | lulus: 3 | gagal: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; semua pemeriksaan ini hanya membaca.
- Jangan berhenti pada pemeriksaan yang gagal; jalankan semuanya lalu ringkas.
- Jangan melaporkan `lulus` untuk pemeriksaan yang punya temuan, dan jangan menyebut nama Skill bila tidak ada yang gagal.
- Jangan memeriksa katalog bila user tidak memberi berkas tujuan; jalankan tiga pemeriksaan saja.
- Jangan menjalankan validasi, eval, atau tautan untuk Skill lain saat `--only` dipakai; hanya Skill itu yang diperiksa.
- Jangan melewatkan pemeriksaan katalog saat `--file` diberi meskipun `--only` dipakai; katalog tetap untuk seluruh pustaka.
- Jangan mencetak laporan bila nama Skill pada `--only` tidak ada di pustaka; sampaikan kegagalannya.
- Jangan mengklaim pemeriksaan sudah dijalankan bila direktori pustaka atau berkas tujuan tidak sah; sampaikan kegagalannya.
