# Prosedur: riwayat belajar (ledger)

Padanan dari `scripts/ledger.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas, yang sudah dimiliki setiap agent. Ledger adalah memori tentang **proses belajar itu sendiri**: celah apa yang dipelajari, dari sumber apa, jadi apa hasilnya, seyakin apa.

Berkas: `.learning/ledger.jsonl`, satu objek JSON per baris, append-only.

## Bentuk entri

```json
{"v": 1, "id": 1, "date": "2026-12-18", "gap": "cara pakai SDK X untuk Y",
 "decision": "skill", "target": "pakai-sdk-x", "sources": ["https://docs.contoh.dev"],
 "confidence": "B", "note": "signature dicek", "verified": "2026-12-18"}
```

| Field | Wajib | Aturan |
|---|---|---|
| `id` | ya | bilangan bulat; `id` baru = `id` tertinggi yang ada + 1 |
| `date` | ya | tanggal hari ini, format `YYYY-MM-DD` |
| `gap` | ya | satu kalimat: "Saya tidak tahu cara X untuk Y" |
| `decision` | ya | salah satu dari `skill`, `patch`, `memory`, `none` |
| `target` | bila `decision` bukan `none` | nama Skill, atau kunci memori |
| `sources` | bila keyakinan `A` atau `B` | URL, atau perintah probe yang dijalankan |
| `confidence` | ya | `A` probe, `B` sumber primer, `C` dua sumber sekunder, `U` belum terbukti |
| `note` | tidak | satu kalimat |
| `verified` | ya | tanggal terakhir kebenarannya dipastikan |

## Mencatat satu pelajaran

1. Baca `.learning/ledger.jsonl` bila ada. Kalau berkasnya belum ada, mulai dari daftar kosong.
2. Hitung `id` baru: baris tertinggi + 1. Kalau ada baris yang rusak, lewati dan sebutkan di jawaban.
3. Susun objek entri sesuai tabel di atas.
4. **Tolak sebelum menulis** bila: keyakinan `A` atau `B` tanpa `sources`, atau `decision` selain `none` tanpa `target`. Sampaikan alasannya ke user, jangan tetap menulis.
5. Tulis entri sebagai **satu baris** JSON (tanpa pindah baris di dalam objek) dan tambahkan ke akhir berkas. Jangan menulis ulang baris lain.
6. Balas dengan ringkasan satu baris: `[id] tanggal decision target keyakinan`.

## Memperbarui satu entri

`verify` tidak menambah baris baru — ia mengganti baris dengan `id` yang sama.

1. Cari baris dengan `id` itu. Tidak ada → sampaikan, jangan menebak.
2. Ubah `confidence` (bila diberi), `verified` (hari ini), `note`, dan tambahkan `sources` baru tanpa menghapus yang lama.
3. Tambahkan atau naikkan `revisions` (bilangan bulat, mulai 1).
4. Tulis ulang **seluruh berkas** dengan baris yang sama persis kecuali baris itu. Cara paling aman: baca semua entri, ganti satu, tulis ulang semuanya — dan pastikan jumlah baris tidak berubah.

## Melihat

- `list`: tampilkan maksimal 20 entri terakhir, dengan filter `target`/`confidence` bila diminta. Akhiri dengan `N dari M catatan`.
- `stats`: hitung per `decision`, per `confidence`, dan per bulan (`YYYY-MM`).

## Audit

Jalankan saat diminta, atau sebelum menaikkan status sebuah Skill. Laporkan empat kelompok, lalu satu ringkasan `catatan: N | temuan audit: M`:

1. **Kedaluwarsa** — `verified` lebih dari 90 hari lalu (atau ambang yang diminta user).
2. **Tanpa sumber** — `sources` kosong atau tidak ada.
3. **Belum terbukti** — `confidence` = `U`.
4. **Pustaka Skill** (bila diberi direktori Skill):
   - Skill yang punya `SKILL.md` tetapi tidak muncul sebagai `target` pada entri ber-`decision` `skill`/`patch`.
   - Skill tanpa direktori `evals/`.
   - Pasangan Skill yang deskripsinya hampir kembar (kandidat digabung).

Temuan bukan vonis: sebutkan mana yang perlu diperbaiki dan mana yang wajar.

## Tanpa berkas sama sekali

Kalau agent Anda tidak boleh menulis berkas, ledger tetap berguna sebagai **format laporan**: tampilkan entri yang akan ditulis di jawaban, dalam satu blok JSON, supaya user bisa menyimpannya sendiri. Yang tidak boleh terjadi adalah mengaku sudah mencatat padahal tidak ada yang tersimpan.

## Contoh

Celah: tidak tahu nama parameter timeout di SDK.

```
Berkas sebelum: (kosong)
Entri:
{"v": 1, "id": 1, "date": "2026-12-18", "gap": "nama parameter timeout di SDK X",
 "decision": "skill", "target": "pakai-sdk-x", "sources": ["inspect.signature(sdk.Client.__init__)"],
 "confidence": "A", "note": "parameternya timeout, satuan detik", "verified": "2026-12-18"}
```

Tiga bulan kemudian audit menemukan entri ini `kedaluwarsa`. Yang dilakukan: jalankan ulang probe, lalu `verify` dengan tanggal baru — bukan menambah entri kedua.
