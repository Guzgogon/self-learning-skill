# Prosedur: menyalin satu Skill ke pustaka lain

Padanan dari `scripts/skill_copy.py` untuk agent tanpa eksekusi kode. Langkah ini hanya menulis di pustaka tujuan; Skill lain di kedua pustaka dan berkas di pustaka asal tidak disentuh.

Tujuan: menyalin satu direktori Skill dari pustaka asal ke pustaka tujuan setelah meminta izin user, menolak menimpa direktori Skill yang sudah ada di pustaka tujuan kecuali user mengizinkan.

## Langkah

1. Kedua pustaka harus ada dan berupa direktori; bukan direktori → `[GAGAL] pustaka asal bukan direktori: <dir>` atau `[GAGAL] pustaka tujuan bukan direktori: <dir>`, lalu berhenti.
2. Direktori Skill `<pustaka-asal>/<nama>` harus ada dan berisi `SKILL.md`; tidak ada (atau nama memuat garis miring, `.`, atau `..`) → `[GAGAL] Skill tidak ditemukan di pustaka asal: <nama> di <pustaka-asal>` dan berhenti.
3. Bila `<pustaka-tujuan>/<nama>` sudah ada dan user tidak mengizinkan menimpa → `[GAGAL] sudah ada di pustaka tujuan: <path>. Pakai izin menimpa untuk menimpanya.` dan berhenti tanpa mengubah apa pun.
4. Minta izin user sebelum menyalin: tanyakan `Salin Skill '<nama>' dari <pustaka-asal> ke <pustaka-tujuan>? [y/N]`. Jawaban selain `y`, `ya`, atau `yes` (termasuk tidak dijawab) → tulis `Dibatalkan: tidak ada yang disalin.` dan berhenti tanpa mengubah apa pun.
5. Setelah diizinkan: bila direktori Skill di tujuan sudah ada, buang direktori itu seluruhnya, lalu salin seluruh direktori `<pustaka-asal>/<nama>` ke `<pustaka-tujuan>/<nama>` — `SKILL.md`, `reference/`, `evals/`, dan berkas lain di dalamnya. Berkas di luar direktori Skill itu tidak disentuh, dan pustaka asal tidak diubah. Gagal menyalin → `[GAGAL] gagal menyalin <path-asal>: <alasan>`.
6. Laporkan `== Salin Skill <nama>`, lalu `dari: <path-asal>` dan `ke: <path-tujuan>`.

## Bentuk laporan

```
== Salin Skill baca-pdf
   dari: ~/.claude/skills/baca-pdf
   ke: lama/skills/baca-pdf
```

Bila dibatalkan: `Dibatalkan: tidak ada yang disalin.`

## Batas

- Jangan menyalin sebelum user memberi izin; jawaban kosong atau selain `y`/`ya`/`yes` berarti batal.
- Jangan menimpa direktori Skill yang sudah ada di pustaka tujuan tanpa izin user; tanpa izin, tidak ada yang disalin.
- Saat menimpa, jangan menyisakan berkas lama yang tidak ada di Skill asal; buang direktori lama seluruhnya dulu.
- Jangan menyentuh Skill lain di kedua pustaka atau mengubah berkas di pustaka asal.
- Jangan mengklaim Skill sudah disalin bila penyalinan gagal; sampaikan kegagalannya.
