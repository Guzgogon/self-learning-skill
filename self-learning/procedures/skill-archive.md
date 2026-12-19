# Prosedur: mengarsipkan satu Skill dengan aman

Padanan dari `scripts/skill_archive.py` untuk agent tanpa eksekusi kode. Langkah ini memindahkan satu direktori Skill dan mencatat alasannya di ledger; berkas Skill lain tidak disentuh.

Tujuan: memindahkan satu direktori Skill dari pustaka ke direktori arsip (default `.learning/archive`) setelah meminta izin user, menolak menimpa direktori Skill yang sudah ada di arsip kecuali user mengizinkan, dan mencatat alasan pemindahan di ledger.

## Langkah

1. Direktori pustaka harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Direktori Skill `<dir-pustaka>/<nama>` harus ada dan berisi `SKILL.md`; tidak ada (atau nama memuat garis miring) → sampaikan `[GAGAL] Skill tidak ditemukan: <nama> di <dir-pustaka>` dan berhenti.
3. Direktori arsip (default `.learning/archive`) harus berupa direktori bila sudah ada; berupa berkas → `[GAGAL] arsip bukan direktori: <path>`. Bila `<dir-arsip>/<nama>` sudah ada dan user tidak mengizinkan menimpa → sampaikan `[GAGAL] sudah ada di arsip: <path>. Pakai izin menimpa untuk menggantinya.` dan berhenti tanpa mengubah apa pun.
4. Minta izin user sebelum memindahkan: tanyakan `Pindahkan Skill '<nama>' dari <dir-pustaka> ke <dir-arsip>? [y/N]`. Jawaban selain `y`, `ya`, atau `yes` (termasuk tidak dijawab) → tulis `Dibatalkan: tidak ada yang dipindahkan.` dan berhenti tanpa mengubah apa pun.
5. Setelah diizinkan: buat direktori arsip bila belum ada, timpa direktori Skill lama di arsip bila user mengizinkan, lalu pindahkan `<dir-pustaka>/<nama>` ke `<dir-arsip>/<nama>`. Gagal memindahkan → sampaikan `[GAGAL] gagal memindahkan <path-lama>: <alasan>`.
6. Catat pemindahan di ledger sebagai entri baru dengan id berikutnya: `date` dan `verified` tanggal hari ini, `gap` = `arsip Skill <nama>: <alasan>`, `decision` = `none`, `target` = `<nama>`, `sources` = [`skill_archive.py: <path-lama> -> <path-arsip>`], `confidence` = `A`, `note` = alasan pemindahan.
7. Laporkan `== Arsipkan Skill <nama>`, lalu `dari: <path-lama>`, `ke: <path-arsip>`, `alasan: <alasan>`, dan `ledger: <path-ledger> (entri <id>)`.

## Bentuk laporan

```
== Arsipkan Skill lama
   dari: ~/.claude/skills/lama
   ke: .learning/archive/lama
   alasan: sudah usang
   ledger: .learning/ledger.jsonl (entri 4)
```

Bila dibatalkan: `Dibatalkan: tidak ada yang dipindahkan.`

## Batas

- Jangan memindahkan direktori Skill sebelum user memberi izin; jawaban kosong atau selain `y`/`ya`/`yes` berarti batal.
- Jangan menimpa direktori Skill yang sudah ada di arsip tanpa izin user; tanpa izin, tidak ada yang dipindahkan.
- Jangan menyentuh berkas atau direktori Skill lain di pustaka.
- Jangan memindahkan tanpa mencatat alasannya di ledger; entri ledger memakai id berikutnya dan tidak menggandakan baris lama.
- Jangan mengklaim Skill sudah diarsipkan bila pemindahan gagal; sampaikan kegagalannya.
