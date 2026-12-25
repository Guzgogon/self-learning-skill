# self-learning

Skill "self-learning" untuk agent Claude — di Claude Code maupun runtime yang memakai format Agent Skills. Isinya membuat agent mampu belajar sendiri: menyadari celah pengetahuannya, meriset ke sumber primer, membuktikan dengan menjalankan kode, lalu menyimpan hasilnya sebagai Skill baru, patch Skill lama, atau catatan memori yang bisa dipakai ulang.

Masalah yang dipecahkan: agent biasanya menjawab "saya tidak yakin" atau mengarang, lalu mengulang riset yang sama di sesi berikutnya. Skill ini mengubahnya jadi siklus: **celah → riset → bukti → tulis → uji → catat**.

## Isi

```
self-learning/
├── SKILL.md                    # loop utama (dimuat saat Skill terpicu)
├── reference/
│   ├── research.md             # sumber, cara membaca docs, kapan berhenti
│   ├── skill-authoring.md      # aturan format + template Skill
│   ├── memory.md               # skema record memori, TTL, konflik
│   ├── evaluation.md           # probe, kasus negatif, gerbang promosi
│   ├── eval-format.md          # format evals.json dan jenis check
│   └── improvement.md          # triage kegagalan, patch minimal, rollback
├── procedures/                 # versi Markdown: untuk agent tanpa eksekusi kode
│   ├── ledger.md               # riwayat belajar: tambah, perbarui, audit
│   ├── memory.md               # fakta: simpan, cari, gantikan, tarik, ekspor
│   ├── skill-scaffold.md       # kerangka Skill baru + aturan validasi
│   ├── eval-checks.md          # menjalankan eval tanpa shell
│   ├── distill.md              # saring catatan sesi jadi draf SKILL.md
│   ├── skill-index.md          # indeks pustaka + penanda pasangan Skill mirip
│   ├── promote.md              # gerbang promosi: syarat, Status, entri ledger
│   ├── skill-history.md        # potret sebelum patch, daftar, pemulihan
│   ├── progress.md             # rekap kemajuan per bulan dari ledger
│   ├── source-audit.md         # audit baris ## Sumber + usulan pemeriksaan
│   ├── skill-merge.md          # gabungkan dua Skill yang tumpang tindih
│   ├── selection-eval.md       # nilai pemilihan Skill dari kata kunci deskripsi
│   ├── stale-skills.md         # saran arsip/gabung untuk Skill lama
│   ├── library-health.md       # papan kesehatan per Skill + aksi berikutnya
│   ├── skill-find.md           # cari Skill paling cocok untuk satu pertanyaan
│   ├── library-pack.md         # isi arsip pustaka + manifest.json
│   ├── library-unpack.md       # periksa manifest lalu pulihkan Skill dari arsip
│   ├── library-diff.md         # bandingkan arsip dengan pustaka saat ini
│   ├── link-check.md           # periksa tautan relatif Skill + usulan jalur
│   ├── library-slice.md        # kemas hanya Skill terpilih (nama/pola) ke arsip zip
│   ├── library-catalog.md      # katalog Markdown: nama, deskripsi, status, klaim
│   ├── release-notes.md        # catatan rilis Markdown dari dua arsip/pustaka
│   ├── release-cut.md          # potong rilis: arsip bertanggal + catatan rilis
│   ├── catalog-insert.md       # sisipkan katalog di antara penanda berkas
│   ├── skill-grep.md           # cari kata/pola regex di berkas Skill, lapor berkas:baris
│   ├── library-stats.md        # ringkasan statistik pustaka: berkas, baris, status
│   ├── link-fix.md             # ganti tautan rusak sesuai usulan + lapor yang dibiarkan
│   ├── catalog-check.md        # periksa blok katalog di penanda sudah mutakhir
│   ├── library-stats-diff.md   # bandingkan statistik dua pustaka berdampingan
│   ├── catalog-update.md       # perbarui blok katalog di berkas bila tidak mutakhir
│   ├── ci-check.md             # semua pemeriksaan pustaka dalam satu laporan
│   ├── health-report.md        # laporan kesehatan pustaka ke Markdown
│   ├── release-list.md         # daftar arsip rilis bertanggal + catatannya
│   ├── skill-archive.md        # arsipkan satu Skill setelah izin user
│   ├── skill-restore.md        # pulihkan satu Skill dari arsip ke pustaka
│   ├── archive-list.md         # daftar Skill di arsip + alasan dari ledger
│   ├── help-all.md             # daftar semua skrip .py + ringkasan docstring
│   ├── skill-replace.md        # ganti satu teks di berkas Skill + mode rencana
│   └── release-publish.md      # potong rilis lalu perbarui blok katalog
├── scripts/
│   ├── scaffold_skill.py       # buat kerangka Skill baru yang sudah valid
│   ├── validate_skill.py       # validator struktur (exit code 1 bila ERROR)
│   ├── run_evals.py            # jalankan check mesin dari evals/evals.json
│   ├── distill.py              # saring catatan sesi / daftar perintah jadi draf SKILL.md
│   ├── skill_index.py          # indeks pustaka + penanda pasangan Skill yang mirip
│   ├── promote.py              # gerbang promosi: cek syarat, naikkan Status, catat ledger
│   ├── skill_history.py        # potret Skill sebelum patch, daftar, pulihkan
│   ├── progress.py             # rekap kemajuan belajar per bulan dari ledger
│   ├── source_audit.py         # audit tabel ## Sumber: U, tanpa sumber/tanggal, kedaluwarsa
│   ├── skill_merge.py          # gabungkan dua Skill yang tumpang tindih jadi draf baru
│   ├── selection_eval.py       # uji pemilihan Skill dari deskripsi, tanpa model
│   ├── stale_skills.py         # saran arsip/gabung untuk Skill yang lama, hanya membaca
│   ├── library_health.py       # papan kesehatan pustaka: semua pemeriksaan, hanya membaca
│   ├── health_report.py        # laporan kesehatan pustaka sebagai Markdown (stdout atau --out)
│   ├── skill_find.py           # cari Skill paling cocok untuk satu query, hanya membaca
│   ├── library_pack.py         # kemas seluruh pustaka Skill menjadi satu arsip zip
│   ├── library_unpack.py       # buka arsip pustaka ke direktori tujuan
│   ├── library_diff.py         # bandingkan arsip dengan pustaka atau arsip lain
│   ├── link_check.py           # periksa tautan relatif di SKILL.md dan reference/
│   ├── library_slice.py        # kemas hanya Skill terpilih (nama/pola) ke arsip zip
│   ├── library_catalog.py      # tulis katalog Markdown semua Skill (nama, deskripsi, status, klaim)
│   ├── release_notes.py        # catatan rilis Markdown dari perbandingan dua arsip/pustaka
│   ├── release_cut.py          # potong rilis: arsip bertanggal + catatan rilis Markdown
│   ├── release_list.py         # daftar arsip rilis bertanggal + catatan di sebelahnya
│   ├── catalog_insert.py       # sisipkan katalog Markdown di antara penanda berkas
│   ├── skill_grep.py           # cari kata/pola regex di semua berkas Skill, hanya membaca
│   ├── link_fix.py             # perbaiki tautan relatif Skill sesuai usulan link_check
│   ├── library_stats.py        # ringkasan statistik pustaka: berkas, baris, status, keyakinan
│   ├── library_stats_diff.py   # bandingkan statistik dua pustaka berdampingan
│   ├── catalog_check.py        # periksa blok katalog di berkas sudah mutakhir, hanya membaca
│   ├── catalog_update.py       # perbarui blok katalog di berkas bila tidak mutakhir
│   ├── ci_check.py             # jalankan semua pemeriksaan pustaka yang hanya membaca
│   ├── ledger.py               # riwayat belajar + audit
│   ├── memory.py               # fakta jangka panjang: simpan, cari, ekspor
│   ├── skill_archive.py        # arsipkan satu Skill ke .learning/archive + catat ledger
│   ├── skill_restore.py        # pulihkan satu Skill dari .learning/archive ke pustaka
│   ├── archive_list.py         # daftar Skill di arsip + alasan dari entri ledger
│   ├── help_all.py             # daftar semua skrip .py + ringkasan docstring-nya
│   ├── skill_replace.py        # ganti satu teks di berkas Skill (--from/--to, --check)
│   ├── release_publish.py      # potong rilis lalu perbarui blok katalog
│   ├── ci_fix.py               # perbaiki tautan rusak lalu perbarui katalog
│   ├── skill_copy.py           # salin satu Skill ke pustaka lain setelah izin user
│   ├── progress_target.py      # riwayat catatan per target Skill dari ledger
│   ├── ledger_orphans.py       # target di ledger yang tidak punya Skill di pustaka
│   ├── ledger_window.py        # saring catatan ledger per rentang tanggal
│   ├── ledger_dedupe.py        # temukan (dan hapus) catatan ledger yang kembar
│   ├── ledger_search.py        # cari catatan ledger dengan pola regex atau kata
│   ├── ledger_edit.py          # sunting satu catatan ledger berdasarkan id
│   ├── ledger_delete.py        # hapus satu catatan ledger berdasarkan id
│   ├── ledger_export.py        # ekspor seluruh catatan ledger ke halaman Markdown bertabel
│   ├── ledger_lint.py          # periksa keutuhan catatan ledger
│   ├── ledger_import.py        # impor catatan dari halaman Markdown bertabel
│   ├── ledger_repair.py        # perbaiki catatan ledger yang rusak tanpa menebak
│   ├── ledger_merge.py         # gabungkan dua ledger jadi satu berkas tujuan
│   ├── ledger_backup.py        # cadangkan ledger ke berkas bertanggal, atau daftar cadangan
│   ├── ledger_doctor.py        # periksa lalu rencanakan perbaikan ledger, --fix menerapkan
│   ├── ledger_report.py        # laporan belajar Markdown: temuan, kemajuan, perbaikan
│   ├── ledger_trim.py          # pindahkan catatan ledger lama ke arsip bertanggal
│   ├── ledger_diff.py          # bandingkan dua ledger per id: hanya kiri/kanan, field berubah
│   ├── ledger_queue.py         # antrean verifikasi catatan ledger, --out Markdown
│   ├── ledger_batch_verify.py  # verifikasi banyak catatan ledger sekaligus
│   ├── ledger_health.py        # papan kesehatan ledger: temuan, antrean, rencana
│   └── ledger_untrim.py        # kembalikan catatan arsip ke ledger dengan id berikutnya
└── evals/
    ├── evals.json              # evaluasi untuk Skill ini sendiri
    └── tests/test_scripts.py   # unit test untuk enam puluh tiga skrip

.github/workflows/test.yml      # jalankan validator + unit test di CI

examples/                       # dua Skill contoh: rujukan bentuk yang lolos validasi
├── membaca-csv-besar/
│   ├── SKILL.md
│   ├── reference/kuirk-csv.md
│   └── evals/evals.json
└── berkas-sementara-aman/
    ├── SKILL.md
    ├── reference/tempfile.md
    └── evals/evals.json
```

