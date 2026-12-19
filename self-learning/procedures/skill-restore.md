# Prosedur: memulihkan satu Skill dari arsip ke pustaka

Padanan dari `scripts/skill_restore.py` untuk agent tanpa eksekusi kode. Langkah ini memindahkan satu direktori Skill dan mencatat pemulihannya di ledger; berkas Skill lain tidak disentuh.

Tujuan: memindahkan satu direktori Skill dari direktori arsip (default `.learning/archive`) kembali ke pustaka setelah meminta izin user, menolak menimpa direktori Skill yang sudah ada di pustaka kecuali user mengizinkan, dan mencatat pemulihan di ledger.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Direktori arsip (default `.learning/archive`) harus ada dan berupa direktori; tidak ada → `[GAGAL] direktori arsip tidak ada: <path>` dan berhenti.
3. Direktori Skill `<dir-arsip>/<nama>` harus ada dan berisi `SKILL.md`; tidak ada (atau nama memuat garis miring) → sampaikan `[GAGAL] Skill tidak ditemukan di arsip: <nama> di <dir-arsip>` dan berhenti.
4. Bila `<dir-pustaka>/<nama>` sudah ada dan user tidak mengizinkan menimpa → sampaikan `[GAGAL] sudah ada di pustaka: <path>. Pakai izin menimpa untuk menggantinya.` dan berhenti tanpa mengubah apa pun.
5. Minta izin user sebelum memindahkan: tanyakan `Pulihkan Skill '<nama>' dari <dir-arsip>/<nama> ke <dir-pustaka>? [y/N]`. Jawaban selain `y`, `ya`, atau `yes` (termasuk tidak dijawab) → tulis `Dibatalkan: tidak ada yang dipindahkan.` dan berhenti tanpa mengubah apa pun.
6. Setelah diizinkan: timpa direktori Skill lama di pustaka bila user mengizinkan, lalu pindahkan `<dir-arsip>/<nama>` ke `<dir-pustaka>/<nama>`. Gagal memindahkan → sampaikan `[GAGAL] gagal memindahkan <path-arsip>: <alasan>`.
7. Catat pemulihan di ledger sebagai entri baru dengan id berikutnya: `date` dan `verified` tanggal hari ini, `gap` = `pulihkan Skill <nama> dari arsip`, `decision` = `none`, `target` = `<nama>`, `sources` = [`skill_restore.py: <path-arsip> -> <path-pustaka>`], `confidence` = `A`, `note` = `dipulihkan dari arsip`.
8. Laporkan `== Pulihkan Skill <nama>`, lalu `dari: <path-arsip>`, `ke: <path-pustaka>`, dan `ledger: <path-ledger> (entri <id>)`.

## Bentuk laporan

```
== Pulihkan Skill lama
   dari: .learning/archive/lama
   ke: ~/.claude/skills/lama
   ledger: .learning/ledger.jsonl (entri 5)
```

Bila dibatalkan: `Dibatalkan: tidak ada yang dipindahkan.`

## Batas

- Jangan memindahkan direktori Skill sebelum user memberi izin; jawaban kosong atau selain `y`/`ya`/`yes` berarti batal.
- Jangan menimpa direktori Skill yang sudah ada di pustaka tanpa izin user; tanpa izin, tidak ada yang dipindahkan.
- Jangan menyentuh berkas atau direktori Skill lain di pustaka maupun di arsip.
- Jangan memindahkan tanpa mencatatnya di ledger; entri ledger memakai id berikutnya dan tidak menggandakan baris lama.
- Jangan mengklaim Skill sudah dipulihkan bila pemindahan gagal; sampaikan kegagalannya.
