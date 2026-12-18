# Prosedur: memori fakta

Padanan dari `scripts/memory.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas. Skema dan alasannya ada di [../reference/memory.md](../reference/memory.md); berkas ini hanya cara menjalankannya.

Berkas: `.learning/memory.jsonl`, satu objek JSON per baris, satu `id` = satu baris.

## Bentuk record

```json
{"v": 1, "id": "env-python", "kind": "fact", "subject": "env:python",
 "statement": "Proyek memakai Python 3.11.4 lewat .venv",
 "sources": ["python -V di .venv"], "confidence": "A",
 "created": "2026-12-18", "verified": "2026-12-18", "ttl_days": 90,
 "supersedes": null, "status": "active", "tags": ["env"]}
```

`status` salah satu dari `active`, `disputed`, `superseded`, `retracted`. `ttl_days: null` berarti tidak kedaluwarsa.

## Menyimpan (remember)

1. Baca semua record. Cari record dengan `id` yang sama.
2. **Tolak sebelum menulis** bila: `statement` kosong; `id` bukan huruf kecil/angka/`.`/`_`/`:`/`-`; atau `confidence` `A`/`B` tanpa `sources`. Sampaikan alasannya.
3. Bila `id` belum ada → tulis record baru dengan `status: active`.
4. Bila `id` sudah ada:
   - **Statement sama persis** → bukan record baru. Perbarui `verified` ke hari ini, gabungkan `sources` baru. Jumlah baris tidak berubah.
   - **`subject` berbeda** → tolak. Sampaikan bahwa `id` itu sudah dipakai untuk subject lain; sarankan `subject` yang sama atau `id` baru.
   - **Keyakinan baru lebih kuat** (A>B>C>U) → record lama menjadi `status: superseded` + `superseded_by: <id baru>`, dan record baru ditulis dengan `supersedes: <id lama>`. Dua baris, keduanya disimpan.
   - **Keyakinan setara** → keduanya `status: disputed`. Jangan memilih salah satu; minta probe penengah. Dua baris.
   - **Keyakinan baru lebih lemah** → tolak, jangan menurunkan fakta yang sudah lebih kuat. Tidak ada baris baru.

Peringatkan (tetap simpan, tetapi sebutkan di jawaban) bila `statement` tampak memuat kredensial: `api_key=`, `password:`, `secret:`, `token:`, `bearer `, atau `-----begin`. Yang benar adalah menyimpan **lokasi** kredensial, bukan nilainya.

## Menggantikan secara eksplisit (supersede)

Dipakai saat user tahu fakta lama salah, bukan karena keyakinan berbeda.

1. `id` lama harus ada; `id` baru harus belum ada dan berbeda.
2. Record lama → `status: superseded`, `superseded_by: <id baru>`.
3. Record baru ditulis dengan `supersedes: <id lama>`; bila `subject` kosong, warisi dari record lama.

## Menarik (retract)

1. Record → `status: retracted`, tambahkan `note` berisi alasannya.
2. Bila record itu punya `supersedes`, record yang ditunjuk dikembalikan ke `status: active` dan `superseded_by`-nya dihapus.
3. Sebutkan keduanya di jawaban.

## Mencari (recall)

Hanya record yang **layak dipakai** yang dikembalikan. Sebuah record layak bila keempatnya benar:

1. `status` = `active`;
2. `confidence` bukan `U`;
3. `verified + ttl_days` belum lewat (atau `ttl_days` null);
4. bila ada `--max-age`, `verified` juga dalam rentang itu.

Filter tambahan: `subject`, `status`, dan kata kunci yang dicocokkan ke `subject` + `statement` + `tags` (tanpa membedakan huruf besar/kecil). Bila tidak ada yang lolos, katakan begitu — jangan menurunkan syarat diam-diam supaya ada hasil.

## Menampilkan (list)

Tampilkan record apa adanya, tanpa filter kelayakan, maksimal 20 terakhir. Setiap baris beri tanda bila perlu: `[superseded]`, `[disputed]`, `[retracted]`, `[belum terbukti]`, `[kedaluwarsa]`.

## Mengekspor (export)

Untuk dimasukkan ke vector store. Sertakan hanya record yang `active`, bukan `U`, dan belum lewat TTL.

```json
{"id": "env-python", "text": "env:python - Proyek memakai Python 3.11.4 lewat .venv",
 "metadata": {"id": "env-python", "kind": "fact", "subject": "env:python", "confidence": "A",
              "verified": "2026-12-18", "ttl_days": 90, "status": "active", "tags": ["env"]}}
```

`text` = `subject` + " - " + `statement`. `metadata` = delapan field itu saja. Tulis ke berkas bila diminta; kalau tidak, tampilkan sebagai blok JSON di jawaban.

## Audit

Laporkan empat kelompok, lalu `record: N | temuan audit: M`:

1. **Kedaluwarsa** — `active` dan `verified + ttl_days` sudah lewat.
2. **Belum terbukti** — `confidence` = `U`; sebutkan umurnya dalam hari.
3. **Berselisih** — `status: disputed`, dikelompokkan per `subject`.
4. **Tanpa sumber** — `sources` kosong dan bukan `retracted`.

Audit menemukan masalah, bukan memperbaikinya. Perbaikannya: probe ulang lalu `verify`, atau `retract` bila memang salah.

## Contoh: fakta yang berubah

```
Minggu 1: {"id": "env-python", "statement": "Proyek memakai Python 3.11.4", "confidence": "C",
           "sources": ["README"], "status": "active", ...}

Minggu 6: probe `python -V` menjawab 3.12.1.
  → record lama: "status": "superseded", "superseded_by": "env-python-2"
  → record baru: {"id": "env-python-2", "statement": "Proyek memakai Python 3.12.1",
                  "confidence": "A", "sources": ["python -V"], "supersedes": "env-python"}

Hasil: `recall --query python` hanya mengembalikan 3.12.1. Riwayatnya tetap ada di berkas.
```