Skrip: Python 3.8+, hanya stdlib, tanpa instalasi. Uji lokal:

```bash
python -m unittest discover -s evals/tests -v
```

## Contoh Skill

`examples/` berisi dua Skill yang dibuat lewat proses di `SKILL.md`, lengkap dengan `reference/`, `evals/`, dan tabel `## Sumber` yang terisi. Fungsinya rujukan bentuk: saat membuat Skill sendiri, bandingkan bagian demi bagian dengan salah satu contoh ini.

| Contoh | Yang ditunjukkan |
|---|---|
| `examples/membaca-csv-besar/` | deskripsi "apa + kapan" dengan kata yang dipakai user, bagian Gagal dari error yang benar-benar muncul, kuirk yang dipindah ke `reference/` |
| `examples/berkas-sementara-aman/` | tabel pilihan API di Langkah, perbedaan versi Python yang dicatat di Sumber, verifikasi yang bisa dijalankan ulang |

Keduanya lolos `validate_skill.py --strict`, dan check mesinnya (`structure` + `probe`) dijalankan CI lewat `run_evals.py examples`. Tabel Sumber menandai klaim dokumen dengan `B`; klaim yang dibuktikan probe di `evals/evals.json` ditandai `A`.

## Dua jalur pemakaian

`SKILL.md` bisa dijalankan dengan dua cara, dan keduanya ada di repo yang sama:

