# Prosedur: membuat dan memvalidasi kerangka Skill

Padanan dari `scripts/scaffold_skill.py` dan `scripts/validate_skill.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas. Aturan penulisannya ada di [../reference/skill-authoring.md](../reference/skill-authoring.md).

## Membuat kerangka (scaffold)

1. **Normalkan nama.** Huruf kecil; setiap deret karakter selain `a-z`, `0-9` menjadi satu `-`; pangkas `-` di awal dan akhir. `"Memproses PDF!!"` → `memproses-pdf`.
2. **Tolak nama** yang lebih dari 64 karakter atau memuat `anthropic` / `claude`.
3. **Rapikan deskripsi.** Semua spasi berurutan menjadi satu spasi. Tolak bila kosong atau lebih dari 1.024 karakter.
4. **Jangan menimpa.** Bila `<nama>/SKILL.md` sudah ada, berhenti dan sampaikan — kecuali user meminta menimpa.
5. Tulis dua berkas: `<nama>/SKILL.md` dan `<nama>/evals/evals.json`.

Isi `SKILL.md`:

```markdown
---
name: <nama>
description: <deskripsi>
---

# <Nama Dalam Title Case>

## Ringkas

## Kapan dipakai

## Prasyarat

## Langkah

## Verifikasi

## Gagal dan penanganannya

| Gejala | Penyebab | Tindakan |
|---|---|---|

## Sumber

| Klaim | Sumber | Tanggal | Versi | Keyakinan |
|---|---|---|---|---|

Status: draft
```

Isi `evals/evals.json`:

```json
[
  {
    "skills": ["<nama>"],
    "query": "<permintaan user yang seharusnya memicu skill ini>"
  }
]
```

Setelah membuat kerangka, katakan bahwa bagian-bagiannya masih kosong dan harus diisi dari hasil riset yang benar-benar terbukti — kerangka bukan Skill yang selesai.

## Memvalidasi (validate)

Periksa satu direktori Skill, lalu satu direktori pustaka bila diberi. Laporkan per Skill, akhiri dengan `[OK]` atau `[GAGAL]`.

**ERROR** (wajib diperbaiki; buat status GAGAL):

1. `SKILL.md` tidak ada, atau filenya kosong.
2. Baris pertama bukan `---`, atau tidak ada `---` penutup.
3. `name` kosong, lebih dari 64 karakter, memuat huruf besar/spasi, atau memuat `anthropic`/`claude`.
4. `description` kosong, lebih dari 1.024 karakter, atau memuat tag mirip XML (`<` dan `>`).

**WARNING** (dinilai satu per satu; menggagalkan validasi hanya bila user meminta mode ketat):

1. Nama direktori berbeda dari `name` di frontmatter.
2. Badan `SKILL.md` lebih dari 500 baris berisi.
3. Tidak ada bagian `## Sumber` (atau `## Sources`).
4. Tidak ada direktori `evals/`.
5. Ada tautan relatif di `SKILL.md` yang menunjuk berkas yang tidak ada.

Cara membaca frontmatter tanpa YAML parser: ambil baris di antara dua `---` pertama; untuk setiap baris yang tidak menjorok, tidak diawali `#`, dan memuat `:`, ambil bagian sebelum `:` sebagai kunci dan sisanya sebagai nilai; buang tanda kutip pembungkus bila ada. Baris menjorok diabaikan.

Cara memeriksa tautan: cari pola `[teks](tujuan)`; lewati yang diawali `http://`, `https://`, `mailto:`, `tel:`, `#`, atau `/`; sisanya adalah path relatif terhadap direktori Skill.

## Contoh hasil

```
== ~/.claude/skills/memproses-pdf
   name: memproses-pdf
   [OK]
```

```
== ~/.claude/skills/catatan
   name: catatan
   WARNING nama direktori 'catatan' berbeda dari frontmatter.name 'catatan-rapat'
   WARNING tidak ada bagian '## Sumber'
   [OK]
```
