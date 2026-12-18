# Prosedur: riwayat versi Skill dan rollback

Padanan dari `scripts/skill_history.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas: potret adalah salinan folder, pemulihan adalah menyalin balik.

Tujuan: memotret Skill sebelum patch dijalankan, menampilkan daftar potret beserta waktu dan catatannya, dan memulihkan satu potret bila patch ternyata gagal. Pola triage dan rollback ada di [../reference/improvement.md](../reference/improvement.md).

## Bentuk potret

Lokasi default: `.learning/snapshots/<nama>/<id>/`.

| Bagian | Aturan |
|---|---|
| `<id>` | waktu sekarang `YYYYMMDD-HHMMSS`; bila sudah ada, tambah `-2`, `-3`, ... |
| yang dipotret | hanya `SKILL.md`, `reference/`, `evals/`; berkas lain di direktori Skill tidak ikut |
| `meta.json` | `v`, `id`, `skill`, `created` (ISO), `note`, `items`, `files` (daftar berkas relatif) |

## Memotret sebelum patch

1. Pastikan direktori Skill ada dan berisi `SKILL.md`; kalau tidak, sampaikan dan berhenti.
2. Tentukan `<id>` dari waktu sekarang; bila folder dengan id itu sudah ada, pakai `<id>-2`, lalu `-3`, dan seterusnya.
3. Salin `SKILL.md`, `reference/`, dan `evals/` yang ada ke `.learning/snapshots/<nama>/<id>/`. Jangan menyalin berkas lain.
4. Tulis `meta.json` di folder potret dengan waktu, catatan dari user (kosong bila tidak ada), item yang dipotret, dan daftar berkas relatif terhadap folder potret.
5. Balas: `Potret dibuat: <nama> [<id>] (<N> berkas)`, dengan catatan bila ada, dan lokasinya.

## Menampilkan daftar potret

1. Baca setiap subfolder di `.learning/snapshots/<nama>/` yang punya `meta.json`; folder berawalan titik dan yang tanpa `meta.json` dilewati.
2. Tampilkan terbaru dulu, satu baris per potret: `[<id>] <created>  <catatan atau ->`, lalu baris berkas yang tersimpan.
3. Belum ada potret → `Belum ada potret untuk <nama> di <lokasi>`.

```
== Potret contoh-skill (2)
[20261218-101500-2] 2026-12-18T10:15:00  versi dua
    berkas: SKILL.md, reference/kuirk.md, evals/evals.json
[20261218-093000] 2026-12-18T09:30:00  sebelum patch timeout
    berkas: SKILL.md, reference/kuirk.md, evals/evals.json
```

## Memulihkan satu potret

1. Cari `.learning/snapshots/<nama>/<id>/meta.json`. Tidak ada → sampaikan dan berhenti; jangan menebak id.
2. Untuk tiap item di `SKILL.md`, `reference/`, `evals/`:
   - hapus item itu di direktori Skill bila ada (berkas atau direktorinya);
   - bila potret punya item itu, salin kembali ke direktori Skill.
   Ini juga menghapus item yang dulu belum ada saat potret dibuat.
3. Jangan menyentuh potret lain dan jangan menghapus berkas di luar ketiga item.
4. Balas: `Dipulihkan: <nama> dari potret [<id>] (<catatan>)` dan daftar item yang dikembalikan.

## Batas

- Jangan memulihkan tanpa id potret yang jelas.
- Jangan menghapus atau menimpa folder potret; potret hanya dibaca.
- Jangan memotret setelah patch; potret diambil **sebelum** perubahan.
- Jangan mengaku sudah memotret atau memulihkan bila berkasnya tidak benar-benar ditulis.