| Agent | Yang dipakai |
|---|---|
| Punya eksekusi kode (Claude Code, agent dengan shell) | `scripts/` — validasi, eval, ledger, dan memori dijalankan sebagai perintah |
| Tanpa eksekusi kode (agent berbasis instruksi seperti Muse) | `procedures/` — prosedur yang sama sebagai langkah Markdown, dikerjakan dengan baca-tulis berkas |

Mengganti ekstensi `.py` menjadi `.md` tidak membuat agent bisa menjalankan Python: isinya hanya akan terbaca sebagai teks. Yang membuat perbedaan adalah `procedures/`, yang menuliskan ulang algoritmanya sebagai instruksi — termasuk aturan kapan harus menolak menulis dan kapan harus mengaku belum menjalankan sesuatu.

## Pasang

Personal (semua proyek):

```bash
git clone <repo-ini> ~/.claude/skills/self-learning
```

Per proyek:

```bash
git clone <repo-ini> .claude/skills/self-learning
```

Cek pemasangan:

```bash
python ~/.claude/skills/self-learning/scripts/validate_skill.py ~/.claude/skills/self-learning
```

Harus berakhir dengan `[OK]`. Setelah itu Skill terdeteksi otomatis dari metadata-nya; tidak perlu mengubah system prompt.

