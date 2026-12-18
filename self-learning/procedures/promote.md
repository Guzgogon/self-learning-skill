# Prosedur: gerbang promosi Skill

Padanan dari `scripts/promote.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas. Syarat promosi ada di [../reference/evaluation.md](../reference/evaluation.md); validasi struktur dan eval tanpa shell ada di [skill-scaffold.md](skill-scaffold.md) dan [eval-checks.md](eval-checks.md).

Tujuan: menaikkan baris `Status:` sebuah Skill satu tingkat (`draft` -> `trial` -> `stable`) hanya bila semua syarat lolos, dan mencatatnya di ledger.

## Syarat yang diperiksa

Semua wajib lolos sebelum berkas apa pun diubah:

1. **Validasi ketat** — tidak ada ERROR dan tidak ada WARNING (lihat [skill-scaffold.md](skill-scaffold.md)).
2. **`evals/` dan `evals/evals.json` ada.**
3. **Eval tidak gagal** — tidak ada check berstatus GAGAL (lihat [eval-checks.md](eval-checks.md)). Check yang butuh shell (`probe`, `structure` ber-`command`) dilaporkan "belum dijalankan" dan tidak dihitung lulus; sebutkan daftarnya ke user sebelum mengubah Status.
4. **Tabel `## Sumber` terisi** — ada minimal satu baris data yang kolom sumbernya tidak kosong, bukan `-`, dan tanpa placeholder `<...>`.
5. **Baris `Status:` ada dan dikenali** — salah satu dari `draft`, `trial`, `stable`.

## Langkah

1. Baca `SKILL.md`; catat isi baris `Status:` (kata pertama setelah `Status:`, huruf kecil, tanpa backtick).
2. Jalankan keempat pemeriksaan lain sesuai syarat di atas; kumpulkan semuanya, jangan berhenti di penghalang pertama.
3. Ada satu saja penghalang → cetak tiap penghalang satu baris dengan `[GAGAL]`, tulis "Tidak ada yang diubah.", dan berhenti. Jangan menulis berkas apa pun.
4. Bila `Status: stable` → tulis "Tidak ada yang dinaikkan: Skill sudah stable."; tidak ada entri ledger.
5. Bila semua lolos: ubah **hanya** baris `Status:` menjadi `Status: <status baru>` — `draft` -> `trial` atau `trial` -> `stable`. Jangan melompati satu tingkat.
6. Tambahkan **satu** entri ke `.learning/ledger.jsonl` (format di [ledger.md](ledger.md)):
   - `id` = id tertinggi + 1; `date` dan `verified` = hari ini
   - `gap`: `promosi Skill <nama>: <lama> -> <baru>`
   - `decision`: `skill` untuk `draft` -> `trial`, `patch` untuk `trial` -> `stable`
   - `target`: nama Skill (nama direktori)
   - `sources`: `validate_skill.py --strict` dan `run_evals.py: <N> check dijalankan, 0 gagal`
   - `confidence`: `A` bila ada check mesin yang dijalankan, `B` bila hanya validasi struktur
   - `note`: `status <lama> -> <baru>`
7. Tulis entri ledger dulu, baru `SKILL.md`. Bila penulisan `SKILL.md` gagal, sampaikan bahwa entri ledger sudah tercatat.
8. Balas dengan ringkasan: nama, status lama -> baru, jumlah check dijalankan/gagal, jumlah baris Sumber terisi, dan id ledger.

## Bentuk laporan

Lolos:

```
== Promosi contoh-skill
   validasi: lolos (validate_skill --strict)
   eval: 3 check dijalankan | 0 gagal
   sumber: 4 baris terisi
   status: draft -> trial
   ledger: [7] ditambahkan di .learning/ledger.jsonl
Dipromosikan: contoh-skill draft -> trial
```

Dihalangi:

```
== Promosi contoh-skill
   [GAGAL] validasi: WARNING tidak ada bagian '## Sumber'
   [GAGAL] eval: check gagal di kasus 2: file_exists: tidak ada: out.json
Tidak ada yang diubah.
```

## Batas

- Jangan menaikkan Status bila ada WARNING validasi atau check yang gagal.
- Jangan mengaku check yang butuh shell sudah dijalankan; tulis "belum dijalankan".
- Jangan mengubah bagian lain `SKILL.md` selain baris `Status:`.
- Jangan menaikkan dua tingkat sekaligus.
