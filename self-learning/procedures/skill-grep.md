# Prosedur: mencari kata atau pola di berkas semua Skill

Padanan dari `scripts/skill_grep.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah.

Tujuan: menemukan baris yang memuat satu kata atau pola regex di `SKILL.md`, `reference/`, dan `evals/` setiap Skill dalam satu direktori pustaka, lalu melaporkan berkas dan nomor baris yang cocok.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Pastikan polanya sah sebagai regex; pola yang tidak sah (mis. tanda kurung belum ditutup) → sampaikan `[GAGAL] pola tidak sah: <pola> (<alasan>)` dan berhenti.
3. Untuk setiap Skill (anak direktori yang berisi `SKILL.md`, urut nama direktori), periksa hanya berkas yang ikut arsip: `SKILL.md`, semua berkas di `reference/`, dan semua berkas di `evals/`, urut path relatif. Berkas lain di direktori Skill, berkas di akar pustaka, dan direktori tanpa `SKILL.md` tidak diperiksa.
4. Cocokkan pola di setiap baris; pola mencari bagian mana pun dari baris dan peka huruf besar-kecil. Baris yang cocok dicatat dengan nama direktori Skill, path relatif terhadap direktori Skill, nomor baris mulai 1, dan isi barisnya.
5. Tampilkan tiap baris cocok berurutan per Skill dan per path: `<nama-skill>/<path-relatif>:<nomor-baris>: <isi baris>`, mis. `baca-pdf/SKILL.md:3: description: Mengekstrak teks dari PDF.`
6. Akhiri dengan `cocok: K | berkas: B | Skill: S`: jumlah baris cocok, jumlah berkas yang punya cocok, dan jumlah Skill yang punya cocok. Bila tidak ada yang cocok, tulis `tidak ada yang cocok` lalu `cocok: 0 | berkas: 0 | Skill: 0`.

## Bentuk laporan

```
== Cari pola "kuirk" di ~/.claude/skills (2 Skill)
baca-pdf/SKILL.md:3: description: Mengekstrak teks dan tabel PDF; kuirk ditangani kuirk.md.
baca-pdf/reference/kuirk.md:1: kuirk pdf
   cocok: 2 | berkas: 2 | Skill: 1
```

Tanpa temuan:

```
== Cari pola "versi" di ~/.claude/skills (2 Skill)
   tidak ada yang cocok
   cocok: 0 | berkas: 0 | Skill: 0
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pencarian ini hanya membaca.
- Jangan memeriksa berkas di luar `SKILL.md`, `reference/`, dan `evals/`; berkas lain tidak dilaporkan walau memuat polanya.
- Jangan menganggap pola sebagai teks biasa: pola seperti `v[0-9]+` atau `^name: \w+$` harus dicocokkan sebagai regex.
- Jangan mengabaikan huruf besar-kecil; pola `versi` tidak cocok dengan `VERSI`.
- Jangan menyebut hasil pencarian sebagai bukti bahwa sebuah klaim sudah diuji; ia hanya menemukan teks.
- Jangan mengklaim sudah mencari bila direktori pustaka atau polanya tidak sah; sampaikan kegagalannya.