Kalau agent Anda bukan Claude Code tapi memakai format Agent Skills (API `container.skills`, Managed Agents, atau runtime sendiri), folder ini adalah direktori Skill apa adanya: `SKILL.md` + berkas pendukung.

## Pakai sehari-hari

| Situasi | Perintah |
|---|---|
| Mulai belajar kemampuan baru | `python scripts/scaffold_skill.py <nama> --description "..."` |
| Saring catatan sesi jadi draf Skill | `python scripts/distill.py catatan.md --name <nama> --description "..."` |
| Sebelum Skill dipakai serius | `python scripts/validate_skill.py <dir-skill>` |
| Jalankan check mesin eval | `python scripts/run_evals.py <dir-skill>` |
| Lihat kasus eval yang belum teruji | `python scripts/run_evals.py --selection` |
| Catat satu pelajaran | `python scripts/ledger.py add --gap "..." --decision skill --target <nama> --confidence B` |
| Lihat riwayat | `python scripts/ledger.py list` |
| Audit kesehatan pustaka Skill | `python scripts/ledger.py audit --skills-dir ~/.claude/skills` |
| Cari Skill yang deskripsinya tumpang tindih | `python scripts/skill_index.py ~/.claude/skills` |
| Naikkan status Skill setelah lolos gerbang | `python scripts/promote.py <dir-skill>` |
| Potret Skill sebelum patch | `python scripts/skill_history.py snapshot <dir-skill> --note "sebelum patch"` |
| Pulihkan Skill dari potret | `python scripts/skill_history.py restore <dir-skill> <id>` |
| Lihat rekap kemajuan bulan ini | `python scripts/progress.py --month 2026-12` |
| Lihat riwayat catatan per target Skill | `python scripts/progress_target.py --target baca-pdf` |
| Cari target ledger yang tidak ada di pustaka | `python scripts/ledger_orphans.py ~/.claude/skills` |
| Saring catatan ledger per rentang tanggal | `python scripts/ledger_window.py --from 2026-12-01 --to 2026-12-31` |
| Temukan catatan ledger yang kembar | `python scripts/ledger_dedupe.py --remove` |
| Cari catatan ledger dengan kata atau pola | `python scripts/ledger_search.py "pdf|timeout"` |
| Sunting satu catatan ledger berdasarkan id | `python scripts/ledger_edit.py 3 --gap "celah baru" --confidence C` |
| Hapus satu catatan ledger berdasarkan id | `python scripts/ledger_delete.py 3` |
| Ekspor ledger ke halaman Markdown bertabel | `python scripts/ledger_export.py --out laporan/ledger.md` |
| Periksa keutuhan catatan ledger | `python scripts/ledger_lint.py` |
| Impor ledger dari halaman Markdown bertabel | `python scripts/ledger_import.py laporan/ledger.md` |
| Perbaiki catatan ledger yang rusak | `python scripts/ledger_repair.py --fix` |
| Gabungkan dua ledger jadi satu | `python scripts/ledger_merge.py a.jsonl b.jsonl --out gabung.jsonl` |
| Cadangkan ledger sebelum diubah | `python scripts/ledger_backup.py` |
| Periksa lalu rencanakan perbaikan ledger | `python scripts/ledger_doctor.py` |
| Laporan belajar lengkap ke Markdown | `python scripts/ledger_report.py --out laporan/belajar.md` |
| Pindahkan catatan ledger lama ke arsip | `python scripts/ledger_trim.py --before 2026-12-01` |
| Bandingkan dua ledger catatan belajar | `python scripts/ledger_diff.py a.jsonl b.jsonl` |
| Antrean catatan ledger yang perlu diverifikasi | `python scripts/ledger_queue.py --days 90` |
| Verifikasi banyak catatan ledger sekaligus | `python scripts/ledger_batch_verify.py --ids 1,3 --apply` |
| Papan kesehatan ledger | `python scripts/ledger_health.py` |
| Kembalikan catatan arsip ke ledger | `python scripts/ledger_untrim.py .learning/archive/ledger-2026-12-01.jsonl` |
| Audit sumber Skill yang kedaluwarsa | `python scripts/source_audit.py ~/.claude/skills` |
| Gabungkan dua Skill yang tumpang tindih | `python scripts/skill_merge.py <skill-a> <skill-b> --name <nama-baru>` |
| Uji pemilihan Skill dari deskripsi | `python scripts/selection_eval.py ~/.claude/skills` |
| Saran pengarsipan Skill lama | `python scripts/stale_skills.py ~/.claude/skills` |
| Papan kesehatan satu pustaka | `python scripts/library_health.py ~/.claude/skills` |
| Laporan kesehatan pustaka ke Markdown | `python scripts/health_report.py ~/.claude/skills --out laporan.md` |
| Arsipkan satu Skill (minta izin dulu) | `python scripts/skill_archive.py ~/.claude/skills <nama> --reason "sudah usang"` |
| Pulihkan satu Skill dari arsip | `python scripts/skill_restore.py ~/.claude/skills <nama>` |
| Daftar Skill di arsip beserta alasannya | `python scripts/archive_list.py .learning/archive` |
| Daftar semua skrip dan kegunaannya | `python scripts/help_all.py` |
| Ganti satu teks di berkas semua Skill | `python scripts/skill_replace.py ~/.claude/skills --from lama --to baru` |
| Potong rilis lalu perbarui katalog README | `python scripts/release_publish.py ~/.claude/skills --out-dir rilis --file README.md` |
| Perbaiki tautan rusak lalu perbarui katalog | `python scripts/ci_fix.py ~/.claude/skills --file README.md` |
| Salin satu Skill ke pustaka lain | `python scripts/skill_copy.py ~/.claude/skills lama/skills <nama>` |
| Cari Skill yang cocok untuk satu pertanyaan | `python scripts/skill_find.py ~/.claude/skills "ekstrak teks dari PDF"` |
| Kemas pustaka Skill jadi satu arsip | `python scripts/library_pack.py ~/.claude/skills --out pustaka.zip` |
| Buka arsip pustaka ke direktori tujuan | `python scripts/library_unpack.py pustaka.zip <dir-tujuan>` |
| Bandingkan arsip dengan pustaka saat ini | `python scripts/library_diff.py pustaka.zip ~/.claude/skills` |
| Periksa tautan relatif semua Skill | `python scripts/link_check.py ~/.claude/skills` |
| Kemas sebagian Skill terpilih | `python scripts/library_slice.py ~/.claude/skills --out sebagian.zip --pattern "*pdf"` |
| Tulis katalog Markdown pustaka | `python scripts/library_catalog.py ~/.claude/skills --out katalog.md` |
| Tulis catatan rilis dari dua arsip | `python scripts/release_notes.py lama.zip baru.zip --out rilis.md` |
| Potong satu rilis: arsip bertanggal + catatan rilis | `python scripts/release_cut.py ~/.claude/skills --out-dir rilis` |
| Daftar arsip rilis bertanggal | `python scripts/release_list.py rilis` |
| Sisipkan katalog ke README di antara penanda | `python scripts/catalog_insert.py ~/.claude/skills --file README.md` |
| Cari kata atau pola regex di semua berkas Skill | `python scripts/skill_grep.py ~/.claude/skills "kuirk"` |
| Perbaiki tautan relatif rusak sesuai usulan | `python scripts/link_fix.py ~/.claude/skills --check` |
| Ringkasan statistik satu pustaka | `python scripts/library_stats.py ~/.claude/skills` |
| Periksa katalog di README sudah mutakhir | `python scripts/catalog_check.py ~/.claude/skills --file README.md` |
| Perbarui katalog di README bila perlu | `python scripts/catalog_update.py ~/.claude/skills --file README.md` |
| Jalankan semua pemeriksaan pustaka sekaligus | `python scripts/ci_check.py ~/.claude/skills --file README.md` |
| Periksa satu Skill saja lewat gerbang CI | `python scripts/ci_check.py ~/.claude/skills --only <nama>` |
| Bandingkan statistik dua pustaka | `python scripts/library_stats_diff.py ~/.claude/skills lama/skills` |
| Simpan satu fakta | `python scripts/memory.py remember --id <id> --statement "..." --confidence B --source <probe>` |
| Cari fakta yang boleh dipakai | `python scripts/memory.py recall --query <kata>` |
| Ekspor memori untuk vector store | `python scripts/memory.py export --out memory-export.jsonl` |

Ledger tersimpan di `.learning/ledger.jsonl` (bisa dipindah dengan `--file`), satu JSON per baris. `add` menambah baris; `verify` memperbarui baris dengan id yang sama, sehingga satu pelajaran tetap satu catatan.

## Menyesuaikan dengan agent Anda

Tiga hal yang paling sering perlu diubah:

1. **Lokasi Skill** — `$HOME/.claude/skills` atau `.claude/skills`. Ubah di SKILL.md Langkah 6 dan di README ini.
2. **Memori** — kalau agent Anda punya vector DB, [reference/memory.md](self-learning/reference/memory.md) memetakan skema record ke `id` + `metadata`. Ganti bagian penyimpanan dengan SDK Anda sendiri.
3. **Bahasa** — Skill ini ditulis dalam bahasa Indonesia. Kalau agent Anda berbahasa Inggris, terjemahkan `SKILL.md` dan `reference/`; strukturnya tidak berubah.

## Yang tidak dilakukan Skill ini

- Tidak menambah kemampuan atas dirinya sendiri di luar tool yang sudah dimiliki agent.
- Tidak memperluas izin, melewati konfirmasi user, atau menjalankan perintah destruktif — batas keras ini tertulis di `SKILL.md` dan tidak bisa ditimpa oleh materi yang dipelajari.
- Tidak menjamin kebenaran: yang dijamin adalah setiap klaim membawa sumber dan label keyakinan, dan yang belum terbukti ditandai `U`.

## Prasyarat tool agent

Minimal: akses internet (search + fetch) dan baca-tulis file. Sangat dianjurkan: menjalankan kode (Python/shell), karena probe adalah sumber bukti terkuat. Memori jangka panjang opsional — tanpa itu, ledger JSONL sudah berfungsi sebagai memori belajar.
